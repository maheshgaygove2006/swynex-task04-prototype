"""Simulated sensor monitor (synthetic data, no hardware). Standard library only.
Usage: python src/monitor.py INPUT.csv OUTPUT.csv
"""
import csv, sys
from datetime import datetime

FIELDS = ["sample_id", "timestamp", "sensor", "value", "threshold", "status"]
PINS = {"voltage": "GPIO34", "current": "GPIO35", "temperature": "GPIO32"}  # virtual
LIMITS = (0, 100)  # assumed simulation range for value and threshold
OUT = FIELDS + ["virtual_pin", "result", "led", "reason"]


def check(row, seen):
    missing = [f for f in FIELDS if not (row.get(f) or "").strip()]
    if missing:
        return "missing: " + " ".join(missing)
    if row["sample_id"] in seen:
        return "duplicate sample_id"
    if row["sensor"] not in PINS:
        return "unknown sensor"
    try:
        datetime.strptime(row["timestamp"], "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        return "bad timestamp"
    for f in ("value", "threshold"):
        try:
            n = float(row[f])
        except ValueError:
            return f + " is not a number"
        if not LIMITS[0] <= n <= LIMITS[1]:
            return f + " outside 0-100"
    return ""


def run(src, dst):
    with open(src, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        header, rows = reader.fieldnames or [], list(reader)
    if rows and set(FIELDS) - set(header):
        raise SystemExit("ERROR: header is missing required columns")
    seen, out = set(), []
    for row in rows:
        reason = check(row, seen)
        seen.add(row.get("sample_id"))
        if reason:
            result, led = "REJECTED", ""  # no decision; input is kept as it was
        elif float(row["value"]) > float(row["threshold"]):
            result, led = "ALERT", "ON"
        else:
            result, led = "NORMAL", "OFF"
        out.append({**{f: row.get(f) for f in FIELDS},
                    "virtual_pin": PINS.get(row.get("sensor"), ""),
                    "result": result, "led": led, "reason": reason})
    with open(dst, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, OUT)
        w.writeheader()
        w.writerows(out)
    count = {k: sum(r["result"] == k for r in out) for k in ("NORMAL", "ALERT", "REJECTED")}
    if not out:
        print("NO DATA: input has no records")
    print(f"records={len(out)} " + " ".join(f"{k}={v}" for k, v in count.items()))
    return out, count


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    run(sys.argv[1], sys.argv[2])
