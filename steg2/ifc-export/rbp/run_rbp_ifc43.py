"""Kör IFC 4.3-exporten av SBUF-modellen Hus 2 med Revit Batch Processor (Revit 2027, Revits egen IFC-export).

    python steg2/ifc-export/rbp/run_rbp_ifc43.py --name 005-ifc43 --rvt "<A-40-V-00.rvt>" --stage <tom mapp>
    python steg2/ifc-export/rbp/run_rbp_ifc43.py --name 005-ifc43 --print-config   # bara konfigurationen

Kopierar rvt-filen till --stage (RBP öppnar kopian, originalet rörs inte), skriver rbp-config.json och files.txt,
startar BatchRvt.exe och väntar. Exporterna och result.json hamnar i iterationer/<name>/.
Samma konfiguration kan provköras i en öppen Revit-session via pyRevit-MCP (bim2bom_ifc43.apply_changes, rollback).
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

TF_CATS = ["Walls", "Windows", "Floors", "GenericModel", "StructuralColumns"]

# Shared parameters som binds i transaktionen. GUID:n är fasta så att exporterna går att jämföra.
# MMI och LotNumberID har samma GUID som i BIM2BOM-steg2-SharedParameters.txt (iteration 004).
PARAMETERS = [
    {"name": "MMI", "guid": "65b8573b-1e13-4f3d-835b-f8566502c4b1", "binding": "instance", "categories": "model",
     "description": "Ä1. Modell Mognads Index, BIP.MMI"},
    {"name": "LotNumberID", "guid": "9911f41c-6818-47f4-bbd4-570aa0b870b8", "binding": "instance", "categories": "model",
     "description": "Ä2. Inköpspaket, BIP.LotNumberID (etikett)"},
    {"name": "AcousticRating", "guid": "09eb9b26-1e52-469f-b748-abe10b3f3b1a", "binding": "type", "categories": TF_CATS,
     "description": "Ä8. Pset_<Klass>Common.AcousticRating"},
    {"name": "ThermalTransmittance", "guid": "477aea54-e72a-4213-8d26-5b0059d6d7f2", "spec": "htc", "binding": "type",
     "categories": ["Walls", "Windows"], "description": "Ä8. Pset_<Klass>Common.ThermalTransmittance, W/(m²·K)"},
    {"name": "FireRating", "guid": "a6ad0b33-4137-4c95-8ccb-70f2f714c25e", "binding": "type",
     "categories": ["Windows", "Floors", "GenericModel", "StructuralColumns"],
     "description": "Ä8. Pset_<Klass>Common.FireRating för kategorier utan inbyggd Fire Rating"},
    {"name": "IfcObjectType", "guid": "17cc357d-f2c9-446b-9f94-9e7bb5a5333a", "binding": "type", "categories": ["GenericModel"],
     "description": "Ä11. ObjectType när PredefinedType = USERDEFINED (droppbleck)"},
    {"name": "IfcElementType[Type]", "guid": "817252cc-be0a-482a-85ef-dd5072f5d8f2", "binding": "type", "categories": ["GenericModel"],
     "description": "Ä11. ElementType på typen när PredefinedType = USERDEFINED (droppbleck)"},
    {"name": "ClassificationCode(6)", "guid": "db9d5ab9-f62b-40b2-949a-e9419f8d933c", "binding": "type", "categories": TF_CATS,
     "description": "Ä12. SE:BSAB byggdel (Keynote)"},
    {"name": "ClassificationCode(7)", "guid": "393c9c29-c462-4da9-b7a7-a6938804bef3", "binding": "type", "categories": TF_CATS,
     "description": "Ä12. SE:BSAB produktionsresultat 1 (Assembly Code)"},
    {"name": "ClassificationCode(8)", "guid": "1e339db5-61a4-449b-bf07-3b95c5c64b60", "binding": "type", "categories": TF_CATS,
     "description": "Ä12. SE:BSAB produktionsresultat 2"},
    {"name": "ClassificationCode(9)", "guid": "dd5c67f7-3864-4704-b306-1aad1b91e21b", "binding": "type", "categories": TF_CATS,
     "description": "Ä12. SE:BSAB produktionsresultat 3"},
]

# Ä11. PredefinedType per typprefix (första träff gäller).
PREDEFINED = [
    ["FO", "WINDOW"], ["FF", "WINDOW"], ["FD", "WINDOW"],
    ["DPB", "USERDEFINED"],       # IfcCoveringTypeEnum saknar droppbleck: USERDEFINED + ObjectType FLASHING (interim)
    ["ISO", "INSULATION"],
    ["IVB", "SOLIDWALL"], ["IV", "PARTITIONING"], ["YVB", "SOLIDWALL"],
    ["PB", "COLUMN"],
    ["LP", "FLOOR"], ["BJL", "FLOOR"],
]

VARIANTS = {
    # Den sparade exportinställningen i modellen (exportdialogen), med våra pset- och mappningsfiler.
    "inst": {"name": "IFC4X3RV_inst", "version": None, "psets": "inställning"},
    "inst43": {"name": "IFC4X3_inst", "version": "IFC4x3", "psets": "inställning"},
    "ifc43": {"name": "IFC4X3", "version": "IFC4x3", "psets": "fil"},
    "ifc43mall": {"name": "IFC4X3_mall", "version": "IFC4x3", "psets": "mall"},
    "ifc43rv": {"name": "IFC4X3RV", "version": "IFC4x3RV", "psets": "fil"},
    "ifc4rv": {"name": "IFC4RV", "version": "IFC4RV", "psets": "fil"},
}


def config(name, variants, stage):
    out_dir = EXPORT / "iterationer" / name
    return {
        "out_dir": str(out_dir),
        "module_dir": str(HERE),
        "file_stem": "A-40-V-00_Hus2",
        "view": "Export - Hus 2",
        "shared_parameters_out": str((stage or out_dir) / "BIM2BOM-steg2-ifc43-SharedParameters.txt"),
        "example_values": str(EXPORT / "exempelvarden.json"),
        "example_values_ifc43": str(EXPORT / "exempelvarden-ifc43.json"),
        "psets_file": str(EXPORT / "BIM2BOM-steg2-ifc43.txt"),
        "mmi": "375",
        "parameters": PARAMETERS,
        "phase_rename": ["Nytt", "NEW"],
        "status_parameter": "Phase Created",
        "type_mark_parameter": "Type Mark",
        "reference_psets": ["Pset_WallCommon", "Pset_WindowCommon", "Pset_CoveringCommon", "Pset_ColumnCommon",
                            "Pset_SlabCommon"],
        "predefined_types": PREDEFINED,
        "userdefined_types": {"DPB": "FLASHING"},
        "userdefined_parameters": ["IfcObjectType", "IfcElementType[Type]"],
        "bip_properties": ["LotNumberID", "MMI"],
        "bip_mappings": [["LotNumberID", "LotNumberID"], ["MMI", "MMI"], ["TypeID", "Type Mark"]],
        "bip_entities": bip_entities(),
        "parameter_template": "BIM2BOM steg 2 IFC 4.3",
        # Ä15: Pset_ColumnCommon.Reference gav pelarna typnamnet (015-017). 018 tog bort den i exporttransaktionen.
        # Sedan 019 är den borttagen i modellens mall, så skriptet behöver inte göra det (True = ta bort ändå).
        "remove_common_reference": False,
        "export_configuration": "BIM2BOM steg 2 IFC 4.3",
        "mapping_file": str(EXPORT / "BIM2BOM-steg2-ifc43-parametermappning.txt"),
        "ifc_export_dll": r"C:\Program Files\Autodesk\Revit 2027\Revit.IFC.Export.dll",
        "bsab_prefix": "[SE:BSAB]",
        "classification_parameters": ["ClassificationCode(6)", "ClassificationCode(7)", "ClassificationCode(8)",
                                      "ClassificationCode(9)"],
        "clear_assembly_code": True,
        "load_bearing_types": ["LP01", "BJL01", "BJL02"],
        "exterior_types": ["LP01"],
        "variants": [VARIANTS[v] for v in variants],
        # exportören läser sessionsmallen bara när legacy-mappningen (pset-fil) är av
        "extra_options": {"UseLegacyParameterMapping": "true", "ExportUserDefinedParameterMapping": "true",
                          "ExportUserDefinedParameterMappingFileName": str(EXPORT / "BIM2BOM-steg2-ifc43-parametermappning.txt")},
    }


def bip_entities():
    """IFC-klasserna för BIP, samma lista som i pset-filen (en källa)."""
    for line in (EXPORT / "BIM2BOM-steg2-ifc43.txt").read_text(encoding="utf-8").splitlines():
        if line.startswith("PropertySet:"):
            return [c.strip() for c in line.split("\t")[-1].split(",") if c.strip()]
    raise SystemExit("PropertySet-raden saknas i BIM2BOM-steg2-ifc43.txt")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--rvt", type=Path)
    ap.add_argument("--stage", type=Path, help="tom mapp för rvt-kopian och RBP-loggar")
    ap.add_argument("--variants", default="ifc43,ifc4rv", help="ifc43, ifc43rv och/eller ifc4rv")
    ap.add_argument("--revit-version", default="2027")
    ap.add_argument("--timeout-min", type=int, default=60)
    ap.add_argument("--print-config", action="store_true")
    ap.add_argument("--apply", action="store_true",
                    help="gör Ä1-Ä2 och Ä8 ff i RBP-sessionen och rulla tillbaka (provkörning). Standard: modellen "
                         "är redan ändrad i livesessionen och sparad, RBP exporterar bara")
    args = ap.parse_args()

    cfg = config(args.name, args.variants.split(","), args.stage)
    cfg["apply_changes"] = args.apply
    if args.print_config:
        print(json.dumps(cfg, ensure_ascii=False, indent=1))
        return
    if args.stage.exists() and any(args.stage.iterdir()):
        sys.exit(f"--stage måste vara tom: {args.stage}")
    args.stage.mkdir(parents=True, exist_ok=True)
    rvt = args.stage / args.rvt.name
    shutil.copyfile(args.rvt, rvt)
    Path(cfg["out_dir"]).mkdir(parents=True, exist_ok=True)
    (args.stage / "rbp-config.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=1), encoding="utf-8")
    (args.stage / "files.txt").write_text(str(rvt) + "\n", encoding="utf-8")
    (args.stage / "log").mkdir(exist_ok=True)

    cmd = [str(BATCH), "--file_list", str(args.stage / "files.txt"),
           "--task_script", str(HERE / "bim2bom_ifc43_export_task.py"),
           "--task_data", str(args.stage / "rbp-config.json"),
           "--revit_version", args.revit_version, "--detach", "--worksets", "open_all", "--per_file_timeout", str(args.timeout_min),
           "--log_folder", str(args.stage / "log")]
    print(" ".join(f'"{c}"' if " " in c else c for c in cmd), flush=True)
    t0 = time.time()
    proc = subprocess.run(cmd)
    print(f"BatchRvt avslutade med {proc.returncode} efter {time.time() - t0:.0f} s", flush=True)
    shared = args.stage / "BIM2BOM-steg2-ifc43-SharedParameters.txt"
    if args.apply and shared.exists():
        shutil.copyfile(shared, EXPORT / shared.name)
    result = Path(cfg["out_dir"]) / "result.json"
    print(result.read_text(encoding="utf-8") if result.exists() else "ingen result.json skrevs")
    sys.exit(proc.returncode)


if __name__ == "__main__":
    main()
