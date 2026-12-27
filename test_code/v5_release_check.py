"""Check the V5 design and deliverables using KiCad 9's Python interpreter."""
import csv
from pathlib import Path
from zipfile import ZipFile

import pcbnew as pcb

ROOT = Path(__file__).resolve().parents[1]
EX = ROOT / 'KiCAD/v5/exports'


def read_board(version):
    return pcb.LoadBoard(str(ROOT / f'KiCAD/{version}/{version}.kicad_pcb'))


def edges(board):
    return sorted((shape.GetShape(), str(shape.GetStart()), str(shape.GetEnd()),
                   str(shape.GetBoundingBox().GetSize()))
                  for shape in board.GetDrawings() if shape.GetLayer() == pcb.Edge_Cuts)


def geometry(board, ref):
    part = board.FindFootprintByReference(ref)
    lands = sorted((i.GetNumber(), str(i.GetPosition()), str(i.GetSize())) for i in part.Pads())
    return part.GetLayer(), str(part.GetPosition()), part.GetOrientationDegrees(), lands


def check():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    old, board = read_board('v4'), read_board('v5')
    assert edges(old) == edges(board)
    for ref in ('U3', 'U4', 'IC1', 'J1', 'J3'):
        assert geometry(old, ref) == geometry(board, ref), ref
    with (EX / 'v5-positions.csv').open() as f:
        placements = list(csv.DictReader(f))
    with (EX / 'v5-BOM.csv').open(encoding='utf-8-sig') as f:
        bom = list(csv.DictReader(f))
    for item in bom:
        assert len(item['References'].split()) == int(item['Quantity'])
    specs = {r: row['Value'] for row in bom for r in row['References'].split()}
    assert len(specs) == len(placements) == sum(int(i['Quantity']) for i in bom) == 60
    assert specs == {r['Ref']: r['Val'] for r in placements}
    fp = {p.GetReference(): p for p in board.GetFootprints()}
    assert set(fp) == set(specs) | {f'TP{i}' for i in range(1, 8)}
    for row in placements:
        f = fp[row['Ref']]
        assert row['Val'] == f.GetValue() and row['Package'] == str(f.GetFPID().GetLibItemName())
        assert (row['Side'] == 'top') == (f.GetLayer() == pcb.F_Cu)
        assert abs(float(row['PosX']) - pcb.ToMM(f.GetPosition().x)) < 1e-6
        assert abs(float(row['PosY']) + pcb.ToMM(f.GetPosition().y)) < 1e-6
        assert (float(row['Rot']) - f.GetOrientationDegrees()) % 360 == 0
        if row['Ref'][0] in 'RC':
            t = f.Reference()
            assert t.IsVisible() and t.GetLayer() in (pcb.F_SilkS, pcb.B_SilkS)
            assert t.IsMirrored() == (t.GetLayer() == pcb.B_SilkS)
            assert (t.GetTextWidth(), t.GetTextHeight(), t.GetTextThickness()) == (800000, 800000, 150000)
    nets = {ref + '.' + pad.GetNumber(): pad.GetNetname().lstrip('/')
            for ref, f in fp.items() for pad in f.Pads() if pad.GetNumber()}
    for net, refs in {
        'SCL': 'U1.2 U3.6 U4.23 IC1.1', 'SDA': 'U1.3 U3.5 U4.24 IC1.16',
        'INT': 'U4.12 U3.3', 'BOOT2': 'U3.1 R27.1 U7.2', 'V3V3': 'R27.2 U7.5 C27.1',
        'VIN': 'U5.5 L1.2 R28.1 C1.1', 'V5': 'U1.8 C2.1 C3.1 C24.1',
        'GND': 'U1.9 U7.3 J1.1 J3.1', 'BAT': 'J3.2', 'CELL': 'U3.15',
        'USB_IN': 'U3.14', 'LED5': 'J1.2', 'DOUT': 'J1.3'
    }.items():
        assert all(nets[r] == net for r in refs.split()), net
    for net, refs in {'USB_CAP': 'U1.1 C26.1', 'WAKE': 'TP3.1 R9.1 U7.4',
                      'KEY': 'R9.2 U1.5', 'SW': 'L1.1 U1.7',
                      'IP_BAT': 'U1.6 C25.1 R28.2'}.items():
        assert {r for r, n in nets.items() if n == net} == set(refs.split()), net
    for i, name in enumerate('BAT VIN WAKE V5 GND V3V3 LED5'.split(), 1):
        tp = f'TP{i}'
        assert nets[tp + '.1'] == name and fp[tp].GetLayer() == pcb.B_Cu
    assert fp['L1'].GetLayer() == pcb.F_Cu
    with ZipFile(EX / 'v5-Gerbers.zip') as z:
        files = list((EX / 'gerbers').iterdir())
        assert len(files) == len(z.namelist()) == 11
        for path in files:
            assert z.read(path.name) == path.read_bytes()
    print('PASS V4 mechanical match, V5 wake and power nets, silk, placements, BOM and fabrication ZIP')


if __name__ == '__main__':
    check()
