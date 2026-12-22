#!/usr/bin/env python3
"""
Build TWO 100% independent, genuine CBBE + BodySlide + Faster HDT-SMP mods:
  1) Acalypha - 1. Appearance and Body (CBBE BodySlide) v0.1-beta.zip
  2) Acalypha - 2. Outfits and Spells (CBBE BodySlide) v0.1-beta.zip

Never modifies C:\\Modding\\MO2\\ or original archives.
"""
import io
import json
import pathlib
import shutil
import struct
import sys
import xml.etree.ElementTree as ET
import zipfile
import numpy as np
from PIL import Image

SCRATCH = pathlib.Path(r"C:\Users\cesar\.gemini\antigravity\brain\d41574ab-e08a-4526-a3ff-7a7cf71121d0\scratch")
sys.path.insert(0, str(SCRATCH))
import convert_assets as ca
import build_v01_beta as bv

V168 = SCRATCH / "v168_unpacked"
STAGE1 = SCRATCH / "staging_split_mod1"
STAGE2 = SCRATCH / "staging_split_mod2"

WS = pathlib.Path(r"C:\Users\cesar\Desktop\Mod da Princesa")
VERSION_STR = "0.1.13-beta"
ZIP_MOD1 = WS / f"Acalypha - 1. Appearance and Body (CBBE BodySlide) v{VERSION_STR}.zip"
ZIP_MOD2 = WS / f"Acalypha - 2. Outfits and Spells (CBBE BodySlide) v{VERSION_STR}.zip"

MO2_MODS = pathlib.Path(r"C:\Modding\MO2\mods")
CBBE_DIR = [p for p in MO2_MODS.iterdir() if "CBBE-" in p.name][0]
CBBE_BS = CBBE_DIR / "CalienteTools" / "BodySlide"
CBBE_CA = CBBE_DIR / "meshes" / "actors" / "character" / "character assets"
CBBE_TEX = CBBE_DIR / "textures" / "actors" / "character" / "female"
BAKED_TEX = SCRATCH / "baked_cbbe_tex"
FITTED_BODY = SCRATCH / "fitted_cbbe_body"


def rewrite_cbbe_nif_tex(src_nif: pathlib.Path, dst_nif: pathlib.Path, is_hand: bool = False):
    """Copy an official CBBE NIF and point its BSShaderTextureSet to acalypha_player\\body\\..."""
    n = ca.NifFile(src_nif)
    for blk in n.blocks:
        if blk[0] == "BSShaderTextureSet":
            texs = ca.parse_texset(blk[1])
            new_texs = []
            for t in texs:
                tl = t.replace("/", "\\").lower()
                if is_hand and "femalehands_1" in tl:
                    fn = pathlib.Path(t).name.lower()
                    new_texs.append(f"textures\\acalypha_player\\body\\{fn}")
                elif (not is_hand) and "femalebody_1" in tl:
                    fn = pathlib.Path(t).name.lower()
                    new_texs.append(f"textures\\acalypha_player\\body\\{fn}")
                else:
                    new_texs.append(t)
            blk[1] = ca.build_texset(new_texs)
    dst_nif.parent.mkdir(parents=True, exist_ok=True)
    dst_nif.write_bytes(n.serialize())


