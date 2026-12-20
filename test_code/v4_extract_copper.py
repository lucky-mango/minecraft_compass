"""Extract V4 filled copper with KiCad 9 Python. Run from the repo root."""
import hashlib
import json
from pathlib import Path
import pcbnew as k

source = Path("KiCAD/v4/v4.kicad_pcb")
digest = hashlib.sha256(source.read_bytes()).hexdigest()
board = k.LoadBoard(str(source))
pads, copper, vias = {}, [], []


def xy(point):
    return [round(point.x / 1e6, 5), round(point.y / 1e6, 5)]


def chain(line):
    return [xy(p) for p in line.CPoints()]


def emit(layer, name, polygons):
    for i in range(polygons.OutlineCount()):
        rings = [chain(polygons.COutline(i))]
        rings.extend(chain(polygons.CHole(i, j)) for j in range(polygons.HoleCount(i)))
        copper.append([int(layer == k.B_Cu), name, rings])


for fp in board.GetFootprints():
    for pad in fp.Pads():
        if pad.GetNumber():
            pads[fp.GetReference() + "." + pad.GetNumber()] = [pad.GetNetname(), xy(pad.GetPosition())]

for layer in [k.F_Cu, k.B_Cu]:
    for z in board.Zones():
        if z.HasFilledPolysForLayer(layer):
            emit(layer, z.GetNetname(), z.GetFilledPolysList(layer))
    for item in list(board.GetPads()) + list(board.GetTracks()):
        if item.IsOnLayer(layer):
            ps = k.SHAPE_POLY_SET()
            item.TransformShapeToPolygon(ps, layer, 0, 2500, k.ERROR_INSIDE)
            emit(layer, item.GetNetname(), ps)
            if layer == k.F_Cu and isinstance(item, k.PCB_VIA):
                vias.append([item.GetNetname(), xy(item.GetPosition())])

Path("tmp").mkdir(exist_ok=True)
Path("tmp/v4-copper.json").write_text(json.dumps([digest, pads, copper, vias]))
print(len(pads), len(copper), len(vias))
