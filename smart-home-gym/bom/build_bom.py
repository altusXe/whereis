#!/usr/bin/env python3
"""FORGE-1 Bill of Materials generator.

Writes BOM.csv, BOM.xlsx (live formulas for extended cost / subtotals / contingency) and BOM.md.
Selection rule for every line: the *cheapest option that still meets the architecture requirement*
(ARCHITECTURE.md v3 §10 governs); a cheaper-but-rejected and a better-but-pricier alternative are
recorded so the trade is visible.

Price status:  SOURCED   = seen in research/05-06 sourcing snapshots (2026-11-26, not live)
               ESTIMATE  = engineering estimate / typical marketplace price, needs a quote
Prices in USD (GBP converted at 1.27). Shipping, tax and tools you already own are excluded.
"""
import csv
import json
import os

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
CAD = os.path.join(HERE, "..", "cad", "out", "parts.json")

# (id, subsystem, item, specification, qty, unit, unit_usd, low, high, status, source,
#  chosen_because, cheaper_rejected, better_alternative)
B = []


def add(*row):
    B.append(row)


S = "research/06-sourcing-mechanical.md"
D = "research/05-sourcing-drives.md"
# ---------------------------------------------------------------- A. Frame & rack
add("A01", "Frame", "Budget 4-post power rack, 2x3 in 11 ga", "82 in (2083 mm) height, 48 in depth class, 11/16 in holes, Westside spacing, incl. J-cups + pull-up bar; e.g. Titan T-3 82 in",
    1, "ea", 480, 439, 689, "SOURCED", S + " (Titan T-3 $439-689)",
    "Cheapest 2x3 11 ga 4-post found; meets SR-03 300 kg with margin (rated ~450-500 kg)",
    "REP PR-1100 $380 - 14 ga 2x2, fails SR-03/§3.1", "Rogue R-3 / RM-3 (better QC, $870-1,500)")
add("A02", "Frame", "Strap safeties for 2x3 rack (pair)", ">= 1,000 lb (450 kg) per strap, nylon, 48 in depth", 1, "pair", 120, 60, 180, "ESTIMATE", S + " (Synergee $60 = 750 lb/pair: too weak)",
    "Energy-absorbing per SR-04", "Synergee $60/pair - 750 lb per pair, below SR-04", "Sorinex/Iron Bull 10,000 lb straps (~$200)")
add("A03", "Frame", "Cable column tube, 2x3 in 11 ga A500", "2 x 2134 mm cut from one 24 ft stick (rest = spares/knee hold-down)", 1, "stick", 114, 100, 140, "SOURCED", S + " (Steel Supply LP $4.74/ft, 24 ft)",
    "Same section as rack -> same hardware", "2x2 11 ga - fails column bending (calc)", "Laser-cut holes by tube shop (+$60-120)")
add("A04", "Frame", "Laser-cut steel plate kit", "Head top plates + cheeks (6 mm), column feet (10 mm), carriage C-sleeves (3 mm, folded), gap arms (6 mm), pod bases/cheeks/saddles/tie plates (6-8 mm); DXF from CAD",
    1, "kit", 260, 180, 380, "ESTIMATE", "online laser + bend service quote",
    "Folded/laser parts avoid welding skills", "Hand-cut from flat bar - poor fit, more labour", "Welded & powder-coated by a fab shop (+$300)")
add("A05", "Frame", "Structural hardware", "M16x120 8.8 bolts + nyloc + hardened washers (x24), crush sleeves 21.3x3.2 tube (x24), M10/M8/M6 assortment",
    1, "set", 85, 60, 120, "ESTIMATE", "hardware store / McMaster class",
    "Snug-tight + crush sleeves per §3.1", "-", "Stainless (no benefit indoors)")
add("A06", "Frame", "Floor anchors", "4 x M10 wedge (concrete) or 4 x M10 lag + washer (timber joists)", 1, "set", 15, 10, 25, "ESTIMATE", "hardware store",
    "SR-17 kit item", "-", "-")
add("A07", "Frame", "Paint for custom steel", "Zinc primer + enamel aerosol (x4)", 1, "set", 35, 25, 45, "ESTIMATE", "hardware store",
    "Cheapest durable finish for hidden parts", "-", "Powder coat ($150-400)")
