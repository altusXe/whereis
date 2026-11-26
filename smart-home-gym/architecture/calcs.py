#!/usr/bin/env python3
"""
FORGE-1 independent calculation check of ARCHITECTURE.md (v1), sections 1, 3, 4.

Stdlib only.  Run:  python3 calcs.py
Prints PASS / FAIL / FLAG / INFO per check and writes
  ../reviews/iter1-calc-check.md

Status meaning
  PASS  value reproduces / criterion met with reasonable margin
  FAIL  claimed number is wrong, or criterion violated
  FLAG  marginal, assumption-dependent, or needs a design decision
  INFO  context number, no pass/fail criterion

Assumptions that are NOT in ARCHITECTURE.md are labelled "ASSUMED" in the notes.
"""
import os
from math import pi, sqrt, atan, tan, radians, degrees, asin, ceil

g = 9.81
ROWS = []      # (id, section, item, claim, recomputed, criterion, status, note)
ERRORS = []    # architecture numbers/statements that are wrong, with corrected values


def add(cid, sec, item, claim, calc, crit, status, note=""):
    assert status in ("PASS", "FAIL", "FLAG", "INFO")
    ROWS.append((cid, sec, item, claim, calc, crit, status, note))
    print(f"{status:4} {cid:7} {item} | claim: {claim} | calc: {calc} | crit: {crit} | {note}")


def err(text):
    ERRORS.append(text)


def close(a, b, tol):
    return abs(a - b) <= tol * abs(b)


def claim_check(cid, sec, item, claimed, computed, unit, tol=0.02, note="", fmt="{:.4g}"):
    ok = close(claimed, computed, tol)
    add(cid, sec, item, f"{fmt.format(claimed)} {unit}", f"{fmt.format(computed)} {unit}",
        f"match within {tol*100:.0f}%", "PASS" if ok else "FAIL", note)
    return ok


# --------------------------------------------------------------------------
# Inputs taken from ARCHITECTURE.md
# --------------------------------------------------------------------------
R_SP = 0.040            # spool pitch radius [m]
N = 6.0                 # belt ratio 120T/20T
ETA = 0.95              # belt efficiency used in doc
T_RATED, T_PEAK = 3.18, 9.55    # motor Nm
RPM_RATED = 3000.0
F_SET, F_CON_PK, F_ECC_PK = 785.0, 980.0, 1275.0
V_SET, V_LOW_F = 1.2, 2.5
UPR_B, UPR_H, UPR_T = 50.8, 76.2, 3.05        # 2x3x11ga
Q_OUT = 0.0   # (unused)

# --------------------------------------------------------------------------
# Section properties helper: rounded rectangular tube, numerical integration
# --------------------------------------------------------------------------
def _rr(B, H, R, n=40000):
    dy = H / n
    I = A = 0.0
    for i in range(n):
        y = -H / 2 + (i + 0.5) * dy
        ay = abs(y)
        if ay > H / 2 - R:
            d = ay - (H / 2 - R)
            w = B - 2 * (R - sqrt(max(R * R - d * d, 0.0)))
        else:
            w = B
        I += w * y * y * dy
        A += w * dy
    return I, A


def tube(B, H, t):
    """I (mm^4) and A (mm^2) bending in the H direction (H = depth of section)."""
    Io, Ao = _rr(B, H, 2 * t)
    Ii, Ai = _rr(B - 2 * t, H - 2 * t, t)
    return Io - Ii, Ao - Ai


# ==========================================================================
# SECTION 1 : requirements arithmetic
# ==========================================================================
S = "1"
add("S1-01", S, "SR-01 frame height 84 in", "2134 mm", f"{84*25.4:.1f} mm; ceiling margin {2400-2134} mm",
    "<= 2400", "PASS")

depth_total = 450 + 1220 + 480
add("S1-02", S, "SR-02 footprint depth = rear pod ext 450 + frame 1220 + front apron 480",
    "<= 1.85 m", f"{depth_total} mm = {depth_total/1000:.2f} m (width 1220 mm OK vs 1500)",
    "<= 1850 mm", "FAIL",
    "Depth overshoots by 300 mm if the 450 mm rear extension is outside the 1220 mm frame and the 480 mm apron is in front.")
err(f"SR-02/3.1: footprint depth = 450 + 1220 + 480 = {depth_total} mm, exceeds the 1850 mm limit by "
    f"{depth_total-1850} mm (width is fine).")

inner_76 = 1220 - 2 * 76.2
inner_51 = 1220 - 2 * 50.8
add("S1-03", S, "Inner width between uprights (3.1 says 1118 mm)", "1118 mm",
    f"{inner_51:.1f} mm if 50.8 lateral; {inner_76:.1f} mm if 76.2 lateral", "consistent orientation", "FLAG",
    "1118 = 1220-2x50.8, but 3.1 puts the holed 3-inch faces front/back, i.e. 76.2 lateral -> 1067.6. Pick one.")
err(f"3.1: inner width 1118 mm only holds if uprights are 50.8 mm lateral; with the 3-inch faces front/back "
    f"(as written) it is {inner_76:.1f} mm.")

add("S1-04", S, "Olympic shaft 1310 mm vs outside frame width 1220", "fits",
    f"clearance {(1310-1220)/2:.0f} mm per side", "> 0", "PASS")

add("S1-05", S, "SR-03 loads", "300 kg rated, 4x ultimate, 1.5x no set",
    f"rated {300*g:.0f} N; 1.5x {1.5*300*g/1000:.2f} kN; 4x {4*300*g/1000:.2f} kN", "info", "INFO")

# SR-04 impact
E_drop = 227 * g * 0.30
v_imp = sqrt(2 * g * 0.30)
rows_if = []
for dst in (1.0, 5.0, 20.0, 200.0):
    k = 1 + sqrt(1 + 2 * 300.0 / dst)
    rows_if.append(f"d_st={dst:g} mm -> IF {k:.1f}")
