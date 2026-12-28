"""Unit + integration tests for Hound (stdlib unittest, no third-party deps)."""
from __future__ import annotations

import json
import os
import sys
import tempfile
import time
import unittest
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))

from agent import connectors, sources  # noqa: E402
from agent.briefing import briefing_markdown, compute_stats  # noqa: E402
from agent.chat import handle_chat  # noqa: E402
from agent.drafting import generate_draft, template_draft  # noqa: E402
from agent.hunt import dedupe_and_merge, run_hunt  # noqa: E402
from agent.scoring import apply_status_feedback, recompute_scores, score_opportunity  # noqa: E402
from agent.store import Store  # noqa: E402
from agent.util import parse_human_deadline, parse_iso  # noqa: E402
from mock_gateway import MockGateway  # noqa: E402

PROFILE = {
    "name": "attacker-code",
    "location": "Córdoba, Argentina",
    "headline": "Solo builder shipping Solana + AI-agent products end to end",
    "focus": ["solana", "post-quantum", "ai", "security", "payments", "devtools"],
    "avoid": ["gaming"],
    "skills": ["Solana", "Anchor", "TypeScript"],
    "github": "attacker-code",
    "projects": [
        {"name": "Fiado", "url": "https://github.com/attacker-code/fiado", "one_liner": "On-chain store credit on Solana.", "tags": ["solana", "payments"]},
        {"name": "bounded", "url": "https://github.com/attacker-code/bounded", "one_liner": "Revocable spending mandates for AI agents.", "tags": ["solana", "ai", "security"]},
    ],
    "topic_weights": {},
}


def opp(**kw):
    base = {
        "id": "test:1", "source": "condornest", "source_label": "Condor Nest", "slug": "1",
        "title": "Solana AI security hackathon", "url": "https://example.com/1",
        "sponsor": "Acme", "kind": "hackathon", "prize_text": "USD 3.000", "prize_usd": 3000.0,
        "prize_token": "", "deadline": None, "requirements": "Online, open worldwide.",
        "eligibility": "open", "eligibility_note": "Abierto a todo el mundo", "tags": [], "mode": "virtual",
        "submissions": None,
    }
    base.update(kw)
    return base


class DateAndPrizeTests(unittest.TestCase):
    def test_spanish_date(self):
        d = parse_human_deadline("dom 17/01 08:00 (hora de Córdoba)", now=parse_iso("2026-12-27T12:00:00Z"))
        self.assertEqual((d.year, d.month, d.day, d.hour), (2027, 1, 17, 8))

    def test_spanish_long_date(self):
        d = parse_human_deadline("Cierra el 31 de diciembre a las 23:59", now=parse_iso("2026-12-27T12:00:00Z"))
        self.assertEqual((d.year, d.month, d.day, d.hour), (2026, 12, 31, 23))

    def test_english_et(self):
        d = parse_human_deadline("Monday 22 February, 4:00pm ET", now=parse_iso("2026-12-27T12:00:00Z"))
        self.assertEqual((d.year, d.month, d.day, d.hour), (2027, 2, 22, 16))
        self.assertEqual(d.utcoffset().total_seconds(), -5 * 3600)

    def test_prize_formats(self):
        for raw, want in [
            ("USD 3.000", 3000.0), ("5.000 USDC ≈ USD 5.000", 5000.0), ("1er premio USD 1.000", 1000.0),
            ("100.000 USDG ≈ USD 100.000", 100000.0), ("USD 2.750", 2750.0), ("$0", 0.0),
        ]:
            self.assertEqual(sources._parse_prize_text(raw)[1], want, raw)
        self.assertIsNone(sources._parse_prize_text("1.000.000 G$")[1])
        self.assertEqual(sources._parse_prize_text("100.000 NOID")[2], "NOID")


