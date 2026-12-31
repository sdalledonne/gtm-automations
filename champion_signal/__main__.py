"""Find past product champions who moved to a company worth contacting."""
import argparse
import json
import re
from datetime import date

FREE_DOMAINS = {"gmail.com", "outlook.com", "yahoo.com", "hotmail.com", "icloud.com"}
EXCLUDED_INDUSTRIES = {"recruiting", "staffing"}
MIN_EMPLOYEES = 50
MAX_MONTHS_AGO = 6


def company_key(name):
    words = re.sub(r"[^a-z0-9 ]", " ", name.lower()).split()
    return "".join(w for w in words if w not in {"inc", "ltd", "llc", "gmbh", "srl"})


def months_between(start, end):
    return (end.year - start.year) * 12 + end.month - start.month


def reject_reason(person, today):
    """Cheap checks run first, so enrichment is only paid for real moves."""
    new = person["new_company"]
    if company_key(new["name"]) == company_key(person["old_company"]):
        return "same company"
    if not new["domain"] or new["domain"].lower() in FREE_DOMAINS:
        return "no company domain"
    if months_between(date.fromisoformat(person["moved_on"]), today) > MAX_MONTHS_AGO:
        return "move too old"
    if new["industry"].lower() in EXCLUDED_INDUSTRIES:
        return "excluded industry"
    if new["employees"] < MIN_EMPLOYEES:
        return "too small"
    return None


def process(people, crm_domains, today):
    known = {d.lower() for d in crm_domains}
    actions, rejected = [], []
    for person in people:
        reason = reject_reason(person, today)
        if reason:
            rejected.append((person["name"], reason))
            continue
        domain = person["new_company"]["domain"].lower()
        actions.append({"person": person["name"], "domain": domain,
                        "create_account": domain not in known})
        known.add(domain)
    return actions, rejected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", nargs="?", default="sample_data/champions.json")
    parser.add_argument("--today", default=date.today().isoformat())
    args = parser.parse_args()
    with open(args.data) as handle:
        data = json.load(handle)
    actions, rejected = process(data["people"], data["crm_domains"],
                                date.fromisoformat(args.today))
    print("Dry run, nothing is written to a CRM.")
    for a in actions:
        step = "create account and contact" if a["create_account"] else "add contact"
        print(f"  {a['person']} -> {a['domain']}: {step}")
    for name, reason in rejected:
        print(f"  skipped {name}: {reason}")


if __name__ == "__main__":
    main()