add("S1-06", S, "SR-04 227 kg dropped 0.30 m: energy / impact factor", "impact factor >= 3",
    f"E = {E_drop:.0f} J, v = {v_imp:.2f} m/s; " + "; ".join(rows_if), "IF realistic for rigid steel arm", "FLAG",
    "IF = 1+sqrt(1+2h/d_st). IF=3 needs 200 mm of static arm deflection; a stiff steel arm (~1-2 mm) sees IF 15-25. "
    "Plates/bar/rubber absorb a lot, so test it, but IF>=3 is not a conservative design number.")
err("SR-04: impact factor >= 3 is only valid for a 200 mm-deflecting (soft) support; for 1-2 mm static arm deflection "
    "the factor is 15-25 (E=668 J). Use an energy/ductility check or test.")

add("S1-07", S, "SR-05 3 kN vs 100 kg kipping user", "3 kN", f"dynamic amplification = 3000/{100*g:.0f} = {3000/(100*g):.2f}",
    ">= 3", "PASS")

n_j = (1.55 - 0.55) / 0.05
n_s = (1.30 - 0.25) / 0.05
n_c = (1.95 - 0.15) / 0.05
add("S1-08", S, "SR-06/07 index counts (50 mm pitch)", "50 mm",
    f"J-cup {n_j:.0f} intervals, safeties {n_s:.0f}, carriage {n_c:.0f} -> all integer", "integer", "PASS")

for lbl, kg, F in (("set", 80, 785), ("conc peak", 100, 980), ("ecc peak", 130, 1275)):
    claim_check(f"S1-09{lbl[0]}", S, f"SR-09 {lbl} {kg} kg -> N", F, kg * g, "N", 0.01)
add("S1-10", S, "SR-09 combined 200 kg", "200 kg", f"{2*F_CON_PK} N = {2*F_CON_PK/g:.0f} kg", "match", "PASS")

# SR-12 rope
mbs = 30.0
Dd_spool = 80 / 6
eff_bend = 0.75   # ASSUMED HMPE efficiency at D/d ~ 13
eff_term = 0.70   # ASSUMED spliced eye / terminated
req = 10 * F_ECC_PK / 1000
add("S1-11", S, "SR-12 rope MBS >= 10x peak (12.75 kN)", "30 kN nominal",
    f"required {req:.2f} kN; derated 30 x {eff_bend} x {eff_term} = {mbs*eff_bend*eff_term:.1f} kN "
    f"({mbs*eff_bend*eff_term/(F_ECC_PK/1000):.1f}x)",
    ">= 10x", "FLAG",
    "ASSUMED efficiencies (bend 0.75 at D/d~13, splice 0.70). Passes if spliced; a knot (~0.5) would give < 10x.")

# SR-13/PSU
mains_kw = 120 * 15 * 0.8 / 1000
add("S1-12", S, "SR-13 120 V x 15 A x 80 %", "1.44 kW", f"{mains_kw:.3f} kW", "match", "PASS")
psu_eff = 0.93   # ASSUMED
add("S1-13", S, "Output power available from a 1.44 kW mains budget", "PSU 1.5 kW",
    f"{mains_kw*psu_eff:.2f} kW at 93 % PSU eff (ASSUMED)", "limiter budget", "FLAG",
    "The real limiter budget is ~1.34 kW (120 V case), not 1.5 kW. 230 V/10 A: 1.84 kW input is higher than the PSU rating.")

# ==========================================================================
# SECTION 3 : derived numbers
# ==========================================================================
S = "3"
claim_check("S3-01", S, "Belt ratio 120T/20T", 6, 120 / 20, "", 0.001)
D_p20 = 20 * 5 / pi
D_p120 = 120 * 5 / pi
add("S3-02", S, "HTD-5M pitch diameters", "20T 31.83 mm", f"20T {D_p20:.2f} mm, 120T {D_p120:.2f} mm", "match", "PASS")

Dc = 0.2513  # unused placeholder to keep names readable
circ = pi * 0.080
stroke, travel, dead = 2.5, 1.8, 3
rope = stroke + travel + dead * circ
claim_check("S3-03", S, "Rope on spool = stroke 2.5 + carriage travel 1.8 + 3 dead wraps", 4.9, rope, "m", 0.01,
            note=f"3 dead wraps = {3*circ:.3f} m at pi*80 mm ({circ*1000:.1f} mm/wrap); doc's 4.9 implies 0.2 m/wrap")
if not close(4.9, rope, 0.01):
    err(f"3.2: rope budget 4.9 m should be {rope:.2f} m (3 dead wraps of {circ*1000:.0f} mm = {3*circ:.2f} m, "
        f"not 0.6 m).")

wraps_exact = rope / circ
wraps = ceil(wraps_exact)
width = wraps * 7
add("S3-04", S, "Spool wraps needed at 80 mm pitch dia (incl. 3 dead)", "26 wraps",
    f"{wraps_exact:.2f} -> {wraps} wraps", "match", "FAIL" if abs(26 - wraps) > 1 else "PASS",
    f"26 wraps = 4.9 m / (pi x 60 mm): {4.9/(pi*0.060):.1f}, i.e. a 60 mm dia spool was used, not 80 mm.")
add("S3-05", S, "Spool groove length (7 mm pitch)", "190 mm",
    f"{wraps} x 7 = {width} mm groove; ~{width+12} mm with 2x6 mm flanges; (26 wraps would be {26*7} mm)",
    "match", "FAIL",
    "190 mm is ~30 mm wider than needed. With margin of +2 wraps: "
    f"{(wraps+2)*7+12} mm.")
