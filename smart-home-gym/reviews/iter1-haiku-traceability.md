# Traceability and consistency review, iteration 1

Scope: `architecture/ARCHITECTURE.md` (v1, sections 0-7) against the "Design requirements derived" sections of `research/01-04`. Check only; no redesign. No other files were edited.

Conventions:
- **SR status.** Covered = a design element or calculation in sections 2-6 meets the SR. Partial = only some clauses are addressed. Not met = a section 4 calculation shows failure. None = no design element.
- **Research REQ status.** The ARCHITECTURE header says the SR table "supersedes per-report REQ numbers", but it does not list individual value changes. A research REQ is therefore counted as reflected only when an SR or design element covers it with the same value, or the SR text states the change. A value changed without a stated reason is listed as "value changed, not explicitly superseded".
- Numbers were recomputed where the document states them. Arithmetic that checks out is not listed.

---

## 1. SR coverage (SR-01 to SR-20)

| SR | Requirement (abridged) | Where addressed | Status | Comment |
|---|---|---|---|---|
| SR-01 | Frame height 2134 mm; fits 2.40 m ceiling | §0, §3.1 | Covered | 2134 mm stated in §3.1. Ceiling check only in §0. |
| SR-02 | Footprint ≤ 1.50 W × 1.85 D | §3.1 | Covered, dimensions conflict | Width 1220 mm is fine. Depth: 1220 frame + 450 rear base extension + 480 front apron = 2150 mm if additive (see 3a-3). Platform alone is 1700 mm. |
| SR-03 | Rated bar load 300 kg; ultimate ≥ 4×; no set at 1.5× | §3.1 (M16 joints), §6.6 | Partial | 300 kg is not stated in the design. No J-cup, arm or rack structural calculation. |
| SR-04 | Safety arms survive 227 kg dropped 0.30 m (impact factor ≥ 3) | §6.6 only | **None** | §6.6 says only "safeties mandatory". No arm design, hook plate or strength calculation. |
| SR-05 | Pull-up bar: 3 kN dynamic, stress ≤ 0.6 Fy | §3.1, §4.4, §7.3 | Covered, numeric conflict | Braced stress 153 MPa. §4.4 says this needs Fy ≥ 400 MPa, but the 0.6 Fy rule needs only ≥ 255 MPa (see 3a-2). Bar choice open in §7.3. |
| SR-06 | J-cup 0.55-1.55 m; safeties 0.25-1.30 m; 50 mm pitch (25 mm insert zone) | §3.1 | Partial | Hole pitch is 50.8 mm, not 50 mm. Hole diameter is given as 25.4 mm (see 3a-1). J-cup and safety ranges are not defined in the design. The 25 mm insert zone is absent. |
| SR-07 | Carriage 0.15-1.95 m; 50 mm index; pop-pin with lock sensor | §3.2, §4.4 | Covered | 16 mm pin, lock sensor present. 1.95 m top is used in §4.4 but not stated as a range in §3.2. Conflicts with research 01 lat-pulldown reach (section 2). |
| SR-08 | Handle stroke ≥ 2.5 m per station | §3.2 | Covered | Rope budget 2.5 + 1.8 + 3 wraps sums to 5.05 m, not the stated 4.9 m (see 3a-4). |
| SR-09 | Set 785 N; peak concentric 980 N; peak eccentric 1275 N; combined 200 kg | §4.1, §4.2 | Covered, partial | Set, eccentric and continuous limits are checked in §4.1. Peak concentric and the 200 kg combined case are not checked. |
| SR-10 | ≥ 1.2 m/s at 785 N; ≥ 2.5 m/s at ≤ 300 N; overspeed trip 3.0 m/s | §4.2, §6.2, §7.1 | Covered, not met at nominal | 3000 rpm gives 2.09 m/s. 2.5 m/s needs field weakening, flagged in §7.1. The 3.0 m/s trip value is not stated in §6. |
| SR-11 | Force accuracy ±2 % FS; step response < 20 ms; outer loop 1 kHz | §5, §6 | Partial | 1 kHz safety/outer loop is stated. ±2 % FS, the 20 ms step response and calibration are not in the design. |
| SR-12 | Rope MBS ≥ 12.75 kN (10 × 1275 N); D:d ≥ 15 (UHMWPE) | §3.2, §3.3 | Covered, spool conflict | 6 mm UHMWPE with MBS ≈ 30 kN. Sheave D:d = 90/6 = 15. Spool D:d = 80/6 = 13.3, below 15 if SR-12 applies to the spool (see 3a-5). |
| SR-13 | Mains ≤ 1.44 kW continuous (120 V/15 A); firmware power limiter | §2, §4.2 | Covered, input-power conflict | Limiter is stated. A 1.5 kW PSU output at about 90 % efficiency draws about 1.67 kW from the mains, so the limit must act on input power (see 3a-6). |
| SR-14 | Regen energy dissipated or stored; bus OV trip 58 V | §2, §4.3 | Partial | Chopper start 54-56 V and 500 W resistor are present. The 58 V OV trip is not in the design. The chopper is sized per station but is shared on the bus (see 3a-7). |
| SR-15 | Safety functions on MCUs independent of Linux (E-stop, overspeed, overcurrent, link loss, force plausibility, slack/snap) | §2, §5, §6.2-6.4 | Covered | Overcurrent has no assigned owner in the supervisor. E-stop is a hardware relay, which is acceptable. |
| SR-16 | Slack/snap torque cut < 10 ms; E-stop to STO < 50 ms | §6.2, §2 | Partial | 10 ms torque cut is stated. E-stop-to-STO timing and the STO mechanism are not stated. |
| SR-17 | Anti-tip: stable against 2 × 1 kN at 2.0 m with SF 1.5 | §4.4, §6.7, §7.4 | **Not met** | Residual case (user off platform): restoring moment 2.47 kN·m against 4.0 kN·m unfactored and 6.0 kN·m with SF 1.5. Mitigation (anchor or firmware cap) is only an open item. |
| SR-18 | Noise < 70 dBA at 1 m at 1 m/s cable speed | none | **None** | No acoustic element. Belt drive and steel enclosure are listed without any noise measure. |
| SR-19 | Local-first; no mandatory cloud; camera off by default; on-device inference | §5 | Partial | On-device Hailo inference and local PWA are implied. "Camera off by default" and the no-cloud statement are not in the design. |
| SR-20 | Build cost ≤ USD 3,500 (stretch ≤ 3,000) | none | **None** | No BOM or roll-up in §2-6. Research sums: frame 600-1,100 + drivetrain 1,500-2,100 + electronics 900-1,500 = 3,000-4,700. E-stop/contactor and drive costs appear in both research 02 and 04, so the total may be double-counted. |

