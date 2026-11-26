#!/usr/bin/env python3
"""
FORGE-1 independent calculation check of ARCHITECTURE.md (v2), sections 1, 3, 4, 5.

Stdlib only.  Run:  python3 calcs.py
Prints PASS / FAIL / FLAG / INFO per check and writes
  ../reviews/iter2-calc-check.md

Status meaning
  PASS  value reproduces / criterion met with reasonable margin
  FAIL  claimed number is wrong, or criterion violated
  FLAG  marginal, assumption-dependent, or needs a design decision
  INFO  context number, no pass/fail criterion

Every input that is NOT stated in ARCHITECTURE.md is tagged "ASSUMED" in the INPUTS dict
and in the notes of the checks that use it.
"""
import os
from math import pi, sqrt, sin, atan, tan, radians, degrees, asin, ceil, log2

# ==========================================================================
# INPUTS  --  everything the checks use.  Edit here, re-run, nothing else changes.
# ==========================================================================
INPUTS = {
    # ---- general
    "g": 9.81,

    # ---- requirements (ARCHITECTURE v2 section 1)
    "frame_h_mm": 2134, "ceiling_mm": 2400,
    "footprint_max_w_m": 1.30, "footprint_max_d_m": 2.05,
    "frame_w_mm": 1220, "frame_d_mm": 1220, "pod_ext_mm": 350, "apron_mm": 480,
    "olympic_sleeve_span_mm": 1310,
    "rated_bar_kg": 300, "drop_kg": 227, "drop_h_m": 0.30, "strap_kg_rating": 450,
    "pullup_load_N": 3000, "pullup_user_kg": 120,
    "jcup_range_m": (0.55, 1.55), "strap_range_m": (0.25, 1.30), "carriage_range_m": (0.15, 1.95),
    "hole_pitch_mm": 50.8, "stroke_req_m": 2.5,

    # ---- forces / speeds (SR-09, SR-10)
    "F_set_N": 785.0, "F_con_pk_N": 980.0, "F_ecc_pk_N": 1200.0, "F_min_N": 20.0, "F_cont_req_N": 450.0,
    "v_set_req": 2.0, "v_light_req": 2.5, "F_light_N": 300.0, "v_release_max": 1.0, "F_release_N": 30.0,
    "v_overspeed_trip": 3.0,

    # ---- drivetrain (section 3.4)
    "motor_T_rated": 4.0, "motor_T_peak": 12.0, "motor_rpm_rated": 2500.0, "motor_rpm_max": 3000.0,
    "drive_overspeed_rpm": 3300.0,
    "belt_z_small": 22, "belt_z_large": 110, "belt_pitch_mm": 8.0, "belt_width_mm": 30.0, "belt_center_mm": 200.0,
    "belt_claim_teeth_mesh": 9, "belt_allow_lo_N": 1500.0, "belt_allow_hi_N": 2000.0,   # doc 4.4 "1.5-2 kN"
    "eta_belt": 0.95,
    "spool_pitch_dia_mm": 80.0, "groove_pitch_mm": 6.0, "wraps_total": 24, "wraps_dead": 5, "flange_gap_mm": 160.0,
    "carriage_travel_m": 1.8, "rope_margin_m": 0.3, "first_span_m": 1.9,
    "duty_set_s": 40.0, "duty_rest_s": 90.0, "ecc_overload_rest_s": 150.0,

    # ---- rope / sheaves (section 3.3)
    "rope_d_mm": 5.0, "rope_mbs_lo_kN": 22.0, "rope_mbs_hi_kN": 25.0, "splice_eff": 0.9,
    "bend_eff": 0.85,          # ASSUMED: HMPE strength retention at D:d = 16
    "sheave_od_mm": 90.0, "sheave_pitch_mm": 80.0,

    # ---- structure (section 3.1 / 4.6)
    "upr_B_mm": 50.8, "upr_H_mm": 76.2, "upr_t_mm": 3.0,       # 2x3 11 ga, H = fore-aft (holed 2" faces front/back)
    "upr_Fy_MPa": 345.0,       # ASSUMED 50 ksi rack tube
    "upr_I_claim_cm4": 55.6, "upr_S_claim_cm3": 14.6,
    "hole_d_mm": 17.5, "hole_claim_sigma_MPa": 27.0,
    "carriage_load_N": 2 * 1200.0, "carriage_h_m": 1.95,
    "pin_d_mm": 16.0, "pin_Fy_MPa": 640.0,                     # pin Fy ASSUMED (hardened)
    "bar_OD_mm": 31.75, "bar_wall_mm": 6.35, "bar_span_mm": 559.0, "bar_Fy_MPa": 450.0, "bar_claim_sigma_MPa": 153.0,

    # ---- platform (section 3.2)
    "user_kg": 120.0, "cable_down_N": 1200.0, "cell_rating_kg": 50.0, "n_cells": 4,
    "deck_w_m": 1.118, "deck_d_m": 1.220, "ply_t_mm": 18.0, "ply_rho": 680.0, "rubber_t_mm": 15.0, "rubber_rho": 1100.0,
    "cell_overload_factor": 1.5,   # ASSUMED safe overload of a 50 kg bar-type half-bridge cell
    "cell_half_span_x_m": 0.50, "cell_half_span_y_m": 0.55,    # ASSUMED cell positions (lateral, fore-aft)
    "cop_offset_x_m": 0.20, "cop_offset_y_m": 0.15,            # ASSUMED worst realistic centre-of-pressure offset
    "jump_dyn_factor": 3.0,        # ASSUMED landing / step peak force in bodyweights
    "platform_total_kg_claim": 60.0,

    # ---- stability (section 4.7)
    "m_frame_kg": 110.0, "m_platform_kg": 60.0, "m_pod_kg": 25.0, "n_pods": 2, "restoring_lever_m": 0.6,
    "pull_height_m": 2.0, "cap_unocc_N": 200.0, "cap_SR17_text_N": 250.0, "SF_tip_req": 1.5,

    # ---- mains / power (SR-13, section 4.3)
    "V_mains": 230.0, "I_breaker_A": 10.0, "P_avg_limit_W": 2000.0, "P_peak_limit_W": 2300.0,
    "v_ecc_claim": 0.6, "P_ecc_el_claim_W": 850.0, "n_stations": 2,
    "eta_motor_drive": 0.89,   # implied by the doc's 720 W -> 850 W (0.95 x 0.89 = 0.846)
    "P_cu_rated_W": 90.0,      # ASSUMED motor copper loss at 4 Nm (80 mm 1 kW servo; 50-120 W plausible)
    "P_drive_loss_W": 40.0,    # ASSUMED drive conduction/switching loss under load
    "P_aux_W": 120.0,          # ASSUMED 24 V SMPS + Pi 5 + drive logic

    # ---- braking resistor (SR-14)
    "R_brake_ohm": 50.0, "P_brake_W": 500.0, "brake_on_V": 380.0,   # brake-on threshold ASSUMED typical 220 V drive
    "set_reps": 10, "set_stroke_m": 2.0, "set_v_con": 2.0,
    "res_mass_kg": 1.0, "res_c_J_per_kgK": 900.0,                   # ASSUMED 1 kg Al-housed resistor, c of aluminium
    "res_Rth_heatsink": 0.5, "res_Rth_free": 1.6,                   # ASSUMED K/W to ambient (bolted to pod plate / free air)
    "pod_ambient_C": 40.0, "res_temp_limit_C": 150.0,               # ASSUMED air in closed pod; limit for rope/plastics/touch

    # ---- analog torque command (section 5.1)
    "dac_bits": 12, "dac_span_V": 20.0, "torque_fs_Nm": 12.0, "FS_force_N": 1200.0,
    "drive_adc_bits": 12,      # ASSUMED drive analog-input resolution (verify on datasheet)
    "dac_inl_lsb": 2.0, "opamp_offset_mV": 5.0, "drive_offset_mV": 10.0,   # ASSUMED
    "force_accuracy_pct_FS": 2.0, "ramp_user_Nps": 3000.0, "ctrl_loop_hz": 1000.0,

    # ---- release detection (section 5.2, SR-16)
    "v_fast_ecc": 1.5, "t_fast_ecc_s": 0.3, "a_release_thr": 15.0,
    "cell_drop_frac": 0.5, "cell_drop_ms": 5.0, "release_budget_ms": 5.0,
    "enc_bits": 14, "plaus_pct": 10.0, "plaus_N": 30.0,
    "fault_ramp_Nps": 30000.0,
    "J_rotor": 1.5e-4,         # ASSUMED servo rotor inertia, kg m^2 (80 mm / 1 kW class)
    "pulley_lightening": 0.5,  # ASSUMED fraction of a solid Al disc for the 110T HTD-8M pulley (pockets/bore)
    "spool_root_mm": 75.0, "spool_len_mm": 160.0, "spool_flange_dia_mm": 100.0, "spool_flange_t_mm": 4.0,
    "t_cell_ms": 0.75, "t_loop_ms": 1.0, "t_dac_ms": 0.1, "t_drive_ms": 2.0,   # ASSUMED latency budget items
    "al_rho": 2700.0,

    # ---- power-flow direction (text claims, section 4.3)
    "concentric_is": "regen", "eccentric_is": "motoring",
}

