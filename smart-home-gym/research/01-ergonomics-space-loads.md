# 01 - Ergonomics, Space, House Constraints and Loads

Confidence key: [S] = source-verified in search; [K] = engineering/literature knowledge, not re-verified (check before freezing design); [C] = calculated here.

## 1. Movements and travel needed
Cable travel = hand-path length of the movement, plus margin. Multiply by pulley ratio (see REQ). Values [C]/[K] using 95th-pct male (~1.87 m, arm ~0.80 m).

| Movement | Handle path / cable travel | Station height / geometry |
|---|---|---|
| Standing OHP / press (cable) | pulley low (0.3 m) to overhead reach ~2.3 m: ~1.0-1.2 m travel | low pulley |
| Lat pulldown | ~0.7-0.9 m (arms-up reach to chin) | high pulley ~2.0-2.3 m, seated |
| Seated/standing row | 0.6-0.8 m | mid 0.9-1.2 m |
| Cable fly / crossover | 1.0-1.5 m per hand (arc), arms span ~1.9 m | hi/mid/low pulleys, handles able to pass centre |
| Curl, triceps pushdown | 0.5-0.7 m | low / high |
| Face pull, Pallof, woodchop | 0.4-1.2 m (woodchop high-to-low ~1.5 m) | full height range |
| Deadlift / RDL via cable (floor-to-lockout) | 0.7-1.1 m | lowest pulley <=0.2 m |
| Lunge/split squat/step-up with cable | 0.5-0.8 m body travel | low |
| Squat / bench / OHP barbell | rack-based (bar path 0.4-0.7 m squat; bench 0.3-0.5 m) | see section 2 |
| Pull-up / chin-up | hang 2.1-2.4 m grip height; ~0.6 m stroke | bar must clear head |

Design rule: usable handle stroke >= 2.0 m (aim 2.5 m). With a 2:1 pulley reduction the drum must pay out 2x the handle stroke (>=5 m rope incl. margin). Commercial arms give roughly 2-2.5 m [K].

## 2. Anthropometrics
Reference: ANSUR II (US Army, n=4082 men, 1986 women) https://www.openlab.psu.edu/ansur2/ ; datasets via https://ph.health.mil/topics/workplacehealth/ergo/Pages/Anthropometric-Database.aspx. Search did not return the percentile tables; the figures below are approximate [K] and should be recomputed from the public CSVs (stature, span columns). Also cross-check with EN/ISO 7250-1 and DIN 33402-2.

| Dimension | 5th F | 95th M |
|---|---|---|
| Stature | ~1.53 m | ~1.87 m |
| Arm span (~stature) | ~1.55 m | ~1.93 m |
| Standing overhead reach (grip) | ~1.85 m | ~2.30 m |
| Shoulder height | ~1.25 m | ~1.55 m |
| Elbow height | ~0.95 m | ~1.20 m |
| Arm length (shoulder-grip) | ~0.62 m | ~0.80 m |

Implications:
- Pull-up bar: grip height 2.1-2.3 m lets 5th F jump/step to it; ceiling-limited to leave >=0.3 m head clearance above a 95th-M pull-up (chin over bar means head ~0.25 m above bar): frame top <= ceiling - 0.05 m, bar at ~2.15-2.25 m for 2.4 m ceiling. Hang without touching floor for 95th M needs bar >= ~2.25 m (feet clear). Conflict in 2.4 m rooms: use removable floor-height platform inset or lowered bar (~2.15 m) with knees-bent hang; or bar with adjustable height.
- Frame height: 2.2-2.3 m typical commercial racks (power rack 2.2-2.3 m). 2.30 m max fits 2.4 m ceilings with 0.1 m margin; ceiling-fit is a hard constraint.
- J-cup (squat unrack) height: shoulder-level-minus-bar: roughly 0.80-1.55 m (5th F lower ~0.85 m; 95th M ~1.50 m standing unrack bar height). Bench press j-cup (bench ~0.43 m + chest ~0.2): ~0.55-0.95 m. Hole spacing <=50 mm (commercial standard 50 mm / 2 in; some Westside 25 mm) [K].
- Safety arm/spotter height: squat bottom bar height ~0.45-1.0 m; safeties must catch below the lowest bar position: adjustable 0.25-1.3 m.
- Pulley carriage range: lowest 0.2 m (deadlift/curl) or lower to 0.1 m; highest >=2.1 m (lat pulldown for 95th M seated with arms up ~2.3 m ideal; lock at 2.0-2.2 m acceptable). Standard commercial ~0.15-2.1 m [K]. Steps <=25-50 mm or continuous motorized.
- Rack inner width: Olympic bar 2.2 m, 1.3 m (51 in) between uprights standard for 2.2 m bar sleeves (inner width ~0.95-1.05 m for wide-uprights); 0.9-1.1 m gap clearances for bench.

