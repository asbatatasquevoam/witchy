"""Build Mod 4: AcalyphaWitchQuest.esp ('The Incomplete Ritual', v0.5.0-husband).

Masters (exact order):
  00: Skyrim.esm
  01: Update.esm
  02: Dawnguard.esm
  03: AcalyphaAppearance.esp
  04: AcalyphaItems.esp
  05: AcalyphaSpells.esp

Reads exact template/override records straight from Skyrim.esm and Mods 1-3 so
Mod 1, Mod 2, and Mod 3 remain 100% standalone and untouched.
"""
from __future__ import annotations

import struct
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
OUTPUT = ROOT / "data" / "AcalyphaWitchQuest.esp"

SKYRIM_ESM = Path(r"E:\SteamLibrary\steamapps\common\Skyrim Special Edition\Data\Skyrim.esm")
DAWNGUARD_ESM = Path(r"E:\SteamLibrary\steamapps\common\Skyrim Special Edition\Data\Dawnguard.esm")
MOD1_ESP = REPO / "appearance" / "01_PlayerBody" / "AcalyphaAppearance.esp"
MOD2_ESP = REPO / "items" / "AcalyphaItems.esp"
MOD3_ESP = REPO / "spells" / "data" / "AcalyphaSpells.esp"

MASTERS = (
    "Skyrim.esm",
    "Update.esm",
    "Dawnguard.esm",
    "AcalyphaAppearance.esp",   # index 03
    "AcalyphaItems.esp",        # index 04
    "AcalyphaSpells.esp",       # index 05
)
MOD4_IDX = 0x06

# New FormIDs in Mod 4 (06xxxxxx)
FID_GLOB_TIER       = 0x06000801
FID_GLOB_ISWITCH    = 0x06000802
FID_FLST_ARMORS     = 0x06000803
FID_FLST_SPELLS     = 0x06000804
FID_FLST_WEAPONS    = 0x06000805
FID_CLFM_WITCHSKIN  = 0x06000806
FID_CLFM_ORIGSKIN   = 0x06000807
FID_CLFM_WITCHHAIR  = 0x06000808
FID_CLFM_VAMPPALE   = 0x06000809
FID_GLOB_HUNGER     = 0x0600080A

FID_MGEF_TOGGLE     = 0x06000810
FID_SPEL_TOGGLE     = 0x06000811
FID_MGEF_DEVOUR     = 0x06000812
FID_SPEL_DEVOUR     = 0x06000813
FID_MGEF_HMAG_BUFF  = 0x06000814
FID_MGEF_HSTM_BUFF  = 0x06000815
FID_MGEF_HMAG_DEBF  = 0x06000816
FID_MGEF_HSTM_DEBF  = 0x06000817
FID_SPEL_HUNGER_0   = 0x06000818
FID_SPEL_HUNGER_2   = 0x06000819
FID_SPEL_HUNGER_3   = 0x0600081A
FID_SPEL_HUNGER_4   = 0x0600081B

FID_TXST_VAMPEYE    = 0x06000860
FID_HDPT_VAMPEYE_F  = 0x06000861
FID_HDPT_VAMPEYE_M  = 0x06000862
FID_MESG_DEVOUR     = 0x06000870

FID_BOOK_TORN       = 0x06000820
FID_BOOK_GRIMOIRE   = 0x06000821
FID_BOOK_LEDGER     = 0x06000822
FID_BOOK_CHRONICLE  = 0x06000823

FID_ACTI_ACT1       = 0x06000830
FID_ACTI_ACT2       = 0x06000831
FID_ACTI_ACT3       = 0x06000832

FID_QUST_MAIN       = 0x06000840

FID_REFR_ACT1       = 0x06000850  # Persistent in AnisesCabin01
FID_REFR_ACT2       = 0x06000851  # Persistent in GlenmorilCoven01
FID_REFR_ACT3       = 0x06000852  # Persistent in Tamriel (0x00000D74)
FID_REFR_TORNPAGE   = 0x06000853  # Temp in AnisesCabin01
FID_REFR_ACT1_LIGHT = 0x06000854  # Temp in AnisesCabin01
FID_REFR_ACT2_CIRC  = 0x06000855  # Temp in GlenmorilCoven01
FID_REFR_ACT2_LIGHT = 0x06000856  # Temp in GlenmorilCoven01
FID_REFR_ACT3_CIRC  = 0x06000857  # Temp in DoomstoneTundraMarsh01
FID_REFR_ACT3_LIGHT = 0x06000858  # Temp in DoomstoneTundraMarsh01

# Master FormIDs (remapped to master index 03/04/05)
M1_SKIN_ARMO        = 0x03000823
M1_HUMAN_SKIN_ARMO  = 0x030008B6  # AcaPl_HumanSkin_ARMO (clean 4K human body, clawless hands, keeps vanilla male/beast bodies)
M1_HEAD_TEX         = 0x03000803  # AcaPl_HeadTex
M1_HEAD_HP          = 0x03000810  # AcaPl_Head_HP (matches Acalypha 4.jslot)
M1_MOUTH_HP         = 0x03000811
M1_EYES_BLUE_HP     = 0x03000812
M1_BROWS_HP         = 0x03000814
M1_HAIR1_HP         = 0x03000815
M1_HAIR3_HP         = 0x0300081B
# Skin & HeadPart locks unlocked for debugging (Mod 4 leaves Mod 1 eyes/body skin completely unlocked)
M1_HIDE_HDPTS       = ()

M2_ARMORS           = (
    0x04001101, 0x04001102, 0x04001103, 0x04001104,
    0x04001109, 0x0400110A, 0x0400110B,
)
M2_ARMOR_ROYAL      = 0x04001101
M2_ARMOR_SHEARLING  = 0x04001102
M2_ARMOR_WITCH      = 0x04001103
M2_COBJ_TIERS       = {
    0x03001103: 1.0,  # Witch's outfit
    0x0300110B: 1.0,  # Witch's outfit unshod
    0x03001102: 2.0,  # Shearling outfit
    0x03001104: 2.0,  # Shearling outfit hoodless
    0x03001101: 2.0,  # Royal outfit
    0x03001109: 2.0,  # Royal outfit capeless
    0x0300110A: 2.0,  # Royal outfit peltless
}

M3_SPEL_PRISMATIC   = 0x0500C8C5
M3_SPEL_UMBRAL      = 0x0500F099
M3_SPEL_STRANGLE    = 0x05011836
M3_SPELLS           = (M3_SPEL_STRANGLE, M3_SPEL_UMBRAL, M3_SPEL_PRISMATIC)
M3_WEAP_STAFF       = 0x05006E9D
M3_EXPL_BURST       = 0x0500F09A  # KNMPlayable_magic_explodiss (0 force, 0 dmg)
M3_EFSH_VORTEX      = 0x0500F097  # KNMPlayable_magic_fxsum
M3_LIGH_PURPLE      = 0x0500F092  # Umbral purple ambient light
M3_COBJ_TIERS       = {
    0x03001200: 1.0,  # Stranglehold tome
    0x03001201: 2.0,  # Umbral Mass tome
    0x03001202: 3.0,  # Prismatic Beam tome
    0x03006E9D: 3.0,  # Skull of the Ominous King staff
}

# Vanilla Skyrim.esm FormIDs
SKY_PLAYER_NPC      = 0x00000007
SKY_PLAYER_REF      = 0x00000014
SKY_HAIR_BLONDE     = 0x000A042E  # HairColor04HoneyBlond (exact KNM_AcalyphaFollower HCLF)
SKY_RACE_NORD       = 0x00013746  # NordRace
SKY_NOSCAR_HP       = 0x000EC1B2  # MarksFemaleHumanoid00NoGash
SKY_NOBEARD_HP      = 0x000F5009  # HumanBeard00NoBeard (empty PNAM=4 HDPT)
SKY_VOICE_EQUP      = 0x00025BEE
SKY_MGEF_TEMPLATE   = 0x00092C45  # WerewolfChangeEffect (clean Script MGEF)
SKY_MGEF_RECOV_TMPL = 0x000E5F52  # doomStaminaRecoveryEffect (PeakValueModifier AV=157)
SKY_MGEF_DMGR_TMPL  = 0x000A1A45  # AbDamageMagickaRate (ValueModifier Detrimental AV=156)
SKY_SPEL_AB_TMPL    = 0x000E5F51  # doomAtronachAbility (type=4 Ability)
SKY_SPEL_LP_TMPL    = 0x000AA01D  # PowerKhajiitNightEye (Lesser Power)
SKY_FLST_HUMANOID   = 0x000A803F  # HeadPartsAllRacesMinusBeast (includes all vampire races)
SKY_BOOK_TMPL       = 0x000B3236  # MGRitual02Book1
SKY_NOTE_TMPL       = 0x000DDFB6  # dunPOIWitchNote
SKY_STAT_CIRCLE     = 0x000D7BA1  # MiddenSummonCircle01
SKY_CELL_ANISE      = 0x000DDF7C  # AnisesCabin01
SKY_CELL_GLENMORIL  = 0x0001526E  # GlenmorilCoven01
SKY_WRLD_TAMRIEL    = 0x0000003C  # Tamriel
SKY_CELL_TAM_PERS   = 0x00000D74  # Tamriel persistent cell
SKY_CELL_APPR_MARSH = 0x0000933E  # DoomstoneTundraMarsh01 (-14, 19)

