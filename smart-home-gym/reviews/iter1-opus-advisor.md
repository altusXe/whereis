# FORGE-1 v1 — Advisor Design Review (iter 1)

Scope: ARCHITECTURE.md v1 + research 01–04. The calculations are my own hand checks. [est] marks an estimate to verify against a datasheet.

## (a) Verdict

**Not ready to freeze.** The frame is over-strength. The real risks are in the rope/spool/drive chain (fleet angle, drive current, belt, slack). The safety concept assumes STO behaviour that the ODrive S1 does not have. The v1 BOM comes to about USD 5.3–5.6k, against a USD 3.5k target.

## (b) Findings

**F1 CRITICAL: Fleet angle.** The 190 mm spool puts the rope ±95 mm off centre, and the floor sheave is about 350 mm away, giving **15°**. The limit of 1.5° (2.5° for a grooved drum) needs 3.6 m (2.2 m). The rope will climb the grooves.
*Fix:* fit a passive sliding fairlead sheave on 2× Ø12 rods with ≥ 200 mm travel at the spool, or a 7 mm/rev level-wind. Also cut the spool to ≤ 144 mm (F6).

**F2 CRITICAL: The drive is undersized.** Estimated Kt for a 48 V/1 kW/3000 rpm PMSM:
- From back-EMF at 0.85·Vbus/√3: ≤ 0.16 Nm/A_rms.
- From typical data (3.18 Nm/25 A): about 0.125 Nm/A_rms.

So 9.55 Nm peak needs 76 A_rms = **108 A phase peak**, and the 785 N set needs 62 A_pk for 40 s. The S1 gives 80 A_pk/40 A [est]. That caps the rope at ≈ 1.0–1.1 kN peak and **≈ 500 N continuous**. The 17-bit servo encoders are usually proprietary serial, which ODrive cannot read.
*Fix:* use an ODrive Pro (120 A_pk, 1.5 kN), or a 2000 rpm winding (Kt ≈ 0.19) at 5:1, or AC kits (F17). Specify an ABZ+UVW encoder, or use AS5047P/AMT21 for commutation.

**F3 CRITICAL: There is no real STO, and the phase-short is unsequenced.**
- Opening K1 does not remove torque in an eccentric: regen keeps the drive alive.
- The S1 has no hardware STO.
- If the NC relay closes while the drive is still switching, the drive shoots through. On power loss, the coil and the bus collapse in an undefined order.
- The phase-short drag is large. With p = 4, L ≈ 0.25 mH and R ≈ 0.05 Ω, it peaks at ≈ 2.6 Nm at 0.33 m/s, which is **≈ 370 N of rope drag** (200–600 N depending on L).

*Fix:*
- Fit a 3-pole break-before-make changeover contactor per motor. Energised connects drive to motor; de-energised shorts the phases through 0.1–0.3 Ω, so drag stays ≤ 250 N.
- Drop it from the safety relay 10–20 ms after a hardware PWM-disable.
- Read back force-guided auxiliary contacts.
- Any drive fault or IDLE triggers the brake on **both** stations.

**F4 CRITICAL: Letting go and slack rope.** Reflected mass is ≈ 9.5 kg: rotor 2.6e-4 kg·m² × 36/r² = 5.9 kg, plus spool 3 kg, plus the handle. If the user lets go mid-eccentric at 1275 N, the handle accelerates at 134 m/s². It reaches 1.3 m/s after 10 ms, so the 3 m/s overspeed trip is far too late.
*Fix:*
- Release detection: load-cell drop > 40 % plus |a| > 20 m/s² within 2 ms, then 30 N retraction with a 1 m/s cap within 5 ms.
- A 10 J elastomer handle stop.
- At least 20 N tension in every mode.
- A slack fault when F < 10 N while the encoder shows pay-out.
- A spring pressure roller on the spool.

**F5 MAJOR: The belt is overloaded.** A 20T 5M pulley has a 31.8 mm pitch diameter, so Te = 600 N at 9.55 Nm. The rating is ≈ 3.5–4 Nm [est, Gates], so the peak is 2.4×. Ratcheting drops the load. Teeth in mesh is only 7.4.
*Fix:* use 5MGT (GT3) 30 mm at 24T:144T, sized at peak × SF 1.5. Add a spool-vs-motor encoder mismatch trip.