def graft_witch_nails_to_cbbe_hands(cbbe_hands_nif: pathlib.Path, v168_hands_nif: pathlib.Path, dst_nif: pathlib.Path):
    """
    Graft the 'for ALL_0/1 V8-g WITCH' long witch nails BSTriShape subgraph
    from v168 femalehands_0/1.nif into official CBBE femalehands_0/1.nif.
    All 18 finger bones already exist in CBBE hands; remaps all strings and block refs cleanly.
    """
    nc = ca.NifFile(cbbe_hands_nif)
    for blk in nc.blocks:
        if blk[0] == "BSShaderTextureSet":
            texs = ca.parse_texset(blk[1])
            new_texs = []
            for t in texs:
                tl = t.replace("/", "\\").lower()
                if "femalehands_1" in tl:
                    new_texs.append(f"textures\\acalypha_player\\body\\{pathlib.Path(t).name.lower()}")
                else:
                    new_texs.append(t)
            blk[1] = ca.build_texset(new_texs)

    nv = ca.NifFile(v168_hands_nif)
    cbbe_nodes = {nc.strings[struct.unpack_from("<i", bd, 0)[0]]: idx for idx, (bt, bd) in enumerate(nc.blocks) if bt == "NiNode"}

    nail_sh_idx = next(
        i for i, (bt, bd) in enumerate(nv.blocks)
        if bt == "BSTriShape" and "WITCH" in nv.strings[struct.unpack_from("<i", bd, 0)[0]]
    )
    sh_bd = nv.blocks[nail_sh_idx][1]
    _, _, _, _, _, _, off = ca.parse_le_av_object(sh_bd)
    sk_ref, sh_ref, al_ref = struct.unpack_from("<3i", sh_bd, off + 16)
    si_bt, si_bd = nv.blocks[sk_ref]
    dr, pr, sr, bones, si_tail = ca.parse_le_skin_instance(si_bt, si_bd)
    _, _, ts_off, ts_ref = ca.parse_le_shader_refs(nv.blocks[sh_ref][1])

    def remap_str(bd: bytes, soff: int) -> bytes:
        b = bytearray(bd)
        old_si, = struct.unpack_from("<i", b, soff)
        if 0 <= old_si < len(nv.strings):
            new_si = nc.add_string(nv.strings[old_si])
            struct.pack_into("<i", b, soff, new_si)
        return bytes(b)

    new_dr = len(nc.blocks); nc.blocks.append(list(nv.blocks[dr]))

    # Trim extreme protruding nail tips (Z_bone > 2.65) along each finger bone's local Z axis
    # so the long black witch nails stay sharp & gothic in open hand / spellcasting,
    # without poking through the back of the hand when closing the fist in combat stance!
    pr_bd = bytearray(nv.blocks[pr][1])
    nparts, dsize, vsize, vdesc = struct.unpack_from("<IIIQ", pr_bd, 0)
    b3 = (vdesc >> 24) & 0xFF
    skin_off = ((b3 >> 4) & 0xF) * 4
    nverts = dsize // vsize
    v_arr = np.frombuffer(pr_bd, dtype=np.uint8, count=dsize, offset=20).reshape(nverts, vsize)
    verts = v_arr[:, 0:12].copy().view("<f4").reshape(nverts, 3)
    w_f16 = v_arr[:, skin_off:skin_off+8].copy().view("<f2").reshape(nverts, 4).astype(np.float32)
    bi_u8 = v_arr[:, skin_off+8:skin_off+12].copy()

    # Parse NiSkinData bone inverse transforms (rot, tr, sc) for the 18 nail bones
    sd_bd = nv.blocks[dr][1]
    nb_sd, hvw_sd = struct.unpack_from("<IB", sd_bd, 52)
    q_sd = 57
    bone_xforms = []
    for _ in range(nb_sd):
        rot = np.array(struct.unpack_from("<9f", sd_bd, q_sd)).reshape(3, 3)
        tr = np.array(struct.unpack_from("<3f", sd_bd, q_sd + 36))
        sc, = struct.unpack_from("<f", sd_bd, q_sd + 48)
        nv_b, = struct.unpack_from("<H", sd_bd, q_sd + 68)
        q_sd += 70 + (6 * nv_b if hvw_sd else 0)
        bone_xforms.append((rot, tr, sc))

    # For each vertex, transform to its primary bone's local space, compress protrusion beyond Z=2.55 by 0.35x, transform back
    new_verts = verts.copy()
    for vi in range(nverts):
        k_best = int(np.argmax(w_f16[vi]))
        if w_f16[vi, k_best] <= 0.0:
            continue
        gb = int(bi_u8[vi, k_best])
        if gb >= len(bone_xforms):
            continue
        rot, tr, sc = bone_xforms[gb]
        vb = sc * (rot @ verts[vi]) + tr
        if vb[2] > 2.55:
            vb[2] = 2.55 + (vb[2] - 2.55) * 0.35
            new_verts[vi] = (rot.T @ ((vb - tr) / sc)).astype(np.float32)
    v_arr[:, 0:12] = new_verts.astype("<f4").view(np.uint8).reshape(nverts, 12)
    new_pr = len(nc.blocks); nc.blocks.append([nv.blocks[pr][0], bytes(pr_bd)])

    new_bone_refs = []
    for bref in bones:
        bname = nv.strings[struct.unpack_from("<i", nv.blocks[bref][1], 0)[0]]
        new_bone_refs.append(cbbe_nodes[bname])
    new_si_bd = struct.pack("<iiiI", new_dr, new_pr, 0, len(new_bone_refs))
    new_si_bd += struct.pack(f"<{len(new_bone_refs)}i", *new_bone_refs) + si_tail
    new_sk = len(nc.blocks); nc.blocks.append([si_bt, new_si_bd])

    new_ts = len(nc.blocks); nc.blocks.append(list(nv.blocks[ts_ref]))
    sh_prop_bd = bytearray(remap_str(nv.blocks[sh_ref][1], 4))
    struct.pack_into("<i", sh_prop_bd, ts_off, new_ts)
    new_sh = len(nc.blocks); nc.blocks.append([nv.blocks[sh_ref][0], bytes(sh_prop_bd)])

    new_al = -1
    if al_ref >= 0:
        new_al = len(nc.blocks); nc.blocks.append([nv.blocks[al_ref][0], remap_str(nv.blocks[al_ref][1], 0)])

    nail_bd = bytearray(remap_str(sh_bd, 0))
    struct.pack_into("<3i", nail_bd, off + 16, new_sk, new_sh, new_al)
    new_nail_idx = len(nc.blocks); nc.blocks.append(["BSTriShape", bytes(nail_bd)])

    nc.blocks[0][1] = bv.append_children_to_ninode(nc.blocks[0][1], [new_nail_idx])
    dst_nif.parent.mkdir(parents=True, exist_ok=True)
    dst_nif.write_bytes(nc.serialize())