I = INPUTS
g = I["g"]
ROWS = []      # (id, section, item, claim, recomputed, criterion, status, note, fix)


def add(cid, sec, item, claim, calc, crit, status, note="", fix=""):
    assert status in ("PASS", "FAIL", "FLAG", "INFO")
    ROWS.append((cid, sec, item, claim, calc, crit, status, note, fix))
    print(f"{status:4} {cid:8} {item} | claim: {claim} | calc: {calc} | crit: {crit} | {note}")


def close(a, b, tol):
    return abs(a - b) <= tol * abs(b)


def claim_check(cid, sec, item, claimed, computed, unit, tol=0.02, note="", fmt="{:.4g}", fix=""):
    ok = close(claimed, computed, tol)
    add(cid, sec, item, f"{fmt.format(claimed)} {unit}", f"{fmt.format(computed)} {unit}",
        f"match within {tol*100:.0f}%", "PASS" if ok else "FAIL", note, fix if not ok else "")
    return ok


# --------------------------------------------------------------------------
# Derived constants
# --------------------------------------------------------------------------
R_SP = I["spool_pitch_dia_mm"] / 2000.0
N = I["belt_z_large"] / I["belt_z_small"]
ETA = I["eta_belt"]
K_F = N * ETA / R_SP                      # motor torque [Nm] -> rope force [N] :  F = T * K_F
T_RATED, T_PEAK = I["motor_T_rated"], I["motor_T_peak"]
F_SET, F_CON, F_ECC = I["F_set_N"], I["F_con_pk_N"], I["F_ecc_pk_N"]
RPM_RATED, RPM_MAX = I["motor_rpm_rated"], I["motor_rpm_max"]
UPR_B, UPR_H, UPR_T = I["upr_B_mm"], I["upr_H_mm"], I["upr_t_mm"]
CIRC = pi * I["spool_pitch_dia_mm"] / 1000.0
D_P1 = I["belt_z_small"] * I["belt_pitch_mm"] / pi      # pitch diameters, mm
D_P2 = I["belt_z_large"] * I["belt_pitch_mm"] / pi
T_ECC_M = F_ECC / K_F                                   # motor Nm at peak eccentric
T_SET_M = F_SET / K_F
T_CON_M = F_CON / K_F


def _rr(B, H, R, n=40000):
    dy = H / n
    Ix = A = 0.0
    for i in range(n):
        y = -H / 2 + (i + 0.5) * dy
        ay = abs(y)
        if ay > H / 2 - R:
            d = ay - (H / 2 - R)
            w = B - 2 * (R - sqrt(max(R * R - d * d, 0.0)))
        else:
            w = B
        Ix += w * y * y * dy
        A += w * dy
    return Ix, A


def tube(B, H, t):
    """I (mm^4) and A (mm^2) of a rounded rectangular tube bending in the H direction."""
    Io, Ao = _rr(B, H, 2 * t)
    Ii, Ai = _rr(B - 2 * t, H - 2 * t, t)
    return Io - Ii, Ao - Ai


# ==========================================================================
# SECTION 1 : requirements arithmetic
# ==========================================================================
S = "1"
add("S1-01", S, "SR-01 frame height 84 in", "2134 mm", f"{84*25.4:.1f} mm; ceiling margin {I['ceiling_mm']-I['frame_h_mm']} mm",
    "<= 2400", "PASS")

depth = I["pod_ext_mm"] + I["frame_d_mm"] + I["apron_mm"]
add("S1-02", S, "SR-02 footprint depth = pod 350 + frame 1220 + apron 480", f"<= {I['footprint_max_d_m']} m",
    f"{depth} mm; width {I['frame_w_mm']} mm vs {I['footprint_max_w_m']*1000:.0f}", "<= 2050 x 1300",
    "FLAG" if depth >= I["footprint_max_d_m"] * 1000 else "PASS",
    "Exactly on the limit (zero margin); pod rail extension, belt guard or the 1067 mm-deep rack option change the answer.",
    "Take the 1067 mm rack depth as baseline (gives 1897 mm) or state SR-02 as <= 2.10 m.")

inner = I["frame_w_mm"] - 2 * UPR_B
add("S1-03", S, "Inner width (50.8 mm lateral, 2-inch faces front/back)", "1118 mm", f"{inner:.1f} mm", "consistent orientation", "PASS",
    "v1 inconsistency resolved: holed 2-inch faces front/back means 50.8 mm lateral and the 76.2 mm side is fore-aft (strong axis for cable pulls).")
add("S1-04", S, "Olympic sleeve span vs frame", "fits",
    f"shaft between sleeves {I['olympic_sleeve_span_mm']} mm vs inner {inner:.0f} mm / outer {I['frame_w_mm']} mm: sleeve clears outer by "
    f"{(I['olympic_sleeve_span_mm']-I['frame_w_mm'])/2:.0f} mm per side", "> 0", "PASS")
add("S1-05", S, "SR-03 loads", "300 kg rated, 4x ultimate, 1.5x no set",
    f"rated {I['rated_bar_kg']*g:.0f} N; 1.5x {1.5*I['rated_bar_kg']*g/1000:.2f} kN; 4x {4*I['rated_bar_kg']*g/1000:.2f} kN", "info", "INFO")

# SR-04 straps
m_d, h_d = I["drop_kg"], I["drop_h_m"]
E_drop = m_d * g * h_d
Fstrap = I["strap_kg_rating"] * g
d_req = E_drop / (Fstrap - m_d * g)               # F_tot = 2*Fstrap ; F_tot*d/2 = mg(h+d)
d_avail = 0.25 - 0.05                              # lowest strap 0.25 m, deck top ~0.05 m (bar centre, ignores plate radius)
F_pk_av = 2 * m_d * g * (h_d + d_avail) / d_avail
rows_s = "; ".join(f"d={d*1000:.0f} mm -> {2*m_d*g*(h_d+d)/d/2/g:.0f} kg-eq/strap" for d in (0.05, 0.10, 0.20, d_req))
add("S1-06", S, "SR-04 227 kg / 0.30 m onto 2 straps rated 450 kg each (energy balance)", ">= 450 kg straps suffice",
    f"E = {E_drop:.0f} J; stroke needed at rated load = {d_req*1000:.0f} mm; with ASSUMED available stroke {d_avail*1000:.0f} mm "
    f"(0.25 m strap - 0.05 m deck, bar centre) peak = {F_pk_av/1000:.1f} kN = {F_pk_av/2/g:.0f} kg-eq/strap; {rows_s}",
    "peak <= 2 x 450 kg", "FLAG" if F_pk_av / 2 > Fstrap else "PASS",
    "Plate radius (225 mm) shrinks the real stroke at the lowest strap setting; strap elongation + bar sag must supply the stroke.",
    "Specify straps by absorbed energy (>= 668 J with stroke >= 0.30 m), put the lowest strap setting at >= 0.40 m, or rate straps >= 600 kg-eq.")

amp = I["pullup_load_N"] / (I["pullup_user_kg"] * g)
add("S1-07", S, "SR-05 3 kN vs 120 kg user", "3 kN", f"dynamic amplification = 3000/{I['pullup_user_kg']*g:.0f} = {amp:.2f}",
    ">= 2.0 (strict pull-ups)", "PASS", "Kipping excluded for heavy users by SR-01 note.")

lo, hi = I["jcup_range_m"]; slo, shi = I["strap_range_m"]; clo, chi = I["carriage_range_m"]
p = I["hole_pitch_mm"] / 1000
ns = [(hi - lo) / p, (shi - slo) / p, (chi - clo) / p]
add("S1-08", S, "SR-06/07 index counts at 50.8 mm pitch", "50.8 mm",
    f"J-cup {ns[0]:.2f}, straps {ns[1]:.2f}, carriage {ns[2]:.2f} intervals", "integer",
    "FLAG" if any(abs(x - round(x)) > 0.02 for x in ns) else "PASS",
    "v1 used 50 mm and came out integer; with 50.8 mm the quoted ends no longer land on holes.",
    f"Restate ranges as hole counts: J-cup {round(ns[0])} intervals ({round(ns[0])*p:.3f} m), straps {round(ns[1])} ({round(ns[1])*p:.3f} m), "
    f"carriage {round(ns[2])} ({round(ns[2])*p:.3f} m).")

for lbl, kg_, F, sfx in (("set 80 kg", 80, F_SET, "a"), ("conc peak 100 kg", 100, F_CON, "b")):
    claim_check(f"S1-09{sfx}", S, f"SR-09 {lbl} -> N", F, kg_ * g, "N", 0.01)
