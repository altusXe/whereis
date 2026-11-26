#!/usr/bin/env python3
"""FORGE-1 smart home gym — parametric CadQuery model.

Builds the full assembly from params.py and writes:
  out/forge1_assembly.step      full coloured assembly (open in FreeCAD / Fusion / Onshape)
  out/stl/<part>.stl            one STL per part (3D-print / CAM reference)
  out/parts.json                part list: name, group, material, qty-instance, mass, bbox -> BOM input
  out/cutlist.csv               steel tube / plate cut list (BUILD variant of the frame)
Run:  python3 build_model.py   (then python3 render.py for PNG views)
"""
import csv
import json
import math
import os

import cadquery as cq

import params as P

OUT = os.path.join(os.path.dirname(__file__), "out")
os.makedirs(os.path.join(OUT, "stl"), exist_ok=True)

DENS = {"steel": P.STEEL_DENSITY, "aluminium": P.ALU_DENSITY, "nylon": P.NYLON_DENSITY,
        "plywood": P.PLY_DENSITY, "rubber": P.RUBBER_DENSITY, "uhmwpe": 0.97e-6,
        "electronics": 0.4e-6, "motor": 2.6e-6, "polymer": 1.2e-6}
COLORS = {"frame": (0.15, 0.15, 0.17), "platform": (0.35, 0.25, 0.15), "rubber": (0.08, 0.08, 0.08),
          "cable": (0.85, 0.85, 0.80), "carriage": (0.80, 0.30, 0.05), "pod": (0.55, 0.57, 0.60),
          "motor": (0.10, 0.12, 0.35), "spool": (0.75, 0.75, 0.78), "sheave": (0.90, 0.90, 0.90),
          "electronics": (0.20, 0.45, 0.25), "safety": (0.85, 0.10, 0.10), "accessory": (0.95, 0.75, 0.10)}

parts = []      # (name, group, material, shape)


def add(name, group, material, shape):
    parts.append((name, group, material, shape))
    return shape


def box(x0, x1, y0, y1, z0, z1):
    x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0).translate(
        ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))


def cyl(axis, c, d, length, inner=0.0):
    """Cylinder (optionally a tube) centred at c along axis 'x'|'y'|'z'."""
    plane = {"x": "YZ", "y": "XZ", "z": "XY"}[axis]
    wp = cq.Workplane(plane).circle(d / 2)
    if inner:
        wp = wp.circle(inner / 2)
    s = wp.extrude(length / 2, both=True)
    return s.translate(c)


def rect_tube(x0, x1, y0, y1, z0, z1, t=P.TUBE_T):
    outer = box(x0, x1, y0, y1, z0, z1)
    lx, ly, lz = x1 - x0, y1 - y0, z1 - z0
    longest = max(lx, ly, lz)
    if longest == lz:
        inner = box(x0 + t, x1 - t, y0 + t, y1 - t, z0 - 1, z1 + 1)
    elif longest == ly:
        inner = box(x0 + t, x1 - t, y0 - 1, y1 + 1, z0 + t, z1 - t)
    else:
        inner = box(x0 - 1, x1 + 1, y0 + t, y1 - t, z0 + t, z1 - t)
    return outer.cut(inner)


# ============================================================ FRAME
def upright(xc, yc):
    x0, x1 = xc - P.TUBE_X / 2, xc + P.TUBE_X / 2
    y0, y1 = yc - P.TUBE_Y / 2, yc + P.TUBE_Y / 2
    s = rect_tube(x0, x1, y0, y1, P.UPRIGHT_Z0, P.FRAME_H)
    # holes through the 2" front/back faces (drilled along Y)
    zs = []
    z = P.HOLE_Z0
    while z <= P.HOLE_Z1:
        zs.append(z)
        z += P.HOLE_PITCH
    holes = None
    for z in zs:
        h = cyl("y", (xc, yc, z), P.HOLE_D, P.TUBE_Y + 10)
        holes = h if holes is None else holes.union(h)
    return s.cut(holes), len(zs)


hole_count = 0
for side, sx in (("L", -1), ("R", 1)):
    for pos, yc in (("front", P.UY_FRONT), ("rear", P.UY_REAR)):
        u, n = upright(sx * P.UX, yc)
        hole_count += 2 * n
        add(f"upright_{pos}_{side}", "frame", "steel", u)

