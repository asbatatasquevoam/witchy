#!/usr/bin/env python3
"""
Build Acalypha v0.1 Beta (SSE / Skyrim Together Reborn / CBBE + BodySlide + BodySlide HDT).
Base: scratch/v168_unpacked (extracted from Acalypha - Skyrim Together and Solo - SE 1.6.8.zip).
Never modifies C:\\Modding\\MO2\\ or source archives.
"""
import os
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

V168 = SCRATCH / "v168_unpacked"
STAGE = SCRATCH / "staging_v01_beta"
OUT_ZIP = pathlib.Path(r"C:\Users\cesar\Desktop\Mod da Princesa\Acalypha - v0.1 Beta (SSE).zip")
MO2_MODS = pathlib.Path(r"C:\Modding\MO2\mods")
CBBE_DIR = [p for p in MO2_MODS.iterdir() if "CBBE-" in p.name][0]
CBBE_PHYS_NIF = CBBE_DIR / "CalienteTools" / "BodySlide" / "ShapeData" / "CBBE" / "CBBE Body Physics.nif"
CBBE_BODY_OSD = CBBE_DIR / "CalienteTools" / "BodySlide" / "ShapeData" / "CBBE" / "CBBE Body.osd"

PHYSICS_BONES = ["NPC L Breast", "NPC R Breast", "NPC L Butt", "NPC R Butt"]


# ===========================================================================
# 1. Patch AcalyphaPeerAppearance.pex & .psc for Universal Multiplayer Sync
# ===========================================================================
def patch_peer_pex(pex_path: pathlib.Path):
    """
    Remove the 3 NamedPeer(peer) gates in Inspect() and LiveSkin() so ANY
    matched Skyrim Together remote player with base==0 receives the native
    AcalyphaPeer168.dll skin bridge (not just characters named 'Hilda').
    Keeps NamedPeer('Hilda') fallback inside Matches() and OnKeyDown().
    """
    d = bytearray(pex_path.read_bytes())
    pos = 16
    def rstr(b, p):
        l, = struct.unpack_from(">H", b, p)
        return b[p+2:p+2+l].decode("latin1"), p+2+l
    _, pos = rstr(d, pos)
    _, pos = rstr(d, pos)
    _, pos = rstr(d, pos)
    scnt, = struct.unpack_from(">H", d, pos); pos += 2
    strs = []
    str_spans = []
    for _ in range(scnt):
        soff = pos
        s, pos = rstr(d, pos)
        strs.append(s)
        str_spans.append((soff, pos))
    if d[pos]:
        pos += 9
        fcnt, = struct.unpack_from(">H", d, pos); pos += 2
        for _ in range(fcnt):
            pos += 7
            lcnt, = struct.unpack_from(">H", d, pos); pos += 2 + 2 * lcnt
    else:
        pos += 1
    ufcnt, = struct.unpack_from(">H", d, pos); pos += 2 + 3 * ufcnt
    ocnt, = struct.unpack_from(">H", d, pos); pos += 2
    assert ocnt == 1

    def read_var(b, p):
        t = b[p]; p += 1
        if t == 0: return (0, None), p
        if t in (1, 2):
            v, = struct.unpack_from(">H", b, p)
            return (t, v), p + 2
        if t == 3:
            v, = struct.unpack_from(">i", b, p)
            return (3, v), p + 4
        if t == 4:
            v, = struct.unpack_from(">f", b, p)
            return (4, v), p + 4
        if t == 5:
            return (5, b[p]), p + 1
        raise ValueError(f"Unknown PEX var type {t}")

    OP_ARGS = {
        0x00:0,0x01:3,0x02:3,0x03:3,0x04:3,0x05:3,0x06:3,0x07:3,0x08:3,0x09:3,
        0x0A:2,0x0B:2,0x0C:2,0x0D:2,0x0E:2,0x0F:3,0x10:3,0x11:3,0x12:3,0x13:3,
        0x14:1,0x15:2,0x16:2,0x1A:1,0x1B:3,0x1C:3,0x1D:3,0x1E:2,0x1F:2,0x20:3,
        0x21:3,0x22:4,0x23:4
    }

    oname, osize = struct.unpack_from(">HI", d, pos)
    osize_off = pos + 2
    pos += 16
    vcnt, = struct.unpack_from(">H", d, pos); pos += 2
    for _ in range(vcnt):
        pos += 8
        _, pos = read_var(d, pos)
    pcnt, = struct.unpack_from(">H", d, pos); pos += 2
    assert pcnt == 0
    stcnt, = struct.unpack_from(">H", d, pos); pos += 2

    named_peer_idx = strs.index("NamedPeer")
    acalypha_hair_idx = strs.index("AcalyphaHair")
    orig_skin_idx = strs.index("OriginalSkin")
    queue_nino_idx = strs.index("QueueNiNodeUpdate")
    patches = []  # (start_off, end_off, replacement_bytes)

    for _ in range(stcnt):
        sname, fcnt = struct.unpack_from(">HH", d, pos); pos += 4
        for _ in range(fcnt):
            fname, = struct.unpack_from(">H", d, pos); pos += 2
            fn_str = strs[fname]
            pos += 9
            parcnt, = struct.unpack_from(">H", d, pos); pos += 2 + 4 * parcnt
            loccnt, = struct.unpack_from(">H", d, pos); pos += 2 + 4 * loccnt
            icnt, = struct.unpack_from(">H", d, pos); pos += 2
            fn_instrs = []
            for ii in range(icnt):
                ioff = pos
                op = d[pos]; pos += 1
                args = []
                if op in (0x17, 0x18, 0x19):
                    for _ in range(3 if op in (0x17, 0x19) else 2):
                        a, pos = read_var(d, pos); args.append(a)
                    vc, pos = read_var(d, pos)
                    for _ in range(vc[1]):
                        a, pos = read_var(d, pos); args.append(a)
                else:
                    for _ in range(OP_ARGS[op]):
                        a, pos = read_var(d, pos); args.append(a)
                fn_instrs.append((ii, ioff, pos, op, args))
                if fn_str in ("Inspect", "LiveSkin") and op == 0x17 and args[0] == (1, named_peer_idx):
                    dest_var = args[2]
                    assert dest_var[0] == 1
                    # Replace CALLMETHOD NamedPeer self dest (peer) -> ASSIGN dest Bool(1)
                    repl = struct.pack(">BBHBB", 0x0D, 1, dest_var[1], 5, 1)
                    patches.append((ioff, pos, repl))
                    print(f"  [PEX] Patching {fn_str}[{ii}] @{ioff}: {pos-ioff}B -> {len(repl)}B (dest={strs[dest_var[1]]})")
                elif fn_str == "NamedPeer" and op == 0x0F and args[2] == (1, orig_skin_idx):
                    # Allow NamedPeer fallback even when the local viewer is ALSO playing Acalypha!
                    dest_var = args[0]
                    assert dest_var[0] == 1
                    repl = struct.pack(">BBHBB", 0x0D, 1, dest_var[1], 5, 0)
                    patches.append((ioff, pos, repl))
                    print(f"  [PEX] Patching NamedPeer[{ii}] @{ioff}: allow viewer with OriginalSkin")
                elif fn_str == "Inspect" and op == 0x17 and args[0] == (1, queue_nino_idx):
                    # Replace peer.QueueNiNodeUpdate() with NOP (0x00) so AcalyphaPeer168.dll sets
                    # base->skinForm.skin silently without resetting FaceGen (no Dark Face bug on 0xFF peers!).
                    patches.append((ioff, pos, b"\x00"))
                    print(f"  [PEX] Patching Inspect[{ii}] @{ioff}: QueueNiNodeUpdate() -> NOP (preserves remote FaceGen)")
            # In HasAppearance, flip JMPF (0x16) right before CALLMETHOD AcalyphaHair to JMPT (0x15)
            # so Return eyeMesh && AcalyphaHair(peer) becomes Return eyeMesh || AcalyphaHair(peer)!
            if fn_str == "HasAppearance":
                for idx_i in range(1, len(fn_instrs)):
                    ii, ioff, iend, op, args = fn_instrs[idx_i]
                    if op == 0x17 and args[0] == (1, acalypha_hair_idx):
                        p_ii, p_off, p_end, p_op, p_args = fn_instrs[idx_i - 1]
                        assert p_op == 0x16, f"Expected JMPF before AcalyphaHair, got {hex(p_op)}"
                        patches.append((p_off, p_off + 1, bytes([0x15])))
                        print(f"  [PEX] Patching HasAppearance[{p_ii}] @{p_off}: JMPF -> JMPT (eyeMesh || AcalyphaHair)")

    assert len(patches) == 6, f"Expected 6 patches in PEX, found {len(patches)}"
    patches.sort(key=lambda x: x[0])
    obj_delta = 0
    for start, end, repl in reversed(patches):
        d[start:end] = repl
        obj_delta += (end - start) - len(repl)
    struct.pack_into(">I", d, osize_off, osize - obj_delta)

    pex_path.write_bytes(bytes(d))
    print(f"[OK] Patched {pex_path.name}: {len(d)} B (6 universal multiplayer + no-dark-face patches applied)")


