#!/usr/bin/env python3
"""
Convert Mod 2 (items/ -> AcalyphaItems.esp) to full BHUNP 3BBB BodySlide support (v0.4.2-husband):
  - Includes ALL 14 outfit pieces + internal BHUNP 3BBB Ver 4 body (15 SliderSets total)
  - Carries all 183 official BHUNP 3BBB sliders + extra 'Acalypha - Anti-Clipping Inflate' slider
  - Shifts outfit ShapeData base NIFs into BHUNP zeroed space so 'BHUNP - UNP' (UNP High = 100)
    reconstructs the original UNP outfit geometry with ~0.000 error
  - Pre-builds items/meshes/KNMPlayable/Body/femalebody_0/1.nif in BHUNP 3BBB (UNP Low/High)
    with Acalypha's 4K UNP textures + BodyCollision.xml (updated for 'BaseShape')
  - Live-syncs CalienteTools/, femalebody_0/1.nif, and BodyCollision.xml to MO2 'Acalypha - Gear'
  - Packs & verifies Acalypha - 2. Gear & Outfits (BHUNP BodySlide) v0.4.2-husband.zip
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
import add_items_smp_physics as smp

REPO = SCRATCH / "witchy_v02"
ITEMS = REPO / "items"
BHUNP_BS = pathlib.Path(r"C:\Modding\MO2\mods\Baka Haeun UNP\CalienteTools\BodySlide")
BHUNP_OSP = BHUNP_BS / "SliderSets" / "BHUNP 3BBB Advanced.osp"
BHUNP_NIF = BHUNP_BS / "ShapeData" / "BHUNP 3BBB Advanced" / "BHUNP 3BBB Advanced Ver 4.nif"
BHUNP_OSD = BHUNP_BS / "ShapeData" / "BHUNP 3BBB Advanced" / "BHUNP 3BBB Advanced Ver 4.osd"
MO2_GEAR = pathlib.Path(r"C:\Modding\MO2\mods\Acalypha - Gear")
WS = pathlib.Path(r"C:\Users\cesar\Desktop\Mod da Princesa")

OUTFIT_SETS = [
    ("Acalypha Gear - Wild Witch Torso",         "meshes/KNMPlayable/armor1/WWTorso_1.nif",           r"meshes\KNMPlayable\armor1", "WWTorso",           True),
    ("Acalypha Gear - Wild Witch Skirt",         "meshes/KNMPlayable/armor1/WWSkirt_1.nif",           r"meshes\KNMPlayable\armor1", "WWSkirt",           True),
    ("Acalypha Gear - Wild Witch Gauntlets",     "meshes/KNMPlayable/armor1/gauntlets_1.nif",         r"meshes\KNMPlayable\armor1", "gauntlets",         True),
    ("Acalypha Gear - Wild Witch Boots",         "meshes/KNMPlayable/armor1/WWBoots_1.nif",           r"meshes\KNMPlayable\armor1", "WWBoots",           True),
    ("Acalypha Gear - Scarlet Dawn Boots",       "meshes/KNMPlayable/armor1/scarletdawn_boots_1.nif", r"meshes\KNMPlayable\armor1", "scarletdawn_boots", True),
    ("Acalypha Gear - Fur Hood",                 "meshes/KNMPlayable/armor1/HHHoodOn_1.nif",          r"meshes\KNMPlayable\armor1", "HHHoodOn",          True),
    ("Acalypha Gear - Wild Witch Cloak",         "meshes/KNMPlayable/armor1/cloak.nif",               r"meshes\KNMPlayable\armor1", "cloak",             False),
    ("Acalypha Gear - Shoulder Cape",            "meshes/KNMPlayable/armor1/shouldercape.nif",        r"meshes\KNMPlayable\armor1", "shouldercape",      False),
    ("Acalypha Gear - Shearling Dress (Static)", "meshes/KNMPlayable/armor2/HHChest_1.nif",           r"meshes\KNMPlayable\armor2", "HHChest",           True),
    ("Acalypha Gear - Fur Mantle",               "meshes/KNMPlayable/armor2/comfyknight_1.nif",       r"meshes\KNMPlayable\armor2", "comfyknight",       True),
    ("Acalypha Gear - Brown Stockings",          "meshes/KNMPlayable/armor2/BrownStockings_1.nif",    r"meshes\KNMPlayable\armor2", "BrownStockings",    True),
    ("Acalypha Gear - Witch Top",                "meshes/KNMPlayable/armor3/Sis_1.nif",               r"meshes\KNMPlayable\armor3", "Sis",               True),
    ("Acalypha Gear - Witch Split Skirt",        "meshes/KNMPlayable/armor3/LIGHT_T1_TORSO_1.nif",    r"meshes\KNMPlayable\armor3", "LIGHT_T1_TORSO",    True),
    ("Acalypha Gear - Witch Feathers Mantle",    "meshes/KNMPlayable/armor3/Heavy_T1__Cloak_1.nif",   r"meshes\KNMPlayable\armor3", "Heavy_T1__Cloak",   True),
]

ANTI_CLIP_SLIDER = "Acalypha - Anti-Clipping Inflate"
ANTI_CLIP_MAG = 1.5


def parse_osd(osd_path: pathlib.Path) -> dict:
    """Parse a BodySlide .osd (b'\\x00DSO', ver=1) into {block_name: (vid_uint16, deltas_float32)}."""
    b = osd_path.read_bytes()
    assert b[:4] == b"\x00DSO", f"Bad OSD magic in {osd_path}: {b[:4]!r}"
    ver, count = struct.unpack_from("<II", b, 4)
    assert ver == 1, f"Unsupported OSD version {ver}"
    pos = 12
    blocks = {}
    dtype = np.dtype([("vid", "<u2"), ("dx", "<f4"), ("dy", "<f4"), ("dz", "<f4")])
    for _ in range(count):
        nl = b[pos]; pos += 1
        nm = b[pos:pos + nl].decode("latin1"); pos += nl
        nd, = struct.unpack_from("<H", b, pos); pos += 2
        arr = np.frombuffer(b, dtype=dtype, count=nd, offset=pos).copy()
        pos += nd * 14
        deltas = np.stack([arr["dx"], arr["dy"], arr["dz"]], axis=1).astype(np.float32)
        blocks[nm] = (arr["vid"], deltas)
    assert pos == len(b), f"OSD EOF mismatch: {pos} != {len(b)}"
    return blocks


def write_osd(osd_path: pathlib.Path, blocks: dict):
    """Write a BodySlide .osd file from {block_name: (vid_uint16, deltas_float32)}."""
    out = bytearray(b"\x00DSO")
    out += struct.pack("<II", 1, len(blocks))
    dtype = np.dtype([("vid", "<u2"), ("dx", "<f4"), ("dy", "<f4"), ("dz", "<f4")])
    for nm, (vids, deltas) in blocks.items():
        nb = nm.encode("latin1")
        assert len(nb) <= 255, f"OSD block name too long: {nm!r}"
        assert len(vids) <= 65535, f"OSD block too large: {nm!r} ({len(vids)})"
        out += struct.pack("<B", len(nb)) + nb
        out += struct.pack("<H", len(vids))
        rec = np.empty(len(vids), dtype=dtype)
        rec["vid"] = vids.astype("<u2")
        rec["dx"] = deltas[:, 0].astype("<f4")
        rec["dy"] = deltas[:, 1].astype("<f4")
        rec["dz"] = deltas[:, 2].astype("<f4")
        out += rec.tobytes()
    osd_path.write_bytes(bytes(out))


def get_nif_shape_verts(n: ca.NifFile, shape_name: str):
    """Return (skin_part_block_idx, nverts, vsize, verts_f32) for a skinned BSTriShape."""
    for bt, bd in n.blocks:
        if bt != "BSTriShape":
            continue
        ni, = struct.unpack_from("<i", bd, 0)
        if n.strings[ni] != shape_name:
            continue
        _, _, _, _, _, _, off = ca.parse_le_av_object(bd)
        sk_ref, = struct.unpack_from("<i", bd, off + 16)
        assert sk_ref >= 0, f"Shape {shape_name!r} is unskinned"
        si_bt, si_bd = n.blocks[sk_ref]
        _, pr, _, _, _ = ca.parse_le_skin_instance(si_bt, si_bd)
        pr_bd = n.blocks[pr][1]
        _, dsize, vsize, _ = struct.unpack_from("<IIIQ", pr_bd, 0)
        nv = dsize // vsize
        assert nv <= 65535, f"Shape {shape_name!r} has {nv} > 65535 verts"
        arr = np.frombuffer(pr_bd, dtype=np.uint8, count=dsize, offset=20).reshape(nv, vsize)
        verts = arr[:, 0:12].copy().view("<f4").reshape(nv, 3)
        return pr, nv, vsize, verts
    raise ValueError(f"Shape {shape_name!r} not found")


def set_nif_shape_verts(n: ca.NifFile, pr_idx: int, nv: int, vsize: int, new_verts: np.ndarray):
    pr_bd = bytearray(n.blocks[pr_idx][1])
    arr = np.frombuffer(pr_bd, dtype=np.uint8, count=nv * vsize, offset=20).reshape(nv, vsize)
    arr[:, 0:12] = new_verts.astype("<f4").view(np.uint8).reshape(nv, 12)
    n.blocks[pr_idx][1] = bytes(pr_bd)


def compute_knn_weights(src_verts: np.ndarray, ref_verts: np.ndarray, k: int = 6, chunk: int = 256):
    """Chunked exact NumPy k-NN with inverse-distance-squared weights + distance falloff."""
    m = len(src_verts)
    ref_sq = np.sum(ref_verts * ref_verts, axis=1)[None, :]  # (1, N)
    idx_out = np.empty((m, k), dtype=np.int32)
    w_out = np.empty((m, k), dtype=np.float32)
    nearest_pt = np.empty((m, 3), dtype=np.float32)
    d_min = np.empty(m, dtype=np.float32)

    for s in range(0, m, chunk):
        e = min(m, s + chunk)
        q = src_verts[s:e]  # (C, 3)
        q_sq = np.sum(q * q, axis=1)[:, None]
        d2 = q_sq + ref_sq - 2.0 * (q @ ref_verts.T)
        np.maximum(d2, 0.0, out=d2)
        part = np.argpartition(d2, k, axis=1)[:, :k]
        row = np.arange(e - s)[:, None]
        pd2 = d2[row, part]
        order = np.argsort(pd2, axis=1)
        top_idx = part[row, order]
        top_d = np.sqrt(pd2[row, order])
        idx_out[s:e] = top_idx
        nearest_pt[s:e] = ref_verts[top_idx[:, 0]]
        d_min[s:e] = top_d[:, 0]
        raw_w = 1.0 / ((top_d + 0.05) ** 2)
        w_out[s:e] = raw_w / np.sum(raw_w, axis=1, keepdims=True)

    atten = np.exp(-np.maximum(0.0, d_min - 2.5) / 6.0).astype(np.float32)
    return idx_out, w_out, nearest_pt, atten


def remap_baseshape_textures(nif_path: pathlib.Path):
    """Remap BaseShape's FemaleBody_1 texture set to textures\\KNMPlayable\\body\\FemaleBody_1*.dds."""
    n = ca.NifFile(nif_path)
    remapped = 0
    for idx, (bt, bd) in enumerate(n.blocks):
        if bt != "BSShaderTextureSet":
            continue
        cnt, = struct.unpack_from("<I", bd, 0)
        pos = 4
        texs = []
        for _ in range(cnt):
            l, = struct.unpack_from("<I", bd, pos); pos += 4
            texs.append(bd[pos:pos + l].decode("latin1"))
            pos += l
        if texs and "femalebody_1.dds" in texs[0].lower():
            texs[0] = r"textures\KNMPlayable\body\FemaleBody_1.dds"
            if cnt > 1:
                texs[1] = r"textures\KNMPlayable\body\FemaleBody_1_msn.dds"
            if cnt > 2:
                texs[2] = r"textures\KNMPlayable\body\FemaleBody_1_sk.dds"
            if cnt > 7:
                texs[7] = r"textures\KNMPlayable\body\FemaleBody_1_s.dds"
            out = bytearray(struct.pack("<I", cnt))
            for t in texs:
                tb = t.encode("latin1")
                out += struct.pack("<I", len(tb)) + tb
            n.blocks[idx][1] = bytes(out)
            remapped += 1
    assert remapped == 1, f"Expected exactly 1 FemaleBody_1 texture set in {nif_path}, got {remapped}"
    nif_path.write_bytes(n.serialize())


