"""Offline checks for the fixed hypothetical exercises. No transaction data is accepted by the CLI."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RULES = {
    "scope": ("evidence-exceptions", "evidence-installments"),
    "confirmation": ("evidence-cap",),
    "deed": ("evidence-aggregation",),
    "payment": ("evidence-aggregation",),
    "receipt-link": ("evidence-receipt-link",),
    "receipt-currency": ("evidence-receipt-sequence",),
    "receipt-timing": ("evidence-receipt-sequence",),
}


def evaluate(case, minimum):
    """Keep arithmetic and document checks distinct. No citizenship verdict is produced."""
    if case["procedure"] != "standard":
        return {"status": "manual-review", "checks": {"scope": "outside-model"}}
    confirmed = sum(min(int(p["ttb"]), int(p["dab"])) for p in case["properties"])
    checks = {"scope": "standard"}
    for field, value in (("confirmation", confirmed), ("deed", int(case["declared"])),
                         ("payment", int(case["paid"]))):
        checks[field] = "met" if value >= minimum else "shortfall"
    checks["receipt-link"] = {"property": "matched", "transaction": "matched",
                              "missing": "missing", "unknown": "unknown"}[case["reference"]]
    timing = case["sequence"]
    expected = {"before": "foreign", "after": "TRY"}.get(timing)
    checks["receipt-currency"] = ("unknown" if not expected else
                                  "matched" if expected == case["currency"] else "mismatch")
    checks["receipt-timing"] = {"before": "matched", "after": "late",
                                "unknown": "unknown"}[case["submission"]]
    issues = {"shortfall", "missing", "mismatch", "late"}
    status = "issue" if issues.intersection(checks.values()) else (
        "manual-review" if "unknown" in checks.values() else "checks-met")
    return {"status": status, "confirmed_usd": str(confirmed), "checks": checks}


def report(case, minimum):
    result = evaluate(case, minimum)
    return {"case": case["id"], **result,
            "evidence": {key: list(RULES[key]) for key in result["checks"]}}


if __name__ == "__main__":
    import sys
    if len(sys.argv) != 1:
        raise SystemExit("Run without arguments to inspect the included hypothetical exercises.")
    from check import check_data, read, require, validate
    from research import verify
    verify(read, validate, require, *check_data())
    minimum = int(next(x["minimum"] for x in read("research/routes.json")
                       if x["record_id"] == "route-real-estate"))
    print(json.dumps([report(c, minimum) for c in read("research/decision-cases.json")], indent=2))
