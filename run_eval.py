"""Run every test call through the Flowise auditor and score it against the answer key.

Usage (Flowise running locally):
    python3 run_eval.py --flow-id <your chatflow id>
    python3 run_eval.py --flow-id <id> --url https://your-flowise-host --api-key <key>
    python3 run_eval.py --flow-id <id> --only K-009          # one call
    python3 run_eval.py --score-only                         # re-score saved outputs, no API calls

Outputs go to results/: raw/<call>.txt (full Flowise reply), results.csv, scorecard.md.
Only the Python standard library is used.
"""
import argparse
import csv
import json
import os
import re
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
RULES = [f"R{i}" for i in range(1, 11)]
RULE_NAMES = {
    "R1": "Debt collector disclosure", "R2": "Third-party disclosure", "R3": "Call time",
    "R4": "Call frequency (7-in-7)", "R5": "Stop-calling / workplace requests", "R6": "Attorney representation",
    "R7": "Disputed debt", "R8": "Bankruptcy", "R9": "False or threatening statements", "R10": "Hardship",
}


def call_flowise(url, flow_id, api_key, question, timeout=300):
    req = urllib.request.Request(
        f"{url.rstrip('/')}/api/v1/prediction/{flow_id}",
        data=json.dumps({"question": question}).encode(),
        headers={"Content-Type": "application/json", **({"Authorization": f"Bearer {api_key}"} if api_key else {})},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        body = json.loads(r.read().decode())
    parts = [body.get("text") or ""]
    for step in body.get("agentReasoning") or []:  # multi-agent flows also return each worker's messages
        for msg in step.get("messages") or []:
            parts.append(str(msg))
    return "\n\n".join(p for p in parts if p)


def parse(text):
    """Pull the structured block out of the reply. Returns dict or None."""
    blocks = re.findall(r"=== AUDIT RESULT ===(.*?)=== END ===", text, re.S)
    if not blocks:
        return None
    b = blocks[0]

    def field(name):
        m = re.search(rf"^\s*{name}\s*:\s*(.+)$", b, re.M)
        return m.group(1).strip() if m else ""

    viol = field("VIOLATIONS")
    found = sorted(set(re.findall(r"\bR(?:10|[1-9])\b", viol)), key=lambda r: int(r[1:]))
    score = re.search(r"\d+", field("RISK_SCORE"))
    return {
        "overall": field("OVERALL").upper().split()[0] if field("OVERALL") else "",
        "risk": int(score.group()) if score else None,
        "violations": found,
        "escalate": field("ESCALATE_TO_HUMAN").upper().startswith("Y"),
        "reason": field("ESCALATION_REASON"),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default=os.environ.get("FLOWISE_URL", "http://localhost:3000"))
    ap.add_argument("--flow-id", default=os.environ.get("FLOWISE_FLOW_ID"))
    ap.add_argument("--api-key", default=os.environ.get("FLOWISE_API_KEY"))
    ap.add_argument("--calls", default=os.path.join(HERE, "test_calls"))
    ap.add_argument("--key", default=os.path.join(HERE, "answer_key.csv"))
    ap.add_argument("--out", default=os.path.join(HERE, "results"))
    ap.add_argument("--only", help="comma-separated call IDs to run")
    ap.add_argument("--sleep", type=float, default=1.0, help="seconds between calls")
    ap.add_argument("--score-only", action="store_true", help="skip API calls and score saved outputs")
    a = ap.parse_args()

    key = {r["call_id"]: r for r in csv.DictReader(open(a.key))}
    ids = sorted(key)
    if a.only:
        ids = [i.strip() for i in a.only.split(",") if i.strip() in key]
    raw_dir = os.path.join(a.out, "raw")
    os.makedirs(raw_dir, exist_ok=True)

    if not a.score_only:
        if not a.flow_id:
            ap.error("--flow-id is required (or set FLOWISE_FLOW_ID), unless you use --score-only")
        for i, cid in enumerate(ids, 1):
            question = open(os.path.join(a.calls, cid + ".txt")).read()
            t0 = time.time()
            try:
                text = call_flowise(a.url, a.flow_id, a.api_key, question)
            except urllib.error.HTTPError as e:
                text = f"ERROR HTTP {e.code}: {e.read().decode(errors='replace')[:500]}"
            except Exception as e:  # network errors, timeouts
                text = f"ERROR: {e}"
            open(os.path.join(raw_dir, cid + ".txt"), "w").write(text)
            print(f"[{i}/{len(ids)}] {cid} done in {time.time() - t0:.0f}s")
            time.sleep(a.sleep)

    rows, tp, fp, fn = [], {r: 0 for r in RULES}, {r: 0 for r in RULES}, {r: 0 for r in RULES}
    verdict_right = parsed_ok = 0
    for cid in ids:
        path = os.path.join(raw_dir, cid + ".txt")
        if not os.path.exists(path):
            continue
        exp = [v for v in key[cid]["expected_violations"].split(";") if v]
        res = parse(open(path).read())
        got = res["violations"] if res else []
        parsed_ok += bool(res)
        for r in RULES:
            if r in exp and r in got:
                tp[r] += 1
            elif r in got:
                fp[r] += 1
            elif r in exp:
                fn[r] += 1
        exp_overall = "FAIL" if exp else "PASS"
        got_overall = (res or {}).get("overall") or ("FAIL" if got else "PASS")
        verdict_right += got_overall == exp_overall
        rows.append({
            "call_id": cid, "expected": ";".join(exp) or "none", "found": ";".join(got) or "none",
            "missed": ";".join(r for r in exp if r not in got), "false_alarms": ";".join(r for r in got if r not in exp),
            "expected_overall": exp_overall, "found_overall": got_overall,
            "risk_score": (res or {}).get("risk"), "escalate": (res or {}).get("escalate"),
            "parsed": bool(res), "notes": key[cid]["notes"],
        })

    if not rows:
        print("No saved outputs to score yet.")
        return
    with open(os.path.join(a.out, "results.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    planted = sum(tp.values()) + sum(fn.values())
    caught, alarms = sum(tp.values()), sum(fp.values())
    lines = [
        "# Collections Compliance Auditor: test results", "",
        f"- Calls scored: {len(rows)} (reports parsed: {parsed_ok})",
        f"- PASS/FAIL verdict correct: {verdict_right} of {len(rows)} ({verdict_right / len(rows):.0%})",
        f"- Planted violations caught: {caught} of {planted} ({(caught / planted if planted else 0):.0%})",
        f"- False alarms (flagged but not planted): {alarms}", "",
        "| Rule | Planted | Caught | Missed | False alarms |", "|---|---|---|---|---|",
    ]
    for r in RULES:
        lines.append(f"| {r} {RULE_NAMES[r]} | {tp[r] + fn[r]} | {tp[r]} | {fn[r]} | {fp[r]} |")
    misses = [x for x in rows if x["missed"] or x["false_alarms"]]
    if misses:
        lines += ["", "## Calls to review", ""]
        lines += [f"- {x['call_id']}: missed {x['missed'] or 'nothing'}; false alarms {x['false_alarms'] or 'none'} ({x['notes']})"
                  for x in misses]
    open(os.path.join(a.out, "scorecard.md"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines[:6]))
    print(f"\nFull scorecard: {os.path.join(a.out, 'scorecard.md')}")


if __name__ == "__main__":
    main()
