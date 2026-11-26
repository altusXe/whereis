# 02 - Digital Resistance Drivetrain, Power Electronics, Safety

Confidence key: [V] verified by web search this session; [E] engineering estimate / recalled, verify before purchase. Prices are approximate 2025-26 USD, single-unit.

## 1. Mechanical sizing (computed)
Cable force F = 1000 N, spool radius r, reduction N.
- Spool torque T = F*r. r=25 mm -> 25 Nm; r=30 mm -> 30 Nm; r=40 mm -> 40 Nm.
- Spool speed at v = 2.5 m/s: w = v/r. r=30 mm -> 83 rad/s = 796 rpm (r=25: 955 rpm; r=40: 597 rpm).
- Motor torque = T/(N*eta), eta ~0.9 belt, ~0.85 planetary. r=30 mm: N=5 -> 6.7 Nm @ 3980 rpm; N=8 -> 4.2 Nm @ 6370 rpm; N=10 -> 3.3 Nm @ 7960 rpm.
- Mechanical power peak: F*v = 2.5 kW only if full load AND max speed together; realistically 100 kg moves at 0.5-1.2 m/s -> 0.5-1.2 kW peak per station. Plan electrical peak 1.5 kW/station (motion + losses), speed derating: allow 2.5 m/s only below ~40 kg, ~1.5 m/s at full load (REQ-03).
- 2:1 moving-pulley option: rope tension 500 N, handle travel 1.5 m uses 3 m rope; halves spool torque, doubles rope speed (same power). Cuts motor torque and rope load, adds a pulley and a sensing complication (use encoder, not rope tension, for force estimate, or a load cell at the anchor).
- Continuous thermal: sets are ~30-60 s at 30-100% load. Hold-type work (isometric, 1000 N at stall) is the thermal worst case: I^2R at stall concentrates in 2-3 phases. Design continuous torque >= 50% of peak force torque, and a thermal model plus NTC/winding temp derate (REQ-09). Eccentric-heavy "chains/negatives" mean motor is mostly braking = still dissipates I^2R.

