# Iteration 3 — consistency check: ARCHITECTURE v3 §10 vs CAD (params.py, parts.json)

Scope: consistency only. No design files were edited.
Inputs: `architecture/ARCHITECTURE.md` (v3, §10 governs), `cad/params.py`, `cad/out/parts.json` ("summary" plus parts list).
Status key: **MATCH** = same value in CAD/params or derived from parts.json; **MISMATCH** = CAD value differs from §10;
**NOT MODELLED** = §10 value is a calc, firmware, electrical or cost value that CAD does not carry (cannot be checked here).

Note: `bom/` exists in the repo but is empty, so the cost target (SR-20) cannot be checked.

## 1. §10 numeric values vs CAD

### 1.1 Envelope, frame, platform, cable station

| # | §10 value (section) | CAD value (source) | Status |
|---|---|---|---|
| 1 | Footprint W ≤ 1.50 m (§10.6, SR-02 §10.7); "≈1.45 W" in §10.6 | W = 1528 mm (parts.json summary.envelope_mm; X −764…764) | MISMATCH: 28 mm over SR-02; §10.6 "1.45" is also not the model value |
| 2 | Footprint D ≤ 2.05 m; "≈1.95 D" (§10.6, SR-02) | D = 1942 mm (Y −480…1462) | MATCH |
| 3 | Frame height 2134 mm nominal (SR-01, §10 unchanged) | FRAME_H = 2134 (params); envelope H = 2142 (summary) | MISMATCH: 8 mm above nominal; likely top plate, not stated in §10. Within SR-01 range (2083–2160) |
| 4 | Upright length 2134 − 50.8 = 2083 (§3.1 holes, not restated) | upright bbox Z 2083.2 (parts) | MATCH |
| 5 | Frame tube 2×3 11 ga, 50.8 × 76.2 × 3.05 (§3.1, §10.2) | TUBE_X 50.8, TUBE_Y 76.2, TUBE_T 3.05 (params) | MATCH |
| 6 | Hole Ø ≈ 17.5, pitch 50.8 (§3.1, SR-06/07) | HOLE_D 17.5, HOLE_PITCH 50.8 (params) | MATCH |
| 7 | Hole count (derived: 300–1950 at 50.8, 4 uprights × 2 faces) | upright_holes_total = 264 (= 4 × 2 × 33) | MATCH (derived) |
| 8 | Top deck 1118 × 1700 mm, one continuous deck (§10.4) | top deck bbox 1083 × 1613.8 mm; base deck 1093 × 1623.8 (parts) | MISMATCH: X −35 mm, Y −86 mm |
| 9 | Apron 480 mm (§3.2, not restated in §10) | APRON_L 480 (params); apron wings Y 478 (parts) | MATCH |
| 10 | Load cells: 6 × 200 kg bar-type (§10.4) | 6 × platform_loadcell parts (80×30×12 mm); params comment and LOADCELL_H = 0 still say "4 low-profile cells" | MATCH on count; params.py comment/constant STALE (MISMATCH in docs) |
| 11 | Deck stack 18 + 12 + 18 + 15 = 63 mm; 12 mm proud of 50.8 rails (§10.4) | base 18, cells 12, top 18, rubber 15 (parts thicknesses); stack height not in summary | MATCH on component thicknesses (stack sum = 63, proud = 12.2 mm); absolute Z not checked |
| 12 | Hard-stop pad 1.5 mm rubber, bottoms at 150 % of cell rating (§10.4) | none | NOT MODELLED |
| 13 | Column length 2084 mm, bolted to rails/head (§10.2) | cable_column bbox Z 2124 mm; COL_Z0 = 10 mm foot (params) | MISMATCH: 40 mm longer than §10.2 |
| 14 | Column 2×3 11 ga section (§10.2) | bbox 50.8 × 76.2 (parts) | MATCH |
| 15 | Column outboard gap 40 mm from rear upright (§10.2) | GAP = 40; COL_X0 = 650, upright outer face 610 (params) | MATCH |
| 16 | Column: 2.0 m simply supported, 2.4 kN mid-span → M = 1.2 kN·m, σ ≈ 82 MPa, δ ≤ 7 mm (§10.2) | none in CAD; arithmetic re-check: M = 1.2 kN·m ✓, δ ≈ 3.6 mm with I = 55.6 cm⁴ ✓ | NOT MODELLED (arithmetic OK) |
| 17 | Carriage sleeve 300 mm tall (§10.2) | CARRIAGE_H 300; sleeve bbox 300 (parts) | MATCH |
| 18 | Carriage wall 3 mm, UHMW pads (§10.2) | CARRIAGE_WALL 3, CARRIAGE_PAD 6 (params) | MATCH |
| 19 | Pop-pin Ø16 mm through column holes (§10.2) | pop_pin bbox 16 × 70 × 16 (parts) | MATCH |
| 20 | Carriage range 0.15–1.95 m (SR-07, §10.7 "nearest hole") | CARRIAGE_Z_RANGE = (150, 1750) bottom Z (params) | MISMATCH at top end: 1750 vs 1950. See §3 item S-07 |
| 21 | Head / rope sheave Ø90 OD (§10.2) | SHEAVE_OD 90; sheave bbox 90 × 90 (params/parts) | MATCH |
| 22 | Sheave pitch Ø80, D:d = 16 (§3.3, SR-12 check) | SHEAVE_PD 80; ROPE_D 5 → 80/5 = 16 | MATCH |
| 23 | Rope Ø5 mm (§10.2, §3.3) | ROPE_D 5.0; rope bbox 5.0 (parts) | MATCH |
| 24 | Rising strand vertical run 1.9 m (§3.3, §10.2 fleet angle basis) | rope_L bbox Z 1911.5 mm | MATCH within 12 mm |
| 25 | Descending strand in the 40 mm gap; strand plane at column centre (§10.2) | STRAND_X = 630 = centre of gap | MATCH |
| 26 | Rising duct tapered 160 mm (spool end) → 40 mm (head) (§10.2) | rope_duct bbox 176 × 40 × 1729 (parts) | MISMATCH: 176 vs 160 at spool end; taper not modelled (bbox only) |
| 27 | Head load cell 300 kg S-type, mechanical stop at 150 % (§10.2) | rope_loadcell bbox 24 × 40 × 3; no capacity or stop | NOT MODELLED |
| 28 | Spool groove pitch 6.5 mm, land ≥ 1.2 mm (§10.2) | SPOOL_GROOVE_PITCH 6.5 (params); land not modelled | MATCH (pitch); land NOT MODELLED |
| 29 | 24 wraps (§10.2) | SPOOL_WRAPS 24 | MATCH |
| 30 | Groove length 156 mm (§10.2) | SPOOL_GROOVE_L = 24 × 6.5 = 156 | MATCH |
| 31 | Spool PD 80 mm (§3.4, §10.1 speed basis) | SPOOL_PD 80 | MATCH |
| 32 | ≥ 5 dead wraps, 19 live (§10.2, §4.5 live-wrap basis) | no live/dead split in CAD | NOT MODELLED |
| 33 | Fleet half-angle atan(78/1900) = 2.35° (§10.2) | arithmetic re-check 2.35° ✓; CAD does not compute angle | NOT MODELLED (arithmetic OK) |
| 34 | Rope anchor via hub hole, stopper + 2 × M6 clamp (§10.2) | none | NOT MODELLED |
| 35 | Rope length (§10.2 does not restate; §4.5 v2 = 8.3 m) | routed L 3246 mm, R 3896 mm (summary); rope_L/R volumes differ for identical bbox (60 044 vs 72 806 mm³) | NOT MODELLED for on-drum length; routed-length inconsistency between L and R noted |

