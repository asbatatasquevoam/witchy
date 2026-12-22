#!/usr/bin/env python3
"""
Add complete CBBE BodySlide support (.osp, .osd, SliderGroups, SliderPresets)
for all 14 outfits inside witchy_v02/items/ and package v0.2.1 ZIPs.
"""
import pathlib
import shutil
import struct
import sys
import xml.etree.ElementTree as ET
import zipfile
import numpy as np

SCRATCH = pathlib.Path(r"C:\Users\cesar\.gemini\antigravity\brain\d41574ab-e08a-4526-a3ff-7a7cf71121d0\scratch")
sys.path.insert(0, str(SCRATCH))
import convert_assets as ca
import build_v01_beta as bv

REPO = SCRATCH / "witchy_v02"
WS = pathlib.Path(r"C:\Users\cesar\Desktop\Mod da Princesa")
ITEMS = REPO / "items"
MOD1 = REPO / "mod1_appearance_body"


def main():
    cbbe_verts, _, _, _ = bv.extract_cbbe_physics_reference()

    # Load ALL CBBE sliders (including every slider used by Acalypha - Original Proportions + seam sliders!)
    slider_names = [
        "7B Upper", "7B Lower",
        "Breasts", "BreastsSmall", "BreastsSH", "BreastHeight", "BreastCleavage",
        "BreastGravity2", "BreastWidth", "BreastsTogether", "BreastFlatness2",
        "Waist", "BigTorso", "RibsProminence", "Belly", "BigBelly", "BackArch",
        "Hips", "HipBone", "Butt", "ButtSmall", "BigButt", "AppleCheeks",
        "Thighs", "SlimThighs", "Legs", "ChubbyLegs", "MuscleLegs",
        "Arms", "ChubbyArms", "MuscleArms", "ShoulderWidth", "ShoulderSmooth",
        "NeckSeam", "WristSize", "AnkleSize", "VanillaSSEHi", "VanillaSSELo",
    ]
    raw_sliders = bv.load_cbbe_osd(slider_names)
    dense_sliders = {}
    for sl_name, (s_idx, s_d) in raw_sliders.items():
        arr = np.zeros((len(cbbe_verts), 3), dtype=np.float32)
        arr[s_idx] = s_d
        dense_sliders[sl_name] = arr

    bs_root = ITEMS / "CalienteTools" / "BodySlide"
    if bs_root.exists():
        shutil.rmtree(bs_root)
    shapedata = bs_root / "ShapeData" / "AcalyphaItems"
    shapedata.mkdir(parents=True, exist_ok=True)

    # All 14 outfit pieces in items/meshes/KNMPlayable/armor1..3/
    # (DisplayName, src_rel, out_path, out_base, gen_weights)
    outfit_sets = [
        ("Acalypha Items - Wild Witch Torso",         "meshes/KNMPlayable/armor1/WWTorso_1.nif",           r"meshes\KNMPlayable\armor1", "WWTorso",           True),
        ("Acalypha Items - Wild Witch Skirt",         "meshes/KNMPlayable/armor1/WWSkirt_1.nif",           r"meshes\KNMPlayable\armor1", "WWSkirt",           True),
        ("Acalypha Items - Wild Witch Gauntlets",     "meshes/KNMPlayable/armor1/gauntlets_1.nif",         r"meshes\KNMPlayable\armor1", "gauntlets",         True),
        ("Acalypha Items - Wild Witch Boots",         "meshes/KNMPlayable/armor1/WWBoots_1.nif",           r"meshes\KNMPlayable\armor1", "WWBoots",           True),
        ("Acalypha Items - Scarlet Dawn Boots",       "meshes/KNMPlayable/armor1/scarletdawn_boots_1.nif", r"meshes\KNMPlayable\armor1", "scarletdawn_boots", True),
        ("Acalypha Items - Fur Hood",                 "meshes/KNMPlayable/armor1/HHHoodOn_1.nif",          r"meshes\KNMPlayable\armor1", "HHHoodOn",          True),
        ("Acalypha Items - Wild Witch Cloak",         "meshes/KNMPlayable/armor1/cloak.nif",               r"meshes\KNMPlayable\armor1", "cloak",             False),
        ("Acalypha Items - Shoulder Cape",            "meshes/KNMPlayable/armor1/shouldercape.nif",        r"meshes\KNMPlayable\armor1", "shouldercape",      False),
        ("Acalypha Items - Hooded Robe Chest",        "meshes/KNMPlayable/armor2/HHChest_1.nif",           r"meshes\KNMPlayable\armor2", "HHChest",           True),
        ("Acalypha Items - Fur Mantle",               "meshes/KNMPlayable/armor2/comfyknight_1.nif",       r"meshes\KNMPlayable\armor2", "comfyknight",       True),
        ("Acalypha Items - Brown Stockings",          "meshes/KNMPlayable/armor2/BrownStockings_1.nif",    r"meshes\KNMPlayable\armor2", "BrownStockings",    True),
        ("Acalypha Items - Dark Feathers Top",        "meshes/KNMPlayable/armor3/Sis_1.nif",               r"meshes\KNMPlayable\armor3", "Sis",               True),
        ("Acalypha Items - Dark Feathers Split Skirt","meshes/KNMPlayable/armor3/LIGHT_T1_TORSO_1.nif",    r"meshes\KNMPlayable\armor3", "LIGHT_T1_TORSO",    True),
        ("Acalypha Items - Dark Feathers Mantle",     "meshes/KNMPlayable/armor3/Heavy_T1__Cloak_1.nif",   r"meshes\KNMPlayable\armor3", "Heavy_T1__Cloak",   True),
    ]

    seam_default_100 = {"NeckSeam", "WristSize", "AnkleSize"}
    osp_root = ET.Element("SliderSetInfo", {"version": "1"})
    members = []

    for set_name, rel_nif, out_path, out_base, gen_w in outfit_sets:
        src_nif = ITEMS / rel_nif
        sd_nif = shapedata / f"{out_base}.nif"
        sd_osd = shapedata / f"{out_base}.osd"
        shutil.copy2(src_nif, sd_nif)

        # Ensure EVERY BSTriShape in sd_nif is included in <Shape>, and project CBBE sliders into .osd
        n = ca.NifFile(sd_nif)
        all_shapes = [n.strings[struct.unpack_from("<i", bd, 0)[0]] for bt, bd in n.blocks if bt == "BSTriShape"]
        _, avail = bv.generate_osd_for_nif(sd_nif, sd_osd, cbbe_verts, dense_sliders)

        members.append(set_name)
        ss_el = ET.SubElement(osp_root, "SliderSet", {"name": set_name})
        ET.SubElement(ss_el, "DataFolder").text = "AcalyphaItems"
        ET.SubElement(ss_el, "SourceFile").text = f"{out_base}.nif"
        ET.SubElement(ss_el, "OutputPath").text = out_path
        of_el = ET.SubElement(ss_el, "OutputFile", {"GenWeights": "true" if gen_w else "false"})
        of_el.text = out_base

        for sn in all_shapes:
            sh_el = ET.SubElement(ss_el, "Shape", {"target": sn})
            sh_el.text = sn

        for sl_name in sorted(dense_sliders.keys()):
            datas = [sn for sn in all_shapes if f"{sn}{sl_name}" in avail]
            if not datas:
                continue
            sm = "100" if (sl_name in seam_default_100 and gen_w) else "0"
            sl_el = ET.SubElement(ss_el, "Slider", {"name": sl_name, "invert": "false", "small": sm, "big": "0"})
            for sn in datas:
                bname = f"{sn}{sl_name}"
                d_el = ET.SubElement(sl_el, "Data", {"name": bname, "target": sn, "local": "true"})
                d_el.text = f"{out_base}.osd\\{bname}"

    (bs_root / "SliderSets").mkdir(parents=True, exist_ok=True)
    ET.indent(osp_root, space="    ")
    ET.ElementTree(osp_root).write(
        bs_root / "SliderSets" / "Acalypha - Items (CBBE BodySlide).osp",
        encoding="utf-8", xml_declaration=True,
    )

    # SliderGroups
    (bs_root / "SliderGroups").mkdir(parents=True, exist_ok=True)
    sg_root = ET.Element("SliderGroups")
    for grp in ("Acalypha Items", "Acalypha Outfits", "CBBE"):
        g_el = ET.SubElement(sg_root, "Group", {"name": grp})
        for m in members:
            ET.SubElement(g_el, "Member", {"name": m})
    ET.indent(sg_root, space="    ")
    ET.ElementTree(sg_root).write(
        bs_root / "SliderGroups" / "Acalypha Items.xml",
        encoding="utf-8", xml_declaration=True,
    )

    # Add <Group name="Acalypha Items"/> to Mod 1's preset and copy into items/ SliderPresets too!
    preset_p = MOD1 / "00_Core/CalienteTools/BodySlide/SliderPresets/Acalypha - Original Proportions (CBBE).xml"
    ptxt = preset_p.read_text(encoding="utf-8")
    if 'name="Acalypha Items"' not in ptxt:
        ptxt = ptxt.replace(
            '<Group name="Acalypha Outfits"/>',
            '<Group name="Acalypha Items"/>\n        <Group name="Acalypha Outfits"/>'
        )
        preset_p.write_text(ptxt, encoding="utf-8")
    (bs_root / "SliderPresets").mkdir(parents=True, exist_ok=True)
    shutil.copy2(preset_p, bs_root / "SliderPresets" / "Acalypha - Original Proportions (CBBE).xml")

    # Update Mod 1 FOMOD version metadata to 0.2.1
    for fn in ("fomod/info.xml", "fomod/ModuleConfig.xml"):
        fp = MOD1 / fn
        fp.write_text(fp.read_text(encoding="utf-8").replace("0.2.0-beta", "0.2.1"), encoding="utf-8")

    # Verify all generated OSP/OSD/XML cleanly
    osp_chk = ET.parse(bs_root / "SliderSets/Acalypha - Items (CBBE BodySlide).osp").getroot()
    ET.parse(bs_root / "SliderGroups/Acalypha Items.xml")
    ET.parse(bs_root / "SliderPresets/Acalypha - Original Proportions (CBBE).xml")
    for ss in osp_chk.findall("SliderSet"):
        sf = ss.find("SourceFile").text
        osd_p = shapedata / (pathlib.Path(sf).stem + ".osd")
        raw = osd_p.read_bytes()
        assert raw[:4] == b"\x00DSO"
        ver, nd = struct.unpack_from("<II", raw, 4)
        q = 12; bnames = set()
        for _ in range(nd):
            sl = raw[q]; q += 1
            bn = raw[q:q+sl].decode("latin1"); q += sl
            cnt, = struct.unpack_from("<H", raw, q); q += 2 + cnt * 14
            bnames.add(bn)
        assert q == len(raw), f"OSD EOF mismatch {osd_p.name}"
        for d_el in ss.iter("Data"):
            assert d_el.attrib["name"] in bnames, f"Missing OSD block {d_el.attrib['name']}"
    print(f"[OK] Generated & verified CBBE BodySlide project for all {len(members)} outfits ({len(dense_sliders)} CBBE sliders)")

    # Pack both v0.2.1 ZIPs cleanly into workspace
    def pack_dir(src_dir: pathlib.Path, out_zip: pathlib.Path):
        if out_zip.exists():
            out_zip.unlink()
        with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
            for f in sorted(src_dir.rglob("*")):
                if f.is_file():
                    zf.write(f, f.relative_to(src_dir).as_posix())
        with zipfile.ZipFile(out_zip, "r") as zf:
            assert zf.testzip() is None
        print(f"[OK] Packed & verified {out_zip.name} ({out_zip.stat().st_size/1048576:.2f} MB)")

    pack_dir(MOD1, WS / "Acalypha - 1. Appearance and Body (CBBE BodySlide) v0.2.1.zip")
    pack_dir(ITEMS, WS / "Acalypha - 2. Items (CBBE BodySlide) v0.2.1.zip")


if __name__ == "__main__":
    main()
