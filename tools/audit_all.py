#!/usr/bin/env python3
"""Deep end-to-end audit of Mod 1 and Mod 2 (BodySlide OSP/OSD, presets, textures, ESPs, shared parity)."""
import json
import pathlib
import struct
import sys
import xml.etree.ElementTree as ET

SCRATCH = pathlib.Path(r"C:\Users\cesar\.gemini\antigravity\brain\d41574ab-e08a-4526-a3ff-7a7cf71121d0\scratch")
sys.path.insert(0, str(SCRATCH))
import convert_assets as ca
import esp_lib as el

ST1 = SCRATCH / "staging_split_mod1"
ST2 = SCRATCH / "staging_split_mod2"


def main():
    print("=== 1. CHECK Acalypha - Body (CBBE).osp vs ShapeData ===")
    osp1 = ET.parse(ST1 / "00_Core/CalienteTools/BodySlide/SliderSets/Acalypha - Body (CBBE).osp").getroot()
    for ss in osp1.findall("SliderSet"):
        nm = ss.attrib["name"]
        df = ss.find("DataFolder").text
        sf = ss.find("SourceFile").text
        shs = [(s.attrib.get("target"), s.text) for s in ss.findall("Shape")]
        print(f"  {nm}: DataFolder={df} SourceFile={sf} Shapes={shs}")
    hn = ca.NifFile(ST1 / "00_Core/CalienteTools/BodySlide/ShapeData/AcalyphaBody/AcalyphaHandsNails.nif")
    hn_shapes = [hn.strings[struct.unpack_from("<i", bd, 0)[0]] for bt, bd in hn.blocks if bt == "BSTriShape"]
    print("  Actual shapes in AcalyphaHandsNails.nif:", hn_shapes)

    print("\n=== 2. CHECK WITCH RACEMENU PRESET ===")
    presets = ST1 / "00_Core/SKSE/Plugins/CharGen/Presets"
    jp = presets / "Witch.jslot"
    if list(presets.glob("*.jslot")) != [jp]:
        raise ValueError("Expected only Witch.jslot in the RaceMenu presets folder")
    jd = json.loads(jp.read_text(encoding="utf-8"))
    act = jd["actor"]
    active_tints = [(t["index"], hex(t["color"]), pathlib.Path(t["texture"]).name)
                    for t in jd["tintInfo"] if (t["color"] >> 24) > 0]
    print(f"  {jp.name}: hairColor=0x{act['hairColor']:06X} weight={act['weight']} active_tints={len(active_tints)}")
    for at in active_tints:
        print("    ", at)

    print("\n=== 3. CHECK TEXTURE CLOSURE IN MOD 1 & MOD 2 NIFS ===")
    for lbl, core in (("Mod1", ST1 / "00_Core"), ("Mod2", ST2)):
        files_l = {f.relative_to(core).as_posix().replace("/", "\\").lower() for f in core.rglob("*") if f.is_file()}
        missing_tx = set()
        for npth in core.rglob("*.nif"):
            n = ca.NifFile(npth)
            for bt, bd in n.blocks:
                if bt == "BSShaderTextureSet":
                    for t in ca.parse_texset(bd):
                        if not t:
                            continue
                        tl = t.replace("/", "\\").lstrip("\\").lower()
                        if not tl.startswith("textures\\"):
                            tl = "textures\\" + tl
                        if tl.startswith("textures\\acalypha_player\\") and tl not in files_l:
                            missing_tx.add((npth.relative_to(core).as_posix(), tl))
        print(f"  {lbl} missing internal textures: {len(missing_tx)}")
        for m in sorted(missing_tx)[:10]:
            print("    MISSING:", m)

    print("\n=== 4. CHECK MOD 1 vs MOD 2 SHARED BODY FILES PARITY ===")
    mismatches = []
    for rel in [
        "meshes/acalypha_player/body/femalebody_0.nif",
        "meshes/acalypha_player/body/femalebody_1.nif",
        "meshes/acalypha_player/body/femalehands_0.nif",
        "meshes/acalypha_player/body/femalehands_1.nif",
        "meshes/acalypha_player/body/femalefeet_0.nif",
        "meshes/acalypha_player/body/femalefeet_1.nif",
        "textures/acalypha_player/body/femalebody_1.dds",
        "textures/acalypha_player/body/femalebody_1_msn.dds",
        "textures/acalypha_player/body/femalehands_1.dds",
        "textures/acalypha_player/body/witchnails4.dds",
    ]:
        if (ST1 / "00_Core" / rel).read_bytes() != (ST2 / rel).read_bytes():
            mismatches.append(rel)
    print("  Mod1 vs Mod2 shared file mismatches:", mismatches)

    print("\n=== 5. CHECK MOD 2 OSP SHAPES COVERAGE ===")
    osp2 = ET.parse(ST2 / "CalienteTools/BodySlide/SliderSets/Acalypha - Outfits (CBBE BodySlide).osp").getroot()
    missing_osp_shapes = []
    for ss in osp2.findall("SliderSet"):
        df = ss.find("DataFolder").text
        if df == "CBBE":
            continue
        sf = ss.find("SourceFile").text
        osp_sh = {s.text for s in ss.findall("Shape")}
        nn = ca.NifFile(ST2 / "CalienteTools/BodySlide/ShapeData" / df / sf)
        nif_sh = {nn.strings[struct.unpack_from("<i", bd, 0)[0]] for bt, bd in nn.blocks if bt == "BSTriShape"}
        diff = nif_sh - osp_sh
        if diff:
            missing_osp_shapes.append((ss.attrib["name"], diff))
    print("  Mod2 OSP missing NIF shapes:", missing_osp_shapes)

    print("\n=== 6. CHECK ESP ASSET CLOSURE (MOD 1 & MOD 2) ===")
    for lbl, esp_p, core in (
        ("Mod1 Player", ST1 / "01_PlayerBody/AcalyphaAppearance.esp", ST1 / "00_Core"),
        ("Mod1 Coop",   ST1 / "02_CoopMode/AcalyphaAppearance.esp",   ST1 / "00_Core"),
        ("Mod2 Gear",   ST2 / "AcalyphaGear.esp",                     ST2),
    ):
        files_l = {f.relative_to(core).as_posix().replace("/", "\\").lower() for f in core.rglob("*") if f.is_file()}
        recs = el.read_records(esp_p)
        miss = []
        for rt, fid, fl, fv, subs in recs:
            if rt == "TXST":
                for k, v in subs:
                    if k.startswith("TX"):
                        tp = v.rstrip(b"\x00").decode("latin1").replace("/", "\\").lstrip("\\").lower()
                        if not tp.startswith("textures\\"):
                            tp = "textures\\" + tp
                        if tp.startswith("textures\\acalypha_player\\") and tp not in files_l:
                            miss.append((rt, hex(fid), k, tp))
            elif rt in ("HDPT", "ARMA", "STAT", "MISC"):
                for k, v in subs:
                    if k in ("MODL", "MOD3") and len(v) > 4:
                        mp = v.rstrip(b"\x00").decode("latin1").replace("/", "\\").lstrip("\\").lower()
                        if mp.startswith("acalypha_player\\") and ("meshes\\" + mp) not in files_l:
                            miss.append((rt, hex(fid), k, mp))
        print(f"  {lbl}: {len(recs)} records, missing assets={len(miss)}")
        for m in miss[:10]:
            print("    MISSING:", m)


if __name__ == "__main__":
    main()
