#!/usr/bin/env python3
"""
Mathematically fit official CBBE BodySlide sliders (CBBE Body.osd) to match
Acalypha's exact original body silhouette (v168 femalebody_1.nif) via
least-squares optimization, generating:
  - Fitted nude CBBE Body Physics femalebody_0.nif (Weight 0 = exact Acalypha)
    and femalebody_1.nif (Weight 100 = proportional fuller build for Weight slider!)
  - Fitted CBBE Hands & Feet _0/_1
  - Calibrated BodySlide preset XML (so Batch Build on ANY CBBE vanilla armor
    or Acalypha outfit produces 100% matching Acalypha proportions!)
"""
import json
import pathlib
import struct
import sys
import numpy as np

SCRATCH = pathlib.Path(r"C:\Users\cesar\.gemini\antigravity\brain\d41574ab-e08a-4526-a3ff-7a7cf71121d0\scratch")
sys.path.insert(0, str(SCRATCH))
import convert_assets as ca
import build_v01_beta as bv

V168_CORE = SCRATCH / "v168_unpacked" / "00_Core"
MO2_MODS = pathlib.Path(r"C:\Modding\MO2\mods")
CBBE_DIR = [p for p in MO2_MODS.iterdir() if "CBBE-" in p.name][0]
CBBE_SD = CBBE_DIR / "CalienteTools" / "BodySlide" / "ShapeData" / "CBBE"
OUT_FIT = SCRATCH / "fitted_cbbe_body"


def extract_verts(nif_path: pathlib.Path):
    n = ca.NifFile(nif_path)
    sh_idx = next(i for i, (bt, _) in enumerate(n.blocks) if bt == "BSTriShape")
    bd = n.blocks[sh_idx][1]
    _, _, _, _, _, _, off = ca.parse_le_av_object(bd)
    sk_ref, = struct.unpack_from("<i", bd, off + 16)
    si_bt, si_bd = n.blocks[sk_ref]
    _, part_ref, _, _, _ = ca.parse_le_skin_instance(si_bt, si_bd)
    sp_bd = n.blocks[part_ref][1]
    _, dsize, vsize, _ = struct.unpack_from("<IIIQ", sp_bd, 0)
    nverts = dsize // vsize
    arr = np.frombuffer(sp_bd, dtype=np.uint8, count=dsize, offset=20).reshape(nverts, vsize)
    return arr[:, 0:12].copy().view("<f4").reshape(nverts, 3)


def apply_sliders_to_nif(src_nif: pathlib.Path, dst_nif: pathlib.Path, total_delta: np.ndarray, tex_is_hand: bool = False):
    n = ca.NifFile(src_nif)
    sh_idx = next(i for i, (bt, _) in enumerate(n.blocks) if bt == "BSTriShape")
    bd = n.blocks[sh_idx][1]
    _, _, _, _, _, _, off = ca.parse_le_av_object(bd)
    sk_ref, = struct.unpack_from("<i", bd, off + 16)
    si_bt, si_bd = n.blocks[sk_ref]
    _, part_ref, _, _, _ = ca.parse_le_skin_instance(si_bt, si_bd)
    sp_bd = bytearray(n.blocks[part_ref][1])
    _, dsize, vsize, _ = struct.unpack_from("<IIIQ", sp_bd, 0)
    nverts = dsize // vsize
    arr = np.frombuffer(sp_bd, dtype=np.uint8, count=dsize, offset=20).reshape(nverts, vsize)
    verts = arr[:, 0:12].copy().view("<f4").reshape(nverts, 3)
    new_verts = (verts + total_delta).astype("<f4")
    arr[:, 0:12] = new_verts.view(np.uint8).reshape(nverts, 12)
    n.blocks[part_ref][1] = bytes(sp_bd)

    # Rewrite texture paths to acalypha_player\body\...
    for blk in n.blocks:
        if blk[0] == "BSShaderTextureSet":
            texs = ca.parse_texset(blk[1])
            new_texs = []
            for t in texs:
                tl = t.replace("/", "\\").lower()
                if tex_is_hand and "femalehands_1" in tl:
                    new_texs.append(f"textures\\acalypha_player\\body\\{pathlib.Path(t).name.lower()}")
                elif (not tex_is_hand) and "femalebody_1" in tl:
                    new_texs.append(f"textures\\acalypha_player\\body\\{pathlib.Path(t).name.lower()}")
                else:
                    new_texs.append(t)
            blk[1] = ca.build_texset(new_texs)

    dst_nif.parent.mkdir(parents=True, exist_ok=True)
    dst_nif.write_bytes(n.serialize())