### 1.2 Drivetrain, speed, power, torque

| # | §10 value (section) | CAD value (source) | Status |
|---|---|---|---|
| 36 | Motor 110 mm flange (§10.1) | MOTOR_SQ 110; servo_motor bbox 220 × 110 × 110 | MATCH |
| 37 | Motor length 220 mm (not restated; implied by 110ST) | MOTOR_LEN 220 | MATCH (not in §10) |
| 38 | Motor 1.5 kW, 5.0 Nm rated, 15 Nm peak, 3000 rpm (§10.1) | comment only in params ("110ST-M05030 1.5 kW"); no torque/speed/power parameter | NOT MODELLED (flange MATCH) |
| 39 | Gear ratio 5:1 (§10.1) | GEAR_RATIO 5.0 | MATCH |
| 40 | Gearbox 110 frame, ≥ 60 Nm, ≤ 15 arcmin, η 0.95 (§10.1) | GEAR_SQ 110; planetary bbox 130 × 110 × 110 | MATCH (frame); torque/backlash/η NOT MODELLED |
| 41 | Belt and 110T pulley deleted (§10.1) | no belt or pulley in params/parts | MATCH (absent) |
| 42 | Spool bearings: UCF205 × 2 per station (§10.1) | bearing_ucf205_in/out per station (2 each) | MATCH |
| 43 | Coupling: jaw coupling (§10.1) | jaw_coupling bbox 36 × 56 × 56 | MATCH |
| 44 | Spool shaft Ø25 (§3.4, not restated) | spool_shaft bbox 25 × 25 | MATCH |
| 45 | Pod footprint ≈ 560 long (X) × 230 deep (Y) (§10.6) | pod_base bbox 620 × 235.9 mm; pod_cover 620 × 180 × 294 | MISMATCH: X +60 mm; Y +6 mm |
| 46 | Set 785 N → 6.61 Nm (1.32× rated), 980 N → 8.25 Nm, 1200 N → 10.1 Nm (§10.1) | arithmetic re-check ✓; CAD does not carry forces | NOT MODELLED (arithmetic OK) |
| 47 | Continuous 594 N = 5 × 4.75 / 0.04 (§10.1) | arithmetic re-check 593.75 ✓ | NOT MODELLED (arithmetic OK) |
| 48 | Speed 3000 rpm → 2.51 m/s; speed limit 2.5, MCU trip 2.7, drive overspeed 3300 rpm = 2.76 m/s (§10.1) | arithmetic re-check: 2.513 m/s ✓, 2.765 m/s ✓ (uses SPOOL_PD 80) | NOT MODELLED in CAD (arithmetic OK) |
| 49 | Reflected rope mass ≈ 3 kg (≤ 6 kg, SR-23) (§10.1) | arithmetic: rotor 1e-4 kg·m² × 5² / 0.04² = 1.56 kg; CAD has no inertia data (partial masses only: spool 2.73 + shaft 0.99 kg) | NOT MODELLED |
| 50 | Handle-stop energy 3.4 J at 1.5 m/s (§10.1) | arithmetic ½ × 3 × 1.5² = 3.4 J ✓ | NOT MODELLED (arithmetic OK) |
| 51 | Power governor 2.2 kW 60 s / 2.4 kW 1 s on measured input current (§10.5, SR-13) | none | NOT MODELLED |
| 52 | Braking resistors 2 × 50 Ω 500 W, outside enclosure rear wall, ≥ 300 mm from rope (§10.5, SR-24) | none | NOT MODELLED |
| 53 | Electronics enclosure 400 × 160 × 300 (§10.6 "between pods") | ENCL (400, 160, 300); electronics_enclosure bbox 400 × 160 × 300 | MATCH |