err(f"3.3: spool needs {wraps_exact:.1f} -> {wraps} wraps = {width} mm groove (~{width+12} mm overall), not 26 wraps / 190 mm "
    f"(26 wraps corresponds to a 60 mm dia spool). Narrower spool also helps fleet angle.")

add("S3-06", S, "Groove pitch 7 mm vs 6 mm rope", "7 mm", f"web between grooves = {7-6} mm; groove width ~6.3-6.5 mm -> web ~0.5-0.7 mm",
    "web >= ~1.5 mm", "FLAG", "Very thin land; rope swells under load. Prefer 7.5-8 mm pitch (adds 11-21 mm to width).")

Dd_s = 80 / 6
Dd_sh_OD = 90 / 6
Dd_sh_pitch = (90 - 6) / 6
add("S3-07", S, "D:d, spool (pitch dia / rope dia)", "n/a (SR-12 needs >= 15)", f"{Dd_s:.1f}", ">= 15", "FAIL",
    "Spool 80 mm pitch dia gives 13.3.  Needs pitch dia >= 90 mm for 15.")
add("S3-08", S, "D:d, floor / carriage sheave", "90/6 = 15", f"OD basis {Dd_sh_OD:.1f}; pitch (OD - d) basis {Dd_sh_pitch:.1f}",
    ">= 15 on pitch dia", "FAIL",
    "Arithmetic 90/6 = 15 is right but D should be measured to the rope centre (pitch dia), giving 14 at best (less with groove depth).")
err(f"3.2/SR-12: D:d = 15 uses sheave OD; on rope-centre (pitch) basis sheave = {Dd_sh_pitch:.1f}, spool = {Dd_s:.1f} "
    f"(< 15 required). Spool needs >= 90 mm pitch dia or SR-12 relaxed (12:1 is the usual HMPE minimum).")

# fleet angle
for W_mm, lbl in ((190, "claimed 190 mm"), (width + 12, f"computed {width+12} mm")):
    cells = []
    worst = 0
    for L in (0.25, 0.30, 0.40):
        a = degrees(atan((W_mm / 2000) / L))
        cells.append(f"L={L:.2f} m: +/-{a:.1f} deg")
        worst = max(worst, a)
    add(f"S3-09{'a' if W_mm==190 else 'b'}", S, f"Fleet angle, spool width {lbl}, sheave on spool mid-plane",
        "open issue 5", "; ".join(cells), "<= 2 deg (sheave) / <= 4 deg (grooved drum)", "FAIL",
        f"Min distance for 4 deg: {W_mm/2000/tan(radians(4)):.2f} m; for 2 deg: {W_mm/2000/tan(radians(2)):.2f} m.")
err("3.3/open issue 5: fleet angle at 0.25-0.40 m is +/-13 to 21 deg for 190 mm width (+/-11 to 18 deg even at 160 mm); "
    "limit is 2-4 deg. Needs >= 1.4-2.7 m lead, a traversing (lead-screw) spool, or a self-aligning fairlead.")

# ==========================================================================
# SECTION 4.1 force & torque
# ==========================================================================
S = "4.1"
T_sp_ecc = F_ECC_PK * R_SP
T_m_ecc = T_sp_ecc / (N * ETA)
claim_check("S4.1-01", S, "Spool torque at 1275 N", 51.0, T_sp_ecc, "Nm", 0.005)
claim_check("S4.1-02", S, "Motor torque at peak eccentric", 8.95, T_m_ecc, "Nm", 0.005)
add("S4.1-03", S, "Motor peak torque margin", "<= 9.55", f"{T_m_ecc:.2f}/{T_PEAK} = {T_m_ecc/T_PEAK*100:.0f} % of peak", "<= 100 %",
    "PASS" if T_m_ecc <= T_PEAK else "FAIL", "No allowance for rotor/spool inertia acceleration torque or rope/sheave friction.")

T_sp_set = F_SET * R_SP
T_m_set = T_sp_set / (N * ETA)
mult = T_m_set / T_RATED
claim_check("S4.1-04", S, "Spool torque at 785 N", 31.4, T_sp_set, "Nm", 0.005)
claim_check("S4.1-05", S, "Motor torque at set rating", 5.51, T_m_set, "Nm", 0.005)
claim_check("S4.1-06", S, "Motor torque / rated", 1.73, mult, "x", 0.005)

duty = 40 / (40 + 90)
rms = mult * sqrt(duty)
add("S4.1-07", S, "I2t duty (40 s set / 90 s rest)", "~30 %", f"{duty*100:.1f} %", "match", "PASS")
claim_check("S4.1-08", S, "RMS torque / rated (flat 785 N for 40 s)", 0.96, rms, "x rated", 0.01,
            note="Flat-load idealisation. Passes (< 1.0).")
# eccentric overload mode
T_rms_set = sqrt((T_m_set ** 2 + T_m_ecc ** 2) / 2)
m2 = T_rms_set / T_RATED
rms2 = m2 * sqrt(duty)
duty_max = 1 / m2 ** 2
add("S4.1-09", S, "I2t in eccentric-overload mode (conc 785 N / ecc 1275 N, 50/50 in set)", "not analysed",
    f"set RMS {T_rms_set:.2f} Nm = {m2:.2f}x rated -> {rms2:.2f}x at 30 % duty; max duty for 1.0x = {duty_max*100:.0f} % "
    f"(rest >= {40/duty_max-40:.0f} s)", "<= 1.0x rated", "FLAG" if rms2 > 1 else "PASS",
    "Eccentric-overload mode (SR-09) violates the thermal budget at the stated rest time; needs longer rest, derate or motor upsize.")