**No design coverage:** SR-04, SR-18, SR-20.
**Not met by the document's own calculations:** SR-10 (at nominal speed), SR-17 (anti-tip).

---

## 2. Research REQs not reflected in, or explicitly superseded by, an SR

Of 53 research REQs (R01: 13, R02: 14, R03: 11, R04: 15), 16 are reflected without a gap: R01-08, R01-13, R02-02, R02-04, R02-07, R02-11, R02-13, R03-02, R03-03, R03-06, R04-01, R04-03, R04-04, R04-09, R04-10, R04-11. (R02-04 is covered by SR-12, but the rope is 6 mm, not the 4-5 mm the research gives.) The other 37 are listed below.

| Research REQ | Requirement (abridged) | Architecture coverage | Verdict |
|---|---|---|---|
| R01-REQ-01 | Frame ≤ 2.30 m; footprint ≤ 1.5 W × 1.6 D excluding bench; mass 150-250 kg incl. ballast | SR-01 height matches. SR-02 uses 1.85 D (depth changed without note). Mass is not in any SR; §4.4 implies 280 kg (160 + 70 + 50). | Value changed; mass not reflected |
| R01-REQ-02 | Pull-up grip 2.15-2.25 m or adjustable; frame rated 3 kN dynamic | SR-05 has 3 kN. Grip height is not stated. The bar at frame top (2134 mm) sits at about 2.13-2.15 m. The R01 §2 conflict with the 2.4 m ceiling is not addressed. | Partial |
| R01-REQ-03 | J-cups 0.55-1.55 m in ≤ 50 mm steps (25 mm near bench); 450 kg static per pair | SR-06 ranges match. SR-03 uses a 300 kg rating; the 450 kg value is not carried. | Load value changed without note |
| R01-REQ-04 | Safeties 0.25-1.30 m; 450 kg static; dynamic factor 2.5 for a 0.4 m drop | SR-06 ranges match. SR-04 uses a 0.30 m drop and factor ≥ 3 (from R03). | Load and drop values changed without note |
| R01-REQ-05 | Carriage 0.15-2.10 m (stretch 2.25 m); stepless or ≤ 25 mm indexing | SR-07 uses 1.95 m top and 50 mm index. R01 §1 needs a lat-pulldown high pulley at 2.0-2.3 m, which 1.95 m cannot reach. | Value changed; functional gap |
| R01-REQ-06 | Handle stroke ≥ 2.0 m (aim 2.5 m); drum ≥ 5 m rope at chosen ratio | SR-08 meets 2.5 m. §3.2 rope is 4.9 m at 1:1 (5.05 m by the stated sum). Below the 5 m drum requirement. | Partial |
| R01-REQ-07 | 100 kg concentric continuous; 150 kg (1.47 kN) peak eccentric; rope ≥ 8 kN | SR-09 gives 980 N as peak only, and 1275 N eccentric (noted as "reconciled"). §4.1 continuous capability is 453 N (46 kg). SR-12 rope value meets ≥ 8 kN. | Continuous 100 kg not reflected; eccentric changed with a note |
| R01-REQ-09 | Mains ≤ 1.4 kW (120 V); ≤ 2.9 kW (230 V/16 A); system peak 3 kW; station peak 1.5 kW | SR-13 meets 1.44 kW. §0 uses 230 V/10 A (1.84 kW at 80 %), not 16 A. Station peak and system peak are not stated. | Partial |
| R01-REQ-10 | Ceiling ≥ 2.4 m; 0.6 m clear zone; platform ≥ 1.2 × 2.4 m; floor load ≤ 1.9 kPa | §0 ceiling matches. Platform is 1220 × 1700 mm (§3.1), short of 2.4 m. Clear zone and floor load are absent. | Partial; platform depth conflict |
| R01-REQ-11 | Noise < 70 dBA at 1 m; E-stop and cable-slack release < 50 ms | E-stop timing is in SR-16 (not verified in design). No noise element (SR-18 has no coverage). | Noise not reflected |
| R01-REQ-12 | Spotter; eccentric overload to +60 %; chains and bands; 1 kHz bar-speed VBT; IMU or camera form feedback | §5 lists the modes. Design eccentric peak is +30 % (1275 / 980 N), not +60 %. 1 kHz bar-speed and IMU are not stated. Camera is optional in §5. | Partial; +60 % not reflected |
| R02-REQ-01 | Cable force 0-1000 N per station; accuracy ±2 % or 2 N | SR-09 envelope goes to 1275 N peak eccentric (1000 N not stated). SR-11 gives ±2 % FS, without the "or 2 N" clause. | Value changed without note |
| R02-REQ-03 | Speed 2.5 m/s below 40 kg; ≥ 1.5 m/s at full load; overspeed trip 3 m/s | SR-10 gives ≥ 1.2 m/s at 785 N, 2.5 m/s at ≤ 300 N, trip 3.0 m/s. | ≥ 1.5 m/s full-load value replaced without note |
| R02-REQ-05 | Single-layer grooved spool; fleet angle ≤ 1.5°; ≥ 3 m rope | §3.3 single-layer groove and rope capacity are present. Fleet angle is not stated (open item §7.5). | Partial |
| R02-REQ-06 | 48 V bus; OV trip 58 V; chopper 54-56 V; 125-200 A DC fuse and contactor; precharge | SR-14 gives 58 V OV. §2 has chopper 54-56 V, precharge and K1 contactor. Fuse rating not stated. | Partial |
| R02-REQ-08 | Power-loss behaviour: dynamic brake; holding brake engaged only below 0.2 m/s; clockspring slack retraction | §6.4 has phase-short relay only. Holding brake and clockspring are absent. | Not reflected |
| R02-REQ-09 | Winding and MOSFET temperature sensing; derate at 80 °C; trip at 110 °C; stall-hold time limit | §5 has NTC sensors; §4.1 has an I²t duty model. Thresholds and hold time limit are absent. | Partial |
| R02-REQ-10 | Force ramp ≤ 3 kN/s; soft-start 0.5-1 s; no-load retraction ≤ 30 N and ≤ 1 m/s | §2 and §6.1 give the ramp limit. Soft-start and retraction limits are absent. | Partial |
| R02-REQ-12 | E-stop: mushroom and lanyard; dual-channel relay; Cat 0 STO; Cat 1 for soft faults; PL c/d | §2 has mushroom, lanyard and dual-channel relay. Cat 0/Cat 1 split and PL target are absent. | Partial |
| R02-REQ-14 | Design to EN ISO 20957-1/-2 class H; UL 1647 concepts | None | Not reflected |
| R03-REQ-01 | Uprights A500 Gr B or S355J2H, 2×3×3.0 mm, Fy ≥ 290 MPa, mill cert; height ≤ 2200 mm | §3.1 uses A500 Gr C or S355J2H (Fy 345 MPa). Height 2134 mm matches. No mill-cert requirement. | Grade changed (stricter); mill cert not reflected |
| R03-REQ-04 | Pull-up bar ≥ 1.25" × 0.25" wall or solid; span ≤ 1.0 m or braced; stress ≤ 0.5 Fy at 2.0 kN | SR-05 uses 0.6 Fy at 3 kN. Span is braced at 559 mm. | Criterion and load changed without note |
| R03-REQ-05 | Anti-tip: 2 × 1 kN at 2.0 m, SF 1.5; base depth ≥ 1.5 m; anchors ≥ 5 kN each, or platform ≥ 100 kg | SR-17 is taken, but not met (section 1). Base depth is 1.67 m if the extension is additive. Platform is 70 kg (§4.4). Anchor rating is absent. | Partial; platform below the 100 kg option |
| R03-REQ-07 | Carriage on unholed faces; UHMW pads; pop-pin ≥ 12 mm; clearance ≤ 0.5 mm; lock sensor | §3.2 covers faces, pads, 16 mm pin and sensor. Clearance absent. | Partial |
| R03-REQ-08 | Sheaves ≥ 80 mm; sealed 6203 bearings; cable guards; swivel eye SWL ≥ 800 kg | §3.2 has 90 mm sheaves and 6203-2RS. Cable guards and swivel SWL absent. | Partial |
| R03-REQ-09 | Top deflection < 10 mm under 1 kN lateral (racking) | None | Not reflected |
| R03-REQ-10 | Powder coat with masked contact faces; sensor access on carriage | None | Not reflected |
| R03-REQ-11 | Frame budget ≤ USD 1,100 built or ≤ USD 700 bought | None. SR-20 has no roll-up. | Not reflected |
| R04-REQ-02 | Current loop ≥ 10 kHz; outer loop ≥ 1 kHz; state stream ≥ 200 Hz | 1 kHz outer loop is in SR-11 and §5. Current-loop rate and 200 Hz stream are absent. | Partial |
| R04-REQ-05 | Load cell rated ≥ 1.5× max tension, with mechanical overload stop; known-weight calibration in UI | §5 gives a 300 kg cell (≥ 1.5 × 1275 N). Overload stop and calibration are absent. | Partial |
| R04-REQ-06 | Handle position resolution ≤ 0.1 mm; velocity filter latency < 20 ms | §5 has AS5047P on the spool (14-bit, about 0.015 mm at the spool). Latency is absent. | Partial |
| R04-REQ-07 | Rep counter with hysteresis and minimum ROM; per-rep MCV, PV, power, TUT; ≥ 98 % accuracy | §5 says "rep/VBT analytics" only. | Partial |
| R04-REQ-08 | Spotter and eccentric overload are opt-in, with a configurable ceiling and instant user cancel | §5 lists the modes. Opt-in, ceiling and cancel are absent. | Partial |
| R04-REQ-12 | Signed OTA with rollback; applied only when both stations are idle and unloaded | §5 has "signed OTA". Rollback and idle gating are absent. | Partial |
| R04-REQ-13 | LAN security: pairing PIN, HTTPS, per-user tokens; safety limits not changeable over network | None | Not reflected |
| R04-REQ-14 | CAN-FD 1-5 Mbit/s with 120 Ω termination; bus-off and timeout as safety faults | §2 has CAN-FD at 1 Mbit/s. Termination and bus-off fault are absent. | Partial |
| R04-REQ-15 | Compute module swappable (Pi 5, Orin Nano, phone) | §5 fixes Raspberry Pi 5 8 GB | Not reflected |

