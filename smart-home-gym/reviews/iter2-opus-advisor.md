# FORGE-1 v2 — Advisor Review (iter 2)

Numbers are my hand checks; [est] = confirm against a datasheet.

## 1. Iter-1 findings

| # | Status | Why |
|---|---|---|
| F1 | RESOLVED | atan(72/1932) = 2.1°, under the 2.5° grooved limit |
| F2 | RESOLVED (peak) | 10.1 of 12 Nm. Duty cycle is a new problem (N1) |
| F3 | PARTIAL | STO is only "preferred". SON fallback is firmware-only (N3) |
| F4 | PARTIAL | Logic added, but OR thresholds (N6), 10 J stop dropped, inertia doubled (N2) |
| F5 | PARTIAL | "≥ 9 teeth, SF ≥ 4" is wrong (N4) |
| F6 | RESOLVED | D:d = 16. Check coated OD (≈ 5.5 mm) in 6 mm pitch |
| F7 | PARTIAL | 5 wraps at μ 0.05 leave ≈ 250 N at an M6 clamp on UHMWPE, which creeps. Add a stopper knot or pin eye |
| F8 | RESOLVED | No DC bus |
| F9 | RESOLVED | Direction corrected. My iter-1 F9 had it backwards |
| F10 | RESOLVED* | SF 1.6. *Needs reliable occupancy (N7) |
| F11 | PARTIAL | Joint stop added, no \|ΔF\| trigger |
| F12 | PARTIAL | Knee hold-down added, no row foot-plate |
| F13 | PARTIAL | Floor platform added. Depth likely > 2.05 m (N9) |
| F14, F15, F19, F20 | RESOLVED | Drop-test the straps anyway |
| F16 | NOT RESOLVED | S-type cell has no location, rating or overload link |
| F17 | PARTIAL | Lean concept, optimistic total (N10) |
| F18 | RESOLVED | Keyed lockout not mentioned |

## 2. New problems

**N1 CRITICAL: Drive overload.**
- A 785 N set needs 6.61 Nm, which is 1.65× rated, for 40 s. Motor RMS passes, but the fixed overload curve in the drive does not. Delta-class drives allow 160 % for ≈ 18 s and 200 % for ≈ 8 s [est], so the drive alarms mid-set.
- Eccentric-overload mode alternates 1.49× and 2.53×, an RMS of 2.1×. It trips after ≈ 3 reps.
- *Fix:* get the kit's overload curve. Either fit a 1.5 kW 110-flange servo (5 Nm / 3000 rpm / 15 Nm peak, giving 1.32× and 67 % peak) or derate SR-09. Firmware I²t must model the drive curve, not just the motor.

**N2 MAJOR: Reflected inertia.**
- A stock Ø280 mm aluminium 110T pulley has J ≈ 0.029 kg·m², which is 18 kg at the rope. With rotor (2.3 kg) and spool (1.1 kg) the total is ≈ 22 kg; v1 was 9.5 kg.
- Rope stiffness of 50–130 kN/m against that mass resonates at 7.6–12 Hz, below SR-11's 20 Hz.
- An abrupt stop at 2 m/s with a 100 N setting overruns 0.26 m of slack (13 kg case).
- At 1.5 m/s the stored energy is ≈ 25 J, more than a bumper ball absorbs.
- *Fix:*
  - Use a lightened rim/web pulley (≈ 10 kg reflected) and add the requirement m_refl ≤ 13 kg.
  - Add acceleration feed-forward.
  - Add pay-out overrun braking.
  - Redefine SR-11 as torque bandwidth, with the rope-force loop ≤ 5 Hz.
  - Fit a handle stop rated ≥ 25 J.

**N3 MAJOR: STO and the analog interface.**
- Generic 80ST/AASD kits (USD 250–330) usually have no STO, only SON/EMG firmware inputs, and may lack DB at ≤ 1 kW. Kits with STO (Delta B3, Inovance SV660, Leadshine EL) cost ≈ USD 450–700 each [est].
- *Fix:*
  - Require STO, or keep iter-1's motor-side break-before-make phase-short contactor (SON off → 20 ms → contactor).
  - Set drive torque limits: reel-in ≤ 10.1 Nm, pay-out ≈ 0.5 Nm. This clamps in hardware and the motor can never push rope out.
  - Read back the drive's torque monitor.
- 0 V = zero torque fails safe (limp rope, caught by the slack fault). 0.7 N/LSB is fine with auto-zero.
- DB drag while the user holds the handle under STO is ≈ 500–650 N at 1 m/s [est]. It only damps and never reverses, so document it.
- "STO, then K1 at 200 ms" is Cat 0, not Cat 1. Cat 0 is correct; fix the label.

