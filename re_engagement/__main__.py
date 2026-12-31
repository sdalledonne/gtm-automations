"""Clean leads from old campaigns and decide how to contact each one again."""
import argparse
import csv
import json
import os
from collections import Counter

# A lead with any of these on any old campaign is never contacted again.
STOP_STATUSES = {"replied", "unsubscribed", "bounced"}


def prepare(leads, blocked_domains, owners):
    """Return (leads to reload, excluded leads with the reason)."""
    blocked = {d.lower() for d in blocked_domains}
    history = {}
    for lead in leads:
        email = lead["email"].strip().lower()
        history.setdefault(email, []).append(lead)

    ready, excluded = [], []
    for email, rows in history.items():
        merged = {}
        for row in rows:
            merged.update({k: v.strip() for k, v in row.items() if v and v.strip()})
        stops = STOP_STATUSES & {row["status"].strip().lower() for row in rows}
        segment = merged.get("current_tool") or "none"
        owner = owners.get(f"{segment}/{merged.get('region')}")
        if stops:
            reason = ", ".join(sorted(stops))
        elif email.split("@")[-1] in blocked:
            reason = "blocked domain"
        elif not merged.get("first_name"):
            reason = "no first name"
        elif not owner:
            reason = "no owner for segment and region"
        else:
            if merged.get("verification") == "valid":
                channel = "email"
            else:
                channel = "linkedin" if merged.get("linkedin_url") else "enrich"
            ready.append({"email": email, "first_name": merged["first_name"],
                          "segment": segment, "region": merged["region"],
                          "owner": owner, "channel": channel})
            continue
        excluded.append({"email": email, "reason": reason})
    return ready, excluded


def write(path, rows, fields):
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("leads", nargs="?", default="sample_data/old_leads.csv")
    parser.add_argument("--rules", default="sample_data/re_engagement_rules.json")
    parser.add_argument("--out", default="out")
    args = parser.parse_args()
    with open(args.leads, newline="", encoding="utf-8") as handle:
        leads = list(csv.DictReader(handle))
    with open(args.rules, encoding="utf-8") as handle:
        rules = json.load(handle)
    ready, excluded = prepare(leads, rules["blocked_domains"], rules["owners"])
    os.makedirs(args.out, exist_ok=True)
    write(f"{args.out}/ready.csv", ready,
          ["email", "first_name", "segment", "region", "owner", "channel"])
    write(f"{args.out}/excluded.csv", excluded, ["email", "reason"])
    print(f"Rows read: {len(leads)}, ready: {len(ready)}, excluded: {len(excluded)}")
    for channel, count in sorted(Counter(r["channel"] for r in ready).items()):
        print(f"  {channel}: {count}")
    print(f"Files written to {args.out}/. Nothing is uploaded.")


if __name__ == "__main__":
    main()