def install_cbbe_porcelain_textures(dst_body_dir: pathlib.Path, v168_body_tex_dir: pathlib.Path):
    """
    Install full 3D UNP->CBBE baked Acalypha maps:
      - femalebody_1.dds, _msn.dds (abs/muscles + sculpted spine!), _s.dds, _sk.dds (including porcelain feet!)
      - femalehands_1.dds, _msn.dds, _s.dds, _sk.dds (dark gothic hands)
      - witchnails4.dds, witchnails1_n.dds
    """
    dst_body_dir.mkdir(parents=True, exist_ok=True)
    for fn in ("femalebody_1.dds", "femalebody_1_msn.dds", "femalebody_1_s.dds", "femalebody_1_sk.dds",
               "femalehands_1.dds", "femalehands_1_msn.dds", "femalehands_1_s.dds", "femalehands_1_sk.dds"):
        shutil.copy2(BAKED_TEX / fn, dst_body_dir / fn)
    for fn in ("witchnails4.dds", "witchnails1_n.dds"):
        shutil.copy2(v168_body_tex_dir / fn, dst_body_dir / fn)
    print("  [TEX] Installed full 3D UNP->CBBE baked maps (diffuse + abs/spine normal + specular + subsurface + feet + witch nails)")


def build_cbbe_body_osp(dst_bs_dir: pathlib.Path, hands_with_nails_nif: pathlib.Path):
    """
    Clone official CBBE Body Physics, CBBE Hands (with grafted witch nails!),
    and CBBE Feet SliderSets from CBBE.osp so BodySlide Batch Build preserves
    all 137 official CBBE sliders AND keeps the long black witch nails intact!
    """
    cbbe_osp = ET.parse(CBBE_BS / "SliderSets" / "CBBE.osp").getroot()
    out_root = ET.Element("SliderSetInfo", {"version": "1"})

    # Stage witch-nail CBBE hands into ShapeData/AcalyphaBody/
    sd_body = dst_bs_dir / "ShapeData" / "AcalyphaBody"
    sd_body.mkdir(parents=True, exist_ok=True)
    shutil.copy2(hands_with_nails_nif, sd_body / "AcalyphaHandsNails.nif")
    shutil.copy2(CBBE_BS / "ShapeData" / "CBBE" / "CBBE Hands.osd", sd_body / "AcalyphaHandsNails.osd")

    mapping = {
        "CBBE Body Physics": ("Acalypha - Body (CBBE Physics)", "femalebody"),
        "CBBE Hands":        ("Acalypha - Hands (CBBE)",        "femalehands"),
        "CBBE Feet":         ("Acalypha - Feet (CBBE)",         "femalefeet"),
    }
    members = []
    for ss in cbbe_osp.findall("SliderSet"):
        nm = ss.attrib.get("name")
        if nm not in mapping:
            continue
        new_name, out_base = mapping[nm]
        members.append(new_name)
        clone = ET.fromstring(ET.tostring(ss, encoding="utf-8"))
        clone.attrib["name"] = new_name
        clone.find("OutputPath").text = r"meshes\acalypha_player\body"
        of = clone.find("OutputFile")
        of.text = out_base
        of.attrib["GenWeights"] = "true"
        if nm == "CBBE Hands":
            clone.find("DataFolder").text = "AcalyphaBody"
            clone.find("SourceFile").text = "AcalyphaHandsNails.nif"
            # Add the witch nails shape so BodySlide preserves it on Batch Build!
            sh_el = ET.Element("Shape", {"target": "for ALL_1 V8-g WITCH"})
            sh_el.text = "for ALL_1 V8-g WITCH"
            # Insert right after existing <Shape>
            shapes_idx = [i for i, ch in enumerate(list(clone)) if ch.tag == "Shape"]
            clone.insert(shapes_idx[-1] + 1 if shapes_idx else 4, sh_el)
            for d_el in clone.iter("Data"):
                if d_el.text and d_el.text.startswith("CBBE Hands.osd\\"):
                    d_el.text = d_el.text.replace("CBBE Hands.osd\\", "AcalyphaHandsNails.osd\\", 1)
        out_root.append(clone)

    assert len(members) == 3, f"Expected 3 CBBE body sets, got {members}"
    (dst_bs_dir / "SliderSets").mkdir(parents=True, exist_ok=True)
    ET.ElementTree(out_root).write(
        dst_bs_dir / "SliderSets" / "Acalypha - Body (CBBE).osp",
        encoding="utf-8", xml_declaration=True
    )

    # SliderGroups
    (dst_bs_dir / "SliderGroups").mkdir(parents=True, exist_ok=True)
    sg = ['<?xml version="1.0" encoding="UTF-8"?>', '<SliderGroups>']
    for grp in ("Acalypha Body", "CBBE", "CBBE Bodies"):
        sg.append(f'    <Group name="{grp}">')
        for m in members:
            sg.append(f'        <Member name="{m}"/>')
        sg.append('    </Group>')
    sg.append('</SliderGroups>')
    (dst_bs_dir / "SliderGroups" / "Acalypha Body.xml").write_text("\n".join(sg) + "\n", encoding="utf-8")

    # Calibrated BodySlide Preset (mathematically fitted to Acalypha's exact original proportions!)
    (dst_bs_dir / "SliderPresets").mkdir(parents=True, exist_ok=True)
    shutil.copy2(FITTED_BODY / "Acalypha - Original Proportions (CBBE).xml",
                 dst_bs_dir / "SliderPresets" / "Acalypha - Original Proportions (CBBE).xml")
    print("[OK] Built Mod 1 official CBBE BodySlide OSP (137 sliders), SliderGroups & fitted Preset")


