"""Single source of truth for all CAD dimensions (millimetres, kg, N).

Every value here is referenced by the architecture doc and the BOM generator.
Change a value -> re-run `python build_model.py` -> STEP/STL/renders/cut-list update.
"""

# ---------------------------------------------------------------- frame tube
TUBE_W = 50.8        # 2" face (side-to-side)
TUBE_D = 76.2        # 3" face (front-to-back)
TUBE_T = 3.05        # 11 gauge wall
HOLE_D = 25.4        # 1" holes (fits 1" pins / 5/8" bolts with bushings)
HOLE_PITCH = 50.8    # 2" centers (Westside spacing in bench zone uses 1"; kept 2" for cost)
HOLE_ZONE = (300.0, 1900.0)  # hole band height on uprights (from floor)

# ---------------------------------------------------------------- envelope
FRAME_H = 2134.0     # 84" upright height -> 266 mm clearance under 2.4 m ceiling for pull-ups/top pulley
OUTER_W = 1220.0     # 48" outside width (fits 1310 mm Olympic shaft between sleeves)
OUTER_D = 1220.0     # 48" depth (rack only)
BASE_EXT_REAR = 450.0  # rear base extension carrying motor pods (stability vs cable pulls)

# ---------------------------------------------------------------- cross members
PULLUP_OD = 31.75    # 1.25" pull-up bar
PULLUP_WALL = 4.5
PULLUP_Z = FRAME_H - 40.0
BASE_PLATE_T = 10.0  # foot plates

# ---------------------------------------------------------------- cable stations
SPOOL_R = 35.0       # rope pitch radius on spool
SPOOL_W = 60.0
SHEAVE_OD = 90.0     # D:d = 90/6 = 15 for 6 mm Dyneema
ROPE_D = 6.0
CARRIAGE_H = 300.0
CARRIAGE_Z_RANGE = (150.0, 1950.0)

# ---------------------------------------------------------------- motor pod
MOTOR_FLANGE = 110.0     # 110-flange servo (alt: large outrunner + belt)
MOTOR_LEN = 190.0
POD_L, POD_W, POD_H = 420.0, 220.0, 260.0

# ---------------------------------------------------------------- materials
STEEL_DENSITY = 7.85e-6  # kg/mm^3
STEEL_E = 200_000.0      # MPa
STEEL_FY = 345.0         # MPa (ASTM A500 Gr C / S355)