# 8 humanoid mortal/vampire race pairs, mortal default eye HEAD FormIDs, and plain English names
# (verified against Skyrim.esm and Dawnguard.esm)
HUMANOID_VAMP_RACE_PAIRS = (
    # (mortal_fid, vampire_fid, mortal_male_eye, mortal_female_eye, display_name)
    (0x00013746, 0x00088794, 0x000E7AEE, 0x00051548, "Nord"),
    (0x00013741, 0x0008883C, 0x00051632, 0x00051548, "Breton"),
    (0x00013742, 0x0008883D, 0x00051625, 0x00051540, "Dark Elf"),
    (0x00013743, 0x00088840, 0x00051627, 0x0005153F, "High Elf"),
    (0x00013744, 0x00088844, 0x00051632, 0x00051548, "Imperial"),
    (0x00013747, 0x000A82B9, 0x0009250A, 0x00040222, "Orc"),
    (0x00013748, 0x00088846, 0x00051632, 0x00051548, "Redguard"),
    (0x00013749, 0x00088884, 0x00051626, 0x00051510, "Wood Elf"),
)
SKYRIM_MESHES0_BSA = Path(r"E:\SteamLibrary\steamapps\common\Skyrim Special Edition\Data\Skyrim - Meshes0.bsa")
RACE_HEAD_TAGS = {
    "NAM0", "MNAM", "FNAM", "INDX", "HEAD", "MPAI", "MPAV",
    "RPRM", "AHCM", "FTSM", "DFTM", "RPRF", "AHCF", "FTSF", "DFTF",
    "TINI", "TINT", "TINP", "TIND", "TINC", "TINV", "TIRS",
}


# ---------------------------------------------------------------------------
# Low-level ESP helpers
# ---------------------------------------------------------------------------
def sub(tag: str, data: bytes) -> bytes:
    if len(data) > 0xFFFF:
        return (
            struct.pack("<4sHI", b"XXXX", 4, len(data))
            + struct.pack("<4sH", tag.encode("ascii"), 0)
            + data
        )
    return struct.pack("<4sH", tag.encode("ascii"), len(data)) + data


def cstr(text: str) -> bytes:
    return text.encode("utf-8") + b"\0"


def rec(kind: str, fid: int, payload: bytes, flags: int = 0) -> bytes:
    return struct.pack("<4sIIIIHH", kind.encode("ascii"), len(payload), flags, fid, 0, 44, 0) + payload


def grup(label: bytes, body: bytes, gtype: int = 0) -> bytes:
    return struct.pack("<4sI4sIII", b"GRUP", 24 + len(body), label, gtype, 0, 0) + body


def read_subs(pay: bytes) -> list[tuple[str, bytes]]:
    subs = []
    p = 0
    while p + 6 <= len(pay):
        tag = pay[p:p + 4]
        sz = struct.unpack("<H", pay[p + 4:p + 6])[0]
        if tag == b"XXXX":
            sz = struct.unpack("<I", pay[p + 6:p + 10])[0]
            p += 10
            tag = pay[p:p + 4]
            p += 6
        else:
            p += 6
        subs.append((tag.decode("ascii"), pay[p:p + sz]))
        p += sz
    return subs


def load_records(esp_path: Path, target_types: set[str], target_fids: set[int] | None = None) -> dict[int, tuple[str, int, list[tuple[str, bytes]]]]:
    data = esp_path.read_bytes()
    tes4_sz = struct.unpack("<I", data[4:8])[0]
    found: dict[int, tuple[str, int, list[tuple[str, bytes]]]] = {}

    def walk(start: int, end: int) -> None:
        p = start
        while p < end:
            sig = data[p:p + 4]
            if sig == b"GRUP":
                gsz = struct.unpack("<I", data[p + 4:p + 8])[0]
                glabel = data[p + 8:p + 12]
                gtype = struct.unpack("<I", data[p + 12:p + 16])[0]
                if gtype == 0:
                    if glabel.decode("ascii", "ignore") in target_types:
                        walk(p + 24, p + gsz)
                elif gtype == 1:
                    if struct.unpack("<I", glabel)[0] == SKY_WRLD_TAMRIEL and "CELL" in target_types:
                        walk(p + 24, p + gsz)
                elif gtype in (2, 3, 4, 5):
                    walk(p + 24, p + gsz)
                p += gsz
            else:
                sz, flg, fid = struct.unpack("<III", data[p + 4:p + 16])
                sname = sig.decode("ascii")
                if sname in target_types and (target_fids is None or fid in target_fids):
                    pay = data[p + 24:p + 24 + sz]
                    if flg & 0x00040000:
                        pay = zlib.decompress(pay[4:])
                    found[fid] = (sname, flg & ~0x00040000, read_subs(pay))
                p += 24 + sz

    walk(24 + tes4_sz, len(data))
    return found


def remap_fid(fid: int, new_mod_idx: int) -> int:
    if (fid >> 24) == 0x03:
        return (new_mod_idx << 24) | (fid & 0x00FFFFFF)
    return fid


def ctda_get_global(glob_fid: int, cmp_op: int, value: float) -> bytes:
    # Skyrim SE CTDA (32 bytes): op(1), pad(3), val(f32), func(u16=74), pad(2),
    # param1(u32=glob_fid), param2(u32=0), runOn(u32=0 Subject), ref(u32=0), param3(i32=-1)
    # cmp_op: 0x00 = '==', 0x60 = '>='
    return struct.pack("<B3xfH2xIIIIi", cmp_op, value, 74, glob_fid, 0, 0, 0, -1)


def vmad_prop_obj(name: str, fid: int, alias_id: int = 0xFFFF) -> bytes:
    nb = name.encode("ascii")
    return struct.pack("<H", len(nb)) + nb + struct.pack("<BBHHI", 1, 1, 0, alias_id, fid)


def vmad_script(name: str, props: list[bytes]) -> bytes:
    nb = name.encode("ascii")
    return struct.pack("<H", len(nb)) + nb + struct.pack("<BH", 0, len(props)) + b"".join(props)


def vmad_simple(script_name: str, props: list[bytes]) -> bytes:
    return struct.pack("<HHH", 5, 2, 1) + vmad_script(script_name, props)


def vmad_quest(quest_script: str, quest_props: list[bytes], aliases: list[tuple[int, int, str, list[bytes]]]) -> bytes:
    out = bytearray()
    out += struct.pack("<HHH", 5, 2, 1)
    out += vmad_script(quest_script, quest_props)
    # Fragment block: version/unk=2, fragmentCount=0, fileNameLen=0
    out += struct.pack("<BHH", 2, 0, 0)
    # Alias scripts table
    out += struct.pack("<H", len(aliases))
    for alias_id, quest_fid, sname, sprops in aliases:
        # ObjectFormat 2: unk(u16=0), aliasID(u16), questFormID(u32)
        out += struct.pack("<HHI", 0, alias_id, quest_fid)
        out += struct.pack("<HHH", 5, 2, 1)
        out += vmad_script(sname, sprops)
    return bytes(out)


def make_refr(fid: int, base_fid: int, pos: tuple[float, float, float], rot: tuple[float, float, float] = (0.0, 0.0, 0.0), scale: float | None = None, persistent: bool = False) -> bytes:
    pay = sub("NAME", struct.pack("<I", base_fid))
    if scale is not None:
        pay += sub("XSCL", struct.pack("<f", scale))
    pay += sub("DATA", struct.pack("<6f", pos[0], pos[1], pos[2], rot[0], rot[1], rot[2]))
    flags = 0x00000400 if persistent else 0
    return rec("REFR", fid, pay, flags=flags)


def make_book(fid: int, edid: str, title: str, text: str, tmpl_subs: list[tuple[str, bytes]], vmad: bytes | None = None, value: int = 25) -> bytes:
    html = text.replace("\n", "<br>\n")
    pay = sub("EDID", cstr(edid))
    if vmad is not None:
        pay += sub("VMAD", vmad)
    by_tag = dict(tmpl_subs)
    pay += sub("OBND", by_tag["OBND"])
    pay += sub("FULL", cstr(title))
    pay += sub("MODL", by_tag["MODL"])
    if "MODT" in by_tag:
        pay += sub("MODT", by_tag["MODT"])
    pay += sub("DESC", cstr(html))
    if "KSIZ" in by_tag and "KWDA" in by_tag:
        pay += sub("KSIZ", by_tag["KSIZ"])
        pay += sub("KWDA", by_tag["KWDA"])
    # DATA: flags(u8), type(u8), pad(2), teaches(i32=-1), value(u32), weight(f32)
    pay += sub("DATA", struct.pack("<BBhIIf", 0, 0, 0, 0xFFFFFFFF, value, 1.0))
    if "INAM" in by_tag:
        pay += sub("INAM", by_tag["INAM"])
    pay += sub("CNAM", b"\0")
    return rec("BOOK", fid, pay)


def make_acti(fid: int, edid: str, full: str, modl: str, obnd: bytes, vmad: bytes) -> bytes:
    pay = (
        sub("EDID", cstr(edid))
        + sub("VMAD", vmad)
        + sub("OBND", obnd)
        + sub("FULL", cstr(full))
        + sub("MODL", cstr(modl))
        + sub("FNAM", struct.pack("<H", 0))
    )
    return rec("ACTI", fid, pay)


