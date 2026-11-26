#!/usr/bin/env python3
"""FORGE-1 CAD interference check.

Imports build_model (which builds all parts and fills build_model.parts as
(name, group, material, workplane)), computes pairwise intersection volumes with a
bounding-box prefilter, and writes ../reviews/iter3-cad-interference.md.
Pairs above THRESH_MM3 are classified INTENDED (touch/nest by design, with reason) or
CONFLICT (unexplained overlap) by the RULES table below (first match wins; a pair that
matches no rule is a CONFLICT).  Run from this directory:  python3 check_interference.py
Options:  --dump   print raw pair list only (no classification, no report)
"""
import fnmatch
import os
import sys
import time

import cadquery as cq

import build_model as bm  # builds + exports once; populates bm.parts

THRESH_MM3 = 1.0
BB_TOL = 0.01

# (pattern_a, pattern_b, reason).  Patterns are fnmatch on part names; order-insensitive.
RULES = [
    # ---- INTENDED: parts that touch / nest / pass through each other by design (holes, bores, grooves not modelled)
    ("spool_?", "spool_shaft_?", "I", "shaft passes through spool (bore not modelled; shaft is keyed/clamped to spool hub)"),
    ("jaw_coupling_?", "spool_shaft_?", "I", "shaft end sits in the jaw-coupling hub (bore not modelled)"),
    ("spool_encoder_?", "spool_shaft_?", "I", "AS5047P magnet/encoder sits on the shaft end"),
    ("pod_cheek_*_?", "spool_shaft_?", "I", "shaft passes through cheek plate (bearing bore/hole not modelled)"),
    ("rope_?", "spool_?", "I", "rope seated in spool groove / anchor point (groove not cut; <= 2.5 mm radial overlap of rope with spool OD)"),
    ("rope_?", "head_sheave_*", "I", "rope seated in sheave groove (groove bottom is cut at the rope centreline rather than rope bottom, 168 mm3 = half the rope in the groove)"),
    ("rope_?", "carriage_guide_sheave_?", "I", "rope seated in guide-sheave groove (same modelling note as head sheaves)"),
    ("rope_?", "carriage_swivel_?", "I", "rope passes through the exit swivel (rope through swivel)"),
    ("rope_?", "bumper_ball_?", "I", "rope passes through the stopper/bumper ball (ball is crimped/knotted on the rope)"),
    ("pop_pin_?", "carriage_sleeve_?", "I", "pop pin passes through the sleeve front wall (pin boss/hole not modelled)"),
    ("carriage_arm_?", "carriage_swivel_?", "I", "swivel is mounted on the arm tab (pivot bracket not modelled; swivel body overlaps the 6 mm arm plate)"),
    ("pullup_bar", "pullup_tab_?", "I", "bar passes through / is welded to its mounting tab (hole not modelled)"),
    ("electronics_enclosure", "enclosure_rail_*", "I", "enclosure bolts onto the mounting rails; its front face is at Y = OUTER_D, i.e. 5 mm (rail thickness) into the rail plane - nudge enclosure +5 mm in Y"),

    # ---- CONFLICT: real geometric problems
    ("bearing_ucf205_*", "spool_?", "C", "UCF205 flange bearing (20 mm thick, centred 14 mm off the cheek face toward the spool) occupies the 6 mm cheek-to-spool-flange gap: the bearing body penetrates the spool flange by 14 mm. Move each bearing to the outboard face of its cheek (or widen the cheek-to-flange gap to >= 26 mm)"),
    ("column_foot_?", "base_side_rail_?", "C", "column foot plate starts at the upright centreline (UX -/+ TUBE_X/2, wrong sign for R) so it lies inside the base side rail (rail Z 0-50.8, foot Z 0-10). Foot must start at the rail OUTER face (UX + 38.1) or be the bolt-on rail-extension bracket the architecture describes"),
    ("column_foot_?", "pod_base_?", "C", "column foot plate (Y up to uy+60 = 1242) overlaps the pod base plate (Y from 1226, Z 0-6) by 16 mm in Y; one floor plate must be re-trimmed or the two merged"),
    ("column_foot_?", "pod_tie_plate_?", "C", "column foot plate overlaps the pod tie plate (Y 1220-1226, Z 0-50.8); same floor-bracket zone as above"),
    ("pod_cover_?", "spool_encoder_?", "C", "encoder (X +4..+14 beyond outer cheek) pierces the 2 mm pod-cover end wall at +6..+8; cover must extend to cover the shaft end + encoder (about +34 mm beyond the cheek) or the encoder must be inside it"),
    ("pod_cover_?", "spool_shaft_?", "C", "25 mm shaft extends 30 mm beyond the outer cheek and pierces the pod-cover end wall at +8 mm; same cover-length fix as the encoder"),
    ("pop_pin_?", "cable_column_?", "C", "pop pin Z (carriage bottom + 120) is not on the 50.8 mm column hole pitch (Z 350 + 50.8 k): pin tip lands on solid column wall (R: 16.8 mm off a hole, L: 6.4 mm off, pin 16 in 17.5 hole). Snap pin Z (or carriage Z) to the hole pattern"),
]
_KIND = {"I": "INTENDED", "C": "CONFLICT"}
RULES = [(a, b, why, _KIND[k]) for a, b, k, why in RULES]