F_cont = T_RATED * N * ETA / R_SP
claim_check("S4.1-10", S, "Continuous force (100 % duty)", 453, F_cont, "N", 0.005)
add("S4.1-11", S, "Continuous force in kg", "46 kg", f"{F_cont/g:.1f} kg", "match", "PASS" if close(46, F_cont/g, 0.02) else "FAIL")

# ==========================================================================
# SECTION 4.2 speed & power
# ==========================================================================
S = "4.2"
rpm_sp = RPM_RATED / N
v_rated = rpm_sp * 2 * pi / 60 * R_SP
claim_check("S4.2-01", S, "Spool rpm at 3000 rpm motor", 500, rpm_sp, "rpm", 0.001)
claim_check("S4.2-02", S, "Cable speed at 3000 rpm motor", 2.09, v_rated, "m/s", 0.005)
rpm_m_25 = V_LOW_F / R_SP / (2 * pi) * 60 * N
claim_check("S4.2-03", S, "Motor rpm for 2.5 m/s", 3580, rpm_m_25, "rpm", 0.005)

# field weakening / Kt window  (ASSUMED Kt 0.11-0.13)
w25 = rpm_m_25 * 2 * pi / 60
kt_speed_48 = 0.866 * 48 / w25
kt_speed_44 = 0.866 * 44 / w25
kt_cur = T_m_ecc / 80
kt_cur_pk = T_PEAK / 80
add("S4.2-04", S, "Kt window: 2.5 m/s without field weakening vs 80 A peak current", "flagged FW",
    f"need Kt <= {kt_speed_48:.4f} (48 V) / {kt_speed_44:.4f} (44 V sag) for speed; need Kt >= {kt_cur:.4f} "
    f"(8.95 Nm) / {kt_cur_pk:.4f} (9.55 Nm) for 80 A", "windows overlap?", "FAIL",
    "no-load limit w_max = 0.866 Vbus / Kt (SVM, ideal, no IR drop). The two Kt windows do not overlap, so field weakening "
    "is required for 2.5 m/s, and FW current costs more of the 80 A. ASSUMED Kt model.")
for kt in (0.11, 0.12, 0.13):
    rpm_nl = 0.866 * 48 / kt * 60 / (2 * pi)
    rpm_nl44 = 0.866 * 44 / kt * 60 / (2 * pi)
    add(f"S4.2-05_{kt}", S, f"No-load speed limit at Kt={kt} (ASSUMED)", "3000 rated / 3580 needed",
        f"{rpm_nl:.0f} rpm @48 V, {rpm_nl44:.0f} rpm @44 V", ">= 3580", "PASS" if rpm_nl44 >= rpm_m_25 else "FLAG")

P_st = F_SET * V_SET
claim_check("S4.2-06", S, "Mechanical power 785 N x 1.2 m/s", 942, P_st, "W", 0.005)
claim_check("S4.2-07", S, "Both stations", 1.88, 2 * P_st / 1000, "kW", 0.01)
eta_mi = 0.90   # ASSUMED motor+inverter
P_el = P_st / (ETA * eta_mi)
add("S4.2-08", S, "Electrical power per station at 785 N x 1.2 m/s (ASSUMED belt 0.95 x motor/inv 0.90)", "942 W mech",
    f"{P_el:.0f} W per station, {2*P_el/1000:.2f} kW both; mains side @0.93 {2*P_el/0.93/1000:.2f} kW",
    "<= 1.44 kW mains", "FLAG",
    "Mechanical number understates the bus draw by ~20 %. Limiter is mandatory (as the doc says).")
add("S4.2-09", S, "Power flow direction (concentric vs eccentric)", "942 W at 785 N x 1.2 m/s treated as draw; ecc = regen",
    "concentric: user pushes rope OUT against motor torque -> motor regenerates; eccentric: motor reels rope IN -> motor draws",
    "sign convention", "FAIL",
    "4.2 and 4.3 have the directions inverted. Magnitudes are fine; but the PSU-limited case is the ECCENTRIC "
    "overload (1275 N x v_ecc), and the chopper/regen case is the CONCENTRIC phase.")
err("4.2/4.3: regen vs motoring is inverted. During CONCENTRIC (handle pulled out) the motor is back-driven and regenerates "
    "(785 N x 1.2 m/s = 942 W mech); during ECCENTRIC (rope reeling in) the motor draws power "
    "(1275 N x 1 m/s = 1275 W mech, ~1.5 kW electrical per station).")

# eccentric motoring both stations
Pe_mech = 2 * F_ECC_PK * 1.0
Pe_el = Pe_mech / (ETA * eta_mi)
add("S4.2-10", S, "Both stations eccentric-overload at 1.0 m/s (motoring)", "not stated",
    f"{Pe_mech:.0f} W mech, {Pe_el/1000:.2f} kW at bus (ASSUMED eff), vs 1.34 kW usable", "<= PSU", "FLAG",
    "Worst PSU load is eccentric; limiter should cap F x v_ecc, not only concentric power.")

# ==========================================================================
# SECTION 4.3 regen
# ==========================================================================
S = "4.3"
claim_check("S4.3-01", S, "Eccentric 1275 N x 1.0 m/s", 1.27, F_ECC_PK * 1.0 / 1000, "kW", 0.01)
E_set = F_SET * 2 * 10
claim_check("S4.3-02", S, "Set energy 785 N x 2 m x 10 reps", 15.7, E_set / 1000, "kJ", 0.005)
E_ecc_set = F_ECC_PK * 2 * 10
E_bus = E_set * ETA * eta_mi
add("S4.3-03", S, "Energy returned to bus per set (concentric, ASSUMED eff 0.855)", "15.7 kJ",
    f"{E_bus/1000:.1f} kJ per station, {2*E_bus/1000:.1f} kJ both; 4 s/rep -> avg {E_bus/40:.0f} W/station over 40 s set; "
    f"in-rep conc burst {P_st*ETA*eta_mi:.0f} W/station", "chopper 500 W cont / 1.5 kW pk", "FLAG",
    f"Both stations in phase: {2*P_st*ETA*eta_mi/1000:.2f} kW burst (>1.5 kW peak) and {2*E_bus/40:.0f} W avg (>500 W cont); "
    "PSU cannot sink current, so the chopper takes almost all of it unless one station is motoring at that moment. "
    f"Eccentric overload set energy would be {E_ecc_set/1000:.1f} kJ.")