def build_esp() -> bytes:
    print("[1/4] Reading master records from Skyrim.esm and Mods 1-3...")
    mortal_race_fids = {m for m, _, _, _, _ in HUMANOID_VAMP_RACE_PAIRS}
    vamp_race_fids = {v for _, v, _, _, _ in HUMANOID_VAMP_RACE_PAIRS}

    sky_recs = load_records(
        SKYRIM_ESM,
        {"MGEF", "SPEL", "BOOK", "CELL", "WRLD", "HDPT", "RACE"},
        {
            SKY_MGEF_TEMPLATE, SKY_MGEF_RECOV_TMPL,
            SKY_MGEF_DMGR_TMPL, SKY_SPEL_AB_TMPL, SKY_SPEL_LP_TMPL,
            SKY_BOOK_TMPL, SKY_NOTE_TMPL,
            SKY_CELL_ANISE, SKY_CELL_GLENMORIL, SKY_WRLD_TAMRIEL,
            SKY_CELL_TAM_PERS, SKY_CELL_APPR_MARSH,
            0x0007291E, 0x000E7AEB,  # FemaleEyesHumanVampire, MaleEyesHumanVampire
        } | mortal_race_fids,
    )
    for req in {
        SKY_MGEF_TEMPLATE, SKY_MGEF_RECOV_TMPL,
        SKY_MGEF_DMGR_TMPL, SKY_SPEL_AB_TMPL, SKY_SPEL_LP_TMPL,
        SKY_BOOK_TMPL, SKY_NOTE_TMPL,
        SKY_CELL_ANISE, SKY_CELL_GLENMORIL, SKY_WRLD_TAMRIEL,
        SKY_CELL_TAM_PERS, SKY_CELL_APPR_MARSH,
        0x0007291E, 0x000E7AEB,
    } | mortal_race_fids:
        assert req in sky_recs, f"Missing Skyrim.esm record 0x{req:08X}"

    dg_recs = load_records(
        DAWNGUARD_ESM,
        {"TXST", "HDPT", "RACE"},
        {
            0x02006F9C, 0x02006F83,  # SkinHeadFemaleVampire, SkinHeadMaleDarkElfVampire
            0x02006F90, 0x02006F88,  # FemaleEyesHumanVampire01, MaleEyesHumanVampire01
            0x0200D6D3, 0x0200D6D4,  # FemaleEyesHumanVampireNord, FemaleEyesHumanVampire01Nord
            0x0200D6D5, 0x0200D6D6,  # MaleEyesHumanVampireNord, MaleEyesHumanVampire01Nord
        } | vamp_race_fids,
    )
    for req in {0x02006F9C, 0x02006F83, 0x02006F90, 0x02006F88, 0x0200D6D3, 0x0200D6D4, 0x0200D6D5, 0x0200D6D6} | vamp_race_fids:
        assert req in dg_recs, f"Missing Dawnguard.esm record 0x{req:08X}"

    m1_hdpts = load_records(MOD1_ESP, {"HDPT"}, set(M1_HIDE_HDPTS)) if M1_HIDE_HDPTS else {}
    assert len(m1_hdpts) == len(M1_HIDE_HDPTS), f"Expected {len(M1_HIDE_HDPTS)} HDPTs, got {len(m1_hdpts)}"

    m2_cobjs = load_records(MOD2_ESP, {"COBJ"})
    assert len(m2_cobjs) == 7, f"Expected 7 Mod 2 COBJs, got {len(m2_cobjs)}"

    m3_cobjs = load_records(MOD3_ESP, {"COBJ"})
    assert len(m3_cobjs) == 4, f"Expected 4 Mod 3 COBJs, got {len(m3_cobjs)}"

    m3_spels = load_records(MOD3_ESP, {"SPEL"}, {0x0300C8C5, 0x0300F099, 0x03011836})
    assert len(m3_spels) == 3, f"Expected 3 Mod 3 SPELs, got {len(m3_spels)}"

    print("[2/4] Building overrides (Player, HDPT, COBJ, SPEL)...")
    # GLOB
    glob_body = (
        rec("GLOB", FID_GLOB_TIER, sub("EDID", cstr("AcaQ_UnlockTier")) + sub("FNAM", b"f") + sub("FLTV", struct.pack("<f", 0.0)))
        + rec("GLOB", FID_GLOB_ISWITCH, sub("EDID", cstr("AcaQ_IsWitchForm")) + sub("FNAM", b"f") + sub("FLTV", struct.pack("<f", 0.0)))
        + rec("GLOB", FID_GLOB_HUNGER, sub("EDID", cstr("AcaQ_HungerValue")) + sub("FNAM", b"f") + sub("FLTV", struct.pack("<f", 0.0)))
    )

    # CLFM records (exact Acalypha porcelain RGB(148, 186, 209) + saved original skin slot + Witch jet-black hair + Vampire pale skin)
    clfm_body = (
        rec(
            "CLFM",
            FID_CLFM_WITCHSKIN,
            sub("EDID", cstr("AcaQ_WitchSkinColor"))
            + sub("FULL", cstr("Acalypha Porcelain"))
            + sub("CNAM", bytes([148, 186, 209, 0]))
            + sub("FNAM", struct.pack("<I", 0)),
        )
        + rec(
            "CLFM",
            FID_CLFM_ORIGSKIN,
            sub("EDID", cstr("AcaQ_SavedOrigSkinColor"))
            + sub("FULL", cstr("Saved Original Skin"))
            + sub("CNAM", bytes([200, 180, 165, 0]))
            + sub("FNAM", struct.pack("<I", 0)),
        )
        + rec(
            "CLFM",
            FID_CLFM_WITCHHAIR,
            sub("EDID", cstr("AcaQ_WitchHairColor"))
            + sub("FULL", cstr("Witch Jet Black"))
            + sub("CNAM", bytes([0, 0, 0, 0]))
            + sub("FNAM", struct.pack("<I", 0)),
        )
        + rec(
            "CLFM",
            FID_CLFM_VAMPPALE,
            sub("EDID", cstr("AcaQ_VampirePaleColor"))
            + sub("FULL", cstr("Vampire Pale Skin"))
            + sub("CNAM", bytes([218, 222, 228, 0]))
            + sub("FNAM", struct.pack("<I", 0)),
        )
    )

    # TXST for Vampire Eye 128 (Quirk_Eyes_Red textures — zero hard master dependency on Quirk Eyes.esp)
    txst_body = bytearray(rec(
        "TXST",
        FID_TXST_VAMPEYE,
        sub("EDID", cstr("AcaQ_VampireEyesRed_TXST"))
        + sub("OBND", bytes(12))
        + sub("TX00", cstr("Quirk\\Eyes\\32_Red.dds"))
        + sub("TX01", cstr("Actors\\Character\\Eyes\\EyeBrown_n.dds"))
        + sub("TX02", cstr("Actors\\Character\\Eyes\\EyeEnvironmentMask_M.dds"))
        + sub("TX05", cstr("Cubemaps\\EyeCubeMap.dds"))
        + sub("DNAM", b"\x00\x00"),
    ))

    # Override Dawnguard vampire head TXSTs to remove cleft-lip/sunken-cheek/bat-nose textures globally
    def override_txst_paths(src_rec, fid: int, tx00: str, tx01: str) -> bytes:
        _, flg, subs = src_rec
        out = bytearray()
        has0, has1 = False, False
        for t, v in subs:
            if t == "TX00":
                v = cstr(tx00); has0 = True
            elif t == "TX01":
                v = cstr(tx01); has1 = True
            out += sub(t, v)
        assert has0 and has1, f"TXST 0x{fid:08X} missing TX00/TX01"
        return rec("TXST", fid, bytes(out), flags=flg)

    txst_body += override_txst_paths(
        dg_recs[0x02006F9C], 0x02006F9C,
        "Actors\\Character\\Female\\FemaleHead.dds",
        "Actors\\Character\\Female\\FemaleHead_msn.dds",
    )
    txst_body += override_txst_paths(
        dg_recs[0x02006F83], 0x02006F83,
        "Actors\\Character\\Male\\MaleHead.dds",
        "Actors\\Character\\Male\\MaleHead_msn.dds",
    )
    txst_body = bytes(txst_body)

    # FLST
    flst_body = (
        rec("FLST", FID_FLST_ARMORS, sub("EDID", cstr("AcaQ_WitchArmorsList")) + b"".join(sub("LNAM", struct.pack("<I", f)) for f in M2_ARMORS))
        + rec("FLST", FID_FLST_SPELLS, sub("EDID", cstr("AcaQ_WitchSpellsList")) + b"".join(sub("LNAM", struct.pack("<I", f)) for f in M3_SPELLS))
        + rec("FLST", FID_FLST_WEAPONS, sub("EDID", cstr("AcaQ_WitchWeaponsList")) + sub("LNAM", struct.pack("<I", M3_WEAP_STAFF)))
    )

    # HDPT overrides (hide Playable bit 0x01 in RaceMenu) + non-playable Vampire Eye 128 HDPTs (Quirk_Eyes_Red)
    hdpt_body = bytearray()
    for fid in M1_HIDE_HDPTS:
        _, flg, subs = m1_hdpts[fid]
        out = bytearray()
        for t, v in subs:
            if t == "DATA":
                v = bytes([v[0] & ~0x01])
            elif t == "HNAM":
                v = struct.pack("<I", remap_fid(struct.unpack("<I", v)[0], 0x03))
            out += sub(t, v)
        hdpt_body += rec("HDPT", fid, bytes(out), flags=flg)

    eye_modt = struct.pack("<III", 2, 0, 0)
    hdpt_body += rec(
        "HDPT",
        FID_HDPT_VAMPEYE_F,
        sub("EDID", cstr("AcaQ_VampireEyesRedF_HP"))
        + sub("FULL", cstr("Vampire Red Eyes"))
        + sub("MODL", cstr("Actors\\Character\\Character Assets\\EyesFemale.nif"))
        + sub("MODT", eye_modt)
        + sub("DATA", b"\x05")  # Playable | Female (matches Quirk_Eyes_Red & FemaleEyesHumanVampire01)
        + sub("PNAM", struct.pack("<I", 2))
        + sub("NAM0", struct.pack("<I", 1))
        + sub("NAM1", cstr("Actors\\Character\\Character Assets\\EyesFemale.tri"))
        + sub("NAM0", struct.pack("<I", 2))
        + sub("NAM1", cstr("Actors\\Character\\Character Assets\\EyesFemaleChargen.tri"))
        + sub("TNAM", struct.pack("<I", FID_TXST_VAMPEYE))
        + sub("RNAM", struct.pack("<I", SKY_FLST_HUMANOID)),
    )

    # Override ALL 8 vanilla/Dawnguard vampire eye HDPTs: replace BOTH MODL (removes yellow glowing Eyes*Vampire.nif!) and TNAM (Eye 128 Quirk_Eyes_Red)
    def override_eye_hdpt(src_rec, fid: int, new_tnam: int, new_modl: str) -> bytes:
        _, flg, subs = src_rec
        out = bytearray()
        replaced_tnam = False
        replaced_modl = False
        for t, v in subs:
            if t == "FULL":
                v = cstr("Vampire Red Eyes")
            elif t == "MODL":
                v = cstr(new_modl)
                replaced_modl = True
            elif t == "MODT":
                v = eye_modt
            elif t == "TNAM":
                v = struct.pack("<I", new_tnam)
                replaced_tnam = True
            elif t == "RNAM" and not replaced_tnam:
                out += sub("TNAM", struct.pack("<I", new_tnam))
                replaced_tnam = True
            out += sub(t, v)
        assert replaced_modl, f"HDPT 0x{fid:08X} missing MODL"
        if not replaced_tnam:
            out += sub("TNAM", struct.pack("<I", new_tnam))
        return rec("HDPT", fid, bytes(out), flags=flg)

    eyes_f_nif = "Actors\\Character\\Character Assets\\EyesFemale.nif"
    eyes_m_nif = "Actors\\Character\\Character Assets\\EyesMale.nif"
    for eyefid, src, modl in (
        (0x02006F90, dg_recs[0x02006F90], eyes_f_nif),
        (0x0200D6D3, dg_recs[0x0200D6D3], eyes_f_nif),
        (0x0200D6D4, dg_recs[0x0200D6D4], eyes_f_nif),
        (0x0007291E, sky_recs[0x0007291E], eyes_f_nif),
        (0x02006F88, dg_recs[0x02006F88], eyes_m_nif),
        (0x0200D6D5, dg_recs[0x0200D6D5], eyes_m_nif),
        (0x0200D6D6, dg_recs[0x0200D6D6], eyes_m_nif),
        (0x000E7AEB, sky_recs[0x000E7AEB], eyes_m_nif),
    ):
        hdpt_body += override_eye_hdpt(src, eyefid, FID_TXST_VAMPEYE, modl)
    hdpt_body += rec(
        "HDPT",
        FID_HDPT_VAMPEYE_M,
        sub("EDID", cstr("AcaQ_VampireEyesRedM_HP"))
        + sub("FULL", cstr("Vampire Red Eyes"))
        + sub("MODL", cstr("Actors\\Character\\Character Assets\\EyesMale.nif"))
        + sub("MODT", eye_modt)
        + sub("DATA", b"\x03")  # Playable | Male (matches Quirk_MaleEyes_RED & MaleEyesHumanVampire01)
        + sub("PNAM", struct.pack("<I", 2))
        + sub("NAM0", struct.pack("<I", 1))
        + sub("NAM1", cstr("Actors\\Character\\Character Assets\\EyesMale.tri"))
        + sub("NAM0", struct.pack("<I", 2))
        + sub("NAM1", cstr("Actors\\Character\\Character Assets\\EyesMaleCharGen.tri"))
        + sub("TNAM", struct.pack("<I", FID_TXST_VAMPEYE))
        + sub("RNAM", struct.pack("<I", SKY_FLST_HUMANOID)),
    )

    # RACE overrides for all 8 humanoid *RaceVampire records:
    # Clear bit 0x04000000 (Overlay Head Part List) so FemaleHead*Vampire is never rendered on top of custom heads,
    # and copy mortal Head Data span swapping ONLY the default Male/Female eye HEAD to our Eye 128 overrides.
    def find_race_head_span(subs: list[tuple[str, bytes]]) -> tuple[int, int]:
        start = None
        for i in range(len(subs) - 1):
            if subs[i][0] == "NAM0" and subs[i + 1][0] in ("MNAM", "FNAM"):
                start = i
                break
        assert start is not None, "RACE missing Head Data NAM0/MNAM/FNAM block"
        end = start
        while end < len(subs) and subs[end][0] in RACE_HEAD_TAGS:
            end += 1
        return start, end

    race_body = bytearray()
    for mfid, vfid, m_eye, f_eye, rname in HUMANOID_VAMP_RACE_PAIRS:
        _, _, msubs = sky_recs[mfid]
        _, vflg, vsubs = dg_recs[vfid]

        ms, me = find_race_head_span(msubs)
        vs, ve = find_race_head_span(vsubs)
        assert vsubs[ve:] and vsubs[ve][0] == "NAM8", f"RACE 0x{vfid:08X} missing trailing NAM8"

        # Grab mortal TINL (tint list count) and HCLF (default hair colors) so RaceMenu/skee matches mortal race cleanly
        m_tinl_list = [v for t, v in msubs[:ms] if t == "TINL"]
        assert m_tinl_list, f"Mortal RACE 0x{mfid:08X} missing TINL"
        m_tinl = m_tinl_list[0]
        m_hclf_list = [v for t, v in msubs[:ms] if t == "HCLF"]
        m_hclf = m_hclf_list[0] if m_hclf_list else None

        # Copy mortal head span and swap ONLY default Male/Female eye HEAD to overridden Eye 128 HDPTs
        mode = ""
        m_replaced = 0
        f_replaced = 0
        patched_head: list[tuple[str, bytes]] = []
        for t, v in msubs[ms:me]:
            if t == "MNAM":
                mode = "M"
            elif t == "FNAM":
                mode = "F"
            elif t == "HEAD":
                hfid = struct.unpack("<I", v)[0]
                if mode == "M" and hfid == m_eye:
                    v = struct.pack("<I", 0x02006F88)  # MaleEyesHumanVampire01 (Eye 128)
                    m_replaced += 1
                elif mode == "F" and hfid == f_eye:
                    v = struct.pack("<I", 0x02006F90)  # FemaleEyesHumanVampire01 (Eye 128)
                    f_replaced += 1
            patched_head.append((t, v))
        assert m_replaced == 1, f"RACE 0x{vfid:08X}: expected 1 male eye swap, got {m_replaced}"
        assert f_replaced == 1, f"RACE 0x{vfid:08X}: expected 1 female eye swap, got {f_replaced}"

        # Clear ONLY bit 0x04000000 (Overlay Head Part List) in DATA@0x20,
        # replace localized 4-byte FULL/DESC IDs with plain UTF-8 strings,
        # and align TINL/HCLF with the mortal race.
        patched_pre: list[tuple[str, bytes]] = []
        data_patched = False
        full_patched = False
        desc_patched = False
        tinl_patched = False
        has_hclf = any(t == "HCLF" for t, _ in vsubs[:vs])
        for t, v in vsubs[:vs]:
            if t == "DATA":
                assert len(v) == 164, f"RACE 0x{vfid:08X} unexpected DATA len {len(v)}"
                d = bytearray(v)
                flags1 = struct.unpack_from("<I", d, 0x20)[0]
                flags1 &= ~0x04000000
                struct.pack_into("<I", d, 0x20, flags1)
                assert (flags1 & 0x04000000) == 0
                assert (flags1 & 0x00000001) == 0
                v = bytes(d)
                data_patched = True
            elif t == "FULL":
                v = cstr(rname)
                full_patched = True
            elif t == "DESC":
                v = cstr(f"{rname} Vampire")
                desc_patched = True
            elif t == "TINL":
                if m_hclf is not None and not has_hclf:
                    patched_pre.append(("HCLF", m_hclf))
                    has_hclf = True
                v = m_tinl
                tinl_patched = True
            patched_pre.append((t, v))
        assert data_patched, f"RACE 0x{vfid:08X} missing DATA"
        assert full_patched and desc_patched, f"RACE 0x{vfid:08X} missing FULL/DESC"
        if m_hclf is not None and not has_hclf:
            patched_pre.append(("HCLF", m_hclf))
        if not tinl_patched:
            patched_pre.append(("TINL", m_tinl))

        race_pay = b"".join(sub(t, v) for t, v in (patched_pre + patched_head + vsubs[ve:]))
        race_body += rec("RACE", vfid, race_pay, flags=vflg)

    # NPC_ 0x00000007 override removed so Mod 4 never locks/overrides the Player body skin from Mod 1

    # MGEF + SPEL for Aspect of the Witch (Lesser Power)
    _, _, mg_tmpl = sky_recs[SKY_MGEF_TEMPLATE]
    mg_data = bytearray(dict(mg_tmpl)["DATA"])
    # Flags: NoDuration(0x200) | NoMagnitude(0x400) | NoArea(0x800) | HideInUI(0x8000) | NoDeathDispel(0x10000000)
    struct.pack_into("<I", mg_data, 0, 0x00008E00)
    struct.pack_into("<f", mg_data, 4, 0.0)   # baseCost
    struct.pack_into("<I", mg_data, 8, 0)     # relatedID
    struct.pack_into("<I", mg_data, 12, 0xFFFFFFFF)  # skill = None
    struct.pack_into("<f", mg_data, 28, 0.0)  # taperWeight
    struct.pack_into("<I", mg_data, 32, 0)    # hitShader
    struct.pack_into("<I", mg_data, 36, 0)    # enchantShader
    struct.pack_into("<f", mg_data, 56, 0.0)  # castingTime
    struct.pack_into("<I", mg_data, 64, 0)    # assocItem1 (none)
    # Wait: keep archetype from WerewolfChangeEffect (Script = 1 at offset 60 in SSE!)
    mg_data[80:84] = struct.pack("<I", 0)     # castingLight = None
    mg_data[84:88] = struct.pack("<f", 0.0)   # taperCurve
    mg_data[88:92] = struct.pack("<I", 0)     # taperDuration
    mg_data[92:96] = struct.pack("<I", 0)     # hitEffectArt
    mg_data[96:100] = struct.pack("<I", 0)    # enchantArt
    mg_data[100:104] = struct.pack("<I", 0)   # projectile
    mg_data[104:108] = struct.pack("<I", 0)   # explosion
    struct.pack_into("<I", mg_data, 108, 1)   # castType = FireAndForget (1)
    struct.pack_into("<I", mg_data, 112, 0)   # delivery = Self (0)
    struct.pack_into("<I", mg_data, 116, 0)   # secondAV = None
    struct.pack_into("<I", mg_data, 120, 0)   # castingArt
    struct.pack_into("<I", mg_data, 124, 0)   # hitEffectArt
    struct.pack_into("<I", mg_data, 128, 0)   # impactData
    struct.pack_into("<I", mg_data, 136, 0)   # dualCastID
    struct.pack_into("<I", mg_data, 144, 0)   # imageSpaceMod
    struct.pack_into("<I", mg_data, 148, 0)   # perkToApply
    mgef_pay = (
        sub("EDID", cstr("AcaQ_AspectToggleMGEF"))
        + sub("VMAD", vmad_simple("AcaQ_ToggleFormScript", [vmad_prop_obj("MainQuest", FID_QUST_MAIN)]))
        + sub("FULL", cstr("Aspect of the Witch"))
        + sub("MDOB", struct.pack("<I", 0x000435A5))
        + sub("DATA", bytes(mg_data))
        + sub("DNAM", cstr("Shift between your mortal guise and the bound Aspect of the Witch."))
    )
    mgef_body = bytearray(rec("MGEF", FID_MGEF_TOGGLE, mgef_pay))

    # MGEF for Devour Soul Gem Lesser Power (same clean Script template as AspectToggle)
    dev_mgef_pay = (
        sub("EDID", cstr("AcaQ_DevourSoulGemMGEF"))
        + sub("VMAD", vmad_simple("AcaQ_DevourSoulGemScript", [vmad_prop_obj("MainQuest", FID_QUST_MAIN)]))
        + sub("FULL", cstr("Devour Soul Gem"))
        + sub("MDOB", struct.pack("<I", 0x000435A5))
        + sub("DATA", bytes(mg_data))
        + sub("DNAM", cstr("Consume a filled Soul Gem from your pack to sate your hunger and restore Magicka."))
    )
    mgef_body += rec("MGEF", FID_MGEF_DEVOUR, dev_mgef_pay)

    # Hunger Ability MGEFs (verified offsets from Skyrim.esm)
    recov_raw = bytearray(dict(sky_recs[SKY_MGEF_RECOV_TMPL][2])["DATA"])
    assert len(recov_raw) == 152
    assert struct.unpack_from("<I", recov_raw, 0)[0] == 0x00200802
    assert struct.unpack_from("<II", recov_raw, 64) == (34, 157)

    dmgr_raw = bytearray(dict(sky_recs[SKY_MGEF_DMGR_TMPL][2])["DATA"])
    assert len(dmgr_raw) == 152
    assert struct.unpack_from("<I", dmgr_raw, 0)[0] == 0x00208806
    assert struct.unpack_from("<II", dmgr_raw, 64) == (0, 156)

    def make_av_mgef(fid: int, edid: str, full: str, dnam: str, tmpl: bytearray, av: int, detrimental: bool) -> bytes:
        d = bytearray(tmpl)
        flags = struct.unpack_from("<I", d, 0)[0]
        flags &= ~0x00008000  # clear HideInUI so player sees hunger state in Active Effects
        if detrimental:
            flags |= 0x00000004
        else:
            flags &= ~0x00000004
        struct.pack_into("<I", d, 0, flags)
        struct.pack_into("<I", d, 68, av)
        struct.pack_into("<I", d, 32, 0)  # no hit shader
        struct.pack_into("<I", d, 92, 0)  # no hit effect art
        return rec(
            "MGEF",
            fid,
            sub("EDID", cstr(edid))
            + sub("FULL", cstr(full))
            + sub("MDOB", struct.pack("<I", 0x000435A5))
            + sub("DATA", bytes(d))
            + sub("DNAM", cstr(dnam)),
        )

    mgef_body += make_av_mgef(
        FID_MGEF_HMAG_BUFF, "AcaQ_HungerMagRegenBuffMGEF", "Satiated (Magicka)",
        "Well fed. Magicka regenerates <mag>% faster.", recov_raw, 156, False,
    )
    mgef_body += make_av_mgef(
        FID_MGEF_HSTM_BUFF, "AcaQ_HungerStamRegenBuffMGEF", "Satiated (Stamina)",
        "Well fed. Stamina regenerates <mag>% faster.", recov_raw, 157, False,
    )
    mgef_body += make_av_mgef(
        FID_MGEF_HMAG_DEBF, "AcaQ_HungerMagRegenDebuffMGEF", "Hunger (Magicka)",
        "Hunger slows Magicka regeneration by <mag>%.", dmgr_raw, 156, True,
    )
    mgef_body += make_av_mgef(
        FID_MGEF_HSTM_DEBF, "AcaQ_HungerStamRegenDebuffMGEF", "Hunger (Stamina)",
        "Hunger slows Stamina regeneration by <mag>%.", dmgr_raw, 157, True,
    )
    mgef_body = bytes(mgef_body)

    # SPEL overrides (3 Mod 3 spells gated by AcaQ_IsWitchForm == 1.0) + Lesser Powers + Hunger Abilities
    spel_body = bytearray()
    _, _, lp_tmpl = sky_recs[SKY_SPEL_LP_TMPL]
    lp_dict = dict(lp_tmpl)
    lp_spit = bytearray(lp_dict["SPIT"])
    # cost=0, flags=0, type=3 (LesserPower), charge=0.5, castType=1 (FireAndForget), delivery=0 (Self)
    struct.pack_into("<IIIfIIIII", lp_spit, 0, 0, 0, 3, 0.5, 1, 0, 0, 0, 0)
    lp_pay = (
        sub("EDID", cstr("AcaQ_AspectOfTheWitch"))
        + sub("OBND", lp_dict["OBND"])
        + sub("FULL", cstr("Aspect of the Witch"))
        + sub("MDOB", lp_dict["MDOB"])
        + sub("ETYP", struct.pack("<I", SKY_VOICE_EQUP))
        + sub("DESC", cstr("Shift freely between your mortal guise and the Aspect of the Witch. The Covenant's vestments, spells, and staff may only be borne in Witch Form."))
        + sub("SPIT", bytes(lp_spit))
        + sub("EFID", struct.pack("<I", FID_MGEF_TOGGLE))
        + sub("EFIT", struct.pack("<fII", 0.0, 0, 0))
    )
    spel_body += rec("SPEL", FID_SPEL_TOGGLE, lp_pay)

    dev_pay = (
        sub("EDID", cstr("AcaQ_DevourSoulGem"))
        + sub("OBND", lp_dict["OBND"])
        + sub("FULL", cstr("Devour Soul Gem"))
        + sub("MDOB", lp_dict["MDOB"])
        + sub("ETYP", struct.pack("<I", SKY_VOICE_EQUP))
        + sub("DESC", cstr("Consume a filled Soul Gem to sate your hunger and draw arcane energy. Works for Witches and Vampire-Witches alike."))
        + sub("SPIT", bytes(lp_spit))
        + sub("EFID", struct.pack("<I", FID_MGEF_DEVOUR))
        + sub("EFIT", struct.pack("<fII", 0.0, 0, 0))
    )
    spel_body += rec("SPEL", FID_SPEL_DEVOUR, dev_pay)

    # Hunger Ability spells (type=4 Ability, castType=0 ConstantEffect, delivery=0 Self)
    _, _, ab_tmpl = sky_recs[SKY_SPEL_AB_TMPL]
    ab_dict = dict(ab_tmpl)
    ab_spit = bytearray(ab_dict["SPIT"])
    assert len(ab_spit) == 36
    assert struct.unpack_from("<I", ab_spit, 8)[0] == 4, "Expected Ability type=4"
    struct.pack_into("<IIIfIIIII", ab_spit, 0, 0, 0, 4, 0.0, 0, 0, 0, 0, 0)

    def make_hunger_ab(fid: int, edid: str, full: str, desc: str, mgef_mag: int, mgef_stm: int, mag: float) -> bytes:
        return rec(
            "SPEL",
            fid,
            sub("EDID", cstr(edid))
            + sub("OBND", ab_dict["OBND"])
            + sub("FULL", cstr(full))
            + sub("MDOB", ab_dict["MDOB"])
            + sub("ETYP", ab_dict["ETYP"])
            + sub("DESC", cstr(desc))
            + sub("SPIT", bytes(ab_spit))
            + sub("EFID", struct.pack("<I", mgef_mag))
            + sub("EFIT", struct.pack("<fII", mag, 0, 0))
            + sub("EFID", struct.pack("<I", mgef_stm))
            + sub("EFIT", struct.pack("<fII", mag, 0, 0)),
        )

    spel_body += make_hunger_ab(
        FID_SPEL_HUNGER_0, "AcaQ_HungerStage0_Ab", "Satiated",
        "Your hunger is sated. Magicka and Stamina regenerate faster.",
        FID_MGEF_HMAG_BUFF, FID_MGEF_HSTM_BUFF, 10.0,
    )
    spel_body += make_hunger_ab(
        FID_SPEL_HUNGER_2, "AcaQ_HungerStage2_Ab", "Hungry",
        "You are hungry. Devour a filled Soul Gem or feed on blood.",
        FID_MGEF_HMAG_DEBF, FID_MGEF_HSTM_DEBF, 15.0,
    )
    spel_body += make_hunger_ab(
        FID_SPEL_HUNGER_3, "AcaQ_HungerStage3_Ab", "Famished",
        "You are famished. Your reserves recover much more slowly.",
        FID_MGEF_HMAG_DEBF, FID_MGEF_HSTM_DEBF, 30.0,
    )
    spel_body += make_hunger_ab(
        FID_SPEL_HUNGER_4, "AcaQ_HungerStage4_Ab", "Starving",
        "You are starving! Feed on blood or devour a filled Soul Gem soon.",
        FID_MGEF_HMAG_DEBF, FID_MGEF_HSTM_DEBF, 50.0,
    )

    # MESG: Devour Soul Gem interactive menu
    mesg_desc = (
        "Hunger: %.0f / 100\n\n"
        "Filled Soul Gems in pack:\n"
        "Petty: %.0f  |  Lesser: %.0f  |  Common: %.0f\n"
        "Greater: %.0f  |  Grand: %.0f  |  Black: %.0f\n\n"
        "Choose a filled Soul Gem to devour:"
    )
    mesg_buttons = (
        "Petty Soul Gem (-15 Hunger)",
        "Lesser Soul Gem (-25 Hunger)",
        "Common Soul Gem (-40 Hunger)",
        "Greater Soul Gem (-60 Hunger)",
        "Grand Soul Gem (-85 Hunger)",
        "Black Soul Gem (-100 Hunger)",
        "Cancel",
    )
    mesg_body = rec(
        "MESG",
        FID_MESG_DEVOUR,
        sub("EDID", cstr("AcaQ_DevourSoulGem_MESG"))
        + sub("DESC", cstr(mesg_desc))
        + sub("FULL", cstr("Devour Soul Gem"))
        + sub("INAM", struct.pack("<I", 0))
        + sub("DNAM", struct.pack("<I", 1))
        + b"".join(sub("ITXT", cstr(btn)) for btn in mesg_buttons),
    )

    gate_cond = ctda_get_global(FID_GLOB_ISWITCH, 0x00, 1.0)
    for src_fid in (0x0300C8C5, 0x0300F099, 0x03011836):
        _, flg, subs = m3_spels[src_fid]
        out = bytearray()
        for t, v in subs:
            if t in ("MDOB", "EFID"):
                v = struct.pack("<I", remap_fid(struct.unpack("<I", v)[0], 0x05))
            out += sub(t, v)
            if t == "EFIT":
                out += sub("CTDA", gate_cond)
        spel_body += rec("SPEL", remap_fid(src_fid, 0x05), bytes(out), flags=flg)

    # COBJ overrides (7 Mod 2 + 4 Mod 3 gated by AcaQ_UnlockTier >= tier)
    cobj_body = bytearray()
    for src_fid, (_, flg, subs) in sorted(m2_cobjs.items()):
        cnam = struct.unpack("<I", dict(subs)["CNAM"])[0]
        tier = M2_COBJ_TIERS[cnam]
        out = bytearray()
        for t, v in subs:
            if t == "CNAM":
                v = struct.pack("<I", remap_fid(struct.unpack("<I", v)[0], 0x04))
            elif t == "CNTO":
                item, cnt = struct.unpack("<II", v)
                v = struct.pack("<II", remap_fid(item, 0x04), cnt)
            out += sub(t, v)
            if t == "COCT":
                out += sub("CTDA", ctda_get_global(FID_GLOB_TIER, 0x60, tier))
        # Ensure CTDA sits right before CNAM (vanilla Skyrim COBJ order)
        cobj_pay = bytearray()
        for t, v in read_subs(bytes(out)):
            if t == "CTDA":
                continue
            if t == "CNAM":
                cobj_pay += sub("CTDA", ctda_get_global(FID_GLOB_TIER, 0x60, tier))
            cobj_pay += sub(t, v)
        cobj_body += rec("COBJ", remap_fid(src_fid, 0x04), bytes(cobj_pay), flags=flg)

    for src_fid, (_, flg, subs) in sorted(m3_cobjs.items()):
        cnam = struct.unpack("<I", dict(subs)["CNAM"])[0]
        tier = M3_COBJ_TIERS[cnam]
        cobj_pay = bytearray()
        for t, v in subs:
            if t == "CNAM":
                cobj_pay += sub("CTDA", ctda_get_global(FID_GLOB_TIER, 0x60, tier))
                v = struct.pack("<I", remap_fid(struct.unpack("<I", v)[0], 0x05))
            elif t == "CNTO":
                item, cnt = struct.unpack("<II", v)
                v = struct.pack("<II", remap_fid(item, 0x05), cnt)
            cobj_pay += sub(t, v)
        cobj_body += rec("COBJ", remap_fid(src_fid, 0x05), bytes(cobj_pay), flags=flg)

    print("[3/4] Building books, activators, quest, and world placements...")
    note_tmpl = sky_recs[SKY_NOTE_TMPL][2]
    book_tmpl = sky_recs[SKY_BOOK_TMPL][2]

    book_body = (
        make_book(
            FID_BOOK_TORN,
            "AcaQ_Book0_TornPage",
            "Torn Covenant Page",
            (
                "To whoever opens the cellar beneath Anise's Cabin:\n\n"
                "Do not complete the chalked line without the Glenmoril seal.\n"
                "My hands burn black already, and the eye in the mirror does not blink when I do.\n\n"
                "If I fail before dusk, leave the circle dark. Walk away."
            ),
            note_tmpl,
            vmad=vmad_simple("AcaQ_TornPageScript", [vmad_prop_obj("MainQuest", FID_QUST_MAIN)]),
            value=10,
        )
        + make_book(
            FID_BOOK_GRIMOIRE,
            "AcaQ_Book1_Grimoire",
            "The Incomplete Grimoire",
            (
                "[pagealign='center']<b>The Incomplete Grimoire</b>[/pagealign]\n\n"
                "I thought three chalk strokes would bind the Ominous King's veil to bone alone. "
                "Instead it took the blood of whoever dared touch the broken ring.\n\n"
                "The first mark grants the Witch's flesh, claws, and the choking grasp called Stranglehold. "
                "Yet the seal remains unanchored.\n\n"
                "The second anchor lies inside Glenmoril Coven, resting upon a skull pedestal past the matriarch's hoard. "
                "Only in Witch Form will the reliquary recognize the blood-debt."
            ),
            book_tmpl,
            value=120,
        )
        + make_book(
            FID_BOOK_LEDGER,
            "AcaQ_Book2_Ledger",
            "Bloodstained Coven Ledger",
            (
                "[pagealign='center']<b>Bloodstained Coven Ledger</b>[/pagealign]\n\n"
                "The Glenmoril sisters kept the stolen vestments sealed behind bone and feather. "
                "They laughed when I begged them for the gravity well.\n\n"
                "With their reliquary claimed, the shearling furs and royal weave obey the mark, "
                "and the Umbral Mass now answers the hand.\n\n"
                "One anchor remains: the misty marsh beside The Apprentice Stone. "
                "There stands the Altar of the Ominous King. Complete the rite in Witch Form, or let the fog take your name."
            ),
            book_tmpl,
            value=200,
        )
        + make_book(
            FID_BOOK_CHRONICLE,
            "AcaQ_Book3_Chronicle",
            "Chronicle of the Ominous King",
            (
                "[pagealign='center']<b>Chronicle of the Ominous King</b>[/pagealign]\n\n"
                "The marsh is quiet. The fog no longer whispers.\n\n"
                "The Incomplete Ritual is closed at last — not by its first author, "
                "whose trembling hand broke beneath the cellar, but by the blood that answered in their stead.\n\n"
                "The Skull of the Ominous King and the Prismatic Beam obey your Aspect. "
                "Shift between mortal flesh and Witch Form whenever you will; the relics sleep when you wear the world's mask, "
                "and awaken the instant the rune returns to your eyes."
            ),
            book_tmpl,
            value=350,
        )
    )

    acti_body = (
        make_acti(
            FID_ACTI_ACT1,
            "AcaQ_Act1_RitualCircle",
            "Incomplete Ritual Circle",
            "Clutter\\Midden\\MiddenSummonCircle01.nif",
            struct.pack("<6h", -128, -128, -4, 128, 128, 16),
            vmad_simple("AcaQ_Act1CircleScript", [vmad_prop_obj("MainQuest", FID_QUST_MAIN)]),
        )
        + make_acti(
            FID_ACTI_ACT2,
            "AcaQ_Act2_CovenReliquary",
            "Coven Reliquary",
            "Clutter\\SkullPedestal\\SkullPedestal.nif",
            struct.pack("<6h", -20, -20, 0, 20, 20, 128),
            vmad_simple("AcaQ_Act2ReliquaryScript", [vmad_prop_obj("MainQuest", FID_QUST_MAIN)]),
        )
        + make_acti(
            FID_ACTI_ACT3,
            "AcaQ_Act3_MarshAltar",
            "Altar of the Ominous King",
            "Clutter\\Quest\\MS06NecromanticAltar.nif",
            struct.pack("<6h", -96, -96, -16, 96, 96, 48),
            vmad_simple("AcaQ_Act3AltarScript", [vmad_prop_obj("MainQuest", FID_QUST_MAIN)]),
        )
    )

    # QUST: AcaQ_IncompleteRitual
    q_props = [
        vmad_prop_obj("AcaQ_UnlockTier", FID_GLOB_TIER),
        vmad_prop_obj("AcaQ_IsWitchForm", FID_GLOB_ISWITCH),
        vmad_prop_obj("WitchSkin", M1_SKIN_ARMO),
        vmad_prop_obj("WitchRace", SKY_RACE_NORD),
        vmad_prop_obj("WitchFace", M1_HEAD_HP),
        vmad_prop_obj("WitchMouth", M1_MOUTH_HP),
        vmad_prop_obj("WitchEyes", M1_EYES_BLUE_HP),
        vmad_prop_obj("WitchBrows", M1_BROWS_HP),
        vmad_prop_obj("WitchHair", M1_HAIR3_HP),
        vmad_prop_obj("WitchNoBeard", SKY_NOBEARD_HP),
        vmad_prop_obj("WitchNoScar", SKY_NOSCAR_HP),
        vmad_prop_obj("WitchHeadTex", M1_HEAD_TEX),
        vmad_prop_obj("WitchHairColor", FID_CLFM_WITCHHAIR),
        vmad_prop_obj("WitchSkinColor", FID_CLFM_WITCHSKIN),
        vmad_prop_obj("SavedOrigSkinColor", FID_CLFM_ORIGSKIN),
        vmad_prop_obj("VampirePaleColor", FID_CLFM_VAMPPALE),
        vmad_prop_obj("VampireEyesRedF", FID_HDPT_VAMPEYE_F),
        vmad_prop_obj("VampireEyesRedM", FID_HDPT_VAMPEYE_M),
        vmad_prop_obj("AcaQ_HungerValue", FID_GLOB_HUNGER),
        vmad_prop_obj("DevourSoulGemSpell", FID_SPEL_DEVOUR),
        vmad_prop_obj("DevourSoulGemMenu", FID_MESG_DEVOUR),
        vmad_prop_obj("HungerAbStage0", FID_SPEL_HUNGER_0),
        vmad_prop_obj("HungerAbStage2", FID_SPEL_HUNGER_2),
        vmad_prop_obj("HungerAbStage3", FID_SPEL_HUNGER_3),
        vmad_prop_obj("HungerAbStage4", FID_SPEL_HUNGER_4),
        vmad_prop_obj("AspectToggleSpell", FID_SPEL_TOGGLE),
        vmad_prop_obj("WitchArmorsList", FID_FLST_ARMORS),
        vmad_prop_obj("WitchSpellsList", FID_FLST_SPELLS),
        vmad_prop_obj("WitchWeaponsList", FID_FLST_WEAPONS),
        vmad_prop_obj("BurstExplosion", M3_EXPL_BURST),
        vmad_prop_obj("VortexShader", M3_EFSH_VORTEX),
        vmad_prop_obj("RewardWitchOutfit", M2_ARMOR_WITCH),
        vmad_prop_obj("RewardShearlingOutfit", M2_ARMOR_SHEARLING),
        vmad_prop_obj("RewardRoyalOutfit", M2_ARMOR_ROYAL),
        vmad_prop_obj("RewardStaff", M3_WEAP_STAFF),
        vmad_prop_obj("SpellStranglehold", M3_SPEL_STRANGLE),
        vmad_prop_obj("SpellUmbralMass", M3_SPEL_UMBRAL),
        vmad_prop_obj("SpellPrismaticBeam", M3_SPEL_PRISMATIC),
        vmad_prop_obj("Book1Grimoire", FID_BOOK_GRIMOIRE),
        vmad_prop_obj("Book2Ledger", FID_BOOK_LEDGER),
        vmad_prop_obj("Book3Chronicle", FID_BOOK_CHRONICLE),
    ]
    alias_props = [
        vmad_prop_obj("MainQuest", FID_QUST_MAIN),
        vmad_prop_obj("AcaQ_IsWitchForm", FID_GLOB_ISWITCH),
        vmad_prop_obj("WitchArmorsList", FID_FLST_ARMORS),
        vmad_prop_obj("WitchSpellsList", FID_FLST_SPELLS),
        vmad_prop_obj("WitchWeaponsList", FID_FLST_WEAPONS),
    ]
    qust_vmad = vmad_quest(
        "AcaQ_QuestScript",
        q_props,
        [(0, FID_QUST_MAIN, "AcaQ_PlayerAliasScript", alias_props)],
    )

    def stage(idx: int, flags: int, qsdt_flags: int, log_text: str | None = None) -> bytes:
        s = sub("INDX", struct.pack("<HBB", idx, flags, 0)) + sub("QSDT", bytes([qsdt_flags]))
        if log_text:
            s += sub("CNAM", cstr(log_text))
        return s

    def objective(idx: int, text: str, target_alias: int) -> bytes:
        return (
            sub("QOBJ", struct.pack("<H", idx))
            + sub("FNAM", struct.pack("<I", 0))
            + sub("NNAM", cstr(text))
            + sub("QSTA", struct.pack("<II", target_alias, 0))
        )

    def alias_ref(aid: int, name: str, ref_fid: int) -> bytes:
        return (
            sub("ALST", struct.pack("<I", aid))
            + sub("ALID", cstr(name))
            + sub("FNAM", struct.pack("<I", 0))
            + sub("ALFR", struct.pack("<I", ref_fid))
            + sub("VTCK", struct.pack("<I", 0))
            + sub("ALED", b"")
        )

    qust_pay = (
        sub("EDID", cstr("AcaQ_IncompleteRitual"))
        + sub("VMAD", qust_vmad)
        + sub("FULL", cstr("The Incomplete Ritual"))
        # StartGameEnabled (0x0001) | RunOnce (0x0100), priority=50, questType=6 (Misc)
        + sub("DNAM", struct.pack("<HBBII", 0x0101, 50, 0, 0, 6))
        + sub("NEXT", b"")
        + stage(0, 0x02, 0x00)
        + stage(10, 0x00, 0x00, "A torn Covenant page beneath Anise's Cabin warns against touching the broken chalk circle in the cellar.")
        + stage(20, 0x00, 0x00, "The incomplete seal bound itself to my blood, transforming me into a Witch. The grimoire points to a Coven Reliquary hidden inside Glenmoril Coven.")
        + stage(30, 0x00, 0x00, "I claimed the Coven's reliquary and awakened its vestments and gravity magic. One final anchor awaits at an altar in the misty marsh beside The Apprentice Stone.")
        + stage(100, 0x00, 0x01, "I sealed the Altar of the Ominous King beneath the marsh fog. The Incomplete Ritual is complete, and the Skull of the Ominous King answers my Aspect.")
        + objective(10, "Investigate the Incomplete Ritual Circle beneath Anise's Cabin", 1)
        + objective(20, "Claim the Coven Reliquary in Glenmoril Coven (in Witch Form)", 2)
        + objective(30, "Seal the Altar of the Ominous King near The Apprentice Stone (in Witch Form)", 3)
        + sub("ANAM", struct.pack("<I", 4))
        + alias_ref(0, "PlayerRef", SKY_PLAYER_REF)
        + alias_ref(1, "Act1CircleRef", FID_REFR_ACT1)
        + alias_ref(2, "Act2ReliquaryRef", FID_REFR_ACT2)
        + alias_ref(3, "Act3AltarRef", FID_REFR_ACT3)
    )
    qust_body = rec("QUST", FID_QUST_MAIN, qust_pay)

    # Interior CELLs (AnisesCabin01 + GlenmorilCoven01)
    def wrap_interior_cell(cell_fid: int, pers_refs: bytes, temp_refs: bytes) -> bytes:
        _, cflg, csubs = sky_recs[cell_fid]
        cell_rec = rec("CELL", cell_fid, b"".join(sub(t, v) for t, v in csubs), flags=cflg)
        children = (
            grup(struct.pack("<I", cell_fid), pers_refs, gtype=8)
            + grup(struct.pack("<I", cell_fid), temp_refs, gtype=9)
        )
        return cell_rec + grup(struct.pack("<I", cell_fid), children, gtype=6)

    anise_block = wrap_interior_cell(
        SKY_CELL_ANISE,
        make_refr(FID_REFR_ACT1, FID_ACTI_ACT1, (1915.0, -630.0, 3982.0), scale=0.25, persistent=True),
        make_refr(FID_REFR_TORNPAGE, FID_BOOK_TORN, (1965.0, -595.0, 3982.5), (0.0, 0.0, 0.6))
        + make_refr(FID_REFR_ACT1_LIGHT, M3_LIGH_PURPLE, (1915.0, -645.0, 4050.0)),
    )
    glenmoril_block = wrap_interior_cell(
        SKY_CELL_GLENMORIL,
        make_refr(FID_REFR_ACT2, FID_ACTI_ACT2, (-7515.0, 7640.0, -1852.0), (0.0, 0.0, 2.35), persistent=True),
        make_refr(FID_REFR_ACT2_CIRC, SKY_STAT_CIRCLE, (-7515.0, 7654.0, -1850.5), scale=0.22)
        + make_refr(FID_REFR_ACT2_LIGHT, M3_LIGH_PURPLE, (-7515.0, 7640.0, -1775.0)),
    )
    # Interior Block/SubBlock grouping (use cell_fid % 10 for Block/SubBlock)
    cell_groups = (
        grup(struct.pack("<I", SKY_CELL_ANISE % 10),
             grup(struct.pack("<I", (SKY_CELL_ANISE // 10) % 10), anise_block, gtype=3), gtype=2)
        + grup(struct.pack("<I", SKY_CELL_GLENMORIL % 10),
               grup(struct.pack("<I", (SKY_CELL_GLENMORIL // 10) % 10), glenmoril_block, gtype=3), gtype=2)
    )

    # Exterior WRLD (Tamriel 0x3C) -> persistent cell 0x0D74 + DoomstoneTundraMarsh01 (-14, 19)
    _, wflg, wsubs = sky_recs[SKY_WRLD_TAMRIEL]
    _, tpflg, tpsubs = sky_recs[SKY_CELL_TAM_PERS]
    _, apflg, apsubs = sky_recs[SKY_CELL_APPR_MARSH]

    tam_pers_cell = (
        rec("CELL", SKY_CELL_TAM_PERS, b"".join(sub(t, v) for t, v in tpsubs), flags=tpflg)
        + grup(
            struct.pack("<I", SKY_CELL_TAM_PERS),
            grup(
                struct.pack("<I", SKY_CELL_TAM_PERS),
                make_refr(FID_REFR_ACT3, FID_ACTI_ACT3, (-56080.0, 79545.0, -13888.0), (0.0, 0.0, 0.8), scale=0.65, persistent=True),
                gtype=8,
            ),
            gtype=6,
        )
    )
    appr_cell = (
        rec("CELL", SKY_CELL_APPR_MARSH, b"".join(sub(t, v) for t, v in apsubs), flags=apflg)
        + grup(
            struct.pack("<I", SKY_CELL_APPR_MARSH),
            grup(
                struct.pack("<I", SKY_CELL_APPR_MARSH),
                make_refr(FID_REFR_ACT3_LIGHT, M3_LIGH_PURPLE, (-56080.0, 79545.0, -13805.0)),
                gtype=9,
            ),
            gtype=6,
        )
    )
    # Grid (-14, 19): block = (19//32, -14//32) = (0, -1), subblock = (19//8, -14//8) = (2, -2)
    wrld_children = (
        tam_pers_cell
        + grup(
            struct.pack("<hh", 0, -1),
            grup(struct.pack("<hh", 2, -2), appr_cell, gtype=5),
            gtype=4,
        )
    )
    wrld_body = (
        rec("WRLD", SKY_WRLD_TAMRIEL, b"".join(sub(t, v) for t, v in wsubs), flags=wflg)
        + grup(struct.pack("<I", SKY_WRLD_TAMRIEL), wrld_children, gtype=1)
    )

    print("[4/4] Assembling TES4 header and top-level GRUPs...")
    top_groups = [
        (b"GLOB", glob_body),
        (b"TXST", txst_body),
        (b"MGEF", mgef_body),
        (b"SPEL", bytes(spel_body)),
        (b"ACTI", acti_body),
        (b"BOOK", book_body),
        (b"HDPT", bytes(hdpt_body)),
        (b"RACE", bytes(race_body)),
        (b"CELL", cell_groups),
        (b"WRLD", wrld_body),
        (b"QUST", qust_body),
        (b"COBJ", bytes(cobj_body)),
        (b"FLST", flst_body),
        (b"CLFM", clfm_body),
        (b"MESG", mesg_body),
    ]
    groups_bytes = b"".join(grup(lbl, body, gtype=0) for lbl, body in top_groups)

    # Count every record + GRUP (excluding TES4) for HEDR.numRecords
    def count_entries(buf: bytes) -> int:
        cnt = 0
        p = 0
        while p < len(buf):
            sig = buf[p:p + 4]
            sz = struct.unpack("<I", buf[p + 4:p + 8])[0]
            if sig == b"GRUP":
                cnt += 1 + count_entries(buf[p + 24:p + sz])
                p += sz
            else:
                cnt += 1
                p += 24 + sz
        return cnt

    total_entries = count_entries(groups_bytes)
    masters_bytes = b"".join(sub("MAST", cstr(m)) + sub("DATA", bytes(8)) for m in MASTERS)
    header = (
        sub("HEDR", struct.pack("<fII", 1.7, total_entries, 0x000900))
        + sub("CNAM", cstr("asbatatasquevoam"))
        + sub("SNAM", cstr("Acalypha - 4. The Incomplete Ritual v0.6.7-husband | Playable Eye 128 (Quirk_Eyes_Red) HDPT flags + clean FULL names, immediate & self-healing vampire eye swap, neutral VampireMorph TRIs, clean humanoid *RaceVampire records, zero-CTD native SkinTone, Hunger + Devour Soul Gem."))
        + masters_bytes
    )
    esp_bytes = rec("TES4", 0, header) + groups_bytes
    return esp_bytes


def _lz4_decompress_block(blk: bytes) -> bytes:
    out = bytearray()
    ip = 0
    cl = len(blk)
    while ip < cl:
        tok = blk[ip]; ip += 1
        lit = tok >> 4
        if lit == 15:
            while True:
                b = blk[ip]; ip += 1
                lit += b
                if b != 255:
                    break
        out.extend(blk[ip:ip + lit]); ip += lit
        if ip >= cl:
            break
        o = blk[ip] | (blk[ip + 1] << 8); ip += 2
        ml = (tok & 0x0F) + 4
        if ml == 19:
            while True:
                b = blk[ip]; ip += 1
                ml += b
                if b != 255:
                    break
        s = len(out) - o
        for _ in range(ml):
            out.append(out[s])
            s += 1
    return bytes(out)


def _extract_bsa_files(bsa_path: Path, targets: set[str]) -> dict[str, bytes]:
    bdata = bsa_path.read_bytes()
    magic, ver, off, arch_flags, folder_cnt, file_cnt, tfl, tfn, fflags = struct.unpack_from("<4sIIIIIIII", bdata, 0)
    assert magic == b"BSA\x00" and ver == 105, f"Unexpected BSA {magic!r} v{ver}"
    pos = off
    folders = []
    for _ in range(folder_cnt):
        _, fcnt, _, foff = struct.unpack_from("<QIIQ", bdata, pos)
        pos += 24
        folders.append((fcnt, foff))
    all_files = []
    for fcnt, foff in folders:
        fp = foff - tfn
        flen = bdata[fp]; fp += 1
        fname = bdata[fp:fp + flen - 1].decode("latin1")
        fp += flen
        for _ in range(fcnt):
            _, fsize, doff = struct.unpack_from("<QII", bdata, fp)
            fp += 16
            all_files.append((fname, fsize, doff))
    fnames_raw = bdata[fp:fp + tfn].split(b"\0")
    out_map: dict[str, bytes] = {}
    for idx, (folder, fsize, doff) in enumerate(all_files):
        name = fnames_raw[idx].decode("latin1") if idx < len(fnames_raw) else ""
        full = (folder + "\\" + name).lower()
        if full not in targets:
            continue
        comp = bool(arch_flags & 0x4)
        if fsize & (1 << 30):
            comp = not comp
        raw = bdata[doff:doff + (fsize & 0x3FFFFFFF)]
        if arch_flags & 0x100:
            raw = raw[1 + raw[0]:]
        if comp:
            if raw[4:8] == b"\x04\x22\x4d\x18":
                p = 8
                flg = raw[p]; p += 2
                if flg & 0x08:
                    p += 8
                p += 1
                out = bytearray()
                while p < len(raw):
                    bsz = struct.unpack_from("<I", raw, p)[0]; p += 4
                    if bsz == 0:
                        break
                    is_uncomp = bool(bsz & 0x80000000)
                    bsz &= 0x7FFFFFFF
                    blk = raw[p:p + bsz]; p += bsz
                    if flg & 0x10:
                        p += 4
                    out.extend(blk if is_uncomp else _lz4_decompress_block(blk))
                raw = bytes(out)
            else:
                raw = zlib.decompress(raw[4:])
        out_map[full] = raw
    return out_map


def _zero_vampire_morph_tri(raw: bytes, label: str) -> bytes:
    assert raw[:8] == b"FRTRI003", f"{label}: bad TRI header {raw[:8]!r}"
    buf = bytearray(raw)
    v_cnt, tri_cnt, _, _, _, uv_cnt, _, num_morphs, _, stat_verts = struct.unpack_from("<10I", buf, 8)
    p = 64 + v_cnt * 12 + stat_verts * 12 + uv_cnt * 8 + tri_cnt * 12 + tri_cnt * 12
    found = 0
    for _ in range(num_morphs):
        mlen = struct.unpack_from("<I", buf, p)[0]; p += 4
        mname = bytes(buf[p:p + mlen]).rstrip(b"\0").decode("latin1")
        p += mlen
        scale_off = p; p += 4
        deltas_off = p; p += v_cnt * 6
        if mname == "VampireMorph":
            struct.pack_into("<f", buf, scale_off, 0.0)
            buf[deltas_off:deltas_off + v_cnt * 6] = bytes(v_cnt * 6)
            found += 1
    assert found == 1, f"{label}: expected 1 VampireMorph, found {found}"
    assert len(buf) == len(raw), f"{label}: size changed {len(raw)} -> {len(buf)}"
    return bytes(buf)


def build_neutral_vampire_tris() -> None:
    targets = {
        r"meshes\actors\character\character assets\femaleheadchargen.tri",
        r"meshes\actors\character\character assets\maleheadcustomizations.tri",
    }
    extracted = _extract_bsa_files(SKYRIM_MESHES0_BSA, targets)
    assert set(extracted.keys()) == targets, f"Missing TRI assets in BSA: {targets - set(extracted.keys())}"
    for rel in sorted(targets):
        patched = _zero_vampire_morph_tri(extracted[rel], rel)
        out_path = ROOT / "data" / rel
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_bytes(patched)
        print(f"[OK] Neutralized VampireMorph: {out_path} ({len(patched):,} B)")


if __name__ == "__main__":
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    esp = build_esp()
    OUTPUT.write_bytes(esp)
    print(f"[OK] Built {OUTPUT} ({len(esp):,} B)")
    build_neutral_vampire_tris()
