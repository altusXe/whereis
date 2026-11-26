"""FORGE-1 smart home gym — single source of truth for CAD dimensions.

Units: millimetres. Coordinate frame:
  X = lateral (+X = user's right when facing the rack front), Y = fore-aft (+Y = toward rear),
  Z = up. Front face of front uprights at Y = 0, floor at Z = 0.
Architecture reference: ../architecture/ARCHITECTURE.md (v2+).
"""

# ---------------------------------------------------------------- frame tube (2x3 11 ga)
TUBE_X = 50.8        # lateral size (2" face is front/back and carries the holes)
TUBE_Y = 76.2        # fore-aft size (3" faces are the unholed side faces)
TUBE_T = 3.05        # 11 gauge
HOLE_D = 17.5        # 11/16" for 5/8" / M16 hardware and 16 mm pins
HOLE_PITCH = 50.8
HOLE_Z0, HOLE_Z1 = 300.0, 1950.0

# ---------------------------------------------------------------- envelope
FRAME_H = 2134.0     # top of uprights (84")
OUTER_W = 1220.0     # outside width across uprights
OUTER_D = 1220.0     # outside depth front face -> rear face
RAIL_H = 50.8        # base rails lie flat: 50.8 tall x 76.2 wide
RAIL_W = 76.2
UPRIGHT_Z0 = RAIL_H  # uprights stand on the base rails

# upright centre lines
UX = OUTER_W / 2 - TUBE_X / 2            # +/- lateral centre of uprights
UY_FRONT = TUBE_Y / 2
UY_REAR = OUTER_D - TUBE_Y / 2
INNER_W = OUTER_W - 2 * TUBE_X           # 1118.4 (J-cups inside 1310 mm sleeve span)

# ---------------------------------------------------------------- pull-up bar
PULLUP_OD = 31.75
PULLUP_ID = 31.75 - 2 * 6.35
PULLUP_Y = -45.0                          # in front of front top cross member
PULLUP_Z = FRAME_H - 38.1

# ---------------------------------------------------------------- platform
DECK_T = 18.0
RUBBER_T = 15.0
APRON_L = 480.0                            # platform extension in front of rack
LOADCELL_H = 0.0                           # top deck floats on 4 low-profile cells (modelled as pads)

# ---------------------------------------------------------------- cable station geometry (v3)
ROPE_D = 5.0
SHEAVE_OD = 90.0
SHEAVE_PD = 80.0                           # pitch dia -> D:d = 16
SHEAVE_W = 22.0
GAP = 40.0                                  # gap between rear upright outer face and cable column
STRAND_X = OUTER_W / 2 + GAP / 2            # 630: plane of both rope strands (centre of the gap)
COL_X0 = OUTER_W / 2 + GAP                  # column inner face
COL_XC = COL_X0 + TUBE_X / 2                # column centre (2x3, 3" fore-aft)
COL_Z0 = 10.0                               # column stands on a 10 mm foot plate
HEAD_Z = FRAME_H - 60.0                     # head sheave centres (inside the gap, under the top plate)
HEAD_S2_Y = UY_REAR + 15.0                  # front head sheave -> descending strand at UY_REAR - 25
HEAD_S1_Y = HEAD_S2_Y + 100.0               # rear head sheave
RISE_Y = HEAD_S1_Y + SHEAVE_PD / 2          # rising strand y
SPOOL_PD = 80.0
SPOOL_GROOVE_PITCH = 6.5
SPOOL_WRAPS = 24
SPOOL_GROOVE_L = SPOOL_WRAPS * SPOOL_GROOVE_PITCH  # 156
SPOOL_FLANGE_D = 108.0
SPOOL_FLANGE_T = 8.0
SPOOL_Y = RISE_Y + SPOOL_PD / 2             # spool axis (along X)
SPOOL_Z = 205.0
CARRIAGE_H = 300.0
CARRIAGE_WALL = 3.0
CARRIAGE_PAD = 6.0
CARRIAGE_Z = {"L": 1100.0, "R": 450.0}      # carriage bottom heights for the rendered pose
CARRIAGE_Z_RANGE = (150.0, 1750.0)          # top limited by head cheeks

# ---------------------------------------------------------------- drive pod (per station, v3: inline)
GEAR_RATIO = 5.0
MOTOR_SQ = 110.0                            # 110ST-M05030 1.5 kW
MOTOR_LEN = 220.0
GEAR_SQ = 110.0                             # 110-frame 5:1 helical planetary
GEAR_LEN = 130.0
COUPLING_LEN = 40.0
CHEEK_T = 8.0
POD_Y0 = SPOOL_Y - 95.0
POD_Y1 = SPOOL_Y + 85.0

# ---------------------------------------------------------------- electronics
ENCL = (400.0, 160.0, 300.0)                # W x D x H, mounted behind rear uprights
ENCL_Z0 = 900.0

# ---------------------------------------------------------------- materials
STEEL_DENSITY = 7.85e-6      # kg/mm^3
ALU_DENSITY = 2.70e-6
NYLON_DENSITY = 1.15e-6
PLY_DENSITY = 0.60e-6
RUBBER_DENSITY = 1.20e-6