add("S4.3-04", S, "Chopper resistor value", "500 W cont, 1.5 kW pk", f"R = 55^2/1500 = {55**2/1500:.2f} ohm; peak I = {1500/55:.1f} A; duty at 500 W = {500/1500*100:.0f} %",
    "check against ODrive/chopper rating", "INFO")
Cbus = 4.7e-3
E_ov = 0.5 * Cbus * (58 ** 2 - 48 ** 2)
t_ov = 0.5 * Cbus * (58 ** 2 - 54 ** 2) / 1275
add("S4.3-05", S, "4.7 mF bus cap as regen buffer (48 -> 58 V trip)", "n/a",
    f"stores {E_ov:.2f} J; 54->58 V in {t_ov*1000:.2f} ms at 1.275 kW", "chopper must act in < ~0.5 ms", "FLAG",
    "Capacitors do not buffer regen; hysteresis chopper (54-56 V) needs sub-ms response or the 58 V trip fires.")

# ==========================================================================
# SECTION 4.4 structure
# ==========================================================================
S = "4.4"
Is, A_t = tube(UPR_B, UPR_H, UPR_T)       # strong axis: depth 76.2
Iw, _ = tube(UPR_H, UPR_B, UPR_T)         # weak axis: depth 50.8
Ss = Is / (UPR_H / 2)
Sw = Iw / (UPR_B / 2)
claim_check("S4.4-01", S, "Upright Ix strong (rounded-corner numeric)", 58.0, Is / 1e4, "cm^4", 0.05)
claim_check("S4.4-02", S, "Upright Sx strong", 15.3, Ss / 1e3, "cm^3", 0.05)
add("S4.4-03", S, "Upright weak-axis (fore-aft if 3-inch faces front/back)", "not given",
    f"I = {Iw/1e4:.1f} cm^4, S = {Sw/1e3:.2f} cm^3; mass {A_t*7.85e-3:.2f} kg/m", "info", "INFO",
    "Cable pulls act fore-aft; if holed 3-inch faces are front/back the bending axis is the WEAK one.")

# net section with 25.4 holes in flanges (fore-aft bending)
dh = 25.4
dI = 2 * dh * UPR_T * ((UPR_B - UPR_T) / 2) ** 2
Iw_net = Iw - dI
Sw_net = Iw_net / (UPR_B / 2)
add("S4.4-04", S, "Weak-axis net section with 25.4 holes through both flanges", "not given",
    f"I_net = {Iw_net/1e4:.1f} cm^4, S_net = {Sw_net/1e3:.2f} cm^3", "info", "INFO")

F = F_ECC_PK
L_u, a_u = 2.134, 1.95
b_u = L_u - a_u
M_pp = F * a_u * b_u / L_u
claim_check("S4.4-05", S, "Moment F a b / L at carriage 1.95 m", 210, M_pp, "Nm", 0.03,
            note=f"doc used b=0.18; exact b = {b_u:.3f} m")
sig_doc = M_pp / Ss * 1e3 / 1e3  # Nm / mm^3 *1000 -> MPa
sig_s = M_pp * 1e3 / Ss
sig_w = M_pp * 1e3 / Sw
sig_wn = M_pp * 1e3 / Sw_net
claim_check("S4.4-06", S, "Stress, strong axis", 14, sig_s, "MPa", 0.05)
add("S4.4-07", S, "Stress, weak axis (gross / net of holes)", "n/a", f"{sig_w:.1f} / {sig_wn:.1f} MPa", "<= 0.6 x 345 = 207", "PASS",
    "Still trivial *if* the top prop exists.")
# fixed-pinned alternative
RB = F * a_u ** 2 * (3 * L_u - a_u) / (2 * L_u ** 3)
M_fp = RB * b_u
add("S4.4-08", S, "Fixed base + pinned top (true propped cantilever) moment under load", "formula used = simple beam",
    f"{M_fp:.0f} Nm (vs {M_pp:.0f} simply supported); prop reaction {RB:.0f} N", "info", "INFO",
    "Doc calls it a propped cantilever but uses the simply-supported formula; it is conservative by ~5 %.")
M_cant = F * a_u
sc_s = M_cant * 1e3 / Ss
sc_w = M_cant * 1e3 / Sw
sc_wn = M_cant * 1e3 / Sw_net
add("S4.4-09", S, "No top prop (3.1 lists no top side rails): cantilever from base", "not analysed",
    f"M = {M_cant:.0f} Nm; sigma = {sc_s:.0f} (strong) / {sc_w:.0f} (weak) / {sc_wn:.0f} (weak, net) MPa",
    "<= 207 MPa (0.6 Fy 345)", "FAIL" if sc_wn > 207 else "FLAG",
    "3.1 top = front cross, rear cross, pull-up bar only. A fore-aft prop for the rear uprights needs top side rails "
    "(depth direction); without them the 'propped' result does not apply.")
err(f"4.4: 'propped cantilever' (14 MPa) needs top fore-aft side rails that 3.1 does not list. As a base cantilever the "
    f"rear upright sees M = {M_cant:.0f} Nm -> {sc_s:.0f} MPa strong axis, {sc_wn:.0f} MPa fore-aft net of holes (> 0.6 Fy = 207 MPa).")