**N4 MAJOR: Belt.**
- 22T:110T at 200 mm centres gives 112° of wrap, so 6.8 teeth in mesh, and only 32 mm between rims.
- 22T 8M-30 at 2500 rpm is rated ≈ 12–15 Nm [est], so SF on peak is ≈ 1.3.
- 22T is below the ≈ 24–28T minimum for 2500–3000 rpm [verify].
- *Fix:* 24T:120T at ≥ 280 mm centres (≈ 8.3 teeth), 50 mm wide or 8MGT-30. Re-check N2.

**N5 MAJOR (CAD-blocking): Carriage geometry.**
- (a) The full sleeve on the rear upright (travel 0.15–1.95 m) cannot pass the strap-safety brackets (0.25–1.30 m), the top side rail or its fixings.
- (b) A closed fixed guard cannot release the rope at the carriage's height.
- (c) With the spool 350 mm behind the upright, the up-strand is an unguarded free run at 10°, an entanglement hazard. "Both strands on the outer face" is inconsistent with that.
- (d) If the exit swivel is not forward of the front face, inward pulls saw the rope on the corner.
- *Fix:*
  - Put a dedicated outboard bolt-on track (50×50 tube) on each rear upright with an outward-open rope channel. The guide sheave runs in the channel and the rack faces stay free.
  - Enclose the up-strand in a tube.
  - Mount the exit sheave forward.
  - Define 1.95 m as the exit-sheave height.

**N6 MAJOR: Release-detection false trips.**
- The "accel > 15 m/s²" condition is OR-ed and fires in normal use. A 0.8 m eccentric in 0.4 s peaks at ≈ 25 m/s². Relaxing to 50 % at 785 N gives 392/13 ≈ 30 m/s².
- The fixed "50 % drop" does not scale: at 200 N a released handle still reads ≈ 90 N.
- *Fix:* trip when F_rope < max(0.3·F_cmd, 30 N) AND a_reel > 0.6·F_cmd/m_refl for ≥ 2 ms. Tune on logged reps.

**N7 MAJOR: Platform.**
- The 4 × 50 kg cells give 200 kg of capacity. A 120 kg user with a 2.4 kN linked pull is 365 kg; a 300 kg squat plus the user is 420 kg; drops are worse.
- A damaged cell may read "occupied" and lift the tip cap. Curb friction corrupts weight.
- *Fix:*
  - Fit steel hard stops with a 0.2–0.3 mm gap, or use 200 kg cells with stops.
  - Use elastomer lateral bumpers with a ≥ 3 mm gap.
  - Add cell plausibility checks.
  - Decide whether the 480 mm apron is instrumented; if not, front-standing cable work is capped at 200 N.
- The stack is ≈ 63 mm, not flush with 50 mm rails. Drop the base ply.

**N8 MINOR–MAJOR: Mains.**
- Eccentric draw is ≈ 720/0.95 + 450 W copper loss [est] ≈ 1.2 kW per station, so 2.4 kW for two, above 2.3 kW. At PF ≈ 0.6 that is ≈ 17 A bursts on a 10 A MCB, so the governor must act on measured input current.
- Two drives plus filters leak ≈ 5–15 mA. Use a type A/F RCD and measure leakage.
- Drive logic is mains-fed, not 24 V. Resistors exceed 200 °C: guarded, vented box.
- Pre-wired IP2X DIN enclosure, PE bonded to rack and motors, competent-person check.

**N9 MINOR: Footprint.** The pod needs ≈ 450 mm, so depth is ≈ 2.15 m. Define its envelope.

**N10 MAJOR: Cost [est].**

| Item | USD |
|---|---|
| Rack + freight | 650–850 |
| Servo kits with STO | 900–1,400 (generic: 550–650) |
| Mechanics | 900–1,200 |
| Electronics | 650–900 |
| Platform | 200–320 |
| Misc | 350–500 |
| **Total** | **≈ 3.6–5.1k (≈ 3.4k with generic drives)** |

USD 2,850 is not credible. Budget USD 3.5–4.0k + 10 %.

## 3. Verdict

**Freeze WITH CONDITIONS.** Freeze frame, platform layout, safety architecture and software split now. Hold pod and carriage CAD for v3 items 1–4.

## 4. Required v3 changes (fix details in §2)

1. Servo kit selection and sizing (N1, N3).
2. Outboard carriage track (N5).
3. Inertia budget ≤ 13 kg (N2).
4. Belt (N4).
5. Release logic (N6).
6. Platform cells (N7).
7. Rope load cell (F16).
8. Rope anchor and linked-mode ΔF trigger (F7, F11).
9. Electrical (N8).
10. Cost re-baseline, pod envelope and row foot-plate (N9, N10, F12).
