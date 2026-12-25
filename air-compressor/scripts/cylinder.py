"""The cylinder: the foot the tube stands in, the head that seals round its top, the TPU valve sheet,
the cover over it with the outlet barb, and the tube (bought).

The valves are reeds, as in a real compressor's valve plate: a tongue cut on three sides in the sheet
lies over each port. On the way down the piston pulls the inlet's tongue down into a pocket in the head
and air comes in through the cover; on the way up it pushes the outlet's tongue up into the cover's
chamber and the air goes out by the barb. Each tongue opens at well under 1 kPa, so the pump wastes
little of the few kPa the engine runs on, and the sheet is the gasket between head and cover as well.
"""
from layout import *  # noqa: F401,F403

BORE_THROUGH = 27.2             # the foot's hole the piston passes down through
SOCKET_DEPTH = FOOT[1] - Z_TUBE[0]
OUTLINE = geo.rect((-BLOCK_X, BLOCK_Y[1]), (BLOCK_X, BLOCK_Y[0]), 3.0)     # head, sheet, cover and foot, seen from above
BARB_TURN = -15.0               # the outlet barb turned so its thread meets the socket's as a screwed-in one does
                                # (found by trying each turn against the socket)


def port(xc):
    return geo.rect((xc - PORT[0], YC - PORT[1]), (xc + PORT[0], YC + PORT[1]), 1.5)


def pocket(xc):
    """Room round a tongue for it to bend into: at the sheet, LIFT wider than the tongue all round. Its
    sides slope in at 45 degrees, so the tongue's edges meet them once it has bent LIFT, and the pocket
    has no flat roof when the part prints with that face on the bed."""
    w = TONGUE[0] + LIFT
    return geo.rect((xc - w, YC + TONGUE[1] - LIFT), (xc + w, YC + TONGUE[2] + LIFT), 0.0)


def slit(xc):
    """The U cut round a tongue: its root, toward the front, is left joined to the sheet."""
    a, b = xc - TONGUE[0], xc + TONGUE[0]
    yr, yt, s = YC + TONGUE[1], YC + TONGUE[2], SLIT
    return geo.rounded([(a - s, yr), (a - s, yt + s), (b + s, yt + s), (b + s, yr), (b, yr), (b, yt), (a, yt), (a, yr)], 0.0)


def plate_screws(p, z):
    p.hole("XZ", BLOCK_Y[0], [(sx * BLOCK_SCREW_X, z) for sx in (-1, 1)], TAP, 9.0, "Frame screws", "negative")


def foot():
    p = Part("foot", "Cylinder foot", "clear")
    p.prism("XY", FOOT[0], OUTLINE, FOOT[1] - FOOT[0], "Block")
    p.hole("XY", Z_TUBE[0], (0.0, YC), TUBE_FIT, SOCKET_DEPTH, "Tube socket")
    p.hole("XY", FOOT[0], (0.0, YC), BORE_THROUGH, Z_TUBE[0] - FOOT[0], "Piston passage")
    plate_screws(p, 0.5 * (FOOT[0] + Z_TUBE[0]))
    p.write((-BLOCK_X + 3.0, YC, FOOT[0]), "on its underside; no supports")


def head():
    p = Part("head", "Cylinder head", "clear")
    p.prism("XY", HEAD[0], OUTLINE, HEAD[1] - HEAD[0], "Block")
    p.hole("XY", HEAD[0], (0.0, YC), TUBE_FIT, Z_CEIL - HEAD[0], "Tube socket")
    # The O-ring's groove round the tube. The head prints upside down, so the groove's wall toward the
    # socket's mouth is a roof: it slopes at 45 degrees and needs no support.
    rs, rg, gz = float(TUBE_FIT) / 2 - 0.05, HEAD_GROOVE / 2, HEAD_GROOVE_Z
    revolve_cut(p, "XZ", YC, geo.rounded([(rs, gz), (rg, gz), (rg, gz - GROOVE_W), (rs, gz - GROOVE_W - (rg - rs))], 0.0),
                AXIS_Z, "O-ring groove")
    revolve_cut(p, "XZ", YC, geo.rounded([(rs, HEAD[0] - 0.01), (rs + 1.0, HEAD[0] - 0.01), (rs, HEAD[0] + 1.0)], 0.0),
                AXIS_Z, "Lead-in")
    p.cut("XY", HEAD[1], port(PORT_X), HEAD[1] - Z_CEIL + 0.01, "Outlet port", "negative")
    # The inlet tongue bends down into a pocket that opens on the face the head prints on: straight vertical
    # walls for INLET_STRAIGHT so the tongue's tip stays clear at full lift, then a 45 degree funnel to Z_CEIL.
    p.cut("XY", HEAD[1], pocket(-PORT_X), INLET_STRAIGHT, "Inlet pocket entry", "negative")
    p.cut("XY", HEAD[1] - INLET_STRAIGHT, pocket(-PORT_X), HEAD[1] - Z_CEIL - INLET_STRAIGHT + 0.01,
          "Inlet pocket", "negative", extra={"taper": -45.0})
    p.cut("XY", HEAD[1], port(-PORT_X), HEAD[1] - Z_CEIL + 0.01, "Inlet port", "negative")
    p.hole("XY", HEAD[1], COVER_SCREWS, TAP, 10.0, "Cover screws", "negative")
    plate_screws(p, HEAD[0] + 3.0)
    p.write((-BLOCK_X + 3.0, YC, HEAD[1]), "upside down, on its valve face; no supports")