def apply_osd_slider_to_nif(src_nif: pathlib.Path, dst_nif: pathlib.Path, osd_blocks: dict, shape_names: list, slider_name: str):
    """Create dst_nif from src_nif with a single BHUNP slider (e.g. 'UNP Low' or 'UNP High') applied at 100%."""
    n = ca.NifFile(src_nif)
    for sn in shape_names:
        pr, nv, vsize, verts = get_nif_shape_verts(n, sn)
        key = f"{sn}{slider_name}"
        if key in osd_blocks:
            vids, deltas = osd_blocks[key]
            verts[vids] += deltas
            set_nif_shape_verts(n, pr, nv, vsize, verts)
    dst_nif.parent.mkdir(parents=True, exist_ok=True)
    dst_nif.write_bytes(n.serialize())


def main():
    # 1. Load BHUNP 3BBB Ver 4 reference NIF, OSD, and ordered slider list
    print("[1/6] Loading BHUNP 3BBB Advanced Ver 4 reference...")
    bh_nif = ca.NifFile(BHUNP_NIF)
    _, n_bh_verts, _, bh_base_verts = get_nif_shape_verts(bh_nif, "BaseShape")
    bh_osd = parse_osd(BHUNP_OSD)
    print(f"  BaseShape verts: {n_bh_verts}, OSD blocks: {len(bh_osd)}")

    bh_osp_root = ET.parse(BHUNP_OSP).getroot()
    s4 = next(s for s in bh_osp_root.findall("SliderSet") if s.attrib.get("name") == "BHUNP 3BBB Advanced Ver 4")
    body_shapes = [sh.attrib.get("target") for sh in s4.findall("Shape")]
    bh_sliders = []
    for sl_el in s4.findall("Slider"):
        sl_name = sl_el.attrib["name"]
        bh_sliders.append((
            sl_name,
            sl_el.attrib.get("invert", "false"),
            sl_el.attrib.get("small"),
            sl_el.attrib.get("big"),
            sl_el.attrib.get("default"),
            [(d.attrib["name"], d.attrib["target"]) for d in sl_el.findall("Data")],
        ))
    print(f"  BHUNP Ver 4 sliders: {len(bh_sliders)}, body shapes: {body_shapes}")

    # Build dense (N, 3) arrays for all sliders present on BaseShape
    dense = {}
    for sl_name, _, _, _, _, _ in bh_sliders:
        key = f"BaseShape{sl_name}"
        if key in bh_osd:
            vids, deltas = bh_osd[key]
            arr = np.zeros((n_bh_verts, 3), dtype=np.float32)
            arr[vids] = deltas
            dense[sl_name] = arr
    assert "UNP High" in dense and "UNP Low" in dense
    bh_unp_high_verts = bh_base_verts + dense["UNP High"]
    print(f"  Dense BaseShape sliders prepared: {len(dense)}")

    # 2. Clean & prepare items/CalienteTools/BodySlide/
    bs_root = ITEMS / "CalienteTools" / "BodySlide"
    if bs_root.exists():
        shutil.rmtree(bs_root)
    shapedata = bs_root / "ShapeData" / "AcalyphaGearBHUNP"
    shapedata.mkdir(parents=True, exist_ok=True)
    (bs_root / "SliderSets").mkdir(parents=True, exist_ok=True)
    (bs_root / "SliderGroups").mkdir(parents=True, exist_ok=True)
    (bs_root / "SliderPresets").mkdir(parents=True, exist_ok=True)

    # 3. Update BodyCollision.xml for BHUNP 'BaseShape' (preserving all collision tags)
    body_col_xml = ITEMS / "meshes/KNMPlayable/physics/BodyCollision.xml"
    body_col_xml.write_text("""<?xml version="1.0" encoding="UTF-8"?>
<system>
  <!-- Real BHUNP 3BBB / UNP body triangle collider for skirt, cloak, robe, and hair clearance -->
  <bone name="NPC Pelvis [Pelv]"/>
  <bone name="NPC Spine [Spn0]"/>
  <bone name="NPC Spine1 [Spn1]"/>
  <bone name="NPC Spine2 [Spn2]"/>
  <bone name="NPC L Thigh [LThg]"/>
  <bone name="NPC R Thigh [RThg]"/>
  <bone name="NPC L Calf [LClf]"/>
  <bone name="NPC R Calf [RClf]"/>
  <per-triangle-shape name="BaseShape">
    <shared>internal</shared>
    <margin>0.28</margin>
    <tag>AcalyphaBodyCol</tag>
    <can-collide-with-tag>AcalyphaSkirtPanel</can-collide-with-tag>
    <can-collide-with-tag>AcalyphaSkirt</can-collide-with-tag>
    <can-collide-with-tag>AcalyphaRobe</can-collide-with-tag>
    <can-collide-with-tag>AcalyphaHair</can-collide-with-tag>
  </per-triangle-shape>
</system>
""", encoding="utf-8")

    # 4. Build SliderSet 1: Internal BHUNP 3BBB Body
    print("[2/6] Building SliderSet 1: Acalypha Gear - Body (BHUNP 3BBB)...")
    sd_body_nif = shapedata / "AcalyphaGearBody_BHUNP.nif"
    sd_body_osd = shapedata / "AcalyphaGearBody_BHUNP.osd"
    shutil.copy2(BHUNP_NIF, sd_body_nif)
    shutil.copy2(BHUNP_OSD, sd_body_osd)
    remap_baseshape_textures(sd_body_nif)
    smp.attach_hdt_extra_data(sd_body_nif, r"meshes\KNMPlayable\physics\BodyCollision.xml")
    bv.fix_sse_skin_partition_global_indices(sd_body_nif)

    # Pre-build items/meshes/KNMPlayable/Body/femalebody_0/1.nif (UNP Low / UNP High)
    out_body_0 = ITEMS / "meshes/KNMPlayable/Body/femalebody_0.nif"
    out_body_1 = ITEMS / "meshes/KNMPlayable/Body/femalebody_1.nif"
    apply_osd_slider_to_nif(sd_body_nif, out_body_0, bh_osd, body_shapes, "UNP Low")
    apply_osd_slider_to_nif(sd_body_nif, out_body_1, bh_osd, body_shapes, "UNP High")
    bv.fix_sse_skin_partition_global_indices(out_body_0)
    bv.fix_sse_skin_partition_global_indices(out_body_1)
    print(f"  [OK] Pre-built BHUNP 3BBB femalebody_0.nif (UNP Low) & femalebody_1.nif (UNP High)")

    # Initialize .osp XML
    osp_root = ET.Element("SliderSetInfo", {"version": "1"})
    members = []

    body_set_name = "Acalypha Gear - Body (BHUNP 3BBB)"
    members.append(body_set_name)
    ss_body = ET.SubElement(osp_root, "SliderSet", {"name": body_set_name})
    ET.SubElement(ss_body, "DataFolder").text = "AcalyphaGearBHUNP"
    ET.SubElement(ss_body, "SourceFile").text = "AcalyphaGearBody_BHUNP.nif"
    ET.SubElement(ss_body, "OutputPath").text = r"meshes\KNMPlayable\Body"
    ET.SubElement(ss_body, "OutputFile", {"GenWeights": "true"}).text = "femalebody"
    for sn in body_shapes:
        ET.SubElement(ss_body, "Shape", {"target": sn}).text = sn
    for sl_name, inv, sm, bg, df, datas in bh_sliders:
        attrs = {"name": sl_name, "invert": inv}
        if sm is not None:
            attrs["small"] = sm
        if bg is not None:
            attrs["big"] = bg
        if df is not None:
            attrs["default"] = df
        sl_el = ET.SubElement(ss_body, "Slider", attrs)
        for d_name, d_target in datas:
            d_el = ET.SubElement(sl_el, "Data", {"name": d_name, "target": d_target, "local": "true"})
            d_el.text = f"AcalyphaGearBody_BHUNP.osd\\{d_name}"

    # 5. Build SliderSets 2..15: All 14 Outfit Pieces
    print("[3/6] Projecting 183 BHUNP sliders + Anti-Clipping Inflate onto all 14 outfit pieces...")
    slider_names_ordered = [(sl_name, inv) for sl_name, inv, _, _, _, _ in bh_sliders if sl_name in dense]

    for set_name, rel_nif, out_path, out_base, gen_w in OUTFIT_SETS:
        src_nif = ITEMS / rel_nif
        sd_nif = shapedata / f"{out_base}.nif"
        sd_osd = shapedata / f"{out_base}.osd"
        shutil.copy2(src_nif, sd_nif)

        n = ca.NifFile(sd_nif)
        all_shapes = [n.strings[struct.unpack_from("<i", bd, 0)[0]] for bt, bd in n.blocks if bt == "BSTriShape"]
        osd_blocks = {}

        # Track per-slider which shapes have deltas
        slider_shapes = {sl_name: [] for sl_name, _ in slider_names_ordered}
        slider_shapes[ANTI_CLIP_SLIDER] = []

        for sn in all_shapes:
            pr, nv, vsize, v_unp_high = get_nif_shape_verts(n, sn)
            nn_idx, nn_w, nearest_pt, atten = compute_knn_weights(v_unp_high, bh_unp_high_verts, k=6, chunk=256)

            # Shift ShapeData base NIF into BHUNP Zeroed space: V_zero = V_unp_high - proj(UNP High)
            unp_hi_proj = np.einsum("mk,mkc->mc", nn_w, dense["UNP High"][nn_idx]) * atten[:, None]
            v_zero = v_unp_high - unp_hi_proj
            set_nif_shape_verts(n, pr, nv, vsize, v_zero)

            # Project all BHUNP body sliders
            for sl_name, _ in slider_names_ordered:
                d_proj = np.einsum("mk,mkc->mc", nn_w, dense[sl_name][nn_idx]) * atten[:, None]
                mag = np.linalg.norm(d_proj, axis=1)
                mask = mag > 1e-4
                if np.any(mask):
                    vids = np.nonzero(mask)[0].astype(np.uint16)
                    bname = f"{sn}{sl_name}"
                    osd_blocks[bname] = (vids, d_proj[mask].astype(np.float32))
                    slider_shapes[sl_name].append(sn)

            # Extra anti-clipping outward inflate slider
            out_vec = v_unp_high - nearest_pt
            out_len = np.linalg.norm(out_vec, axis=1, keepdims=True)
            safe_dir = np.where(out_len > 1e-4, out_vec / np.maximum(out_len, 1e-4), 0.0)
            inflate_d = (ANTI_CLIP_MAG * safe_dir * atten[:, None]).astype(np.float32)
            mask = np.linalg.norm(inflate_d, axis=1) > 1e-4
            if np.any(mask):
                vids = np.nonzero(mask)[0].astype(np.uint16)
                bname = f"{sn}{ANTI_CLIP_SLIDER}"
                osd_blocks[bname] = (vids, inflate_d[mask])
                slider_shapes[ANTI_CLIP_SLIDER].append(sn)

        sd_nif.write_bytes(n.serialize())
        bv.fix_sse_skin_partition_global_indices(sd_nif)
        write_osd(sd_osd, osd_blocks)

        # Emit SliderSet in .osp
        members.append(set_name)
        ss_el = ET.SubElement(osp_root, "SliderSet", {"name": set_name})
        ET.SubElement(ss_el, "DataFolder").text = "AcalyphaGearBHUNP"
        ET.SubElement(ss_el, "SourceFile").text = f"{out_base}.nif"
        ET.SubElement(ss_el, "OutputPath").text = out_path
        ET.SubElement(ss_el, "OutputFile", {"GenWeights": "true" if gen_w else "false"}).text = out_base
        for sn in all_shapes:
            ET.SubElement(ss_el, "Shape", {"target": sn}).text = sn

        sl_count = 0
        for sl_name, inv in slider_names_ordered:
            shapes_hit = slider_shapes[sl_name]
            if not shapes_hit:
                continue
            sl_el = ET.SubElement(ss_el, "Slider", {"name": sl_name, "invert": inv, "small": "0", "big": "0"})
            for sn in shapes_hit:
                bname = f"{sn}{sl_name}"
                ET.SubElement(sl_el, "Data", {"name": bname, "target": sn, "local": "true"}).text = f"{out_base}.osd\\{bname}"
            sl_count += 1

        # Add Anti-Clipping Inflate slider
        ac_hit = slider_shapes[ANTI_CLIP_SLIDER]
        if ac_hit:
            sl_el = ET.SubElement(ss_el, "Slider", {"name": ANTI_CLIP_SLIDER, "invert": "false", "small": "0", "big": "0"})
            for sn in ac_hit:
                bname = f"{sn}{ANTI_CLIP_SLIDER}"
                ET.SubElement(sl_el, "Data", {"name": bname, "target": sn, "local": "true"}).text = f"{out_base}.osd\\{bname}"
            sl_count += 1

        print(f"  [OK] {out_base:18s}: {len(all_shapes):2d} shapes, {sl_count:3d} sliders, OSD {sd_osd.stat().st_size/1024:.0f} KB")

    # 6. Write .osp, SliderGroups XML, and SliderPresets XML
    print("[4/6] Writing BodySlide OSP, SliderGroups, and SliderPresets...")
    osp_path = bs_root / "SliderSets" / "Acalypha - Gear (BHUNP 3BBB).osp"
    ET.indent(osp_root, space="    ")
    ET.ElementTree(osp_root).write(osp_path, encoding="utf-8", xml_declaration=True)

    sg_root = ET.Element("SliderGroups")
    for grp in ("Acalypha Gear (BHUNP)", "BHUNP 3BBB", "Unified UNP"):
        g_el = ET.SubElement(sg_root, "Group", {"name": grp})
        for m in members:
            ET.SubElement(g_el, "Member", {"name": m})
    sg_path = bs_root / "SliderGroups" / "Acalypha Gear (BHUNP).xml"
    ET.indent(sg_root, space="    ")
    ET.ElementTree(sg_root).write(sg_path, encoding="utf-8", xml_declaration=True)

    pr_root = ET.Element("SliderPresets")
    p_el = ET.SubElement(pr_root, "Preset", {"name": "Acalypha - BHUNP UNP", "set": body_set_name})
    for grp in ("Acalypha Gear (BHUNP)", "BHUNP 3BBB", "Unified UNP"):
        ET.SubElement(p_el, "Group", {"name": grp})
    ET.SubElement(p_el, "SetSlider", {"name": "UNP High", "size": "big", "value": "100"})
    ET.SubElement(p_el, "SetSlider", {"name": "UNP Low", "size": "small", "value": "100"})
    pr_path = bs_root / "SliderPresets" / "Acalypha - BHUNP UNP.xml"
    ET.indent(pr_root, space="    ")
    ET.ElementTree(pr_root).write(pr_path, encoding="utf-8", xml_declaration=True)

    # Verify XML syntax
    for xp in (osp_path, sg_path, pr_path, body_col_xml):
        ET.parse(xp)

    # 7. Sync live into active MO2 'Acalypha - Gear' folder
    print("[5/6] Syncing live to MO2 'Acalypha - Gear'...")
    if MO2_GEAR.exists():
        dst_ct = MO2_GEAR / "CalienteTools"
        if dst_ct.exists():
            shutil.rmtree(dst_ct)
        shutil.copytree(ITEMS / "CalienteTools", dst_ct)
        shutil.copy2(out_body_0, MO2_GEAR / "meshes/KNMPlayable/Body/femalebody_0.nif")
        shutil.copy2(out_body_1, MO2_GEAR / "meshes/KNMPlayable/Body/femalebody_1.nif")
        shutil.copy2(body_col_xml, MO2_GEAR / "meshes/KNMPlayable/physics/BodyCollision.xml")
        print(f"  [OK] Synced CalienteTools/, femalebody_0/1.nif, and BodyCollision.xml -> {MO2_GEAR}")
    else:
        print(f"  [WARN] MO2 folder not found: {MO2_GEAR}")

    # 8. Pack & verify Mod 2 ZIP
    print("[6/6] Packing v0.4.2-husband Mod 2 ZIP...")
    out_zip = WS / "Acalypha - 2. Gear & Outfits (BHUNP BodySlide) v0.4.2-husband.zip"
    if out_zip.exists():
        out_zip.unlink()
    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for f in sorted(ITEMS.rglob("*")):
            if f.is_file():
                zf.write(f, f.relative_to(ITEMS).as_posix())
    with zipfile.ZipFile(out_zip, "r") as zf:
        assert zf.testzip() is None
    print(f"[OK] Packed & verified {out_zip.name} ({out_zip.stat().st_size/1048576:.2f} MB)")


if __name__ == "__main__":
    main()