add("S1-10", S, "SR-09 ecc peak 1200 N", "+53 %", f"{F_ECC:.0f}/{F_SET:.0f} = +{(F_ECC/F_SET-1)*100:.1f} % vs set; +{(F_ECC/F_CON-1)*100:.1f} % vs conc peak; "
    f"{F_ECC/g:.0f} kg", "match", "PASS")

Dd_sp = I["spool_pitch_dia_mm"] / I["rope_d_mm"]
Dd_sh = I["sheave_pitch_mm"] / I["rope_d_mm"]
add("S1-11", S, "SR-12 D:d on pitch diameter (spool / sheave)", ">= 15", f"{Dd_sp:.1f} / {Dd_sh:.1f}", ">= 15", "PASS" if min(Dd_sp, Dd_sh) >= 15 else "FAIL")
add("S1-12", S, "Sheave pitch dia vs OD", "OD 90 / pitch 80",
    f"rope centre {(I['sheave_od_mm']-I['sheave_pitch_mm'])/2:.1f} mm below rim (rope top {(I['sheave_od_mm']-I['sheave_pitch_mm'])/2-I['rope_d_mm']/2:.1f} mm below rim)",
    "groove depth to rope centre >= 5 mm", "INFO", "Needs a deep groove (>= 7.5 mm incl. rope) - check the sheave drawing.")
mbs_lo = I["rope_mbs_lo_kN"] * I["splice_eff"]
mbs_bend = mbs_lo * I["bend_eff"]
add("S1-13", S, "SR-12 rope MBS >= 10x peak (12 kN)", "20 kN after splice = 16.6x",
    f"{I['rope_mbs_lo_kN']}-{I['rope_mbs_hi_kN']} kN x {I['splice_eff']} = {mbs_lo:.1f} kN ({mbs_lo/(F_ECC/1000):.1f}x); with ASSUMED bend retention "
    f"{I['bend_eff']} at D:d 16 -> {mbs_bend:.1f} kN ({mbs_bend/(F_ECC/1000):.1f}x)", ">= 10x", "PASS" if mbs_bend / (F_ECC / 1000) >= 10 else "FAIL",
    "Supplier MBS for 5 mm SK78 still open (section 8 item 2).")
add("S1-14", S, "SR-13 mains limits", "230 V/10 A: 2.0 kW avg / 2.3 kW peak",
    f"{I['V_mains']*I['I_breaker_A']:.0f} W = breaker rating; 2.0 kW avg = {I['P_avg_limit_W']/(I['V_mains']*I['I_breaker_A'])*100:.0f} % of breaker; "
    f"peak = {I['P_peak_limit_W']/(I['V_mains']*I['I_breaker_A'])*100:.0f} %", "<= 100 %", "PASS",
    "Peak equals 100 % of the breaker rating; a B10 holds ~1.13x indefinitely so short peaks above 2.3 kW will not nuisance-trip but SR-13 as written is the binding limit.")
add("S1-15", S, "SR-17 text vs section 4.7 cap", "SR-17: 250 N/station",
    f"SR-17 still says {I['cap_SR17_text_N']:.0f} N; section 4.7 / H9 / this check use {I['cap_unocc_N']:.0f} N", "consistent", "FAIL",
    "250 N gives SF 1.29 < 1.5 (see S4.7-02).", "Change SR-17 to 200 N/station.")

# ==========================================================================
# SECTION 3 : derived numbers
# ==========================================================================
S = "3"
claim_check("S3-01", S, "Belt ratio 110T/22T", 5, N, "", 0.001)
add("S3-02", S, "HTD-8M pitch diameters", "22T 56.0 mm", f"22T {D_P1:.2f} mm, 110T {D_P2:.2f} mm (large pulley is 280 mm: sets pod height/width)", "match",
    "PASS" if close(56.0, D_P1, 0.005) else "FAIL")
Lp = 2 * I["belt_center_mm"] + pi / 2 * (D_P1 + D_P2) + (D_P2 - D_P1) ** 2 / (4 * I["belt_center_mm"])
teeth_belt = Lp / I["belt_pitch_mm"]
add("S3-03", S, "Belt length at 200 mm centres", "n/a", f"Lp = {Lp:.0f} mm = {teeth_belt:.1f} teeth -> nearest standard 8M-1000 (125T) "
    f"gives C = {(1000 - pi/2*(D_P1+D_P2)) / 4 + sqrt(((1000 - pi/2*(D_P1+D_P2))/4)**2 - (D_P2-D_P1)**2/8):.1f} mm", "info", "INFO",
    "Idler tensioner takes up the difference.")

live = I["stroke_req_m"] + I["carriage_travel_m"] + I["rope_margin_m"]
w_live = live / CIRC
claim_check("S3-04", S, "Live rope = stroke 2.5 + carriage 1.8 + margin 0.3", 4.6, live, "m", 0.01)
add("S3-05", S, "Live wraps needed (+5 dead)", "18.3 -> 19 live + 5 dead = 24", f"{w_live:.2f} -> {ceil(w_live)} live + {I['wraps_dead']} = {ceil(w_live)+I['wraps_dead']}",
    "match", "PASS" if ceil(w_live) + I["wraps_dead"] == I["wraps_total"] else "FAIL")
groove = I["wraps_total"] * I["groove_pitch_mm"]
add("S3-06", S, "Groove length vs flange gap", "144 mm in 160 mm", f"{I['wraps_total']} x {I['groove_pitch_mm']:.0f} = {groove:.0f} mm; spare {I['flange_gap_mm']-groove:.0f} mm",
    ">= 1 pitch spare", "PASS" if I["flange_gap_mm"] - groove >= I["groove_pitch_mm"] else "FAIL")
land = I["groove_pitch_mm"] - 1.06 * I["rope_d_mm"]
add("S3-07", S, "Groove land between 6 mm-pitch grooves for 5 mm rope (groove width ~1.06 d)", "n/a",
    f"land ~ {land:.2f} mm (pitch/d = {I['groove_pitch_mm']/I['rope_d_mm']:.2f})", ">= 1.5 mm", "FLAG" if land < 1.5 else "PASS",
    "Thin 6061 land; coated rope swells under load. Same flag as v1 but milder (v1 7 mm / 6 mm).",
    "Use 6.5 mm pitch with a ~170 mm flange gap (24 x 6.5 = 156 mm), or CNC-ground grooves held to a land >= 1 mm.")
fleet = degrees(atan(groove / 2 / (I["first_span_m"] * 1000)))
span_min = groove / 2 / tan(radians(2.5)) / 1000
claim_check("S3-08", S, "Fleet half-angle atan(72/1900)", 2.2, fleet, "deg", 0.02, note=f"limit 2.5 deg grooved drum; min first span {span_min:.2f} m")
add("S3-09", S, "Fleet angle limit", "<= 2.5 deg", f"{fleet:.2f} deg", "<= 2.5", "PASS" if fleet <= 2.5 else "FAIL")
rope_total = I["first_span_m"] + (I["frame_h_mm"] / 1000 - I["carriage_range_m"][1]) + 0.3 + I["wraps_total"] * CIRC
claim_check("S3-10", S, "Total rope per station (carriage top, handle home)", 8.3, rope_total, "m", 0.02,
            note=f"= {I['first_span_m']} span + 0.18 top-to-carriage + 0.3 handle + {I['wraps_total']}x{CIRC:.4f} on spool")

# ==========================================================================
# SECTION 4.1 force & torque
# ==========================================================================
S = "4.1"
claim_check("S4.1-01", S, "Spool torque at 1200 N", 48.0, F_ECC * R_SP, "Nm", 0.005)
claim_check("S4.1-02", S, "Motor torque at peak eccentric", 10.1, T_ECC_M, "Nm", 0.005)
add("S4.1-03", S, "Motor peak torque margin", "84 %", f"{T_ECC_M:.2f}/{T_PEAK} = {T_ECC_M/T_PEAK*100:.0f} % of peak", "<= 100 %",
    "PASS" if T_ECC_M <= T_PEAK else "FAIL", "No allowance for inertia torque (see REL-02/03) or rope/sheave friction.")
claim_check("S4.1-04", S, "Motor torque at conc peak 980 N", 8.25, T_CON_M, "Nm", 0.005)
claim_check("S4.1-05", S, "Motor torque at set rating 785 N", 6.61, T_SET_M, "Nm", 0.005)
mult = T_SET_M / T_RATED
claim_check("S4.1-06", S, "Motor torque / rated at 785 N", 1.65, mult, "x", 0.005)
duty = I["duty_set_s"] / (I["duty_set_s"] + I["duty_rest_s"])
rms = mult * sqrt(duty)
claim_check("S4.1-07", S, "RMS torque / rated (flat 785 N, 40 s set / 90 s rest)", 0.92, rms, "x rated", 0.01, note=f"duty {duty*100:.1f} %")
T_rms_set = sqrt((T_SET_M ** 2 + T_ECC_M ** 2) / 2)
m2 = T_rms_set / T_RATED
claim_check("S4.1-08", S, "RMS in eccentric-overload at 31 % duty (785 con / 1200 ecc)", 1.18, m2 * sqrt(duty), "x rated", 0.02,
            note=f"set RMS {T_rms_set:.2f} Nm = {m2:.2f}x rated")