def build_mod1():
    print("\n=== BUILDING MOD 1: Appearance and Body (CBBE BodySlide) ===")
    if STAGE1.exists():
        shutil.rmtree(STAGE1)
    core = STAGE1 / "00_Core"
    core.mkdir(parents=True, exist_ok=True)

    # 1. Copy Head, Eyes, Brows, Mouth, Hairs (incl. drape), Physics XMLs for Hair/Drape, Presets, Sculpt, Scripts, DLL
    vcore = V168 / "00_Core"
    for sub in ("meshes/acalypha_player/head", "meshes/acalypha_player/eyes",
                "meshes/acalypha_player/brows", "meshes/acalypha_player/mouth",
                "meshes/acalypha_player/hair1", "meshes/acalypha_player/hair2",
                "meshes/acalypha_player/hair3",
                "textures/acalypha_player/brows", "textures/acalypha_player/eyes",
                "textures/acalypha_player/hair1", "textures/acalypha_player/hair2",
                "textures/acalypha_player/hair3",
                "SKSE"):
        shutil.copytree(vcore / sub, core / sub)

    # Hair & Drape SMP XMLs + fix hairHL shapes
    (core / "meshes/acalypha_player/physics").mkdir(parents=True, exist_ok=True)
    for fn in ("Hair1.xml", "Hair2.xml", "Hair3.xml", "Drape1.xml", "Drape2.xml", "Drape3.xml"):
        shutil.copy2(vcore / "meshes/acalypha_player/physics" / fn, core / "meshes/acalypha_player/physics" / fn)
    bv.fix_hair_hl_xmls(core / "meshes/acalypha_player/physics")

    # Fix Sculpt NIF global bone indices
    bv.fix_sse_skin_partition_global_indices(core / "SKSE/Plugins/CharGen/Acalypha_Sculpt.nif")

    # Clean all 6 RaceMenu .jslot presets:
    #   - hairColor -> 0x202424 (2106404, Acalypha's charcoal/jet-black hair tint)
    #   - disable stray vanilla warpaints (WarPaint_01, WarPaint_03, BothiahTattoo_01)
    bad_warpaints = {"femaleheadwarpaint_01.dds", "femaleheadwarpaint_03.dds", "femaleheadbothiahtattoo_01.dds"}
    for jp in sorted((core / "SKSE/Plugins/CharGen/Presets").glob("*.jslot")):
        jd = json.loads(jp.read_text(encoding="utf-8"))
        jd["actor"]["hairColor"] = 2106404  # 0x202424
        for t in jd.get("tintInfo", []):
            if pathlib.Path(t.get("texture", "")).name.lower() in bad_warpaints:
                t["color"] = 0x00FFFFFF
        jp.write_text(json.dumps(jd, indent=3), encoding="utf-8")
    print("[OK] Cleaned 6 RaceMenu .jslot presets (jet-black hair 0x202424, removed stray vanilla warpaints)")

    # Head textures (original Acalypha 4K porcelain; keep official FaceTint stype=4 on femalehead.nif
    # so RaceMenu never crashes and face/body SkinTone always matches 100%)
    dst_body_tex = core / "textures/acalypha_player/body"
    dst_body_tex.mkdir(parents=True, exist_ok=True)
    for fn in ("femalehead.dds", "femalehead_msn.dds", "femalehead_s.dds", "femalehead_sk.dds"):
        shutil.copy2(vcore / "textures/acalypha_player/body" / fn, dst_body_tex / fn)

    # Mathematically fitted nude CBBE Body Physics _0/_1 (exact Acalypha proportions, no NeverNude underwear!)
    # + CBBE Feet _0/_1 + CBBE Hands _0/_1 with grafted Acalypha long black witch nails!
    dst_body_mesh = core / "meshes/acalypha_player/body"
    dst_body_mesh.mkdir(parents=True, exist_ok=True)
    for suffix in ("_0.nif", "_1.nif"):
        shutil.copy2(FITTED_BODY / f"femalebody{suffix}", dst_body_mesh / f"femalebody{suffix}")
        rewrite_cbbe_nif_tex(CBBE_CA / f"femalefeet{suffix}", dst_body_mesh / f"femalefeet{suffix}", is_hand=False)
        graft_witch_nails_to_cbbe_hands(
            CBBE_CA / f"femalehands{suffix}",
            vcore / f"meshes/acalypha_player/body/femalehands{suffix}",
            dst_body_mesh / f"femalehands{suffix}",
        )
    install_cbbe_porcelain_textures(dst_body_tex, vcore / "textures/acalypha_player/body")

    # Official CBBE BodySlide OSP (with witch nails preserved on Hands!) + SliderGroups + Preset
    build_cbbe_body_osp(core / "CalienteTools/BodySlide", dst_body_mesh / "femalehands_1.nif")

    # Universal Multiplayer DLL (patched for Skyrim Together remote base -3 fix) + Patched PEX/PSC + HairSwitch
    (core / "SKSE/Plugins").mkdir(parents=True, exist_ok=True)
    dll_bytes = bytearray((V168 / "02_CoopMode/SKSE/Plugins/AcalyphaPeer168.dll").read_bytes())
    # Exact check at 0xC21..0xC38:
    #   b8 fd ff ff ff  mov eax, -3
    #   80 7e 1a 2b     cmp byte [rsi+0x1a], 0x2b (NPC)  <- KEEP!
    #   75 c6           jne ret_neg3                     <- KEEP!
    #   83 7e 14 00     cmp dword [rsi+0x14], 0          <- relax jne at 0xC30 -> NOP NOP
    #   75 c0           jne ret_neg3
    #   f6 46 10 20     test byte [rsi+0x10], 0x20       <- relax jne at 0xC36 -> NOP NOP
    #   75 ba           jne ret_neg3
    expected_seq = bytes.fromhex("b8 fd ff ff ff 80 7e 1a 2b 75 c6 83 7e 14 00 75 c0 f6 46 10 20 75 ba")
    assert bytes(dll_bytes[0xC21:0xC38]) == expected_seq, "Unexpected AcalyphaPeer168.dll bytes at 0xC21!"
    dll_bytes[0xC30:0xC32] = b"\x90\x90"
    dll_bytes[0xC36:0xC38] = b"\x90\x90"
    (core / "SKSE/Plugins/AcalyphaPeer168.dll").write_bytes(bytes(dll_bytes))
    print("[OK] Patched AcalyphaPeer168.dll (fixed live target check failed -3 while keeping NPC & safety checks)")

    shutil.copytree(V168 / "02_CoopMode/Docs/AcalyphaPeer168", core / "Docs/AcalyphaPeer168")
    cpp_p = core / "Docs/AcalyphaPeer168/AcalyphaPeer168.cpp"
    cpp_p.write_text(
        cpp_p.read_text(encoding="utf-8").replace(
            "if(base->type!=NPC || base->id!=0 || (base->flags&0x20))return -3;",
            "if(base->type!=NPC)return -3;"
        ),
        encoding="utf-8",
    )
    (core / "scripts").mkdir(parents=True, exist_ok=True)
    (core / "Source/Scripts").mkdir(parents=True, exist_ok=True)
    for sc in ("AcalyphaPeerAppearance", "AcalyphaHairSwitch"):
        shutil.copy2(vcore / "scripts" / f"{sc}.pex", core / "scripts" / f"{sc}.pex")
        shutil.copy2(vcore / "Source/Scripts" / f"{sc}.psc", core / "Source/Scripts" / f"{sc}.psc")
    bv.patch_peer_pex(core / "scripts/AcalyphaPeerAppearance.pex")
    bv.update_peer_psc(core / "Source/Scripts/AcalyphaPeerAppearance.psc")

    # 01_PlayerBody & 02_CoopMode ESPs + SEQs
    for opt in ("01_PlayerBody", "02_CoopMode"):
        (STAGE1 / opt / "SEQ").mkdir(parents=True, exist_ok=True)
        shutil.copy2(V168 / opt / "AcalyphaAppearance.esp", STAGE1 / opt / "AcalyphaAppearance.esp")
        shutil.copy2(V168 / opt / "SEQ/AcalyphaAppearance.seq", STAGE1 / opt / "SEQ/AcalyphaAppearance.seq")

    # FOMOD
    shutil.copytree(V168 / "fomod/images", STAGE1 / "fomod/images")
    (STAGE1 / "fomod/info.xml").write_text(f"""<?xml version="1.0" encoding="UTF-8"?>
<fomod>
  <Name>Acalypha - 1. Appearance and Body (CBBE BodySlide) v{VERSION_STR}</Name>
  <Author>asbatatasquevoam</Author>
  <Version>{VERSION_STR}</Version>
  <Website>https://github.com/asbatatasquevoam/witchy</Website>
  <Description>Mod 1 (Independente): Rosto, cabelos com física Faster HDT-SMP, olhos rúnicos, 6 presets RaceMenu limpos (cabelo preto), corpo CBBE Body Physics ajustado + bake 3D completo (tanquinho, coluna 3D, pés porcelana, mãos escuras, unhas de bruxa), projeto BodySlide oficial (137 sliders) e visibilidade universal no Skyrim Together Reborn.</Description>
</fomod>
""", encoding="utf-8")
    (STAGE1 / "fomod/ModuleConfig.xml").write_text(f"""<?xml version="1.0" encoding="UTF-8"?>
<config xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="http://qconsulting.ca/fo3/ModConfig5.0.xsd">
  <moduleName>Acalypha - 1. Appearance and Body (CBBE BodySlide) v{VERSION_STR}</moduleName>
  <moduleImage path="fomod\\images\\main.png" />
  <requiredInstallFiles>
    <folder source="00_Core" destination="" priority="0" />
  </requiredInstallFiles>
  <installSteps order="Explicit">
    <installStep name="Seu personagem neste PC">
      <optionalFileGroups order="Explicit">
        <group name="Ambas as opções incluem suporte completo a Skyrim Together Reborn (AcalyphaPeer168.dll) e BodySlide CBBE." type="SelectExactlyOne">
          <plugins order="Explicit">
            <plugin name="Eu jogo como Acalypha (Solo e Co-op)">
              <description>Aplica o corpo CBBE Body Physics da Acalypha ao seu personagem feminino em raças compatíveis e permite enxergar outros jogadores usando o preset no Skyrim Together Reborn.</description>
              <image path="fomod\\images\\hair3.png" />
              <files><folder source="01_PlayerBody" destination="" priority="1" /></files>
              <typeDescriptor><type name="Recommended" /></typeDescriptor>
            </plugin>
            <plugin name="Eu jogo com outro personagem (Co-op Viewer)">
              <description>Mantém seu próprio corpo e rosto intactos e exibe a aparência da Acalypha em qualquer jogador remoto do Skyrim Together Reborn usando o preset (atalho Shift + F8).</description>
              <image path="fomod\\images\\main.png" />
              <files><folder source="02_CoopMode" destination="" priority="1" /></files>
              <typeDescriptor><type name="Optional" /></typeDescriptor>
            </plugin>
          </plugins>
        </group>
      </optionalFileGroups>
    </installStep>
  </installSteps>
</config>
""", encoding="utf-8")

    bv.pack_zip(STAGE1, ZIP_MOD1)