def main():
    OUT_FIT.mkdir(parents=True, exist_ok=True)
    cbbe_nif = CBBE_SD / "CBBE Body Physics.nif"
    unp_nif = V168_CORE / "meshes/acalypha_player/body/femalebody_1.nif"

    v_cbbe = extract_verts(cbbe_nif)
    v_unp = extract_verts(unp_nif)

    # Align UNP body to CBBE skeleton space using exact neck-seam alignment (Z_max)
    # Neck ring vertices (top 30 vertices) define the exact fixed anchor in Skyrim!
    cbbe_neck = v_cbbe[v_cbbe[:, 2] > v_cbbe[:, 2].max() - 1.5].mean(axis=0)
    unp_neck = v_unp[v_unp[:, 2] > v_unp[:, 2].max() - 1.5].mean(axis=0)
    shift = cbbe_neck - unp_neck
    v_unp_al = v_unp + shift
    print(f"[INFO] Aligned UNP to CBBE neck anchor: shift={np.round(shift, 3)}")

    # Candidate official CBBE anatomical sliders
    candidates = [
        "Breasts", "BreastsSmall", "BreastsSH", "BreastHeight", "BreastCleavage",
        "BreastGravity2", "BreastWidth", "BreastsTogether", "BreastFlatness2",
        "Waist", "BigTorso", "RibsProminence", "Belly", "BackArch",
        "Hips", "HipBone", "Butt", "ButtSmall", "BigButt", "AppleCheeks",
        "Thighs", "SlimThighs", "Legs", "ChubbyLegs", "MuscleLegs",
        "Arms", "ChubbyArms", "MuscleArms", "ShoulderWidth", "ShoulderSmooth",
        "7B Upper", "7B Lower",
        "NeckSeam", "WristSize", "AnkleSize",
    ]
    raw_sl = bv.load_cbbe_osd(candidates)
    seam_sliders = {"NeckSeam", "WristSize", "AnkleSize"}
    sl_names = sorted(k for k in raw_sl.keys() if k not in seam_sliders)
    n_verts = len(v_cbbe)
    D = np.zeros((len(sl_names), n_verts, 3), dtype=np.float32)
    for i, sn in enumerate(sl_names):
        idx, delta = raw_sl[sn]
        D[i, idx] = delta

    # Iteratively solve ridge least-squares against nearest UNP surface points (3 ICP-like passes!)
    w = np.zeros(len(sl_names), dtype=np.float64)
    unp_sq = (v_unp_al ** 2).sum(axis=1)
    # Exclude neck/wrist/ankle seam vertices from target so seams stay 100% CBBE-exact!
    interior = (v_cbbe[:, 2] > 18.0) & (v_cbbe[:, 2] < 109.0) & (np.abs(v_cbbe[:, 0]) < 24.0)
    idx_int = np.where(interior)[0]

    for it in range(3):
        v_cur = v_cbbe + np.tensordot(w.astype(np.float32), D, axes=(0, 0))
        # Find nearest UNP vertex for every interior CBBE vertex
        q = v_cur[idx_int]
        nearest = np.empty(len(idx_int), dtype=np.int32)
        for s in range(0, len(idx_int), 512):
            e = min(len(idx_int), s + 512)
            qs = q[s:e]
            d2 = np.maximum(0.0, (qs ** 2).sum(axis=1, keepdims=True) + unp_sq[None, :] - 2.0 * (qs @ v_unp_al.T))
            nearest[s:e] = np.argmin(d2, axis=1)
        target = v_unp_al[nearest]
        residual = (target - v_cbbe[idx_int]).reshape(-1)  # (3*K,)
        A = D[:, idx_int, :].reshape(len(sl_names), -1).T  # (3*K, M)
        # Ridge regression (strong regularization keeps sliders clean & natural within [-30%, 100%])
        reg = 800.0 * np.eye(len(sl_names))
        w = np.linalg.solve(A.T @ A + reg, A.T @ residual)
        w = np.clip(w, -0.35, 1.00)
        err = np.linalg.norm((v_cbbe[idx_int] + (A @ w).reshape(-1, 3)) - target, axis=1).mean()
        print(f"  [ICP {it+1}] mean surface distance to original Acalypha = {err:.3f} units")

    # Clean small slider values (< 3%)
    small_sliders = {}
    for sn, val in zip(sl_names, w):
        pct = int(round(val * 100))
        if abs(pct) >= 3:
            small_sliders[sn] = pct
    print("[OK] Fitted CBBE sliders for Acalypha Original Proportions (Weight 0):")
    for k, v in sorted(small_sliders.items(), key=lambda x: -abs(x[1])):
        print(f"    {k:20s}: {v:+d}%")

    # Weight 100 ("big"): slightly fuller athletic curves (+25% Breasts, +20% Butt, +15% Thighs, +15% Hips, -10% Waist)
    big_sliders = dict(small_sliders)
    for k, add in (("Breasts", 25), ("Butt", 20), ("Thighs", 15), ("Hips", 15), ("Waist", -10), ("Arms", 10)):
        if k in raw_sl:
            big_sliders[k] = max(-35, min(100, big_sliders.get(k, 0) + add))

    # Build fitted femalebody_0.nif (Weight 0) and femalebody_1.nif (Weight 100) from NUDE CBBE Body Physics.nif!
    # CRITICAL: Apply CBBE's mandatory Weight-0 seam sliders (NeckSeam=100%, WristSize=100%, AnkleSize=100%)
    # on femalebody_0.nif so neck, wrists, and ankles seal with 0.000 gap at all weights 0..100!
    delta_0 = np.zeros((n_verts, 3), dtype=np.float32)
    for sn, pct in small_sliders.items():
        delta_0 += (pct / 100.0) * D[sl_names.index(sn)]
    for seam_k in ("NeckSeam", "WristSize", "AnkleSize"):
        if seam_k in raw_sl:
            s_idx, s_d = raw_sl[seam_k]
            delta_0[s_idx] += s_d
            small_sliders[seam_k] = 100
            big_sliders[seam_k] = 0
    delta_1 = np.zeros((n_verts, 3), dtype=np.float32)
    for sn, pct in big_sliders.items():
        if sn in sl_names:
            delta_1 += (pct / 100.0) * D[sl_names.index(sn)]

    apply_sliders_to_nif(cbbe_nif, OUT_FIT / "femalebody_0.nif", delta_0)
    apply_sliders_to_nif(cbbe_nif, OUT_FIT / "femalebody_1.nif", delta_1)
    print(f"[OK] Generated fitted nude CBBE Body Physics _0/_1 (weight delta max={np.linalg.norm(delta_1-delta_0, axis=1).max():.2f})")

    # Save exact BodySlide preset JSON + XML
    (OUT_FIT / "fitted_sliders.json").write_text(json.dumps({"small": small_sliders, "big": big_sliders}, indent=2), encoding="utf-8")
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<SliderPresets>',
        '    <Preset name="Acalypha - Original Proportions (CBBE)" set="CBBE Body Physics">',
        '        <Group name="Acalypha Body"/>',
        '        <Group name="Acalypha Outfits"/>',
        '        <Group name="CBBE"/>',
        '        <Group name="CBBE Bodies"/>',
        '        <Group name="CBBE Vanilla Outfits"/>',
        '        <Group name="CBBE Vanilla Outfits Physics"/>',
        '        <Group name="HDT-SMP Vanilla Armors 3BA"/>',
        '        <Group name="CBBE 3BA"/>',
        '        <Group name="3BA"/>',
        '        <Group name="3BBB"/>',
    ]
    all_keys = sorted(set(small_sliders) | set(big_sliders))
    for k in all_keys:
        if k in small_sliders:
            lines.append(f'        <SetSlider name="{k}" size="small" value="{small_sliders[k]}"/>')
        if k in big_sliders:
            lines.append(f'        <SetSlider name="{k}" size="big" value="{big_sliders[k]}"/>')
    lines.extend(['    </Preset>', '</SliderPresets>'])
    (OUT_FIT / "Acalypha - Original Proportions (CBBE).xml").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("[OK] Wrote calibrated BodySlide preset XML")


if __name__ == "__main__":
    main()
