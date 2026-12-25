"""Runs T01-T03, writes outputs, logs and validation-results.csv."""
import csv, io, contextlib, pathlib
from monitor import run, FIELDS

root = pathlib.Path(__file__).resolve().parent.parent
base = {"sample_id": "SYN-T", "timestamp": "2026-01-03T00:00:00Z", "sensor": "voltage",
        "value": "42", "threshold": "60", "status": "open"}


def make(name, rows):  # labelled synthetic test inputs
    p = root / "input" / name
    with open(p, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, FIELDS)
        w.writeheader()
        w.writerows(rows)
    return p


empty = make("synthetic_empty.csv", [])
missing = make("synthetic_missing.csv", [{**base, "sample_id": "SYN-T02", "value": ""}])
bad = make("synthetic_violation.csv", [{**base, "sample_id": "SYN-T03", "value": "150"}])

cases = [
    ("T01", "Normal input", [(root / "input/practice-data.csv", "T01_output.csv")],
     "records=24; 0 rejected; ALERT when value > threshold"),
    ("T02", "Missing or empty input", [(empty, "T02a_output.csv"), (missing, "T02b_output.csv")],
     "Empty file: NO DATA; blank value: REJECTED (missing: value), not replaced"),
    ("T03", "Constraint violation", [(bad, "T03_output.csv")],
     "value=150 REJECTED (value outside 0-100); no LED decision"),
]
results = []
for tid, title, runs, expected in cases:
    log, got = io.StringIO(), []
    with contextlib.redirect_stdout(log):
        for src, dst in runs:
            print(f"$ monitor.py input/{src.name} output/{dst}")
            got.append(run(src, root / "output" / dst))
    (root / "evidence" / f"{tid}.log").write_text(log.getvalue(), encoding="utf-8")
    if tid == "T01":
        out, c = got[0]
        ok = len(out) == 24 and c["REJECTED"] == 0 and all(
            (r["result"] == "ALERT") == (float(r["value"]) > float(r["threshold"])) for r in out)
        seen = f"records={len(out)}; NORMAL={c['NORMAL']}; ALERT={c['ALERT']}; REJECTED={c['REJECTED']}"
    elif tid == "T02":
        a, b = got[0][0], got[1][0]
        ok = a == [] and b[0]["reason"] == "missing: value" and b[0]["value"] == ""
        seen = f"Empty: records={len(a)}, NO DATA; blank: {b[0]['result']} ({b[0]['reason']})"
    else:
        r = got[0][0][0]
        ok = r["result"] == "REJECTED" and r["reason"] == "value outside 0-100" and r["led"] == ""
        seen = f"{r['result']} ({r['reason']}); LED blank"
    results.append({"test_id": tid, "test_case": title, "expected": expected, "observed": seen,
                    "pass_fail": "PASS" if ok else "FAIL",
                    "evidence": f"evidence/{tid}.log; " + "; ".join("output/" + d for _, d in runs)})

with open(root / "evidence/validation-results.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, list(results[0]))
    w.writeheader()
    w.writerows(results)
for r in results:
    print(r["test_id"], r["pass_fail"], "-", r["observed"])
