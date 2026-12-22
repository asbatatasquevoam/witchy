#!/usr/bin/env python3
"""
Full 3D surface-correspondence UNP -> CBBE UV texture baker:
  - Bakes femalebody_1.dds, femalebody_1_msn.dds (abs/muscles!), femalebody_1_s.dds, femalebody_1_sk.dds
    combining BOTH femalebody_1.nif AND femalefeet_1.nif so feet are porcelain (never black)!
  - Bakes femalehands_1.dds, _msn.dds, _s.dds, _sk.dds onto CBBE Hands UV.
"""
import pathlib
import struct
import sys
import numpy as np
from PIL import Image

SCRATCH = pathlib.Path(r"C:\Users\cesar\.gemini\antigravity\brain\d41574ab-e08a-4526-a3ff-7a7cf71121d0\scratch")
sys.path.insert(0, str(SCRATCH))
import convert_assets as ca

V168_CORE = SCRATCH / "v168_unpacked" / "00_Core"
MO2_MODS = pathlib.Path(r"C:\Modding\MO2\mods")
CBBE_DIR = [p for p in MO2_MODS.iterdir() if "CBBE-" in p.name][0]
CBBE_SD = CBBE_DIR / "CalienteTools" / "BodySlide" / "ShapeData" / "CBBE"
OUT_DIR = SCRATCH / "baked_cbbe_tex"


def extract_shape_geom(nif_path: pathlib.Path, shape_idx: int = 0):
    n = ca.NifFile(nif_path)
    shapes = [i for i, (bt, _) in enumerate(n.blocks) if bt == "BSTriShape"]
    bd = n.blocks[shapes[shape_idx]][1]
    _, _, _, _, _, _, off = ca.parse_le_av_object(bd)
    sk_ref, = struct.unpack_from("<i", bd, off + 16)
    si_bt, si_bd = n.blocks[sk_ref]
    _, part_ref, _, _, _ = ca.parse_le_skin_instance(si_bt, si_bd)
    sp_bd = n.blocks[part_ref][1]
    nparts, dsize, vsize, vdesc = struct.unpack_from("<IIIQ", sp_bd, 0)
    b1 = (vdesc >> 8) & 0xFF
    uv_off = b1 * 4
    nverts = dsize // vsize
    arr = np.frombuffer(sp_bd, dtype=np.uint8, count=dsize, offset=20).reshape(nverts, vsize)
    verts = arr[:, 0:12].copy().view("<f4").reshape(nverts, 3)
    uvs = arr[:, uv_off:uv_off+4].copy().view("<f2").reshape(nverts, 2).astype(np.float32)

    q = 20 + dsize
    all_tris = []
    for _ in range(nparts):
        nv, nt, nb, nst, nwv = struct.unpack_from("<5H", sp_bd, q); q += 10
        q += 2 * nb
        hvm = sp_bd[q]; q += 1
        if hvm: q += 2 * nv
        hvw = sp_bd[q]; q += 1
        if hvw: q += 4 * nv * nwv
        q += 2 * nst
        hf = sp_bd[q]; q += 1
        if hf and nst == 0: q += 6 * nt
        hbi = sp_bd[q]; q += 1
        if hbi: q += nv * nwv
        q += 10
        ttris = np.frombuffer(sp_bd, dtype="<u2", count=nt * 3, offset=q).reshape(nt, 3).copy()
        q += 6 * nt
        all_tris.append(ttris)
    return verts, uvs, np.vstack(all_tris)


def write_dds_bgra(rgba: np.ndarray, dst_path: pathlib.Path):
    oh, ow = rgba.shape[:2]
    bgra = rgba[:, :, [2, 1, 0, 3]]
    hdr = bytearray(128)
    hdr[0:4] = b"DDS "
    struct.pack_into("<I", hdr, 4, 124)
    struct.pack_into("<I", hdr, 8, 0x0000100F)
    struct.pack_into("<I", hdr, 12, oh)
    struct.pack_into("<I", hdr, 16, ow)
    struct.pack_into("<I", hdr, 20, ow * 4)
    struct.pack_into("<I", hdr, 28, 1)
    struct.pack_into("<I", hdr, 76, 32)
    struct.pack_into("<I", hdr, 80, 0x41)
    struct.pack_into("<I", hdr, 88, 32)
    struct.pack_into("<I", hdr, 92, 0x00FF0000)
    struct.pack_into("<I", hdr, 96, 0x0000FF00)
    struct.pack_into("<I", hdr, 100, 0x000000FF)
    struct.pack_into("<I", hdr, 104, 0xFF000000)
    struct.pack_into("<I", hdr, 108, 0x1000)
    dst_path.parent.mkdir(parents=True, exist_ok=True)
    dst_path.write_bytes(bytes(hdr) + bgra.tobytes())