# base side rails (lie flat, run fore-aft under the uprights; rear ends extended to carry pods)
for side, sx in (("L", -1), ("R", 1)):
    xc = sx * P.UX
    add(f"base_side_rail_{side}", "frame", "steel",
        rect_tube(xc - P.RAIL_W / 2, xc + P.RAIL_W / 2, 0, P.OUTER_D, 0, P.RAIL_H))

# rear base cross rail
add("base_rear_cross", "frame", "steel",
    rect_tube(-P.UX + P.RAIL_W / 2, P.UX - P.RAIL_W / 2, P.OUTER_D - P.RAIL_W, P.OUTER_D, 0, P.RAIL_H))

# top cross members (front & rear) and top side rails
zt0, zt1 = P.FRAME_H - P.TUBE_Y, P.FRAME_H
add("top_cross_front", "frame", "steel",
    rect_tube(-P.UX + P.TUBE_X / 2, P.UX - P.TUBE_X / 2, P.UY_FRONT - 25.4, P.UY_FRONT + 25.4, zt0, zt1))
add("top_cross_rear", "frame", "steel",
    rect_tube(-P.UX + P.TUBE_X / 2, P.UX - P.TUBE_X / 2, P.UY_REAR - 25.4, P.UY_REAR + 25.4, zt0, zt1))
for side, sx in (("L", -1), ("R", 1)):
    xc = sx * P.UX
    add(f"top_side_rail_{side}", "frame", "steel",
        rect_tube(xc - P.TUBE_X / 2, xc + P.TUBE_X / 2, P.TUBE_Y, P.OUTER_D - P.TUBE_Y, zt0, zt1))

# pull-up bar (DOM 1.25" x 0.25") with 3 mounting tabs
add("pullup_bar", "frame", "steel",
    cyl("x", (0, P.PULLUP_Y, P.PULLUP_Z), P.PULLUP_OD, P.OUTER_W, inner=P.PULLUP_ID))
for i, x in enumerate((-P.UX, 0.0, P.UX)):
    add(f"pullup_tab_{i}", "frame", "steel",
        box(x - 4, x + 4, P.PULLUP_Y - 20, 0, P.PULLUP_Z - 20, P.FRAME_H))

# J-cups (front uprights, front face) and strap safeties
for side, sx in (("L", -1), ("R", 1)):
    xc = sx * P.UX
    z = 1350.0
    j = box(xc - 30, xc + 30, -70, 0, z - 60, z + 60).cut(box(xc - 31, xc + 31, -55, -10, z - 20, z + 61))
    add(f"j_cup_{side}", "frame", "steel", j)
    xi = xc - sx * (P.TUBE_X / 2 + 4)   # on inner face
    add(f"safety_strap_{side}", "accessory", "polymer",
        box(xi - 3, xi + 3, P.TUBE_Y, P.OUTER_D - P.TUBE_Y, 760, 810))

# ============================================================ PLATFORM (v3: one instrumented deck, rack interior + apron)
xi_rail = P.UX - P.RAIL_W / 2
y_in1 = P.OUTER_D - P.RAIL_W
add("platform_base_deck", "platform", "plywood", box(-xi_rail, xi_rail, -P.APRON_L, y_in1, 0, P.DECK_T))
add("platform_base_apron_wings", "platform", "plywood",
    box(-P.OUTER_W / 2, P.OUTER_W / 2, -P.APRON_L, -2, 0, P.DECK_T).cut(box(-xi_rail, xi_rail, -P.APRON_L - 1, 0, -1, P.DECK_T + 1)))
z_cell = P.DECK_T + 12.0
add("platform_top_deck", "platform", "plywood", box(-xi_rail + 5, xi_rail - 5, -P.APRON_L + 5, y_in1 - 5, z_cell, z_cell + P.DECK_T))
add("platform_rubber", "rubber", "rubber",
    box(-xi_rail + 5, xi_rail - 5, -P.APRON_L + 5, y_in1 - 5, z_cell + P.DECK_T, z_cell + P.DECK_T + P.RUBBER_T))
for i, (x, y) in enumerate([(-420, -350), (420, -350), (-420, 400), (420, 400), (-420, 1000), (420, 1000)]):
    add(f"platform_loadcell_{i}", "electronics", "steel", box(x - 40, x + 40, y - 15, y + 15, P.DECK_T, z_cell))

# ============================================================ CABLE STATIONS + PODS (v3)
rope_lengths = {}


def sheave(c):
    s = cyl("x", c, P.SHEAVE_OD, P.SHEAVE_W)
    groove = cq.Workplane("YZ").circle(P.SHEAVE_OD / 2 + 1).circle(P.SHEAVE_PD / 2).extrude(P.ROPE_D / 2, both=True).translate(c)
    return s.cut(groove).cut(cyl("x", c, 17, P.SHEAVE_W + 2))