class ParserTests(unittest.TestCase):
    def test_condor_card(self):
        html = '''<article class="card">
          <span class="badge">Hackathon</span> <span class="basis-full">December Labs</span>
          <h3><a data-cn-card="frontier" href="/o/frontier">Frontier Security Hackathon</a></h3>
          <p class="font-mono tabular text-xl"><span>Pozo</span>USD 3.000</p>
          <time dateTime="2027-01-17T11:00:00+00:00">x</time>
          <span class="inline-flex min-h-6">Virtual</span><span class="inline-flex min-h-6">Abierto a todos</span>
        </article>'''
        items = sources.parse_condor_list(html)
        self.assertEqual(len(items), 1)
        it = items[0]
        self.assertEqual(it["id"], "condor:frontier")
        self.assertEqual(it["prize_usd"], 3000.0)
        self.assertEqual(it["kind"], "hackathon")
        self.assertEqual(it["deadline"], "2027-01-17T11:00:00+00:00")
        self.assertEqual(it["sponsor"], "December Labs")

    def test_superteam_regional(self):
        html = "<div>REGIONAL LISTING This listing is only open for people in Malaysia SKILLS NEEDED Content</div>"
        d = sources.parse_superteam_detail(html)
        self.assertEqual(d["regional_country"], "Malaysia")
        html2 = "<div>REGIONAL LISTING This listing is only open for people in Ukraine SKILLS NEEDED Content CONTACT</div>"
        self.assertEqual(sources.parse_superteam_detail(html2)["regional_country"], "Ukraine")

    def test_dedupe_condor_superteam(self):
        fetched = [
            {"id": "condor:st-multihopper", "source": "condornest", "source_label": "Condor Nest", "slug": "st-multihopper", "title": "MultiHopper", "url": "https://condor-nest.lat/o/st-multihopper", "prize_usd": 5000.0, "requirements": "condor desc"},
            {"id": "superteam:multihopper", "source": "superteam", "source_label": "Superteam Earn", "slug": "multihopper", "title": "MultiHopper", "url": "https://earn.superteam.fun/listing/multihopper/", "prize_usd": 5000.0, "requirements": "superteam desc", "submissions": 125},
        ]
        merged = dedupe_and_merge(fetched)
        self.assertEqual(len(merged), 1)
        self.assertEqual(merged[0]["id"], "superteam:multihopper")
        self.assertEqual(merged[0]["source"], "superteam")
        self.assertEqual(merged[0]["submissions"], 125)
        self.assertIn("Condor Nest", merged[0].get("also_on", []))


class ScoringTests(unittest.TestCase):
    def test_regional_blocked(self):
        o = opp(title="AI in Action", eligibility="regional", eligibility_note="Only open for people in Ukraine")
        res = score_opportunity(o, PROFILE)
        self.assertEqual(res["eligibility"], "regional")
        self.assertEqual(res["score"], 0)
        self.assertEqual(res["score_label"], "blocked")

    def test_priority_for_solana_security(self):
        o = opp(title="Solana security build", requirements="Open worldwide. Build AI agents on Solana.", prize_usd=5000.0,
                deadline="2027-01-20T12:00:00+00:00", submissions=5)
        res = score_opportunity(o, PROFILE)
        self.assertGreaterEqual(res["score"], 75)
        self.assertEqual(res["score_label"], "priority")
        codes = [r["code"] for r in res["reasons"]]
        self.assertIn("focus_match", codes)
        self.assertIn("low_competition", codes)

    def test_traction_requirement_penalty(self):
        o = opp(title="MultiHopper Build & Route Challenge", requirements="Needs $100,000 of production volume")
        res = score_opportunity(o, PROFILE)
        self.assertIn("requires_traction", [r["code"] for r in res["reasons"]])

    def test_expired_scores_zero(self):
        o = opp(deadline="2020-01-01T00:00:00+00:00")
        res = score_opportunity(o, PROFILE)
        self.assertTrue(res["expired"])
        self.assertEqual(res["score"], 0)
        self.assertEqual(res["score_label"], "expired")

    def test_feedback_moves_weights_and_score(self):
        prof = json.loads(json.dumps(PROFILE))
        o = opp(title="AI security hackathon", topics=["ai", "security"])
        before = score_opportunity(o, prof)["score"]
        apply_status_feedback(prof, o, "new", "applied")
        apply_status_feedback(prof, o, "applied", "applied")
        self.assertGreater(prof["topic_weights"]["ai"], 0)
        after = score_opportunity(o, prof)["score"]
        self.assertGreater(after, before)


class StoreAndDraftTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="hound-test-")
        with open(os.path.join(self.tmp, "profile.json"), "w", encoding="utf-8") as fh:
            json.dump(PROFILE, fh)
        # minimal seed
        seed = {"fetched_at": "2026-12-27T00:00:00+00:00", "opportunities": [
            opp(id="condor:latam", slug="latam", title="Solana Latam Hackathon 2027 (WayLearn)",
                prize_usd=5000.0, deadline="2027-01-21T23:59:00+00:00", submissions=None),
            opp(id="condor:frontier", slug="frontier", title="Frontier Security Hackathon 2027",
                prize_usd=3000.0, deadline="2027-01-17T11:00:00+00:00", requirements="48-hour AI agent security hackathon, open worldwide"),
            opp(id="superteam:uk", slug="uk", source="superteam", source_label="Superteam Earn", title="Superteam UK Internships",
                eligibility="regional", eligibility_note="Only open for people in United Kingdom", regional_country="United Kingdom"),
        ]}
        with open(os.path.join(self.tmp, "seed_opportunities.json"), "w", encoding="utf-8") as fh:
            json.dump(seed, fh)
        self.store = Store(self.tmp)
        self.store.mutate(lambda d: recompute_scores(d))

    def test_template_draft_mentions_project_and_opportunity(self):
        s = self.store.snapshot()
        o = s["opportunities"]["condor:frontier"]
        md = template_draft(o, s["profile"], "en")
        self.assertIn("Frontier Security Hackathon 2027", md)
        self.assertIn("bounded", md)
        self.assertIn("https://github.com/attacker-code", md)
        md_es = template_draft(o, s["profile"], "es")
        self.assertIn("Borrador de postulación", md_es)

    def test_briefing_markdown_localised(self):
        en = briefing_markdown(self.store, "en")
        es = briefing_markdown(self.store, "es")
        self.assertIn("Hunt report", en)
        self.assertIn("Parte de caza", es)
        self.assertIn("Frontier Security Hackathon", en)
        self.assertIn("Ruled out", en)

    def test_chat_rules_fallback(self):
        self.assertEqual(connectors.connector_base("openrouter"), None)
        res = handle_chat(self.store, "What are my best picks today?", "en")
        self.assertEqual(res["mode"], "rules")
        self.assertIn("Frontier Security Hackathon", res["reply"])
        res_es = handle_chat(self.store, "¿Qué descartaste por región?", "es")
        self.assertIn("Superteam UK Internships", res_es["reply"])

    def test_publish_without_connector_returns_clean_error(self):
        with self.assertRaises(RuntimeError):
            connectors.github_publish_issue(self.store, "t", "b")


class RegressionTests(unittest.TestCase):
    def test_superteam_embedded_region_json(self):
        html = '<html><script>{"region":"Ukraine","type":"bounty"}</script><div>REGIONAL LISTING This listing is only open for people in Ukraine SKILLS</div></html>'
        d = sources.parse_superteam_detail(html)
        self.assertEqual(d["regional_country"], "Ukraine")
        html2 = '<html><script>{"region":null}</script></html>'
        self.assertFalse(sources.parse_superteam_detail(html2).get("regional_country"))

    def test_merge_preserves_regional_on_detail_error(self):
        from agent.hunt import _merge_into_db
        db = {"opportunities": {"superteam:x": {
            "id": "superteam:x", "source": "superteam", "title": "Regional bounty",
            "eligibility": "regional", "eligibility_note": "Only open for people in Ukraine", "regional_country": "Ukraine",
            "requirements": "old", "status": "new",
        }}}
        fetched = [{"id": "superteam:x", "source": "superteam", "title": "Regional bounty", "detail_error": True,
                    "eligibility": "unknown", "eligibility_note": "Listing page fetch failed — verify eligibility", "requirements": ""}]
        _merge_into_db(db, fetched, set(), parse_iso("2026-12-28T12:00:00Z"))
        o = db["opportunities"]["superteam:x"]
        self.assertEqual(o["eligibility"], "regional")
        self.assertEqual(o["eligibility_note"], "Only open for people in Ukraine")

    def test_store_mutate_rolls_back_on_exception(self):
        tmp = tempfile.mkdtemp(prefix="hound-tx-")
        store = Store(tmp)
        before = store.snapshot()["profile"]["name"]
        def boom(data):
            data["profile"]["name"] = "CORRUPTED"
            raise RuntimeError("boom")
        with self.assertRaises(RuntimeError):
            store.mutate(boom)
        self.assertEqual(store.snapshot()["profile"]["name"], before)


class GatewayIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.gw = MockGateway().start()
        os.environ["HOUND_GATEWAY_LIST_URL"] = cls.gw.base + "/v1/gateway/list"
        os.environ["HOUND_AUTO_HUNT"] = "0"
        connectors.discover(force=True)
        connectors.reset_llm_cooldown()

    @classmethod
    def tearDownClass(cls):
        cls.gw.stop()
        for k in ("HOUND_GATEWAY_LIST_URL",):
            os.environ.pop(k, None)
        connectors.discover(force=True)

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="hound-gw-")
        with open(os.path.join(self.tmp, "profile.json"), "w", encoding="utf-8") as fh:
            json.dump(PROFILE, fh)
        seed = {"fetched_at": "2026-12-27T00:00:00+00:00", "opportunities": [
            opp(id="condor:frontier", slug="frontier", title="Frontier Security Hackathon 2027", prize_usd=3000.0,
                deadline="2027-01-17T11:00:00+00:00", requirements="48-hour AI agent security hackathon, open worldwide"),
        ]}
        with open(os.path.join(self.tmp, "seed_opportunities.json"), "w", encoding="utf-8") as fh:
            json.dump(seed, fh)
        self.store = Store(self.tmp)
        self.store.mutate(lambda d: recompute_scores(d))

    def test_discover_finds_github_and_openrouter(self):
        d = connectors.discover(force=True)
        self.assertEqual(d["mode"], "sprites")
        self.assertIn("github", d["connections"])
        self.assertIn("openrouter", d["connections"])
        st = connectors.github_identity(self.store)
        self.assertEqual(st["login"], "attacker-code")
        self.assertTrue(any(c["connector"] == "github" for c in self.store.snapshot()["calls"]))

    def test_llm_draft_uses_connector(self):
        o = self.store.opportunities()["condor:frontier"]
        d = generate_draft(self.store, o, self.store.profile(), "en")
        self.assertEqual(d["provider"], "openrouter")
        self.assertIn("Application draft", d["text"])
        self.assertIn("tested on-chain programs", d["text"])
        self.assertTrue(any(c["connector"] == "openrouter" for c in self.store.snapshot()["calls"]))

    def test_publish_issue_through_connector(self):
        self.gw.issues.clear()
        res = connectors.github_publish_issue(self.store, "[Hound] Draft — Frontier", "hello world")
        self.assertEqual(res["repo"], "attacker-code/hound")
        self.assertTrue(res["url"].endswith("/issues/1"))
        self.assertEqual(self.gw.issues[-1]["title"], "[Hound] Draft — Frontier")
        self.assertEqual(self.store.snapshot()["calls"][-1]["status"], 201)

    def test_chat_uses_openrouter_when_connected(self):
        res = handle_chat(self.store, "What should I do today?", "en")
        self.assertEqual(res["mode"], "openrouter")
        self.assertIn("Solana Latam Hackathon", res["reply"])

    def test_security_selfcheck_reports_zero_keys(self):
        sc = connectors.security_selfcheck(self.store, ROOT)
        self.assertFalse(sc["keys_in_sprite"])
        self.assertEqual(sc["workspace_secret_matches"], 0)
        self.assertTrue(all(c["ok"] for c in sc["checks"]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