# ---------------------------------------------------------------- B. Platform
add("B01", "Platform", "Plywood 18 mm (3/4 in), 4x8 ft sheet", "Base deck + top deck (rack interior + 480 mm apron), apron wings", 3, "sheet", 55, 45, 70, "ESTIMATE", "lumber yard",
    "Two layers per §10.4", "OSB - swells, splinters", "Baltic birch ($90/sheet)")
add("B02", "Platform", "Rubber stall mat 4x6 ft, 3/4 in (19 mm)", "Top surface (cut to 1108 x 1690 + wings)", 2, "ea", 55, 45, 70, "ESTIMATE", "farm supply store",
    "Cheapest dense rubber; spec allows 15-19 mm", "Foam tiles - unstable under barbell", "Vulcanised gym flooring ($150+)")
add("B03", "Platform", "Load cell, 200 kg bar/shear-beam type", "6 cells under top deck, each with 1.5 mm rubber hard-stop (bottoms at 150 %)", 6, "ea", 12, 8, 20, "ESTIMATE", S + " (50 kg 4-pack $20 - undersized per calc P-01)",
    "Rated per calc P-01..05", "4 x 50 kg half-bridge ($20) - overloaded 120-220 %", "Industrial IP67 shear beams ($40+ ea)")
add("B04", "Platform", "Load-cell ADC + wiring", "HX711 x2 (or ADS1234), shielded 4-core cable, junction box", 1, "set", 18, 12, 30, "SOURCED", S + " (HX711 $2.98)",
    "80 Hz occupancy/bodyweight is sufficient", "-", "ADS1234 24-bit 4ch ($15)")
# ---------------------------------------------------------------- C. Drivetrain (x2)
add("C01", "Drivetrain", "AC servo kit 1.5 kW, 110 mm flange", "110ST-M05030 class: 5 Nm rated / 15 Nm peak, 3000 rpm, 220 V 1-ph drive with analog +/-10 V torque mode, encoder A/B output, regen terminals, 3 m cables",
    2, "kit", 320, 260, 420, "ESTIMATE", D + " (1 kW kits $166-254; 1.5 kW scaled)",
    "Meets SR-09 set rating at 1.32x rated (§10.1)", "1 kW 80ST kit ($254) - overloads mid-set (iter-2 N1)", "STO-rated drive e.g. Leadshine EL8 class (+$250-350 per station)")
add("C02", "Drivetrain", "Planetary gearbox 5:1, 110 frame", "Helical, >= 60 Nm rated output, <= 15 arcmin, 110 mm servo input adapter, 25 mm keyed output", 2, "ea", 140, 100, 220, "ESTIMATE", "marketplace PLF/PLE110 class",
    "Lowest reflected inertia (~3 kg at rope) - replaces belt (§10.1)", "HTD-8M 22T:110T belt (~$310 per station, 22 kg inertia)", "Precision PLE (<= 8 arcmin, quieter, $300+)")
add("C03", "Drivetrain", "Jaw coupling 25-25 mm", "L/GR type, 92 Shore spider", 2, "ea", 18, 12, 30, "ESTIMATE", "marketplace", "Tolerates misalignment", "Rigid coupling - bearing overload", "Disc coupling ($60)")
add("C04", "Drivetrain", "Grooved spool, 6061 aluminium", "80 mm pitch dia, 24 wraps @ 6.5 mm helical groove, 108 mm flanges, 25 mm keyed bore, anchor hole + 2 x M6 clamp plate", 2, "ea", 95, 60, 150, "ESTIMATE", "local/online CNC turning quote",
    "Metal groove lands per S3-07", "3D-printed PETG sleeve ($15) - creep risk under 1.2 kN wraps", "Hard-anodised spool (+$30)")
add("C05", "Drivetrain", "Spool shaft 25 mm 1045, keyed", "300 mm, keyway both ends", 2, "ea", 22, 15, 35, "ESTIMATE", S + " (1045 25 mm ~$18/m + machining)", "-", "-", "-")
add("C06", "Drivetrain", "Flange bearing UCF205 (25 mm)", "2 per station on pod cheeks", 4, "ea", 12, 8, 32, "SOURCED", S + " (UCP205 $32 US retail; UCF205 marketplace ~$10)",
    "Sealed, self-aligning", "-", "NSK/SKF branded ($30+)")