### 1.3 Release, safety, electrical, cost

| # | §10 value (section) | CAD value (source) | Status |
|---|---|---|---|
| 54 | Motor encoder 10 000 ppr → 50 000 counts/spool rev → ≈ 5 µm rope (§10.3) | arithmetic: 10 000 × 5 = 50 000; π × 80 / 50 000 = 5.03 µm ✓ | NOT MODELLED (arithmetic OK) |
| 55 | Release thresholds 0.3·F_cmd (min 30 N), 0.6·F_cmd/m_eq, 2 ms (§10.3); plausibility 10 % + 30 N for 50 ms (§10.3) | none (firmware) | NOT MODELLED |
| 56 | ΔF joint-stop trigger 25 % for 100 ms (§10.3, SR-21) | none (firmware) | NOT MODELLED |
| 57 | Force-increase ramp ≤ 3 kN/s, decrease unlimited (§10.3, SR-11) | none (firmware) | NOT MODELLED |
| 58 | SR-16 budget ≈ 3.9 ms vs 5 ms (§10.3) | none | NOT MODELLED |
| 59 | Cap 200 N/station unoccupied (§10.4, SR-17) | none (firmware) | NOT MODELLED |
| 60 | SF 1.62 (calc S4.7-04) (§10.4) | arithmetic: the 1.62 reproduces only with v2 masses (110 + 60 + 2×25 = 220 kg); parts.json gives frame + platform + pods = 257.1 kg, which yields SF ≈ 1.89 | NOT MODELLED; basis in §10.4 is stale (see §2) |
| 61 | Occupancy ≥ 30 kg AND ≥ 2 cells; tare ±5 kg (§10.4) | none | NOT MODELLED |
| 62 | Mains: Type F 30 mA RCBO, 16 A C-curve; 230 V/10 A minimum (§10.5) | none | NOT MODELLED |
| 63 | E-stop stop category 0; DB contactor with 3 × 10 Ω resistors, 20 ms (§10.5) | none | NOT MODELLED |
| 64 | Floor anchors 4 × M10 (§10.4) | none | NOT MODELLED |
| 65 | Cost ≤ USD 4,000 incl. 10 % contingency (§10.6, SR-20) | bom/ is empty | NOT MODELLED |
| 66 | Pull-up bar 1.25 in tube, 3-tab mount (§3.1; not restated in §10) | pullup_bar bbox 1220 × 31.8 × 31.8; tabs 8 × 65 × 58.1 | MATCH (OD 31.75); tab geometry not restated |

