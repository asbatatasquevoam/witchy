#!/usr/bin/env python3
"""
Convert KNM Acalypha (Skyrim LE) DDS textures and NIF meshes to clean,
standalone Skyrim Special Edition (bsver=100 BSTriShape / BSDynamicTriShape)
assets under isolated acalypha_player\\ paths.

Never modifies source assets or C:\\Modding\\MO2\\.
"""
import io
import pathlib
import shutil
import struct
import sys
import numpy as np
from PIL import Image

SRC = pathlib.Path(r"C:\Users\cesar\Desktop\Mod da Princesa\KNM Acalypha")
SCRATCH = pathlib.Path(r"C:\Users\cesar\.gemini\antigravity\brain\d41574ab-e08a-4526-a3ff-7a7cf71121d0\scratch")
OUT_MOD1_CORE = SCRATCH / "staging_mod1" / "00_Core"
OUT_MOD2 = SCRATCH / "staging_mod2"


# ---------------------------------------------------------------------------
# 1. BSVertexDesc calculation & self-test
# ---------------------------------------------------------------------------
def compute_vdesc(is_dynamic: bool, has_uv: bool, has_norm_tan: bool, has_colors: bool, has_skin: bool):
    """
    Compute (vdesc_uint64, vert_size, offsets_dict).
    Verified against CBBE femalebody_1.nif and Camilla CharGen SSE NIFs.
    """
    off = 0
    if not is_dynamic:
        pos_off = 0
        off += 16  # float3 pos + float bitangent_x
    else:
        pos_off = 0  # stored in BSDynamicTriShape dynamic buffer

    uv_off = off if has_uv else 0
    if has_uv:
        off += 4  # 2x float16

    norm_off = off if has_norm_tan else 0
    tan_off = (off + 4) if has_norm_tan else 0
    if has_norm_tan:
        off += 8  # (nx,ny,nz,by) + (tx,ty,tz,bz)

    col_off = off if has_colors else 0
    if has_colors:
        off += 4  # 4x uint8 RGBA

    skin_off = off if has_skin else 0
    if has_skin:
        off += 12  # 4x float16 weights + 4x uint8 bone indices

    vert_size = off
    b0 = (vert_size // 4) | (((16 // 4) << 4) if is_dynamic else 0)
    b1 = (uv_off // 4) if has_uv else 0
    b2 = ((norm_off // 4) if has_norm_tan else 0) | (((tan_off // 4) << 4) if has_norm_tan else 0)
    b3 = ((col_off // 4) if has_colors else 0) | (((skin_off // 4) << 4) if has_skin else 0)

    flags = 0
    if not is_dynamic:
        flags |= 0x01  # VF_VERTEX
    if has_uv:
        flags |= 0x02  # VF_UVS
    if has_norm_tan:
        flags |= 0x08 | 0x10  # VF_NORMALS | VF_TANGENTS
    if has_colors:
        flags |= 0x20  # VF_COLORS
    if has_skin:
        flags |= 0x40  # VF_SKINNED
    if is_dynamic:
        flags |= 0x400  # VF_FULLPREC

    vdesc = b0 | (b1 << 8) | (b2 << 16) | (b3 << 24) | (flags << 44)
    offsets = {
        "pos": pos_off, "uv": uv_off, "norm": norm_off, "tan": tan_off,
        "col": col_off, "skin": skin_off, "size": vert_size,
    }
    return vdesc, vert_size, offsets


def selftest_vdesc():
    cases = [
        # (is_dynamic, has_uv, has_norm_tan, has_colors, has_skin, expected_hex)
        (False, True, False, False, True, 0x0004300050000408),   # CBBE body (MSN)
        (False, True, True,  False, True, 0x0005B0007065040A),   # CBBE bra/panty
        (True,  True, False, False, True, 0x0044200010000044),   # Camilla head (MSN)
        (True,  True, True,  False, True, 0x0045A00030210046),   # Camilla mouth/wavey
    ]
    for is_d, uv, nt, col, sk, exp in cases:
        got, vs, _ = compute_vdesc(is_d, uv, nt, col, sk)
        if got != exp:
            raise AssertionError(f"vdesc mismatch for {(is_d,uv,nt,col,sk)}: got=0x{got:016X} exp=0x{exp:016X}")
    print("[OK] BSVertexDesc self-test passed (4/4 reference SSE shapes matched exactly)")


# ---------------------------------------------------------------------------
# 2. DDS 24-bit RGB -> 32-bit BGRA DX11 converter + DXT5 preview writer
# ---------------------------------------------------------------------------
def convert_24bit_dds_to_32bit(src_path: pathlib.Path, dst_path: pathlib.Path):
    raw = src_path.read_bytes()
    assert raw[:4] == b"DDS ", f"Not a DDS: {src_path}"
    h, w, pitch, depth, mips = struct.unpack_from("<5I", raw, 12)
    pf_flags, fourcc, rgb_bits, rmask, gmask, bmask, amask = struct.unpack_from("<7I", raw, 80)
    assert rgb_bits == 24 and not (pf_flags & 0x4), f"Expected 24-bit uncompressed DDS: {src_path}"
    px = raw[128:]
    expected_bytes = w * h * 3
    assert len(px) >= expected_bytes, f"Short pixel data in {src_path}: {len(px)} < {expected_bytes}"
    rgb = np.frombuffer(px, dtype=np.uint8, count=expected_bytes).reshape((h, w, 3))
    # Preserve exact B, G, R order (for standard 0xFF0000/0xFF00/0xFF masks) and set A=255
    bgra = np.empty((h, w, 4), dtype=np.uint8)
    if (rmask, gmask, bmask) == (0x00FF0000, 0x0000FF00, 0x000000FF):
        bgra[:, :, :3] = rgb
    elif (rmask, gmask, bmask) == (0x000000FF, 0x0000FF00, 0x00FF0000):
        bgra[:, :, 0] = rgb[:, :, 2]
        bgra[:, :, 1] = rgb[:, :, 1]
        bgra[:, :, 2] = rgb[:, :, 0]
    else:
        raise ValueError(f"Unsupported RGB masks: {hex(rmask)}, {hex(gmask)}, {hex(bmask)}")
    bgra[:, :, 3] = 255

    # Build clean uncompressed 32-bit BGRA DDS header (single base level, DX11-safe)
    hdr = bytearray(128)
    hdr[0:4] = b"DDS "
    struct.pack_into("<I", hdr, 4, 124)       # dwSize
    # DDSD_CAPS | DDSD_HEIGHT | DDSD_WIDTH | DDSD_PIXELFORMAT | DDSD_PITCH
    struct.pack_into("<I", hdr, 8, 0x0000100F)
    struct.pack_into("<I", hdr, 12, h)        # dwHeight
    struct.pack_into("<I", hdr, 16, w)        # dwWidth
    struct.pack_into("<I", hdr, 20, w * 4)    # dwPitchOrLinearSize
    struct.pack_into("<I", hdr, 24, 0)        # dwDepth
    struct.pack_into("<I", hdr, 28, 1)        # dwMipMapCount
    # DDS_PIXELFORMAT at offset 76
    struct.pack_into("<I", hdr, 76, 32)       # pf.dwSize
    struct.pack_into("<I", hdr, 80, 0x41)     # DDPF_RGB | DDPF_ALPHAPIXELS
    struct.pack_into("<I", hdr, 84, 0)        # fourCC
    struct.pack_into("<I", hdr, 88, 32)       # rgbBitCount
    struct.pack_into("<I", hdr, 92, 0x00FF0000)
    struct.pack_into("<I", hdr, 96, 0x0000FF00)
    struct.pack_into("<I", hdr, 100, 0x000000FF)
    struct.pack_into("<I", hdr, 104, 0xFF000000)
    struct.pack_into("<I", hdr, 108, 0x1000)  # DDSCAPS_TEXTURE

    dst_path.parent.mkdir(parents=True, exist_ok=True)
    dst_path.write_bytes(bytes(hdr) + bgra.tobytes())


def png_to_32bit_dds(src_png: pathlib.Path, dst_dds: pathlib.Path, size=512):
    im = Image.open(src_png).convert("RGBA")
    # Center-crop to square then resize
    w, h = im.size
    side = min(w, h)
    left = (w - side) // 2
    top = (h - side) // 2
    im = im.crop((left, top, left + side, top + side)).resize((size, size), Image.LANCZOS)
    rgba = np.array(im, dtype=np.uint8)
    bgra = rgba[:, :, [2, 1, 0, 3]]
    hdr = bytearray(128)
    hdr[0:4] = b"DDS "
    struct.pack_into("<I", hdr, 4, 124)
    struct.pack_into("<I", hdr, 8, 0x0000100F)
    struct.pack_into("<I", hdr, 12, size)
    struct.pack_into("<I", hdr, 16, size)
    struct.pack_into("<I", hdr, 20, size * 4)
    struct.pack_into("<I", hdr, 28, 1)
    struct.pack_into("<I", hdr, 76, 32)
    struct.pack_into("<I", hdr, 80, 0x41)
    struct.pack_into("<I", hdr, 88, 32)
    struct.pack_into("<I", hdr, 92, 0x00FF0000)
    struct.pack_into("<I", hdr, 96, 0x0000FF00)
    struct.pack_into("<I", hdr, 100, 0x000000FF)
    struct.pack_into("<I", hdr, 104, 0xFF000000)
    struct.pack_into("<I", hdr, 108, 0x1000)
    dst_dds.parent.mkdir(parents=True, exist_ok=True)
    dst_dds.write_bytes(bytes(hdr) + bgra.tobytes())


# ---------------------------------------------------------------------------
# 3. Low-level NIF reader / writer (Skyrim bsver=83 -> bsver=100)
# ---------------------------------------------------------------------------
class NifFile:
    def __init__(self, path: pathlib.Path):
        d = path.read_bytes()
        nl = d.find(b"\n")
        self.header_str = d[:nl].decode("latin1")
        pos = nl + 1
        self.version, self.endian = struct.unpack_from("<IB", d, pos); pos += 5
        self.user_version, num_blocks, self.bs_version = struct.unpack_from("<III", d, pos); pos += 12
        self.export_info = []
        for _ in range(3 + (1 if self.bs_version >= 130 else 0)):
            sl = d[pos]; pos += 1
            self.export_info.append(d[pos:pos+sl]); pos += sl
        num_types, = struct.unpack_from("<H", d, pos); pos += 2
        self.block_types = []
        for _ in range(num_types):
            tl, = struct.unpack_from("<I", d, pos); pos += 4
            self.block_types.append(d[pos:pos+tl].decode("latin1")); pos += tl
        btype_idx = struct.unpack_from(f"<{num_blocks}H", d, pos); pos += 2 * num_blocks
        bsizes = struct.unpack_from(f"<{num_blocks}I", d, pos); pos += 4 * num_blocks
        num_strs, _ = struct.unpack_from("<II", d, pos); pos += 8
        self.strings = []
        for _ in range(num_strs):
            sl, = struct.unpack_from("<I", d, pos); pos += 4
            self.strings.append(d[pos:pos+sl].decode("latin1")); pos += sl
        num_groups, = struct.unpack_from("<I", d, pos); pos += 4
        self.groups = list(struct.unpack_from(f"<{num_groups}I", d, pos)); pos += 4 * num_groups
        self.blocks = []
        for i in range(num_blocks):
            self.blocks.append([self.block_types[btype_idx[i]], d[pos:pos+bsizes[i]]])
            pos += bsizes[i]
        self.footer = d[pos:]
        # Sanity check EOF
        if len(self.footer) < 8:
            raise ValueError(f"Unexpected short NIF footer ({len(self.footer)}B) in {path}")

    def add_string(self, s: str) -> int:
        if s in self.strings:
            return self.strings.index(s)
        self.strings.append(s)
        return len(self.strings) - 1

    def serialize(self) -> bytes:
        # Rebuild unique block type table
        used_types = []
        type_to_idx = {}
        btype_indices = []
        for bt, _ in self.blocks:
            if bt not in type_to_idx:
                type_to_idx[bt] = len(used_types)
                used_types.append(bt)
            btype_indices.append(type_to_idx[bt])

        out = bytearray()
        out += self.header_str.encode("latin1") + b"\n"
        out += struct.pack("<IBIII", self.version, self.endian, self.user_version, len(self.blocks), self.bs_version)
        for ei in self.export_info:
            out += struct.pack("<B", len(ei)) + ei
        out += struct.pack("<H", len(used_types))
        for ut in used_types:
            ub = ut.encode("latin1")
            out += struct.pack("<I", len(ub)) + ub
        out += struct.pack(f"<{len(btype_indices)}H", *btype_indices)
        out += struct.pack(f"<{len(self.blocks)}I", *(len(bd) for _, bd in self.blocks))
        max_slen = max((len(s) for s in self.strings), default=0)
        out += struct.pack("<II", len(self.strings), max_slen)
        for s in self.strings:
            sb = s.encode("latin1")
            out += struct.pack("<I", len(sb)) + sb
        out += struct.pack("<I", len(self.groups))
        if self.groups:
            out += struct.pack(f"<{len(self.groups)}I", *self.groups)
        for _, bd in self.blocks:
            out += bd
        out += self.footer
        return bytes(out)


def parse_texset(bd: bytes):
    ntex, = struct.unpack_from("<i", bd, 0)
    q = 4
    texs = []
    for _ in range(ntex):
        tl, = struct.unpack_from("<I", bd, q); q += 4
        texs.append(bd[q:q+tl].decode("latin1")); q += tl
    return texs


def build_texset(texs):
    out = bytearray(struct.pack("<i", len(texs)))
    for t in texs:
        tb = t.encode("latin1")
        out += struct.pack("<I", len(tb)) + tb
    return bytes(out)


def rewrite_tex_path(p: str, hair_slot: str = None, eye_variant: str = None) -> str:
    if not p:
        return p
    s = p.replace("/", "\\").lstrip("\\")
    sl = s.lower()
    if sl.startswith("data\\"):
        s = s[5:]
        sl = s.lower()
    # Normalize missing textures\ prefix
    if not sl.startswith("textures\\"):
        if sl.startswith(("knm_acalypha\\", "actors\\", "cubemaps\\", "armor\\", "clothes\\", "effects\\", "ns\\")):
            s = "textures\\" + s
            sl = s.lower()

    # Original KNM Acalypha never shipped light_t1_down_s.dds (unused env/spec slot)
    if sl.endswith("armor3\\light_t1_down_s.dds"):
        return ""

    if "knm_acalypha\\" in sl:
        idx = sl.index("knm_acalypha\\") + len("knm_acalypha\\")
        sub = s[idx:]
        subl = sub.lower()
        if subl.startswith("addic\\"):
            fname = sub[6:]
            return r"textures\acalypha_player\body\\"[:-1] + fname
        if subl.startswith("body\\"):
            fname = sub[5:]
            fnl = fname.lower()
            # Fix missing _1 bug on FemaleBody.dds / _msn.dds / _s.dds!
            if fnl == "femalebody.dds":
                fname = "femalebody_1.dds"
            elif fnl == "femalebody_msn.dds":
                fname = "femalebody_1_msn.dds"
            elif fnl == "femalebody_s.dds":
                fname = "femalebody_1_s.dds"
            return r"textures\acalypha_player\body\\"[:-1] + fname
        if subl.startswith(("armor1\\", "armor2\\", "armor3\\", "weap\\", "magic\\")):
            return r"textures\acalypha_player\\"[:-1] + sub
        if subl.startswith("hverg_femalebrow"):
            return r"textures\acalypha_player\brows\Hverg_femalebrow_15.dds"
        if subl.startswith("marieyes1_g"):
            ev = eye_variant or "white"
            return rf"textures\acalypha_player\eyes\marieyes_{ev}_g.dds"
        if subl.startswith("marieyes1"):
            ev = eye_variant or "white"
            return rf"textures\acalypha_player\eyes\marieyes_{ev}.dds"
        if subl.startswith(("eyebrown_", "eyecubemap", "eyeenvironmentmask")):
            return r"textures\acalypha_player\eyes\\"[:-1] + sub
        if subl.startswith(("amanda", "long")):
            hs = hair_slot or "hair1"
            return rf"textures\acalypha_player\{hs}\{sub}"
        raise ValueError(f"Unmapped knm_acalypha texture path: {p}")

    # FaceTint path in 000063D5.NIF -> clear so Acalypha_Sculpt.nif is 100% standalone
    if "facegendata\\facetint\\knm_acalyphafollower.esp\\" in sl:
        return ""
    # Original KNM Acalypha never shipped light_t1_down_s.dds (unused env/spec slot)
    if sl.endswith("armor3\\light_t1_down_s.dds"):
        return ""

    return s


def rewrite_all_textures_in_nif(nif: NifFile, hair_slot: str = None, eye_variant: str = None):
    for blk in nif.blocks:
        if blk[0] == "BSShaderTextureSet":
            texs = parse_texset(blk[1])
            blk[1] = build_texset([rewrite_tex_path(t, hair_slot, eye_variant) for t in texs])


def parse_le_av_object(bd: bytes):
    """Parse NiAVObject prefix: return (name_idx, extra_refs, ctrl_ref, flags, transform_52B, coll_ref, rest_off)."""
    name_idx, nextra = struct.unpack_from("<iI", bd, 0)
    off = 8
    extras = list(struct.unpack_from(f"<{nextra}i", bd, off)) if nextra else []
    off += 4 * nextra
    ctrl_ref, flags = struct.unpack_from("<iI", bd, off); off += 8
    transform = bd[off:off+52]; off += 52
    coll_ref, = struct.unpack_from("<i", bd, off); off += 4
    return name_idx, extras, ctrl_ref, flags, transform, coll_ref, off


def parse_le_trishape_or_strips(bt: str, bd: bytes):
    name_idx, extras, ctrl_ref, flags, transform, coll_ref, off = parse_le_av_object(bd)
    data_ref, skin_ref = struct.unpack_from("<ii", bd, off); off += 8
    num_mats, = struct.unpack_from("<I", bd, off); off += 4
    off += 8 * num_mats  # mat names (4) + extra data (4)
    active_mat, dirty_flag = struct.unpack_from("<iB", bd, off); off += 5
    prop0, prop1 = struct.unpack_from("<ii", bd, off); off += 8
    return {
        "name_idx": name_idx, "extras": extras, "ctrl_ref": ctrl_ref,
        "flags": flags, "transform": transform, "coll_ref": coll_ref,
        "data_ref": data_ref, "skin_ref": skin_ref,
        "props": [prop0, prop1],
    }


def parse_le_geom_data(bt: str, bd: bytes):
    """Parse NiTriShapeData or NiTriStripsData (Skyrim LE bsver=83)."""
    pos = 0
    group_id, nverts, keep_flags, compress_flags, has_verts = struct.unpack_from("<iHBBB", bd, pos); pos += 9
    verts = np.zeros((nverts, 3), dtype=np.float32)
    if has_verts:
        verts = np.frombuffer(bd, dtype="<f4", count=nverts*3, offset=pos).reshape(nverts, 3).copy()
        pos += 12 * nverts
    bs_vec_flags, = struct.unpack_from("<H", bd, pos); pos += 2
    # In Skyrim bsver=83, material_crc is uint32 right after bs_vec_flags
    pos += 4
    has_normals = bd[pos]; pos += 1
    normals = None
    tangents = None
    bitangents = None
    if has_normals:
        normals = np.frombuffer(bd, dtype="<f4", count=nverts*3, offset=pos).reshape(nverts, 3).copy()
        pos += 12 * nverts
        if bs_vec_flags & 0x1000:
            tangents = np.frombuffer(bd, dtype="<f4", count=nverts*3, offset=pos).reshape(nverts, 3).copy()
            pos += 12 * nverts
            bitangents = np.frombuffer(bd, dtype="<f4", count=nverts*3, offset=pos).reshape(nverts, 3).copy()
            pos += 12 * nverts
    bound_center = struct.unpack_from("<3f", bd, pos); pos += 12
    bound_radius, = struct.unpack_from("<f", bd, pos); pos += 4
    has_colors = bd[pos]; pos += 1
    colors = None
    if has_colors:
        colors = np.frombuffer(bd, dtype="<f4", count=nverts*4, offset=pos).reshape(nverts, 4).copy()
        pos += 16 * nverts
    num_uv_sets = bs_vec_flags & 0x01
    uvs = None
    if num_uv_sets > 0:
        uvs = np.frombuffer(bd, dtype="<f4", count=nverts*2, offset=pos).reshape(nverts, 2).copy()
        pos += 8 * nverts
        # skip any extra UV sets
        if (bs_vec_flags & 0x3F) > 1:
            pos += 8 * nverts * ((bs_vec_flags & 0x3F) - 1)
    # consistency_flags (H) + additional_data (i)
    pos += 6
    # Triangles or Strips
    tris = []
    if bt == "NiTriShapeData":
        ntris, ntri_pts, has_tris = struct.unpack_from("<HIB", bd, pos); pos += 7
        if has_tris:
            tris = np.frombuffer(bd, dtype="<u2", count=ntris*3, offset=pos).reshape(ntris, 3).copy()
    else:
        ntris, num_strips = struct.unpack_from("<HH", bd, pos); pos += 4
        strip_lens = struct.unpack_from(f"<{num_strips}H", bd, pos); pos += 2 * num_strips
        has_pts = bd[pos]; pos += 1
        out_tris = []
        if has_pts:
            for sl in strip_lens:
                strip = struct.unpack_from(f"<{sl}H", bd, pos); pos += 2 * sl
                for j in range(sl - 2):
                    if j % 2 == 0:
                        a, b, c = strip[j], strip[j+1], strip[j+2]
                    else:
                        a, b, c = strip[j], strip[j+2], strip[j+1]
                    if a != b and b != c and a != c:
                        out_tris.append((a, b, c))
        tris = np.array(out_tris, dtype=np.uint16).reshape(-1, 3)

    return {
        "nverts": nverts, "verts": verts, "normals": normals,
        "tangents": tangents, "bitangents": bitangents,
        "bound": (*bound_center, bound_radius),
        "colors": colors, "uvs": uvs, "tris": tris,
    }


def parse_le_skin_partition(bd: bytes):
    num_parts, = struct.unpack_from("<I", bd, 0)
    pos = 4
    parts = []
    for _ in range(num_parts):
        nv, nt, nb, nst, nwv = struct.unpack_from("<5H", bd, pos); pos += 10
        bones = list(struct.unpack_from(f"<{nb}H", bd, pos)); pos += 2 * nb
        has_vm = bd[pos]; pos += 1
        vmap = list(struct.unpack_from(f"<{nv}H", bd, pos)) if has_vm else None
        if has_vm: pos += 2 * nv
        has_vw = bd[pos]; pos += 1
        vw = None
        if has_vw:
            vw = np.frombuffer(bd, dtype="<f4", count=nv*nwv, offset=pos).reshape(nv, nwv).copy()
            pos += 4 * nv * nwv
        strip_lens = list(struct.unpack_from(f"<{nst}H", bd, pos)) if nst else []
        pos += 2 * nst
        has_f = bd[pos]; pos += 1
        strips = []
        tris = None
        if has_f:
            if nst > 0:
                for sl in strip_lens:
                    strips.append(list(struct.unpack_from(f"<{sl}H", bd, pos)))
                    pos += 2 * sl
            else:
                tris = np.frombuffer(bd, dtype="<u2", count=nt*3, offset=pos).reshape(nt, 3).copy()
                pos += 6 * nt
        has_bi = bd[pos]; pos += 1
        bi = None
        if has_bi:
            bi = np.frombuffer(bd, dtype=np.uint8, count=nv*nwv, offset=pos).reshape(nv, nwv).copy()
            pos += nv * nwv
        # Skyrim bsver=83 SkinPartition ends with 2-byte unknown/pad (0x0000)
        if pos + 2 <= len(bd):
            pos += 2

        # Un-strip into explicit triangle list if needed
        if nst > 0:
            out_tris = []
            for s in strips:
                for j in range(len(s) - 2):
                    if j % 2 == 0:
                        a, b, c = s[j], s[j+1], s[j+2]
                    else:
                        a, b, c = s[j], s[j+2], s[j+1]
                    if a != b and b != c and a != c:
                        out_tris.append((a, b, c))
            tris = np.array(out_tris, dtype=np.uint16).reshape(-1, 3)
            nt = len(tris)
            nst = 0
            strips = []
            has_f = 1

        parts.append({
            "nv": nv, "nt": nt, "nb": nb, "nst": nst, "nwv": nwv,
            "bones": bones, "has_vm": has_vm, "vmap": vmap,
            "has_vw": has_vw, "vw": vw,
            "has_f": has_f, "tris": tris,
            "has_bi": has_bi, "bi": bi,
        })
    return parts


def parse_le_skin_instance(bt: str, bd: bytes):
    data_ref, part_ref, skel_root, num_bones = struct.unpack_from("<iiiI", bd, 0)
    bones = list(struct.unpack_from(f"<{num_bones}i", bd, 16))
    tail = bd[16 + 4*num_bones:]
    return data_ref, part_ref, skel_root, bones, tail


def parse_le_shader_flags1(bd: bytes) -> int:
    # BSLightingShaderProperty: type(4), name(4), nextra(4), ctrl(4), sf1(4)...
    name_idx, nextra = struct.unpack_from("<iI", bd, 4)
    off = 12 + 4 * nextra + 4
    sf1, = struct.unpack_from("<I", bd, off)
    return sf1


def parse_le_shader_refs(bd: bytes):
    """Return (name_idx, extras, ctrl_ref, texset_ref_offset, texset_ref)."""
    stype, name_idx, nextra = struct.unpack_from("<IiI", bd, 0)
    off = 12
    extras = list(struct.unpack_from(f"<{nextra}i", bd, off)) if nextra else []
    off += 4 * nextra
    ctrl_ref, = struct.unpack_from("<i", bd, off); off += 4
    # sf1(4), sf2(4), uvoff(8), uvscale(8), texset_ref(4)
    ts_off = off + 24
    ts_ref, = struct.unpack_from("<i", bd, ts_off)
    return extras, ctrl_ref, ts_off, ts_ref


def pack_sse_vertices(geom, parts, is_dynamic: bool, has_norm_tan: bool, has_colors: bool):
    nverts = geom["nverts"]
    has_uv = geom["uvs"] is not None
    vdesc, vsize, offs = compute_vdesc(is_dynamic, has_uv, has_norm_tan, has_colors, has_skin=True)

    # Extract per-global-vertex skin weights and PARTITION-LOCAL bone indices (verified on CBBE!)
    weights = np.zeros((nverts, 4), dtype=np.float32)
    bidx = np.zeros((nverts, 4), dtype=np.uint8)
    for p in parts:
        if p["has_vw"] and p["vw"] is not None:
            nwv = min(4, p["nwv"])
            for lv in range(p["nv"]):
                gv = p["vmap"][lv] if p["vmap"] is not None else lv
                w_row = p["vw"][lv, :nwv]
                weights[gv, :nwv] = w_row
                if p["has_bi"] and p["bi"] is not None:
                    bidx[gv, :nwv] = p["bi"][lv, :nwv]
                else:
                    # Fallback if no bone_indices array: shouldn't happen on Skyrim meshes
                    pass

    # Build packed vertex_data buffer
    vbuf = bytearray(nverts * vsize)
    verts = geom["verts"]
    bitan = geom["bitangents"]
    norms = geom["normals"]
    tans = geom["tangents"]
    uvs = geom["uvs"]
    cols = geom["colors"]

    # Vectorized numpy packing for speed and precision
    bx = bitan[:, 0] if (has_norm_tan and bitan is not None) else np.zeros(nverts, dtype=np.float32)

    dyn_buf = b""
    if is_dynamic:
        dyn_arr = np.zeros((nverts, 4), dtype="<f4")
        dyn_arr[:, :3] = verts
        dyn_arr[:, 3] = bx
        dyn_buf = dyn_arr.tobytes()

    arr = np.frombuffer(vbuf, dtype=np.uint8).reshape(nverts, vsize)

    if not is_dynamic:
        pos_arr = np.zeros((nverts, 4), dtype="<f4")
        pos_arr[:, :3] = verts
        pos_arr[:, 3] = bx
        arr[:, 0:16] = pos_arr.view(np.uint8).reshape(nverts, 16)

    if has_uv:
        uv_f16 = np.clip(uvs, -65500, 65500).astype("<f2")
        o = offs["uv"]
        arr[:, o:o+4] = uv_f16.view(np.uint8).reshape(nverts, 4)

    if has_norm_tan:
        def pack_snorm(vec):
            v = np.nan_to_num(vec, nan=0.0, posinf=1.0, neginf=-1.0)
            return np.clip(np.round((v * 0.5 + 0.5) * 255.0), 0, 255).astype(np.uint8)
        o = offs["norm"]
        n_u8 = pack_snorm(norms) if norms is not None else np.full((nverts, 3), 128, dtype=np.uint8)
        by_u8 = pack_snorm(bitan[:, 1]) if bitan is not None else np.full(nverts, 255, dtype=np.uint8)
        arr[:, o:o+3] = n_u8
        arr[:, o+3] = by_u8
        o = offs["tan"]
        t_u8 = pack_snorm(tans) if tans is not None else np.full((nverts, 3), 128, dtype=np.uint8)
        bz_u8 = pack_snorm(bitan[:, 2]) if bitan is not None else np.full(nverts, 128, dtype=np.uint8)
        arr[:, o:o+3] = t_u8
        arr[:, o+3] = bz_u8

    if has_colors:
        o = offs["col"]
        c_u8 = np.clip(np.round(cols * 255.0), 0, 255).astype(np.uint8)
        arr[:, o:o+4] = c_u8

    # Skin weights (4x float16) + bone indices (4x uint8)
    o = offs["skin"]
    w_f16 = np.clip(weights, 0.0, 1.0).astype("<f2")
    arr[:, o:o+8] = w_f16.view(np.uint8).reshape(nverts, 8)
    arr[:, o+8:o+12] = bidx

    return vdesc, vsize, bytes(vbuf), dyn_buf


def build_sse_skin_partition(parts, vdesc: int, vsize: int, vbuf: bytes) -> bytes:
    out = bytearray(struct.pack("<IIIQ", len(parts), len(vbuf), vsize, vdesc))
    out += vbuf
    for p in parts:
        out += struct.pack("<5H", p["nv"], p["nt"], p["nb"], 0, p["nwv"])
        out += struct.pack(f"<{p['nb']}H", *p["bones"])
        out += struct.pack("<B", p["has_vm"])
        if p["has_vm"] and p["vmap"] is not None:
            out += struct.pack(f"<{p['nv']}H", *p["vmap"])
        out += struct.pack("<B", p["has_vw"])
        if p["has_vw"] and p["vw"] is not None:
            out += p["vw"].astype("<f4").tobytes()
        out += struct.pack("<B", 1)  # has_faces = 1
        tris = p["tris"]
        out += tris.astype("<u2").tobytes()
        out += struct.pack("<B", p["has_bi"])
        if p["has_bi"] and p["bi"] is not None:
            out += p["bi"].astype(np.uint8).tobytes()
        # SSE partition tail: uint16 unk(0), uint64 vdesc, uint16 true_triangles[nt*3]
        out += struct.pack("<HQ", 0, vdesc)
        if p["vmap"] is not None:
            vm = np.array(p["vmap"], dtype=np.uint16)
            true_tris = vm[tris]
        else:
            true_tris = tris
        out += true_tris.astype("<u2").tobytes()
    return bytes(out)


def remap_block_refs(bt: str, bd: bytes, idx_map: dict) -> bytes:
    """Remap all block index references inside a NIF block using idx_map (drop refs not in idx_map -> -1)."""
    def r(old):
        if old < 0:
            return old
        return idx_map.get(old, -1)

    b = bytearray(bd)
    if bt in ("NiNode", "BSFadeNode", "BSTriShape", "BSDynamicTriShape"):
        name_idx, nextra = struct.unpack_from("<iI", b, 0)
        off = 8
        for _ in range(nextra):
            old, = struct.unpack_from("<i", b, off)
            struct.pack_into("<i", b, off, r(old)); off += 4
        ctrl, = struct.unpack_from("<i", b, off)
        struct.pack_into("<i", b, off, r(ctrl)); off += 4
        off += 4 + 52  # flags + transform
        coll, = struct.unpack_from("<i", b, off)
        struct.pack_into("<i", b, off, r(coll)); off += 4
        if bt in ("NiNode", "BSFadeNode"):
            nch, = struct.unpack_from("<I", b, off); off += 4
            for _ in range(nch):
                old, = struct.unpack_from("<i", b, off)
                struct.pack_into("<i", b, off, r(old)); off += 4
            nef, = struct.unpack_from("<I", b, off); off += 4
            for _ in range(nef):
                old, = struct.unpack_from("<i", b, off)
                struct.pack_into("<i", b, off, r(old)); off += 4
        else:
            # BSTriShape / BSDynamicTriShape: bound(16), skin(4), shader(4), alpha(4)
            off += 16
            for _ in range(3):
                old, = struct.unpack_from("<i", b, off)
                struct.pack_into("<i", b, off, r(old)); off += 4
    elif bt in ("NiSkinInstance", "BSDismemberSkinInstance"):
        data_ref, part_ref, skel_root, nb = struct.unpack_from("<iiiI", b, 0)
        struct.pack_into("<iii", b, 0, r(data_ref), r(part_ref), r(skel_root))
        for i in range(nb):
            old, = struct.unpack_from("<i", b, 16 + 4*i)
            struct.pack_into("<i", b, 16 + 4*i, r(old))
    elif bt == "BSLightingShaderProperty":
        stype, name_idx, nextra = struct.unpack_from("<IiI", b, 0)
        off = 12
        for _ in range(nextra):
            old, = struct.unpack_from("<i", b, off)
            struct.pack_into("<i", b, off, r(old)); off += 4
        ctrl, = struct.unpack_from("<i", b, off)
        struct.pack_into("<i", b, off, r(ctrl)); off += 4
        ts_off = off + 24
        ts_ref, = struct.unpack_from("<i", b, ts_off)
        struct.pack_into("<i", b, ts_off, r(ts_ref))
    elif bt == "NiAlphaProperty":
        name_idx, nextra = struct.unpack_from("<iI", b, 0)
        off = 8
        for _ in range(nextra):
            old, = struct.unpack_from("<i", b, off)
            struct.pack_into("<i", b, off, r(old)); off += 4
        ctrl, = struct.unpack_from("<i", b, off)
        struct.pack_into("<i", b, off, r(ctrl))
    elif bt == "NiStringExtraData":
        pass  # no block refs
    elif bt in ("NiTriShape", "NiTriStrips"):
        name_idx, nextra = struct.unpack_from("<iI", b, 0)
        off = 8
        for _ in range(nextra):
            old, = struct.unpack_from("<i", b, off)
            struct.pack_into("<i", b, off, r(old)); off += 4
        ctrl, = struct.unpack_from("<i", b, off)
        struct.pack_into("<i", b, off, r(ctrl)); off += 4
        off += 4 + 52
        coll, = struct.unpack_from("<i", b, off)
        struct.pack_into("<i", b, off, r(coll)); off += 4
        dr, sr = struct.unpack_from("<ii", b, off)
        struct.pack_into("<ii", b, off, r(dr), r(sr)); off += 8
        nm, = struct.unpack_from("<I", b, off); off += 4 + 8 * nm + 5
        p0, p1 = struct.unpack_from("<ii", b, off)
        struct.pack_into("<ii", b, off, r(p0), r(p1))
    return bytes(b)


def get_block_children_refs(bt: str, bd: bytes):
    refs = []
    if bt in ("NiNode", "BSFadeNode", "BSTriShape", "BSDynamicTriShape"):
        _, nextra = struct.unpack_from("<iI", bd, 0)
        off = 8
        for _ in range(nextra):
            refs.append(struct.unpack_from("<i", bd, off)[0]); off += 4
        refs.append(struct.unpack_from("<i", bd, off)[0]); off += 4
        off += 56
        refs.append(struct.unpack_from("<i", bd, off)[0]); off += 4
        if bt in ("NiNode", "BSFadeNode"):
            nch, = struct.unpack_from("<I", bd, off); off += 4
            for _ in range(nch):
                refs.append(struct.unpack_from("<i", bd, off)[0]); off += 4
            nef, = struct.unpack_from("<I", bd, off); off += 4
            for _ in range(nef):
                refs.append(struct.unpack_from("<i", bd, off)[0]); off += 4
        else:
            off += 16
            refs.extend(struct.unpack_from("<3i", bd, off))
    elif bt in ("NiSkinInstance", "BSDismemberSkinInstance"):
        dr, pr, sr, nb = struct.unpack_from("<iiiI", bd, 0)
        refs.extend([dr, pr, sr])
        refs.extend(struct.unpack_from(f"<{nb}i", bd, 16))
    elif bt == "BSLightingShaderProperty":
        _, _, nextra = struct.unpack_from("<IiI", bd, 0)
        off = 12
        for _ in range(nextra):
            refs.append(struct.unpack_from("<i", bd, off)[0]); off += 4
        refs.append(struct.unpack_from("<i", bd, off)[0]); off += 4
        refs.append(struct.unpack_from("<i", bd, off + 24)[0])
    elif bt == "NiAlphaProperty":
        _, nextra = struct.unpack_from("<iI", bd, 0)
        off = 8
        for _ in range(nextra):
            refs.append(struct.unpack_from("<i", bd, off)[0]); off += 4
        refs.append(struct.unpack_from("<i", bd, off)[0])
    elif bt in ("NiTriShape", "NiTriStrips"):
        _, nextra = struct.unpack_from("<iI", bd, 0)
        off = 8
        for _ in range(nextra):
            refs.append(struct.unpack_from("<i", bd, off)[0]); off += 4
        refs.append(struct.unpack_from("<i", bd, off)[0]); off += 4
        off += 56
        refs.append(struct.unpack_from("<i", bd, off)[0]); off += 4
        dr, sr = struct.unpack_from("<ii", bd, off); off += 8
        refs.extend([dr, sr])
        nm, = struct.unpack_from("<I", bd, off); off += 4 + 8 * nm + 5
        refs.extend(struct.unpack_from("<ii", bd, off))
    return [x for x in refs if x >= 0]


def prune_unreachable(nif: NifFile, root_idx=0):
    reachable = set()
    stack = [root_idx]
    while stack:
        cur = stack.pop()
        if cur in reachable or cur < 0 or cur >= len(nif.blocks):
            continue
        reachable.add(cur)
        bt, bd = nif.blocks[cur]
        stack.extend(get_block_children_refs(bt, bd))
    new_blocks = []
    idx_map = {}
    for i, blk in enumerate(nif.blocks):
        if i in reachable:
            idx_map[i] = len(new_blocks)
            new_blocks.append(blk)
    nif.blocks = [[bt, remap_block_refs(bt, bd, idx_map)] for bt, bd in new_blocks]
    # Also update footer root refs (drop orphaned roots; keep single root 0)
    if len(nif.footer) >= 8:
        nif.footer = struct.pack("<Ii", 1, 0)


def convert_nif_to_sse(
    nif: NifFile,
    dynamic_shapes: set = None,
    hair_slot: str = None,
    eye_variant: str = None,
    vertex_overrides: dict = None,
    rename_shapes: dict = None,
):
    """
    Convert an LE bsver=83 skinned NIF in-place to SSE bsver=100 BSTriShape/BSDynamicTriShape.
    dynamic_shapes: set of shape names (lowercase) OR "__ALL__" to emit as BSDynamicTriShape.
    vertex_overrides: dict {shape_name_lower: np.ndarray(N,3)} to bake sculpted vertex positions.
    rename_shapes: dict {old_name: new_name}.
    """
    assert nif.bs_version == 83, f"Expected bsver=83, got {nif.bs_version}"
    rewrite_all_textures_in_nif(nif, hair_slot=hair_slot, eye_variant=eye_variant)

    # First pass: rename shapes if requested
    if rename_shapes:
        for i, s in enumerate(nif.strings):
            if s in rename_shapes:
                nif.strings[i] = rename_shapes[s]

    remove_blocks = set()
    new_blocks = list(nif.blocks)

    for i, (bt, bd) in enumerate(nif.blocks):
        if bt not in ("NiTriShape", "NiTriStrips"):
            continue
        info = parse_le_trishape_or_strips(bt, bd)
        sname = nif.strings[info["name_idx"]] if 0 <= info["name_idx"] < len(nif.strings) else ""
        sname_l = sname.lower()

        dbt, dbd = nif.blocks[info["data_ref"]]
        geom = parse_le_geom_data(dbt, dbd)
        remove_blocks.add(info["data_ref"])

        if vertex_overrides and sname_l in vertex_overrides:
            ov = vertex_overrides[sname_l]
            assert ov.shape == geom["verts"].shape, f"Vertex override shape mismatch on {sname}: {ov.shape} vs {geom['verts'].shape}"
            geom["verts"] = ov.astype(np.float32)

        # Resolve shader vs alpha property
        shader_ref = -1
        alpha_ref = -1
        for pref in info["props"]:
            if pref < 0:
                continue
            pbt = nif.blocks[pref][0]
            if "ShaderProperty" in pbt:
                shader_ref = pref
            elif pbt == "NiAlphaProperty":
                alpha_ref = pref

        # Determine MSN (Model Space Normals) flag
        is_msn = False
        if shader_ref >= 0 and nif.blocks[shader_ref][0] == "BSLightingShaderProperty":
            sf1 = parse_le_shader_flags1(nif.blocks[shader_ref][1])
            is_msn = bool(sf1 & (1 << 12))  # SLSF1_Model_Space_Normals

        is_dynamic = False
        if dynamic_shapes == "__ALL__":
            is_dynamic = True
        elif isinstance(dynamic_shapes, set) and sname_l in dynamic_shapes:
            is_dynamic = True

        has_norm_tan = (not is_msn) and (geom["normals"] is not None)
        has_colors = geom["colors"] is not None

        assert info["skin_ref"] >= 0, f"Expected skinned shape {sname}"
        sbt, sbd = nif.blocks[info["skin_ref"]]
        data_ref, part_ref, skel_root, bones, _ = parse_le_skin_instance(sbt, sbd)
        parts = parse_le_skin_partition(nif.blocks[part_ref][1])

        vdesc, vsize, vbuf, dyn_buf = pack_sse_vertices(geom, parts, is_dynamic, has_norm_tan, has_colors)
        new_blocks[part_ref] = ["NiSkinPartition", build_sse_skin_partition(parts, vdesc, vsize, vbuf)]

        # Assemble BSTriShape / BSDynamicTriShape
        b = bytearray()
        b += struct.pack("<iI", info["name_idx"], len(info["extras"]))
        for ex in info["extras"]:
            b += struct.pack("<i", ex)
        out_flags = info["flags"]
        b += struct.pack("<iI", info["ctrl_ref"], out_flags)
        b += info["transform"]
        b += struct.pack("<i", info["coll_ref"])
        b += struct.pack("<4f", *geom["bound"])
        b += struct.pack("<iiiQ", info["skin_ref"], shader_ref, alpha_ref, vdesc)
        if is_dynamic:
            b += struct.pack("<HHII", 0, geom["nverts"], 0, 0)
            b += struct.pack("<I", len(dyn_buf))
            b += dyn_buf
            new_blocks[i] = ["BSDynamicTriShape", bytes(b)]
        else:
            b += struct.pack("<HHII", 0, 0, 0, 0)
            new_blocks[i] = ["BSTriShape", bytes(b)]

    # Drop NiTriShapeData / NiTriStripsData blocks and renumber
    idx_map = {}
    final_blocks = []
    for i, blk in enumerate(new_blocks):
        if i in remove_blocks:
            continue
        idx_map[i] = len(final_blocks)
        final_blocks.append(blk)

    nif.blocks = [[bt, remap_block_refs(bt, bd, idx_map)] for bt, bd in final_blocks]
    if len(nif.footer) >= 8:
        nroots, = struct.unpack_from("<I", nif.footer, 0)
        roots = [idx_map.get(struct.unpack_from("<i", nif.footer, 4+4*k)[0], 0) for k in range(nroots)]
        nif.footer = struct.pack(f"<I{nroots}i", nroots, *roots)
    nif.bs_version = 100
    # Drop orphaned unreferenced blocks (e.g. HHChest_0/1 HuntingGrounds leftovers)
    prune_unreachable(nif, root_idx=0)


def extract_single_shape_nif(src_nif: NifFile, target_shape_name: str, out_name: str) -> NifFile:
    """
    Extract a single skinned NiTriShape from 000063D5.NIF into a clean standalone
    NiNode-rooted bsver=83 NIF ready for convert_nif_to_sse().
    """
    # Deep copy blocks/strings
    out = NifFile.__new__(NifFile)
    out.header_str = src_nif.header_str
    out.version = src_nif.version
    out.endian = src_nif.endian
    out.user_version = src_nif.user_version
    out.bs_version = src_nif.bs_version
    out.export_info = list(src_nif.export_info)
    out.strings = list(src_nif.strings)
    out.groups = list(src_nif.groups)
    out.blocks = [list(b) for b in src_nif.blocks]
    out.footer = src_nif.footer

    # Find target shape index
    target_idx = None
    for i, (bt, bd) in enumerate(out.blocks):
        if bt == "NiTriShape":
            nidx, = struct.unpack_from("<i", bd, 0)
            if out.strings[nidx].lower() == target_shape_name.lower():
                target_idx = i
                break
    assert target_idx is not None, f"Shape {target_shape_name} not found"

    # Build a clean Scene Root NiNode containing only the skeleton bones + target shape
    # Find bone indices used by target shape's skin instance
    info = parse_le_trishape_or_strips("NiTriShape", out.blocks[target_idx][1])
    _, _, _, bones, _ = parse_le_skin_instance(out.blocks[info["skin_ref"]][0], out.blocks[info["skin_ref"]][1])

    scene_root_str = out.add_string("Scene Root")
    # Update target shape name
    target_str = out.add_string(out_name)
    tb = bytearray(out.blocks[target_idx][1])
    struct.pack_into("<i", tb, 0, target_str)
    out.blocks[target_idx][1] = bytes(tb)

    # Ensure every bone NiNode has zero children (strip unneeded subtrees)
    for bidx in bones:
        bbt, bbd = out.blocks[bidx]
        assert bbt == "NiNode"
        nidx, extras, ctrl, flags, trans, coll, off = parse_le_av_object(bbd)
        clean_bone = struct.pack("<iI", nidx, 0) + struct.pack("<iI", -1, flags) + trans + struct.pack("<iII", -1, 0, 0)
        out.blocks[bidx][1] = clean_bone

    # Replace block 0 (BSFaceGenNiNodeSkinned / BSFadeNode) with clean NiNode("Scene Root")
    children = list(bones) + [target_idx]
    root_node = bytearray()
    root_node += struct.pack("<iI", scene_root_str, 0)
    root_node += struct.pack("<iI", -1, 14)
    # identity transform: translation(0,0,0), rot(I), scale(1.0)
    root_node += struct.pack("<3f9ff", 0,0,0, 1,0,0, 0,1,0, 0,0,1, 1.0)
    root_node += struct.pack("<iI", -1, len(children))
    root_node += struct.pack(f"<{len(children)}i", *children)
    root_node += struct.pack("<I", 0)
    out.blocks[0] = ["NiNode", bytes(root_node)]

    # Repoint skin instance skeleton_root to 0
    sbt, sbd = out.blocks[info["skin_ref"]]
    sb = bytearray(sbd)
    struct.pack_into("<i", sb, 8, 0)
    out.blocks[info["skin_ref"]][1] = bytes(sb)

    out.footer = struct.pack("<Ii", 1, 0)
    prune_unreachable(out, root_idx=0)
    return out


def get_le_shape_verts(nif: NifFile, shape_name: str) -> np.ndarray:
    for bt, bd in nif.blocks:
        if bt == "NiTriShape":
            nidx, = struct.unpack_from("<i", bd, 0)
            if nif.strings[nidx].lower() == shape_name.lower():
                info = parse_le_trishape_or_strips(bt, bd)
                dbt, dbd = nif.blocks[info["data_ref"]]
                return parse_le_geom_data(dbt, dbd)["verts"]
    raise KeyError(f"Shape {shape_name} not found")


# ---------------------------------------------------------------------------
# 4. Main Conversion Pipeline
# ---------------------------------------------------------------------------
def copy_tree_files(src_dir: pathlib.Path, dst_dir: pathlib.Path, skip_names=()):
    dst_dir.mkdir(parents=True, exist_ok=True)
    for f in src_dir.iterdir():
        if f.is_file() and f.name.lower() not in skip_names:
            shutil.copy2(f, dst_dir / f.name)


def main():
    selftest_vdesc()

    # Clean staging dirs
    for d in (SCRATCH / "staging_mod1", SCRATCH / "staging_mod2"):
        if d.exists():
            shutil.rmtree(d)

    m1_mesh = OUT_MOD1_CORE / "meshes" / "acalypha_player"
    m1_tex = OUT_MOD1_CORE / "textures" / "acalypha_player"
    m1_cg = OUT_MOD1_CORE / "SKSE" / "Plugins" / "CharGen"

    m2_mesh = OUT_MOD2 / "meshes" / "acalypha_player"
    m2_tex = OUT_MOD2 / "textures" / "acalypha_player"
    m2_scr = OUT_MOD2 / "scripts"

    # ---- TEXTURES ----
    print("[1/4] Converting and copying textures...")
    body_src = SRC / "0.main" / "textures" / "knm_acalypha" / "body"
    msn_24 = {"femalebody_1_msn.dds", "femalehands_1_msn.dds", "femalehead_msn.dds"}
    for f in body_src.iterdir():
        if not f.is_file():
            continue
        if f.name.lower() in msn_24:
            convert_24bit_dds_to_32bit(f, m1_tex / "body" / f.name)
            if not f.name.lower().startswith("femalehead"):
                convert_24bit_dds_to_32bit(f, m2_tex / "body" / f.name)
        else:
            (m1_tex / "body").mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, m1_tex / "body" / f.name)
            if not f.name.lower().startswith("femalehead"):
                (m2_tex / "body").mkdir(parents=True, exist_ok=True)
                shutil.copy2(f, m2_tex / "body" / f.name)

    # Dragon horns & black witch nails textures (Mod 1 + Mod 2)
    for fn in ("dragonpurple.dds", "witchnails1_n.dds", "witchnails4.dds"):
        src_f = SRC / "0.main" / "textures" / "knm_acalypha" / "addic" / fn
        if fn != "dragonpurple.dds":
            shutil.copy2(src_f, m1_tex / "body" / fn)
        shutil.copy2(src_f, m2_tex / "body" / fn)

    # Eyes textures (Mod 1)
    (m1_tex / "eyes").mkdir(parents=True, exist_ok=True)
    for en in ("eyebrown_n.dds", "eyebrown_sk.dds", "eyecubemap.dds", "eyeenvironmentmask_m.dds"):
        shutil.copy2(SRC / "0.main" / "textures" / "knm_acalypha" / en, m1_tex / "eyes" / en)
    shutil.copy2(SRC / "1.eyes1" / "textures" / "knm_acalypha" / "marieyes1.dds", m1_tex / "eyes" / "marieyes_blue.dds")
    shutil.copy2(SRC / "1.eyes1" / "textures" / "knm_acalypha" / "marieyes1_g.dds", m1_tex / "eyes" / "marieyes_blue_g.dds")
    shutil.copy2(SRC / "1.eyes2" / "textures" / "knm_acalypha" / "marieyes1.dds", m1_tex / "eyes" / "marieyes_white.dds")
    shutil.copy2(SRC / "1.eyes2" / "textures" / "knm_acalypha" / "marieyes1_g.dds", m1_tex / "eyes" / "marieyes_white_g.dds")

    # Brows texture (Mod 1)
    (m1_tex / "brows").mkdir(parents=True, exist_ok=True)
    shutil.copy2(SRC / "0.main" / "textures" / "knm_acalypha" / "Hverg_femalebrow_15.dds", m1_tex / "brows" / "Hverg_femalebrow_15.dds")

    # Hair 1, 2, 3 textures (Mod 1)
    for h in ("hair1", "hair2", "hair3"):
        idx = h[-1]
        copy_tree_files(SRC / f"2.{h}" / "textures" / "knm_acalypha", m1_tex / h)

    # Armor 1/2/3, weapon, magic textures (Mod 2)
    for sub in ("armor1", "armor2", "armor3", "weap", "magic"):
        copy_tree_files(SRC / "0.main" / "textures" / "knm_acalypha" / sub, m2_tex / sub)

    # ---- MOD 1: HEADPARTS & SCULPT ----
    print("[2/4] Converting HeadParts & baking sculpted face geometry from 000063D5.NIF...")
    fg1 = NifFile(SRC / "2.hair1" / "meshes" / "Actors" / "Character" / "FaceGenData" / "FaceGeom" / "KNM_AcalyphaFollower.esp" / "000063D5.NIF")
    head_verts = get_le_shape_verts(fg1, "0_knm_aca_head_hp")
    eye_verts = get_le_shape_verts(fg1, "0_knm_aca_eye_hp")

    # femalehead.nif (template + baked sculpted verts)
    head_nif = NifFile(SRC / "0.main" / "meshes" / "knm_acalypha" / "Body" / "femalehead.nif")
    convert_nif_to_sse(head_nif, dynamic_shapes="__ALL__", vertex_overrides={"femalehead": head_verts})
    (m1_mesh / "head").mkdir(parents=True, exist_ok=True)
    (m1_mesh / "head" / "femalehead.nif").write_bytes(head_nif.serialize())

    # marieye_blue.nif & marieye_white.nif (template + baked sculpted verts)
    (m1_mesh / "eyes").mkdir(parents=True, exist_ok=True)
    for ev in ("blue", "white"):
        eye_nif = NifFile(SRC / "0.main" / "meshes" / "knm_acalypha" / "marieye1.nif")
        convert_nif_to_sse(eye_nif, dynamic_shapes="__ALL__", eye_variant=ev, vertex_overrides={"dawneyesfemalev2": eye_verts})
        (m1_mesh / "eyes" / f"marieye_{ev}.nif").write_bytes(eye_nif.serialize())

    # femalebrows.nif (extracted from 000063D5.NIF)
    brow_nif = extract_single_shape_nif(fg1, "0_knm_aca_brow_hp", "FemaleBrows")
    convert_nif_to_sse(brow_nif, dynamic_shapes="__ALL__")
    (m1_mesh / "brows").mkdir(parents=True, exist_ok=True)
    (m1_mesh / "brows" / "femalebrows.nif").write_bytes(brow_nif.serialize())

    # femalemouth.nif (extracted from 000063D5.NIF)
    mouth_nif = extract_single_shape_nif(fg1, "FemaleMouthHumanoidDefault", "FemaleMouthHumanoidDefault")
    convert_nif_to_sse(mouth_nif, dynamic_shapes="__ALL__")
    (m1_mesh / "mouth").mkdir(parents=True, exist_ok=True)
    (m1_mesh / "mouth" / "femalemouth.nif").write_bytes(mouth_nif.serialize())

    # Hairs 1, 2, 3 (BSTriShape)
    for h in ("hair1", "hair2", "hair3"):
        (m1_mesh / h).mkdir(parents=True, exist_ok=True)
        for fn in ("hair.nif", "hairHL.nif", "scalp.nif"):
            hn = NifFile(SRC / f"2.{h}" / "meshes" / "knm_acalypha" / fn)
            convert_nif_to_sse(hn, dynamic_shapes=set(), hair_slot=h)
            (m1_mesh / h / fn).write_bytes(hn.serialize())

    # CharGen Sculpt NIF + preview DDS
    sculpt_nif = NifFile(SRC / "2.hair1" / "meshes" / "Actors" / "Character" / "FaceGenData" / "FaceGeom" / "KNM_AcalyphaFollower.esp" / "000063D5.NIF")
    convert_nif_to_sse(
        sculpt_nif,
        dynamic_shapes={"acapl_head_hp", "acapl_eyeswhite_hp", "acapl_brows_hp", "acapl_mouth_hp"},
        hair_slot="hair1",
        eye_variant="white",
        rename_shapes={
            "0_knm_aca_head_hp": "AcaPl_Head_HP",
            "0_knm_aca_eye_hp": "AcaPl_EyesWhite_HP",
            "0_knm_aca_brow_hp": "AcaPl_Brows_HP",
            "FemaleMouthHumanoidDefault": "AcaPl_Mouth_HP",
            "0_knm_aca_hair_hp": "AcaPl_Hair1_HP",
            "0_knm_aca_hl_hp": "AcaPl_Hair1HL_HP",
            "0_knm_aca_scalp_hp": "AcaPl_Hair1Scalp_HP",
        },
    )
    m1_cg.mkdir(parents=True, exist_ok=True)
    (m1_cg / "Acalypha_Sculpt.nif").write_bytes(sculpt_nif.serialize())
    png_to_32bit_dds(SRC / "fomod" / "images" / "main.png", m1_cg / "Acalypha_Sculpt.dds", size=512)

    # ---- BODY (Mod 1 AND Mod 2) + HORNS (Mod 2) ----
    print("[3/4] Converting Body, Hands, Feet, Horns & Armors to SSE bsver=100 BSTriShape...")
    (m1_mesh / "body").mkdir(parents=True, exist_ok=True)
    (m2_mesh / "body").mkdir(parents=True, exist_ok=True)
    for fn in ("femalebody_0.nif", "femalebody_1.nif", "femalehands_0.nif", "femalehands_1.nif", "femalefeet_0.nif", "femalefeet_1.nif"):
        bn = NifFile(SRC / "0.main" / "meshes" / "knm_acalypha" / "Body" / fn)
        convert_nif_to_sse(bn, dynamic_shapes=set())
        data_out = bn.serialize()
        (m1_mesh / "body" / fn).write_bytes(data_out)
        (m2_mesh / "body" / fn).write_bytes(data_out)

    # PurpleDragonHornsF.nif (un-strip NiTriStrips + NiSkinPartition strip!)
    horns_nif = NifFile(SRC / "0.main" / "meshes" / "knm_acalypha" / "Body" / "PurpleDragonHornsF.nif")
    convert_nif_to_sse(horns_nif, dynamic_shapes=set())
    (m2_mesh / "body" / "PurpleDragonHornsF.nif").write_bytes(horns_nif.serialize())

    # Armors 1, 2, 3
    for sub in ("armor1", "armor2", "armor3"):
        (m2_mesh / sub).mkdir(parents=True, exist_ok=True)
        for f in (SRC / "0.main" / "meshes" / "knm_acalypha" / sub).glob("*.nif"):
            an = NifFile(f)
            convert_nif_to_sse(an, dynamic_shapes=set())
            (m2_mesh / sub / f.name).write_bytes(an.serialize())

    # ---- WEAPON & MAGIC NIFs (keep bsver=83 NiTriShape, rewrite textures) + SCRIPTS ----
    print("[4/4] Rewriting Staff & Magic NIF texture paths and copying spell scripts...")
    for fn in ("StaffScull.nif", "1stPersonStaffScull.nif"):
        wn = NifFile(SRC / "0.main" / "meshes" / "knm_acalypha" / fn)
        rewrite_all_textures_in_nif(wn)
        (m2_mesh / fn).write_bytes(wn.serialize())

    (m2_mesh / "magic").mkdir(parents=True, exist_ok=True)
    for f in (SRC / "0.main" / "meshes" / "knm_acalypha" / "magic").glob("*.nif"):
        mn = NifFile(f)
        rewrite_all_textures_in_nif(mn)
        (m2_mesh / "magic" / f.name).write_bytes(mn.serialize())

    m2_scr.mkdir(parents=True, exist_ok=True)
    for sn in (
        "_knm_aca_magic_darkforce_script.pex",
        "_knm_aca_magic_prismaticbeam_script.pex",
        "_knm_aca_magic_um_script.pex",
    ):
        shutil.copy2(SRC / "0.main" / "scripts" / sn, m2_scr / sn)

    print("[DONE] All assets converted and staged successfully!")


if __name__ == "__main__":
    main()