duty_150 = I["duty_set_s"] / (I["duty_set_s"] + I["ecc_overload_rest_s"])
rms150 = m2 * sqrt(duty_150)
add("S4.1-09", S, "Eccentric-overload with firmware rest >= 150 s", "RMS < 1.0 x rated",
    f"duty {duty_150*100:.1f} % -> {rms150:.3f}x rated (max duty for 1.0x = {100/m2**2:.1f} %, rest >= {I['duty_set_s']/(1/m2**2)-I['duty_set_s']:.0f} s)",
    "<= 1.0x", "PASS" if rms150 <= 1.0 else "FAIL",
    "Only ~2 % margin on an I2t model that is unvalidated (section 8 item 3)." if rms150 > 0.95 else "")
F_cont = T_RATED * K_F
claim_check("S4.1-10", S, "Continuous force (100 % duty)", 475, F_cont, "N", 0.005)
add("S4.1-11", S, "Continuous force vs SR-09", ">= 450 N", f"{F_cont:.0f} N ({F_cont/g:.1f} kg)", ">= 450", "PASS" if F_cont >= I["F_cont_req_N"] else "FAIL")

# ==========================================================================
# SECTION 4.2 speed
# ==========================================================================
S = "4.2"
rpm_sp = RPM_RATED / N
v_rated = rpm_sp * 2 * pi / 60 * R_SP
claim_check("S4.2-01", S, "Spool rpm at 2500 rpm motor", 500, rpm_sp, "rpm", 0.001)
claim_check("S4.2-02", S, "Cable speed at rated 2500 rpm", 2.09, v_rated, "m/s", 0.005)
add("S4.2-03", S, "SR-10 speed at 785 N", ">= 2.0 m/s", f"{v_rated:.2f} m/s at rated rpm and {T_SET_M:.2f} Nm ({mult:.2f}x rated torque)", ">= 2.0",
    "FLAG" if mult > 1 else "PASS",
    "Rated rpm is quoted at RATED torque; 1.65x torque at 2500 rpm needs extra voltage (IR drop). The 220 V motor/drive is already near full voltage at rated point.",
    "Get motor Ke/R from the datasheet and check V = E + I*R at 6.6 Nm / 2500 rpm against 230 V bus (sourcing task, section 8 item 1).")
v_max = RPM_MAX / N * 2 * pi / 60 * R_SP
claim_check("S4.2-04", S, "Cable speed at 3000 rpm (light load)", 2.51, v_max, "m/s", 0.005)
rpm_trip = I["v_overspeed_trip"] / R_SP * 60 / (2 * pi) * N
v_drv_trip = I["drive_overspeed_rpm"] / N * 2 * pi / 60 * R_SP
claim_check("S4.2-05", S, "Motor rpm at 3.0 m/s MCU trip", 3580, rpm_trip, "rpm", 0.005)
add("S4.2-06", S, "Overspeed chain: drive 3300 rpm vs MCU 3.0 m/s vs motor max 3000 rpm", "MCU trips at 3.0 m/s",
    f"drive trip {I['drive_overspeed_rpm']:.0f} rpm = {v_drv_trip:.2f} m/s < MCU {I['v_overspeed_trip']:.1f} m/s ({rpm_trip:.0f} rpm = {rpm_trip/RPM_MAX*100:.0f} % of 3000 rpm max)",
    "MCU trip < drive trip <= motor max", "FAIL",
    "MCU trip is above the drive's own overspeed and 19 % above motor max rpm, so it can never act first and the 3.0 m/s figure is not a usable limit.",
    f"Set MCU trip to ~2.75 m/s (3280 rpm, below the 3300 rpm drive trip) or lower drive overspeed to 3100 rpm (2.60 m/s); restate SR-10 trip accordingly.")

# ==========================================================================
# SECTION 4.3 power (direction as in v2)
# ==========================================================================
S = "4.3"
add("S4.3-01", S, "Power-flow direction", "concentric = regen, eccentric = motoring",
    f"concentric: user pulls rope OUT against motor torque -> motor generating; eccentric: motor reels rope IN against user -> motor drawing",
    "sign convention", "PASS" if (I["concentric_is"], I["eccentric_is"]) == ("regen", "motoring") else "FAIL", "v1 error fixed.")
P_con = F_SET * I["set_v_con"]
claim_check("S4.3-02", S, "Concentric 785 N x 2.0 m/s", 1.57, P_con / 1000, "kW", 0.01)
E_set = F_SET * I["set_stroke_m"] * I["set_reps"]
claim_check("S4.3-03", S, "Set energy 785 N x 2 m x 10 reps", 15.7, E_set / 1000, "kJ", 0.005)
P_ecc_mech = F_ECC * I["v_ecc_claim"]
claim_check("S4.3-04", S, "Eccentric 1200 N x 0.6 m/s", 720, P_ecc_mech, "W", 0.005)
P_el_doc = P_ecc_mech / (ETA * I["eta_motor_drive"])
claim_check("S4.3-05", S, "Electrical per station (doc: 850 W, eta 0.95 x 0.89)", 850, P_el_doc, "W", 0.02)
add("S4.3-06", S, "Two stations eccentric (doc arithmetic)", "1.7 kW < 2.3 kW", f"{2*P_el_doc/1000:.2f} kW + aux {I['P_aux_W']} W = {(2*P_el_doc+I['P_aux_W'])/1000:.2f} kW",
    "<= 2.3 kW", "PASS", "Reproduces ONLY with a constant 0.89 motor+drive efficiency - see M-01/M-02 for the I2R-corrected value.")

# ==========================================================================
# SECTION 4.4 belt
# ==========================================================================
S = "4.4"
r_p = D_P1 / 2000.0
Ft_pk = T_ECC_M / r_p
Ft_mpk = T_PEAK / r_p
claim_check("S4.4-01", S, "Tangential belt force at 10.1 Nm on 22T", 361, Ft_pk, "N", 0.01)
add("S4.4-02", S, "Belt SF vs 1.5-2 kN allowable", "SF >= 4",
    f"at 10.1 Nm: {I['belt_allow_lo_N']/Ft_pk:.1f}-{I['belt_allow_hi_N']/Ft_pk:.1f}; at drive peak 12 Nm ({Ft_mpk:.0f} N): {I['belt_allow_lo_N']/Ft_mpk:.1f}-{I['belt_allow_hi_N']/Ft_mpk:.1f}; "
    f"with 1.5 service factor {I['belt_allow_lo_N']/(1.5*Ft_mpk):.1f}-{I['belt_allow_hi_N']/(1.5*Ft_mpk):.1f}", ">= 2.5 incl. service factor",
    "PASS" if I["belt_allow_lo_N"] / (1.5 * Ft_mpk) >= 2.5 else "FLAG", "Allowable is the doc's own estimate (section 8 item 2); SF 4 holds only without service factor.",
    "Confirm HTD-8M 30 mm rated tension from the Gates/Optibelt table; if < 1.5 kN use 50 mm belt width.")
C = I["belt_center_mm"]
th = pi - 2 * asin((D_P2 - D_P1) / 2 / C)
zm = I["belt_z_small"] * th / (2 * pi)
x9 = (pi - 2 * pi * I["belt_claim_teeth_mesh"] / I["belt_z_small"]) / 2
C9 = (D_P2 - D_P1) / 2 / sin(x9)
add("S4.4-03", S, "Teeth in mesh on 22T at 200 mm centres", ">= 9",
    f"wrap {degrees(th):.0f} deg -> {zm:.1f} teeth; 9 teeth needs C >= {C9:.0f} mm", ">= 9 (claim); >= 6 for no derate", "FAIL" if zm < I["belt_claim_teeth_mesh"] else "PASS",
    "Claimed number is wrong (the 280 mm large pulley closes the wrap). 6.8 teeth is still above the usual 6-tooth no-derate threshold.",
    f"Correct the text to '>= 6 (6.8 at 200 mm)', or lengthen the centre distance to ~{C9:.0f} mm if 9 teeth is wanted (pod gets longer).")
add("S4.4-04", S, "Belt speed at 3000 rpm", "n/a", f"{RPM_MAX*pi*D_P1/1000/60:.1f} m/s", "<= 30", "PASS")
add("S4.4-05", S, "Large-pulley tangential force (same belt)", "n/a", f"{F_ECC*R_SP/(D_P2/2000.0):.0f} N vs {Ft_pk:.0f} N on 22T (differ by belt efficiency)", "info", "INFO")