err(f"4.4: Ix = 58 cm^4 / Sx = 15.3 cm^3 is the STRONG axis; if the holed 3-inch faces face front/back, fore-aft pulls "
    f"use I = {Iw/1e4:.0f} cm^4, S = {Sw/1e3:.1f} cm^3 ({Sw_net/1e3:.1f} cm^3 net of holes). Conclusion unchanged with a top prop "
    f"({sig_w:.0f}-{sig_wn:.0f} MPa).")

# pull-up bar
D, d = 31.75, 31.75 - 2 * 6.35
Ibar = pi / 64 * (D ** 4 - d ** 4)
Sbar = Ibar / (D / 2)
claim_check("S4.4-10", S, "Pull-up bar I", 43400, Ibar, "mm^4", 0.005)
claim_check("S4.4-11", S, "Pull-up bar S", 2734, Sbar, "mm^3", 0.005)
P = 3000.0
Lb = 1118.0
M1 = P * Lb / 4 / 1000
s1 = M1 * 1e3 / Sbar
claim_check("S4.4-12", S, "Bar M at 3 kN, span 1118", 838, M1, "Nm", 0.005)
claim_check("S4.4-13", S, "Bar stress no brace", 307, s1, "MPa", 0.005)
M2 = P * (Lb / 2) / 4 / 1000
s2 = M2 * 1e3 / Sbar
claim_check("S4.4-14", S, "Bar stress with mid brace (simple span 559, load at mid of span)", 153, s2, "MPa", 0.01)
# load at 1/4 point of continuous 2-span beam
l = Lb / 2
M3 = 13 * P * l / 64 / 1000
s3 = M3 * 1e3 / Sbar
add("S4.4-15", S, "Bar with mid support, load at mid of one span (2-span continuous, M = 13Pl/64)", "n/a",
    f"M = {M3:.0f} Nm, sigma = {s3:.0f} MPa", "info", "INFO", "Doc's 153 MPa is conservative. Brace point = load point would just transfer 3 kN to the tie.")
Fy_req_nb = s1 / 0.6
Fy_req_b = s2 / 0.6
add("S4.4-16", S, "Required Fy for stress <= 0.6 Fy", "'Fy >= 400 MPa' with brace",
    f"with brace {Fy_req_b:.0f} MPa; without brace {Fy_req_nb:.0f} MPa", "doc claim 400", "FAIL",
    "Required Fy is 255 MPa (153/0.6). Even A513 1020 DOM (Fy ~ 380-415) passes with margin; no-brace would need 511 MPa.")
err(f"4.4: with mid-brace sigma = {s2:.0f} MPa requires Fy >= {Fy_req_b:.0f} MPa (0.6 Fy rule), not 400 MPa. "
    f"Without brace it needs {Fy_req_nb:.0f} MPa (not available in 31.75 DOM).")
E = 200e3
defl1 = P * Lb ** 3 / (48 * E * Ibar)
defl2 = P * (Lb / 2) ** 3 / (48 * E * Ibar)
add("S4.4-17", S, "Bar deflection at 3 kN (no brace / simple 559 span)", "n/a", f"{defl1:.1f} mm / {defl2:.2f} mm", "info", "INFO")
add("S4.4-18", S, "Brace tie load (3 kN at mid-span fully into brace; ASSUMED rigid tie)", "n/a",
    f"{P:.0f} N to the top tie (plus bar reactions) -> check tie/joints", "info", "INFO")

# anti-tip
M_ov = 2 * 1000 * 2.0
M_req = 1.5 * M_ov
m_tot = 160 + 70 + 50
arm = 0.9
M_rest = m_tot * g * arm
claim_check("S4.4-19", S, "Restoring moment (280 kg x g x 0.9 m)", 2.47, M_rest / 1000, "kN m", 0.01)
add("S4.4-20", S, "Anti-tip SR-17: overturn x SF 1.5 vs restoring", "4.0 vs 2.47 (no SF shown)",
    f"overturn {M_ov/1000:.1f} kN m x1.5 = {M_req/1000:.1f} kN m; restoring {M_rest/1000:.2f} -> ratio {M_rest/M_req:.2f} "
    f"(SF = {M_rest/M_ov:.2f}, need 1.5)", "SF >= 1.5", "FAIL",
    f"Need {M_req/(g*arm):.0f} kg at 0.9 m, or arm {M_req/(m_tot*g):.2f} m, or anchor "
    f"T = (6.0-{M_rest/1000:.2f})/1.7 m = {(M_req-M_rest)/1.7/1000:.1f} kN at the rear (ASSUMED 1.7 m anchor arm).")
M_rated = 2 * F_ECC_PK * 1.95
add("S4.4-21", S, "Anti-tip using actual peak: 2 x 1275 N at 1.95 m", "2 x 1 kN at 2.0 m",
    f"{M_rated/1000:.2f} kN m (x1.5 = {1.5*M_rated/1000:.2f})", "SR-17", "FLAG",
    "SR-17 load (1 kN) is below the stations' own peak 1.275 kN.")
err(f"4.4: anti-tip comparison omitted the SF 1.5: required {M_req/1000:.1f} kN m vs 2.47 kN m available "
    f"(ratio {M_rest/M_req:.2f}; need {M_req/(g*arm):.0f} kg, 2.4x the 280 kg stated). With 2x1275 N at 1.95 m it is "
    f"{1.5*M_rated/1000:.1f} kN m.")