def rope_seg(p0, p1):
    v = [p1[i] - p0[i] for i in range(3)]
    L = math.sqrt(sum(a * a for a in v))
    s = cq.Solid.makeCylinder(P.ROPE_D / 2, L, cq.Vector(*p0), cq.Vector(*[a / L for a in v]))
    return cq.Workplane("XY").add(s), L


def frustum_duct(xc, y, z0, z1, w0, w1, depth, t=1.5):
    outer = (cq.Workplane("XY").workplane(offset=z0).center(xc, y).rect(w0, depth)
             .workplane(offset=z1 - z0).rect(w1, depth).loft())
    inner = (cq.Workplane("XY").workplane(offset=z0 - 1).center(xc, y).rect(w0 - 2 * t, depth - 2 * t)
             .workplane(offset=z1 - z0 + 2).rect(w1 - 2 * t, depth - 2 * t).loft())
    return outer.cut(inner)


for side, sx in (("L", -1), ("R", 1)):
    xs = sx * P.STRAND_X
    r_pd = P.SHEAVE_PD / 2
    ux, uy = sx * P.UX, P.UY_REAR
    xcol = sx * P.COL_XC

    # --- cable column (2x3 11 ga, 40 mm outboard), holes on front/back 2" faces
    col = rect_tube(xcol - P.TUBE_X / 2, xcol + P.TUBE_X / 2, uy - P.TUBE_Y / 2, uy + P.TUBE_Y / 2, P.COL_Z0, P.FRAME_H)
    holes = None
    z = 350.0
    while z <= 1950.0:
        h = cyl("y", (xcol, uy, z), P.HOLE_D, P.TUBE_Y + 10)
        holes = h if holes is None else holes.union(h)
        z += P.HOLE_PITCH
    add(f"cable_column_{side}", "frame", "steel", col.cut(holes))
    add(f"column_foot_{side}", "frame", "steel",
        box(ux - P.TUBE_X / 2, xcol + sx * (P.TUBE_X / 2 + 30), uy - 60, uy + 60, 0, P.COL_Z0))
    # --- head: top plate over upright+column, two cheeks in the gap, two sheaves, load-cell pivot
    add(f"head_top_plate_{side}", "frame", "steel",
        box(ux - P.TUBE_X / 2, xcol + sx * P.TUBE_X / 2, uy - 60, P.HEAD_S1_Y + 60, P.FRAME_H, P.FRAME_H + 8))
    for k, xc_ in (("in", sx * (P.OUTER_W / 2 + 3)), ("out", sx * (P.COL_X0 - 3))):
        add(f"head_cheek_{k}_{side}", "frame", "steel",
            box(xc_ - 3, xc_ + 3, uy - 60, P.HEAD_S1_Y + 60,
                P.HEAD_Z - 60, P.FRAME_H))
    add(f"head_sheave_rear_{side}", "sheave", "nylon", sheave((xs, P.HEAD_S1_Y, P.HEAD_Z)))
    add(f"head_sheave_front_{side}", "sheave", "nylon", sheave((xs, P.HEAD_S2_Y, P.HEAD_Z)))
    add(f"rope_loadcell_{side}", "electronics", "steel",
        box(xs - 12, xs + 12, P.HEAD_S2_Y - 20, P.HEAD_S2_Y + 20, P.HEAD_Z + 55, P.FRAME_H - 2))

    # --- carriage: C-sleeve around column (slot on gap side), arm + guide sheave in gap, swivel forward
    zc = P.CARRIAGE_Z[side]
    o = P.CARRIAGE_PAD + P.CARRIAGE_WALL
    sl = box(xcol - P.TUBE_X / 2 - o, xcol + P.TUBE_X / 2 + o, uy - P.TUBE_Y / 2 - o, uy + P.TUBE_Y / 2 + o, zc, zc + P.CARRIAGE_H)
    sl = sl.cut(box(xcol - P.TUBE_X / 2 - P.CARRIAGE_PAD, xcol + P.TUBE_X / 2 + P.CARRIAGE_PAD,
                    uy - P.TUBE_Y / 2 - P.CARRIAGE_PAD, uy + P.TUBE_Y / 2 + P.CARRIAGE_PAD, zc - 1, zc + P.CARRIAGE_H + 1))
    sl = sl.cut(box(xcol - sx * (P.TUBE_X / 2 + o + 1), xcol - sx * (P.TUBE_X / 2 - 1), uy - 32, uy + 32, zc - 1, zc + P.CARRIAGE_H + 1))
    add(f"carriage_sleeve_{side}", "carriage", "steel", sl)
    pads = box(xcol - P.TUBE_X / 2 - P.CARRIAGE_PAD, xcol + P.TUBE_X / 2 + P.CARRIAGE_PAD, uy - P.TUBE_Y / 2 - P.CARRIAGE_PAD,
               uy + P.TUBE_Y / 2 + P.CARRIAGE_PAD, zc + 15, zc + 55).cut(
        box(xcol - P.TUBE_X / 2, xcol + P.TUBE_X / 2, uy - P.TUBE_Y / 2, uy + P.TUBE_Y / 2, zc, zc + 80)).cut(
        box(xcol - sx * (P.TUBE_X / 2 + o + 1), xcol - sx * (P.TUBE_X / 2 - 1), uy - 32, uy + 32, zc, zc + 80))
    add(f"carriage_pads_{side}", "accessory", "uhmwpe", pads)
    gy = uy - 25.0 - r_pd                 # guide sheave: descending strand on its rear tangent
    gz = zc + P.CARRIAGE_H - 60
    xa = sx * (P.COL_X0 - 9)              # arm plate just inside the gap, in front of the column
    add(f"carriage_arm_{side}", "carriage", "steel",
        box(xa - sx * 0, xa + sx * 6, gy - 120, uy - P.TUBE_Y / 2 - o, gz - 90, gz + 50))
    add(f"carriage_guide_sheave_{side}", "sheave", "nylon", sheave((xs, gy, gz)))
    exit_z = gz - r_pd
    sw_y = gy - 95
    add(f"carriage_swivel_{side}", "sheave", "aluminium", cyl("z", (xs, sw_y, exit_z), 60, 40))
    add(f"pop_pin_{side}", "safety", "steel", cyl("y", (xcol, uy - P.TUBE_Y / 2 - o - 25, zc + 120), 16, 70))
    hy = sw_y - 260
    add(f"handle_{side}", "accessory", "steel",
        cyl("x", (xs, hy - 40, exit_z), 32, 140).union(box(xs - 75, xs - 65, hy - 40, hy, exit_z - 5, exit_z + 5))
        .union(box(xs + 65, xs + 75, hy - 40, hy, exit_z - 5, exit_z + 5)))
    add(f"bumper_ball_{side}", "safety", "rubber", cyl("y", (xs, sw_y - 50, exit_z), 60, 40))

    # --- rope centreline
    y_desc = P.HEAD_S2_Y - r_pd
    pts = [((xs, P.RISE_Y, P.SPOOL_Z), (xs, P.RISE_Y, P.HEAD_Z)),
           ((xs, P.HEAD_S1_Y, P.HEAD_Z + r_pd), (xs, P.HEAD_S2_Y, P.HEAD_Z + r_pd)),
           ((xs, y_desc, P.HEAD_Z), (xs, y_desc, gz)),
           ((xs, gy, exit_z), (xs, hy, exit_z))]
    rope, total = None, 0.0
    for a, b in pts:
        s_, L = rope_seg(a, b)
        total += L
        rope = s_ if rope is None else rope.union(s_)
    rope_lengths[side] = total + 3 * (math.pi / 2) * r_pd
    add(f"rope_{side}", "cable", "uhmwpe", rope)
    add(f"rope_duct_{side}", "pod", "polymer",
        frustum_duct(xs, P.RISE_Y, P.SPOOL_Z + 70, P.HEAD_Z - 70, P.SPOOL_GROOVE_L + 20, 40, 40))

    # --- drive pod: spool (outboard, under the strand) + coupling + 5:1 planetary + 1.5 kW servo (inboard)
    gx0 = xs - sx * (P.SPOOL_GROOVE_L / 2 + 8 + P.SPOOL_FLANGE_T)          # spool inner end
    cheek_in = gx0 - sx * 10
    cheek_out = xs + sx * (P.SPOOL_GROOVE_L / 2 + 8 + P.SPOOL_FLANGE_T + 10)
    g0 = cheek_in - sx * (P.CHEEK_T / 2 + P.COUPLING_LEN)                     # gearbox output face
    g1 = g0 - sx * P.GEAR_LEN
    m1 = g1 - sx * P.MOTOR_LEN
    xmin, xmax = sorted((m1 - sx * 10, cheek_out + sx * 8))
    add(f"pod_base_{side}", "pod", "steel", box(xmin, xmax, P.OUTER_D + 6, P.POD_Y1, 0, 6))
    # tie plate: bolts pod base to the rear face of the rear base cross rail (pod reaction -> frame)
    tx0, tx1 = sorted((xmin, sx * (P.UX + P.RAIL_W / 2)))
    add(f"pod_tie_plate_{side}", "pod", "steel", box(tx0, tx1, P.OUTER_D, P.OUTER_D + 6, 0, P.RAIL_H))
    for k, xc_ in (("in", cheek_in), ("out", cheek_out)):
        add(f"pod_cheek_{k}_{side}", "pod", "steel",
            box(xc_ - P.CHEEK_T / 2, xc_ + P.CHEEK_T / 2, P.POD_Y0 + 10, P.POD_Y1 - 10, 6, P.SPOOL_Z + 80))
        add(f"bearing_ucf205_{k}_{side}", "pod", "steel", cyl("x", (xc_ + sx * (-14 if k == "out" else 14), P.SPOOL_Y, P.SPOOL_Z), 70, 20, inner=25))
    sp = cyl("x", (xs, P.SPOOL_Y, P.SPOOL_Z), P.SPOOL_PD, P.SPOOL_GROOVE_L + 16)
    for f in (-1, 1):
        sp = sp.union(cyl("x", (xs + f * (P.SPOOL_GROOVE_L / 2 + 8 + P.SPOOL_FLANGE_T / 2), P.SPOOL_Y, P.SPOOL_Z),
                          P.SPOOL_FLANGE_D, P.SPOOL_FLANGE_T))
    add(f"spool_{side}", "spool", "aluminium", sp)
    add(f"spool_shaft_{side}", "pod", "steel",
        cyl("x", ((cheek_out + sx * 30 + cheek_in - sx * P.COUPLING_LEN / 2) / 2, P.SPOOL_Y, P.SPOOL_Z), 25,
            abs(cheek_out + sx * 30 - (cheek_in - sx * P.COUPLING_LEN / 2))))
    add(f"jaw_coupling_{side}", "pod", "aluminium",
        cyl("x", ((g0 + cheek_in - sx * P.CHEEK_T / 2) / 2, P.SPOOL_Y, P.SPOOL_Z), 56, P.COUPLING_LEN - 4))
    add(f"planetary_5to1_{side}", "motor", "motor",
        box(g0, g1, P.SPOOL_Y - P.GEAR_SQ / 2, P.SPOOL_Y + P.GEAR_SQ / 2, P.SPOOL_Z - P.GEAR_SQ / 2, P.SPOOL_Z + P.GEAR_SQ / 2))
    add(f"servo_motor_{side}", "motor", "motor",
        box(g1, m1, P.SPOOL_Y - P.MOTOR_SQ / 2, P.SPOOL_Y + P.MOTOR_SQ / 2, P.SPOOL_Z - P.MOTOR_SQ / 2, P.SPOOL_Z + P.MOTOR_SQ / 2))
    for k, dy in (("front", -45), ("rear", 45)):
        add(f"motor_saddle_{k}_{side}", "pod", "steel",
            box(g0, m1, P.SPOOL_Y + dy - 3, P.SPOOL_Y + dy + 3, 6, P.SPOOL_Z - P.MOTOR_SQ / 2))
    add(f"spool_pressure_roller_{side}", "pod", "uhmwpe", cyl("x", (xs, P.SPOOL_Y + 58, P.SPOOL_Z - 28), 30, P.SPOOL_GROOVE_L))
    add(f"spool_encoder_{side}", "electronics", "electronics",
        box(cheek_out + sx * 4, cheek_out + sx * 14, P.SPOOL_Y - 20, P.SPOOL_Y + 20, P.SPOOL_Z - 20, P.SPOOL_Z + 20))
    add(f"pod_cover_{side}", "pod", "polymer",
        box(xmin, xmax, P.POD_Y0, P.POD_Y1, 6, P.SPOOL_Z + 95).cut(box(xmin + 2, xmax - 2, P.POD_Y0 + 2, P.POD_Y1 - 2, 5, P.SPOOL_Z + 93))
        .cut(box(xs - P.SPOOL_GROOVE_L / 2 - 10, xs + P.SPOOL_GROOVE_L / 2 + 10, P.RISE_Y - 20, P.RISE_Y + 20, P.SPOOL_Z, P.SPOOL_Z + 100)))