# ==========================================================================
# SECTION 4.6 structure
# ==========================================================================
S = "4.6"
Is, A_t = tube(UPR_B, UPR_H, UPR_T)
Ss = Is / (UPR_H / 2)
claim_check("S4.6-01", S, "Upright I strong axis (rounded-corner numeric)", I["upr_I_claim_cm4"], Is / 1e4, "cm^4", 0.05)
claim_check("S4.6-02", S, "Upright S strong axis", I["upr_S_claim_cm3"], Ss / 1e3, "cm^3", 0.05)
dI = 2 * I["hole_d_mm"] * UPR_T * ((UPR_H - UPR_T) / 2) ** 2 + 2 * I["hole_d_mm"] * UPR_T ** 3 / 12
Is_net = Is - dI
Ss_net = Is_net / (UPR_H / 2)
add("S4.6-03", S, "Net section through 17.5 mm pin/bolt holes (front+back faces, the flanges)", "n/a",
    f"I_net = {Is_net/1e4:.1f} cm^4, S_net = {Ss_net/1e3:.2f} cm^3 ({Ss_net/Ss*100:.0f} % of gross)", "info", "INFO",
    f"hole/face width = {I['hole_d_mm']/UPR_B*100:.0f} %; the carriage pin hole is exactly where the moment is largest.")
F = I["carriage_load_N"]
L_u = I["frame_h_mm"] / 1000
a_u = I["carriage_h_m"]
b_u = L_u - a_u
M_ss = F * a_u * b_u / L_u
claim_check("S4.6-04", S, "Moment F a b / L at carriage 1.95 m (2.4 kN)", 400, M_ss, "Nm", 0.02, note=f"b = {b_u:.3f} m (doc used 0.18)")
sg, sn = M_ss * 1e3 / Ss, M_ss * 1e3 / Ss_net
claim_check("S4.6-05", S, "Stress, gross strong axis", I["hole_claim_sigma_MPa"], sg, "MPa", 0.05)
add("S4.6-06", S, "Stress at the pin hole (net section)", "27 MPa", f"{sn:.0f} MPa", f"<= 0.6 Fy = {0.6*I['upr_Fy_MPa']:.0f}",
    "PASS" if sn <= 0.6 * I["upr_Fy_MPa"] else "FAIL", "Fy 345 ASSUMED.")
RB = F * a_u ** 2 * (3 * L_u - a_u) / (2 * L_u ** 3)
M_fp = RB * b_u
add("S4.6-07", S, "True fixed-base / pinned-top moment (doc uses simple-beam formula)", "0.40 kN m", f"{M_fp:.0f} Nm; prop reaction {RB:.0f} N", "info", "INFO",
    "Prop (top side rail) must carry ~2 kN per loaded upright: joints at the top rail corners are the real check.")
M_cant = F * a_u
add("S4.6-08", S, "If the top side rails were absent (cantilever)", "rails present (v2)",
    f"M = {M_cant:.0f} Nm, sigma = {M_cant*1e3/Ss:.0f} gross / {M_cant*1e3/Ss_net:.0f} net MPa", f"<= {0.6*I['upr_Fy_MPa']:.0f}",
    "INFO", "Confirms the top side rails are structural, not optional; bought racks without them are not usable.")

# pull-up bar
D, d = I["bar_OD_mm"], I["bar_OD_mm"] - 2 * I["bar_wall_mm"]
Ibar = pi / 64 * (D ** 4 - d ** 4)
Sbar = Ibar / (D / 2)
Pb, Lb = I["pullup_load_N"], I["bar_span_mm"]
M1 = Pb * Lb / 4 / 1000
s1 = M1 * 1e3 / Sbar
claim_check("S4.6-09", S, "Bar stress, 3 kN at mid of 559 mm span", I["bar_claim_sigma_MPa"], s1, "MPa", 0.01)
add("S4.6-10", S, "Bar allowable", "<= 0.6 Fy", f"{s1:.0f} <= {0.6*I['bar_Fy_MPa']:.0f} MPa; SF to yield {I['bar_Fy_MPa']/s1:.1f}", "<= 270", "PASS" if s1 <= 0.6 * I["bar_Fy_MPa"] else "FAIL")
l = Lb
RA = 0.5 * Pb - 3 * Pb / 32
RC = -3 * Pb / 32
RBm = Pb - RA - RC
add("S4.6-11", S, "Bar as 2-span continuous beam on 3 tabs: reactions (3 kN at mid of one span)", "n/a",
    f"end tab {RA:.0f} N, centre tab {RBm:.0f} N, far end tab uplift {-RC:.0f} N; M_max = 13Pl/64 = {13*Pb*l/64/1000:.0f} Nm ({13*Pb*l/64/1000*1e3/Sbar:.0f} MPa)",
    "tab / bolt check", "INFO", f"Centre tab carries {RBm/1000:.2f} kN and the far tab needs uplift (pull-out) capacity of {-RC:.0f} N. Doc stress is conservative.")

# pin
P_pin = I["carriage_load_N"]
A_pin = pi / 4 * I["pin_d_mm"] ** 2
tau = P_pin / (2 * A_pin)
tau_allow = 0.577 * I["pin_Fy_MPa"] / 1.5
claim_check("S4.6-12", S, "Pop-pin double shear at 2.4 kN", 6.0, tau, "MPa", 0.05, note=f"allow {tau_allow:.0f} MPa (Fy 640 ASSUMED)")
br2 = P_pin / (2 * I["pin_d_mm"] * UPR_T)
br1 = P_pin / (I["pin_d_mm"] * UPR_T)
claim_check("S4.6-13", S, "Pin bearing on both upright walls", 25.0, br2, "MPa", 0.05, note=f"one wall only: {br1:.0f} MPa; limit {0.6*I['upr_Fy_MPa']:.0f}")
slop = I["hole_d_mm"] - I["pin_d_mm"]
add("S4.6-14", S, "Pin 16 mm in 17.5 mm hole", "17.5 -> 16 mm fit", f"diametral clearance {slop:.1f} mm (was 9.4 mm in v1)", "<= 2 mm", "PASS" if slop <= 2.0 else "FAIL",
    "Pin only retains vertically; UHMW pads locate the carriage laterally.")
area_b = 16 * UPR_T
cases = [("pull-up end reaction", RA), ("one J-cup bolt at 4x300 kg / 2", 4 * I["rated_bar_kg"] * g / 2), ("peak rope x2", 2 * F_ECC)]
txt = "; ".join(f"{n_}: {F_/area_b:.0f} MPa" for n_, F_ in cases)
add("S4.6-15", S, "M16 bearing in 3.0 mm wall (17.5 mm holes)", "n/a", txt, f"<= {0.6*I['upr_Fy_MPa']:.0f}",
    "PASS" if max(c[1] for c in cases) / area_b <= 0.6 * I["upr_Fy_MPa"] else "FAIL", "Crush sleeves still required (thin wall).")

# ==========================================================================
# SECTION 4.7 stability
# ==========================================================================
S = "4.7"
m_tot = I["m_frame_kg"] + I["m_platform_kg"] + I["n_pods"] * I["m_pod_kg"]
M_rest = m_tot * g * I["restoring_lever_m"]
claim_check("S4.7-01", S, "Restoring moment (220 kg x g x 0.6 m)", 1.29, M_rest / 1000, "kN m", 0.01)
for cap, lbl, claimed_sf, sfx in ((I["cap_SR17_text_N"], "250 N (SR-17 text)", 1.3, "a"), (I["cap_unocc_N"], "200 N (section 4.7)", 1.6, "b")):
    M_ov = I["n_stations"] * cap * I["pull_height_m"]
    SF = M_rest / M_ov
    claim_check(f"S4.7-02{sfx}", S, f"SF at cap {lbl}", claimed_sf, SF, "", 0.03)
    add(f"S4.7-03{sfx}", S, f"Anti-tip criterion at cap {lbl}", ">= 1.5", f"overturn {M_ov/1000:.2f} kN m, SF {SF:.2f}", ">= 1.5",
        "PASS" if SF >= I["SF_tip_req"] else "FAIL")
SF_200 = M_rest / (I["n_stations"] * I["cap_unocc_N"] * I["pull_height_m"])
add("S4.7-04", S, "Margin of the 200 N cap against mass uncertainty", "SF 1.6",
    f"SF {SF_200:.2f}; falls to 1.5 at restoring mass {m_tot*I['SF_tip_req']/SF_200:.0f} kg ({(1-I['SF_tip_req']/SF_200)*100:.0f} % less than 220 kg)", ">= 1.5",
    "FLAG" if SF_200 < 1.7 else "PASS",
    "Only 7 % mass margin; the 0.6 m lever is the worst lateral case and 110 kg frame / 60 kg platform are not BOM-verified; anchors not credited.",
    "Keep anchors mandatory (4 x M10) and record them as the primary tip-over measure; or lower unoccupied cap to 150 N (SF 2.2).")
