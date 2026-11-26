# 03 - Structure, Materials, Fabrication & Cost

Status: research draft 2026-11. Web evidence was thin (search returned listings, not specs); items marked **[calc]** are my own hand calcs, **[est]** are estimates to verify with a live quote, **[verify]** need the primary source.

## 1. Tube options and section properties
Walls: 11 ga = 3.0 mm (0.120"), 7 ga = 4.5 mm (0.188"). Nominal 2" = 50.8 mm. Square-corner idealisation (real corner radii add ~3-5% to I). Steel E = 200 GPa, 7.85 g/cm3. Strong axis x = bending about the wide face.

| Profile | A (mm2) | kg/m | Ix (cm4) | Sx (cm3) | Iy (cm4) | Sy (cm3) |
|---|---|---|---|---|---|---|
| 2x2 x 11ga | 574 | 4.5 | 21.9 | 8.6 | 21.9 | 8.6 |
| 2x3 x 11ga | 726 | 5.7 | 58.1 | 15.3 | 30.7 | 12.1 |
| 3x3 x 11ga | 878 | 6.9 | 78.6 | 20.6 | 78.6 | 20.6 |
| 2x3 x 7ga | 1062 | 8.3 | 81.6 | 21.4 | ~43 | ~17 |
| 3x3 x 7ga | 1290 | 10.1 | 111 | 29.1 | 111 | 29.1 |
| 80x80 Al T-slot (heavy, 6063-T5) | ~2000 | ~5.5-8 | ~90-110 [verify vendor] | ~25 | same | ~25 |
| 1.25" OD x 0.25" wall pull-up bar (DOM/A513) | 520 | 4.1 | 4.3 | 2.7 | - | - |