rho = 7.85e-6
tube_len = 4 * 2.134 + 2 * 1.67 + 2 * 1.22 + 2 * 1.22
m_tube = tube_len * A_t * rho * 1000
bar_m = pi / 4 * (D ** 2 - d ** 2) * 1118 * rho
add("S4.4-22", S, "Mass plausibility (ASSUMED layout: 4 uprights, 2 side rails 1.67 m, 4 cross 1.22 m)", "frame 160 kg",
    f"tube {m_tube:.0f} kg + bar {bar_m:.1f} kg; plywood 2x18 {1.22*1.7*0.036*680:.0f} kg + rubber 15 mm {1.22*1.7*0.015*1100:.0f} kg "
    f"= {1.22*1.7*0.036*680+1.22*1.7*0.015*1100:.0f} kg (claim 70)", "BOM check", "INFO",
    f"160 kg frame needs ~{160-m_tube-bar_m:.0f} kg of plates/hardware/mounts on top of the tube; check BOM. Anti-tip lever 0.9 m is also unstated.")

# ==========================================================================
# EXTRA CHECKS requested
# ==========================================================================
S = "X"
# carriage pop-pin
P_pin = 2 * F_ECC_PK
A_pin = pi / 4 * 16 ** 2
tau = P_pin / (2 * A_pin)
Fy_pin = 640.0   # ASSUMED hardened 8.8-class / 4140
tau_allow = 0.577 * Fy_pin / 1.5
add("X-01", S, "Carriage pop-pin 16 mm double shear, load = 2 x 1275 N", "n/a",
    f"P = {P_pin:.0f} N, A = {A_pin:.0f} mm^2, tau = {tau:.1f} MPa (allow ~{tau_allow:.0f} MPa, Fy 640 assumed); SF = {tau_allow/tau:.0f}",
    "tau <= 0.577 Fy / 1.5", "PASS", "Hugely over-sized in shear; 2x tension is the worst-case 180 deg wrap.")
br1 = P_pin / (2 * 16 * UPR_T)
br2 = P_pin / (16 * UPR_T)
add("X-02", S, "Pin bearing on upright wall (3.05 mm): both walls / one wall only", "n/a",
    f"{br1:.0f} MPa / {br2:.0f} MPa", "<= 0.6 Fy = 207 MPa", "PASS")
add("X-03", S, "Pin 16 mm in 25.4 mm upright hole", "16 mm pin, 25.4 holes @ 50.8", f"radial clearance {(25.4-16)/2:.1f} mm, slop {(25.4-16):.1f} mm",
    "fit < 1 mm", "FAIL",
    "Strength is fine but the pin cannot locate the carriage in an oversize hole; carriage would rattle 9.4 mm and "
    "load the hole edge on a line. Use bushings/tapered pin or hole inserts.")
err("3.2: 16 mm pop-pin in the 25.4 mm upright holes leaves 9.4 mm slop (strength is fine: tau = 6 MPa); needs hole bushings.")

# M16 bearing
Fy_t, Fu_t = 345.0, 427.0
area_b = 16 * UPR_T
cases = [("pull-up end reaction 1.5 kN", 1500), ("one J-cup bolt at 4x300 kg / 2 = 5.9 kN", 4 * 300 * g / 2),
         ("peak rope 1.275 kN x2", 2550)]
txt = "; ".join(f"{n}: {F_/area_b:.0f} MPa" for n, F_ in cases)
F_y = 0.6 * Fy_t * area_b
F_u = 2.4 * Fu_t * area_b
add("X-04", S, "M16 bolt bearing in 3.05 mm wall (A_b = 48.8 mm^2)", "n/a", txt, "<= 0.6 Fy = 207 MPa", "PASS",
    f"Allowable per bolt/wall: {F_y/1000:.1f} kN (0.6 Fy), {F_u/1000/2:.1f} kN (AISC 2.4 d t Fu /2). "
    "Real risk is crushing the thin walls when torquing M16 across the tube: use crush sleeves/spacers.")
add("X-05", S, "M16 through 25.4 holes?", "n/a", "if joints reuse the 25.4 mm grid holes, clearance 9.4 mm", "drill 17.5 mm",
    "FLAG", "Use separately drilled 17-18 mm holes for joint bolts.")

# belt
T_use = T_PEAK
r_p = D_p20 / 2 / 1000
Ft_pk = T_use / r_p
Ft_ecc = T_m_ecc / r_p
Ft_set = T_m_set / r_p
allow_lo, allow_hi = 1000.0, 1400.0
sf_serv = 1.5
add("X-06", S, "HTD-5M 25 mm belt tension on 20T (pitch dia 31.83 mm)", "n/a",
    f"F at 9.55 Nm = {Ft_pk:.0f} N; at 8.95 Nm = {Ft_ecc:.0f} N; at 5.51 Nm = {Ft_set:.0f} N",
    f"allowable ~{allow_lo:.0f}-{allow_hi:.0f} N (user estimate)", "PASS",
    f"Utilisation {Ft_pk/allow_hi*100:.0f}-{Ft_pk/allow_lo*100:.0f} % of rated working tension at peak torque.")
add("X-07", S, f"Same with service factor {sf_serv} (reversing servo, shock; ASSUMED)", "n/a",
    f"{Ft_pk*sf_serv:.0f} N vs {allow_lo:.0f}-{allow_hi:.0f}", "<= allowable", "FLAG",
    "Marginal at the low end. Check Gates/Optibelt tooth-shear rating (teeth in mesh >= 6).")
for C in (125, 150, 200):
    th = pi - 2 * asin(((D_p120 - D_p20) / 2) / C)
    zm = 20 * th / (2 * pi)
    add(f"X-08_{C}", S, f"Teeth in mesh on 20T pulley, centre distance {C} mm", "n/a", f"wrap {degrees(th):.0f} deg -> {zm:.1f} teeth",
        ">= 6 (no derate)", "PASS" if zm >= 6 else "FLAG")