def build_uv_lut(src_meshes: list, dst_meshes: list, out_size: int):
    """
    Build a per-pixel UV lookup map (out_size, out_size, 2) mapping every CBBE UV pixel
    to its exact corresponding UNP (u, v) coordinate across all combined meshes (e.g. body + feet!).
    """
    src_pts_list = []
    src_uvs_list = []
    for src_nif, s_idx, dst_ref_nif, d_idx in src_meshes:
        v_s, uv_s, t_s = extract_shape_geom(src_nif, s_idx)
        v_d_ref, _, _ = extract_shape_geom(dst_ref_nif, d_idx)
        shift = 0.5 * (v_d_ref.min(axis=0) + v_d_ref.max(axis=0)) - 0.5 * (v_s.min(axis=0) + v_s.max(axis=0))
        v_s_al = v_s + shift
        p0, p1, p2 = v_s_al[t_s[:, 0]], v_s_al[t_s[:, 1]], v_s_al[t_s[:, 2]]
        u0, u1, u2 = uv_s[t_s[:, 0]], uv_s[t_s[:, 1]], uv_s[t_s[:, 2]]
        src_pts_list.append(np.vstack([v_s_al, (p0 + p1 + p2) / 3.0]))
        src_uvs_list.append(np.vstack([uv_s, (u0 + u1 + u2) / 3.0]))
    v_src_all = np.vstack(src_pts_list)
    uv_src_all = np.vstack(src_uvs_list)
    src_sq = (v_src_all ** 2).sum(axis=1)

    uv_lut = np.zeros((out_size, out_size, 2), dtype=np.float32)
    mask_map = np.zeros((out_size, out_size), dtype=bool)

    for dst_nif, d_idx in dst_meshes:
        v_dst, uv_dst, t_dst = extract_shape_geom(dst_nif, d_idx)
        n_dst = len(v_dst)
        dst_unp_uv = np.empty((n_dst, 2), dtype=np.float32)
        for s in range(0, n_dst, 512):
            e = min(n_dst, s + 512)
            q = v_dst[s:e]
            q_sq = (q ** 2).sum(axis=1, keepdims=True)
            d2 = np.maximum(0.0, q_sq + src_sq[None, :] - 2.0 * (q @ v_src_all.T))
            dst_unp_uv[s:e] = uv_src_all[np.argmin(d2, axis=1)]

        uv_px = np.column_stack([
            np.mod(uv_dst[:, 0], 1.0) * (out_size - 1),
            np.mod(uv_dst[:, 1], 1.0) * (out_size - 1),
        ])
        for a, b, c in t_dst:
            ua, ub, uc = uv_px[a], uv_px[b], uv_px[c]
            if max(abs(ua[0]-ub[0]), abs(ub[0]-uc[0]), abs(uc[0]-ua[0])) > out_size * 0.4:
                continue
            if max(abs(ua[1]-ub[1]), abs(ub[1]-uc[1]), abs(uc[1]-ua[1])) > out_size * 0.4:
                continue
            xmin = max(0, int(np.floor(min(ua[0], ub[0], uc[0]))))
            xmax = min(out_size - 1, int(np.ceil(max(ua[0], ub[0], uc[0]))))
            ymin = max(0, int(np.floor(min(ua[1], ub[1], uc[1]))))
            ymax = min(out_size - 1, int(np.ceil(max(ua[1], ub[1], uc[1]))))
            if xmax < xmin or ymax < ymin:
                continue
            denom = (ub[1] - uc[1]) * (ua[0] - uc[0]) + (uc[0] - ub[0]) * (ua[1] - uc[1])
            if abs(denom) < 1e-6:
                continue
            xs = np.arange(xmin, xmax + 1, dtype=np.float32)
            ys = np.arange(ymin, ymax + 1, dtype=np.float32)
            gx, gy = np.meshgrid(xs, ys)
            w0 = ((ub[1] - uc[1]) * (gx - uc[0]) + (uc[0] - ub[0]) * (gy - uc[1])) / denom
            w1 = ((uc[1] - ua[1]) * (gx - uc[0]) + (ua[0] - uc[0]) * (gy - uc[1])) / denom
            w2 = 1.0 - w0 - w1
            inside = (w0 >= -1e-3) & (w1 >= -1e-3) & (w2 >= -1e-3)
            if not np.any(inside):
                continue
            sa, sb, sc = dst_unp_uv[a], dst_unp_uv[b], dst_unp_uv[c]
            if (max(abs(sa[0]-sb[0]), abs(sb[0]-sc[0]), abs(sc[0]-sa[0])) > 0.25 or
                max(abs(sa[1]-sb[1]), abs(sb[1]-sc[1]), abs(sc[1]-sa[1])) > 0.25):
                ws = np.stack([w0[inside], w1[inside], w2[inside]], axis=1)
                uv_q = np.stack([sa, sb, sc], axis=0)[np.argmax(ws, axis=1)]
            else:
                uv_q = w0[inside, None] * sa + w1[inside, None] * sb + w2[inside, None] * sc
            py = gy[inside].astype(np.int32)
            px = gx[inside].astype(np.int32)
            uv_lut[py, px] = uv_q
            mask_map[py, px] = True

    return uv_lut, mask_map