cells_dead = I["deck_w_m"] * I["deck_d_m"] * (I["ply_t_mm"] / 1000 * I["ply_rho"] + I["rubber_t_mm"] / 1000 * I["rubber_rho"])
base_deck = I["deck_w_m"] * I["deck_d_m"] * I["ply_t_mm"] / 1000 * I["ply_rho"] + I["apron_mm"] / 1000 * I["deck_w_m"] * I["ply_t_mm"] / 1000 * I["ply_rho"]
plat_total = cells_dead + base_deck
claim_check("S4.7-05", S, "Platform mass (base deck + apron + top deck + rubber)", I["platform_total_kg_claim"], plat_total, "kg", 0.08,
            note=f"top deck + rubber (carried by the cells) = {cells_dead:.1f} kg; densities ASSUMED")

# ==========================================================================
# NEW CHECK GROUP P : platform load cells
# ==========================================================================
S = "P"
W_user = I["user_kg"] * g
Fdn = I["cable_down_N"]
nC, rated_kg = I["n_cells"], I["cell_rating_kg"]
rated_N = rated_kg * g
dead_N = cells_dead * g
tot_lit = W_user + Fdn
per_lit = tot_lit / nC
add("P-01", S, "120 kg user + 1200 N downward cable component, even over 4 cells (literal case)", "4 x 50 kg adequate",
    f"total {tot_lit:.0f} N = {tot_lit/g:.0f} kg -> {per_lit:.0f} N = {per_lit/g:.1f} kg per cell = {per_lit/rated_N*100:.0f} % of rating", "<= 100 % of 50 kg",
    "PASS" if per_lit <= rated_N else "FAIL", "Even with perfect load sharing and no deck weight the cells are over their rating.",
    "Use 4 x 200 kg (or at least 4 x 100 kg + mechanical overload stops); HX711 resolution is still ~1.5 g at 200 kg.")
per_dead = (tot_lit + dead_N) / nC
add("P-02", S, "Same plus top deck + rubber dead load (floating deck)", "n/a",
    f"+{dead_N:.0f} N ({cells_dead:.0f} kg) -> {per_dead:.0f} N = {per_dead/g:.1f} kg/cell = {per_dead/rated_N*100:.0f} %", "<= 100 %",
    "PASS" if per_dead <= rated_N else "FAIL", "Deck is on the cells, so it counts.")
fac = 1 + I["cop_offset_x_m"] / I["cell_half_span_x_m"] + I["cop_offset_y_m"] / I["cell_half_span_y_m"]
worst_cell = (tot_lit * fac + dead_N) / nC
add("P-03", S, "Worst single cell, CoP offset ASSUMED 0.20 m lateral / 0.15 m fore-aft, cells at +/-0.50 / +/-0.55 m", "n/a",
    f"share factor {fac:.2f}; worst cell {worst_cell:.0f} N = {worst_cell/g:.0f} kg = {worst_cell/rated_N*100:.0f} % of rating "
    f"(safe overload {I['cell_overload_factor']*100:.0f} % ASSUMED)", "<= 100 % (<= 80 % design)",
    "PASS" if worst_cell <= rated_N else "FAIL", "Uses the sum of user weight and the 1200 N reaction acting at the same CoP.")
bw_worst = (W_user * fac + dead_N) / nC
add("P-04", S, "Bodyweight only (no cable), same CoP offset", "n/a",
    f"worst cell {bw_worst:.0f} N = {bw_worst/g:.1f} kg = {bw_worst/rated_N*100:.0f} % of rating", "<= 100 %", "PASS" if bw_worst <= rated_N else "FAIL",
    "A 120 kg user standing slightly off-centre already exceeds 50 kg on one cell.")
dyn = (I["jump_dyn_factor"] * W_user * fac + dead_N) / nC
add("P-05", S, f"Jump / step landing ({I['jump_dyn_factor']:.0f} x BW ASSUMED), worst cell", "jump/step detection feature",
    f"{dyn:.0f} N = {dyn/g:.0f} kg = {dyn/g/(rated_kg*I['cell_overload_factor'])*100:.0f} % of safe overload ({rated_kg*I['cell_overload_factor']:.0f} kg)",
    "<= safe overload", "PASS" if dyn / g <= rated_kg * I["cell_overload_factor"] else "FAIL")
need_kg = worst_cell / g / 0.8
add("P-06", S, "Required cell rating for worst static case at 80 % utilisation", "n/a", f"{need_kg:.0f} kg per cell -> next standard 200 kg", "info", "INFO",
    "With 200 kg cells: occupancy threshold (30 kg) is 15 % of one cell - resolution fine; worst static cell 45 % of rating; dynamic landing within safe overload.")

# ==========================================================================
# NEW CHECK GROUP M : mains power, I2R-corrected
# ==========================================================================
S = "M"
def P_el_station(F_N, v):
    T = F_N / K_F
    p_mech_shaft = F_N * v / ETA
    p_cu = I["P_cu_rated_W"] * (T / T_RATED) ** 2
    return p_mech_shaft + p_cu + I["P_drive_loss_W"], p_cu

pe, pcu = P_el_station(F_ECC, I["v_ecc_claim"])
two = I["n_stations"] * pe + I["P_aux_W"]
rows = []
for pc in (50.0, 90.0, 120.0):
    p_cu = pc * (T_ECC_M / T_RATED) ** 2
    rows.append(f"Pcu_rated {pc:.0f} W -> {(2*(F_ECC*I['v_ecc_claim']/ETA + p_cu + I['P_drive_loss_W'])+I['P_aux_W'])/1000:.2f} kW")
add("M-01", S, "Two stations eccentric 1200 N x 0.6 m/s, motor copper loss included", "1.7 kW (850 W/station)",
    f"per station {F_ECC*I['v_ecc_claim']/ETA:.0f} W shaft + {pcu:.0f} W copper ({(T_ECC_M/T_RATED)**2:.1f}x rated I2R) + {I['P_drive_loss_W']:.0f} W drive = {pe:.0f} W; "
    f"both + aux = {two/1000:.2f} kW; sensitivity: " + "; ".join(rows), f"<= {I['P_peak_limit_W']/1000:.1f} kW peak",
    "FAIL" if two > I["P_peak_limit_W"] else "PASS",
    f"At {T_ECC_M/T_RATED:.1f}x rated torque the copper loss alone is ~{pcu:.0f} W per station, so the constant-efficiency 850 W figure is not valid. Assumption-dependent (Pcu_rated) but all three sensitivity cases are at or above the limit.",
    "Governor: cap dual-station eccentric power, not force x nominal speed (see M-02); or reduce eccentric peak, or accept single-station 1200 N only.")
for lbl, lim, sfx in (("2.0 kW 60-s average", I["P_avg_limit_W"], "a"), ("2.3 kW peak", I["P_peak_limit_W"], "b")):
    per = (lim - I["P_aux_W"]) / I["n_stations"]
    shaft = per - pcu - I["P_drive_loss_W"]
    v_ok = max(shaft, 0) * ETA / F_ECC
    add(f"M-02{sfx}", S, f"Max dual-station eccentric speed at 1200 N for {lbl}", "0.6 m/s",
        f"{v_ok:.2f} m/s ({per:.0f} W per station budget)", ">= 0.6 m/s", "PASS" if v_ok >= I["v_ecc_claim"] else "FAIL",
        "Speed limit the governor must apply to 1200 N on both stations at once.")
F_980 = F_CON
pe980, pcu980 = P_el_station(F_980, I["v_ecc_claim"])
add("M-03", S, "Same at 980 N eccentric x 0.6 m/s (no overload)", "n/a",
    f"per station {pe980:.0f} W (Pcu {pcu980:.0f} W); both + aux = {(2*pe980+I['P_aux_W'])/1000:.2f} kW", f"<= {I['P_peak_limit_W']/1000:.1f} kW",
    "PASS" if 2 * pe980 + I["P_aux_W"] <= I["P_peak_limit_W"] else "FAIL")

# ==========================================================================
# NEW CHECK GROUP BR : braking resistors
# ==========================================================================
S = "BR"
E_res_hi = E_set * ETA                                     # no motor/drive loss credited (conservative)
p_cu_set = I["P_cu_rated_W"] * (T_SET_M / T_RATED) ** 2
t_con = I["set_reps"] * I["set_stroke_m"] / I["set_v_con"]
E_res_lo = E_res_hi - p_cu_set * t_con - I["P_drive_loss_W"] * t_con
P_res_pk = P_con * ETA - p_cu_set - I["P_drive_loss_W"]
add("BR-01", S, "Concentric regen peak into resistor (785 N x 2.0 m/s)", "1.57 kW burst",
    f"{P_con:.0f} W at rope -> {P_res_pk:.0f} W to resistor after belt/copper/drive loss = {P_res_pk/I['P_brake_W']:.1f}x the 500 W rating",
    "burst only (< 2 s)", "INFO", "Burst per rep ~1 s; resistor must be rated for the repeated pulse.")