def update_peer_psc(psc_path: pathlib.Path):
    txt = psc_path.read_text(encoding="utf-8")
    txt = txt.replace(
        "If !Enabled || !SafeToRefresh(peer) || !Temporary(peer) || !NamedPeer(peer) || !SkyrimTogetherUtils.IsRemotePlayer(peer) || Utility.IsInMenuMode()",
        "If !Enabled || !SafeToRefresh(peer) || !Temporary(peer) || !SkyrimTogetherUtils.IsRemotePlayer(peer) || Utility.IsInMenuMode()"
    )
    txt = txt.replace(
        "Bool nativePath = original.GetFormID() == 0 && NamedPeer(peer)",
        "Bool nativePath = original.GetFormID() == 0"
    )
    txt = txt.replace(
        "If !Enabled || !SafeToRefresh(peer) || peer.GetFormID() != refId || !NamedPeer(peer) || !SkyrimTogetherUtils.IsRemotePlayer(peer) || peer.GetRace() != species || Utility.IsInMenuMode()",
        "If !Enabled || !SafeToRefresh(peer) || peer.GetFormID() != refId || !SkyrimTogetherUtils.IsRemotePlayer(peer) || peer.GetRace() != species || Utility.IsInMenuMode()"
    )
    txt = txt.replace(
        "Return eyeMesh && AcalyphaHair(peer)",
        "Return eyeMesh || AcalyphaHair(peer)"
    )
    txt = txt.replace(
        "Return own && own.GetSkin() != OriginalSkin && own.GetSkin() != PeerSkin",
        "Return own && own.GetSkin() != PeerSkin"
    )
    txt = txt.replace(
        "peer.QueueNiNodeUpdate()",
        "; peer.QueueNiNodeUpdate() omitted to preserve remote FaceGen tint on 0xFF actors"
    )
    psc_path.write_text(txt, encoding="utf-8")


# ===========================================================================
# 2. Fix Acalypha_Sculpt.nif global bone indices & hairHL SMP XML shapes
# ===========================================================================
def fix_sse_skin_partition_global_indices(nif_path: pathlib.Path) -> int:
    """Fix any NiSkinPartition.vertex_data in an SSE NIF that wrote local instead of global bone indices."""
    n = ca.NifFile(nif_path)
    fixed_parts = 0
    for idx, (bt, bd) in enumerate(n.blocks):
        if bt != "NiSkinPartition":
            continue
        b = bytearray(bd)
        nparts, dsize, vsize, vdesc = struct.unpack_from("<IIIQ", b, 0)
        b3 = (vdesc >> 24) & 0xFF
        skin_off = ((b3 >> 4) & 0xF) * 4
        if skin_off == 0 or vsize == 0:
            continue
        nverts = dsize // vsize
        pos = 20 + dsize
        changed = False
        for pi in range(nparts):
            nv, nt, nb, nst, nwv = struct.unpack_from("<5H", b, pos); pos += 10
            bones = struct.unpack_from(f"<{nb}H", b, pos); pos += 2 * nb
            hvm = b[pos]; pos += 1
            vmap = struct.unpack_from(f"<{nv}H", b, pos) if hvm else None
            if hvm: pos += 2 * nv
            hvw = b[pos]; pos += 1
            vw = np.frombuffer(b, dtype="<f4", count=nv * nwv, offset=pos).reshape(nv, nwv).copy() if hvw else None
            if hvw: pos += 4 * nv * nwv
            pos += 2 * nst
            hf = b[pos]; pos += 1
            if hf and nst == 0:
                pos += 6 * nt
            hbi = b[pos]; pos += 1
            bi = np.frombuffer(b, dtype=np.uint8, count=nv * nwv, offset=pos).reshape(nv, nwv).copy() if hbi else None
            if hbi: pos += nv * nwv
            pos += 10 + 6 * nt
            if hvw and hbi:
                for lv in range(nv):
                    gv = vmap[lv] if vmap else lv
                    if gv >= nverts:
                        continue
                    v_off = 20 + gv * vsize + skin_off + 8
                    for k in range(min(4, nwv)):
                        w = float(vw[lv, k])
                        if w > 0.0:
                            lb = int(bi[lv, k])
                            gb = bones[lb] if lb < nb else 0
                            if b[v_off + k] != gb:
                                b[v_off + k] = gb
                                changed = True
                        else:
                            if b[v_off + k] != 0:
                                b[v_off + k] = 0
                                changed = True
        if changed:
            n.blocks[idx][1] = bytes(b)
            fixed_parts += 1
    if fixed_parts:
        nif_path.write_bytes(n.serialize())
        print(f"[OK] Fixed global bone indices in {nif_path.name} ({fixed_parts} skin partition block(s))")
    return fixed_parts