---

## 3. Numeric inconsistencies

### 3a. Within ARCHITECTURE.md

| # | Quantity | Where | Values | Problem |
|---|---|---|---|---|
| 3a-1 | Hole diameter and pitch | §3.1; SR-06; §3.2 | "25.4 mm holes @ 50.8 mm"; SR-06 "50 mm pitch"; pop-pin 16 mm | 25.4 mm is 1 inch, not a hole diameter (research 03 uses 5/8" = 15.9 mm). It looks like the insert pitch. Pitch is 50.8 mm in §3.1 and 50 mm in SR-06/SR-07. Likely typo; confirm. |
| 3a-2 | Pull-up bar yield requirement | §4.4 vs SR-05 | Braced stress 153 MPa; "needs DOM Fy ≥ 400 MPa"; limit 0.6 Fy | At 0.6 Fy, 153 MPa needs Fy ≥ 255 MPa. 400 MPa matches neither 0.6 Fy nor 0.5 Fy (which needs 306 MPa). |
| 3a-3 | Frame depth and footprint | §3.1; SR-02 | Frame depth 1220 mm; rear base extension 450 mm; front apron 480 mm; SR-02 limit 1850 mm | If the extension and apron are additive, total depth is 2150 mm, which breaks SR-02. The design passes only if the extension or apron overlaps the 1220 mm depth. Needs a dimensioned drawing. |
| 3a-4 | Rope budget | §3.2 | Stroke 2.5 m + carriage 1.8 m + 3 dead wraps ≈ 4.9 m; spool circumference 251 mm | 3 wraps = 0.75 m, so the sum is 5.05 m, not 4.9 m. Research 01 REQ-06 needs ≥ 5 m drum capacity, so the stated figure fails it. |
| 3a-5 | Spool D:d ratio | §3.3 vs §3.2 and SR-12 | Spool 80 mm / rope 6 mm = 13.3; sheave 90 / 6 = 15; SR-12 ≥ 15 | Spool ratio is below the SR-12 value. Research 02 uses ≥ 12 for the spool, which 13.3 meets. Decide which applies and state it. |
| 3a-6 | Mains power limit vs PSU rating | §2, §4.2 vs SR-13 | PSU 48 V 1.5 kW output (RSP-1500-48); SR-13 mains limit 1.44 kW | At about 90 % efficiency the PSU draws about 1.67 kW from the mains, above 1.44 kW. The firmware limiter must act on input power, which the document does not say. |
| 3a-7 | Regen chopper capacity | §2 vs §4.3 | §2: one chopper and one 500 W resistor on the shared bus. §4.3: 1.27 kW peak per station, 1.5 kW chopper peak | With both stations eccentric at peak the regen power is 2.55 kW, above the 1.5 kW chopper peak. §4.3 sizes for one station only. |
| 3a-8 | Bus overvoltage | SR-14 vs §2 | SR-14 OV trip 58 V; §2 chopper starts at 54-56 V | Not a conflict, but the 58 V OV trip is not in the design. |
| 3a-9 | Mass budget | §4.4 vs research 01 | §4.4: 160 + 70 + 50 = 280 kg | Research 01 REQ-01 budget is 150-250 kg including ballast. Mass is not an SR. |
| 3a-10 | Olympic shaft fit | §3.1 | "inner 1118 mm; Olympic shaft 1310 mm fits" | A 1310 mm shaft cannot sit within a 1118 mm inner width. Either the fit statement or the width is wrong. Research 01 §2 cites about 1.3 m between uprights. |
| 3a-11 | Pull-up bar section wording | §3.1 vs §4.4 | "solid-equivalent: 31.75 × 6.35 wall DOM"; I = 43,400 mm⁴ | A 6.35 mm wall tube is a tube, not solid-equivalent. The properties used are correct for a tube. Wording fix only. |
| 3a-12 | User mass basis | §0 vs SR-05 | §0: up to 120 kg bodyweight; SR-05: 3 kN for a 100 kg kipping user | Pull-up load basis for a 120 kg user is not stated. Minor. |

### 3b. Architecture values vs research values

| # | Quantity | Architecture | Research | Note |
|---|---|---|---|---|
| 3b-1 | Eccentric peak | SR-09: 1275 N (+30 % over 980 N) | R01 REQ-07: 1.47 kN (150 kg); R01 REQ-12: +60 % | Value and ratio differ. Not stated as superseded. |
| 3b-2 | Concentric continuous | §4.1: 453 N (46 kg) | R01 REQ-07: 980 N (100 kg) continuous | Architecture cannot run 100 kg continuously. Not stated. |
| 3b-3 | Carriage top and index | SR-07: 1.95 m; 50 mm index | R01 REQ-05: 2.10 m (stretch 2.25 m); ≤ 25 mm index | Also affects lat-pulldown reach (section 2). |
| 3b-4 | Spool and rope | §3.3: 80 mm pitch; 6 mm rope | R02 REQ-05: 60 mm (r = 30 mm); R02 REQ-04: 4-5 mm rope | Geometry changed without a note. |
| 3b-5 | Drive motor | §3.3: 48 V 1 kW, 3.18 Nm rated | R02 baseline: 750 W, 2.4 Nm, 80 mm flange, 220 V driver | No source for the 48 V 1 kW servo; R01 §7 lists it as open. |
| 3b-6 | PSU | §2: RSP-1500-48 | R02 baseline: RSP-1000-48 | Output differs; see 3a-6. |
| 3b-7 | Platform depth | §3.1: 1220 × 1700 mm | R01 REQ-10: ≥ 1.2 × 2.4 m | Architecture is 0.7 m short. |
| 3b-8 | Base depth | §3.1: 1220 + 450 mm | R03 baseline: 1.5 m deep base | Ambiguous; see 3a-3. |
| 3b-9 | Platform mass | §4.4: 70 kg | R03 REQ-05: platform ≥ 100 kg (option to anchors) | Architecture does not meet the platform route. |
| 3b-10 | Mains | §0: 230 V / 10 A | R01 REQ-09: 230 V / 16 A, 2.9 kW | Architecture is more conservative; not stated. |
| 3b-11 | Force accuracy | SR-11: ±2 % FS | R02 REQ-01: ±2 % or 2 N | Basis differs. |
| 3b-12 | Speed | SR-10: 1.2 m/s at 785 N | R02 REQ-03: 1.5 m/s at full load | Replaced without a note. |
| 3b-13 | Pull-up stress | SR-05: 0.6 Fy at 3 kN | R03 REQ-04: 0.5 Fy at 2.0 kN | Criterion and load changed without a note. |
| 3b-14 | Safety arm drop | SR-04: 0.30 m, factor ≥ 3, 227 kg | R01 REQ-04: 0.4 m, factor 2.5, 450 kg static | R03 values adopted, but R01 not marked superseded. |
| 3b-15 | J-cup rating | SR-03: 300 kg | R01 REQ-03: 450 kg static per pair | Value changed without a note. |
| 3b-16 | Upright grade | §3.1: A500 Gr C, Fy 345 MPa | R03 REQ-01: Gr B, Fy ≥ 290 MPa | Stricter grade; not stated. |
| 3b-17 | Pull-up grip height | SR-01: 2134 mm frame, bar at top (about 2.13-2.15 m) | R01 REQ-02: 2.15-2.25 m; R01 §2: 95th-percentile hang needs ≥ 2.25 m | Unresolved in both documents. |
| 3b-18 | Pull-up load in R03 calc | R03 §3 calc uses 2.0 kN | SR-05: 3 kN | R03 stress result (183 MPa) is not valid at 3 kN; not rerun. |
| 3b-19 | Build cost | none | Research sums: 3,000-4,700 USD | See SR-20. |

### 3c. Within the research files (these feed the design inputs)

| # | Quantity | Where | Problem |
|---|---|---|---|
| 3c-1 | Safety-arm peak force | R03 §3 | 227 kg × 0.30 m = 670 J absorbed over 5 mm gives 2E/d ≈ 270 kN total (linear estimate), not "20-30 kN". The "2.2 kN per arm at impact factor ≥ 3" figure is also inconsistent: static per arm is 1.11 kN, and × 3 = 3.3 kN. SR-04 relies on this. |
| 3c-2 | Yield unit | R03 §2 | "Fy 290 MPa (46 ksi)": 46 ksi is 317 MPa; 290 MPa is 42 ksi. |
| 3c-3 | Bus capacitor energy | R02 §5 | "10-20 J/mF" is not plausible at 48 V. ½CV² is about 1.2 J/mF at 48 V and 1.7 J/mF at 58 V. The conclusion (too small for regen) still holds. The architecture's 4.7 mF stores about 8 J at 58 V. |
| 3c-4 | Rack inner width | R01 §2 | Same bullet gives "1.3 m between uprights" and "inner width ~0.95-1.05 m". |
| 3c-5 | Frame build cost | R03 §6, §7 | Baseline "800-1,100 USD built" vs §6 "1,000-1,500 USD" for the same spec. §6 calc (143 kg × 1.5-2.5 USD/kg + 80-150 USD hardware) gives about 300-500 USD, not "450-700". |
| 3c-6 | Current-loop rate | R04 §2 vs §4 and REQ-02 | §2 says 1-10 kHz; §4 says 10-20 kHz; REQ-02 says ≥ 10 kHz. |
| 3c-7 | Overspeed rpm | R02 §3 | "Spool rpm > ~1000" at 3 m/s corresponds to r = 30 mm. For the architecture's r = 40 mm it is about 715 rpm. Recompute. |
| 3c-8 | Duplicate costs | R02 §5-6, R04 cost | E-stop, contactor and drive hardware appear in both research 02 and 04 BOMs. |