add("BR-02", S, "Energy to resistor per set (10 reps x 2 m x 785 N)", "15.7 kJ",
    f"{E_set/1000:.1f} kJ at rope; <= {E_res_hi/1000:.1f} kJ at resistor (upper bound), ~{E_res_lo/1000:.1f} kJ with copper+drive loss credited", "info", "INFO",
    "Energy is independent of tempo; the upper bound is used below.")
T_cycle = I["duty_set_s"] + I["duty_rest_s"]
P_avg = E_res_hi / T_cycle
add("BR-03", S, "Average resistor power, 40 s set / 90 s rest", "<= 500 W", f"{P_avg:.0f} W = {P_avg/I['P_brake_W']*100:.0f} % of rating", "<= 50 % of rating",
    "PASS" if P_avg <= 0.5 * I["P_brake_W"] else "FLAG")
mc = I["res_mass_kg"] * I["res_c_J_per_kgK"]
dT_set = E_res_hi / mc
add("BR-04", S, "Adiabatic temperature rise per set (1 kg x 900 J/kgK)", "n/a", f"{dT_set:.1f} K per set; 5 back-to-back sets {5*dT_set:.0f} K", "info", "INFO",
    "Lumped housing only; the winding runs hotter than the case during the 1 s pulses (check the resistor's pulse-overload curve).")
for lbl, Rth, sfx in (("bolted to pod plate", I["res_Rth_heatsink"], "a"), ("free air in pod", I["res_Rth_free"], "b")):
    T_max = I["pod_ambient_C"] + P_avg * Rth + dT_set / 2
    tau = mc * Rth
    add(f"BR-05{sfx}", S, f"Steady-state case temperature, repeated sets, {lbl} (Rth {Rth} K/W ASSUMED)", "n/a",
        f"tau = {tau/60:.0f} min; T_max ~ {I['pod_ambient_C']:.0f} + {P_avg*Rth:.0f} + {dT_set/2:.0f} = {T_max:.0f} C", f"<= {I['res_temp_limit_C']:.0f} C",
        "PASS" if T_max <= I["res_temp_limit_C"] else "FLAG",
        "UHMWPE rope creeps above ~70 C and melts at ~145 C; keep the resistor remote from rope and plastics." if T_max > I["res_temp_limit_C"] else "",
        "Bolt each resistor to the 3 mm steel pod plate (or a finned heatsink), >= 100 mm from rope/belt, with a thermal cut-out on the drive alarm input." if T_max > I["res_temp_limit_C"] else "")
Pon = I["brake_on_V"] ** 2 / I["R_brake_ohm"]
Preg_max = F_CON * v_drv_trip * ETA - I["P_cu_rated_W"] * (T_CON_M / T_RATED) ** 2 - I["P_drive_loss_W"]
add("BR-06", S, "Chopper-on power at brake threshold vs worst regen (980 N at drive overspeed)", "50 ohm adequate",
    f"V^2/R = {I['brake_on_V']:.0f}^2/{I['R_brake_ohm']:.0f} = {Pon:.0f} W (peak {I['brake_on_V']/I['R_brake_ohm']:.1f} A); worst regen ~ {Preg_max:.0f} W = {Preg_max/Pon*100:.0f} % chopper duty",
    "duty < 100 %", "PASS" if Preg_max < Pon else "FAIL", "Brake-on voltage ASSUMED; confirm drive's minimum external resistance.")

# ==========================================================================
# NEW CHECK GROUP DAC : torque command resolution
# ==========================================================================
S = "DAC"
lsb_V = I["dac_span_V"] / 2 ** I["dac_bits"]
lsb_Nm = 2 * I["torque_fs_Nm"] / 2 ** I["dac_bits"]
lsb_N = lsb_Nm * K_F
add("DAC-01", S, "12-bit DAC over +/-10 V = +/-12 Nm: LSB", "n/a",
    f"{lsb_V*1000:.3f} mV = {lsb_Nm*1000:.2f} mNm = {lsb_N:.3f} N rope per LSB (K = {K_F:.1f} N/Nm)", f"<= 0.1 % FS ({0.001*I['FS_force_N']:.1f} N); <= 5 % of 20 N min tension",
    "PASS" if lsb_N <= 0.001 * I["FS_force_N"] and lsb_N <= 0.05 * I["F_min_N"] else "FAIL",
    f"{lsb_N/I['FS_force_N']*100:.3f} % of 1200 N, {lsb_N/I['F_min_N']*100:.1f} % of the 20 N minimum tension.")
fs_N = I["torque_fs_Nm"] * K_F
codes = 2 * F_ECC / K_F / (2 * I["torque_fs_Nm"]) * 2 ** I["dac_bits"]
add("DAC-02", S, "Command range used at 1200 N", "n/a", f"+/-12 Nm = +/-{fs_N:.0f} N; 1200 N uses {F_ECC/fs_N*100:.0f} % -> {codes:.0f} codes = {log2(codes):.1f} bits",
    "info", "INFO")
lsb_adc = lsb_N * 2 ** (I["dac_bits"] - I["drive_adc_bits"])
add("DAC-03", S, f"Drive analog-input resolution ({I['drive_adc_bits']}-bit ASSUMED)", "n/a",
    f"{lsb_adc:.2f} N/LSB at {I['drive_adc_bits']} bits ({lsb_N*2**(I['dac_bits']-10):.2f} N/LSB if the drive is only 10-bit)", "<= 5 % of 20 N", "PASS" if lsb_adc <= 0.05 * I["F_min_N"] else "FLAG",
    "Quantisation is not the limit; offset/INL below is.")
Nm_per_V = I["torque_fs_Nm"] / (I["dac_span_V"] / 2)
e_inl = I["dac_inl_lsb"] * lsb_N
e_off = (I["opamp_offset_mV"] + I["drive_offset_mV"]) / 1000 * Nm_per_V * K_F
e_q = 0.5 * lsb_N
e_tot = e_inl + e_off + e_q
add("DAC-04", S, "Open-loop command error budget (INL 2 LSB + offsets 5+10 mV + 1/2 LSB, all ASSUMED)", "+/-2 % FS after calibration",
    f"INL {e_inl:.2f} + offset {e_off:.2f} + quant {e_q:.2f} = {e_tot:.1f} N = {e_tot/I['FS_force_N']*100:.2f} % FS; {e_tot/I['F_min_N']*100:.0f} % of 20 N",
    f"<= {I['force_accuracy_pct_FS']} % FS ({I['force_accuracy_pct_FS']/100*I['FS_force_N']:.0f} N); <= 10 % of 20 N min tension",
    "FLAG" if e_tot > 0.1 * I["F_min_N"] else "PASS",
    "Fine for 2 % FS, but at the 20 N slack-avoidance floor the open-loop zero error is a large fraction; motor cogging is not included.",
    "Calibrate zero (drive offset trim) at power-up with the rope slack and let the load-cell loop correct above ~50 N.")
step = I["ramp_user_Nps"] / I["ctrl_loop_hz"]
add("DAC-05", S, "Ramp-limited command step per 1 ms loop (3 kN/s)", "n/a", f"{step:.1f} N/step = {step/lsb_N:.1f} LSB", "> 1 LSB", "PASS" if step > lsb_N else "FLAG")

# ==========================================================================
# NEW CHECK GROUP REL : release detection
# ==========================================================================
S = "REL"
a_fast = I["v_fast_ecc"] / I["t_fast_ecc_s"]
marg = I["a_release_thr"] / a_fast
add("REL-01", S, "Normal fast eccentric: 1.5 m/s reached in 0.3 s vs 15 m/s^2 threshold", "15 m/s^2",
    f"{a_fast:.1f} m/s^2; false-trip margin {marg:.1f}x", ">= 2x", "PASS" if marg >= 2 else "FLAG")
rho = I["al_rho"]
D_pul = (D_P2 - 0.8) / 1000
w_pul = (I["belt_width_mm"] + 7.5) / 1000
J_pul = 0.5 * rho * pi / 4 * D_pul ** 2 * w_pul * (D_pul / 2) ** 2 * I["pulley_lightening"]
m_pul = rho * pi / 4 * D_pul ** 2 * w_pul * I["pulley_lightening"]
Dr, Lr = I["spool_root_mm"] / 1000, I["spool_len_mm"] / 1000
J_sp = 0.5 * rho * pi / 4 * Dr ** 2 * Lr * (Dr / 2) ** 2 + 2 * 0.5 * rho * pi / 4 * (I["spool_flange_dia_mm"] / 1000) ** 2 * (I["spool_flange_t_mm"] / 1000) * (I["spool_flange_dia_mm"] / 2000) ** 2
J_rot_ref = I["J_rotor"] * N ** 2
J_tot = J_pul + J_sp + J_rot_ref
m_eq = J_tot / R_SP ** 2
add("REL-02", S, "Reflected inertia at the rope (spool + 110T pulley + rotor x 25)", "not stated (v1 check assumed J 7e-3 at 6:1)",
    f"110T pulley {J_pul*1e3:.1f}e-3 ({m_pul:.1f} kg, {I['pulley_lightening']*100:.0f} % of solid ASSUMED) + spool {J_sp*1e3:.2f}e-3 + rotor {J_rot_ref*1e3:.2f}e-3 = "
    f"{J_tot*1e3:.1f}e-3 kg m^2 -> equivalent rope mass {m_eq:.1f} kg", "info", "INFO",
    "The 280 mm 110T pulley dominates (>80 %). Pulley mass is the single biggest unknown in REL-03/04/06/07; bench-measure it.")
