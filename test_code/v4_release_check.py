"""Check the V4 assembly files against live KiCad 9 exports, without editing them."""
import argparse
import csv
from pathlib import Path
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1] / "KiCAD/v4"
EXPORTS = ROOT / "exports"


def rows(path):
    with path.open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def expand(records, count):
    result = {}
    for row in records:
        refs = row["References"].replace(",", " ").split()
        if int(row[count]) not in (0, len(refs)):
            raise ValueError(f"Quantity mismatch for {refs}")
        for ref in refs:
            if ref in result:
                raise ValueError(f"Duplicate reference {ref}")
            result[ref] = row
    return result


def check_parts(netlist, positions):
    bom = expand(rows(EXPORTS / "v4-BOM.csv"), "Quantity to fit")
    orders = expand([r for r in rows(EXPORTS / "v4-purchasing.csv")
                     if r["Selection"] != "Accessory"], "Fit or use")
    parts = {c.get("ref"): c for c in ET.parse(netlist).findall("components/comp")}
    titles = ET.parse(EXPORTS / "v4-assembly.svg").findall(".//{*}title")
    probes = {f"TP{i}" for i in range(1, 8)}
    assert set(parts) == set(bom) | probes and len(parts) == 61
    assert set(bom) == set(orders) == {t.text.split()[0] for t in titles}
    assert len(titles) == len(bom) == 54
    assert rows(positions) == rows(EXPORTS / "v4-positions.csv")
    fitted = {r["Ref"] for r in rows(positions) if r["Side"] == "top"}
    assert len(fitted) == len(rows(positions)) == 51
    assert set(bom) - fitted == {"C12", "C13", "R8"}
    for ref, row in bom.items():
        c, order = parts[ref], orders[ref]
        fit = ref in fitted
        assert (c.find("property[@name='dnp']") is None) == fit, ref
        assert row["Assembly"] == ("Fit" if fit else "DNP"), ref
        assert bool(int(row["Quantity to fit"])) == bool(int(order["Fit or use"])) == fit, ref
        assert row["Value"] == c.findtext("value"), ref
        assert row["Footprint"] == c.findtext("footprint").split(":")[-1], ref
        mpn = c.findtext("fields/field[@name='MPN']") or ""
        sku = c.findtext("fields/field[@name='Supplier SKU']") or ""
        assert row["Part number"] == (mpn or sku.split(" ")[-1]), ref
        assert row["Order code"] == order["Part number or SKU"] != "", ref
        assert row["Selection"] == order["Selection"], ref
        assert order["Product link"].startswith("https://"), ref
    print("Schematic, BOM, orders, assembly map and placements agree.")


def artwork(data):
    # KiCad dates change on every export. Preserve coordinates and aperture data.
    return [line for line in data.splitlines() if not line.startswith(
        (b"%TF.CreationDate,", b"G04 Created by KiCad ", b"; DRILL file ",
         b"; #@! TF.CreationDate,", b'    "CreationDate":'))]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cli", default="kicad-cli", help="KiCad 9 CLI executable")
    cli = parser.parse_args().cli
    if not __debug__:
        raise RuntimeError("Run without Python optimization so checks are enabled")
    with tempfile.TemporaryDirectory() as scratch:
        temp = Path(scratch)
        board, sch = ROOT / "v4.kicad_pcb", ROOT / "v4.kicad_sch"

        def run(*args):
            out = subprocess.run([cli, *args], capture_output=True)
            if out.returncode:
                raise RuntimeError((out.stdout + out.stderr).decode(errors="replace")[-2000:])

        run("sch", "erc", "--exit-code-violations", "-o", temp / "erc.txt", sch)
        run("pcb", "drc", "--schematic-parity", "--all-track-errors",
            "--exit-code-violations", "-o", temp / "drc.txt", board)
        run("sch", "export", "netlist", "--format", "kicadxml", "-o", temp / "net.xml", sch)
        run("pcb", "export", "pos", "--format", "csv", "--units", "mm",
            "--exclude-dnp", "-o", temp / "pos.csv", board)
        check_parts(temp / "net.xml", temp / "pos.csv")
        fab = temp / "gerbers"
        fab.mkdir()
        run("pcb", "export", "gerbers", "--layers",
            "F.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts",
            "-o", str(fab) + "/", board)
        run("pcb", "export", "drill", "--format", "excellon", "--excellon-units", "mm",
            "-o", str(fab) + "/", board)
        with ZipFile(EXPORTS / "v4-Gerbers.zip") as archive:
            assert len(archive.namelist()) == 11
            assert set(archive.namelist()) == {f.name for f in fab.iterdir()}
            for name in archive.namelist():
                data = (EXPORTS / "gerbers" / name).read_bytes()
                assert archive.read(name).splitlines() == data.splitlines(), name
                assert artwork(data) == artwork((fab / name).read_bytes()), name
        print("ERC, DRC, schematic parity and all 11 fabrication files passed.")


if __name__ == "__main__":
    main()
