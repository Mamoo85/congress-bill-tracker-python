"""Track US Congress bills by keyword, policy area or status from Python.

Usage
-----
    export APIFY_TOKEN=...            # Windows PowerShell: $env:APIFY_TOKEN="..."
    python track_bills.py --keyword "artificial intelligence"
    python track_bills.py --policy-area Health --status "Passed House" --since 2026-06-01
    python track_bills.py --bills "HR 1" "S 25"
    python track_bills.py --keyword privacy --new-only --slack-webhook "$SLACK_WEBHOOK_URL"

Each row is one bill with sponsor, status, latest action, policy area, committees,
cosponsors, recent actions and the CRS summary. No congress.gov API key needed.
"""
import argparse
import csv
import json
import os
import sys
import urllib.request

from apify_client import ApifyClient

ACTOR_ID = "transparent_meteorite/congress-bills-tracker"
CSV_FIELDS = [
    "billLabel", "title", "sponsor", "sponsorParty", "sponsorState", "introducedDate",
    "status", "latestActionDate", "latestAction", "policyArea", "committee",
    "cosponsorCount", "url", "textUrl",
]


def run_actor(token: str, run_input: dict) -> list[dict]:
    """Start the actor, wait for it to finish, return the dataset rows.

    Works with apify-client 1.x/2.x (call() returns a dict) and 3.x (returns a model).
    """
    client = ApifyClient(token)
    run = client.actor(ACTOR_ID).call(run_input=run_input)
    if run is None:
        sys.exit("The actor run did not start.")
    if isinstance(run, dict):
        status, dataset_id = run.get("status"), run.get("defaultDatasetId")
    else:
        status, dataset_id = run.status, run.default_dataset_id
    status = str(getattr(status, "value", status))
    if status != "SUCCEEDED":
        sys.exit(f"The actor run ended with status {status}.")
    return list(client.dataset(dataset_id).iterate_items())


def post_to_slack(webhook: str, bills: list[dict]) -> None:
    lines = [f"*{len(bills)} bill update(s)*"]
    for b in bills[:25]:
        lines.append(f"- <{b.get('url')}|{b.get('billLabel')}> {b.get('title')}: "
                     f"{b.get('status')} ({b.get('latestActionDate')})")
    body = json.dumps({"text": "\n".join(lines)}).encode()
    req = urllib.request.Request(webhook, body, {"Content-Type": "application/json"})
    urllib.request.urlopen(req, timeout=30)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--keyword", help="every word must appear in title, latest action, policy area, sponsor or subjects")
    p.add_argument("--policy-area", help='official policy area, e.g. "Health" or "Taxation"')
    p.add_argument("--status", help='e.g. "Became law", "Passed House", "In committee", "Introduced"')
    p.add_argument("--since", help="latest action on or after YYYY-MM-DD")
    p.add_argument("--bills", nargs="*", default=[], help='exact bills, e.g. "HR 1" "S 25"')
    p.add_argument("--congress", type=int, default=119, help="119 = 2025-2026")
    p.add_argument("--types", nargs="*", default=["hr", "s"], help="hr s hjres sjres hconres sconres hres sres")
    p.add_argument("--min-cosponsors", type=int, default=0)
    p.add_argument("--max", type=int, default=50, help="rows to return, most recent action first")
    p.add_argument("--new-only", action="store_true", help="only bills that are new or changed since the last run")
    p.add_argument("--csv", default="bills.csv")
    p.add_argument("--slack-webhook", default=os.getenv("SLACK_WEBHOOK_URL"))
    a = p.parse_args()

    token = os.getenv("APIFY_TOKEN")
    if not token:
        sys.exit("Set APIFY_TOKEN first (Apify console > Settings > API & Integrations).")

    run_input = {
        "congress": a.congress,
        "billTypes": a.types,
        "minCosponsors": a.min_cosponsors,
        "maxItems": a.max,
        "newOnly": a.new_only,
        "actionLimit": 5,
    }
    for key, value in [("keyword", a.keyword), ("policyArea", a.policy_area),
                       ("status", a.status), ("sinceDate", a.since)]:
        if value:
            run_input[key] = value
    if a.bills:
        run_input["bills"] = a.bills

    bills = run_actor(token, run_input)

    with open(a.csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CSV_FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(bills)

    print(f"{len(bills)} bills -> {a.csv}")
    for b in bills[:15]:
        print(f"  {str(b.get('billLabel')).ljust(12)} {str(b.get('status')).ljust(22)} "
              f"{b.get('latestActionDate')}  {str(b.get('title'))[:60]}")

    if a.slack_webhook and bills:
        post_to_slack(a.slack_webhook, bills)
        print("Posted to Slack.")


if __name__ == "__main__":
    main()