**F6 MAJOR: D:d below SR-12, and the rope is oversized.** The spool gives 80/6 = **13.3**, and the sheave tread (≈ 78 mm) gives **13**; both are under 15. MBS 30–38 kN is 2.5× what is needed.
*Fix:* use 5 mm coated SK78 (MBS ≈ 24 kN, ≈ 19 kN spliced) for D:d = 16. Use sheaves with ≥ 90 mm tread and 6 mm groove pitch. 24 wraps then fits 144 mm.

**F7 MAJOR: Dead-end anchor.** UHMWPE on aluminium has μ ≈ 0.05–0.1. With 3 dead wraps the anchor still sees 15–39 % of the tension.
*Fix:* use 5 wraps plus a positive pin and splice rated to the rope MBS.

**F8 MAJOR: Power and buffer.**
- The RSP-1500 at full load draws **1.63 kW** from the wall, which already breaks SR-13.
- 4.7 mF stores only **2.8 J** between 56 and 44 V. Covering a 1.2 kW × 1.5 s deficit needs ≈ **3 F**.
- Electrical peak is ≈ 1.31 kW per station (942 W mechanical + 290 W copper) and 2.6 kW for both.

*Fix:* set SR-13 to ≤ 1.44 kW as a 60 s average and ≤ 2.4 kW for ≤ 3 s. Use a 1.0–1.2 kW PSU and ≈ 1 mF of caps. Add a firmware power governor and an optional 16S LiFePO4 10 Ah pack (USD 250).

**F9 MAJOR: Torque, regen and thermal maths.**
- Eccentric torque is 1275 × 0.04 × 0.95/6 = **8.07 Nm** (efficiency helps), not 8.95.
- Copper loss at 8 Nm is ≈ 625 W, so a 0.5 m/s eccentric returns **≈ 0 W** to the bus. Eccentric overload is the thermal worst case.
- Realistic regen at 0.8 m per rep is 6.3 kJ/set, ≈ 150 W average.

*Fix:* use a two-time-constant thermal model (τ ≈ 60 s / 20 min) with a retrofitted winding sensor, a stall time limit, and a 300 W, ≈ 2 Ω resistor.

**F10 MAJOR: Tip-over (the side case is missing).** A single cable at 1 kN and 2.0 m, pulled sideways with the user off the platform, gives 2.0 kN·m. The restoring moment is 280 kg × g × 0.61 m = **1.68 kN·m**, so it tips. Forward it is 4.0 vs ≈ 3.0 kN·m (true lever ≈ 1.1 m), which also fails.
*Fix:* put 4 load cells under the platform (≈ USD 30) as an occupancy interlock: unoccupied means ≤ 250 N per side. Make anchors or 150 kg of rear plate ballast the default.

**F11 MAJOR: Linked stations.** With a bar on both ropes, a fault on one station becomes a 1 kN asymmetric yank.
*Fix:* in linked mode, any fault stops both stations, and |ΔF| > 15 % for 50 ms triggers a Cat 1 stop.

**F12 MAJOR: User restraint is missing.** An 80 kg user cannot pull 100–200 kg on a pulldown without being lifted.
*Fix:* add a knee hold-down/seat and a row foot-plate to the requirements.

**F13 MAJOR: Footprint and ceiling.**
- Depth is 480 + 1220 + 450 = **2150 mm**, over SR-02's 1850 mm.
- A platform on top of the rails raises the user ≈ 130 mm. A 95th-percentile male's reach is then 2.43 m, above a 2.40 m ceiling.
- OHP lockout at ≈ 2.33 m hits the 2.134 m top.
- Head over the bar on a pull-up is at ≈ 2.36 m.

*Fix:* sink the platform between floor-level rails (top ≤ 55 mm) and reference SR-06/07 to the platform top. Move the pods under the apron, or revise SR-02. OHP happens on the apron.

**F14 MAJOR: Uprights, holes and bolts.**
- With 3" faces at the front and back, front-back loads use the *weak* axis: S = 12.2 cm³, or 8.8 net with 25.4 mm holes, which remove 33 % of the flange. §4.4 used Sx = 15.3. The stress is still only 78 MPa at 1275 N, mid-height.
- A 16 mm pin in a 25.4 mm hole has 9 mm of slop.
- Preloading M16 8.8 (≈ 60 kN) crushes 3 mm walls. Bearing (50 kN/wall) and tear-out (12.9 kN ASD) are fine.

