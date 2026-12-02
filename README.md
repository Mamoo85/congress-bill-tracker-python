# Congress bill tracker in Python

Track US House and Senate bills by keyword, policy area or status, export them to CSV, and get a Slack message when a bill you follow moves. One row per bill with sponsor, status, latest action, committees, cosponsors, recent actions and the CRS summary.

```
$ python track_bills.py --keyword "artificial intelligence" --max 10
10 bills -> bills.csv
  S. 5171      Introduced             2026-11-30  Children's Artificial Intelligence Toy Safety Act of 2026
  S. 5785      In committee           2026-11-19  Advancing Uniform Disclosure of Investments and Transparency
  H.R. 10538   In committee           2026-09-24  Ban Artificial Superintelligence Act of 2026
  S. 4429      Introduced             2026-09-22  Connected Vehicle Security Act of 2026
  H.R. 10152   Reported by committee  2026-09-16  Open-Source AI Leadership Act
  S. 5225      In committee           2026-08-04  K-12 AI Literacy and Readiness Act of 2026
  ...
```
(Real output from a run on 2 December 2026, 119th Congress.)

> **Disclosure:** I build and maintain the Apify actor this script calls, [Congress Bills Scraper & Tracker](https://apify.com/transparent_meteorite/congress-bills-tracker?fpr=rnmakg). It is a paid, pay-per-result actor, and links to Apify in this README carry my referral code. The script itself is MIT licensed.

## Official API or this?

The official [Congress.gov API](https://api.congress.gov/) is free with an api.data.gov key and is the right choice if you want to build your own pipeline: bills, actions, cosponsors and summaries are separate endpoints you page through and join yourself. This script is for when you want the joined result now: filter by keyword, policy area, status or date, get one flat row per bill, and on later runs get only the bills that are new or whose status changed (`--new-only`). No API key to manage.

Typical uses: policy and government-affairs teams watching an issue, trade associations, journalists, lobbyists, and researchers building datasets of bills by topic.

## Quick start

1. Create a free Apify account ([apify.com](https://apify.com/?fpr=rnmakg)). The free plan includes monthly platform credit.
2. Copy your API token from **Console > Settings > API & Integrations**.
3. Run:

```bash
git clone https://github.com/Mamoo85/congress-bill-tracker-python
cd congress-bill-tracker-python
pip install -r requirements.txt
export APIFY_TOKEN=your_token          # PowerShell: $env:APIFY_TOKEN="your_token"
python track_bills.py --keyword "artificial intelligence"
```

## Examples

```bash
# Health bills that passed the House since June
python track_bills.py --policy-area Health --status "Passed House" --since 2026-06-01

# Exact bills
python track_bills.py --bills "HR 1" "S 25"

# Daily change feed to Slack: only bills that are new or moved since the last run
python track_bills.py --keyword privacy --new-only --slack-webhook "$SLACK_WEBHOOK_URL"
```

## Options

| Flag | Meaning | Default |
|---|---|---|
| `--keyword` | Every word must appear in title, latest action, policy area, sponsor or subjects | |
| `--policy-area` | Official policy area, e.g. `Health`, `Taxation`, `Energy` | |
| `--status` | `Became law`, `Passed House`, `Passed Senate`, `Reported by committee`, `In committee`, `Introduced` | |
| `--since` | Latest action on or after YYYY-MM-DD | |
| `--bills` | Exact bills such as `"HR 1"` | |
| `--congress` | Congress number (119 = 2025-2026) | `119` |
| `--types` | `hr s hjres sjres hconres sconres hres sres` | `hr s` |
| `--min-cosponsors` | Minimum cosponsors | `0` |
| `--max` | Rows to return, most recent action first | `50` |
| `--new-only` | Only bills that are new or changed since the previous run with the same filters | off |
| `--csv` | Output path | `bills.csv` |
| `--slack-webhook` | Slack incoming webhook (or set `SLACK_WEBHOOK_URL`) | |

## Output columns

`billLabel, title, sponsor, sponsorParty, sponsorState, introducedDate, status, latestActionDate, latestAction, policyArea, committee, cosponsorCount, url, textUrl`

The actor also returns the cosponsor list, recent actions, CRS summary text, subjects, CBO estimate links and amendment counts. Add those keys to `CSV_FIELDS` (lists are written as JSON-like text).

## Cost

$0.00074 per bill plus $0.00005 per run, so a daily tracker returning 20 bills costs about $0.45 a month.

## Related

- [Congress Bills Scraper & Tracker on Apify](https://apify.com/transparent_meteorite/congress-bills-tracker?fpr=rnmakg)
- [Federal Register Rules & Notices Monitor](https://apify.com/transparent_meteorite/federal-register-rules-notices-monitor?fpr=rnmakg), for proposed and final agency rules.

Questions or a field you need? Open an issue here.
