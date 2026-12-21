"""Measure local copper paths on a V4 KiCad polygon export. Python + numpy/scipy/opencv."""
from pathlib import Path
import hashlib
import json
import math
import cv2
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra

digest, pads, copper, vias = json.loads(Path('tmp/v4-copper.json').read_text())
if digest != hashlib.sha256(Path('KiCAD/v4/v4.kicad_pcb').read_bytes()).hexdigest():
    raise ValueError("Board changed. Rerun v4_extract_copper.py on the saved, filled board.")
scale = 40  # samples/mm
origin = np.array([83, 38])
shape = (35*scale, 41*scale)
layers = {}


def px(a):
    return np.rint((np.asarray(a) - origin) * scale).astype(np.int32)


def masks(name):
    if name not in layers:
        layers[name] = np.zeros((2, *shape), np.uint8)
        for side, net, rings in copper:
            if net == name:
                cv2.fillPoly(layers[name][side], [px(r) for r in rings], 1)
    return layers[name]


def length(pin, cap, trace=None):
    """Return direct distance, grid path in mm and layer changes for front pads."""
    name, start = pads[pin]
    assert name == pads[cap][0], (pin, cap, name, pads[cap])
    end = pads[cap][1]
    a,b = px([start,end])
    lo = np.maximum(np.minimum(a, b) - 8*scale, 0)
    hi = np.minimum(np.maximum(a, b) + 8*scale, shape[::-1])
    area = masks(name)[:,lo[1]:hi[1],lo[0]:hi[0]].astype(bool)
    idx = np.full(area.shape,-1,dtype=np.int32)
    idx[area] = np.arange(area.sum())
    def node(point, side=0):
        x,y = point-lo
        return idx[side,y,x]

    # Horizontal, vertical and diagonal moves inside filled copper only.
    rows, cols, weights = [], [], []
    for dx,dy in [(1,0),(0,1),(1,1),(-1,1)]:
        height, width = area.shape[1:]
        i = idx[:, :height-dy, max(0, -dx):width-max(0, dx)]
        j = idx[:, dy:, max(dx, 0):width-max(0, -dx)]
        use = (i>=0) & (j>=0)
        rows.append(i[use])
        cols.append(j[use])
        weights.append(np.full(use.sum(), math.hypot(dx,dy)/scale))
    for net, pos in vias:
        pt = px(pos)
        if net==name and np.all(pt>=lo) and np.all(pt<hi):
            rows.append([node(pt)])
            cols.append([node(pt,1)])
            weights.append([1.6])
    n = area.sum()
    matrix = coo_matrix((np.concatenate(weights),(np.concatenate(rows),np.concatenate(cols))),shape=(n,n)).tocsr()
    assert node(a)>=0 and node(b)>=0
    dist, pred = dijkstra(matrix, indices=node(a), directed=False,return_predecessors=True)
    i = node(b)
    top = area[0].sum()
    changes = 0
    assert np.isfinite(dist[i]),(pin,cap)
    if trace is not None:
        coords = np.argwhere(area)
    while i!=node(a):
        if trace is not None:
            side,y,x = coords[i]
            point = ([x, y] + lo) / scale + origin
            trace.append((side, *point))
        j = pred[i]
        changes += int((i < top) != (j < top))
        i = j
    if trace is not None:
        trace.append((0,*start))
    return math.dist(start,end),dist[node(b)],changes


pairs = {
 'C11':('U1.3','U1.4'), 'C1':('U1.3','U1.4'), 'C2':('U1.6','U1.4'), 'C3':('U1.6','U1.4'),
 'C12':('U1.6','U1.1'), 'C15':('U5.1','U5.9'), 'C16':('U5.4','U5.9'),
 'C5':('U4.10','U4.18'), 'C6':('U4.13','U4.18'), 'C7':('U4.20','U4.18'),
 'C22':('U4.8','U4.18'), 'C4':('U4.13','U4.18'),
 'C8':('IC1.2','IC1.9'), 'C21':('IC1.13','IC1.11'), 'C9':('IC1.8','IC1.12'),
 'C10':('IC1.10','IC1.11'), 'C18':('U6.3','U6.1'), 'C20':('U2.5','U2.3')
}
if __name__ == '__main__':
    print("Distances are straight line / copper path between pad centres.")
    for cap, signals in pairs.items():
        print(cap, *(f'{pin}: {d:.2f}/{l:.2f} mm ({v} vias)' for i,pin in enumerate(signals,1)
                       for d,l,v in [length(pin,cap+'.'+str(i))]),flush=True)
    for a,b in [('IC1.11','C8.2'),('IC1.9','C21.2'),('IC1.9','C10.2'),('U1.5','L1.2'),('IC1.4','C8.1'),('U5.8','C16.2'),('R16.2','R22.2'),('R22.2','C17.1'),('R22.2','C23.1')]:
        print(a,b,length(a,b))
