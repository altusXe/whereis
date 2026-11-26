#!/usr/bin/env python3
"""Render FORGE-1 views from out/stl/*.stl with VTK (offscreen, z-buffered).

Outputs out/renders/*.png: shaded isometrics, detail views, and dimensioned orthographic
elevations (front / side / plan) with overall + key dimensions overlaid via matplotlib.
"""
import json
import os

import numpy as np
import vtk
from vtk.util.numpy_support import vtk_to_numpy

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import params as P

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
RENDERS = os.path.join(OUT, "renders")
os.makedirs(RENDERS, exist_ok=True)

COLORS = {"frame": (0.30, 0.31, 0.35), "platform": (0.66, 0.48, 0.30), "rubber": (0.14, 0.14, 0.14),
          "cable": (1.00, 0.80, 0.10), "carriage": (0.90, 0.38, 0.06), "pod": (0.62, 0.64, 0.68),
          "motor": (0.16, 0.24, 0.62), "spool": (0.82, 0.82, 0.86), "sheave": (0.96, 0.96, 0.96),
          "electronics": (0.18, 0.58, 0.32), "safety": (0.92, 0.10, 0.10), "accessory": (0.98, 0.72, 0.10)}

PJ = json.load(open(os.path.join(OUT, "parts.json")))
parts = PJ["parts"]
ENV = PJ["summary"]["envelope_mm"]


def make_renderer(size=(1400, 1400), hide=()):
    ren = vtk.vtkRenderer()
    ren.SetBackground(1, 1, 1)
    win = vtk.vtkRenderWindow()
    win.SetOffScreenRendering(1)
    win.AddRenderer(ren)
    win.SetSize(*size)
    win.SetMultiSamples(8)
    for p in parts:
        if any(p["name"].startswith(h) for h in hide):
            continue
        rd = vtk.vtkSTLReader()
        rd.SetFileName(os.path.join(OUT, "stl", p["name"] + ".stl"))
        nm = vtk.vtkPolyDataNormals()
        nm.SetInputConnection(rd.GetOutputPort())
        nm.SetFeatureAngle(35)
        mp = vtk.vtkPolyDataMapper()
        mp.SetInputConnection(nm.GetOutputPort())
        a = vtk.vtkActor()
        a.SetMapper(mp)
        pr = a.GetProperty()
        pr.SetColor(*COLORS[p["group"]])
        pr.SetAmbient(0.35)
        pr.SetDiffuse(0.75)
        pr.SetSpecular(0.25)
        pr.SetSpecularPower(20)
        if p["name"].startswith(("rope_duct", "pod_cover")):
            pr.SetOpacity(0.35)
        ren.AddActor(a)
    light = vtk.vtkLight()
    light.SetLightTypeToSceneLight()
    light.SetPosition(-3000, -4000, 5000)
    light.SetIntensity(0.55)
    ren.AddLight(light)
    return ren, win


def snap(ren, win, path):
    win.Render()
    f = vtk.vtkWindowToImageFilter()
    f.SetInput(win)
    f.ReadFrontBufferOff()
    f.Update()
    img = f.GetOutput()
    w, h, _ = img.GetDimensions()
    arr = vtk_to_numpy(img.GetPointData().GetScalars()).reshape(h, w, -1)[::-1]
    return arr


def save_png(arr, path, title=None):
    fig = plt.figure(figsize=(arr.shape[1] / 150, arr.shape[0] / 150), dpi=150)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.imshow(arr)
    ax.axis("off")
    if title:
        ax.text(0.02, 0.98, title, transform=ax.transAxes, va="top", fontsize=11, weight="bold")
    fig.savefig(path)
    plt.close(fig)


def perspective(name, pos, focal, title, view_up=(0, 0, 1), angle=30):
    ren, win = make_renderer(hide=HIDE_DETAIL if name.startswith("detail") else ())
    cam = ren.GetActiveCamera()
    cam.SetPosition(*pos)
    cam.SetFocalPoint(*focal)
    cam.SetViewUp(*view_up)
    cam.SetViewAngle(angle)
    ren.ResetCameraClippingRange()
    save_png(snap(ren, win, None), os.path.join(RENDERS, name + ".png"), title)
    print("wrote", name)


# ---------------------------------------------------------------- perspective views
cy = (P.POD_Y1 - P.APRON_L) / 2
HIDE_DETAIL = ("pod_cover",)
perspective("iso_front", (2600, -3600, 2900), (0, cy, 1000), "FORGE-1 — front-right isometric")
perspective("iso_rear", (-2600, 4800, 2900), (0, cy, 1000), "FORGE-1 — rear-left isometric (drive pods, rope heads, electronics)")
perspective("detail_pod", (1500, 3300, 1500), (P.STRAND_X - 200, P.SPOOL_Y, P.SPOOL_Z),
            "Detail — right drive pod: 1.5 kW servo + 5:1 planetary, coupling, grooved spool (cover hidden)", angle=22)
perspective("detail_head", (1700, 2300, 2700), (P.STRAND_X, P.UY_REAR + 50, P.HEAD_Z),
            "Detail — right rope head: 2 × Ø90 sheaves in the 40 mm gap, load-cell pivot", angle=16)
perspective("detail_carriage", (1900, 300, 1100), (P.STRAND_X + 30, P.UY_REAR - 120, P.CARRIAGE_Z["R"] + 200),
            "Detail — right carriage on cable column: C-sleeve, gap arm, guide sheave, swivel, pop-pin", angle=20)