def fix_hair_hl_xmls(phys_dir: pathlib.Path):
    """Ensure Hair1..3.xml and Drape1..3.xml include matching <per-vertex-shape> for hairHL.nif."""
    for base in ("Hair1", "Hair2", "Hair3", "Drape1", "Drape2", "Drape3"):
        xp = phys_dir / f"{base}.xml"
        txt = xp.read_text(encoding="utf-8")
        main_shape = f"Acalypha{base}"
        hl_shape = f"Acalypha{base}HL"
        if f'name="{hl_shape}"' in txt:
            continue
        start_tag = f'<per-vertex-shape name="{main_shape}">'
        end_tag = "</per-vertex-shape>"
        s_idx = txt.find(start_tag)
        e_idx = txt.find(end_tag, s_idx)
        assert s_idx != -1 and e_idx != -1, f"Missing {start_tag} in {xp.name}"
        block = txt[s_idx:e_idx + len(end_tag)]
        hl_block = block.replace(f'name="{main_shape}"', f'name="{hl_shape}"', 1)
        txt = txt[:e_idx + len(end_tag)] + "\n  " + hl_block + txt[e_idx + len(end_tag):]
        xp.write_text(txt, encoding="utf-8")
    print("[OK] Added hairHL <per-vertex-shape> entries to Hair1..3.xml and Drape1..3.xml")


# ===========================================================================
# 3. CBBE + BodySlide + BodySlide HDT Compatibility Layer
# ===========================================================================
def extract_cbbe_physics_reference():
    """
    Extract vertex positions, bone weights for the 4 CBBE physics bones
    (NPC L/R Breast, NPC L/R Butt), their NiNode transforms, and NiSkinData
    inverse bind matrices from CBBE Body Physics.nif.
    """
    n = ca.NifFile(CBBE_PHYS_NIF)
    # Find BSTriShape 'CBBE'
    sh_idx = next(i for i, (bt, _) in enumerate(n.blocks) if bt == "BSTriShape")
    sh_bd = n.blocks[sh_idx][1]
    _, _, _, _, _, _, off = ca.parse_le_av_object(sh_bd)
    skin_ref, = struct.unpack_from("<i", sh_bd, off + 16)
    si_bt, si_bd = n.blocks[skin_ref]
    data_ref, part_ref, skel_root, bone_refs, _ = ca.parse_le_skin_instance(si_bt, si_bd)

    # Parse NiSkinData bone entries
    sd_bd = n.blocks[data_ref][1]
    sd_root_xform = sd_bd[:52]
    nbones, has_vw = struct.unpack_from("<IB", sd_bd, 52)
    assert nbones == len(bone_refs)
    pos = 57
    bone_sd_xforms = {}
    bone_node_xforms = {}
    bone_names = []
    for bi_i, bref in enumerate(bone_refs):
        nm_idx, = struct.unpack_from("<i", n.blocks[bref][1], 0)
        bname = n.strings[nm_idx]
        bone_names.append(bname)
        # NiSkinData BoneData: skin_transform(52) + bounding_sphere(16) + num_verts(2) + verts(6*nv)
        sk_xform = sd_bd[pos:pos+52]; pos += 52
        bsphere = sd_bd[pos:pos+16]; pos += 16
        nv_b, = struct.unpack_from("<H", sd_bd, pos); pos += 2
        if has_vw:
            pos += 6 * nv_b
        if bname in PHYSICS_BONES:
            bone_sd_xforms[bname] = (sk_xform, bsphere)
            _, _, _, _, node_xform, _, _ = ca.parse_le_av_object(n.blocks[bref][1])
            bone_node_xforms[bname] = node_xform

    # Parse NiSkinPartition vertex_data for positions + weights + global bone indices
    sp_bd = n.blocks[part_ref][1]
    nparts, dsize, vsize, vdesc = struct.unpack_from("<IIIQ", sp_bd, 0)
    b3 = (vdesc >> 24) & 0xFF
    skin_off = ((b3 >> 4) & 0xF) * 4
    nverts = dsize // vsize
    arr = np.frombuffer(sp_bd, dtype=np.uint8, count=dsize, offset=20).reshape(nverts, vsize)
    verts = arr[:, 0:12].copy().view("<f4").reshape(nverts, 3)
    w_f16 = arr[:, skin_off:skin_off+8].copy().view("<f2").reshape(nverts, 4).astype(np.float32)
    b_u8 = arr[:, skin_off+8:skin_off+12].copy()

    # Build (nverts, 4) physics bone weight matrix [L Breast, R Breast, L Butt, R Butt]
    pb_indices = [bone_names.index(b) for b in PHYSICS_BONES]
    phys_w = np.zeros((nverts, 4), dtype=np.float32)
    for pi, gbi in enumerate(pb_indices):
        mask = (b_u8 == gbi)
        phys_w[:, pi] = np.where(mask, w_f16, 0.0).sum(axis=1)

    print(f"[OK] Loaded CBBE Body Physics reference: {nverts} verts, max breast/butt weights={[round(float(phys_w[:,i].max()),3) for i in range(4)]}")
    return verts, phys_w, bone_node_xforms, bone_sd_xforms


def load_cbbe_osd(selected_sliders: list):
    """Read selected slider delta blocks from CBBE Body.osd."""
    raw = CBBE_BODY_OSD.read_bytes()
    assert raw[:4] == b"\x00DSO"
    ver, ndata = struct.unpack_from("<II", raw, 4)
    pos = 12
    wanted = {f"BaseShapeHR{s}": s for s in selected_sliders}
    out = {}
    for _ in range(ndata):
        sl = raw[pos]; pos += 1
        sn = raw[pos:pos+sl].decode("latin1"); pos += sl
        cnt, = struct.unpack_from("<H", raw, pos); pos += 2
        if sn in wanted:
            # Structured array of (uint16 idx, 3x float32)
            dt = np.dtype([("idx", "<u2"), ("d", "<f4", 3)])
            recs = np.frombuffer(raw, dtype=dt, count=cnt, offset=pos)
            out[wanted[sn]] = (recs["idx"].copy(), recs["d"].copy())
        pos += cnt * 14
    print(f"[OK] Loaded {len(out)}/{len(selected_sliders)} sliders from CBBE Body.osd")
    return out


