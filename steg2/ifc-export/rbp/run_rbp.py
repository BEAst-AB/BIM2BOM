"""Kör BIM2BOM steg 2-exporten med Revit Batch Processor (Revit 2026, Revits egen IFC-export).

    python steg2/ifc-export/rbp/run_rbp.py --name 003-revit2026 --rvt "<BIMRAM - General>/A-40-V-00.rvt" --stage <tom mapp>

Kopierar rvt-filen till --stage (RBP öppnar kopian, originalet rörs inte), skriver rbp-config.json och files.txt,
startar BatchRvt.exe och väntar. Exporterna och result.json hamnar i iterationer/<name>/.
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXPORT = HERE.parent
BATCH = Path(os.environ.get("LOCALAPPDATA", "")) / "RevitBatchProcessor" / "BatchRvt.exe"

ENTITIES = ["IfcBuildingElementProxy", "IfcBeam", "IfcColumn", "IfcCovering", "IfcCurtainWall",
            "IfcDiscreteAccessory", "IfcDoor", "IfcElectricAppliance", "IfcFastener", "IfcFurniture",
            "IfcFurnishingElement", "IfcMember", "IfcPipeFitting", "IfcPipeSegment", "IfcPlate", "IfcRailing",
            "IfcRoof", "IfcSanitaryTerminal", "IfcSlab", "IfcStair", "IfcStairFlight", "IfcSystemFurnitureElement",
            "IfcTransportElement", "IfcValve", "IfcWall", "IfcWallStandardCase", "IfcWindow"]

# [IFC-egenskap, BuiltInParameter-id eller None, Revit-parameternamn]. Samma kontrakt som BIP-steg2.txt; mallen
# tillåter en källa per egenskap, så StoreyName tar Base Constraint (fallback till Level finns bara i txt-filen).
MAPPINGS = [
    ["TypeID", -1001405, "Type Mark"],
    ["TypeDescription", -1010103, "Description"],
    ["BSABe", -1140422, "Keynote"],
    ["BSABwr", -1002500, "Assembly Code"],
    ["StatusConstruction", -1012100, "Phase Created"],
    ["StoreyName", -1001107, "Base Constraint"],
    ["Appartment", None, "IFC - Lägenhetsnummer"],
    ["Material", None, "Material"],
    ["FireRating", -1001206, "Fire Rating"],
    ["Manufacturer", -1010108, "Manufacturer"],
    ["ProductName", -1010109, "Model"],
    ["MMI", None, "MMI"],
    ["LotNumberID", None, "LotNumberID"],
    ["type name id", -1001405, "Type Mark"],
    ["BSAB 96", -1140422, "Keynote"],
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--rvt", type=Path, required=True)
    ap.add_argument("--stage", type=Path, required=True, help="tom mapp för rvt-kopian och RBP-loggar")
    ap.add_argument("--variants", default="klassisk",
                    help="klassisk (BIP-steg2.txt, fungerar) och/eller mall (IFCParameterTemplate, ger ingen BIP i 26.4)")
    ap.add_argument("--timeout-min", type=int, default=60)
    args = ap.parse_args()

    if args.stage.exists() and any(args.stage.iterdir()):
        sys.exit(f"--stage måste vara tom: {args.stage}")
    args.stage.mkdir(parents=True, exist_ok=True)
    rvt = args.stage / args.rvt.name
    shutil.copyfile(args.rvt, rvt)
    out_dir = EXPORT / "iterationer" / args.name
    out_dir.mkdir(parents=True, exist_ok=True)

    cfg = {
        "out_dir": str(out_dir),
        "file_stem": args.rvt.stem + "_Hus2",
        "view": "Export - Hus 2",
        "template": "Export - Hus 2",
        "shared_parameters": str(EXPORT / "BIM2BOM-steg2-SharedParameters.txt"),
        "example_values": str(EXPORT / "exempelvarden.json"),
        "psets_file": str(EXPORT / "BIP-steg2.txt"),
        "mmi": "375",
        "entities": ENTITIES,
        "mappings": MAPPINGS,
        "variants": args.variants.split(","),
    }
    (args.stage / "rbp-config.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=1), encoding="utf-8")
    (args.stage / "files.txt").write_text(str(rvt) + "\n", encoding="utf-8")
    (args.stage / "log").mkdir(exist_ok=True)

    cmd = [str(BATCH), "--file_list", str(args.stage / "files.txt"),
           "--task_script", str(HERE / "bim2bom_ifc_export_task.py"),
           "--task_data", str(args.stage / "rbp-config.json"),
           "--revit_version", "2026", "--per_file_timeout", str(args.timeout_min),
           "--log_folder", str(args.stage / "log")]
    print(" ".join(f'"{c}"' if " " in c else c for c in cmd), flush=True)
    t0 = time.time()
    proc = subprocess.run(cmd)
    print(f"BatchRvt avslutade med {proc.returncode} efter {time.time() - t0:.0f} s", flush=True)
    result = out_dir / "result.json"
    print(result.read_text(encoding="utf-8") if result.exists() else "ingen result.json skrevs")
    sys.exit(proc.returncode)


if __name__ == "__main__":
    main()
