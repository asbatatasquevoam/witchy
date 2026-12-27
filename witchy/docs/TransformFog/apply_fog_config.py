#!/usr/bin/env python3
"""Aplica fog_config.json diretamente nos registros de névoa do AcalyphaWitchQuest.esp.

Registros atualizados:
  - EFSH 0x06000880 (AcaQ_TransformFogFXS)
  - EXPL 0x06000881 (AcaQ_TransformFogBurst)
  - GLOB 0x06000882 (AcaQ_TransformFogDuration)

Uso:
  python apply_fog_config.py
"""
from __future__ import annotations

import json
import pathlib
import struct
import zlib

HERE = pathlib.Path(__file__).resolve().parent
CONFIG_PATH = HERE / "fog_config.json"
DEFAULT_ESP = HERE.parent.parent / "questline" / "AcalyphaWitchQuest.esp"

FID_EFSH = 0x06000880
FID_EXPL = 0x06000881
FID_GLOB = 0x06000882


def pack_rgba(rgb: list[int], alpha: int = 0) -> bytes:
    return struct.pack("<BBBB", int(rgb[0]) & 0xFF, int(rgb[1]) & 0xFF, int(rgb[2]) & 0xFF, int(alpha) & 0xFF)


def cstr(s: str) -> bytes:
    return s.encode("utf-8") + b"\x00"


def read_subs(body: bytes) -> list[tuple[bytes, bytes]]:
    p = 0
    out = []
    while p + 6 <= len(body):
        sig = body[p:p + 4]
        sz = struct.unpack_from("<H", body, p + 4)[0]
        out.append((sig, body[p + 6:p + 6 + sz]))
        p += 6 + sz
    assert p == len(body), f"Subrecord parse mismatch: {p} != {len(body)}"
    return out


def pack_subs(subs: list[tuple[bytes, bytes]]) -> bytes:
    return b"".join(s + struct.pack("<H", len(v)) + v for s, v in subs)


def apply_cfg_to_efsh_data(data: bytearray, cfg: dict) -> bytes:
    """Atualiza os campos oficiais SSE do subrecord DATA (400 B) de EFSH."""
    assert len(data) >= 340, f"Unexpected EFSH DATA size: {len(data)}"
    p = cfg["particles"]

    # Fill / Membrane (offsets padrão SSE EFSH DATA)
    struct.pack_into("<I", data, 0x0C, 3)  # fillTexBlendOp = D3DBLEND_SRCALPHA
    data[0x10:0x14] = pack_rgba(cfg["membrane_color_rgb"], 0)
    struct.pack_into("<f", data, 0x14, float(cfg["membrane_fade_in"]))
    struct.pack_into("<f", data, 0x18, float(cfg["membrane_full_alpha_time"]))
    struct.pack_into("<f", data, 0x1C, float(cfg["membrane_fade_out"]))
    struct.pack_into("<f", data, 0x20, float(cfg["membrane_alpha"]))

    # Edge Effect
    data[0x34:0x38] = pack_rgba(cfg["edge_color_rgb"], 0)
    struct.pack_into("<f", data, 0x38, float(cfg["edge_fade_in"]))
    struct.pack_into("<f", data, 0x3C, float(cfg["edge_full_alpha_time"]))
    struct.pack_into("<f", data, 0x40, float(cfg["edge_fade_out"]))
    struct.pack_into("<f", data, 0x44, float(cfg["edge_alpha_ratio"]))
    struct.pack_into("<f", data, 0x48, float(cfg["edge_falloff"]))

    # Particles
    struct.pack_into("<f", data, 0x6C, float(p["birth_rate"]))
    struct.pack_into("<f", data, 0x70, float(p["ramp_up_time"]))
    struct.pack_into("<f", data, 0x74, float(p["ramp_down_time"]))
    struct.pack_into("<f", data, 0x78, float(p["lifespan"]))
    struct.pack_into("<f", data, 0x7C, float(p["lifespan_variance"]))
    struct.pack_into("<f", data, 0x80, float(p["speed_normal"]))
    struct.pack_into("<f", data, 0x84, float(p["speed_variance"]))
    struct.pack_into("<f", data, 0x88, float(p["accel_normal"]))
    struct.pack_into("<f", data, 0x8C, float(p["scale_start"]))
    struct.pack_into("<f", data, 0x90, float(p["scale_end"]))
    data[0xA4:0xA8] = pack_rgba(p["color_1_rgb"], p["color_1_alpha"])
    data[0xA8:0xAC] = pack_rgba(p["color_2_rgb"], p["color_2_alpha"])
    data[0xAC:0xB0] = pack_rgba(p["color_3_rgb"], p["color_3_alpha"])
    return bytes(data)


def patch_esp(esp_path: pathlib.Path, cfg: dict) -> None:
    raw = esp_path.read_bytes()
    tes4_sz = struct.unpack_from("<I", raw, 4)[0]
    touched = set()

    def walk(buf: bytes) -> bytes:
        out = bytearray()
        pos = 0
        while pos < len(buf):
            sig = buf[pos:pos + 4]
            sz = struct.unpack_from("<I", buf, pos + 4)[0]
            if sig == b"GRUP":
                hdr = buf[pos:pos + 24]
                inner = walk(buf[pos + 24:pos + sz])
                out += sig + struct.pack("<I", 24 + len(inner)) + hdr[8:] + inner
                pos += sz
            else:
                hdr = buf[pos:pos + 24]
                fl, fid = struct.unpack_from("<II", hdr, 8)
                body = buf[pos + 24:pos + 24 + sz]
                pos += 24 + sz
                if fid in (FID_EFSH, FID_EXPL, FID_GLOB):
                    if fl & 0x00040000:
                        body = zlib.decompress(body[4:])
                        fl &= ~0x00040000
                    subs = read_subs(body)
                    new_subs = []
                    for s, v in subs:
                        if fid == FID_EFSH:
                            if s == b"ICON":
                                v = cstr(cfg["fill_texture"])
                            elif s == b"ICO2":
                                v = cstr(cfg["particle_texture"])
                            elif s == b"DATA":
                                v = apply_cfg_to_efsh_data(bytearray(v), cfg)
                        elif fid == FID_EXPL:
                            if s == b"MODL":
                                v = cstr(cfg["burst"]["model"])
                        elif fid == FID_GLOB:
                            if s == b"FLTV":
                                v = struct.pack("<f", float(cfg["duration_seconds"]))
                        new_subs.append((s, v))
                    body = pack_subs(new_subs)
                    touched.add(fid)
                out += sig + struct.pack("<I", len(body)) + struct.pack("<II", fl, fid) + hdr[16:] + body
        assert pos == len(buf)
        return bytes(out)

    new_esp = raw[:24 + tes4_sz] + walk(raw[24 + tes4_sz:])
    missing = {FID_EFSH, FID_EXPL, FID_GLOB} - touched
    assert not missing, f"Registros de Fog nao encontrados no ESP: {[hex(x) for x in missing]}"
    esp_path.write_bytes(new_esp)
    print(f"[OK] Fog atualizado em {esp_path} ({len(new_esp):,} B)")


if __name__ == "__main__":
    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    patch_esp(DEFAULT_ESP, cfg)