add("C07", "Drivetrain", "Spool pressure roller", "UHMW 30 mm roller + 2 torsion springs + bracket", 2, "set", 14, 8, 20, "ESTIMATE", "DIY", "Prevents loose wraps after slack", "-", "-")
add("C08", "Drivetrain", "Pod cover + acoustic foam", "1 mm steel or 3 mm polycarbonate shell, 10 mm foam lining", 2, "ea", 40, 25, 60, "ESTIMATE", "DIY / laser kit", "Guarding + SR-18 noise", "-", "-")
add("C09", "Drivetrain", "Braking resistor 50 ohm 500 W, aluminium housed", "Mounted outside enclosure rear wall under perforated guard (SR-24)", 2, "ea", 25, 18, 95, "ESTIMATE", D + " (RS PRO 500 W ~GBP 75; marketplace ~$20-30)",
    "Sized per BR checks", "Drive-internal resistor only - overheats on long sets", "Branded resistor (RS/Festo $95+)")
# ---------------------------------------------------------------- D. Cable path (x2)
add("D01", "Cable path", "Rope, 5 mm 12-strand Dyneema SK75/78, coated", "10 m per station (8.3 m routed + spare); MBS >= 2,120 kg (Marlow D12 78 floor) -> 15.6x peak after splice", 20, "m", 1.95, 1.9, 2.6, "SOURCED", S + " (GBP 1.50/m on 100 m reel)",
    "Cheapest rope meeting SR-12", "Steel cable 5 mm - needs D:d >= 20, kinks", "Marlow D12 78 branded ($4/m)")
add("D02", "Cable path", "Sheave 90 mm OD nylon with bearing", "80 mm pitch dia (D:d 16); 6202-2RS acceptable (C = 7.65 kN vs 1.7 kN radial); 2 head + 1 guide per station", 6, "ea", 6, 4.7, 15, "SOURCED", S + " (GS Products GBP 3.69 ex VAT)",
    "Gym-grade and cheap", "-", "Aluminium sheaves ($20 ea)")
add("D03", "Cable path", "Swivel pulley, gym type", "360 deg swivel, 90 mm sheave, SWL >= 400 kg", 2, "ea", 18, 12, 30, "ESTIMATE", "marketplace", "Exit sheave", "-", "-")
add("D04", "Cable path", "UHMW-PE sheet 6 mm", "Carriage pads (8 per carriage) + fairlead", 1, "sheet", 20, 15, 30, "ESTIMATE", "plastics supplier", "-", "-", "-")
add("D05", "Cable path", "Pop-pin 16 mm, spring loaded, hardened", "Gym weight-stack/selector type, 16 mm pin in 17.5 mm hole", 2, "ea", 18, 12, 25, "ESTIMATE", S + " (Hydra M16 seat knob $18, fit unverified)", "-", "-", "-")
add("D06", "Cable path", "Rope duct, 1 mm galvanised sheet", "Tapered 176 -> 40 mm x 40 mm, 1.8 m, folded (x2)", 1, "set", 25, 15, 40, "ESTIMATE", "sheet metal shop / DIY", "Guards rising strand (N5)", "-", "-")
add("D07", "Cable path", "Handles + bumper balls + carabiners", "2 D-handles, 2 x 60 mm rubber stopper balls, 4 rated carabiners", 1, "set", 35, 25, 50, "ESTIMATE", "marketplace", "-", "-", "-")
add("D08", "Cable path", "Rope load cell, S-type 200 kg", "On head front-sheave pivot (lever 0.5 -> 86 kg at 1.2 kN), overload stop at 150 %", 2, "ea", 52, 40, 100, "SOURCED", S + " (DYLY-103 200 kg GBP 41)",
    "Independent force channel (SR-15, F16)", "Motor-current-only force - not independent", "Inline tension link ($150)")
