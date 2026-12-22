#!/usr/bin/env python3
"""Verify both independent CBBE + BodySlide mods (Mod 1 + Mod 2)."""
import pathlib
import struct
import sys
import xml.etree.ElementTree as ET
import zipfile
import numpy as np

SCRATCH = pathlib.Path(r"C:\Users\cesar\.gemini\antigravity\brain\d41574ab-e08a-4526-a3ff-7a7cf71121d0\scratch")
sys.path.insert(0, str(SCRATCH))
import convert_assets as ca

WS = pathlib.Path(r"C:\Users\cesar\Desktop\Mod da Princesa")
ZIP1 = WS / "Acalypha - 1. Appearance and Body (CBBE BodySlide) v0.1.13-beta.zip"
ZIP2 = WS / "Acalypha - 2. Outfits and Spells (CBBE BodySlide) v0.1.13-beta.zip"
ST1 = SCRATCH / "staging_split_mod1"
ST2 = SCRATCH / "staging_split_mod2"
ERRS = []


def check_nifs(stage: pathlib.Path, phys_root: pathlib.Path, label: str):
    nifs = sorted(stage.rglob("*.nif"))
    smp_cnt = 0
    for p in nifs:
        n = ca.NifFile(p)
        nodes = set()
        shapes = set()
        xml_rel = None
        for idx, (bt, bd) in enumerate(n.blocks):
            if bt in ("NiTriStrips", "NiTriStripsData"):
                ERRS.append(f"{label}: NiTriStrips in {p.relative_to(stage)}")
            elif bt == "NiNode":
                ni, = struct.unpack_from("<i", bd, 0)
                if 0 <= ni < len(n.strings):
                    nodes.add(n.strings[ni])
            elif bt in ("BSTriShape", "BSDynamicTriShape"):
                ni, = struct.unpack_from("<i", bd, 0)
                if 0 <= ni < len(n.strings):
                    shapes.add(n.strings[ni])
            elif bt == "NiStringExtraData":
                ni, vi = struct.unpack_from("<ii", bd, 0)
                if "HDT" in n.strings[ni]:
                    xml_rel = n.strings[vi]
            elif bt == "NiSkinPartition" and n.bs_version == 100:
                nparts, dsize, vsize, vdesc = struct.unpack_from("<IIIQ", bd, 0)
                b3 = (vdesc >> 24) & 0xFF
                skin_off = ((b3 >> 4) & 0xF) * 4
                nverts = dsize // vsize if vsize else 0
                q = 20 + dsize
                for pi in range(nparts):
                    nv, nt, nb, nst, nwv = struct.unpack_from("<5H", bd, q); q += 10
                    bones = struct.unpack_from(f"<{nb}H", bd, q); q += 2 * nb
                    hvm = bd[q]; q += 1
                    vmap = struct.unpack_from(f"<{nv}H", bd, q) if hvm else None
                    if hvm: q += 2 * nv
                    hvw = bd[q]; q += 1
                    vw = np.frombuffer(bd, dtype="<f4", count=nv * nwv, offset=q).reshape(nv, nwv) if hvw else None
                    if hvw: q += 4 * nv * nwv
                    q += 2 * nst
                    hf = bd[q]; q += 1
                    if hf and nst == 0: q += 6 * nt
                    hbi = bd[q]; q += 1
                    bi = np.frombuffer(bd, dtype=np.uint8, count=nv * nwv, offset=q).reshape(nv, nwv) if hbi else None
                    if hbi: q += nv * nwv
                    q += 10 + 6 * nt
                    if hvw and hbi and skin_off > 0 and nverts > 0:
                        step = max(1, nv // 80)
                        for lv in range(0, nv, step):
                            gv = vmap[lv] if vmap else lv
                            v_bi = bd[20 + gv * vsize + skin_off + 8 : 20 + gv * vsize + skin_off + 12]
                            for k in range(min(4, nwv)):
                                if vw[lv, k] > 1e-4:
                                    lb = int(bi[lv, k])
                                    gb = bones[lb] if lb < nb else 255
                                    if v_bi[k] != gb:
                                        ERRS.append(f"{label}: BoneIdx mismatch {p.relative_to(stage)} blk {idx} p{pi}")
                                        break
        if xml_rel:
            smp_cnt += 1
            xp = phys_root / xml_rel.replace("\\", "/")
            if not xp.exists():
                ERRS.append(f"{label}: Missing SMP XML {xml_rel} for {p.relative_to(stage)}")
            else:
                r = ET.parse(xp).getroot()
                for b in r.findall("bone"):
                    if b.attrib["name"] not in nodes:
                        ERRS.append(f"{label}: Missing SMP bone {b.attrib['name']} in {p.relative_to(stage)}")
                xml_shapes = {s.attrib["name"] for s in list(r.findall("per-triangle-shape")) + list(r.findall("per-vertex-shape"))}
                if not (xml_shapes & shapes):
                    ERRS.append(f"{label}: No matching SMP shape in {p.relative_to(stage)}")
    print(f"[OK] {label}: Verified {len(nifs)} NIFs (SMP checked={smp_cnt})")


def main():
    for zp, lbl in ((ZIP1, "Mod1"), (ZIP2, "Mod2")):
        with zipfile.ZipFile(zp, "r") as zf:
            bad = zf.testzip()
            if bad:
                ERRS.append(f"{lbl}: corrupt zip entry {bad}")
            print(f"[OK] {lbl} ZIP integrity passed ({len(zf.namelist())} files, {zp.stat().st_size/1048576:.2f} MB)")

    check_nifs(ST1, ST1 / "00_Core", "Mod1")
    check_nifs(ST2, ST2, "Mod2")

    # Verify XMLs & OSDs
    ET.parse(ST1 / "fomod/info.xml")
    ET.parse(ST1 / "fomod/ModuleConfig.xml")
    ET.parse(ST1 / "00_Core/CalienteTools/BodySlide/SliderSets/Acalypha - Body (CBBE).osp")
    ET.parse(ST1 / "00_Core/CalienteTools/BodySlide/SliderGroups/Acalypha Body.xml")
    ET.parse(ST1 / "00_Core/CalienteTools/BodySlide/SliderPresets/Acalypha - Original Proportions (CBBE).xml")

    osp2 = ET.parse(ST2 / "CalienteTools/BodySlide/SliderSets/Acalypha - Outfits (CBBE BodySlide).osp").getroot()
    ET.parse(ST2 / "CalienteTools/BodySlide/SliderGroups/Acalypha Outfits.xml")
    for ss in osp2.findall("SliderSet"):
        df = ss.find("DataFolder").text
        if df == "CBBE":
            continue
        sf = ss.find("SourceFile").text
        osd_p = ST2 / "CalienteTools/BodySlide/ShapeData" / df / (pathlib.Path(sf).stem + ".osd")
        raw = osd_p.read_bytes()
        assert raw[:4] == b"\x00DSO"
        ver, nd = struct.unpack_from("<II", raw, 4)
        q = 12
        for _ in range(nd):
            sl = raw[q]; q += 1 + sl
            cnt, = struct.unpack_from("<H", raw, q); q += 2 + cnt * 14
        if q != len(raw):
            ERRS.append(f"Mod2 OSD EOF mismatch: {osd_p.name}")
    print("[OK] All BodySlide OSP/OSD/SliderGroups/Preset and FOMOD XMLs verified")
    print(f"\n=== TOTAL ERRORS: {len(ERRS)} ===")
    for e in ERRS[:20]:
        print("  FAIL:", e)
    sys.exit(1 if ERRS else 0)


if __name__ == "__main__":
    main()
