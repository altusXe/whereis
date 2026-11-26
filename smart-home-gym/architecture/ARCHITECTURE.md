# Smart Home Gym "FORGE-1" — System Architecture

Revision: **v1** (initial synthesis of research 01–04; to be reviewed)
Units: SI (mm, N, kg, W) unless noted. g = 9.81 m/s².

## 0. Product definition

A compact, bolt-together, freestanding 4-post rack with an **integrated standing platform** and
**two independent motor-driven cable stations** ("digital weight") on the rear uprights, plus a
sensing/compute layer for rep counting, velocity-based training (VBT), training modes and
optional on-device form feedback. Original design; commercial products are cited only as benchmarks.

Target user: home lifter, 5th-pct female (1.53 m) to 95th-pct male (1.87 m), up to 120 kg bodyweight.
Target room: ceiling ≥ 2.40 m, mains 120 V/15 A **or** 230 V/10 A single circuit with RCD/GFCI.

## 1. Top-level requirements (unified; supersedes per-report REQ numbers)

| ID | Requirement | Source |
|---|---|---|
| SR-01 | Frame height 2134 mm (84"); fits 2.40 m ceiling | R01/R03 |
| SR-02 | Footprint (frame+platform) ≤ 1.50 W × 1.85 D m | R01/R03 |
| SR-03 | Rated barbell load 300 kg on J-cups / safeties; ultimate ≥ 4× rated without collapse; no permanent set at 1.5× | R03 |
| SR-04 | Safety arms survive 227 kg dropped 0.30 m (impact factor ≥ 3) | R03 |
| SR-05 | Pull-up bar: 3 kN dynamic centre load (kipping 100 kg user), stress ≤ 0.6 Fy | R01/R03 |
| SR-06 | J-cup range 0.55–1.55 m; safeties 0.25–1.30 m; 50 mm pitch (25 mm optional insert zone) | R01 |
| SR-07 | Cable carriage height 0.15–1.95 m, 50 mm index, pop-pin lock with lock sensor | R01/R03 |
| SR-08 | Handle stroke ≥ 2.5 m per station | R01 |
| SR-09 | Force envelope per station: **set rating 785 N (80 kg)**, **peak concentric 980 N (100 kg)**, **peak eccentric 1275 N (130 kg)**; combined 200 kg peak concentric | R01/R02 (reconciled §4.1) |
| SR-10 | Speed envelope: ≥ 1.2 m/s at 785 N; ≥ 2.5 m/s at ≤ 300 N; overspeed trip 3.0 m/s | R02 (reconciled) |
| SR-11 | Force accuracy ±2 % FS after calibration; force step response < 20 ms; outer loop 1 kHz | R02/R04 |
| SR-12 | Rope MBS ≥ 10× peak working load (≥ 12.75 kN); D:d ≥ 15 (UHMWPE) | R02 |
| SR-13 | Mains draw ≤ 1.44 kW continuous (120 V/15 A @ 80 %); electrical power limiter in firmware | R01/R02 |
| SR-14 | Regenerated energy dissipated/stored; bus OV trip 58 V | R02 |
| SR-15 | Safety functions on MCUs independent of Linux: E-stop, overspeed, overcurrent, link-loss, force-plausibility, slack/snap | R02/R04 |
| SR-16 | Cable snap/slack → torque cut < 10 ms; E-stop → safe torque off < 50 ms | R01/R02 |
| SR-17 | Anti-tip: stable against 2 × 1 kN horizontal at 2.0 m with SF 1.5 | R03 |
| SR-18 | Noise < 70 dBA at 1 m at 1 m/s cable speed | R01 |
| SR-19 | Local-first software; no mandatory cloud; camera off by default, on-device inference | R04 |
| SR-20 | Total build cost target ≤ USD 3,500 (stretch ≤ 3,000) | this doc |

## 2. System block diagram

```
 Mains 120/230 VAC ─ RCD/GFCI ─ Fuse ─ EMI filter ─┬─ PSU 48 V 1.5 kW (RSP-1500-48)
                                                    └─ 5 V/12 V aux PSU (Pi, display, MCUs)
 48 V bus ─ precharge ─ main contactor K1 (safety relay controlled) ─┬─ bus caps 4.7 mF
                                                                     ├─ brake chopper + 500 W resistor (54–56 V)
                                                                     ├─ Drive A (ODrive S1) ── Motor A ── 6:1 HTD belt ── Spool A
                                                                     └─ Drive B (ODrive S1) ── Motor B ── 6:1 HTD belt ── Spool B
 Safety relay (dual-channel): E-stop mushroom + clip lanyard + lid interlock → K1 open + phase-short brake relays
 CAN-FD bus (1 Mbit/s): Drive A, Drive B, Supervisor MCU (STM32G4), Pi 5 (MCP2518FD HAT)
 Supervisor MCU: 2× load cell ADC (ADS131M02), 2× spool encoders (AS5047P), carriage pin sensors,
                 heartbeat/watchdog, force-plausibility, overspeed, thermal; owns K1 enable request.
 Pi 5: UI (local PWA on 15.6" touchscreen + phones), training modes, rep/VBT analytics, BLE HR, camera+Hailo (opt.)
```

Layering rule: **Linux proposes, MCU disposes.** The Pi sends *target force profiles* at 50–100 Hz;
the supervisor clamps them against hard limits (force, ramp ≤ 3 kN/s, speed, power) and forwards to drives.

## 3. Mechanical architecture

### 3.1 Frame
- 4 uprights 2"×3"×11 ga (50.8×76.2×3.05) ASTM A500 Gr C / S355J2H, 2134 mm, 25.4 mm holes @ 50.8 mm on the 3" faces (front/back), unholed 2" faces for carriage pads.
- Depth 1220 mm, width 1220 mm outside (inner 1118 mm; Olympic shaft 1310 mm fits).
- Base: 2 side rails 2×3 floor-level, front + rear base cross rails; rear base extends 450 mm behind rear uprights to carry motor pods (mass low and rearward).
- Top: front cross member + 1.25" pull-up bar (solid-equivalent: 31.75 × 6.35 wall DOM, braced at mid-span by a top tie to rear), rear cross member carries display mount.
- Joints: M16 8.8 through-bolts with 6 mm laser-cut gusset/joint plates, nyloc + hardened washers.
- Integrated platform: 18 mm plywood ×2 + 15 mm rubber, 1220 × 1700 (inside rack + 480 mm front apron) bolted to the base rails so **user standing loads react cable pulls internally**.

### 3.2 Cable station (×2, on rear uprights, facing forward)
- Rope path: spool (in pod) → floor sheave at upright base → up along inner 2" face → carriage lower sheave → carriage swivel exit sheave → handle.
- Carriage: 3 mm folded U-channel, 300 mm tall, wraps upright on 2" face, UHMW pads, 16 mm hardened spring pop-pin in double shear through upright hole, Hall/inductive pin-engaged sensor.
- Sheaves: 90 mm OD nylon/aluminium, 6203-2RS bearings; D:d = 90/6 = 15.
- Rope: 6 mm 12-strand UHMWPE (Dyneema SK78), MBS ≈ 30 kN (nominal), coated; cheap replaceable consumable.
- Rope budget: stroke 2.5 m + carriage travel 1.8 m + 3 dead wraps → ≈ 4.9 m on spool.

### 3.3 Drive pod (×2, rear base extension)
- Motor: 48 V 1 kW low-voltage AC servo (PMSM), 80 mm flange, rated 3.18 Nm / peak 9.55 Nm, 3000 rpm, with 17-bit encoder (or swap encoder for AS5047P on spool for redundancy).
- Reduction: HTD-5M belt 20T:120T (6:1), 25 mm wide, idler tensioner.
- Spool: aluminium 6061, 80 mm pitch dia, single-layer helical groove 7 mm pitch, ≥ 26 wraps → 190 mm wide.
- Shaft: 25 mm, 2× UCP205 pillow blocks.
- Enclosure: 2 mm steel, belt guard, rope exit with UHMW fairlead.

## 4. Key sizing calculations (to be independently verified)

### 4.1 Force & torque
- Spool r = 40 mm. Peak eccentric 1275 N → spool torque 51.0 Nm → motor 51.0/(6 × 0.95) = 8.95 Nm ≤ 9.55 peak ✔.
- Set rating 785 N → 31.4 Nm spool → 5.51 Nm motor = 1.73 × rated. Allowed via I²t thermal model at set duty ≈ 30 % (40 s set / 90 s rest): RMS ≈ 1.73 × √0.31 = 0.96 × rated ✔.
- Continuous (100 % duty) capability: 3.18 × 6 × 0.95 / 0.04 = 453 N (46 kg).

### 4.2 Speed & power
- Motor 3000 rpm → spool 500 rpm → 2.09 m/s; 2.5 m/s requires 3580 rpm (field weakening, low load only) — **flagged**.
- Mechanical power at 785 N × 1.2 m/s = 942 W per station; both stations = 1.88 kW > PSU 1.5 kW → **firmware power limiter + capacitor buffer** (flag).

### 4.3 Regen
- Eccentric 1275 N × 1.0 m/s = 1.27 kW peak per station; set energy ~ 785 N × 2 m × 10 reps = 15.7 kJ per station → chopper resistor 500 W continuous rating with 1.5 kW peak.

### 4.4 Structure
- Upright 2×3 11 ga: Ix (bending about strong axis) ≈ 58 cm⁴, Sx ≈ 15.3 cm³ (R03).
- Carriage at 1.95 m pulling 1275 N horizontally: upright as propped cantilever (base + top tie) — moment ≈ F·a·b/L ≈ 1275 × 1.95 × 0.18 / 2.13 ≈ 210 Nm → σ ≈ 14 MPa ✔ (trivial).
- Pull-up bar 31.75 × 6.35 DOM: I = π/64 (31.75⁴ − 19.05⁴) = 43,400 mm⁴; S = 2,734 mm³. Span 1118 mm, P = 3 kN centre: M = PL/4 = 838 Nm → σ = 307 MPa ✖ (> 0.6 Fy). → mid-span brace (span 559 mm) → σ ≈ 153 MPa (pinned-pinned conservative) — needs DOM Fy ≥ 400 MPa → **check**.
- Anti-tip: user on integrated platform → cable reaction internal. Residual case (user off platform, pulling from front): 2 × 1 kN at 2.0 m = 4.0 kN·m; restoring = (frame 160 kg + platform 70 kg + pods 50 kg) × g × 0.9 m lever ≈ 2.47 kN·m ✖ → **floor/wall anchor or firmware force cap when platform unoccupied** (flag).

## 5. Electronics & software architecture
- Drives: ODrive S1 ×2 (48 V, 40 A cont / 80 A pk), torque mode, CAN.
- Supervisor: STM32G474 custom carrier (or Nucleo-G474RE + shield for v1), FreeRTOS, 1 kHz safety loop, IWDG.
- Sensors: S-type 300 kg load cell per station inline at the floor sheave anchor; AS5047P on each spool shaft; NTC on motors; pin sensors.
- Compute: Raspberry Pi 5 8 GB, MCP2518FD CAN HAT, 15.6" 1080p touch HDMI, optional USB cam + AI HAT+ (Hailo-8L).
- Software: Python/FastAPI service + SQLite on Pi, PWA front-end (Svelte), BLE HR (GATT 0x180D), CSV/FIT export, signed OTA.
- Training modes (computed on MCU from parameters, not streamed): constant, eccentric overload, chains (force vs. position ramp), bands (force vs. position), isokinetic (velocity-capped), spotter (force reduction when concentric velocity < threshold for > 300 ms).

## 6. Safety concept (summary)
Hazards → measures:
1. Sudden full-force application → ramp ≤ 3 kN/s, soft-start, handle-grab detection.
2. Rope snap / handle release → spool overspeed → torque cut < 10 ms + phase-short brake; rope guard.
3. Software hang → watchdog chain (Pi → MCU 100 ms; MCU IWDG 10 ms) → ramp down then STO.
4. Power loss → drives unpowered; phase-short NC relay gives viscous damping; rope goes slack (no yank).
5. Electrical → SELV 48 V bus, RCD, fused, metal enclosure earthed.
6. Rack failure → 4× ultimate design, bolt torque checks, safeties mandatory when barbell training.
7. Tip-over → integrated platform, anchors, platform-occupancy interlock (flag).

## 7. Open issues (v1)
1. 2.5 m/s at low load needs field weakening — verify motor/drive capability.
2. Peak dual-station power exceeds PSU — define limiter & bus cap sizing.
3. Pull-up bar stress — need brace or larger bar.
4. Anti-tip when user off platform.
5. Spool width 190 mm → fleet angle vs. floor sheave distance.
6. ODrive S1 current vs. motor peak current (Kt-dependent).
7. 48 V 1 kW low-voltage servo availability/price.
