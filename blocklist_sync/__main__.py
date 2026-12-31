"""Block outreach to accounts that became an opportunity or a customer."""
import argparse
import json
from urllib.parse import urlparse

BLOCKING_STAGES = {"open_opportunity", "customer"}
FREE_DOMAINS = {"gmail.com", "outlook.com", "yahoo.com", "hotmail.com", "icloud.com"}


def clean_domain(value):
    """Turn a URL, email address or bare host into a lowercase domain."""
    value = (value or "").strip().lower()
    if not value:
        return ""
    if "://" not in value and "@" in value.split("/")[0]:
        value = value.split("@")[-1]
    host = urlparse(value if "://" in value else f"//{value}").hostname or ""
    host = host.removeprefix("www.").rstrip(".")
    return host if "." in host else ""


def plan(accounts, already_blocked):
    """Return (domains to block, accounts needing a human). Safe to re-run."""
    blocked = {clean_domain(d) for d in already_blocked}
    to_block, review = [], []
    for account in accounts:
        if account["stage"] not in BLOCKING_STAGES:
            continue
        domain = clean_domain(account.get("website"))
        if not domain or domain in FREE_DOMAINS:
            review.append(account["name"])
        elif domain not in blocked:
            blocked.add(domain)
            to_block.append(domain)
    return to_block, review


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", nargs="?", default="sample_data/accounts.json")
    with open(parser.parse_args().data) as handle:
        data = json.load(handle)
    to_block, review = plan(data["accounts"], data["already_blocked"])
    print("Dry run, nothing is sent to any tool.")
    print("Block:", ", ".join(to_block) or "none")
    print("Needs review:", ", ".join(review) or "none")


if __name__ == "__main__":
    main()