# ============================================================ ELECTRONICS / UI / SAFETY
ew, ed, eh = P.ENCL
add("electronics_enclosure", "electronics", "electronics",
    box(-ew / 2, ew / 2, P.OUTER_D, P.OUTER_D + ed, P.ENCL_Z0, P.ENCL_Z0 + eh))
for k, zb in (("lower", P.ENCL_Z0 + 40), ("upper", P.ENCL_Z0 + eh - 40)):
    add(f"enclosure_rail_{k}", "frame", "steel",
        box(-P.UX, P.UX, P.OUTER_D, P.OUTER_D + 5, zb - 20, zb + 20))
add("estop_mushroom", "safety", "polymer", cyl("x", (-P.OUTER_W / 2 - 25, P.UY_FRONT, 1400), 40, 50))
add("tablet_mount", "accessory", "polymer",
    box(P.OUTER_W / 2, P.OUTER_W / 2 + 15, P.UY_FRONT - 120, P.UY_FRONT + 120, 1450, 1630))

# ============================================================ EXPORT
assy = cq.Assembly(name="FORGE-1")
records = []
for name, group, mat, shp in parts:
    solid = shp.val() if hasattr(shp, "val") else shp
    try:
        solid = shp.combine().val() if len(shp.vals()) > 1 else solid
    except Exception:
        pass
    vol = solid.Volume()
    bb = solid.BoundingBox()
    mass = vol * DENS[mat]
    records.append({"name": name, "group": group, "material": mat, "volume_mm3": round(vol),
                    "mass_kg": round(mass, 3),
                    "bbox_mm": [round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1)]})
    assy.add(shp, name=name, color=cq.Color(*COLORS[group]))
    cq.exporters.export(shp, os.path.join(OUT, "stl", f"{name}.stl"), tolerance=0.5, angularTolerance=0.3)