def build_mod2():
    print("\n=== BUILDING MOD 2: Outfits and Spells (CBBE BodySlide) ===")
    if STAGE2.exists():
        shutil.rmtree(STAGE2)
    STAGE2.mkdir(parents=True, exist_ok=True)
    vcore = V168 / "00_Core"

    # 1. Copy AcalyphaGear.esp, Staff, Armors 1..3, Magic, Outfit SMP XMLs, Gear/Spell scripts
    shutil.copy2(vcore / "AcalyphaGear.esp", STAGE2 / "AcalyphaGear.esp")
    for fn in ("StaffScull.nif", "1stPersonStaffScull.nif"):
        (STAGE2 / "meshes/acalypha_player").mkdir(parents=True, exist_ok=True)
        shutil.copy2(vcore / "meshes/acalypha_player" / fn, STAGE2 / "meshes/acalypha_player" / fn)

    for sub in ("meshes/acalypha_player/armor1", "meshes/acalypha_player/armor2",
                "meshes/acalypha_player/armor3", "meshes/acalypha_player/magic",
                "textures/acalypha_player/armor1", "textures/acalypha_player/armor2",
                "textures/acalypha_player/armor3", "textures/acalypha_player/weap",
                "textures/acalypha_player/magic"):
        shutil.copytree(vcore / sub, STAGE2 / sub)

    # Horns + CBBE Body/Hands/Feet (so Mod 2 is 100% standalone even without Mod 1!)
    dst_body_mesh = STAGE2 / "meshes/acalypha_player/body"
    dst_body_mesh.mkdir(parents=True, exist_ok=True)
    shutil.copy2(vcore / "meshes/acalypha_player/body/PurpleDragonHornsF.nif", dst_body_mesh / "PurpleDragonHornsF.nif")
    shutil.copy2(vcore / "textures/acalypha_player/body/dragonpurple.dds", STAGE2 / "textures/acalypha_player/body/dragonpurple.dds" if False else (STAGE2 / "textures/acalypha_player/body").mkdir(parents=True, exist_ok=True) or STAGE2 / "textures/acalypha_player/body/dragonpurple.dds")

    # Copy Mod 1's clean CBBE body meshes & porcelain textures into Mod 2 (and DarkFeathersBody_0/1.nif!)
    m1_core = STAGE1 / "00_Core"
    for fn in ("femalebody_0.nif", "femalebody_1.nif", "femalehands_0.nif", "femalehands_1.nif", "femalefeet_0.nif", "femalefeet_1.nif"):
        shutil.copy2(m1_core / "meshes/acalypha_player/body" / fn, dst_body_mesh / fn)
    shutil.copy2(m1_core / "meshes/acalypha_player/body/femalebody_0.nif", STAGE2 / "meshes/acalypha_player/armor3/DarkFeathersBody_0.nif")
    shutil.copy2(m1_core / "meshes/acalypha_player/body/femalebody_1.nif", STAGE2 / "meshes/acalypha_player/armor3/DarkFeathersBody_1.nif")
    for fn in ("femalebody_1.dds", "femalebody_1_msn.dds", "femalebody_1_s.dds", "femalebody_1_sk.dds",
               "femalehands_1.dds", "femalehands_1_msn.dds", "femalehands_1_s.dds", "femalehands_1_sk.dds",
               "witchnails4.dds", "witchnails1_n.dds"):
        shutil.copy2(m1_core / "textures/acalypha_player/body" / fn, STAGE2 / "textures/acalypha_player/body" / fn)

    # Outfit SMP XMLs (keep 100% intact, ZERO skin hacks!)
    (STAGE2 / "meshes/acalypha_player/physics").mkdir(parents=True, exist_ok=True)
    for x in (vcore / "meshes/acalypha_player/physics").glob("*.xml"):
        if not x.name.startswith(("Hair", "Drape")):
            shutil.copy2(x, STAGE2 / "meshes/acalypha_player/physics" / x.name)

    # Gear & Spell Scripts
    (STAGE2 / "scripts").mkdir(parents=True, exist_ok=True)
    (STAGE2 / "Source/Scripts").mkdir(parents=True, exist_ok=True)
    for pex in (vcore / "scripts").glob("*.pex"):
        if pex.stem not in ("AcalyphaPeerAppearance", "AcalyphaHairSwitch"):
            shutil.copy2(pex, STAGE2 / "scripts" / pex.name)
    for psc in (vcore / "Source/Scripts").glob("*.psc"):
        if psc.stem not in ("AcalyphaPeerAppearance", "AcalyphaHairSwitch"):
            shutil.copy2(psc, STAGE2 / "Source/Scripts" / psc.name)

    # 2. Build CLEAN BodySlide Project for ALL modular outfit pieces (NO broken skin edits — pure .osp/.osd projection in matching [0, -5.93, 91.25] space!)
    cbbe_verts, _, _, _ = bv.extract_cbbe_physics_reference()
    slider_names = [
        "Breasts", "BreastsSmall", "BreastCleavage", "BreastGravity2",
        "Waist", "Hips", "BigButt", "Butt", "ButtSmall",
        "Thighs", "SlimThighs", "ChubbyLegs", "ChubbyArms",
        "Belly", "BigBelly", "BigTorso", "VanillaSSEHi", "VanillaSSELo",
    ]
    raw_sliders = bv.load_cbbe_osd(slider_names)
    dense_sliders = {}
    for sl_name, (s_idx, s_d) in raw_sliders.items():
        arr = np.zeros((len(cbbe_verts), 3), dtype=np.float32)
        arr[s_idx] = s_d
        dense_sliders[sl_name] = arr

    bs_root = STAGE2 / "CalienteTools/BodySlide"
    shapedata = bs_root / "ShapeData/AcalyphaOutfits"
    shapedata.mkdir(parents=True, exist_ok=True)

    outfit_sets = [
        ("Acalypha - Witch Top",         "meshes/acalypha_player/armor1/WitchTop_1.nif",         r"meshes\acalypha_player\armor1", "WitchTop"),
        ("Acalypha - Witch Pants",       "meshes/acalypha_player/armor1/WitchPants_1.nif",       r"meshes\acalypha_player\armor1", "WitchPants"),
        ("Acalypha - Witch Lower",       "meshes/acalypha_player/armor1/WitchLower_1.nif",       r"meshes\acalypha_player\armor1", "WitchLower"),
        ("Acalypha - Witch Shoulders",   "meshes/acalypha_player/armor1/WitchShoulders_1.nif",   r"meshes\acalypha_player\armor1", "WitchShoulders"),
        ("Acalypha - Witch Skirt",       "meshes/acalypha_player/armor1/WWSkirt_1.nif",          r"meshes\acalypha_player\armor1", "WWSkirt"),
        ("Acalypha - Witch Torso (Set)", "meshes/acalypha_player/armor1/WWTorso_1.nif",          r"meshes\acalypha_player\armor1", "WWTorso"),
        ("Acalypha - Fur Robe",          "meshes/acalypha_player/armor2/FurRobe_1.nif",          r"meshes\acalypha_player\armor2", "FurRobe"),
        ("Acalypha - Fur Chest (Set)",   "meshes/acalypha_player/armor2/HHChest_1.nif",          r"meshes\acalypha_player\armor2", "HHChest"),
        ("Acalypha - Robe Collar",       "meshes/acalypha_player/armor2/RobeCollar_1.nif",       r"meshes\acalypha_player\armor2", "RobeCollar"),
        ("Acalypha - Stockings",         "meshes/acalypha_player/armor2/BrownStockings_1.nif",   r"meshes\acalypha_player\armor2", "BrownStockings"),
        ("Acalypha - Dark Tunic",        "meshes/acalypha_player/armor3/Sis_1.nif",              r"meshes\acalypha_player\armor3", "Sis"),
        ("Acalypha - Dark Split Skirt",  "meshes/acalypha_player/armor3/LIGHT_T1_TORSO_1.nif",   r"meshes\acalypha_player\armor3", "LIGHT_T1_TORSO"),
    ]

    osp_lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<SliderSetInfo version="1">']
    members = []

    # Also add DarkFeathersBody as official CBBE Body Physics set!
    cbbe_osp = ET.parse(CBBE_BS / "SliderSets/CBBE.osp").getroot()
    for ss in cbbe_osp.findall("SliderSet"):
        if ss.attrib.get("name") == "CBBE Body Physics":
            clone = ET.fromstring(ET.tostring(ss, encoding="utf-8"))
            clone.attrib["name"] = "Acalypha - Dark Feathers Body (CBBE Physics)"
            clone.find("OutputPath").text = r"meshes\acalypha_player\armor3"
            of = clone.find("OutputFile")
            of.text = "DarkFeathersBody"
            of.attrib["GenWeights"] = "true"
            osp_lines.append("    " + ET.tostring(clone, encoding="unicode"))
            members.append("Acalypha - Dark Feathers Body (CBBE Physics)")
            break

    for set_name, rel_nif, out_path, out_base in outfit_sets:
        src_nif = STAGE2 / rel_nif
        sd_nif = shapedata / f"{out_base}.nif"
        sd_osd = shapedata / f"{out_base}.osd"
        shutil.copy2(src_nif, sd_nif)
        shapes, avail = bv.generate_osd_for_nif(sd_nif, sd_osd, cbbe_verts, dense_sliders)
        members.append(set_name)
        osp_lines.append(f'    <SliderSet name="{set_name}">')
        osp_lines.append('        <DataFolder>AcalyphaOutfits</DataFolder>')
        osp_lines.append(f'        <SourceFile>{out_base}.nif</SourceFile>')
        osp_lines.append(f'        <OutputPath>{out_path}</OutputPath>')
        osp_lines.append(f'        <OutputFile GenWeights="true">{out_base}</OutputFile>')
        for sn in shapes:
            osp_lines.append(f'        <Shape target="{sn}">{sn}</Shape>')
        for sl_name in dense_sliders.keys():
            datas = [sn for sn in shapes if f"{sn}{sl_name}" in avail]
            if not datas:
                continue
            osp_lines.append(f'        <Slider name="{sl_name}" invert="false" small="0" big="0">')
            for sn in datas:
                bname = f"{sn}{sl_name}"
                osp_lines.append(f'            <Data name="{bname}" target="{sn}" local="true">{out_base}.osd\\{bname}</Data>')
            osp_lines.append('        </Slider>')
        osp_lines.append('    </SliderSet>')

    osp_lines.append('</SliderSetInfo>')
    (bs_root / "SliderSets").mkdir(parents=True, exist_ok=True)
    (bs_root / "SliderSets/Acalypha - Outfits (CBBE BodySlide).osp").write_text("\n".join(osp_lines) + "\n", encoding="utf-8")

    (bs_root / "SliderGroups").mkdir(parents=True, exist_ok=True)
    sg = ['<?xml version="1.0" encoding="UTF-8"?>', '<SliderGroups>']
    for grp in ("Acalypha Outfits", "CBBE"):
        sg.append(f'    <Group name="{grp}">')
        for m in members:
            sg.append(f'        <Member name="{m}"/>')
        sg.append('    </Group>')
    sg.append('</SliderGroups>')
    (bs_root / "SliderGroups/Acalypha Outfits.xml").write_text("\n".join(sg) + "\n", encoding="utf-8")
    print(f"[OK] Built Mod 2 BodySlide OSP/OSD ({len(members)} outfit sets) & SliderGroups")

    bv.pack_zip(STAGE2, ZIP_MOD2)