def knn_transfer_indices(src_verts: np.ndarray, dst_verts: np.ndarray, k: int = 4, batch: int = 1024):
    """Pure-numpy batched k-NN (returns idxs (N, k), weights (N, k), min_dist (N,))."""
    n_dst = len(dst_verts)
    idxs = np.empty((n_dst, k), dtype=np.int32)
    dists = np.empty((n_dst, k), dtype=np.float32)
    src_sq = (src_verts ** 2).sum(axis=1)  # (M,)
    for s in range(0, n_dst, batch):
        e = min(n_dst, s + batch)
        q = dst_verts[s:e]  # (B, 3)
        q_sq = (q ** 2).sum(axis=1, keepdims=True)
        d2 = np.maximum(0.0, q_sq + src_sq[None, :] - 2.0 * (q @ src_verts.T))
        part = np.argpartition(d2, k, axis=1)[:, :k]
        row = np.arange(e - s)[:, None]
        pd2 = d2[row, part]
        order = np.argsort(pd2, axis=1)
        idxs[s:e] = part[row, order]
        dists[s:e] = np.sqrt(pd2[row, order])
    inv_w = 1.0 / (dists + 1e-4)
    w = inv_w / inv_w.sum(axis=1, keepdims=True)
    return idxs, w, dists[:, 0]


def make_ninode_block(name_idx: int, transform_52b: bytes) -> bytes:
    """Build a minimal leaf NiNode block (flags=14, no extras/ctrl/coll/children/effects)."""
    return (
        struct.pack("<iIiI", name_idx, 0, -1, 14)
        + transform_52b
        + struct.pack("<iII", -1, 0, 0)
    )


def append_children_to_ninode(bd: bytes, new_children: list) -> bytes:
    name_idx, extras, ctrl_ref, flags, transform, coll_ref, off = ca.parse_le_av_object(bd)
    nch, = struct.unpack_from("<I", bd, off); off += 4
    children = list(struct.unpack_from(f"<{nch}i", bd, off)) if nch else []
    off += 4 * nch
    rest = bd[off:]
    children.extend(new_children)
    out = bytearray(struct.pack("<iI", name_idx, len(extras)))
    if extras:
        out += struct.pack(f"<{len(extras)}i", *extras)
    out += struct.pack("<iI", ctrl_ref, flags) + transform + struct.pack("<iI", coll_ref, len(children))
    if children:
        out += struct.pack(f"<{len(children)}i", *children)
    out += rest
    return bytes(out)