*Fix:* use 17 mm holes. Make joints snug-tight with nylocs, use crush sleeves where torqued, and drill dedicated joint holes.

**F15 MAJOR: Safety-arm impact factor is underestimated.** A rigid 3x3 7ga arm (k ≈ 3 kN/mm) catching the SR-04 drop sees **≈ 46 kN per arm**, so IF = 3 is unconservative.
*Fix:* use straps or front-to-rear pipe-and-pin with designed compliance (k ≤ 0.5 kN/mm gives ≈ 19 kN). Require no collapse, and drop-test.

**F16 MAJOR: Load-cell placement.** At the floor sheave the cell sees √2·T = 1.8 kN. It misses 2–4 % of downstream friction, which puts the ±2 % spec at risk, and it sits in the primary load path.
*Fix:* use a 300 kg cell with a captive overload link or a 3-roller tension sensor on the carriage.

**F17 MAJOR: Cost.** The v1 tally is ≈ USD 5.3–5.6k: frame 900, motors 700, drives 300–460, PSU 380, safety 350, belts 300, spools 400, compute/display/Hailo 520, platform 200, misc 800. Options:
- **(a) Buy a 2x3 4-post rack** (Titan T-3 82", ≈ USD 520–650, 500 kg, J-cups and safeties included) and add carriages and a base extension (≈ USD 200). Saves USD 400–800 and 30–60 h.
- **(b) 230 V AC-servo kits** (750 W–1 kW with drive, USD 250–350 each). These include a regen resistor, often a dynamic-brake relay (which solves F3), and STO on some models. They remove the PSU, contactor, chopper and caps (−USD 700–900). Downsides: mains wiring, RCD leakage, and 120 V markets need 100 V drives.
- **(c) An outrunner** only suits a ≤ 50 kg rating.
- **(d) Phone or tablet UI and pose.** Dropping the Hailo and the 15.6" screen saves USD 300.

Lean build (a+b+d) is ≈ USD 3.3k.

**F18 MINOR.**
- SR-11 (<20 ms step) conflicts with the 3 kN/s ramp. Specify the step as small-signal, ≤ 60 N.
- The watchdog "ramp-down" cannot work if the MCU hangs: the drive goes IDLE and freewheels. Use the F3 brake.
- The S1 bus maximum may be ≈ 52 V [verify]. The 54–58 V thresholds would exceed it.
- The S1 is classic CAN, so FD frames break the bus, and 2 drives at 1 kHz load ≈ 75 % of 1 Mbit/s. Use one classic bus per drive (the G474 has 3 FDCAN), FD only to the Pi, and a 500 Hz outer loop.
- Use ABI (not SPI) for the spool encoder.
- 2.5 m/s needs 5:1, or a 2.0 m/s requirement. Skip field weakening.
- Add carriage hole-index sensing and a keyed lockout.

**F19 MINOR: Pull-up bar.** The mid-span brace is in the head path. Two hands at ±300 mm (2 × 1.5 kN) give 142 MPa; fixed ends with a 3 kN centre load give 153 MPa.
*Fix:* delete the brace and use DOM with Fy ≥ 450 MPa (0.6 Fy = 270).

**F20 MINOR: Over-design.**
- A 2T = 2.55 kN carriage load (5.1 kN dynamic) gives 13 MPa pin shear and 52 MPa bearing, so a 12 mm pin is enough.
- The 130 kg eccentric and 200 kg combined requirements drive the cost. An eccentric limit of 1.2× (≈ 1180 N) is suggested.

## (c) Prioritised v2 changes

1. Safety chain (F3, F4, F11).
2. Drive and motor re-selection (F2, F17).
3. Spool, rope and anchor (F1, F6, F7).
4. Belt (F5).
5. Power and thermal (F8, F9).
6. Tip and occupancy (F10).
7. Platform, footprint and restraints (F12, F13).
8. Frame buy-vs-build (F14, F15, F19).
9. Sensing and bus (F16, F18).
10. Cost re-baseline: ≈ USD 3.3k lean / 4.5k full (F17).
