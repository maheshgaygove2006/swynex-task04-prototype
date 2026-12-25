"""Builds the wiring diagram and PDF. Needs reportlab and matplotlib."""
import csv, pathlib
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from reportlab.platypus import *
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.units import cm

root = pathlib.Path(__file__).resolve().parent.parent
fig, ax = plt.subplots(figsize=(9, 4))
def box(x, y, w, h, text):
    ax.add_patch(Rectangle((x, y), w, h, fill=False, lw=1.5))
    ax.text(x + w/2, y + h/2, text, ha="center", va="center", fontsize=9)
def wire(x1, x2, y, label):
    ax.annotate("", (x2, y), (x1, y), arrowprops=dict(arrowstyle="->"))
    ax.text((x1+x2)/2, y + .12, label, ha="center", fontsize=8)
for y, name, pin in [(3, "Voltage", "GPIO34"), (2, "Current", "GPIO35"), (1, "Temperature", "GPIO32")]:
    box(0, y-.3, 2.3, .6, name + " source\n(simulated)")
    wire(2.3, 4.5, y, pin)
box(4.5, .4, 2, 3.2, "ESP32 DevKit\n(virtual)")
wire(6.5, 8.2, 2, "GPIO2")
box(8.2, 1.7, 1.8, .6, "220 ohm + LED")
ax.plot([9.1, 9.1, 5.5, 5.5], [1.7, 0, 0, .4], color="black", lw=1)
ax.text(7.3, .08, "GND (common with simulated sources)", ha="center", fontsize=8)
ax.set_xlim(-.1, 10.1); ax.set_ylim(-.2, 3.8); ax.axis("off")
png = root / "docs/virtual_wiring.png"
fig.savefig(png, dpi=180, bbox_inches="tight")

S = getSampleStyleSheet()
P = lambda t, s="BodyText": Paragraph(t, S[s])
def table(data, widths):
    t = Table([[P(str(c)) for c in r] for r in data], colWidths=[w*cm for w in widths], repeatRows=1)
    t.setStyle(TableStyle([("GRID", (0,0), (-1,-1), .5, colors.grey), ("VALIGN", (0,0), (-1,-1), "TOP"),
                           ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#dce6f5"))]))
    return t
res = list(csv.DictReader(open(root / "evidence/validation-results.csv")))
story = [P("Prototype Documentation: Simulated Sensor Monitor", "Title"),
 P("Embedded Systems Internship, Task 04. All data is synthetic; nothing was physically deployed."),
 P("1. Purpose and data flow", "Heading2"),
 P("Read sensor records, validate them, compare value with threshold and set a virtual alarm LED. "
   "Flow: CSV input, validation, comparison, output CSV and test log. The model is a Python program on a PC."),
 P("2. Virtual wiring", "Heading2"), Image(str(png), width=16*cm, height=16*cm*plt.imread(png).shape[0]/plt.imread(png).shape[1]),
 table([["Signal","Virtual pin","Direction"],["Voltage","GPIO34","Input (ADC1)"],["Current","GPIO35","Input (ADC1)"],
        ["Temperature","GPIO32","Input (ADC1)"],["Alarm LED (220 ohm)","GPIO2","Output"],["Ground","GND","Common"]], [6,4,5]),
 P("This is a design drawing. It was not built or run in a circuit simulator."),
 P("3. Inputs and assumptions", "Heading2"),
 table([["Field","Example","Meaning / unit"],["sample_id","SAMPLE-0001","Unique text ID"],
        ["timestamp","2026-01-01T08:00:00Z","ISO 8601, UTC"],["sensor","voltage","voltage, current or temperature"],
        ["value","42","Number; unit not given in the data dictionary"],["threshold","60","Number; same unit as value"],
        ["status","open","Carried through unchanged"]], [3,4.5,7.5]),
 P("Assumed rules: all six fields are required; value and threshold lie from 0 to 100; sample_id is unique. "
   "ALERT (LED ON) when value &gt; threshold; otherwise NORMAL (LED OFF), including when equal. "
   "Invalid rows are REJECTED with a reason, get no LED decision and are never filled in. "
   "In the output, led is a per-record result, not the state of one LED over time."),
 P("4. Setup and reproduction", "Heading2"),
 P("Install Python 3, open the project folder and run: python src/run_tests.py. It recreates the test inputs, "
   "outputs, logs and results table. The simulation uses the standard library only."),
 P("5. Validation", "Heading2"),
 table([["ID / case","Expected","Observed","Result","Evidence"]] +
       [[r["test_id"]+" "+r["test_case"], r["expected"], r["observed"], r["pass_fail"],
         r["evidence"].replace("; ", "<br/>")] for r in res], [2.6,3.8,3.6,1.5,4.5]),
 P("6. Limitations", "Heading2")]
story += [P("• " + t) for t in [
 "No physical board, sensors, LED or wiring; electrical behaviour is untested.",
 "Python model only: no ESP32 firmware, ADC sampling, timing or interrupts.",
 "Values are unitless, so there is no sensor calibration or ADC scaling.",
 "A real ESP32 ADC pin accepts only a limited voltage (about 0 to 3.3 V). Real voltage, current and temperature sensors would need signal conditioning.",
 "No hysteresis or filtering, so a real alarm could flicker near the threshold.",
 "The status field does not affect the alert decision.",
 "The three test cases do not cover every validation rule."]]
SimpleDocTemplate(str(root / "docs/Prototype_Documentation.pdf"), leftMargin=2*cm, rightMargin=2*cm).build(story)