def add_cbbe_physics_bones_to_nif(src_nif: pathlib.Path, dst_nif: pathlib.Path, cbbe_verts, cbbe_phys_w, bone_node_xforms, bone_sd_xforms):
    """
    Add NPC L/R Breast and NPC L/R Butt bones & transferred weights to every
    skinned BSTriShape in src_nif whose vertices lie near the breast/butt zones,
    preserving ALL existing SMP cloth bones and writing valid SSE global bone indices.
    """
    n = ca.NifFile(src_nif)
    # Collect existing NiNode names -> block index
    existing_nodes = {}
    for i, (bt, bd) in enumerate(n.blocks):
        if bt == "NiNode":
            ni, = struct.unpack_from("<i", bd, 0)
            if 0 <= ni < len(n.strings):
                existing_nodes[n.strings[ni]] = i

    # Ensure the 4 physics NiNodes exist under root NiNode (block 0)
    added_root_children = []
    for bn in PHYSICS_BONES:
        if bn not in existing_nodes:
            ni = n.add_string(bn)
            blk_idx = len(n.blocks)
            n.blocks.append(["NiNode", make_ninode_block(ni, bone_node_xforms[bn])])
            existing_nodes[bn] = blk_idx
            added_root_children.append(blk_idx)
    if added_root_children:
        n.blocks[0][1] = append_children_to_ninode(n.blocks[0][1], added_root_children)

    # Process each skinned BSTriShape
    for sh_idx, (bt, sh_bd) in enumerate(n.blocks):
        if bt != "BSTriShape":
            continue
        _, _, _, _, _, _, off = ca.parse_le_av_object(sh_bd)
        skin_ref, = struct.unpack_from("<i", sh_bd, off + 16)
        if skin_ref < 0:
            continue
        si_bt, si_bd = n.blocks[skin_ref]
        data_ref, part_ref, skel_root, bone_refs, si_tail = ca.parse_le_skin_instance(si_bt, si_bd)

        # Read vertices & existing weights from NiSkinPartition
        sp_bd = n.blocks[part_ref][1]
        nparts, dsize, vsize, vdesc = struct.unpack_from("<IIIQ", sp_bd, 0)
        b3 = (vdesc >> 24) & 0xFF
        skin_off = ((b3 >> 4) & 0xF) * 4
        if skin_off == 0 or vsize == 0:
            continue
        nverts = dsize // vsize
        vbuf = bytearray(sp_bd[20:20 + dsize])
        arr = np.frombuffer(vbuf, dtype=np.uint8).reshape(nverts, vsize)
        verts = arr[:, 0:12].copy().view("<f4").reshape(nverts, 3)

        # Transfer physics weights from CBBE Body Physics
        idxs, kw, min_d = knn_transfer_indices(cbbe_verts, verts, k=4)
        tw = (cbbe_phys_w[idxs] * kw[:, :, None]).sum(axis=1)  # (nverts, 4)
        # Attenuate smoothly beyond 3.5 units from body surface so loose capes/chains aren't pulled
        falloff = np.clip(1.0 - np.maximum(0.0, min_d - 2.0) / 3.5, 0.0, 1.0)
        tw *= falloff[:, None]
        tw[tw < 0.02] = 0.0

        # Check which of the 4 physics bones actually have non-zero influence on this shape
        active_pb = [pi for pi in range(4) if tw[:, pi].max() >= 0.02]
        if not active_pb:
            continue

        # Identify existing SMP cloth bones in this shape (NEVER overwrite their weights!)
        cur_bone_names = [n.strings[struct.unpack_from("<i", n.blocks[br][1], 0)[0]] for br in bone_refs]
        smp_bone_indices = {bi for bi, bn in enumerate(cur_bone_names) if bn.startswith("Aca") or "Skirt" in bn}

        # Append needed physics bones to bone_refs + NiSkinData
        pb_global_idx = {}
        new_bones_added = []
        for pi in active_pb:
            bn = PHYSICS_BONES[pi]
            if bn in cur_bone_names:
                pb_global_idx[pi] = cur_bone_names.index(bn)
            else:
                gidx = len(bone_refs)
                bone_refs.append(existing_nodes[bn])
                cur_bone_names.append(bn)
                pb_global_idx[pi] = gidx
                new_bones_added.append((bn, pi))

        # Rebuild NiSkinInstance
        new_si = struct.pack("<iiiI", data_ref, part_ref, skel_root, len(bone_refs))
        new_si += struct.pack(f"<{len(bone_refs)}i", *bone_refs) + si_tail
        n.blocks[skin_ref][1] = new_si

        # Parse existing weights/bidx from vbuf (already global!)
        cur_w = arr[:, skin_off:skin_off+8].copy().view("<f2").reshape(nverts, 4).astype(np.float32)
        cur_bi = arr[:, skin_off+8:skin_off+12].copy()

        # Merge physics weights into vertices (never touching vertices dominated by SMP cloth bones)
        new_w = cur_w.copy()
        new_bi = cur_bi.copy()
        bone_vert_lists = {bn: [] for bn, _ in new_bones_added}

        for vi in range(nverts):
            p_row = tw[vi]
            if p_row.max() < 0.02:
                continue
            # Preserve any SMP cloth bone weights untouched
            has_smp = any((int(cur_bi[vi, k]) in smp_bone_indices and cur_w[vi, k] > 0.01) for k in range(4))
            if has_smp:
                continue
            # Scale down existing weights by (1 - sum_p) and insert physics weights
            pairs = {}
            p_sum = float(p_row.sum())
            scale = max(0.0, 1.0 - p_sum)
            for k in range(4):
                w = float(cur_w[vi, k]) * scale
                if w > 1e-4:
                    gb = int(cur_bi[vi, k])
                    pairs[gb] = pairs.get(gb, 0.0) + w
            for pi in active_pb:
                pw = float(p_row[pi])
                if pw >= 0.02:
                    gb = pb_global_idx[pi]
                    pairs[gb] = pairs.get(gb, 0.0) + pw
            top4 = sorted(pairs.items(), key=lambda x: x[1], reverse=True)[:4]
            s = sum(w for _, w in top4)
            if s <= 0.0:
                continue
            new_w[vi, :] = 0.0
            new_bi[vi, :] = 0
            for k, (gb, w) in enumerate(top4):
                nw = w / s
                new_w[vi, k] = nw
                new_bi[vi, k] = gb
                for bn, pi in new_bones_added:
                    if gb == pb_global_idx[pi]:
                        bone_vert_lists[bn].append((vi, nw))

        # Write updated weights + global bone indices back to vbuf
        arr[:, skin_off:skin_off+8] = np.clip(new_w, 0.0, 1.0).astype("<f2").view(np.uint8).reshape(nverts, 8)
        arr[:, skin_off+8:skin_off+12] = new_bi

        # Update NiSkinData (append new BoneData blocks)
        if new_bones_added:
            sd_bd = bytearray(n.blocks[data_ref][1])
            old_nb, has_vw = struct.unpack_from("<IB", sd_bd, 52)
            struct.pack_into("<I", sd_bd, 52, old_nb + len(new_bones_added))
            for bn, _ in new_bones_added:
                sk_xform, bsphere = bone_sd_xforms[bn]
                vlist = bone_vert_lists[bn]
                sd_bd += sk_xform + bsphere + struct.pack("<H", len(vlist) if has_vw else 0)
                if has_vw:
                    for vi, w in vlist:
                        sd_bd += struct.pack("<Hf", vi, w)
            n.blocks[data_ref][1] = bytes(sd_bd)

        # Rebuild NiSkinPartition sub-partitions so partition.bones / vw / bi match new_w & new_bi
        pos = 20 + dsize
        new_sp = bytearray(struct.pack("<IIIQ", nparts, len(vbuf), vsize, vdesc))
        new_sp += bytes(vbuf)
        for pi_idx in range(nparts):
            nv, nt, nb, nst, nwv = struct.unpack_from("<5H", sp_bd, pos); pos += 10
            old_bones = list(struct.unpack_from(f"<{nb}H", sp_bd, pos)); pos += 2 * nb
            hvm = sp_bd[pos]; pos += 1
            vmap = list(struct.unpack_from(f"<{nv}H", sp_bd, pos)) if hvm else None
            if hvm: pos += 2 * nv
            hvw = sp_bd[pos]; pos += 1
            if hvw: pos += 4 * nv * nwv
            strip_lens = list(struct.unpack_from(f"<{nst}H", sp_bd, pos)) if nst else []
            pos += 2 * nst
            hf = sp_bd[pos]; pos += 1
            if hf and nst == 0:
                tris_raw = sp_bd[pos:pos + 6 * nt]; pos += 6 * nt
            else:
                tris_raw = b""
            hbi = sp_bd[pos]; pos += 1
            if hbi: pos += nv * nwv
            tail_part = sp_bd[pos:pos + 10 + 6 * nt]; pos += 10 + 6 * nt

            # Collect all global bones used by vertices in this partition
            p_bones = list(old_bones)
            p_bone_to_local = {gb: li for li, gb in enumerate(p_bones)}
            p_vw = np.zeros((nv, 4), dtype=np.float32)
            p_bi = np.zeros((nv, 4), dtype=np.uint8)
            for lv in range(nv):
                gv = vmap[lv] if vmap else lv
                for k in range(4):
                    w = float(new_w[gv, k])
                    if w > 0.0:
                        gb = int(new_bi[gv, k])
                        if gb not in p_bone_to_local:
                            p_bone_to_local[gb] = len(p_bones)
                            p_bones.append(gb)
                        p_vw[lv, k] = w
                        p_bi[lv, k] = p_bone_to_local[gb]

            new_sp += struct.pack("<5H", nv, nt, len(p_bones), 0, 4)
            new_sp += struct.pack(f"<{len(p_bones)}H", *p_bones)
            new_sp += struct.pack("<B", hvm)
            if hvm:
                new_sp += struct.pack(f"<{nv}H", *vmap)
            new_sp += struct.pack("<B", 1)
            new_sp += p_vw.astype("<f4").tobytes()
            new_sp += struct.pack("<B", hf)
            new_sp += tris_raw
            new_sp += struct.pack("<B", 1)
            new_sp += p_bi.astype(np.uint8).tobytes()
            new_sp += tail_part

        n.blocks[part_ref][1] = bytes(new_sp)

    dst_nif.parent.mkdir(parents=True, exist_ok=True)
    dst_nif.write_bytes(n.serialize())


