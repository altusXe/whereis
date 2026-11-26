# Smart Home Gym "FORGE-1" — System Architecture

Revision: **v3** — incorporates iteration-1 and iteration-2 reviews (`reviews/iter*-*.md`).
Change logs at the end (§9 v1→v2, §10 v2→v3). Where §10 conflicts with §1–§8 text, **§10 governs**.
Units SI; g = 9.81 m/s².

## 0. Product definition

A compact 4-post rack (**bought budget 2×3 11-ga rack + bolt-on FORGE kit**, or the same frame built
from tube using the CAD cut list) with a **floor-level instrumented platform** and **two independent
motor-driven cable stations** ("digital weight") on the rear uprights. A small local server runs
training modes, rep counting and velocity-based training (VBT); the UI is any phone/tablet browser
(optional wall touchscreen). Original design; commercial products are cited only as spec benchmarks.

Users: 5th-pct female (1.53 m) to 95th-pct male (1.87 m), ≤ 120 kg bodyweight.
Room: ceiling ≥ 2.40 m; one mains circuit **230 V/10 A** (baseline) — 120 V regions see §5.5.

## 1. Requirements (unified)

| ID | Requirement | Note / change vs research |
|---|---|---|
| SR-01 | Frame height 2134 mm (84") nominal (accept 2083–2160 mm bought racks) | ceiling 2.40 m → strict pull-ups only, no kipping above 1.80 m users |
| SR-02 | Footprint ≤ 1.30 W × 2.05 D m incl. pods + platform apron | relaxed from 1.85 m (pods need 350 mm) |
| SR-03 | Rated barbell load 300 kg; ultimate ≥ 4× rated; no permanent set at 1.5× | R01 asked 450 kg — 300 kg chosen: covers > 99 % of home users, matches budget-rack ratings |
| SR-04 | Safeties: **straps** rated ≥ 450 kg (energy-absorbing) for 227 kg / 0.30 m drop | rigid arms rejected — 20–46 kN impact (review) |
| SR-05 | Pull-up bar: 3 kN static centre load, σ ≤ 0.6 Fy | |
| SR-06 | J-cups 0.55–1.55 m; straps 0.25–1.30 m; 50.8 mm hole pitch | |
| SR-07 | Carriage 0.15–1.95 m, 50.8 mm index, pin + lock sensor | R01 stretch 2.10 m dropped (ceiling/top sheave) |
| SR-08 | Handle stroke ≥ 2.5 m per station | |
| SR-09 | Force per station: **set rating 785 N (80 kg)** at ≤ 30 % duty; **peak concentric 980 N**; **peak eccentric 1200 N** (+53 %); min rope tension 20 N; continuous (100 % duty) ≥ 450 N | R01 100 kg continuous infeasible at cost; +60 % → +53 % |
| SR-10 | Speed: ≥ 2.0 m/s at 785 N; 2.5 m/s at ≤ 300 N; overspeed trip 3.0 m/s; **release-retract speed ≤ 1.0 m/s at ≤ 30 N** | |
| SR-11 | Force accuracy ±2 % FS after calibration; force *command* bandwidth ≥ 20 Hz **inside the ramp limit**; ramp ≤ 3 kN/s (user modes), ≤ 30 kN/s (fault ramp-down only) | v1 conflict fixed |
| SR-12 | Rope MBS ≥ 10× peak (≥ 12 kN) after splice derate; D:d ≥ 15 on pitch diameter everywhere | |
| SR-13 | Mains: ≤ 2.0 kW 60-s average, ≤ 2.3 kW peak (230 V/10 A); 120 V: ≤ 1.44 kW 60-s avg | redefined as average + peak |
| SR-14 | Regen energy dissipated in drive braking resistors (no DC bus to manage) | |
| SR-15 | Safety functions on MCU/drive hardware, independent of Linux | |
| SR-16 | Handle release / rope slack / snap → torque < 30 N within **5 ms**; E-stop → STO < 20 ms, both stations | v1 10/50 ms tightened |
| SR-17 | Anti-tip: SF ≥ 1.5 for worst cable case; **force cap 250 N/station when platform unoccupied** | |
| SR-18 | Noise < 70 dBA at 1 m at 1 m/s (belt drive, no gearbox) | |
| SR-19 | Local-first; no cloud account; camera off by default; on-device inference | |
| SR-20 | Total build cost ≤ USD 3,500 (target ≤ 3,000) | |
| SR-21 | Linked-bar mode: any fault on one station stops both (joint stop) | new |
| SR-22 | Lat-pulldown knee hold-down accessory | new |

## 2. System block diagram

```
Mains 230 V ─ RCBO 10 A 30 mA ─ EMI filter ─┬─ Safety contactor K1 (2 NO + mirror NC read-back) ─┬─ Servo drive A ─ Motor A ─ HTD-8M 5:1 ─ Spool A
                                            │                                                   └─ Servo drive B ─ Motor B ─ HTD-8M 5:1 ─ Spool B
                                            └─ 24 V 150 W SMPS (drive logic, MCU, sensors) + 5 V 5 A (Pi)
Each drive: own braking resistor (50 Ω/500 W external), internal dynamic brake (DB) on servo-off, STO input (or SON fallback).

Safety relay (dual channel, e.g. PNOZ-class clone): E-stop mushroom (wall) + E-stop on carriage cable/handle lanyard
   → STO1/STO2 to both drives (immediate)  → K1 drop after 200 ms (stop category 1) → read-back to MCU.

Supervisor MCU (STM32G474, 170 MHz, FreeRTOS, IWDG 10 ms):
   out:  2× ±10 V differential torque command (DAC + op-amp), SON A/B, safety-relay "MCU OK" channel
   in:   drive encoder A/B emulation (motor speed), 2× AS5047P on spool shafts (belt-slip/redundant position),
         2× rope S-type load cells (ADS131M04, 4 kHz), 4× platform half-bridge cells (HX711, 80 Hz),
         carriage pin sensors, motor NTCs, drive alarm outputs, K1 read-back
Pi 5 (4 GB) ⇄ MCU: UART 1 Mbaud, CRC-16 framed, 100 Hz setpoints / 500 Hz telemetry, 100 ms heartbeat
Pi 5 serves PWA over Wi-Fi; BLE HR strap; optional USB cam + on-device pose (Pi AI HAT or in-browser on tablet)
```

Rule: **Linux proposes, MCU disposes, drive hardware enforces.** Training modes are parametric and run
on the MCU (Pi sends mode + parameters, not a force stream).

## 3. Mechanical architecture

### 3.1 Frame (baseline: bought rack)
- Any 2"×3" 11-ga (50.8 × 76.2 × 3.0 mm) 4-post rack, **2" faces front/back carrying the holes**,
  3" faces lateral (unholed side faces). Fore-aft carriage loads bend uprights about their **strong** axis.
- Outer width 1220 mm, inner 1118 mm (J-cups sit inside the 1310 mm sleeve-to-sleeve span of an
  Olympic bar — fits). Depth 1220 mm (or 1067 mm racks with the kit's longer pod rails).
- Holes ≈ 17.5 mm (11/16") for 5/8"/M16 hardware at 50.8 mm. Joints snug-tight + crush sleeves
  (11-ga walls must not be preloaded to full M16 8.8 torque).
- Top side rails (fore-aft) present on 4-post racks → uprights are propped at top (required by §4.6).
- Pull-up bar: 1.25" × 0.25" wall DOM (Fy ≥ 450 MPa) with **3-tab mount** on the front top cross
  member (centre tab behind the bar, out of the head path). Bought racks: use rack's rated bar.
- **BUILD alternative:** same geometry from A500 Gr C tube; CAD produces cut list + hole map.

### 3.2 Platform (floor level, instrumented)
- Base deck: 18 mm plywood, 1118 × 1220 (inside rack) + front apron 480 mm, bolted to base rails.
- Top deck: 18 mm plywood + 15 mm rubber, floats on **4 × 50 kg half-bridge load cells**, laterally
  captured by the rails and apron curb. Flush with ~50 mm base rails.
- Functions: occupancy interlock (SR-17), bodyweight, left/right balance, jump/step detection.
- User's weight + pull reaction pass through the cells into the frame → cable loads react internally.

### 3.3 Cable station (×2, rear uprights)
- Rope route: spool (pod, floor, behind upright) → **vertical 1.9 m run** to top sheave on the upright
  cap → down the **outer 3" face** → carriage guide sheave → carriage swivel exit sheave → handle.
  Long first span keeps the fleet angle ≈ 2° with a grooved spool (no level-wind).
- Rope guard: 1.5 mm folded channel over both strands on the outer face; carriage rides over it.
- Carriage: 3 mm steel rectangular sleeve around the upright, 300 mm tall, UHMW pads all 4 sides,
  16 mm hardened spring pop-pin through front/back holes **with 17.5→16 mm fit**, inductive pin sensor.
  Design load 2 × peak rope tension = 2.4 kN.
- Sheaves: 90 mm OD / **80 mm pitch dia** glass-filled nylon, 6203-2RS bearings, D:d = 80/5 = 16.
- Rope: **5 mm 12-strand UHMWPE (SK78), polyurethane-coated**, MBS ≈ 22–25 kN nominal, spliced
  eye at handle (splice efficiency ~0.9 → ≥ 20 kN ⇒ 16.6× peak). Cheap consumable; inspect monthly.
- Handle end: rubber bumper/stopper ball ⌀ 60 mm (cannot pass the swivel).

### 3.4 Drive pod (×2, 350 mm behind each rear upright)
- Motor: **1 kW 80 mm-flange AC servo, 4.0 Nm rated / 12 Nm peak, 2500 rpm rated / 3000 rpm max**
  (generic "80ST-M04025" class) with matched 220 V drive (analog torque mode, DB, regen terminals, STO or SON).
- Reduction: HTD-8M 30 mm belt, **22T : 110T (5:1)**, idler tensioner, belt guard.
- Spool: 6061 aluminium, **80 mm pitch dia**, single-layer helical groove **6 mm pitch**, 24 wraps
  (19 live + 5 dead) → 144 mm groove, 160 mm between flanges; rope end clamped by 2 × M6 clamp plates.
- Shaft 25 mm, 2 × UCP205 pillow blocks; AS5047P magnet on shaft end.
- Pressure roller (spring-loaded UHMW) on spool to prevent loose wraps after slack events.
- Pod frame: 3 mm folded steel base bolted to the kit's rear rail extension; 2 mm cover.

## 4. Key sizing (verified by `architecture/calcs.py`, re-run each iteration)

### 4.1 Torque
- r = 40 mm, ratio 5, η_belt 0.95 → motor torque = F × 0.04 / 4.75.
- Peak eccentric 1200 N → 48.0 Nm spool → **10.1 Nm motor** (84 % of 12 Nm peak) ✔
- Peak concentric 980 N → 8.25 Nm ✔. Set 785 N → 6.61 Nm = 1.65× rated.
- Thermal: set 40 s / rest 90 s (31 % duty), RMS ≈ 1.65 × √0.31 = 0.92 × rated ✔.
  Eccentric-overload mode (785 N con / 1200 N ecc): RMS ≈ 1.18× at 31 % → firmware I²t enforces
  rest ≥ 150 s; UI shows "motor recovery".
- Continuous 100 %: 4.0 × 4.75 / 0.04 = 475 N ✔ (SR-09 ≥ 450 N).

### 4.2 Speed
- 2500 rpm → 500 rpm spool → 2.09 m/s at rated torque ✔ (SR-10 ≥ 2.0 m/s @ 785 N).
- 3000 rpm → 2.51 m/s at light load ✔. Overspeed trip 3.0 m/s ⇒ 3580 rpm (drive overspeed set 3300 rpm,
  MCU trip on spool encoder at 3.0 m/s).

### 4.3 Power (direction corrected)
- **Concentric (user pulls rope out) = motor generating.** 785 N × 2.0 m/s = 1.57 kW mech peak; minus
  copper loss → drive braking resistor. Per set ≈ 785 × 2.0 m × 10 = 15.7 kJ → 50 Ω/500 W resistor
  per drive (thermal mass covers 1.5 kW bursts of < 2 s).
- **Eccentric (motor reels rope in against user) = motoring.** 1200 N × 0.6 m/s = 720 W mech →
  ≈ 850 W electrical per station; 2 stations ≈ 1.7 kW ✔ under 2.3 kW peak. 120 V variant: governor
  limits eccentric speed so total ≤ 1.44 kW.

### 4.4 Belt
- Peak motor torque 10.1 Nm on 22T HTD-8M (pd 56.0 mm) → tight-side ≈ 361 N; HTD-8M 30 mm
  allowable ≈ 1.5–2 kN → SF ≥ 4 ✔. Teeth in mesh ≥ 9 at 200 mm centres ✔.
- Belt-slip/skip detection: |spool angle − motor angle / 5| > 3° → fault.

### 4.5 Spool, rope, fleet angle
- Live rope = stroke 2.5 + carriage travel 1.8 + margin 0.3 = 4.6 m → 18.3 wraps → 19; + 5 dead → 24.
- Groove 24 × 6 = 144 mm → fleet half-angle atan(72 / 1900) = 2.2° ✔ (grooved drum ≤ 2.5°).
- Rope mass-stored: 24 × 0.2513 = 6.0 m; total rope length incl. routing ≈ 6.0 + 2.0 + 0.3 = **8.3 m per station**.

### 4.6 Structure
- Upright 2×3 11 ga strong axis: I ≈ 55.6 cm⁴, S ≈ 14.6 cm³ (calc-check). Carriage at 1.95 m, 2.4 kN
  fore-aft, propped at top: M ≈ 2.4 × 1.95 × 0.18 / 2.13 ≈ 0.40 kN·m → σ ≈ 27 MPa ✔.
- Pop-pin 16 mm double shear at 2.4 kN: τ ≈ 6 MPa ✔; bearing in 3 mm wall ≈ 25 MPa ✔.
- Pull-up bar 3-tab (span 559): σ ≈ 153 MPa ≤ 0.6 × 450 = 270 ✔.
- Straps absorb drop energy (668 J) by elongation — per strap supplier rating ≥ 450 kg.

### 4.7 Stability
- Platform occupied: cable reaction internal (user → top deck → cells → frame). ✔
- Unoccupied (< 30 kg on platform): cap 250 N/station → 2 × 250 × 2.0 = 1.0 kN·m vs restoring
  (frame ~110 kg + platform 60 + pods 2 × 25) × g × 0.6 m (worst lateral lever) ≈ 1.29 kN·m → SF 1.3 ✖
  → **cap 200 N/station** → 0.8 kN·m → SF 1.6 ✔. Floor anchors (4 × M10 wedge/lag) recommended in all cases.

## 5. Electronics & software

### 5.1 Drives & motors
2 × 1 kW AC servo kit (motor + drive + 3 m cables), analog torque mode (±10 V = ±12 Nm), internal DB,
external 50 Ω/500 W braking resistor each. Prefer models with **STO**; fallback = SON-off + K1 drop
(document as reduced integrity).

### 5.2 Supervisor MCU (safety + control)
STM32G474 (Nucleo-G474RE in v1 prototype, custom carrier later). 1 kHz control/safety loop; 4 kHz
load-cell ISR. Functions:
- Mode engine: constant, eccentric overload, chains (F = F0 + k·x), bands (F ∝ x), isokinetic
  (velocity-capped), spotter (if concentric velocity < v_th for > 300 ms, force −20 %/s down to 60 %).
- Clamps: force ≤ SR-09, ramp ≤ 3 kN/s, speed, platform-unoccupied cap, I²t thermal model.
- **Release detection** (SR-16): rope load-cell drop > 50 % in < 5 ms OR spool accel > 15 m/s² in
  reel-in direction → torque command → 30 N, speed cap 1.0 m/s; slack (< 10 N for 50 ms) → fault.
- Plausibility: load cell vs. commanded torque ±(10 % + 30 N) for > 50 ms → fault.
- Joint stop (SR-21) in linked-bar mode.
- Watchdogs: Pi heartbeat 100 ms → ramp to 30 N; IWDG 10 ms → MCU reset ⇒ DAC outputs default 0 V,
  safety-relay "MCU OK" channel drops ⇒ STO (hardware path does not depend on MCU running).

### 5.3 Compute & UI
Raspberry Pi 5 4 GB: FastAPI + SQLite, PWA (Svelte) on phone/tablet; BLE HR (GATT 0x180D);
CSV/FIT export; signed OTA (Pi + MCU, only when idle, unloaded). Optional 15.6" HDMI touch kiosk.
Optional pose: in-browser MediaPipe on tablet (zero cost) or Pi AI HAT+ (Hailo-8L).

### 5.4 Security
Pairing PIN, HTTPS self-signed + pinned, per-user tokens; **safety limits compiled into MCU, not
network-settable**.

### 5.5 120 V regions
Option A: dedicated 240 V circuit (US split-phase). Option B: 120→230 V 2 kVA step-up transformer
(+USD ≈ 150) with governor at 1.44 kW. Option C (alt drivetrain): 48 V low-voltage servos + ODrive Pro.

## 6. Safety concept

| # | Hazard | Measures | SR |
|---|---|---|---|
| H1 | Sudden force | ramp ≤ 3 kN/s, soft-start 1 s, grab detection (rope tension rise) | 11 |
| H2 | Handle release mid-eccentric | 5 ms release detection → 30 N, ≤ 1 m/s; bumper ball; rope guard | 16 |
| H3 | Rope snap | same as H2 + slack fault; monthly inspection; MBS 16× | 12,16 |
| H4 | Belt skip | spool-vs-motor encoder mismatch → STO | 15 |
| H5 | Software hang | Pi watchdog → MCU; MCU IWDG → "MCU OK" drop → STO via safety relay | 15 |
| H6 | E-stop | dual-channel relay → STO both drives < 20 ms, K1 drop 200 ms (Cat 1) | 16 |
| H7 | Power loss | drives lose torque; DB brakes motors; rope tension → 0 (no yank) | — |
| H8 | Electrical shock | earthed metal enclosure, RCBO 30 mA, IP20 drives inside IP4x box | — |
| H9 | Tip-over | internal reaction via platform, 200 N cap unoccupied, anchors | 17 |
| H10 | Rack failure | 4× ultimate, straps for safeties, crush sleeves, periodic bolt check | 3,4 |
| H11 | Linked-bar asymmetry | joint stop | 21 |
| H12 | Pinch at sheaves/carriage | guards over all sheaves, rope guard channel | — |

Integrity target: designed toward ISO 13849 PL c for STO path (DIY — not certified).

## 7. Cost target (detail in `bom/`)
Bought rack ≈ 550 · drives+motors ≈ 650 · mechanics ≈ 650 · electronics ≈ 550 · platform ≈ 200 ·
hardware/misc ≈ 250 → **≈ USD 2,850** (BOM is authoritative).

## 8. Open issues (v2)
1. Verify specific servo kit models with STO + analog torque mode and price (sourcing task).
2. Confirm HTD-8M 30 mm rating tables; confirm 5 mm SK78 MBS from a supplier.
3. Validate thermal I²t constants on the bench.
4. Bought-rack variants: confirm hole size and hole face orientation before buying.

## 9. Change log v1 → v2
- Drivetrain: 48 V servo + ODrive S1 + PSU/chopper/caps → **230 V AC servo kits** (review: S1 current
  limit, no STO, unsequenced phase-short, PSU over mains limit, cap bank 460× too small).
- Power flow direction corrected (concentric = regen, eccentric = motoring).
- Ratio 6:1 HTD-5M 25 → **5:1 HTD-8M 30** (belt 2.4× over-rated before).
- Rope 6 mm → **5 mm**; D:d now 16 on pitch diameter; 5 dead wraps + clamp.
- Routing: spool → floor sheave (0.35 m, 15° fleet angle) → **spool → top sheave 1.9 m run (2.2°)**.
- Spool 190 mm → 144 mm groove, wraps recomputed (24).
- Frame orientation clarified: holes on 2" front/back faces → fore-aft loads on strong axis; hole
  17.5 mm; crush sleeves; top side rails required.
- Safeties: rigid arms → straps. Pull-up bar: rear brace removed → 3-tab mount.
- Platform: raised integrated → floor-level, floating top deck on load cells (occupancy, bodyweight).
- Stability: SF now applied; unoccupied force cap 200 N/station; side-pull case included.
- New SR-21 joint stop, SR-22 knee hold-down; SR-11 ramp/bandwidth conflict resolved; SR-13 redefined.
- UI: dedicated touchscreen → phone/tablet PWA (touchscreen optional).
- Baseline frame: build → **buy budget rack + kit** (cheapest-but-good); build path kept via CAD.

## 10. Change log v2 → v3 (governing)

Inputs: `reviews/iter2-opus-advisor.md` (N1–N10), `reviews/iter2-calc-check.md` (14 FAIL / 13 FLAG).

### 10.1 Drivetrain (N1 overload, N2 inertia, N4 belt, M-01 copper loss)
- Motor: **1.5 kW 110 mm-flange AC servo, 5.0 Nm rated / 15 Nm peak, 3000 rpm** (generic "110ST-M05030" class), 220 V drive.
- Reduction: **5:1 inline helical planetary gearbox, 110 frame** (rated output ≥ 60 Nm, ≤ 15 arcmin, η ≈ 0.95), jaw coupling to a
  separately-bearinged spool shaft (UCF205 × 2). **Belt + 110T pulley deleted.**
- Torque: set 785 N → 6.61 Nm = **1.32 × rated** (drive overload curves allow ≥ 150 % for ≥ 60 s); peak concentric 980 N → 8.25 Nm (1.65×);
  peak eccentric 1200 N → 10.1 Nm (2.0×, short). Continuous: 5 × 4.75 / 0.04 = **594 N**.
- Firmware thermal model follows the **drive's overload curve** (I²t on drive current) and the motor NTC; eccentric-overload sets are
  limited by that model (typically ≤ 8 reps at +53 %), UI shows recovery time.
- Reflected mass at rope: rotor ≈ 1.0 kg·cm² × (5/0.04)² ≈ 1.6 kg + gearbox ≈ 0.3 kg + spool/shaft ≈ 0.9 kg → **≈ 3 kg** (v2 ≈ 22 kg).
  Inertia budget SR-23: ≤ 6 kg. Handle-stop energy at 1.5 m/s ≈ 3.4 J (≪ 25 J).
- Speed: 3000 rpm → 2.51 m/s max. Overspeed chain: **speed limit 2.5 m/s → MCU trip 2.7 m/s → drive overspeed 3300 rpm (2.76 m/s)**.
- Noise risk (planetary at 3000 rpm ≈ 60–68 dBA): enclosure lined with 10 mm foam; fallback = 2-stage belt (documented, not baseline).

### 10.2 Cable column (N5)
- Each station gets its own **2×3 11-ga cable column**, 2084 mm long, bolted **40 mm outboard** of the rear upright at top (head plate +
  2 × M16) and bottom (base-rail extension bracket). Nothing is mounted on the column between brackets → carriage travel unobstructed by
  rack accessories (straps, J-cups stay on the inner faces of the rack).
- Column: simply supported 2.0 m, 2.4 kN at mid → M = 1.2 kN·m → σ ≈ 82 MPa strong axis / ≈ 103 MPa weak axis (lateral pulls); δ ≤ 7 mm ✔.
- **Descending strand runs in the 40 mm gap** between upright and column (open, outward-facing nothing to pinch: both sides are steel).
- Carriage = C-sleeve around the column (front, outer, rear faces + inner lips), UHMW pads, 16 mm pop-pin through the column's
  front/back holes, **arm reaching into the gap** to carry the guide sheave; **exit swivel forward of the column front face**.
- Rising strand (spool → head) enclosed by a **tapered sheet-metal duct** (160 mm wide at the spool → 40 mm at the head) because the
  rope wanders ±78 mm across the grooved spool.
- Head: two Ø90 sheaves in the gap plane; front sheave on a pivot arm whose reaction passes through the **rope load cell
  (300 kg S-type, measures √2·T × lever)** with a mechanical overload stop at 150 % of range (F16 resolved).
- Spool groove pitch 6 → **6.5 mm** (land ≥ 1.2 mm); 24 wraps → 156 mm; fleet half-angle atan(78/1900) = **2.35°** ✔.
- Rope anchor: through-hole in spool hub with stopper knot + 2 × M6 clamp plate, ≥ 5 dead wraps.

### 10.3 Release / fault logic (N6, REL-03…08)
- **Release detection (AND, model-based):** F_rope < max(0.3·F_cmd, 30 N) **AND** reel-in acceleration > 0.6·F_cmd / m_eq,
  both for ≥ 2 ms. Acceleration from the **drive's encoder output (10 000 ppr motor → 50 000 counts/spool rev, 5 µm rope)**, 2nd-order
  filtered — not the AS5047P (kept for redundancy/belt-free position cross-check).
- Plausibility check includes the inertia term: |F_cell − (F_cmd − m_eq·a)| < 10 % + 30 N for > 50 ms.
- **Ramp rules:** user-mode force increases ≤ 3 kN/s; **any decrease to a safe level is unlimited (step)** → SR-16 achievable
  (≈ 3.9 ms budget incl. drive analog filter, calc REL-08).
- Linked-bar mode: **ΔF trigger** |F_A − F_B| > 25 % for > 100 ms → joint stop (SR-21).

### 10.4 Platform (N7, P-01…05)
- One **continuous instrumented top deck covering rack interior + apron** (1118 × 1700 mm) on **6 × 200 kg bar-type load cells**,
  each with a 1.5 mm rubber hard-stop pad that bottoms out at 150 % of cell rating.
- Plausibility: sum within ±5 kg of last tare when empty; per-cell share bounds; occupied state requires ≥ 30 kg AND ≥ 2 cells
  loaded; any cell fault ⇒ treat as **unoccupied** (force cap active).
- Stack 18 + 12 (cells in pockets) + 18 + 15 = 63 mm → deck is **12 mm proud** of the 50.8 mm rails; chamfered rubber edge.
- **SR-17 cap = 200 N/station** (unoccupied). SF 1.62 (calc S4.7-04); floor anchors (4 × M10) part of the kit, required on
  timber floors and recommended everywhere.

### 10.5 Electrical (N8, M-01/02, BR-05)
- Mains: **Type F 30 mA RCBO, 16 A C-curve** (drives have Y-cap leakage ≤ 3.5 mA each); 230 V/10 A circuit minimum, 16 A preferred.
- **Power governor on measured input current** (CT on mains → MCU): ≤ 2.2 kW 60-s average, ≤ 2.4 kW 1-s peak; when both stations run
  1200 N eccentric simultaneously the governor caps eccentric speed (≈ 0.35 m/s at 2.3 kW, calc M-02).
- Braking resistors (2 × 50 Ω 500 W aluminium-housed) mounted on the **outside of the electronics enclosure rear wall** under a
  perforated guard, ≥ 300 mm from any rope; NTC on each, MCU limits regen-heavy modes above 150 °C case.
- Block diagram correction: drive logic is powered by the drive's own mains input (not 24 V); the 24 V SMPS feeds MCU, sensors,
  safety relay and contactor coil only.
- E-stop is **stop category 0** (STO / mains cut + dynamic brake). DB: drive-internal where present, otherwise an external
  break-before-make phase-short contactor with 3 × 10 Ω resistors dropped 20 ms after SON-off (drag ≤ 250 N at 0.5 m/s).

### 10.6 Footprint, cost (N9, N10, S1-02)
- Pods are now long in X (spool + coupling + gearbox + motor ≈ 560 mm) and shallow in Y (≈ 230 mm), sitting behind the rear
  upright/column on each side; electronics enclosure between them. **Footprint ≈ 1.45 W × 1.95 D m** → SR-02 revised to ≤ 1.50 × 2.05 m.
- Cost re-baselined: **target ≤ USD 4,000 incl. 10 % contingency** (SR-20). BOM in `bom/` is authoritative.

### 10.7 Requirement edits
SR-02 ≤ 1.50 W × 2.05 D · SR-09 continuous ≥ 590 N · SR-10 overspeed chain per §10.1 · SR-11 force-*increase* ramp ≤ 3 kN/s, decreases unlimited,
torque-loop bandwidth ≥ 50 Hz · SR-13 ≤ 2.2 kW 60-s / 2.4 kW 1-s, governed on measured current · SR-17 200 N/station · SR-20 ≤ USD 4,000 ·
**SR-23** reflected mass at rope ≤ 6 kg · **SR-24** rope never within 300 mm of braking resistors · J-cup/strap/carriage ranges are
"nearest hole" at 50.8 mm pitch (S1-08).