assy.save(os.path.join(OUT, "forge1_assembly.step"))

# overall envelope
allbb = None
for _, _, _, shp in parts:
    b = shp.val().BoundingBox()
    allbb = b if allbb is None else allbb.add(b)
summary = {
    "envelope_mm": {"x": [round(allbb.xmin), round(allbb.xmax)], "y": [round(allbb.ymin), round(allbb.ymax)],
                    "z": [round(allbb.zmin), round(allbb.zmax)],
                    "W": round(allbb.xlen), "D": round(allbb.ylen), "H": round(allbb.zlen)},
    "rope_length_routed_mm": {k: round(v) for k, v in rope_lengths.items()},
    "upright_holes_total": hole_count,
    "mass_by_group_kg": {},
    "total_modelled_mass_kg": round(sum(r["mass_kg"] for r in records), 1),
}
for r in records:
    summary["mass_by_group_kg"][r["group"]] = round(summary["mass_by_group_kg"].get(r["group"], 0) + r["mass_kg"], 1)
with open(os.path.join(OUT, "parts.json"), "w") as f:
    json.dump({"summary": summary, "parts": records}, f, indent=1)

# cut list for BUILD variant (steel only, frame group)
with open(os.path.join(OUT, "cutlist.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["part", "stock", "length_mm", "qty", "mass_kg_each", "notes"])
    def L(name):
        r = next(r for r in records if r["name"] == name)
        return max(r["bbox_mm"]), r["mass_kg"]
    rows = [
        ("upright", "2x3 11ga A500 tube", "upright_front_L", 4, f"{P.HOLE_D} mm holes @ {P.HOLE_PITCH} on 2in faces, Z {P.HOLE_Z0}-{P.HOLE_Z1}"),
        ("base_side_rail", "2x3 11ga A500 tube", "base_side_rail_L", 2, "lies flat"),
        ("cable_column", "2x3 11ga A500 tube", "cable_column_L", 2, "17.5 mm holes @ 50.8 on 2in faces, Z 350-1950"),
        ("base_rear_cross", "2x3 11ga A500 tube", "base_rear_cross", 1, ""),
        ("top_cross", "2x3 11ga A500 tube", "top_cross_front", 2, "front + rear"),
        ("top_side_rail", "2x3 11ga A500 tube", "top_side_rail_L", 2, ""),
        ("pullup_bar", "1.25x0.25 DOM tube", "pullup_bar", 1, "Fy >= 450 MPa"),
    ]
    for part, stock, ref, qty, note in rows:
        length, m = L(ref)
        w.writerow([part, stock, round(length), qty, m, note])

print(json.dumps(summary, indent=1))
print(f"{len(records)} parts written to {OUT}")