def generate_osd_for_nif(nif_path: pathlib.Path, osd_path: pathlib.Path, cbbe_verts: np.ndarray, cbbe_sliders: dict):
    """
    Project CBBE Body.osd slider deltas onto every BSTriShape in nif_path
    and write a valid BodySlide binary .osd file + return list of (shape_name, slider_entries).
    """
    n = ca.NifFile(nif_path)
    osd_blocks = []  # (block_name, idxs_u16, deltas_f32)
    shape_names = []

    # Pre-expand CBBE slider deltas into dense (M, 3) arrays once per slider
    # Wait: pass pre-expanded dict for speed!
    for idx, (bt, bd) in enumerate(n.blocks):
        if bt != "BSTriShape":
            continue
        ni, = struct.unpack_from("<i", bd, 0)
        sname = n.strings[ni]
        _, _, _, _, _, _, off = ca.parse_le_av_object(bd)
        skin_ref, = struct.unpack_from("<i", bd, off + 16)
        if skin_ref < 0:
            continue
        si_bt, si_bd = n.blocks[skin_ref]
        _, part_ref, _, _, _ = ca.parse_le_skin_instance(si_bt, si_bd)
        sp_bd = n.blocks[part_ref][1]
        _, dsize, vsize, _ = struct.unpack_from("<IIIQ", sp_bd, 0)
        if vsize < 12 or dsize == 0:
            continue
        nverts = dsize // vsize
        arr = np.frombuffer(sp_bd, dtype=np.uint8, count=dsize, offset=20).reshape(nverts, vsize)
        verts = arr[:, 0:12].copy().view("<f4").reshape(nverts, 3)
        shape_names.append(sname)

        idxs, kw, min_d = knn_transfer_indices(cbbe_verts, verts, k=4)
        # Smooth falloff for vertices far from torso/legs (e.g. hanging cape hems)
        falloff = np.clip(1.0 - np.maximum(0.0, min_d - 3.0) / 5.0, 0.0, 1.0)

        for sl_name, dense_delta in cbbe_sliders.items():
            proj = (dense_delta[idxs] * kw[:, :, None]).sum(axis=1) * falloff[:, None]
            mag = np.linalg.norm(proj, axis=1)
            nz = np.where(mag > 1e-4)[0]
            if len(nz) > 0:
                osd_blocks.append((f"{sname}{sl_name}", nz.astype(np.uint16), proj[nz].astype(np.float32)))

    # Write binary .osd
    out = bytearray(b"\x00DSO")
    out += struct.pack("<II", 1, len(osd_blocks))
    for bname, nz_idx, nz_d in osd_blocks:
        bb = bname.encode("latin1")
        out += struct.pack("<B", len(bb)) + bb + struct.pack("<H", len(nz_idx))
        dt = np.dtype([("idx", "<u2"), ("d", "<f4", 3)])
        rec = np.empty(len(nz_idx), dtype=dt)
        rec["idx"] = nz_idx
        rec["d"] = nz_d
        out += rec.tobytes()
    osd_path.parent.mkdir(parents=True, exist_ok=True)
    osd_path.write_bytes(bytes(out))
    return shape_names, {bname for bname, _, _ in osd_blocks}


def build_cbbe_bodyslide_layer(stage_core: pathlib.Path, stage_cbbe: pathlib.Path):
    cbbe_verts, cbbe_phys_w, bone_node_xforms, bone_sd_xforms = extract_cbbe_physics_reference()

    # 1. Add CBBE/HDT breast & butt physics weights to body + fitted outfit meshes
    physics_targets = [
        "meshes/acalypha_player/body/femalebody_0.nif",
        "meshes/acalypha_player/body/femalebody_1.nif",
        "meshes/acalypha_player/armor3/DarkFeathersBody_0.nif",
        "meshes/acalypha_player/armor3/DarkFeathersBody_1.nif",
        "meshes/acalypha_player/armor1/WWTorso_0.nif",
        "meshes/acalypha_player/armor1/WWTorso_1.nif",
        "meshes/acalypha_player/armor1/WitchTop_0.nif",
        "meshes/acalypha_player/armor1/WitchTop_1.nif",
        "meshes/acalypha_player/armor1/WitchPants_0.nif",
        "meshes/acalypha_player/armor1/WitchPants_1.nif",
        "meshes/acalypha_player/armor1/WitchLower_0.nif",
        "meshes/acalypha_player/armor1/WitchLower_1.nif",
        "meshes/acalypha_player/armor2/FurRobe_0.nif",
        "meshes/acalypha_player/armor2/FurRobe_1.nif",
        "meshes/acalypha_player/armor2/HHChest_0.nif",
        "meshes/acalypha_player/armor2/HHChest_1.nif",
        "meshes/acalypha_player/armor3/Sis_0.nif",
        "meshes/acalypha_player/armor3/Sis_1.nif",
        "meshes/acalypha_player/armor2/BrownStockings_0.nif",
        "meshes/acalypha_player/armor2/BrownStockings_1.nif",
    ]
    for rel in physics_targets:
        add_cbbe_physics_bones_to_nif(
            stage_core / rel, stage_cbbe / rel,
            cbbe_verts, cbbe_phys_w, bone_node_xforms, bone_sd_xforms
        )
    print(f"[OK] Generated {len(physics_targets)} CBBE/BodySlide HDT physics-weighted meshes")

    # 2. Build BodySlide .osp, .osd, SliderGroups, SliderPresets
    slider_names = [
        "Breasts", "BreastsSmall", "BreastCleavage", "BreastGravity2",
        "Waist", "Hips", "BigButt", "Butt", "ButtSmall",
        "Thighs", "SlimThighs", "ChubbyLegs", "ChubbyArms",
        "Belly", "BigBelly", "BigTorso", "VanillaSSEHi", "VanillaSSELo",
    ]
    raw_sliders = load_cbbe_osd(slider_names)
    dense_sliders = {}
    for sl_name, (s_idx, s_d) in raw_sliders.items():
        arr = np.zeros((len(cbbe_verts), 3), dtype=np.float32)
        arr[s_idx] = s_d
        dense_sliders[sl_name] = arr

    bs_root = stage_cbbe / "CalienteTools" / "BodySlide"
    shapedata = bs_root / "ShapeData" / "Acalypha"
    shapedata.mkdir(parents=True, exist_ok=True)

    # SliderSet definitions: (DisplayName, src_rel_1_nif, out_path, out_file_base)
    sets_def = [
        ("Acalypha - Body (CBBE HDT)",            "meshes/acalypha_player/body/femalebody_1.nif",           r"meshes\acalypha_player\body",   "femalebody"),
        ("Acalypha - Dark Feathers Body (HDT)",   "meshes/acalypha_player/armor3/DarkFeathersBody_1.nif",   r"meshes\acalypha_player\armor3", "DarkFeathersBody"),
        ("Acalypha - Witch Top (CBBE HDT)",       "meshes/acalypha_player/armor1/WitchTop_1.nif",           r"meshes\acalypha_player\armor1", "WitchTop"),
        ("Acalypha - Witch Pants (CBBE HDT)",     "meshes/acalypha_player/armor1/WitchPants_1.nif",         r"meshes\acalypha_player\armor1", "WitchPants"),
        ("Acalypha - Witch Lower (CBBE HDT)",     "meshes/acalypha_player/armor1/WitchLower_1.nif",         r"meshes\acalypha_player\armor1", "WitchLower"),
        ("Acalypha - Fur Robe (CBBE HDT)",        "meshes/acalypha_player/armor2/FurRobe_1.nif",            r"meshes\acalypha_player\armor2", "FurRobe"),
        ("Acalypha - Dark Tunic (CBBE HDT)",      "meshes/acalypha_player/armor3/Sis_1.nif",                r"meshes\acalypha_player\armor3", "Sis"),
        ("Acalypha - Stockings (CBBE HDT)",       "meshes/acalypha_player/armor2/BrownStockings_1.nif",     r"meshes\acalypha_player\armor2", "BrownStockings"),
    ]

    osp_lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<SliderSetInfo version="1">']
    group_members = []

    for set_name, rel_nif, out_path, out_base in sets_def:
        src_nif = stage_cbbe / rel_nif
        sd_nif = shapedata / f"{out_base}.nif"
        sd_osd = shapedata / f"{out_base}.osd"
        shutil.copy2(src_nif, sd_nif)
        shapes, avail_blocks = generate_osd_for_nif(sd_nif, sd_osd, cbbe_verts, dense_sliders)
        group_members.append(set_name)

        osp_lines.append(f'    <SliderSet name="{set_name}">')
        osp_lines.append('        <DataFolder>Acalypha</DataFolder>')
        osp_lines.append(f'        <SourceFile>{out_base}.nif</SourceFile>')
        osp_lines.append(f'        <OutputPath>{out_path}</OutputPath>')
        osp_lines.append(f'        <OutputFile GenWeights="true">{out_base}</OutputFile>')
        for sn in shapes:
            osp_lines.append(f'        <Shape target="{sn}">{sn}</Shape>')
        for sl_name in dense_sliders.keys():
            datas = [sn for sn in shapes if f"{sn}{sl_name}" in avail_blocks]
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
    (bs_root / "SliderSets" / "Acalypha - CBBE BodySlide HDT.osp").write_text("\n".join(osp_lines) + "\n", encoding="utf-8")

    # SliderGroups
    (bs_root / "SliderGroups").mkdir(parents=True, exist_ok=True)
    sg_lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<SliderGroups>']
    for grp in ("Acalypha", "Acalypha CBBE Physics", "CBBE"):
        sg_lines.append(f'    <Group name="{grp}">')
        for m in group_members:
            sg_lines.append(f'        <Member name="{m}"/>')
        sg_lines.append('    </Group>')
    sg_lines.append('</SliderGroups>')
    (bs_root / "SliderGroups" / "Acalypha.xml").write_text("\n".join(sg_lines) + "\n", encoding="utf-8")

    # SliderPreset calibrated to Acalypha's slender proportions for CBBE + Vanilla HDT armors
    (bs_root / "SliderPresets").mkdir(parents=True, exist_ok=True)
    preset_xml = """<?xml version="1.0" encoding="UTF-8"?>
<SliderPresets>
    <Preset name="Acalypha - Original Proportions (CBBE)" set="CBBE Body Physics">
        <Group name="Acalypha"/>
        <Group name="Acalypha CBBE Physics"/>
        <Group name="CBBE"/>
        <Group name="CBBE Bodies"/>
        <SetSlider name="BreastsSmall" size="small" value="35"/>
        <SetSlider name="BreastsSmall" size="big" value="15"/>
        <SetSlider name="BreastCleavage" size="small" value="15"/>
        <SetSlider name="BreastCleavage" size="big" value="25"/>
        <SetSlider name="BreastGravity2" size="small" value="10"/>
        <SetSlider name="BreastGravity2" size="big" value="15"/>
        <SetSlider name="Waist" size="small" value="30"/>
        <SetSlider name="Waist" size="big" value="15"/>
        <SetSlider name="ButtSmall" size="small" value="20"/>
        <SetSlider name="ButtSmall" size="big" value="0"/>
        <SetSlider name="SlimThighs" size="small" value="35"/>
        <SetSlider name="SlimThighs" size="big" value="15"/>
    </Preset>
</SliderPresets>
"""
    (bs_root / "SliderPresets" / "Acalypha - Original Proportions (CBBE).xml").write_text(preset_xml, encoding="utf-8")
    print(f"[OK] Built BodySlide .osp, .osd ({len(sets_def)} sets), SliderGroups, and CBBE Preset")