All [calc] except aluminium (catalogue range). Notes:
- 2x3 11ga is the sweet spot: 2.65x the Ix of 2x2 for 27% more mass. 3x3 11ga adds only 35% Ix over 2x3 for 21% more mass, but a square tube has no weak axis, which suits a freestanding rack loaded in both directions.
- Aluminium 80x80: E = 70 GPa so EI is ~1/3 of steel for the same I; yield 110-150 MPa [verify]. Cost ~USD 35-60/m [est] vs ~USD 15-25/m for steel 2x3. Rejected for primary uprights; fine for the carriage guide or display mounts. T-slot gives continuous (not 1"-pitch) height adjustment, which is its real advantage.
- Hole patterns: budget racks use 5/8" holes on 2" centres (2x3 11ga, e.g. Titan T-3, Rogue R-3). Premium racks use 1" Westside spacing near the bench zone (elitefts, Rogue Monster). Holes cut the strong-axis flange; each 5/8" hole removes ~16% of a 3" face's S locally. Keep holes on the 3" faces, and ride carriages on the unholed 2" faces.

## 2. Steel, welding, bolting, fabrication
- **Grades**: ASTM A500 Gr B: Fy 290 MPa (46 ksi) formed rectangular, Fu 400 MPa. Gr C: Fy 345 MPa, Fu 427 MPa. EN 10219 S235J0H: 235/360 MPa; S355J2H: 355/470 MPa. Budget racks are typically A500 B or unspecified "11ga" cold-rolled tube (check mill cert; some are Fy ~ 250 MPa). Allowable (ASD, AISC) bending 0.66 Fy: ~190 MPa for Gr B; I recommend 0.5 Fy (~145 MPa) given dynamic use and hole stress concentrations.
- **Bolted vs welded**: Bolted is DIY-friendly, ships flat, tolerates hole error. Use M12 8.8 or 1/2"-5/8" Grade 5/8 bolts at joints, M16 8.8 (proof ~ 580 MPa, tensile area 157 mm2 -> ~91 kN proof) or 5/8" Gr 8 for upright-to-base. Bolted joints need gussets/stiff base brackets to reach frame racking stiffness; welded 3x3 is stiffer. Welding needs a MIG/TIG welder or a shop (USD 60-100/hr [est]) and a flat jig; distortion of 11ga thin wall is a real risk.
- **Hole/cut services**: Laser tube cutting gives hole accuracy a drill press cannot (hole pitch tolerance ~ +-0.2 mm vs +-1 mm hand-drilled). SendCutSend lists A500 and A513 tube and a USD 39 minimum order, but its tube page currently says capacity is limited/not accepting new orders ([source](https://sendcutsend.com/services/tube-cutting/)); one tube example showed USD 19.51 each for a 6" piece of 1.5x0.065 tube ([source](https://sendcutsend.com/price-match)). Expect USD 40-120 per 2.2 m upright with ~40-70 holes from a local tube laser shop [est]. Cheaper DIY route: drill-press jig with 5/8" step bit, ~1-2 h per upright.
- **Powder coat**: USD 150-400 for a rack-sized batch, 2-3 week turnaround [est]; DIY spray enamel ~USD 60. Mask hole interiors/threads and pin-contact faces, or specify a thicker textured coat (wears less visibly).

## 3. Load cases and safety factors
- **Standard**: EN ISO 20957-1:2024 (general) and -2 (strength equipment) apply; static load test is clause 6.3 of Part 2 (confirmed existence via [DIN contents](https://www.din.de/de/mitwirken/normenausschuesse/nasport/veroeffentlichungen/wdc-beuth:din21:386654742/toc-3588300/download)); the exact multiplier (I recall ~1.5x max design load for weight-bearing, 1.2-2x variants) is **[verify]**, I could not access the clause text. Racks are not "machines" under it neatly, so use it as a methodology, not certification.
- **Market ratings**: Titan T-3 (2x3 11ga) rackable capacity 1,100 lb (~500 kg), ~USD 520-650 sale ([source](https://titan.fitness/products/t-3-series-power-rack-82-24)); Rogue R-3 2x3 11ga ~USD 870 (Nov 2026, [source](https://frontdeskreview.com/product/power-racks/rogue-r-3-bolt-together/)); Rogue RM-3 3x3 11ga ~USD 1,378-1,520 ([source](https://roguefitness.com/rm-3-bolt-together-monster-rack-2-0)). Typical 3x3 racks rate 1,000-1,500 lb.
- **Design loads (proposed)**: rated bar load 300 kg (home user; below commercial 450-680). Ultimate design = 2.0 x rated x 2.0 dynamic = 1200 kg-force (~11.8 kN) on a pair of J-cups/arms at the worst position; test target 1.5x rated static (4.4 kN) without permanent set as a sanity check.
- **Safety-arm drop** [calc]: 227 kg (500 lb) from 0.30 m onto two arms: energy 670 J; with 5 mm UHMW/steel deflection, peak force ~ 20-30 kN total if rigid, i.e. 10-15 kN per arm, so design arms for an impact factor >=3 on 2.2 kN/arm.
- **Hook plates**: 8-10 mm A36/AR steel laser-cut, or 3x3 7ga tube arms; UHMW liner 6 mm on bar contact; J-cup bolts through two holes (shear on two 12-16 mm pins; M16 8.8 single shear ~ 63 kN).
- **Pull-up bar** [calc]: 1.25" x 0.25" wall, 1.0 m span, 200 kg dynamic (2 x 100 kg user, say 2.0 kN centre load): M = PL/4 = 500 N.m; S = 2.7 cm3; sigma ~ 183 MPa, SF 1.6 on Gr B steel. Marginal, so use 1.25" solid or DOM (Fy 380 MPa+) or shorten span with a mid-brace; deflection d = PL^3/(48EI) = 2000x1e9/(48x2e5x4.3e4) = 4.8 mm, fine. Fixed to uprights with 3x3 face plates.

## 4. Stability under cable pulls
Worst case: two cables, 1,000 N each, horizontal outward at 2.0 m height, same direction: overturning moment M = 2 x 1,000 x 2.0 = 4,000 N.m. With SF 1.5: 6,000 N.m [calc].
- Resisting by weight alone, footprint depth D = 1.2 m (pivot at half-depth 0.6 m): W = 6,000/0.6 = 10 kN = 1,020 kg. Not feasible.
- With a 1.5 m deep base (feet extended) and 150 kg frame + 100 kg plates on horns (2.45 kN): rear anchor uplift = (6,000 - 2,450 x 0.75)/1.5 = ~2.8 kN total, or ~1.4 kN per rear anchor corner; use 4 x M12 wedge anchors (each >5 kN tensile in 25 MPa concrete) or a bolted 18-mm plywood/lag-screwed platform with 2 sheets, ~100 kg.
- Practical rule: cable pull at height must be considered, but a 1,000 N pull is peak (motor stall); user-loaded runs typically 200-500 N. Still design for stall.
- Resisting vertical downward cable component (pulleys on carriage run down to the machine) adds stabilizing; ignore for baseline.
- Freestanding fallback: weight-horn plates (2x 100 kg), long feet (1.5-1.8 m depth front-to-back), and detect tilt/force with load cell or IMU and cap motor torque.

## 5. Pulley carriages
- Sliding trolley wrapping the upright's unholed faces: 3 mm steel plate U-channel with 6-10 mm UHMW pads (~USD 8/m sheet), clearance 0.5 mm; pads on 4 faces avoid rattle. Alternative: V-groove or flat rollers (e.g., 40 mm polyurethane skateboard-style bearings) for lower friction (carriage drag matters for cable force sensing).
- Height adjust: spring pop-pin (12-16 mm hardened pin, shear > 10 kN) engaging the 5/8" upright holes, plus a gas-spring or counterweight option. Add a sensored carriage position (hall switch on holes or linear encoder).
- Sheaves: 80-120 mm glass-filled nylon or aluminium, 6201 (12x32x10, dynamic 6.8 kN) or 6203 (17x40x12, 9.5 kN) sealed bearings; minimum sheave:cable ratio >= 20:1 for 4 mm 7x19 rope (80 mm). 6201 ok for 1 kN (2 kN on pulley); use 6203 for margin.
- Swivel pulley: forged swivel eye with 12 mm pin (~SWL 800+ kg), cable guard to avoid derailment.

## 6. Build vs buy (frame only, 2x3 11ga, ~2.2 m tall)
| Route | Cost | Notes |
|---|---|---|
| Buy Titan T-3 (2x3 11ga, 5/8" holes) | ~USD 520-650 | 186 lb; mod for carriage, add holes; warranty |
| Buy Rogue R-3 | ~USD 870 | better fit/finish, Westside variants |
| Buy 3x3 (RM-3 Monster) | ~USD 1,380-1,520 | overbuilt, heavy |
| Build, steel service centre + drill | ~USD 450-700 | ~25 m tube x 5.7 kg/m = 143 kg x ~USD 1.5-2.5/kg [est]; + hardware USD 80-150 |
| Build + laser holes + powder coat | ~USD 1,000-1,500 | highest quality, most custom |
Sourcing: local steel service centre (Metals Depot, Online Metals, Ryerson) 11ga A500 2x3: ~USD 90-130 per 20 ft stick [est]; cut-to-length costs extra. Budget-rack mods win on cost; build wins when we need non-standard height (2.2 m), integrated rails for carriages and unholed faces.

## Recommended baseline + alternatives
- **Baseline**: 4 uprights 2x3 x 11ga A500 Gr B, 2,200 mm, 5/8" holes at 2" pitch (1" Westside in the 300-1,200 mm bench zone, laser-cut), holes on 3" faces, carriages on 2" faces. Base: 2x3 11ga rails, 1.5 m deep x 1.2 m wide, bolted M16 8.8 with gusset plates. Top: 2x3 crossmembers + 1.25" pull-up bar. Powder coat. Frame cost ~USD 800-1,100 built / ~USD 600 bought and modified. 2x3 7ga alternative is unnecessary below 400 kg rated.
- **Alternative A**: buy Titan T-3 (~USD 520-650), add 2 carriages + base extension; cheapest.
- **Alternative B**: 3x3 11ga for stiffer, symmetric uprights (+USD 250-350).
- **Alternative C**: 80x80 aluminium T-slot frame (USD ~35-60/m) for easy modularity; only for non-barbell use.

## Design requirements derived
- REQ-01: Uprights shall be A500 Gr B (or EN S355J2H) 2x3 x 3.0 mm (min Fy 290 MPa) with mill cert; height 2,200 mm max.
- REQ-02: Rated barbell load 300 kg; ultimate design 4x rated (1,200 kg-f) on J-cups/arms; no permanent set at 1.5x rated.
- REQ-03: Safety arms shall survive a 227 kg drop from 0.30 m with impact factor >= 3; 8-10 mm hook plate, 6 mm UHMW liner.
- REQ-04: Pull-up bar >= 1.25" OD x 0.25" wall or solid, span <= 1.0 m or braced; stress <= 0.5 Fy at 2.0 kN centre load.
- REQ-05: Anti-tip: design for 2 x 1,000 N horizontal at 2.0 m (4 kN.m, SF 1.5); require base depth >= 1.5 m and anchors rated >= 5 kN tension each, or platform >= 100 kg.
- REQ-06: Structural joints M16 8.8 or 5/8" Gr 8 with lock washers/ nyloc, torque checked; base gussets in 6 mm plate.
- REQ-07: Carriage on unholed faces, UHMW pads, pop-pin >= 12 mm hardened, slide clearance <= 0.5 mm; lock indicated by sensor.
- REQ-08: Sheaves >= 80 mm, sealed 6203 bearings, cable guards, swivel eye SWL >= 800 kg.
- REQ-09: Frame deflection at top < 10 mm under 1 kN lateral (racking); verify by FEA/test.
- REQ-10: Powder coat, masked contact faces; moderate cable-force sensor access on carriage for loads.
- REQ-11: Estimated frame budget <= USD 1,100 (built) or <= USD 700 (bought, modified); control cost via BOM.

Sources: [Titan T-3](https://titan.fitness/products/t-3-series-power-rack-82-24), [Rogue R-3 pricing](https://frontdeskreview.com/product/power-racks/rogue-r-3-bolt-together/), [Rogue RM-3](https://roguefitness.com/rm-3-bolt-together-monster-rack-2-0), [SendCutSend tube](https://sendcutsend.com/services/tube-cutting/), [DIN ISO 20957 TOC](https://www.din.de/de/mitwirken/normenausschuesse/nasport/veroeffentlichungen/wdc-beuth:din21:386654742/toc-3588300/download).
