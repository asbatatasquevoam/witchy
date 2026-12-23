"""Build the two magic effect overrides for AcalyphaItems.esp (Python 3.9+)."""
import json
from pathlib import Path
import struct

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "data/AcalyphaSpells.esp"
MASTERS = ("Skyrim.esm", "Update.esm", "Dawnguard.esm", "AcalyphaItems.esp")
EFFECTS = {"0300F08C": "Umbral Mass", "03011835": "Stranglehold"}


def field(tag, data):
    return struct.pack("<4sH", tag.encode("ascii"), len(data)) + data


def record(kind, form_id, payload):
    return struct.pack("<4sIIIIHH", kind, len(payload), 0, form_id, 0, 44, 0) + payload


def effect_field(entry):
    if "hex" in entry:
        value = bytes.fromhex(entry["hex"])
    elif "form" in entry:
        value = struct.pack("<I", int(entry["form"], 16))
    else:
        value = entry["text"].encode("utf-8") + b"\0"
    return field(entry["tag"], value)


def compile_patch():
    base = (ROOT.parent / "items" / MASTERS[-1]).read_bytes()
    # The 03 prefix must select AcalyphaItems in the patch's master list.
    base_header = base[24:24 + struct.unpack_from("<I", base, 4)[0]]
    masters = [field("MAST", name.encode("ascii") + b"\0") + field("DATA", bytes(8))
               for name in MASTERS]
    if not base_header.endswith(b"".join(masters[:-1])):
        raise ValueError("Review the AcalyphaItems master order before rebuilding")

    records = json.loads((ROOT / "records.json").read_text(encoding="utf-8"))
    overrides = bytearray()
    for key, name in EFFECTS.items():
        effect, = [r for r in records if r["id"] == key]
        fields = effect["fields"]
        if effect["type"] != "MGEF" or effect["flags"] or not any(
                f["tag"] == "FULL" and f["text"] == name for f in fields):
            raise ValueError(f"Unexpected magic effect {key}")
        script, = [bytes.fromhex(f["hex"]) for f in fields if f["tag"] == "VMAD"]
        if b"AcalyphaGravityEffect" not in script:
            raise ValueError(f"Missing gravity script on {name}")
        payload = b"".join(map(effect_field, fields))
        overrides += record(b"MGEF", int(key, 16), payload)

    # Two existing forms and one top-level group. No new forms or spells.
    header = field("HEDR", struct.pack("<fII", 1.7, len(EFFECTS) + 1, 0x800))
    header += field("CNAM", b"Witchy\0") + b"".join(masters)
    group = struct.pack("<4sI4sIII", b"GRUP", 24 + len(overrides), b"MGEF", 0, 0, 0)
    return record(b"TES4", 0, header) + group + overrides


if __name__ == "__main__":
    OUTPUT.write_bytes(compile_patch())