# ===========================================================================
# 4. Write FOMOD (v0.1 Beta) & Docs
# ===========================================================================
def write_fomod_and_docs(stage: pathlib.Path):
    info_xml = """<?xml version="1.0" encoding="UTF-8"?>
<fomod>
  <Name>Acalypha - v0.1 Beta (Skyrim SE / Together / CBBE-HDT)</Name>
  <Author>asbatatasquevoam</Author>
  <Version>0.1.0-beta</Version>
  <Website>https://github.com/asbatatasquevoam/witchy</Website>
  <Description>Preset completo, aparência, roupas modulares, cajado, magias e física Faster HDT-SMP da Acalypha para Skyrim SE / AE e Skyrim Together Reborn, com camada de compatibilidade para CBBE, BodySlide e BodySlide HDT.</Description>
</fomod>
"""
    module_xml = """<?xml version="1.0" encoding="UTF-8"?>
<config xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="http://qconsulting.ca/fo3/ModConfig5.0.xsd">
  <moduleName>Acalypha - v0.1 Beta (Skyrim SE / Together / CBBE-HDT)</moduleName>
  <moduleImage path="fomod\\images\\main.png" />
  <requiredInstallFiles>
    <folder source="00_Core" destination="" priority="0" />
  </requiredInstallFiles>
  <installSteps order="Explicit">
    <installStep name="1. Seu personagem neste PC">
      <optionalFileGroups order="Explicit">
        <group name="Ambas as opções incluem suporte completo a Skyrim Together Reborn (para ver qualquer jogador usando o preset Acalypha)." type="SelectExactlyOne">
          <plugins order="Explicit">
            <plugin name="Eu jogo como Acalypha (Solo e Co-op)">
              <description>Aplica o corpo, mãos escuras, unhas longas e pés da Acalypha ao seu personagem feminino em raças compatíveis. Inclui o plugin SKSE AcalyphaPeer168.dll para enxergar também outros jogadores usando o preset no Skyrim Together Reborn.</description>
              <image path="fomod\\images\\hair3.png" />
              <files>
                <folder source="01_PlayerBody" destination="" priority="1" />
              </files>
              <typeDescriptor><type name="Recommended" /></typeDescriptor>
            </plugin>
            <plugin name="Eu jogo com outro personagem (Co-op Viewer)">
              <description>Mantém o corpo e rosto do seu próprio personagem intactos e aplica automaticamente a aparência da Acalypha em qualquer outro jogador do Skyrim Together Reborn que esteja usando o preset (com atalho Shift + F8 para atualização manual).</description>
              <image path="fomod\\images\\main.png" />
              <files>
                <folder source="02_CoopMode" destination="" priority="1" />
              </files>
              <typeDescriptor><type name="Optional" /></typeDescriptor>
            </plugin>
          </plugins>
        </group>
      </optionalFileGroups>
    </installStep>
    <installStep name="2. Compatibilidade CBBE / BodySlide / BodySlide HDT">
      <optionalFileGroups order="Explicit">
        <group name="Escolha a camada de física corporal e suporte ao BodySlide" type="SelectExactlyOne">
          <plugins order="Explicit">
            <plugin name="CBBE + BodySlide + BodySlide HDT (Recomendado)">
              <description>Adiciona ossos de física corporal (NPC L/R Breast e NPC L/R Butt) compatíveis com CBBE/CBPC/FSMP no corpo e nas roupas ajustadas, mantendo 100% da física Faster HDT-SMP nos cabelos, capas, mantos e saias e preservando todas as texturas 4K sem distorções. Inclui SliderSets (.osp/.osd), SliderGroups e Preset de proporções para o BodySlide e BodySlide HDT.</description>
              <image path="fomod\\images\\hair1.png" />
              <files>
                <folder source="03_CBBE_BodySlide_HDT" destination="" priority="2" />
              </files>
              <typeDescriptor><type name="Recommended" /></typeDescriptor>
            </plugin>
            <plugin name="Standalone Puro (Sem arquivos BodySlide)">
              <description>Usa apenas os meshes standalone originais com física Faster HDT-SMP nos cabelos e roupas, sem adicionar ossos de física corporal CBBE ou arquivos do BodySlide.</description>
              <image path="fomod\\images\\eyes1.png" />
              <files />
              <typeDescriptor><type name="Optional" /></typeDescriptor>
            </plugin>
          </plugins>
        </group>
      </optionalFileGroups>
    </installStep>
  </installSteps>
</config>
"""
    (stage / "fomod" / "info.xml").write_text(info_xml, encoding="utf-8")
    (stage / "fomod" / "ModuleConfig.xml").write_text(module_xml, encoding="utf-8")

    readme = """# Acalypha - v0.1 Beta (Skyrim SE / Together Reborn / CBBE + BodySlide HDT)

Versão unificada e compatibilizada do mod jogável da **Acalypha** para **Skyrim Special Edition / AE (1.7.104)**, **Skyrim Together Reborn**, **Faster HDT-SMP**, **CBBE**, **BodySlide** e **BodySlide HDT**.

## Principais Melhorias da v0.1 Beta
1. **Visibilidade Universal no Skyrim Together Reborn:**
   - O plugin SKSE `AcalyphaPeer168.dll` agora está no núcleo (`00_Core`) para **ambas** as opções do FOMOD (`Eu jogo como Acalypha` e `Eu jogo com outro personagem`).
   - O script `AcalyphaPeerAppearance.pex` foi atualizado para aplicar o bridge nativo `base == 0` para **qualquer jogador remoto** que esteja usando os presets da Acalypha (não mais restrito apenas ao nome `"Hilda"`, mantendo `"Hilda"` como fallback extra).
   - Atalho manual de diagnóstico/refresh no co-op: mire no jogador remoto e pressione **Shift + F8**.
2. **Camada de Compatibilidade CBBE + BodySlide + BodySlide HDT (`03_CBBE_BodySlide_HDT`):**
   - Pesos de física corporal (`NPC L Breast`, `NPC R Breast`, `NPC L Butt`, `NPC R Butt`) transferidos diretamente da malha `CBBE Body Physics` para o corpo e roupas ajustadas da Acalypha, **mantendo intactos 100% dos ossos e XMLs Faster HDT-SMP** das capas, saias, mantos e cabelos e **preservando as UVs das texturas 4K** (zero glitches de textura).
   - Arquivos completos para BodySlide / BodySlide HDT em `CalienteTools/BodySlide/`:
     - `SliderSets/Acalypha - CBBE BodySlide HDT.osp` + `ShapeData/Acalypha/*.nif` e `*.osd`
     - `SliderGroups/Acalypha.xml`
     - `SliderPresets/Acalypha - Original Proportions (CBBE).xml` (calibra também armaduras CBBE vanilla para as proporções da Acalypha).
3. **Correções de Meshes e Física:**
   - Corrigidos os índices de ossos globais em `SKSE/Plugins/CharGen/Acalypha_Sculpt.nif`.
   - Corrigidos os XMLs `Hair1..3.xml` e `Drape1..3.xml` para cobrir também os shapes `hairHL.nif` (`AcalyphaHair*HL` / `AcalyphaDrape*HL`), eliminando avisos de shape ausente no Faster HDT-SMP.

## Instalação no MO2
1. Instale o arquivo `Acalypha - v0.1 Beta (SSE).zip` pelo MO2 em **todos os PCs** do co-op (desative versões antigas antes).
2. No FOMOD:
   - **Passo 1:** Escolha *Eu jogo como Acalypha* no PC de quem joga com o preset, ou *Eu jogo com outro personagem* nos PCs dos amigos.
   - **Passo 2:** Escolha *CBBE + BodySlide + BodySlide HDT (Recomendado)* se você usa CBBE/BodySlide/BodySlide HDT.
3. Mantenha `AcalyphaAppearance.esp` acima de `AcalyphaGear.esp` na mesma ordem de carga em todos os PCs.
4. *(Opcional)* No BodySlide / BodySlide HDT, selecione o grupo **Acalypha** e o preset **Acalypha - Original Proportions (CBBE)** caso queira ajustar proporções e rodar Batch Build.
"""
    (stage / "00_Core" / "Docs" / "README - Acalypha v0.1 Beta.md").write_text(readme, encoding="utf-8")
    print("[OK] Wrote v0.1 Beta FOMOD and README")