def main():
    build_mod1()
    build_mod2()
    # Clean up older v0.1-beta zips in workspace so only latest v0.1.10-beta zips remain
    for old_name in (
        "Acalypha - v0.1 Beta (SSE).zip",
        "Acalypha - 1. Appearance and Body (CBBE BodySlide) v0.1-beta.zip",
        "Acalypha - 2. Outfits and Spells (CBBE BodySlide) v0.1-beta.zip",
        "Acalypha - 1. Appearance and Body (CBBE BodySlide) v0.1.10-beta.zip",
        "Acalypha - 2. Outfits and Spells (CBBE BodySlide) v0.1.10-beta.zip",
        "Acalypha - 1. Appearance and Body (CBBE BodySlide) v0.1.11-beta.zip",
        "Acalypha - 2. Outfits and Spells (CBBE BodySlide) v0.1.11-beta.zip",
        "Acalypha - 1. Appearance and Body (CBBE BodySlide) v0.1.12-beta.zip",
        "Acalypha - 2. Outfits and Spells (CBBE BodySlide) v0.1.12-beta.zip",
    ):
        old_p = WS / old_name
        if old_p.exists() and old_p not in (ZIP_MOD1, ZIP_MOD2):
            old_p.unlink()
            print(f"[OK] Removed old {old_p.name}")


if __name__ == "__main__":
    main()