def apply_lut_to_dds(uv_lut: np.ndarray, mask_map: np.ndarray, src_dds: pathlib.Path, out_dds: pathlib.Path, diag_png: pathlib.Path = None):
    src_im = np.array(Image.open(src_dds).convert("RGBA"), dtype=np.float32)
    sh, sw, _ = src_im.shape
    oh, ow = mask_map.shape
    out_rgba = np.zeros((oh, ow, 4), dtype=np.float32)

    ys, xs = np.where(mask_map)
    uvs = uv_lut[ys, xs]
    u = np.mod(uvs[:, 0], 1.0) * (sw - 1)
    v = np.mod(uvs[:, 1], 1.0) * (sh - 1)
    x0 = np.floor(u).astype(np.int32)
    y0 = np.floor(v).astype(np.int32)
    x1 = np.minimum(x0 + 1, sw - 1)
    y1 = np.minimum(y0 + 1, sh - 1)
    fx = (u - x0)[:, None]
    fy = (v - y0)[:, None]
    out_rgba[ys, xs] = (
        src_im[y0, x0] * (1 - fx) * (1 - fy) +
        src_im[y0, x1] * fx * (1 - fy) +
        src_im[y1, x0] * (1 - fx) * fy +
        src_im[y1, x1] * fx * fy
    )

    cur_mask = mask_map.copy()
    for _ in range(12):
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            sm = np.roll(cur_mask, (dy, dx), axis=(0, 1))
            fill = (~cur_mask) & sm
            if np.any(fill):
                out_rgba[fill] = np.roll(out_rgba, (dy, dx), axis=(0, 1))[fill]
                cur_mask[fill] = True

    out_u8 = np.clip(np.round(out_rgba), 0, 255).astype(np.uint8)
    out_u8[:, :, 3] = 255
    write_dds_bgra(out_u8, out_dds)
    if diag_png:
        Image.fromarray(out_u8[:, :, :3]).resize((512, 512), Image.LANCZOS).save(diag_png)
    print(f"  [OK] Baked {out_dds.name} ({ow}x{oh})")


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    vtex = V168_CORE / "textures/acalypha_player/body"

    print("=== 1. Building Body + Feet UNP->CBBE UV LUT (2048x2048) ===")
    body_lut, body_mask = build_uv_lut(
        [
            (V168_CORE / "meshes/acalypha_player/body/femalebody_1.nif", 0, CBBE_SD / "CBBE Body Physics.nif", 0),
            (V168_CORE / "meshes/acalypha_player/body/femalefeet_1.nif", 0, CBBE_SD / "CBBE Feet.nif", 0),
        ],
        [
            (CBBE_SD / "CBBE Body Physics.nif", 0),
            (CBBE_SD / "CBBE Feet.nif", 0),
        ],
        2048,
    )
    for fn, png in (
        ("femalebody_1.dds",     SCRATCH / "diag_cbbe_body_diff.png"),
        ("femalebody_1_msn.dds", SCRATCH / "diag_cbbe_body_msn.png"),
        ("femalebody_1_s.dds",   None),
        ("femalebody_1_sk.dds",  None),
    ):
        apply_lut_to_dds(body_lut, body_mask, vtex / fn, OUT_DIR / fn, png)

    print("=== 2. Building Hands UNP->CBBE UV LUT (1024x1024) ===")
    hand_lut, hand_mask = build_uv_lut(
        [(V168_CORE / "meshes/acalypha_player/body/femalehands_1.nif", 0, CBBE_SD / "CBBE Hands.nif", 0)],
        [(CBBE_SD / "CBBE Hands.nif", 0)],
        1024,
    )
    for fn in ("femalehands_1.dds", "femalehands_1_msn.dds", "femalehands_1_s.dds", "femalehands_1_sk.dds"):
        apply_lut_to_dds(hand_lut, hand_mask, vtex / fn, OUT_DIR / fn)


if __name__ == "__main__":
    main()