add("D09", "Cable path", "Spool encoder AS5047P board + diametric magnet", "Redundant spool position (belt-free cross-check)", 2, "ea", 18, 15, 25, "SOURCED", S + " (DigiKey GBP 13.66)", "-", "-", "-")
add("D10", "Cable path", "Accessories: lat bar, row handle, ankle strap, knee hold-down", "Knee hold-down from A03 offcut + 2 foam rollers + 16 mm pin", 1, "set", 60, 40, 90, "ESTIMATE", "marketplace / DIY", "SR-22", "-", "-")
# ---------------------------------------------------------------- E. Electronics & safety
add("E01", "Electronics", "MCU board STM32G474 (Nucleo-G474RE)", "Supervisor: 1 kHz safety/control loop", 1, "ea", 16, 12, 20, "SOURCED", S + " (DigiKey $15.88; long lead time - alt WeAct G474 $12)", "-", "ESP32-S3 - weaker analog/timers", "Custom carrier PCB (v2)")
add("E02", "Electronics", "IO shield PCB (DAC +/-10 V diff out, ADS131M04, opto inputs, CT input)", "JLC-class 2-layer, 5 pcs + parts", 1, "set", 65, 45, 90, "ESTIMATE", "PCB fab quote", "-", "-", "-")
add("E03", "Electronics", "Raspberry Pi 5 4 GB + 27 W PSU + 64 GB card + case/fan", "Local server, PWA, BLE HR", 1, "set", 125, 110, 150, "SOURCED", S + " (Pi 5 4 GB $85-110, volatile)",
    "Runs UI/analytics locally", "Pi 4 - adequate but EOL pricing similar", "Jetson Orin Nano ($249) for on-device pose")
add("E04", "Electronics", "24 V 150 W DIN-rail SMPS", "MCU, sensors, safety relay, contactor coil", 1, "ea", 35, 25, 45, "ESTIMATE", "Mean Well HDR-150-24 class", "-", "-", "-")
add("E05", "Safety", "Dual-channel safety relay", "Cat 4 / PL e, 24 V DC, 2 NO (e.g. Pilz PNOZ s3 750103)", 1, "ea", 205, 95, 245, "SOURCED", D + " (PNOZ s3 GBP 161.50 RS UK)",
    "Genuine safety-rated part: no compromise on the stop path", "eBay 'PNOZ' $75 - unauthorised/unverified", "-")
add("E06", "Safety", "Contactor 3-pole 25 A, 24 V DC coil + aux NC (mirror)", "K1 mains to drives with read-back", 1, "ea", 75, 60, 300, "SOURCED", D + " (c3controls $59.50 + aux block)", "Cheapest DC-coil with mirror contact", "AC-coil contactor $30 - wrong coil", "Schneider LC1D (AUD 240+)")
add("E07", "Safety", "Phase-short DB contactor + 3 x 10 ohm 50 W resistors", "Only if chosen drive lacks internal dynamic brake (§10.5)", 2, "set", 45, 35, 60, "ESTIMATE", "marketplace", "Guarantees braking on Cat 0 stop", "-", "STO + internal-DB drive (see C01)")
add("E08", "Safety", "E-stop mushroom 2NC, 40 mm + enclosure", "1 on rack front-left upright, 1 wall/remote", 2, "ea", 15, 10, 25, "ESTIMATE", "Schneider/IDEC class", "-", "-", "-")
add("E09", "Safety", "Inductive pin sensors M12 PNP", "Carriage pop-pin engaged sensing", 2, "ea", 10, 6, 15, "ESTIMATE", "marketplace", "-", "-", "-")
add("E10", "Electrical", "RCBO Type F 30 mA, 16 A C-curve (US: 2-pole GFCI breaker / 240 V circuit)", "Dedicated circuit protection", 1, "ea", 55, 40, 90, "ESTIMATE", "electrical wholesaler", "Drive leakage tolerant", "Type AC RCD - nuisance trips/blind to DC", "Type B ($150)")
add("E11", "Electrical", "Mains EMI filter 20 A + current transformer (governor)", "CT -> MCU for §10.5 power governor", 1, "set", 35, 25, 50, "ESTIMATE", "marketplace", "-", "-", "-")
add("E12", "Electrical", "Steel enclosure IP54 400x300x160 + DIN rail + glands", "Electronics enclosure behind rear uprights", 1, "ea", 70, 50, 110, "ESTIMATE", "electrical wholesaler", "-", "Plastic box - no earthing/EMC", "-")
add("E13", "Electrical", "Wiring, terminals, fuses, ferrules, shielded signal cable, NTCs", "Complete loom", 1, "set", 85, 60, 120, "ESTIMATE", "-", "-", "-", "-")
add("E14", "UI", "User's phone/tablet (PWA)", "Baseline UI - no purchase", 1, "ea", 0, 0, 0, "ESTIMATE", "-", "Cheapest (SR-19)", "-", "15.6 in HDMI touchscreen ($150, optional O01)")
# ---------------------------------------------------------------- F. Consumables
add("F01", "Consumables", "Drill bits/step bits 17.5 mm, cutting fluid, threadlocker, cable ties", "For column holes & assembly", 1, "set", 40, 25, 60, "ESTIMATE", "-", "-", "-", "Drill-press jig hire")