def pack_zip(src_dir: pathlib.Path, out_zip: pathlib.Path):
    if out_zip.exists():
        out_zip.unlink()
    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for f in sorted(src_dir.rglob("*")):
            if f.is_file():
                zf.write(f, f.relative_to(src_dir).as_posix())
    print(f"[OK] Packed {out_zip.name} ({out_zip.stat().st_size / (1024*1024):.2f} MB)")


def main():
    if STAGE.exists():
        shutil.rmtree(STAGE)
    shutil.copytree(V168, STAGE)
    print(f"[OK] Copied v1.6.8 base to {STAGE}")

    # Step 2: Universal multiplayer DLL + patched script
    core = STAGE / "00_Core"
    coop = STAGE / "02_CoopMode"
    (core / "SKSE" / "Plugins").mkdir(parents=True, exist_ok=True)
    shutil.move(str(coop / "SKSE" / "Plugins" / "AcalyphaPeer168.dll"),
                str(core / "SKSE" / "Plugins" / "AcalyphaPeer168.dll"))
    shutil.rmtree(coop / "SKSE")
    shutil.move(str(coop / "Docs" / "AcalyphaPeer168"),
                str(core / "Docs" / "AcalyphaPeer168"))
    shutil.rmtree(coop / "Docs")

    patch_peer_pex(core / "scripts" / "AcalyphaPeerAppearance.pex")
    update_peer_psc(core / "Source" / "Scripts" / "AcalyphaPeerAppearance.psc")

    # Step 3: Fix Sculpt NIF + hairHL XMLs
    fix_sse_skin_partition_global_indices(core / "SKSE" / "Plugins" / "CharGen" / "Acalypha_Sculpt.nif")
    fix_hair_hl_xmls(core / "meshes" / "acalypha_player" / "physics")

    # Step 4: CBBE + BodySlide + BodySlide HDT Compatibility Layer
    cbbe_layer = STAGE / "03_CBBE_BodySlide_HDT"
    cbbe_layer.mkdir(parents=True, exist_ok=True)
    build_cbbe_bodyslide_layer(core, cbbe_layer)

    # Step 5: FOMOD, Docs & ZIP
    write_fomod_and_docs(STAGE)
    pack_zip(STAGE, OUT_ZIP)


if __name__ == "__main__":
    main()
