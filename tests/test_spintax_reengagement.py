import csv
import json
import unittest

from re_engagement.__main__ import prepare
from spintax.core import check, spin


class Spintax(unittest.TestCase):
    def test_spin_output_passes_the_check(self):
        with open("sample_data/email.txt") as handle:
            text = handle.read()
        with open("sample_data/variants.json") as handle:
            variants = json.load(handle)
        result = spin(text, variants)
        self.assertIn("{{RANDOM | Hi | Hey | Hello}} {{firstName}},", result)
        report = check(result)
        self.assertEqual(report["errors"], [])
        self.assertEqual(report["combinations"], 243)
        self.assertEqual(report["paths"][0], text)
        self.assertEqual(spin(result, variants), result)

    def test_variable_inside_block(self):
        report = check("{{RANDOM | Hi {{firstName}} | Hello}}")
        self.assertEqual(report["errors"], [])
        self.assertEqual(report["paths"], ["Hi {{firstName}}", "Hello"])

    def test_broken_syntax(self):
        for bad in ("{{RANDOM | a | b", "{{a | b}}", "{{RANDOM | a}}",
                    "{{RANDOM | a | }}", "{RANDOM | a | b}",
                    "{{RANDOM | {{RANDOM | a | b}} | c}}"):
            self.assertTrue(check(bad)["errors"], bad)

    def test_spam_word_hidden_in_one_option(self):
        self.assertEqual(check("{{RANDOM | hello | act now}}")["spam"], ["act now"])


class ReEngagement(unittest.TestCase):
    def test_exclusions_and_channels(self):
        with open("sample_data/old_leads.csv", newline="") as handle:
            leads = list(csv.DictReader(handle))
        with open("sample_data/re_engagement_rules.json") as handle:
            rules = json.load(handle)
        ready, excluded = prepare(leads, rules["blocked_domains"], rules["owners"])
        self.assertEqual([r["channel"] for r in ready], ["email", "linkedin", "enrich"])
        self.assertEqual([e["reason"] for e in excluded],
                         ["replied", "unsubscribed", "blocked domain", "no first name"])


if __name__ == "__main__":
    unittest.main()