OPTIONS = [
    ("O01", "Optional", "15.6 in 1080p HDMI touchscreen + VESA arm", 1, 150),
    ("O02", "Optional", "BLE heart-rate strap (GATT 0x180D)", 1, 60),
    ("O03", "Optional", "USB camera + Raspberry Pi AI HAT+ (Hailo-8L) for on-device pose", 1, 120),
    ("O04", "Optional", "STO-rated drive upgrade (per station, replaces C01 drive)", 2, 300),
    ("O05", "Optional", "120 V regions: 2 kVA 120->230 V step-up transformer (if no 240 V circuit)", 1, 160),
]

CONTINGENCY = 0.10

# ---------------------------------------------------------------- outputs
cols = ["ID", "Subsystem", "Item", "Specification", "Qty", "Unit", "Unit USD", "Ext USD", "Low USD (ea)", "High USD (ea)",
        "Price status", "Source", "Why chosen", "Cheaper option rejected", "Better/pricier alternative"]
rows = []
for r in B:
    (i, sub, item, spec, q, u, p, lo, hi, st, src, why, cheap, better) = r
    rows.append([i, sub, item, spec, q, u, p, round(q * p, 2), lo, hi, st, src, why, cheap, better])

subtot = {}
for r in rows:
    subtot[r[1]] = subtot.get(r[1], 0) + r[7]
base = sum(subtot.values())
low = sum(r[4] * r[8] for r in rows)
high = sum(r[4] * r[9] for r in rows)
total = base * (1 + CONTINGENCY)