## 3. Room / house constraints
- Ceiling: 2.4 m (8 ft) most common US/EU; 2.5-2.7 m newer builds; basements often 2.2-2.4 m (code min US IRC 7 ft / 2.13 m) [K]. => frame <= 2.3 m; pull-up/OHP overhead clearance is the limiting factor (OHP with bar overhead: 95th M bar height ~2.20 m + 0.1 m).
- Footprint: standard power rack 1.2 x 1.2 m; with two cable stations in a freestanding cage ~1.4-1.8 m wide x 1.3-1.5 m deep. Barbell 2.2 m -> side clearance 0.3-0.5 m per side.
- Clearance (EN ISO 20957-1/-2): standard defines the "training area/free space" per machine; the 2024 editions are current https://www.evs.ee/en/evs-en-iso-20957-1-2024 , https://www.iso.org/standard/81908.html. The 0.6 m safety clearance figure was not verifiable from public snippets [paywalled]; treat 0.6 m free zone around user area as design assumption [K]. Total working room ~2.6 x 2.8 m for a rack with 0.6 m clearance + bench storage ~ 3.0 x 3.0 m.
- Floor loading: US residential live load 40 psf = 1.92 kPa (IRC Table R301.5; sleeping rooms 30 psf) [K]. Rack mass ~120-200 kg + 300 kg plates + user over ~1.5 m^2 => ~3-4 kPa localized: acceptable on slab/ground floor; upper floors need load spreading (platform 1.2 x 2.4 m min.) and joist spanning. Point load per upright with 300 kg bar+ 150 kg frame: ~1.5-2.5 kN per foot.
- Flooring/platform: 12-19 mm rubber mats (2 x 3/4" stall mats) or plywood platform 18 mm + rubber; platform drop zone 1.2 x 2.4 m (deadlift).
- Power: US 120 V / 15 A circuit = 1.8 kW continuous 80% = 1.44 kW; EU 230 V / 10-16 A = 2.3-3.7 kW (continuous 80%: ~1.8-2.9 kW) [K]. Two motors at peak ~1.5-3 kW each exceed a 15 A circuit => need energy buffer (supercap / battery / DC bus capacitors) and peak power limiting; regenerative eccentric phase returns energy to DC bus (reduces draw).
- Noise: <70 dBA at 1 m (apartment use) target [K].
- Anchoring: freestanding needs counter-ballast or footprint ~1.5 m wide with ~80-150 kg plate storage pegs as stability ballast; tipping check with 100 kg cable pull at 2 m height.

## 4. Resistance requirements
Commercial benchmarks (marketing figures; cited third-party):
- Tonal: 200 lb (91 kg) max; eccentric mode adds up to +60% (see https://connectthewatts.com/2024/05/13/best-tonal-alternatives-in-2024/ and https://tonal.com/blog/will-tonal-be-strong-enough-for-me) [S]
- Speediance: up to 220 lb / 100 kg; eccentric 120-150% of concentric (https://www.speediance.com/pages/faq) [S]
- Vitruvian Trainer+: 200 kg (440 lb) total (two cables, 100 kg each) (https://www.garagegymreviews.com/vitruvian-trainer-review) [S]
- Gym-grade weight stacks: 90-135 kg/station [K].

Per-station target: 100 kg (~980 N) concentric continuous each side with eccentric to 150 kg (1.47 kN) peak; 2 stations simultaneously => 200 kg total (e.g., two-arm cable row/lat pulldown). Pulldown/row max for 95th-M strong user ~1.0-1.2 x BW (~100 kg); heavy standing OHP cable ~60 kg; cable crossover total >=80 kg.

Speed/power [C]:
- Rep velocity: typical concentric 0.25-0.5 m/s (grind), 0.5-1.0 m/s (hypertrophy, ~60-80% 1RM), 1.0-1.3 m/s (power/explosive in machine, 30-50% 1RM). Velocity-based-training benchmarks: velocity loss 20-40%, 1RM minimum velocity thresholds squat ~0.30 m/s, bench ~0.17 m/s, deadlift ~0.15-0.30 m/s [K] (Gonzalez-Badillo & Sanchez-Medina 2010; verify).
- Peak cable speed: explosive (cable throws, woodchop, kettlebell-style) 2-3 m/s [K]; hand speed of punches up to 5-6 m/s (out of scope). Design: 2.5 m/s max retract/pay-out, 3.0 m/s transients.
- Peak mechanical power = F * v: 100 kg (980 N) at 1.0 m/s = ~1.0 kW (concentric). With 50 kg (490 N) at 2.5 m/s = 1.2 kW. Eccentric 150 kg x 0.5 m/s = 0.74 kW (regen). Per station peak ~1.0-1.5 kW mechanical; with 85% efficiency, 1.2-1.8 kW electrical -> two stations 2.4-3.6 kW peak vs 1.4 kW continuous at 120 V => buffering needed; average power in a set is ~30-50% of peak [C].
- Motor/drum: 980 N on a 45 mm-radius drum = ~44 Nm drum torque at 1:1. A 2:1 movable pulley halves rope tension (490 N, ~22 Nm) but doubles rope speed (5 m/s at 2.5 m/s handle), so pick ratio from the motor's torque-speed envelope [C].
- Required control latency <5 ms current loop; load-cell/encoder rate >=1 kHz [K].
- Rope: >=3 mm Dyneema (UHMWPE) rated >= 8 kN, safety factor >=5 on 1.5 kN peak (ISO 20957-2 cable safety factors ~ requires cable breaking strength >= ~4-5x max load) [K].

## 5. Barbell rack loads
- Typical commercial rack ratings: squat 450-900 kg (1000-2000 lb); home racks 450-680 kg; J-cups often 450 kg static; safeties 450 kg [K].
- User's loaded bar for strong lifter: 300 kg; plates sized 20 kg x ~ (rack to hold ~300 kg bar + user BW 100 kg for safeties on dumped bar).
- Dropped bar onto safeties: energy = 300 kg x 9.81 x 0.4 m = ~1.2 kJ. Peak force depends on stiffness; practical design equivalent is 2-3x static load (use 2.5 => ~11 kN per pair for a 450 kg rating). Confirm by drop test per ISO 20957-2 methods [C].
- Bench: 300 kg bar + user; barbell racks use bench load 450 kg.
- Pull-up: static 1.0-1.2 kN (100-120 kg); kipping/dynamic 2-3 x BW (e.g., 100 kg user = 2-3 kN) [K]; design for 3 kN static-equivalent at bar + frame stiffness; bar deflection <3 mm; frame sway low: lateral stiffness test at 0.5 kN horizontal at top.
- Tipping/anchoring: pull-up kip with horizontal component ~0.3x BW.
- Cable arm cantilever: 100 kg at 0.6 m offset => 590 N·m moment on carriage + 1.5 factor.

## 6. User features valued in smart gyms
- Digital weight modes: spotter mode (auto-reduces load when bar stalls / user slow), eccentric overload (+20-60%, Tonal/Speediance), chains mode (load ramps with extension), band mode (variable resistance), isokinetic/damper, constant-tension drop sets, and rep counting/velocity feedback (VBT), power output graphs [S/K: Speediance variable resistance https://www.speediance.com/blogs/fitness/variable-resistance-training].
- Rep counting accuracy, camera/IMU form feedback (ROM, tempo, symmetry), program library, auto-weight suggestions via 1RM/RIR estimation, safety (instant release <50 ms on fault, E-stop, cable slack detection).
- Quiet operation, quick-change handles/attachments, small footprint, workout history/export (open data), offline use [K].

## 7. Design requirements derived
- REQ-01: Overall frame height <= 2.30 m; footprint <= 1.5 m W x 1.6 m D (excluding bench/bar storage); mass ~150-250 kg incl. ballast to resist tipping.
- REQ-02: Pull-up bar grip height 2.15-2.25 m (or adjustable); frame rated 3 kN dynamic at bar (kipping 3x BW of 100 kg).
- REQ-03: J-cups adjustable 0.55-1.55 m in <=50 mm steps (25 mm near bench range); rated 450 kg static each pair.
- REQ-04: Safety arms/spotter pins adjustable 0.25-1.30 m, rated 450 kg static with dynamic factor 2.5 for a 0.4 m drop.
- REQ-05: Cable carriage height range 0.15-2.10 m (stretch goal 2.25 m); stepless or <=25 mm indexing; motorized or lockable.
- REQ-06: Handle stroke >= 2.0 m per station (aim 2.5 m); cable drum capacity >= 5 m rope at chosen ratio.
- REQ-07: Per-station force 100 kg (980 N) concentric continuous, 150 kg (1.47 kN) peak eccentric; rope breaking load >= 8 kN (SF >=5).
- REQ-08: Max cable speed 2.5 m/s (3 m/s transient); force step response <20 ms; control loop >=1 kHz, load-cell/encoder >=1 kHz.
- REQ-09: Peak mechanical power per station ~1.5 kW; system peak 3 kW; mains draw limited to <=1.4 kW (120 V/15 A) or <=2.9 kW (230 V/16 A) with DC-bus/battery buffer and regeneration.
- REQ-10: Room assumption: ceiling >= 2.4 m; floor clear zone 0.6 m around rack footprint (verify against EN ISO 20957-1/-2:2024 text); platform 1.2 x 2.4 m min with 12-19 mm rubber over plywood; floor loading <= 1.9 kPa residential on upper floors via spread platform, or ground floor only.
- REQ-11: Noise <70 dBA at 1 m; E-stop and cable-slack fault release <50 ms.
- REQ-12: Features: spotter mode, eccentric overload to +60%, chains/band modes, rep counting/VBT with 1 kHz bar-speed, form feedback via IMU/camera.
- REQ-13: Anthropometric design range: 5th-pct female (1.53 m) to 95th-pct male (1.87 m); validate against ANSUR II CSVs before freezing (https://www.openlab.psu.edu/ansur2/).

## Open items (to verify)
- Exact ISO 20957-2:2024 free-space and cable safety-factor clauses (paywalled; buy or obtain from national body).
- ANSUR II percentile tables (compute from public CSVs).
- Impact-factor for safety arms: do a drop test / FEA.
