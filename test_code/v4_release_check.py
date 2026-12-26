"""Check the V4 assembly files against live KiCad 9 exports, without editing them."""
import argparse
from collections import Counter
import csv
from pathlib import Path
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from zipfile import ZipFile

from v4_rail_window import audit, bounds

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
    assert set(parts) == set(bom) | probes and len(parts) == 68
    assert set(bom) == set(orders) == {t.text.split()[0] for t in titles}
    assert len(titles) == len(bom) == 61
    assert rows(positions) == rows(EXPORTS / "v4-positions.csv")
    fitted = {r["Ref"] for r in rows(positions)}
    assert {r["Ref"] for r in rows(positions) if r["Side"] == "bottom"} == {"R23", "R24", "C24", "R25", "R26", "R27"}
    assert len(fitted) == len(rows(positions)) == 58
    assert set(bom) - fitted == {"C12", "C13", "R8"}
    assert "R3" not in parts
    nets = {(node.get("ref"), node.get("pin")): net.get("name")
            for net in ET.parse(netlist).findall("nets/net") for node in net.findall("node")}
    assert nets["U3", "14"] == nets["R25", "1"] == "/USB_IN"
    assert nets["U3", "9"] == nets["R25", "2"] == nets["R26", "1"] == "/USB_ON"
    assert nets["U3", "7"] == nets["U2", "2"] == "/DATA"
    assert nets["U3", "1"] == nets["R27", "1"] == "/BOOT2"
    assert nets["R27", "2"] == nets["U3", "12"] == "/V3V3"
    assert nets["U3", "3"] == nets["U4", "12"] == "/INT"
    assert nets["U3", "11"] == nets["IC1", "15"] == "/DRDY"
    assert nets["R26", "2"] == "/GND"
    assert nets["R16", "1"] == "/BAT"
    assert {nets[r, "1"] for r in ("C2", "C3", "C24")} == {"/V5"}
    assert {nets[r, "2"] for r in ("C2", "C3", "C24")} == {"/GND"}
    assert nets["R22", "2"] == nets["C17", "1"] == nets["C23", "1"] == "/DAMP"
    assert nets["C17", "2"] == nets["C23", "2"] == "/GND"
    for ref in ("R16", "R22", "R23", "R24"):
        assert (nets[ref, "1"], nets[ref, "2"]) == ("/BAT", "/DAMP")
        assert bom[ref]["Order code"] == "CRCW08051R00FKEAHP"
    for ref in ("C17", "C23"):
        assert bom[ref]["Order code"] == "GRM31CR61A107MEA8L"
    assert nets["U4", "9"] == nets["U4", "18"] == "/GND"
    assert nets["R6", "1"] == nets["R7", "2"] == nets["U3", "2"] == "/ADC"
    assert nets["R6", "2"] == "/GND" and nets["R7", "1"] == "/CELL"
    assert {nets["C12", p] for p in ("1", "2")} == {"/V5", "/FB"}
    assert {r for r in fitted if r.startswith(("C", "R")) and
            "_0402_" in bom[r]["Footprint"]} == {"C11", "R9", "R10", "R11"}
    for group in (("C1", "C4"), ("C5", "C6", "C8", "C18", "C20", "C21"),
                  ("R4", "R5", "R19", "R27"), ("R12", "R21"), ("R6", "R7", "R18"), ("C2", "C3", "C24")):
        assert len({(bom[r]["Order code"], bom[r]["Footprint"]) for r in group}) == 1
    purchases = rows(EXPORTS / "v4-shopping-list.csv")
    replacements = [r for r in purchases if r["Type"] == "Optional replacement"]
    assert {r["Part number"] for r in replacements} == {"ERA3AEB7322V", "CPF0603B76K8E1"}
    assert all(r["References"] == "R1" and r["Qty per build"] == "0"
               and r["Link"].startswith("https://in.element14.com/") for r in replacements)
    assert len({r["Part number"] for r in purchases}) == len(purchases)
    for purchase in purchases:
        if purchase["Type"] == "PCB":
            refs = purchase["References"].split()
            assert len(refs) == len(set(refs)) == int(purchase["Qty per build"])
            assert all(r in fitted and bom[r]["Order code"] == purchase["Part number"]
                       for r in refs)
    assert Counter(bom[r]["Order code"] for r in fitted) == {
        d["Part number"]: int(d["Qty per build"]) for d in purchases if d["Type"] == "PCB"}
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
    assert bom["R1"]["Order code"] == "TNPW060375K0BEEA"
    assert bom["R2"]["Order code"] == "TNPW060310K2BEEA"
    assert bom["C24"]["Order code"] == "CL10A226MO7JZNC"
    print("Schematic, BOM, orders, assembly map and placements agree.")


def check_rail_reports():
    # These are model regressions. A matching fabrication package can still
    # fail an electrical corner. Report those failures separately.
    root = ROOT / "verification"
    for name, count in (("rail", 21), ("rail-corners", 12), ("rail-trim", 12)):
        data = rows(root / f"{name}.csv")
        assert len(data) == count and all(row["status"] == "complete" for row in data)
        if name == "rail":
            data = [row for row in data if float(row["local_uF"]) > 16]
            assert len(data) == 15
            assert all(float(row["C12_pF"]) == 0 and float(row["fitted_R1_k"]) == 75
                       and float(row["R2_k"]) == 10.2 for row in data)
        assert {float(row["cell_V"]) for row in data} == {3.1, 3.7, 4.2}
        low, high = zip(*(bounds(row) for row in data))
        failures = sum(a < 4.8 or b > 5.2 for a, b in zip(low, high))
        print(f"{name}: {min(low):.5f} to {max(high):.5f} V, {failures}/{len(data)} outside limits")
        if failures:
            print("Electrical hold: verify each board before release.")
        if name != "rail-corners":
            assert not failures, name
    audit(root / "rail-window.csv")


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
        check_rail_reports()
        fab = temp / "gerbers"
        fab.mkdir()
        run("pcb", "export", "gerbers", "--layers",
            "F.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts",
            "-o", str(fab) + "/", board)
        run("pcb", "export", "drill", "--format", "excellon", "--excellon-units", "mm",
            "-o", str(fab) + "/", board)
        paste = (fab / "v4-F_Paste.gtp").read_text().splitlines()
        rear = (fab / "v4-B_Paste.gbp").read_text().splitlines()
        for ref in ("R23", "R24", "C24", "R25", "R26", "R27"):
            assert f"%TO.C,{ref}*%" in rear and f"%TO.C,{ref}*%" not in paste
        assert all(f"%TO.C,{ref}*%" not in paste for ref in ("R3", "C12", "C13", "R8"))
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
