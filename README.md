# Task 04: Document prototype (simulated sensor monitor)

All data is synthetic. No hardware was built or connected.

## Tools
Python 3 (standard library only).

## Run (from this folder)
    python src/run_tests.py
    python src/monitor.py input/practice-data.csv output/T01_output.csv
On some Linux/macOS systems use `python3`.

## Workflow: original to output
input/practice-data.csv -> src/monitor.py (validate, compare) -> output/T01_output.csv
The original is not edited. The output keeps the 6 input fields and adds virtual_pin, result, led, reason.

## Baseline and changes
The preceding task output was not used, so a small baseline was rebuilt from the supplied input, as the learning guide allows.

## Files
- docs/Prototype_Documentation.pdf: wiring, rules, tests, limitations
- input/: supplied files plus files named synthetic_*.csv made for testing
- output/: results for each test
- evidence/: test logs and validation-results.csv

## Assumptions and limitations
See sections 3 and 6 of the PDF.