with open(os.path.join(HERE, "BOM.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(cols)
    w.writerows(rows)
    w.writerow([])
    for o in OPTIONS:
        w.writerow([o[0], o[1], o[2], "", o[3], "ea", o[4], o[3] * o[4]])

# XLSX with live formulas
wb = Workbook()
ws = wb.active
ws.title = "BOM"
hdr = Font(bold=True, color="FFFFFF")
fill = PatternFill("solid", fgColor="2F3A4F")
ws.append(cols)
for c in range(1, len(cols) + 1):
    ws.cell(1, c).font = hdr
    ws.cell(1, c).fill = fill
    ws.cell(1, c).alignment = Alignment(wrap_text=True, vertical="center")
for k, r in enumerate(rows, start=2):
    ws.append(r)
    ws.cell(k, 8).value = f"=E{k}*G{k}"
last = len(rows) + 1
n = last + 2
ws.cell(n, 3, "Subtotals by subsystem").font = Font(bold=True)
for j, sub in enumerate(subtot, start=1):
    ws.cell(n + j, 3, sub)
    ws.cell(n + j, 8, f'=SUMIF(B2:B{last},C{n + j},H2:H{last})')
m = n + len(subtot) + 1
ws.cell(m, 3, "Base total").font = Font(bold=True)
ws.cell(m, 8, f"=SUM(H2:H{last})").font = Font(bold=True)
ws.cell(m + 1, 3, "Contingency rate")
ws.cell(m + 1, 8, CONTINGENCY)
ws.cell(m + 2, 3, "Contingency")
ws.cell(m + 2, 8, f"=H{m}*H{m + 1}")
ws.cell(m + 3, 3, "TOTAL incl. contingency").font = Font(bold=True)
ws.cell(m + 3, 8, f"=H{m}+H{m + 2}").font = Font(bold=True)
ws.cell(m + 4, 3, "Range (low/high, no contingency)")
ws.cell(m + 4, 8, f"=SUMPRODUCT(E2:E{last},I2:I{last})")
ws.cell(m + 4, 9, f"=SUMPRODUCT(E2:E{last},J2:J{last})")
widths = [6, 12, 34, 60, 5, 6, 9, 10, 9, 9, 10, 40, 34, 34, 34]
for c, wdt in enumerate(widths, start=1):
    ws.column_dimensions[get_column_letter(c)].width = wdt
for row in ws.iter_rows(min_row=2, max_row=last):
    for cell in row:
        cell.alignment = Alignment(wrap_text=True, vertical="top")
    for c in (7, 8, 9, 10):
        row[c - 1].number_format = '"$"#,##0.00'
for r in range(n, m + 5):
    ws.cell(r, 8).number_format = '"$"#,##0.00'
ws.cell(m + 1, 8).number_format = "0%"
ws.cell(m + 4, 9).number_format = '"$"#,##0.00'
ws.freeze_panes = "C2"

wo = wb.create_sheet("Options")
wo.append(["ID", "Group", "Item", "Qty", "Unit USD", "Ext USD"])
for k, o in enumerate(OPTIONS, start=2):
    wo.append([o[0], o[1], o[2], o[3], o[4]])
    wo.cell(k, 6, f"=D{k}*E{k}")
wo.column_dimensions["C"].width = 70

# mass sheet from CAD
if os.path.exists(CAD):
    pj = json.load(open(CAD))
    wm = wb.create_sheet("CAD masses")
    wm.append(["Part", "Group", "Material", "Mass kg (modelled)", "BBox X", "BBox Y", "BBox Z"])
    for p in pj["parts"]:
        wm.append([p["name"], p["group"], p["material"], p["mass_kg"], *p["bbox_mm"]])
    wm.column_dimensions["A"].width = 34
    env = pj["summary"]["envelope_mm"]
    mass_total = pj["summary"]["total_modelled_mass_kg"]
else:
    env, mass_total = None, None
wb.save(os.path.join(HERE, "BOM.xlsx"))

# Markdown summary
with open(os.path.join(HERE, "BOM.md"), "w") as f:
    f.write("# FORGE-1 — Bill of Materials (v3)\n\n")
    f.write("Generated by `bom/build_bom.py` → `BOM.xlsx` (live formulas), `BOM.csv`. Architecture: `architecture/ARCHITECTURE.md` (v3, §10 governs).\n\n")
    f.write("**Selection rule:** cheapest option that still meets the requirement; the rejected cheaper option and a better alternative are listed per line.\n")
    f.write("Prices: USD, snapshot 2026-11-26, excl. shipping/tax. `SOURCED` = seen in `research/05-06` (not live-checked); `ESTIMATE` = needs a quote.\n\n")
    f.write("| Subsystem | Subtotal (USD) |\n|---|---:|\n")
    for sub, v in subtot.items():
        f.write(f"| {sub} | {v:,.0f} |\n")
    f.write(f"| **Base total** | **{base:,.0f}** |\n| Contingency {int(CONTINGENCY * 100)} % | {base * CONTINGENCY:,.0f} |\n")
    f.write(f"| **Total incl. contingency** | **{total:,.0f}** |\n| Range (low – high, no contingency) | {low:,.0f} – {high:,.0f} |\n\n")
    n_s = sum(1 for r in rows if r[10] == "SOURCED")
    f.write(f"Lines: {len(rows)} ({n_s} SOURCED, {len(rows) - n_s} ESTIMATE).")
    if env:
        f.write(f" CAD envelope {env['W']} W × {env['D']} D × {env['H']} H mm; modelled mass ≈ {mass_total} kg.\n\n")
    f.write("\n## Line items\n\n| ID | Item | Qty | Unit $ | Ext $ | Status | Why / cheaper option rejected |\n|---|---|---:|---:|---:|---|---|\n")
    for r in rows:
        f.write(f"| {r[0]} | {r[2]} — {r[3]} | {r[4]} {r[5]} | {r[6]:,.2f} | {r[7]:,.0f} | {r[10]} | {r[12]}; rejected: {r[13]} |\n")
    f.write("\n## Optional add-ons (not in total)\n\n| ID | Item | Qty | Unit $ |\n|---|---|---:|---:|\n")
    for o in OPTIONS:
        f.write(f"| {o[0]} | {o[2]} | {o[3]} | {o[4]} |\n")

print(f"base {base:,.0f}  total+cont {total:,.0f}  range {low:,.0f}-{high:,.0f}")
for s_, v in subtot.items():
    print(f"  {s_:12s} {v:8,.0f}")
