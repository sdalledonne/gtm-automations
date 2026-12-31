import csv
import json
import unittest
from datetime import date

from blocklist_sync.__main__ import clean_domain, plan
from campaign_report.__main__ import summarise
from champion_signal.__main__ import process


class CampaignReport(unittest.TestCase):
    def test_flags_and_totals(self):
        with open("sample_data/campaigns.csv", newline="") as handle:
            result = summarise(csv.DictReader(handle))
        self.assertEqual(result["totals"]["contacted"], 1815)
        self.assertEqual([c["flags"] for c in result["campaigns"]],
                         [[], ["low reply"], ["high bounce"], ["sample too small"]])

    def test_empty_input(self):
        self.assertEqual(summarise([])["totals"]["contacted"], 0)


class Blocklist(unittest.TestCase):
    def test_clean_domain(self):
        for raw in ("https://www.Acme.example/x", "jo@acme.example", "acme.example."):
            self.assertEqual(clean_domain(raw), "acme.example")
        self.assertEqual(clean_domain("not a site"), "")

    def test_plan_is_idempotent(self):
        with open("sample_data/accounts.json") as handle:
            data = json.load(handle)
        to_block, review = plan(data["accounts"], data["already_blocked"])
        self.assertEqual(to_block, ["northwind.example", "pipeline.example"])
        self.assertEqual(review, ["No Website Demo"])
        self.assertEqual(plan(data["accounts"], data["already_blocked"] + to_block)[0], [])


class Champions(unittest.TestCase):
    def test_filters_and_actions(self):
        with open("sample_data/champions.json") as handle:
            data = json.load(handle)
        actions, rejected = process(data["people"], data["crm_domains"], date(2026, 12, 31))
        self.assertEqual([a["create_account"] for a in actions], [False, True])
        self.assertEqual([r for _, r in rejected], ["same company", "excluded industry"])


if __name__ == "__main__":
    unittest.main()
