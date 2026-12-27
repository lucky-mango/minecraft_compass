"""Audit V5 via copper in the KiCad 9 fabrication ZIP. Python 3.11+, Shapely 2.

Run from repository root. Only handles this project's metric X2 subset.
Verify against KiCad DRC and the V5 verification notes as well.
"""
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
import re
from zipfile import ZipFile

import shapely as s

ROOT = Path("KiCAD/v5")
LAYERS = ("v5-F_Cu.gtl", "v5-B_Cu.gbl")
RAILS = ("/LED5", "/V5", "/V3V3")


def board_vias(text):
    names = dict(re.findall(r'^\s*\(net (\d+) "([^"]+)"\)', text, re.M))
    vias = {}
    for block in text.split("\n\t(via\n")[1:]:
        block = block.split("\n\t)")[0]
        assert '(layers "F.Cu" "B.Cu")' in block
        xy = tuple(map(float, re.search(r"\(at ([\d.]+) ([\d.]+)\)", block).groups()))
        assert xy not in vias
        net, size, drill = [re.search(r"\(" + k + r" ([\d.]+)\)", block)[1]
                            for k in ("net", "size", "drill")]
        vias[xy] = (names[net], float(size), float(drill))
    assert len(vias) == text.count("(via\n") > 0
    return vias


def gerber(text):
    """Read V5 copper by net, or negative solder-mask artwork as openings."""
    assert "%FSLAX46Y46*%" in text and "%MOMM*%" in text
    assert "%LPD*%" in text and "%LPC" not in text
    mask = "%TF.FileFunction,Soldermask," in text
    if mask:
        assert "%TF.FilePolarity,Negative*%" in text
    shapes = defaultdict(list)
    apertures, flashes = {}, {}
    net = role = region = last = None
    for line in text.splitlines():
        if line.startswith("%TA.AperFunction,"):
            role = line.split(",")[1].split("*")[0]
        elif line.startswith("%ADD"):
            code, shape, params = re.fullmatch(r"%ADD(\d+)(C|R|RoundRect),(.+)\*%", line).groups()
            apertures[code] = (role, shape, list(map(float, params.split("X"))))
        elif line.startswith("%TO.N,"):
            net = line[6:-2]
        elif line in ("%TD*%", "%TD.N*%"):
            net = None
        elif line.startswith("D"):
            role, shape, dims = apertures[line[1:-1]]
        elif line == "G36*":
            assert region is None and net
            region = []
        elif line == "G37*":
            assert region[0] == region[-1]
            shapes[net, "pour"].append(s.Polygon(region).buffer(0))
            region = None
        elif line.startswith("X"):
            x, y, op = re.fullmatch(r"X(-?\d+)Y(-?\d+)D0([123])\*", line).groups()
            point = (int(x) / 1e6, -int(y) / 1e6)
            if mask:
                assert op == "3" and region is None  # V5 mask files use flashes only
                net = "mask"
            assert net
            if region is not None:
                assert op == ("1" if region else "2")
                region.append(point)
            elif op == "3":
                x, y = point
                if shape == "C":
                    pad = s.Point(point).buffer(dims[0] / 2, 96)
                elif shape == "R":
                    a, b = (d / 2 for d in dims)
                    pad = s.box(x - a, y - b, x + a, y + b)
                else:
                    assert len(dims) == 10 and dims[-1] == 0
                    corners = [(x + dims[i], y + dims[i + 1]) for i in range(1, 9, 2)]
                    pad = s.Polygon(corners).buffer(dims[0], 96)
                if role == "ViaPad":
                    assert shape == "C" and point not in flashes
                    flashes[point] = (net, dims[0])
                    shapes[net, "via"].append(pad)
                else:
                    shapes[net, "pad"].append(pad)
            elif op == "1":
                assert shape == "C" and last
                shapes[net, "trace"].append(s.LineString([last, point]).buffer(dims[0] / 2, 96))
            last = point
        elif line.startswith(("G04", "%TO.P,", "%TO.C,", "%TD.", "%TF.", "%AM", "%FS", "%MO",
                              "%LPD", "0 ", "1,", "4,", "20,")) or line in ("G01*", "M02*"):
            continue
        else:
            raise ValueError(f"Unsupported Gerber command {line}")
    assert region is None
    return flashes, {k: s.union_all(parts) for k, parts in shapes.items()}


def check_tenting(vias, fab):
    # Same-net overlap can pass DRC even when a hole opens into a solder pad.
    for name in ("v5-F_Mask.gts", "v5-B_Mask.gbs"):
        _, shapes = gerber(fab.read(name).decode())
        openings = shapes["mask", "pad"]
        gap, xy, net = min(
            (s.Point(round(x, 3), round(y, 3)).distance(openings) - drill / 2, (x, y), net)
            for (x, y), (net, _, drill) in vias.items()
        )
        assert gap > 0, ("via drill intersects mask opening", name, xy, net, gap)
        print(f"{name}: closest via drill to mask opening {gap:.4f} mm at {xy} {net}")


