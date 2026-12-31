# GTM automations

Three small go-to-market automations, rewritten from scratch as runnable demos.
All companies, people and numbers are invented. Python 3.9+, no dependencies, no API keys.

| Automation | Problem it solves | Run |
|---|---|---|
| Campaign report | Deliverability problems show up late when nobody checks the numbers | `python3 -m campaign_report` |
| Blocklist sync | Reps keep emailing accounts that are already customers or open deals | `python3 -m blocklist_sync` |
| Champion signal | Past users who change jobs are warm leads that are easy to miss | `python3 -m champion_signal --today 2026-12-31` |

## How they work

**Campaign report**: CSV in, Markdown report out, with flags for high bounce and low reply rates.
Campaigns with too few contacts are not judged.

**Blocklist sync**: CRM accounts in, list of domains to block out. Running it twice adds nothing,
and accounts without a usable domain go to a person instead of being guessed.

**Champion signal**: job changes in, CRM actions out. Cheap filters run first (same company,
old move, wrong industry, too small), so paid enrichment is only spent on real moves.

## Scope

These are dry-run demos. They read local files and do not connect to a CRM or a sending tool.
In production, the input and output would be swapped for API calls and run on a schedule.

## Tests

```bash
python3 -m unittest discover -s tests -t .
```