## 2. Stale statements in §1–§8 that §10 overrides (for the cleanup pass)

- §0 "one mains circuit 230 V/10 A (baseline)": §10.5 says 10 A minimum, 16 A preferred, with Type F RCBO 16 A.
- §1 SR-02 "≤ 1.30 W × 2.05 D": §10.7 sets ≤ 1.50 W × 2.05 D.
- §1 SR-09 "continuous (100 % duty) ≥ 450 N": §10.7 sets ≥ 590 N.
- §1 SR-10 "overspeed trip 3.0 m/s": §10.1 chain is 2.5 limit / 2.7 MCU trip / 3300 rpm drive (2.76 m/s).
- §1 SR-11 "ramp ≤ 30 kN/s (fault ramp-down only)" and "force command bandwidth ≥ 20 Hz": §10.3 says decreases are unlimited; §10.7 says torque-loop bandwidth ≥ 50 Hz.
- §1 SR-13 "≤ 2.0 kW 60 s, ≤ 2.3 kW peak": §10.7 sets ≤ 2.2 kW 60 s, ≤ 2.4 kW 1 s.
- §1 SR-17 "force cap 250 N/station": §10.4/§10.7 set 200 N.
- §1 SR-20 "≤ USD 3,500 (target ≤ 3,000)": §10.6/§10.7 set ≤ USD 4,000 incl. contingency.
- §1 table lacks SR-23 (reflected mass ≤ 6 kg) and SR-24 (rope ≥ 300 mm from braking resistors); both are only in §10.
- §2 block diagram: "HTD-8M 5:1" belt link (belt deleted); "24 V SMPS feeds drive logic" (§10.5: drive logic from drive's own mains input; 24 V feeds MCU, sensors, relay, contactor); "E-stop → K1 drop 200 ms (stop category 1)" (§10.5: category 0); "4× platform half-bridge HX711" (§10.4: 6 × 200 kg bar-type).
- §3.2 "1118 × 1220 base deck + apron" and "4 × 50 kg half-bridge cells", "flush with ~50 mm rails": §10.4 is 1118 × 1700 continuous, 6 × 200 kg bar cells, 12 mm proud.
- §3.3 vertical run "down the outer 3-inch face", "carriage sleeve around the upright", "rope guard on the outer face": superseded by §10.2 cable column in the 40 mm gap; carriage on the column. "Fleet angle ≈ 2°" → 2.35° (§10.2).
- §3.4 "Drive pod 350 mm behind upright"; "1 kW 80 mm-flange, 4.0/12 Nm, 2500/3000 rpm"; "HTD-8M 22T:110T belt, belt guard"; "6 mm pitch, 24 wraps, 144 mm groove, 160 mm between flanges"; "UCP205 pillow blocks": §10.1/§10.2/§10.6 supersede all of these (1.5 kW 110 mm, 5/15 Nm, 3000 rpm; inline planetary; 6.5 mm pitch, 156 mm groove; UCF205 flanged; pod ≈ 560 × 230).
- §4.1 torque and thermal numbers (r = 40, 4 Nm motor, 31 % duty RMS, 1.65× rated, 100 % = 475 N): replaced by §10.1 (594 N continuous, 1.32× rated at 785 N).
- §4.2 speed (2500 rpm, 2.09 m/s): replaced by §10.1 (3000 rpm, 2.51 m/s).
- §4.3 power (1.7 kW eccentric at 0.6 m/s): still computed on 1.7 kW total; §10.5 governor is 2.2/2.4 kW and "≈0.35 m/s at 2.3 kW" (see §3 item S-06).
- §4.4 belt (entire section): obsolete.
- §4.5 spool (6 mm pitch, 144 mm groove, 2.2°, 8.3 m rope, 1.9 m run): replaced by §10.2 (6.5 mm, 156 mm, 2.35°). Rope length basis must be re-derived.
- §4.6 structure: upright bending at 1.95 m carriage, cable on upright: superseded by §10.2 column (2.0 m simply supported, σ ≈ 82 MPa). Pop-pin and pull-up bar results still valid.
- §4.7 stability: "cap 250 N → SF 1.3 ✖", "cap 200 → SF 1.6", mass basis 110 + 60 + 2×25 kg: §10.4 gives SF 1.62 with 200 N cap; parts.json gives a heavier basis (257 kg → SF ≈ 1.89). Re-run on parts.json masses.
- §5.1 "2 × 1 kW AC servo, ±10 V = ±12 Nm, 50 Ω/500 W": §10.1 1.5 kW, ±15 Nm (peak), 220 V drive.
- §5.2 release detection "rope load-cell drop > 50 % in < 5 ms OR accel > 15 m/s²": §10.3 is AND-based with 0.3·F_cmd, 30 N, 0.6·F_cmd/m_eq, 2 ms, using the drive encoder. Joint-stop ΔF trigger (§10.3) is not in §5.2.
- §5.5 "120 V: governor 1.44 kW" and "Option C 48 V servos + ODrive": §9 dropped 48 V; §10.5 governor is 2.2/2.4 kW. 1.44 kW is not restated in §10 (see §3 item S-08).
- §6 H6 "E-stop ... K1 drop 200 ms (Cat 1)": §10.5 category 0. H2/H3 otherwise consistent.
- §7 cost "≈ USD 2,850 (BOM authoritative)" and sub-totals (drives+motors 650, mechanics 650, etc.): §10.6 re-baselines to ≤ 4,000 incl. contingency; bom/ is empty, so the sub-totals cannot be verified.
- §8 open issue 2 "HTD-8M 30 mm rating tables": belt deleted, item obsolete. Issue 1 "servo kits" now 1.5 kW 110 mm, not 1 kW.

## 3. SRs whose final value is ambiguous after §10

- **S-02 footprint width:** §10.6 text says "≈ 1.45 W"; §10.7 says ≤ 1.50 W. CAD is 1.528 W. Unclear whether 1.50 includes the column and pods (SR-02 says "incl. pods + platform apron"); the 1.45 in §10.6 is a rounding of an earlier estimate.
- **S-06 power governor and eccentric speed:** §10.5 says both stations at 1200 N eccentric give "≈ 0.35 m/s at 2.3 kW". Per §4.3 model (~850 W electrical per station at 0.6 m/s), 0.35 m/s draws about 1.0 kW for both stations, so the 2.3 kW cap would not bind there. Also, 2.3 kW is not the final limit (§10.7 says 2.2/2.4). The governor limit and the speed figure need reconciling in the calc.
- **S-07 carriage top:** SR-07 final "0.15–1.95 m" (not changed by §10.7 except "nearest hole"). With a 300 mm sleeve and frame top at 2134 mm, a bottom at 1950 mm would put the sleeve top at 2250 mm, above the frame. Not feasible unless the 1.95 m reference is another point (handle, pin or centre). CAD uses bottom Z 150–1750. Final reference point is ambiguous.
- **S-08 120 V limit:** SR-13 final is 2.2 kW / 2.4 kW, but §5.5 and §4.3 still use 1.44 kW for 120 V. §10 does not say whether the 120 V governor scales or stays at 1.44 kW.
- **S-10 speed vs overspeed:** SR-10 requires ≥ 2.5 m/s at ≤ 300 N, but the §10.1 software speed limit is 2.5 m/s. Zero margin. Also 785 N at 2.0 m/s is 1.57 kW mechanical on a 1.5 kW motor (it relies on the drive overload). The 3.0 m/s overspeed in §1 is superseded; final chain is 2.5/2.7/2.76.
- **S-11 ramp and bandwidth metric:** §1 has "force-command bandwidth ≥ 20 Hz" and "fault ramp-down ≤ 30 kN/s". §10.3 says decreases are unlimited; §10.7 changes the metric to "torque-loop bandwidth ≥ 50 Hz". Unclear whether the force-command bandwidth requirement still exists.
- **S-09 eccentric-overload duty:** SR-09 "≤ 30 % duty" for 785 N set. §10.1 says eccentric-overload sets follow the drive overload curve (≤ 8 reps at +53 %). No rest-time figure is final (§4.1 v2 said 150 s; that is not restated).
- **S-20 cost:** §1 "≤ 3,500 (target ≤ 3,000)" versus §10.6 "≤ 4,000 incl. 10 % contingency". Unclear whether 4,000 is a ceiling or a target, and what the pre-contingency target is.
- **S-23/24 numbering:** SR-23 and SR-24 exist only in §10.1/§10.7 and are not in the §1 table. Their final text is clear, but the register is incomplete.
- **S-17 force cap wording:** SR-17 final 200 N (§10.4/§10.7), but §1 still says 250 N in the same row. The final value is clear; the row is simply stale.

## 4. Summary (for the caller)

- **Matches (main):** tube section, rope Ø5, sheave Ø90/PD 80, D:d 16, spool PD 80, 6.5 mm pitch, 24 wraps, 156 mm groove, 40 mm gap, carriage 300 mm, pin Ø16, motor flange 110, gear 5:1, planetary frame 110, belt deleted, UCF205 ×2, electronics enclosure, platform cell count 6, deck stack 63 mm, 2.35°/2.51 m/s/2.765 m/s arithmetic.
- **Mismatches to fix in CAD:** width 1528 vs 1500 (SR-02); top deck 1083 × 1614 vs 1118 × 1700 (§10.4); column 2124 vs 2084 (§10.2); pod 620 × 236 vs 560 × 230 (§10.6); duct 176 vs 160 at spool end (§10.2); carriage top 1750 vs 1950 (SR-07); envelope H 2142 vs 2134 (8 mm); params.py still says "4 cells" and LOADCELL_H = 0.
- **Not modelled in CAD (checked by arithmetic only):** SF 1.62 basis (use parts.json masses: 257 kg → SF ≈ 1.89), column stress/deflection (δ ≈ 3.6 mm ✓), 594 N continuous, 6.61 Nm at 785 N, release thresholds, governor, braking resistors, DB contactor, cost (bom/ empty), reflected mass (≈1.6 kg rotor only; spec 3 kg).
- **Stale in §1–§8 (cleanup list in §2 of this file):** SR-02, SR-09, SR-10, SR-11, SR-13, SR-17, SR-20 rows; §2 block diagram (belt, 24 V, Cat 1); §3.2–§3.4 (platform, column, drive pod, 1 kW motor, belt, 6 mm pitch); §4.1–§4.7 (entire torque, speed, belt, spool, structure, stability); §5.1–§5.2 (1 kW, release logic); §5.5 (1.44 kW); §6 H6; §7 cost; §8 issues 1–2.
- **Ambiguous SRs after §10:** SR-07 (carriage reference point), SR-10 (2.5 m/s requirement equals cap), SR-11 (ramp and bandwidth metric), SR-13 (120 V 1.44 kW not restated), SR-09 (eccentric-overload duty), SR-20 (ceiling vs target), SR-02 (what counts in 1.50 m).
- **Calc inconsistency flagged for calcs.py (not CAD):** §10.5 "0.35 m/s at 2.3 kW" does not follow from the §4.3 power model (≈1.0 kW at 0.35 m/s).
- **Data-hygiene items in parts.json:** rope_L and rope_R have the same bbox but different volumes (60 044 vs 72 806 mm³); spool length 188 mm vs groove 156 + 2 × 8 mm flanges = 172 mm.
- **Provenance:** all values above come from the three named inputs plus the repo's empty `bom/` directory. Nothing was read from memory.