def connectivity(layers, drill, vias):
    """Join copper by geometry and plated holes first, then check the net labels."""
    assert "ComponentDrill\nT2C0.800" in drill
    holes = re.findall(r"^X(-?[\d.]+)Y(-?[\d.]+)$", drill, re.M)
    assert len(holes) == len(vias) + 2
    # This V5 stack has two positive copper layers and through plating only.
    # A filled flash represents the conducting annulus around a plated hole.
    parts = [list(s.get_parts(s.union_all(list(layer.values())))) for layer in layers]
    trees = [s.STRtree(polys) for polys in parts]
    parent = {}

    def root(node):
        while node in parent:
            node = parent[node]
        return node

    for x, y in holes:
        p = s.Point(float(x), -float(y))
        ends = []
        for side, tree in enumerate(trees):
            hit, = tree.query(p, predicate="within")
            ends.append(root((side, hit)))
        if ends[0] != ends[1]:
            parent[ends[1]] = ends[0]

    labels, groups = defaultdict(set), defaultdict(set)
    for side, layer in enumerate(layers):
        for (net, _), shape in layer.items():
            for hit in trees[side].query(shape, predicate="intersects"):
                group = root((side, hit))
                labels[group].add(net)
                groups[net].add(group)
    for names in labels.values():
        assert len(names) == 1, ("bridged nets", names)
    for net, _, _ in vias.values():
        assert len(groups[net]) == 1, ("split net", net)
    print("Continuous copper and no bridges on", len({v[0] for v in vias.values()}), "via nets.")


def audit(vias, layers, drill):
    assert "ViaDrill\nT1C0.300" in drill and "METRIC" in drill
    holes = re.findall(r"^X(-?[\d.]+)Y(-?[\d.]+)$", drill.split("\nT1\n")[1].split("\nT2\n")[0], re.M)
    hits = Counter((float(x), -float(y)) for x, y in holes)
    assert hits == Counter((round(x, 3), round(y, 3)) for x, y in vias)
    connectivity(layers, drill, vias)
    rules = json.loads((ROOT / "v5.kicad_pro").read_text())["board"]["design_settings"]["rules"]
    rows = []
    for i, (xy, (net, diameter, hole)) in enumerate(sorted(vias.items()), 1):
        assert hole == .3 and (diameter - hole) / 2 >= rules["min_via_annular_width"] - 1e-9
        row = [i, *xy, net, diameter, hole]
        for side, shapes in enumerate(layers):
            center = s.Point(xy)
            r = diameter / 2
            contacts = [kind for (name, kind), geom in shapes.items()
                        if name == net and kind != "via" and center.distance(geom) < r]
            assert contacts, (xy, net, side, "dangling")
            gaps = {}
            for (other, _), geom in shapes.items():
                if other != net:
                    gaps[other] = min(gaps.get(other, float("inf")), center.distance(geom) - r)
            nearest = min(gaps, key=gaps.get)
            # Curves use 96 segments per quadrant. Allow 0.00005 mm roundoff.
            assert gaps[nearest] >= rules["min_clearance"] - .00005, (xy, side, nearest, gaps[nearest])
            row.extend(["+".join(sorted(contacts)), nearest, round(gaps[nearest], 4)])
            if side:
                row.extend(round(gaps[n], 4) if n != net else "" for n in RAILS)
        rows.append(row)
    return rows


def main():
    if not __debug__:
        raise RuntimeError("Checks require Python assertions")
    vias = board_vias((ROOT / "v5.kicad_pcb").read_text(encoding="utf8"))
    layers = []
    with ZipFile(ROOT / "exports/v5-Gerbers.zip") as fab:
        check_tenting(vias, fab)
        for name in LAYERS:
            flashes, shapes = gerber(fab.read(name).decode())
            assert flashes == {xy: v[:2] for xy, v in vias.items()}, name
            layers.append(shapes)
        rows = audit(vias, layers, fab.read("v5.drl").decode().replace("\r", ""))
    with (ROOT / "verification/vias.csv").open("w", newline="") as output:
        writer = csv.writer(output, lineterminator="\n")
        writer.writerow("id x_mm y_mm net diameter_mm drill_mm front_contact nearest_front_net "
                        "front_gap_mm back_contact nearest_back_net back_gap_mm back_LED5_gap_mm "
                        "back_V5_gap_mm back_V3V3_gap_mm".split())
        writer.writerows(rows)
    print(len(rows), "vias passed.", Counter(v[0] for v in vias.values()))
    for j, name in enumerate(RAILS, 12):
        closest = min((r[j], r[0], r[1], r[2]) for r in rows if r[3] == "/GND")
        print(name, "closest rear GND via (gap mm, ID, x, y)", closest)


if __name__ == "__main__":
    main()