def solid_of(shp):
    vals = shp.vals() if hasattr(shp, "vals") else [shp]
    if len(vals) == 1:
        return vals[0]
    return cq.Compound.makeCompound(vals)


def classify(a, b):
    for pa, pb, why, kind in RULES:
        if (fnmatch.fnmatch(a, pa) and fnmatch.fnmatch(b, pb)) or (fnmatch.fnmatch(a, pb) and fnmatch.fnmatch(b, pa)):
            return kind, why
    return "CONFLICT", "no design reason for these parts to occupy the same volume"


def main():
    t0 = time.time()
    items = []
    for name, group, mat, shp in bm.parts:
        s = solid_of(shp)
        items.append((name, group, s, s.BoundingBox()))
    n = len(items)
    hits = []
    tested = 0
    for i in range(n):
        ni, gi, si, bi = items[i]
        for j in range(i + 1, n):
            nj, gj, sj, bj = items[j]
            if (bi.xmax < bj.xmin - BB_TOL or bj.xmax < bi.xmin - BB_TOL or bi.ymax < bj.ymin - BB_TOL or bj.ymax < bi.ymin - BB_TOL
                    or bi.zmax < bj.zmin - BB_TOL or bj.zmax < bi.zmin - BB_TOL):
                continue
            tested += 1
            try:
                v = si.intersect(sj).Volume()
            except Exception as e:  # boolean failure: report loudly
                hits.append((ni, nj, float("nan"), f"boolean failed: {e}"))
                continue
            if v > THRESH_MM3:
                hits.append((ni, nj, v, ""))
    hits.sort(key=lambda h: -h[2] if h[2] == h[2] else 0)
    print(f"{n} parts, {n*(n-1)//2} pairs, {tested} passed bbox prefilter, {len(hits)} with V > {THRESH_MM3} mm3 ({time.time()-t0:.0f} s)")
    if "--dump" in sys.argv:
        for a, b, v, e in hits:
            print(f"{v:12.1f}  {a}  x  {b} {e}")
        return
    rows = []
    for a, b, v, e in hits:
        kind, why = classify(a, b)
        if e:
            kind, why = "CONFLICT", e
        rows.append((kind, a, b, v, why))
        print(f"{kind:9} {v:12.1f} mm3  {a} x {b}  -- {why}")
    nc = sum(1 for r in rows if r[0] == "CONFLICT")
    out = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "reviews", "iter3-cad-interference.md"))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w") as fh:
        fh.write("# FORGE-1 v3 CAD interference check (iter 3)\n\n")
        fh.write("Generated by `cad/check_interference.py` (CadQuery boolean `intersect` on every pair of parts in `build_model.parts` "
                 f"whose bounding boxes overlap; reported if intersection volume > {THRESH_MM3:g} mm^3).\n\n")
        fh.write(f"{n} parts, {tested} pairs passed the bounding-box prefilter, **{len(rows)} pairs reported: "
                 f"{len(rows)-nc} INTENDED, {nc} CONFLICT**.\n\n")
        for kind in ("CONFLICT", "INTENDED"):
            sel = [r for r in rows if r[0] == kind]
            fh.write(f"## {kind} ({len(sel)})\n\n| Part A | Part B | Intersection mm^3 | Reason |\n|---|---|---:|---|\n")
            for _, a, b, v, why in sel:
                fh.write(f"| {a} | {b} | {v:.1f} | {why} |\n")
            fh.write("\n")
    print("wrote", out)


if __name__ == "__main__":
    main()
