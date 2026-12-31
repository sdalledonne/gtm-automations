# GTM automations

Five small go-to-market automations, rewritten from scratch as runnable demos.
All companies, people and numbers are invented. Python 3.9+, no dependencies, no API keys.

| Automation | Problem it solves | Run |
|---|---|---|
| Campaign report | Deliverability problems show up late when nobody checks the numbers | `python3 -m campaign_report` |
| Blocklist sync | Reps keep emailing accounts that are already customers or open deals | `python3 -m blocklist_sync` |
| Champion signal | Past users who change jobs are warm leads that are easy to miss | `python3 -m champion_signal --today 2026-12-31` |
| Spintax | Email variations break easily, and a preview only shows one combination | `python3 -m spintax spin` and `python3 -m spintax check` |
| Re-engagement | Old leads are scattered across campaigns, some must never be contacted again | `python3 -m re_engagement` |

## How they work

**Campaign report**: CSV in, Markdown report out, with flags for high bounce and low reply rates.
Campaigns with too few contacts are not judged.

**Blocklist sync**: CRM accounts in, list of domains to block out. Running it twice adds nothing,
and accounts without a usable domain go to a person instead of being guessed.

**Champion signal**: job changes in, CRM actions out. Cheap filters run first (same company,
old move, wrong industry, too small), so paid enrichment is only spent on real moves.

**Spintax**: `spin` turns a plain email into Instantly format, `{{RANDOM | Hi | Hey}}`, using your own
list of variants. `check` finds broken syntax, scans every option for spam words and prints the reading
paths. Variables such as `{{firstName}}` are left alone. To check your own file:
`python3 -m spintax check my_email.txt`.

**Re-engagement**: old leads in, two CSV files out. A reply, unsubscribe or bounce on any past campaign
excludes the lead. Verified emails go back to email, the rest to LinkedIn or enrichment.

## Scope

These are dry-run demos. They read local files and do not connect to a CRM or a sending tool.
In production, the input and output would be swapped for API calls and run on a schedule.

## Tests

```bash
python3 -m unittest discover -s tests -t .
```