T_spool_belt = T_sp_ecc / (D_p120 / 2 / 1000)
add("X-09", S, "Belt tangential force at 120T pulley (same belt)", "n/a", f"{T_spool_belt:.0f} N (vs {Ft_ecc:.0f} N on 20T; "
    "equal by definition apart from efficiency)", "info", "INFO")

# motor current
add("X-10", S, "ODrive S1 ratings", "40 A cont / 80 A pk", "taken from 5. Electronics (verify peak is amplitude vs RMS and duration)", "info", "INFO")
for kt in (0.11, 0.12, 0.13):
    ipk = T_m_ecc / kt
    imot = T_PEAK / kt
    iset = T_m_set / kt
    irated = T_RATED / kt
    f_avail = 80 * kt * N * ETA / R_SP
    st = "FAIL" if ipk > 80 else ("FLAG" if ipk > 72 else "PASS")
    add(f"X-11_{kt}", S, f"Kt = {kt} Nm/A (ASSUMED): current at peak eccentric torque 8.95 Nm", "n/a",
        f"{ipk:.1f} A ({ipk/80*100:.0f} % of 80 A); motor peak 9.55 Nm = {imot:.1f} A; set 5.51 Nm = {iset:.1f} A (40 A cont); "
        f"rated {irated:.1f} A; force available at 80 A = {f_avail:.0f} N", "<= 80 A (peak)", st,
        "Set current exceeds 40 A drive continuous rating for the 40 s set." if iset > 40 else "")
err("4.1/open issue 6: with Kt = 0.11 Nm/A, peak eccentric torque needs 81.3 A (> 80 A, max force only 1254 N); "
    "0.12 -> 74.6 A (93 %); 0.13 -> 68.8 A. Set rating (5.51 Nm) = 42-50 A > 40 A drive continuous. Need Kt >= 0.112 (0.119 to use the 9.55 Nm motor peak) "
    "but speed needs Kt <= 0.111 at 48 V (0.102 at 44 V) for 2.5 m/s without field weakening.")

# bus capacitor
dV2 = 48 ** 2 - 44 ** 2
E_need = 400 * 1.0
C_req = 2 * E_need / dV2
E_have = 0.5 * Cbus * dV2
add("X-12", S, "Bus cap energy to cover 400 W deficit for 1 s, 48 -> 44 V", "4.7 mF 'capacitor buffer'",
    f"need {E_need:.0f} J -> C = {C_req*1000:.0f} mF = {C_req:.2f} F; 4.7 mF stores only {E_have:.2f} J "
    f"= {E_have/400*1000:.1f} ms at 400 W; short by {C_req/Cbus:.0f}x", "C >= required", "FAIL",
    "Caps cannot bridge a sustained deficit; use the firmware limiter (force x speed) and/or a small 13S Li-ion buffer. "
    "At 540 W deficit (1.34 kW usable) it is worse.")
err(f"4.2/2: 'capacitor buffer' for a 400 W x 1 s deficit between 48 and 44 V needs {C_req:.2f} F "
    f"(4.7 mF = {E_have:.2f} J = {E_have/400*1000:.1f} ms) - {C_req/Cbus:.0f}x short. Only the firmware limiter is viable.")

# snap
J_sp = 3.6e-3  # ASSUMED spool+120T pulley+shaft
J_rot = 1.5e-4 * N ** 2
J_tot = J_sp + J_rot
alpha = T_sp_ecc / J_tot
v10 = alpha * 0.010 * R_SP
add("X-13", S, "Rope snap: speed 10 ms after load disappears (ASSUMED J_spool 3.6e-3, rotor 1.5e-4 kg m^2)", "torque cut < 10 ms",
    f"J_tot = {J_tot*1e3:.1f}e-3 kg m^2, alpha = {alpha:.0f} rad/s^2, rope-speed = {v10:.2f} m/s at 10 ms (trip 3.0 m/s)",
    "< 3.0 m/s", "FLAG" if v10 > 2.0 else "PASS", "Detection + decay time must be inside the budget; encoder/ADC latency counts.")

# ==========================================================================
# Output
# ==========================================================================
counts = {k: sum(1 for r in ROWS if r[6] == k) for k in ("PASS", "FAIL", "FLAG", "INFO")}
print("\nSUMMARY", counts)

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "reviews", "iter1-calc-check.md")
out = os.path.normpath(out)
os.makedirs(os.path.dirname(out), exist_ok=True)


def esc(s):
    return str(s).replace("|", "/").replace("\n", " ")


with open(out, "w") as fh:
    fh.write("# FORGE-1 ARCHITECTURE v1 - independent calculation check (iter 1)\n\n")
    fh.write("Generated by `architecture/calcs.py` (stdlib only). Status: PASS = reproduces/meets; FAIL = wrong number or "
             "criterion violated; FLAG = marginal / assumption-dependent; INFO = context.\n\n")
    fh.write(f"Totals: PASS {counts['PASS']}, FAIL {counts['FAIL']}, FLAG {counts['FLAG']}, INFO {counts['INFO']}\n\n")
    fh.write("## Architecture numbers / statements that are wrong\n\n")
    for i, e in enumerate(ERRORS, 1):
        fh.write(f"{i}. {esc(e)}\n")
    fh.write("\n## All checks\n\n")
    fh.write("| ID | Sec | Check | Architecture claim | Recomputed | Criterion | Status | Notes |\n")
    fh.write("|---|---|---|---|---|---|---|---|\n")
    for r in ROWS:
        fh.write("| " + " | ".join(esc(x) for x in r) + " |\n")
    fh.write("\nAssumptions not in the architecture are marked ASSUMED (Kt 0.11-0.13 Nm/A, motor+inverter eff 0.90, PSU eff 0.93, "
             "rope efficiencies, spool/rotor inertia, pin Fy 640 MPa, belt allowable 1.0-1.4 kN, service factor 1.5).\n")
print("wrote", out)