Fin = m_eq * a_fast
band = lambda F_: I["plaus_pct"] / 100 * F_ + I["plaus_N"]
F_fail = (Fin - I["plaus_N"]) / (I["plaus_pct"] / 100)
add("REL-03", S, "Inertia force at the fast eccentric accel vs plausibility band +/-(10 % + 30 N)", "no inertia term in plausibility check",
    f"m_eq x a = {m_eq:.1f} x {a_fast:.1f} = {Fin:.0f} N; band {band(300):.0f} N at 300 N, {band(F_SET):.0f} N at 785 N; exceeds band for set force < {F_fail:.0f} N, lasts "
    f"{I['t_fast_ecc_s']*1000:.0f} ms (> 50 ms trip time)", "inertia < band", "FLAG" if Fin > band(F_SET) * 0.8 else "PASS",
    f"Rope tension (load cell) differs from commanded force by m_eq x a during any fast stroke; plausibility fault would false-trip at light/medium loads. Same term makes the 'digital weight' feel heavier by {Fin/F_SET*100:.0f} % of 785 N.",
    "Add m_eq x a_meas feed-forward to the plausibility expected value (and to the force command), or shed inertia (aluminium pulley with pockets, or lighter ratio at higher belt pitch).")
dF_thr = I["a_release_thr"] * m_eq
add("REL-04", S, "Tension shortfall that produces 15 m/s^2 reel-in acceleration (accel path sensitivity)", "n/a",
    f"dF = 15 x {m_eq:.1f} = {dF_thr:.0f} N: = {dF_thr/F_SET*100:.0f} % of 785 N, {dF_thr/F_ECC*100:.0f} % of 1200 N; blind below {dF_thr:.0f} N set force "
    f"(release at 300 N gives {300/m_eq:.1f} m/s^2)", "accel path should not be more sensitive than load-cell path (50 %)",
    "FLAG" if dF_thr / F_SET < I["cell_drop_frac"] else "PASS",
    f"At high set forces the accel path trips on a {dF_thr/F_SET*100:.0f} % (785 N) / {dF_thr/F_ECC*100:.0f} % (1200 N) tension dip - a normal rep turnaround from a strong user can do that - and is blind at low forces.",
    "Scale the accel threshold with force (a_thr = max(15, 0.5*F_cmd/m_eq)) or require accel AND load-cell dip; keep the load-cell path as the primary 5 ms detector.")
q = 2 * pi * R_SP / 2 ** I["enc_bits"]
dt = 1 / I["ctrl_loop_hz"]
a_q = 2 * q / dt ** 2
w_need = sqrt(2 * q / (0.1 * I["a_release_thr"]))
add("REL-05", S, "AS5047P quantisation noise on spool accel (14-bit, 1 kHz second difference)", "15 m/s^2 from spool encoder",
    f"LSB = {q*1e6:.1f} um of rope; worst-case error 2q/dt^2 = {a_q:.1f} m/s^2 = {a_q/I['a_release_thr']*100:.0f} % of threshold; "
    f"error <= 10 % of threshold needs a window >= {w_need*1000:.1f} ms (3-point span {2*w_need*1000:.1f} ms)", "noise <= 10 % of threshold, latency <= 5 ms",
    "FAIL" if a_q > 0.1 * I["a_release_thr"] else "PASS",
    "A single LSB flip at 1 kHz exceeds the trip level; a window long enough to be quiet is slower than the 5 ms SR-16 budget.",
    "Take accel from motor ABZ edge-capture or a Kalman velocity estimate with >= 4.5 ms window and treat it as a secondary (~10 ms) detector; the 5 ms path is the load-cell drop only.")
slew_need = (F_ECC - I["F_release_N"]) / (I["release_budget_ms"] / 1000)
t_ramp = (F_ECC - I["F_release_N"]) / I["fault_ramp_Nps"]
add("REL-06", S, "SR-11 fault ramp-down (30 kN/s) vs SR-16 (< 30 N within 5 ms from 1200 N)", "both stated",
    f"required slew {slew_need/1000:.0f} kN/s; at 30 kN/s the fall takes {t_ramp*1000:.0f} ms", "<= 5 ms", "FAIL",
    "Two requirements contradict each other.",
    "Release/snap/slack path = immediate step to <= 30 N (not a ramp); keep 30 kN/s only for non-release faults (heartbeat loss, plausibility).")
t_det = (I["t_cell_ms"] + I["t_loop_ms"]) / 1000
v_ramp = (F_ECC * t_det + 0.5 * (F_ECC - I["F_release_N"]) * t_ramp) / m_eq
t_fall = (I["t_dac_ms"] + I["t_drive_ms"]) / 1000
v_step = F_ECC * (t_det + t_fall / 2) / m_eq
add("REL-07", S, "Rope speed at end of release response from 1200 N (no load on the rope)", f"<= {I['v_release_max']} m/s",
    f"step command: {v_step:.2f} m/s; 30 kN/s ramp: {v_ramp:.2f} m/s (m_eq {m_eq:.1f} kg, detection {t_det*1000:.2f} ms)", f"<= {I['v_release_max']} m/s",
    "PASS" if v_ramp <= I["v_release_max"] else "FLAG",
    "Ramp case exceeds SR-10's release-retract cap; step case is fine. Depends on m_eq (REL-02).")
t_total = (I["t_cell_ms"] + I["t_loop_ms"] + I["t_dac_ms"] + I["t_drive_ms"])
add("REL-08", S, "SR-16 5 ms budget (cell 3 samples @4 kHz + 1 kHz loop + DAC + drive analog filter/current loop, ASSUMED)", "< 5 ms",
    f"{I['t_cell_ms']} + {I['t_loop_ms']} + {I['t_dac_ms']} + {I['t_drive_ms']} = {t_total:.2f} ms ({t_total/I['release_budget_ms']*100:.0f} % of budget)", "<= 70 % of budget",
    "PASS" if t_total <= 0.7 * I["release_budget_ms"] else "FLAG",
    "Drive analog-input filter and current-loop response are the unknowns; many drives filter analog torque input at 1-5 ms.",
    "Bench-measure torque fall time from the chosen drive; drive the release path from a hardware comparator on the load-cell amp straight to the drive's torque-limit/TLIM input if > 2 ms.")

# ==========================================================================
# Output
# ==========================================================================
counts = {k: sum(1 for r in ROWS if r[6] == k) for k in ("PASS", "FAIL", "FLAG", "INFO")}
print("\nSUMMARY", counts)
out = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "reviews", "iter2-calc-check.md"))
os.makedirs(os.path.dirname(out), exist_ok=True)


def esc(s):
    return str(s).replace("|", "/").replace("\n", " ")


with open(out, "w") as fh:
    fh.write("# FORGE-1 ARCHITECTURE v2 - independent calculation check (iter 2)\n\n")
    fh.write("Generated by `architecture/calcs.py` (stdlib only; all inputs in the `INPUTS` dict at its top). "
             "Status: PASS = reproduces/meets; FAIL = wrong number or criterion violated; FLAG = marginal / assumption-dependent; INFO = context.\n\n")
    fh.write(f"Totals: PASS {counts['PASS']}, FAIL {counts['FAIL']}, FLAG {counts['FLAG']}, INFO {counts['INFO']}\n\n")
    fh.write("## FAIL / FLAG findings with suggested fix\n\n")
    fh.write("| ID | Status | Check | Numbers | Suggested fix |\n|---|---|---|---|---|\n")
    for r in ROWS:
        if r[6] in ("FAIL", "FLAG"):
            fh.write(f"| {r[0]} | {r[6]} | {esc(r[2])} | claim {esc(r[3])}; calc {esc(r[4])}. {esc(r[7])} | {esc(r[8]) or '-'} |\n")
    fh.write("\n## All checks\n\n")
    fh.write("| ID | Sec | Check | Architecture claim | Recomputed | Criterion | Status | Notes |\n")
    fh.write("|---|---|---|---|---|---|---|---|\n")
    for r in ROWS:
        fh.write("| " + " | ".join(esc(x) for x in r[:8]) + " |\n")
    fh.write("\nAssumptions not in the architecture are tagged ASSUMED in the `INPUTS` dict (rope bend retention, motor copper loss, drive loss, "
             "aux load, pulley/rotor inertia, cell overload and CoP offsets, resistor Rth/ambient, DAC/drive offsets, latency items, upright Fy, pin Fy).\n")
print("wrote", out)