def valve_sheet():
    p = Part("valve_sheet", "Valve sheet", "tpu")
    p.prism("XY", HEAD[1], OUTLINE, VALVE_T, "Sheet", holes=[(s, CLR) for s in COVER_SCREWS])
    p.cut("XY", HEAD[1], [slit(-PORT_X), slit(PORT_X)], None, "Tongues")
    p.write((-BLOCK_X + 3.0, YC, HEAD[1]), "TPU, flat, 0.2 mm layers")


def cover():
    p = Part("head_cover", "Head cover", "clear")
    z0, z1 = COVER
    p.prism("XY", z0, OUTLINE, COVER_T, "Block")
    # The outlet tongue bends up into a chamber that opens on the face the cover prints on: straight vertical
    # walls for CHAMBER_STRAIGHT so the reed tip does not choke against the sloping sides, then a 45 degree
    # gable above it. The outlet bore cuts well below the gable ridge so the full round throat opens cleanly.
    p.cut("XY", z0, pocket(PORT_X), CHAMBER_STRAIGHT, "Outlet chamber entry")
    p.cut("XY", z0 + CHAMBER_STRAIGHT, pocket(PORT_X), CHAMBER_DEPTH, "Outlet chamber", extra={"taper": -45.0})
    p.cut("XY", z0, port(-PORT_X), None, "Inlet")
    sock_d = THREAD_LEN + 0.5
    p.hole("XY", z1, OUTLET, BARB_TAP, sock_d, "Barb socket", "negative")
    p.thread((OUTLET[0] + BARB_TAP / 2, OUTLET[1], z1 - THREAD_LEN / 2), THREAD_IN, "Barb socket thread")
    # Extend the outlet bore past the 0.8 mm gable ridge to where the gable is wider than OUTLET_BORE:
    # gable width at height h below the ridge is 0.8 + 2*h, so (OUTLET_BORE - 0.8)/2 + 0.5 mm below the ridge
    # guarantees a full unobstructed round passage with zero side ledges.
    ridge_z = z0 + CHAMBER_STRAIGHT + CHAMBER_DEPTH
    outlet_depth = (z1 - sock_d) - ridge_z + (OUTLET_BORE - 0.8) / 2 + 0.5
    p.hole("XY", z1 - sock_d, OUTLET, OUTLET_BORE, outlet_depth, "Outlet", "negative")
    recess = COVER_T - 6.0          # keeps the same 6 mm of cover under the M3 x 16 screw heads as before
    p.hole("XY", z1, COVER_SCREWS, 6.5, recess, "Screw heads", "negative")
    p.hole("XY", z1 - recess, COVER_SCREWS, CLR, COVER_T - recess, "Screws", "negative")
    for x, y in COVER_SCREWS:
        fastener("head_cover", "cover to head", "M3 x 16", (x, y, z1 - recess), (0, 0, 1), washer=False)
    p.write((-BLOCK_X + 3.0, YC, z0), "on its valve face (the chamber's roof bridges); no supports")


def barb(name, title, at, z0, ridges, bore, turn, copy_of=None, colour="brass"):
    """A hose barb pointing up from a socket whose top is z0: a threaded stub, a hexagon to turn it by,
    then the ridges. It prints on its side, on a flat of the hexagon, so that its layers run along it and
    a knock cannot split them; that needs support under it."""
    p = Part(name, title, colour)
    bx, by = at
    zh = z0 + 4.0                           # top of the hexagon
    r_t = THREAD_OUT[0] / 2
    r_hex_core = BARB_HEX / 2 - 0.5
    prof = [(bore / 2, z0 - BARB_THREAD_LEN), (r_t - 0.5, z0 - BARB_THREAD_LEN), (r_t, z0 - BARB_THREAD_LEN + 0.5),
            (r_t, z0), (r_hex_core, z0), (r_hex_core, zh)]
    prof += [(r, zh + d) for d, r in ridges]
    p.revolve("XZ", by, geo.rounded([(bx + r, z) for r, z in prof], 0.0),
              {"origin": [bx, by, 0.0], "dir": [0.0, 0.0, 1.0]}, "Barb")
    corner = BARB_HEX / math.sqrt(3.0)
    p.prism("XY", z0, geo.rounded([geo.polar((bx, by), corner, 60.0 * k) for k in range(6)], 0.0), zh - z0, "Hexagon",
             holes=[((bx, by), bore)])
    p.thread((bx + r_t, by, z0 - BARB_THREAD_LEN / 2), THREAD_OUT[1], "Thread")
    if turn:
        p.raw("solid.move", bodies=[title], angle=turn, axis=[0.0, 0.0, 1.0], origin=[bx, by, 0.0], name="Screwed home")
    flat = geo.polar((bx, by), BARB_HEX / 2, -90.0 + turn)
    if copy_of:
        p.write(None, copy_of=copy_of)
    else:
        p.write((flat[0], flat[1], z0 + 2.0), "on its side, on a flat of the hexagon, PETG supports under it")


def tube():
    p = Part("tube", "Cylinder tube", "glass", opacity=0.25, hardware=True)
    p.disc("XY", Z_TUBE[0], (0.0, YC), TUBE_OD, TUBE_LEN, "Tube", hole=TUBE_ID)
    p.write(None, "clear acrylic tube %g mm outside, %g inside, cut %.0f mm long, ends squared and deburred"
            % (TUBE_OD, TUBE_ID, TUBE_LEN))


def build():
    foot()
    head()
    valve_sheet()
    cover()
    barb("barb", "Outlet barb", OUTLET, COVER[1], BARB_RIDGES, BARB_BORE, BARB_TURN)
    tube()