## 2. Motor options
| Option | Ratings | Fit | Cost [E] |
|---|---|---|---|
| Direct-drive big outrunner (e.g. 100-130 mm OD, low-KV 20-60) | 10-25 Nm peak only at 100+ A; cogging small | Needs ~30 Nm at r=30 mm: too big/hot; fine if r=15-20 mm + 2:1 pulley (no) | $150-400 |
| Outrunner 80-90 mm (e.g. 8085/ 9025 class, KV 80-150) + 5-6:1 belt | 4-6 Nm peak, ~2-3 Nm cont. | Recommended compact option; quiet with FOC; 48 V | $100-180 + belt $60 |
| Hoverboard/e-bike hub motor direct drive | ~15 Nm peak, ~4 Nm cont. (6.5-8") | Cheap ($40-60), but spool must ride on hub; needs N=2-3 more reduction; hall sensors only (low-res) | $50 |
| Industrial AC servo 750 W 80-flange (2.4 Nm rated, ~7 Nm peak, 3000 rpm, 17-23 bit encoder) incl. driver | Excellent thermals, STO often on driver | Best "safe by purchase": torque mode via analog/Modbus, STO input. Heavy (~5 kg) and cabled, not FOC-open | $200-350 kit |
| Servo 1.0-1.5 kW 110/130-flange (e.g. 4-5 Nm rated, 12-15 Nm peak) | | Meets 1000 N with N~3-4 direct belt; 220 V single-phase driver | $350-600 |
Check of recommendation: 2.4 Nm*6*0.9=13 Nm -> 430 N continuous, 7 Nm*6*0.9=38 Nm -> 1260 N peak. So a 750 W servo supports 1000 N peak and ~430 N continuous with 6:1 - acceptable for sets.

Belt vs planetary: HTD 8M/ 14M synchronous belt 20-30 mm wide gives quiet, low-backlash, 5-6:1 in one stage (pulley 20T/120T, ~$60-100); planetary gearbox (e.g. 80 mm 5:1) has backlash and noise and is less backdriveable; avoid worm gears (not backdriveable, no eccentric regen). Belt also provides a fusible mechanical element and lets spool bearings (not motor) carry the radial load.

## 3. Controllers (FOC torque mode)
- ODrive S1 $149 [V] (shop.odriverobotics.com), up to 48 V, ~40 A cont/ 80 A peak [E]; CAN, UART, SPI absolute encoder; closed-source hardware, open firmware; no certified STO [E] - use external contactor/enable.
- ODrive Pro ~$200-250 [E] 58 V, 120 A peak; more power.
- VESC: Flipsky 75200 Pro V2 $158-198 [V] (75 V, 200 A, USB/CAN/UART); Makerbase MKS VESC 75200 ~ $90-130 [E]; Flipsky Mini FSESC6.7 pro ~ $90. Open firmware (vedderb/bldc, [V]); huge community, good thermal protection, but quality control of clones varies; current control good, position-encoder options (ABI/SPI AS5047). Use genuine-ish VESC (Trampa/ Flipsky) and verify fuse/ capacitors.
- moteus (mjbots) n1/c1 ~$100-200 [E; price not verified]: FOC servo (c1 ~44 V max, n1 ~51 V max [E]); excellent torque control and 10 kHz+ loop, CAN-FD; best docs. Limited current for 1 kW (n1 ~ 100 A peak).
- Industrial servo driver (Delta ASDA, Leadshine, generic 220 V): torque mode, STO optional, no tuning; analog/ Modbus latency ~1-5 ms.
Torque-loop latency matters: at ms-level force step (rope slack) a 1 kHz outer loop is plenty. Open FFB projects show ODrive/VESC on CAN need manual torque-mode config [V OpenFFBoard].

## 4. Spool and cable
- UHMWPE (Dyneema SK75/78, 12-strand, polyester cover) 4-5 mm: MBS ~1500-2500 kgf [E]; 4 mm adequate: >= 10:1 safety on 100 kg (1000 N = 102 kgf). Cost $0.8-2.5/m. Low stretch (<1-2%), light; creeps under sustained load, abrades at hot spots, heat-sensitive (~140 C); requires sheaves D/d >= 10-12 and spool D/d >= 12 [E]. Splice-and-thimble/ eye splice with whipped end.
- Steel (7x19 galvanised or coated 3-4 mm, MBS 700-1100 kgf): standard in commercial gyms, loud, requires D/d >= 18-20 [E], fatigue; nylon-coating adds life. A coated 4 mm steel with 80 mm sheaves is the conservative standard design (matches EN ISO 20957 style break-load test practice [V clause 6.4 exists]; check numbers in purchased standard).
- Spool: grooved machined aluminium (6061), not 3D-printed; 60 mm pitch dia with 4 mm rope -> D/d 15. 3 m rope = 16 turns at 4.5 mm pitch = ~75 mm wide single layer. Single-layer grooved means no level wind, constant radius (good for force accuracy), but requires fleet angle <= 1.5 deg: fixed first pulley placed >= 600 mm from spool or use a floating pulley. Dual-spool (rope hand-off) not needed.
- Include rope-guard, slack-sensor, end stop with soft bump. Inspect/replace schedule.

## 5. Power
- Bus 48 V (recommend): half the current vs 24 V, still ELV (< 60 V DC SELV), VESC/ODrive/moteus all fit. 24 V needs 60 A+ at 1.4 kW.
- Average power: 100 kg set at 0.8 m/s, 50% duty mixed concentric/eccentric -> ~100-200 W mechanical average (concentric consumes, eccentric returns) + losses 20-30% -> 150-300 W electrical average per station; idle <10 W. Peak 1.5 kW each (both stations simultaneously 3 kW only for ms-s bursts).
- PSU: Mean Well RSP-1000-48 (~$170-220) or HRP-600-48 (~$110-150) [E]. 600 W + bus capacitors/battery for peaks, 1000 W for headroom; mains 120 V/15 A (1800 W) is adequate; EU 230 V/10 A fine.
- Regen: eccentric returns up to ~1 kW for 10-60 s = up to 60 kJ per set. PSU cannot sink. Bus caps hold only ~10-20 J/mF -> insufficient. Options: (a) brake chopper + 48 V resistor (e.g. 2-5 ohm, 300 W-1 kW, ~$30-80; ODrive Pro has brake resistor support; ODrive S1 needs external brake resistor, VESC needs external chopper) set to start at 54-56 V; (b) 48 V LiFePO4 (16S, 10-20 Ah, ~$250-400) as bus buffer, which absorbs regen, supplies peaks, lets PSU be ~300 W - best for efficiency but needs BMS, precharge, fusing, and fire-safe placement; (c) dump to mains via regen inverter (not worth it). Always overvoltage fault at 58 V and keep PSU from back-feed with a series diode or a PSU rated for output cap.
- Bus: precharge, 125-200 A fuse/DC breaker, a 48 V DC contactor controlled by safety chain.

## 6. Safety architecture
- Failure semantics: dominant principle = loss of power must not produce a sudden change of user-felt force toward a hazard. Power loss with a freewheeling motor drops load to zero smoothly (like dropping the bar, user's arms may accelerate - acceptable but warn); a spring-applied hard brake would jerk a pulling user, so use: (1) phase-short passive dynamic braking (speed-proportional drag, contactor or controller brake), plus (2) a small spring-applied holding brake that is released only when the controller is powered AND commanded, and engages only below ~0.2 m/s (so it never engages on a moving load), plus (3) light constant-torque retraction spring (clockspring) so slack rope does not unwind.
- Max-speed: hardware overspeed trips at 3 m/s cable (spool rpm > ~1000) and software ramp: release-detect (force drops, speed rising) -> switch to low-force retraction with speed limit 1 m/s; limit retraction force to <= 30 N when no load; limit retraction speed to avoid handle whipping.
- Force-ramp limits: dF/dt <= 2-3 kN/s into full load; start-of-set soft-start 0 -> target over 0.5-1 s; never step to full force at standing handle; velocity-based "eccentric overload" cap (>1.5x selected load) forbidden unless user set.
- Cable-snap detection: sudden loss of load + spool acceleration >> user acceleration (>20 m/s^2) or encoder jump/ mismatch against second sensor (dual encoder, or cable-out sensor at the handle) -> cut torque (Cat 0 stop of the drive, dynamic brake), no re-energise until reset. Also detect jammed/ slip (current high, no motion >2 s) -> ramp down.
- E-stop: Cat 0 (STO torque off) via mushroom button and/or lanyard (clip at handle belt), series safety chain opening 48 V contactor plus STO input; Cat 1 stop (controlled ramp to zero over 0.3-0.5 s, then STO) for non-emergency faults. Dual-channel safety relay (Pilz PNOZ s3 / Omron G9SA ~$80-150) to hit PL c/d, category 2-3 concept (ISO 13849-1 / IEC 61508 SIL 1-2 style). Watchdogs: independent MCU monitors heartbeat (100 ms) from main controller, cuts enable if lost; hardware watchdog IC on motor-driver enable; CAN timeout inside ODrive/VESC (VESC "timeout" and ODrive watchdog).
- Thermal: motor winding NTC/PT1000, MOSFET temperature, bus current limit; derate at 80 C, stop at 110 C; PSU thermal derate.
- Electrical: grounding, RCD upstream (30 mA), insulation: mains side enclosed/DIN rail; fuse at each station.
- Standards [V partial]: EN ISO 20957-1:2024 (general) and EN ISO 20957-2:2024 (strength) - class H (home), also ISO 20957-1 clause for rope break load (Section 6.4 in 2005 edition, [V TOC]); numeric limits must be read in the purchased standard. UL 1647 (motor-operated massage and exercise machines) [E] applies for US listing; IEC 60335-1 is household-appliance general and probably only by reference/ for the mains PSU, verify; IEC 61800-5-2 (drive STO), ISO 13849-1, IEC 61508 as conceptual framework for safety functions. DIY use is not certified; commercial sale would require CE/UL testing.

## 7. Existing DIY / open-source
- Open Workout System "Digital Weight V5" [V, pcbway.com project; claims open-source hardware on GitHub], compact digital resistance trainer; controller not named in the page.
- OpenFFBoard (Ultrawipf, GitHub/hackaday) supports ODrive and VESC over CAN, torque mode needs manual configuration [V].
- VESC firmware (vedderb/bldc) [V], ODrive (hardware no longer open after v3.4 [V], firmware open).
- Reverse-engineered commercial cable-trainer units (Vitruvian Trainer, ~100 kg/side) have community notes [E]; study for ~200 lb total ratings and belt-driven spool designs.
- Lessons (from FFB/robotics community, E): use absolute encoders on the spool; do not rely on hall sensors for slow/ holding torque; log current and temps; clone VESC capacitor failures; handle-snap whip is the main injury hazard; encoder-bearing alignment matters.

## Recommended baseline + alternatives
Baseline (per station): 750 W-1 kW 80-flange AC servo or 80-90 mm outrunner (budget alt) with 6:1 HTD belt; r=30 mm grooved aluminium spool, 4 mm coated Dyneema, single layer, 1.5-3 m rope; 48 V bus; ODrive S1 ($149) per station (or Flipsky 75200 Pro $160); shared RSP-1000-48 PSU ($190), brake chopper + 500 W resistor ($50), safety relay + 48 V contactor ($200), clockspring retract. Approx cost per station ~ $550-800 (servo) or ~$450-600 (outrunner), plus shared ~ $450. Total ~ $1500-2100 for two.
Alternatives: (A) 24 V hoverboard hub motors, cheapest (~$300 total) but low torque/ sensing; (B) all-industrial: servo + driver in torque mode, with STO, simplest certification, +$300; (C) moteus n1 for best control quality; (D) LiFePO4 bus buffer instead of resistor.

## Design requirements derived
- REQ-01 Cable force: 0-1000 N per station at rope; force accuracy +/-2% (or 2 N) after calibration.
- REQ-02 Peak spool torque >= 30 Nm at r=30 mm; motor peak torque * ratio * 0.9 >= 32 Nm; continuous >= 12 Nm.
- REQ-03 Speed envelope: 2.5 m/s max below 40 kg, >= 1.5 m/s at full load; hard overspeed trip 3 m/s.
- REQ-04 Rope: 4-5 mm UHMWPE (or 4 mm coated steel), MBS >= 10x working load; sheave/spool D/d >= 12 (UHMWPE) or >= 20 (steel); verify against ISO 20957 text.
- REQ-05 Single-layer grooved spool, fleet angle <= 1.5 deg, >= 3 m rope capacity.
- REQ-06 48 V bus, overvoltage trip 58 V, brake chopper starting 54-56 V, 125-200 A DC fuse and contactor, precharge.
- REQ-07 Mains: single 120 V/15 A or 230 V/10 A circuit, RCD, >= 1 kW PSU or battery buffered.
- REQ-08 Power-loss behaviour: no hard lock under motion; dynamic-brake damping + holding brake only <0.2 m/s; clockspring slack retraction.
- REQ-09 Thermal: winding and MOSFET sensors, derate 80 C, trip 110 C, stall-hold time-limit.
- REQ-10 Force ramp <= 3 kN/s; soft-start 0.5-1 s; no-load retraction force <= 30 N, speed <= 1 m/s.
- REQ-11 Cable snap/release detection <10 ms to torque cut and dynamic brake; rope-whip guard.
- REQ-12 E-stop: mushroom + lanyard, dual-channel safety relay, STO Cat 0; Cat 1 for soft faults; PL c/d design target.
- REQ-13 Independent watchdog 100 ms heartbeat; CAN timeout in drives; encoder redundancy (motor + spool).
- REQ-14 Compliance path: design to EN ISO 20957-1/-2 (class H) and UL 1647 concepts; purchase standards for numeric limits; DIY only unless tested.
