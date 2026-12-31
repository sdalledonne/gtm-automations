"""Weekly outbound report: totals, per-campaign rates and health flags."""
import argparse
import csv

# Illustrative thresholds. Tune them to your own sending setup.
MAX_BOUNCE_RATE = 0.03
MIN_REPLY_RATE = 0.01
MIN_SAMPLE = 100


def rate(part, whole):
    return part / whole if whole else 0.0


def summarise(rows):
    campaigns, totals = [], {"contacted": 0, "replies": 0, "bounces": 0}
    for row in rows:
        counts = {key: int(row[key] or 0) for key in totals}
        for key, value in counts.items():
            totals[key] += value
        bounce = rate(counts["bounces"], counts["contacted"])
        reply = rate(counts["replies"], counts["contacted"])
        flags = []
        if counts["contacted"] >= MIN_SAMPLE:
            if bounce > MAX_BOUNCE_RATE:
                flags.append("high bounce")
            if reply < MIN_REPLY_RATE:
                flags.append("low reply")
        else:
            flags.append("sample too small")
        campaigns.append({"name": row["campaign"], **counts,
                          "bounce_rate": bounce, "reply_rate": reply, "flags": flags})
    return {"campaigns": campaigns, "totals": totals}


def render(summary):
    t = summary["totals"]
    lines = ["# Weekly outbound report", "",
             f"Contacted {t['contacted']}, replies {t['replies']} "
             f"({rate(t['replies'], t['contacted']):.1%}), bounces {t['bounces']} "
             f"({rate(t['bounces'], t['contacted']):.1%})", "",
             "| Campaign | Contacted | Reply rate | Bounce rate | Flags |",
             "|---|---|---|---|---|"]
    for c in summary["campaigns"]:
        lines.append(f"| {c['name']} | {c['contacted']} | {c['reply_rate']:.1%} | "
                     f"{c['bounce_rate']:.1%} | {', '.join(c['flags']) or 'ok'} |")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", nargs="?", default="sample_data/campaigns.csv")
    with open(parser.parse_args().csv, newline="") as handle:
        print(render(summarise(csv.DictReader(handle))))


if __name__ == "__main__":
    main()