# ---------------------------------------------------------------- dimensioned orthographic views
def ortho(name, direction, up, center, half_h, dims, title):
    """direction: camera looks along -direction. dims: list of (p0, p1, offset_vec, label) in world mm."""
    size = (1400, 1400)
    ren, win = make_renderer(size)
    cam = ren.GetActiveCamera()
    cam.ParallelProjectionOn()
    c = np.array(center, float)
    d = np.array(direction, float)
    cam.SetFocalPoint(*c)
    cam.SetPosition(*(c + d * 10000))
    cam.SetViewUp(*up)
    cam.SetParallelScale(half_h)
    ren.ResetCameraClippingRange()
    arr = snap(ren, win, None)
    # world -> pixel mapping for this ortho view
    upv = np.array(up, float)
    right = np.cross(upv, d)   # screen-right in world
    right /= np.linalg.norm(right)
    px_per_mm = (size[1] / 2) / half_h

    def to_px(p):
        v = np.array(p, float) - c
        return size[0] / 2 + v @ right * px_per_mm, size[1] / 2 - v @ upv * px_per_mm

    fig = plt.figure(figsize=(size[0] / 150, size[1] / 150), dpi=150)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.imshow(arr)
    ax.set_xlim(0, size[0])
    ax.set_ylim(size[1], 0)
    ax.axis("off")
    for p0, p1, off, label in dims:
        q0 = np.array(p0, float) + np.array(off, float)
        q1 = np.array(p1, float) + np.array(off, float)
        (x0, y0), (x1, y1) = to_px(q0), to_px(q1)
        (ex0, ey0), (ex1, ey1) = to_px(p0), to_px(p1)
        ax.plot([ex0, x0], [ey0, y0], color="0.45", lw=0.6)
        ax.plot([ex1, x1], [ey1, y1], color="0.45", lw=0.6)
        ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="<->", color="crimson", lw=1.1))
        ax.text((x0 + x1) / 2, (y0 + y1) / 2, label, color="crimson", fontsize=8.5, ha="center", va="center",
                bbox=dict(fc="white", ec="none", pad=1.0))
    ax.text(0.02, 0.98, title + "   (all dimensions mm)", transform=ax.transAxes, va="top", fontsize=11, weight="bold")
    fig.savefig(os.path.join(RENDERS, name + ".png"))
    plt.close(fig)
    print("wrote", name)


W2 = P.OUTER_W / 2
xmax = ENV["x"][1]
H_top = ENV["z"][1]
ortho("ortho_front", (0, -1, 0), (0, 0, 1), (0, 0, 1150), 1350, [
    ((-W2, 0, 0), (W2, 0, 0), (0, 0, -120), f"{P.OUTER_W:.0f} rack outer"),
    ((-xmax, 0, 0), (xmax, 0, 0), (0, 0, -230), f"{2 * xmax:.0f} overall (pods)"),
    ((-W2 + P.TUBE_X, 0, 1350), (W2 - P.TUBE_X, 0, 1350), (0, 0, 260), f"{P.INNER_W:.0f} inner"),
    ((-W2, 0, 0), (-W2, 0, P.FRAME_H), (-200, 0, 0), f"{P.FRAME_H:.0f}"),
    ((W2, 0, 0), (W2, 0, H_top), (330, 0, 0), f"{H_top:.0f} max"),
    ((-W2, 0, P.PULLUP_Z), (-W2, 0, 2400), (-420, 0, 0), f"ceiling 2400 → {2400 - P.PULLUP_Z:.0f} above bar"),
], "Front elevation")
ortho("ortho_side", (1, 0, 0), (0, 0, 1), (0, (P.POD_Y1 - P.APRON_L) / 2, 1150), 1350, [
    ((0, -P.APRON_L, 0), (0, P.POD_Y1, 0), (0, 0, -180), f"{P.POD_Y1 + P.APRON_L:.0f} overall depth"),
    ((0, 0, 0), (0, P.OUTER_D, 0), (0, 0, -90), f"{P.OUTER_D:.0f} rack"),
    ((0, -P.APRON_L, 0), (0, 0, 0), (0, 0, 140), f"{P.APRON_L:.0f} apron"),
    ((0, P.OUTER_D, 0), (0, P.POD_Y1, 0), (0, 0, 520), f"{P.POD_Y1 - P.OUTER_D:.0f} pods"),
    ((0, P.OUTER_D, P.CARRIAGE_Z_RANGE[0]), (0, P.OUTER_D, P.CARRIAGE_Z_RANGE[1]), (0, 420, 0),
     f"carriage travel {P.CARRIAGE_Z_RANGE[1] - P.CARRIAGE_Z_RANGE[0]:.0f}"),
], "Side elevation (from right)")
ortho("ortho_plan", (0, 0, 1), (0, 1, 0), (0, (P.POD_Y1 - P.APRON_L) / 2, 0), 1150, [
    ((-xmax, P.POD_Y1, 0), (xmax, P.POD_Y1, 0), (0, 120, 0), f"{2 * xmax:.0f}"),
    ((-W2, -P.APRON_L, 0), (-W2, P.POD_Y1, 0), (-150, 0, 0), f"{P.POD_Y1 + P.APRON_L:.0f}"),
    ((-W2, 0, 0), (W2, 0, 0), (0, -560, 0), f"{P.OUTER_W:.0f}"),
], "Plan view")
