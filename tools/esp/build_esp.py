#!/usr/bin/env python3
"""Generate a Skyrim SE plugin (ESP/ESL), its SEQ file and STRINGS files from a JSON spec - no Creation Kit.

Supported records: GLOB, FACT, BOOK, QUST (start-game-enabled dialogue quest), DLBR (top-level branch),
DIAL (custom topic, hello / goodbye / idle; topics can share a branch via branchRef), INFO (responses with CTDA
conditions, chained through PNAM; flags; linkTo -> TCLT, e.g. with invisibleContinue for a two-part reply).
Conditions: GetInFaction, GetFactionRank, GetGlobalValue, GetRandomPercent; compare to a value or to a global. Layout verified field by field against
Creation Kit 1.6.1378.1 output. Extend with new record types using the specimen method
(see references/esp-generation.md).

    python build_esp.py plugin.json --out build/main --l10n-out build/l10n --forms build/esp_forms.json

Outputs:
    <out>/<Plugin>.esp, <out>/SEQ/<Plugin>.seq,
    <out>/Strings/<Plugin>_<language>.{STRINGS,DLSTRINGS,ILSTRINGS} for all 9 languages (English text),
    <l10n-out>/<code>/Strings/<Plugin>_<language>.* for every extra language present in the texts (e.g. zh -> chinese),
    forms map {EditorID: "0x000800"} for runtime lookups.
"""
import argparse, json, os, struct, sys

FORM_VERSION = 44
VC = 0x357D
HEDR_VERSION = 1.71
LANGUAGES = ["english", "chinese", "french", "german", "italian", "japanese", "polish", "russian", "spanish"]
LANG_CODES = {"en": "english", "zh": "chinese", "fr": "french", "de": "german", "it": "italian", "ja": "japanese",
              "pl": "polish", "ru": "russian", "es": "spanish"}
# Condition function indices verified against CK output (specimens: CK test plugin, Skyrim.esm INFO conditions).
# Add others only after checking a specimen (scripts/esp_dump.py --raw, uint16 at CTDA offset 8).
FUNCS = {"GetActorValue": 14, "GetInFaction": 71, "GetIsID": 72, "GetFactionRank": 73, "GetGlobalValue": 74,
         "GetRandomPercent": 77,
         "GetPlayerTeammate": 453,   # 453 verified in My Home Is Your Home.esp (SE CK)
         "HasKeyword": 560}          # 560 verified in Skyrim.esm: all 625 INFO conditions on ActorTypeNPC (0x013794) and all 6 on ActorTypeAnimal (0x013798) use it
INFO_FLAGS = {"goodbye": 0x1, "random": 0x2, "sayOnce": 0x4, "randomEnd": 0x20, "invisibleContinue": 0x40}
# DIAL DATA: flags(1) category(1) subtype(2). Values written by the SE Creation Kit (vanilla records use older codes).
TOPIC_KINDS = {"custom": (0, 0, b"CUST"), "hello": (7, 0x4F, b"HELO"), "goodbye": (7, 0x4E, b"GBYE"),
               "idle": (7, 0x5E, b"IDLE")}
GLOBAL_TYPES = {"short": b"s", "long": b"l", "float": b"f"}
AV_WAITING_FOR_PLAYER = 95  # GetActorValue param, CK actor value enum
# Book models copied from Skyrim.esm: (MODL, INAM = STAT inventory art in Skyrim.esm, MODT texture hashes).
BOOK_MODELS = {
    "basicBook07": ("Clutter\\Books\\BasicBook07.nif", 0x00015417,
                    "020000000400000000000000a51e621e64647300b5139f09696656be64647300b5139f09cd6472c964647300b5139f09f4c8a2a364647300b5139f09"),
    "note02": ("Clutter\\Books\\Note02.nif", 0x0001541B,
               "020000000200000000000000c5d74c9464647300b5139f09ad43553b64647300b5139f09"),
}
OPS = {"==": 0, "!=": 1, ">": 2, ">=": 3, "<": 4, "<=": 5}


def build_achr(spec, p):
    """Build an ACHR placed reference into an existing cell.

    Layout verified against FDE Jordis.esp HirelingJenassaREF (a working
    placed follower) and Skyrim.esm T03MauriceREF:
    EDID + NAME(npc formid) + XLCN(location) + XLRL(location ref) + DATA(pos3f+rot3f).
    XLRL is REQUIRED: it is the cell's own LCTN and without it the engine may
    not resolve the placed reference's location context.
    NPC references use spec.fid() (master-index form, e.g. 0x07000803), the
    same convention every other internal reference in this ESL plugin uses.
    """
    body = sub("EDID", zstr(p["edid"]))
    body += sub("NAME", struct.pack("<I", spec.fid(p["npc"])))
    body += sub("XLCN", struct.pack("<I", int(p["locationFormId"], 16)))
    body += sub("XLRL", struct.pack("<I", int(p["locationRefFormId"], 16)))
    body += sub("DATA", struct.pack("<6f", *p["position"], *p["rotation"]))
    return record("ACHR", spec.fid(p["edid"]), body)


def extract_cell_override(esm_path, cell_form_id, full_subrecord=b""):
    """Copy a vanilla CELL record's decompressed subrecords verbatim for an
    override. Verified against FDE Jordis.esp, whose CELL override is exactly
    the base-game CELL's EDID/FULL/DATA/XCLL/LTMP/XCLW/XLCN/XCMO/XCCM/XCIM/XOWN/XCAS.

    The FULL field is a localized string index into the record's own plugin.
    Copying the base game's index (e.g. 0xA190) into our localized plugin makes
    the engine look it up in OUR STRINGS (missing) -> blank location name. So we
    DROP the source FULL and optionally insert our own FULL subrecord whose
    index points at this plugin's STRINGS table.
    Returns raw subrecord bytes (uncompressed); caller recompresses into a record.
    """
    import zlib
    data = open(esm_path, "rb").read()
    needle = struct.pack("<I", cell_form_id)
    # Find the CELL record whose formID matches. Scan CELL signatures.
    import re
    for m in re.finditer(b"CELL", data):
        q = m.start()
        if q + 24 > len(data):
            break
        size = struct.unpack_from("<I", data, q + 4)[0]
        flags = struct.unpack_from("<I", data, q + 8)[0]
        fid = struct.unpack_from("<I", data, q + 12)[0] & 0x00FFFFFF
        if fid != (cell_form_id & 0x00FFFFFF) or not (0 < size < 100000):
            continue
        if flags & 0x40000:
            d = zlib.decompressobj()
            try:
                body = d.decompress(data[q + 28:q + 28 + size])
            except zlib.error:
                continue
        else:
            body = data[q + 24:q + 24 + size]
        # Strip to the field set CK emits in an override (drop XWEM/XCWT/etc.
        # that are inherited anyway and that FDE's specimen omits).
        # Drop the source FULL (its index belongs to Skyrim.esm's STRINGS) and
        # insert our own FULL pointing at this plugin's STRINGS table.
        keep = {b"EDID", b"DATA", b"XCLL", b"LTMP", b"XCLW",
                b"XLCN", b"XCMO", b"XCCM", b"XCIM", b"XOWN", b"XCAS"}
        out = b""
        i = 0
        inserted_full = False
        while i + 6 <= len(body):
            tag = body[i:i + 4]
            sz = struct.unpack_from("<H", body, i + 4)[0]
            if not all(32 <= c < 127 for c in tag):
                break
            if tag == b"FULL" and full_subrecord:
                out += full_subrecord   # same position as the source FULL
                inserted_full = True
            elif tag in keep:
                out += body[i:i + 6 + sz]
            i += 6 + sz
        if full_subrecord and not inserted_full:
            # FULL normally sits right after EDID; fall back to prepending it.
            out = out[:6 + struct.unpack_from("<H", out, 4)[0]] + full_subrecord + out[6 + struct.unpack_from("<H", out, 4)[0]:]
        return out
    die(f"CELL 0x{cell_form_id:06X} not found in {esm_path}")


def compressed_cell_record(cell_form_id, raw_subrecords):
    """Wrap raw CELL subrecords in a compressed (flags 0x40000) record, layout
    verified against Skyrim.esm and FDE Jordis.esp CELL override."""
    import zlib
    payload = zlib.compress(raw_subrecords)
    body = struct.pack("<I", len(raw_subrecords)) + payload
    return record("CELL", cell_form_id & 0x00FFFFFF, body, flags=0x40000)


def die(msg):
    sys.exit("build_esp: " + msg)


def zstr(text):
    return text.encode("utf-8") + b"\0"


def wstr(text):
    b = text.encode("utf-8")
    return struct.pack("<H", len(b)) + b


def vmad_prop_object(form_id):
    """Object property value for VMAD objFormat=2 (zero, alias -1, formID)."""
    return struct.pack("<HHI", 0, 0xFFFF, int(form_id, 16) if isinstance(form_id, str) else int(form_id))


def vmad_quest(script_name, properties):
    """VMAD for a QUST primary script with no fragment stage handlers."""
    props = properties or []
    b = struct.pack("<HHH", 5, 2, 1) + wstr(script_name) + b"\x00" + struct.pack("<H", len(props))
    for name, typ, data in props:
        b += wstr(name) + struct.pack("<BB", typ, 1) + data
    return sub("VMAD", b)


def vmad_info_begin(form_id, script_name=None, properties=None):
    """VMAD for an INFO with one Begin fragment (TIF script, Fragment_0)."""
    name = script_name or f"TIF__{form_id:08X}"
    props = properties or []
    b = struct.pack("<HHH", 5, 2, 1) + wstr(name) + b"\x00" + struct.pack("<H", len(props))
    for pname, typ, data in props:
        b += wstr(pname) + struct.pack("<BB", typ, 1) + data
    b += b"\x02" + b"\x01" + wstr(name)          # unknown=2, flags=Begin, fileName
    b += b"\x01" + wstr(name) + wstr("Fragment_0")  # unknown=1, scriptName, fragmentName
    return sub("VMAD", b)


def sub(tag, data):
    if len(data) > 0xFFFF:
        return b"XXXX" + struct.pack("<HI", 4, len(data)) + tag.encode() + struct.pack("<H", 0) + data
    return tag.encode("ascii") + struct.pack("<H", len(data)) + data


def record(tag, form_id, body, flags=0):
    return tag.encode("ascii") + struct.pack("<IIIIHH", len(body), flags, form_id, VC, FORM_VERSION, 0) + body


class Counter:
    groups = 0
    records = 0


def group(label, gtype, content):
    Counter.groups += 1
    label = label.encode("ascii") if isinstance(label, str) else struct.pack("<I", label)
    return b"GRUP" + struct.pack("<I4sIII", 24 + len(content), label, gtype, VC, 0) + content


class Strings:
    def __init__(self, lang):
        self.lang, self.next_id = lang, 1
        self.items = {"strings": [], "dlstrings": [], "ilstrings": []}

    def add(self, kind, text):
        if isinstance(text, str):
            text = {"en": text}
        value = text.get(self.lang) or text["en"]
        sid = self.next_id
        self.next_id += 1
        self.items[kind].append((sid, value))
        return sid

    @staticmethod
    def encode(kind, items):
        directory, blob = b"", b""
        for sid, text in items:
            directory += struct.pack("<II", sid, len(blob))
            raw = text.encode("utf-8") + b"\0"
            blob += raw if kind == "strings" else struct.pack("<I", len(raw)) + raw
        return struct.pack("<II", len(items), len(blob)) + directory + blob


class Spec:
    def __init__(self, spec):
        self.spec = spec
        self.masters = [spec["master"]] if isinstance(spec.get("master"), str) else spec.get("masters", ["Skyrim.esm"])
        self.own_index = len(self.masters)
        self.light = spec.get("light", True)
        self.ids = {}
        for coll in ("globals", "voiceTypes", "factions", "books", "quests", "packages",
                     "npcs", "combatStyles", "relationships", "outfits",
                     "colorForms", "placements"):
            for x in spec.get(coll, []):
                self.register(x)
        for t in spec.get("topics", []):
            self.register(t)
            if t.get("kind", "custom") == "custom":
                if "branch" not in t and "branchRef" not in t:
                    die(f"topic {t['edid']}: custom topics need a branch (or branchRef to another topic's branch)")
                if "branch" in t:
                    self.register(t["branch"])
            first = int(t.get("firstInfoId", "0"), 16)
            for i, r in enumerate(t["responses"]):
                if "id" not in r:
                    if not first:
                        die(f"topic {t['edid']}: give responses an 'id' or the topic a 'firstInfoId'")
                    r["id"] = hex(first + i)
                self.register({"edid": f"INFO:{t['edid']}:{r.get('key', i)}", "id": r["id"]})

    def register(self, x):
        value = int(x["id"], 16)
        if self.light and not 0x800 <= value <= 0xFFF:
            die(f"{x['edid']}: {x['id']} outside the ESL range 0x800-0xFFF")
        if value in self.ids.values():
            die(f"{x['edid']}: duplicate form id {x['id']}")
        if x["edid"] in self.ids:
            die(f"duplicate EditorID {x['edid']}")
        self.ids[x["edid"]] = value

    def fid(self, ref):
        """Own EditorID -> full form ID; 'Master.esm|0x123456' -> master-indexed form ID."""
        if "|" in ref:
            plugin, local = ref.split("|")
            names = [m.lower() for m in self.masters]
            if plugin.strip().lower() not in names:
                die(f"{ref}: {plugin} is not a master of this plugin")
            return (names.index(plugin.strip().lower()) << 24) | int(local, 16)
        if ref not in self.ids:
            die(f"unknown EditorID {ref}")
        return (self.own_index << 24) | self.ids[ref]


def ctda(spec, cond):
    func = FUNCS.get(cond["func"])
    if func is None:
        die(f"unsupported condition function {cond['func']}")
    param = spec.fid(cond["form"]) if "form" in cond else int(cond.get("param", 0))
    op = OPS[cond.get("op", "==")]
    run_on = {"subject": 0, "target": 1}.get(cond.get("runOn", "subject"), 0)
    flags = (op << 5) | (1 if cond.get("or") else 0)
    if "valueGlobal" in cond:   # compare against a global variable: flag 0x04, value field holds the GLOB form ID
        flags |= 0x04
        value = struct.pack("<I", spec.fid(cond["valueGlobal"]))
    else:
        value = struct.pack("<f", float(cond.get("value", 1)))
    return sub("CTDA", struct.pack("<B3x4sHHIIIIi", flags, value, func, 0, param, 0, run_on, 0, -1))


def build_sandbox_package(spec, pk):
    """Sandbox package (instance of Skyrim.esm 'Sandbox' 0x01C254) around a reference alias of a quest.
    Byte layout copied from My Home Is Your Home.esp (SE CK); location type 8 = alias reference
    (verified against Skyrim.esm package 0x0174ED)."""
    body = sub("EDID", zstr(pk["edid"]))
    body += sub("PKDT", bytes.fromhex("0000000012000200fffe0000"))
    body += sub("PSDT", bytes.fromhex("ffff00ffff00000000000000"))
    for c in pk.get("conditions", []):
        body += ctda(spec, c)
    # QNAM owner quest: required to resolve an alias location (all 497 alias-location packages in Skyrim.esm have it;
    # without it the package has no location and the actor just stands there)
    body += sub("QNAM", struct.pack("<I", spec.fid(pk["quest"])))
    body += sub("PKCU", struct.pack("<III", 12, 0x0001C254, 10))   # 12 data inputs, template Sandbox, version 10
    body += sub("ANAM", zstr("Location")) + sub("PLDT", struct.pack("<III", 8, pk["aliasId"], pk.get("radius", 1200)))
    # Unlock on arrival, eating, sleeping, conversation, idle markers, sitting, special furniture, wandering,
    # preferred path only, ride horse
    for value in (0, 1, 1, 1, 1, 1, 1, 1, 0, 1):
        body += sub("ANAM", zstr("Bool")) + sub("CNAM", bytes([value]))
    body += sub("ANAM", zstr("Float")) + sub("CNAM", struct.pack("<f", 50.0))   # energy
    for idx in (0x00, 0x0E, 0x01, 0x03, 0x04, 0x05, 0x06, 0x1F, 0x07, 0x19, 0x1B, 0x1D):
        body += sub("UNAM", bytes([idx]))
    body += sub("XNAM", bytes([0x20]))
    for tag in ("POBA", "POEA", "POCA"):
        body += sub(tag, b"") + sub("INAM", struct.pack("<I", 0)) + sub("PDTO", bytes(8))
    return record("PACK", spec.fid(pk["edid"]), body)


def build(raw_spec, lang):
    spec = Spec(raw_spec)
    s = raw_spec
    st = Strings(lang)
    localized = s.get("localized", True)
    Counter.groups = Counter.records = 0

    def text(kind, value):
        if localized:
            return struct.pack("<I", st.add(kind, value))
        value = value if isinstance(value, str) else (value.get(lang) or value["en"])
        return zstr(value)

    out = b""
    globs = b""
    for gv in s.get("globals", []):
        gtype = GLOBAL_TYPES[gv.get("type", "short")]
        body = sub("EDID", zstr(gv["edid"])) + sub("FNAM", gtype) + sub("FLTV", struct.pack("<f", float(gv.get("value", 0))))
        globs += record("GLOB", spec.fid(gv["edid"]), body)
        Counter.records += 1
    if globs:
        out += group("GLOB", 0, globs)
    voices = b""
    for vt in s.get("voiceTypes", []):
        body = sub("EDID", zstr(vt["edid"])) + sub("DNAM", bytes([int(vt.get("flags", 0))]))
        voices += record("VTYP", spec.fid(vt["edid"]), body)
        Counter.records += 1
    if voices:
        out += group("VTYP", 0, voices)
    facts = b""
    for f in s.get("factions", []):
        body = sub("EDID", zstr(f["edid"]))
        if "name" in f:
            body += sub("FULL", text("strings", f["name"]))
        body += sub("DATA", struct.pack("<I", f.get("flags", 0)))
        body += sub("CRVA", bytes([1, 1]) + bytes(18))
        for rank in f.get("ranks", []):
            body += sub("RNAM", struct.pack("<I", rank["rank"]))
            if "male" in rank:
                body += sub("MNAM", text("strings", rank["male"]))
            if "female" in rank:
                body += sub("FNAM", text("strings", rank["female"]))
        body += sub("VENV", bytes(12))
        facts += record("FACT", spec.fid(f["edid"]), body)
        Counter.records += 1
    if facts:
        out += group("FACT", 0, facts)

    books = b""
    for bk in s.get("books", []):
        body = sub("EDID", zstr(bk["edid"])) + sub("OBND", bytes(12))
        body += sub("FULL", text("strings", bk["name"]))
        model = bk.get("model", "basicBook07")
        preset = BOOK_MODELS.get(model)
        if preset is None and "inventoryArt" not in bk:
            die(f"book {bk['edid']}: unknown model '{model}'; use one of {sorted(BOOK_MODELS)} or give model + inventoryArt (+ modt)")
        modl, inam, modt = preset if preset else (model, bk["inventoryArt"], bk.get("modt", ""))
        body += sub("MODL", zstr(modl))
        if modt:
            body += sub("MODT", bytes.fromhex(modt))
        body += sub("DESC", text("dlstrings", bk["text"]))
        keywords = [spec.fid(k) for k in bk.get("keywords", ["Skyrim.esm|0x0937A2"])]   # VendorItemBook
        if keywords:
            body += sub("KSIZ", struct.pack("<I", len(keywords))) + sub("KWDA", b"".join(struct.pack("<I", k) for k in keywords))
        body += sub("DATA", struct.pack("<B3xIIf", 0, 0xFFFFFFFF, int(bk.get("value", 25)), float(bk.get("weight", 1.0))))
        # INAM (inventory art, the high-poly model shown when the book is opened) is required:
        # without it the engine crashes in BookMenu (null pointer) when the book is read.
        body += sub("INAM", struct.pack("<I", spec.fid(inam) if isinstance(inam, str) else inam))
        body += sub("CNAM", struct.pack("<I", 0))
        books += record("BOOK", spec.fid(bk["edid"]), body)
        Counter.records += 1
    if books:
        out += group("BOOK", 0, books)

    # --- v0.1 follower records (specimen-derived layouts, see npc_records.py) ---
    from npc_records import (build_combat_style, build_relationship,
                             build_outfit, build_color_form, build_npc,
                             load_template)

    template = None
    if s.get("npcs"):
        template_path = s.get("npcTemplate")
        if not template_path:
            die("npcs present but no 'npcTemplate' path in spec")
        template = load_template(template_path)

    face = None
    if s.get("appearanceJson"):
        with open(s["appearanceJson"], encoding="utf-8") as fh:
            face = json.load(fh)
        if face.get("format") != "RaceMenuAtelier.NPCFace":
            die("appearanceJson is not a RaceMenu Atelier face export")

    styles = b""
    for cs in s.get("combatStyles", []):
        styles += build_combat_style(spec, cs)
        Counter.records += 1
    if styles:
        out += group("CSTY", 0, styles)

    relas = b""
    for r in s.get("relationships", []):
        relas += build_relationship(spec, r)
        Counter.records += 1
    if relas:
        out += group("RELA", 0, relas)

    outfits = b""
    for o in s.get("outfits", []):
        outfits += build_outfit(spec, o)
        Counter.records += 1
    if outfits:
        out += group("OTFT", 0, outfits)

    colors = b""
    for cf in s.get("colorForms", []):
        colors += build_color_form(spec, cf)
        Counter.records += 1
    if colors:
        out += group("CLFM", 0, colors)

    npcs = b""
    for n in s.get("npcs", []):
        npcs += build_npc(spec, n, text, template, face=face)
        Counter.records += 1
    if npcs:
        out += group("NPC_", 0, npcs)

    # Placed references (ACHR) in a full CELL children GRUP chain.
    # Verified against FDE Jordis.esp (a working placed follower): the engine
    # requires the whole nested chain + a CELL override record; a bare
    # type-9 group is silently ignored.
    #   GRUP("CELL",0) -> GRUP(block,2) -> GRUP(subblock,3)
    #     -> GRUP(cell,6) -> CELL override + GRUP(cell,8) -> ACHR
    by_cell = {}
    for p in s.get("placements", []):
        key = int(p["cellFormId"], 16)
        by_cell.setdefault(key, []).append(p)
    for cell_fid, places in by_cell.items():
        cell_meta = next(p for p in places if p["cellFormId"] == f"0x{cell_fid:08X}")
        achrs = b""
        for p in places:
            achrs += build_achr(spec, p)
            Counter.records += 1
        # Give the cell a FULL whose string index belongs to THIS plugin's
        # STRINGS, otherwise a localized plugin shows a blank location name.
        if cell_meta.get("cellName"):
            full_sub = sub("FULL", text("strings", cell_meta["cellName"]))
        else:
            full_sub = b""
        cell_rec = compressed_cell_record(
            cell_fid, extract_cell_override(s["skyrimEsm"], cell_fid, full_sub))
        Counter.records += 1
        inner = cell_rec + group(cell_fid, 8, achrs)
        g6 = group(cell_fid, 6, inner)
        g3 = group(int(cell_meta["subBlock"], 16), 3, g6)
        g2 = group(int(cell_meta["worldBlock"], 16), 2, g3)
        out += group("CELL", 0, g2)

    dials, branches = b"", b""
    for t in s.get("topics", []):
        infos, previous = b"", 0
        generic_seen = False
        for r in t["responses"]:
            if not r.get("conditions"):
                generic_seen = True
            elif generic_seen and t.get("strictOrder", True):
                die(f"topic {t['edid']}: response {r.get('key')} has conditions but follows an unconditioned response; put fallbacks last")
            info_id = (spec.own_index << 24) | int(r["id"], 16)
            info_flags = 0
            for name in r.get("flags", []):
                info_flags |= INFO_FLAGS[name]
            body = sub("ENAM", struct.pack("<I", info_flags))
            if r.get("scriptName"):
                props = []
                for p in r.get("scriptProperties", []):
                    ref = p["form"]
                    value = int(ref, 16) if isinstance(ref, str) and ref.lower().startswith("0x") else spec.fid(ref)
                    props.append((p["name"], 1, vmad_prop_object(value)))
                body += vmad_info_begin(info_id, r["scriptName"], props)
            body += sub("PNAM", struct.pack("<I", previous))   # chain = response order
            previous = info_id
            body += sub("CNAM", b"\0")
            for link in (r.get("linkTo") if isinstance(r.get("linkTo"), list) else ([r["linkTo"]] if "linkTo" in r else [])):
                # TCLT: follow-up topic. Multiple links are how CK presents a set of choices.
                body += sub("TCLT", struct.pack("<I", spec.fid(link)))
            body += sub("TRDT", struct.pack("<II4sB3sIB3s", 0, 50, bytes(4), 1, bytes(3), 0, 1, bytes(3)))
            body += sub("NAM1", text("ilstrings", r["text"]))
            body += sub("NAM2", b"\0") + sub("NAM3", b"\0")
            for c in r.get("conditions", []):
                body += ctda(spec, c)
            if r.get("rnam"):
                body += sub("RNAM", text("strings", r["rnam"]))
            if r.get("twat"):
                body += sub("TWAT", struct.pack("<I", spec.fid(r["twat"])))
            infos += record("INFO", info_id, body)
            Counter.records += 1
        kind = t.get("kind", "custom")
        category, subtype, snam = TOPIC_KINDS[kind]
        tid, qid = spec.fid(t["edid"]), spec.fid(t["quest"])
        body = sub("EDID", zstr(t["edid"]))
        if kind == "custom" and t.get("prompt"):
            body += sub("FULL", text("strings", t["prompt"]))
        body += sub("PNAM", struct.pack("<f", float(t.get("priority", 50))))
        if kind == "custom":
            body += sub("BNAM", struct.pack("<I", spec.fid(t["branch"]["edid"] if "branch" in t else t["branchRef"])))
        body += sub("QNAM", struct.pack("<I", qid))
        body += sub("DATA", struct.pack("<BBH", 0, category, subtype)) + sub("SNAM", snam)
        body += sub("TIFC", struct.pack("<I", len(t["responses"])))
        dials += record("DIAL", tid, body) + group(tid, 7, infos)
        Counter.records += 1
        if kind == "custom" and t.get("branch"):
            bid = spec.fid(t["branch"]["edid"])
            bbody = sub("EDID", zstr(t["branch"]["edid"])) + sub("QNAM", struct.pack("<I", qid))
            bbody += sub("TNAM", struct.pack("<I", 0))
            bbody += sub("DNAM", struct.pack("<I", t["branch"].get("flags", 1)))
            bbody += sub("SNAM", struct.pack("<I", tid))
            branches += record("DLBR", bid, bbody)
            Counter.records += 1
    if dials:
        out += group("DIAL", 0, dials)

    packs = b""
    for pk in s.get("packages", []):
        packs += build_sandbox_package(spec, pk)
        Counter.records += 1
    if packs:
        out += group("PACK", 0, packs)

    quests, seq = b"", b""
    for q in s.get("quests", []):
        qid = spec.fid(q["edid"])
        body = sub("EDID", zstr(q["edid"]))
        if "name" in q:
            body += sub("FULL", text("strings", q["name"]))
        if "script" in q:
            props = []
            for p in q.get("scriptProperties", []):
                if p.get("type") == "arrayObject":
                    data = struct.pack("<I", len(p["values"])) + b"".join(vmad_prop_object(v) for v in p["values"])
                    props.append((p["name"], 11, data))
                else:
                    props.append((p["name"], 1, vmad_prop_object(p["form"])))
            body += vmad_quest(q["script"], props)
        flags = q.get("flags", 0x0101 if q.get("startGameEnabled", True) else 0x0100)
        body += sub("DNAM", struct.pack("<HBB4sI", flags, q.get("priority", 50), q.get("dnamByte", 0x81), bytes(4), 0))
        aliases = q.get("aliases", [])
        body += sub("NEXT", b"") + sub("ANAM", struct.pack("<I", (max(a["id"] for a in aliases) + 1) if aliases else 0))
        for a in aliases:   # reference aliases, layout from My Home Is Your Home.esp
            body += sub("ALST", struct.pack("<I", a["id"])) + sub("ALID", zstr(a["name"]))
            body += sub("FNAM", struct.pack("<I", a.get("flags", 0x4102)))
            for p in a.get("packages", []):
                body += sub("ALPC", struct.pack("<I", spec.fid(p)))
            body += sub("VTCK", struct.pack("<I", 0)) + sub("ALED", b"")
        quests += record("QUST", qid, body)
        Counter.records += 1
        if q.get("startGameEnabled", True) and any(t["quest"] == q["edid"] for t in s.get("topics", [])):
            seq += struct.pack("<I", qid)
    if quests:
        out += group("QUST", 0, quests)
    if branches:
        out += group("DLBR", 0, branches)

    flags = (0x80 if localized else 0) | (0x200 if spec.light else 0)
    next_object = max(spec.ids.values()) + 1
    header = sub("HEDR", struct.pack("<fII", HEDR_VERSION, Counter.records + Counter.groups, next_object))
    header += sub("CNAM", zstr(s.get("author", "DEFAULT")))
    for m in spec.masters:
        header += sub("MAST", zstr(m)) + sub("DATA", struct.pack("<Q", 0))
    header += sub("INTV", struct.pack("<I", 1))
    tes4 = b"TES4" + struct.pack("<IIIIHH", len(header), flags, 0, 0, FORM_VERSION, 0) + header
    strings = {k: Strings.encode(k, v) for k, v in st.items.items()}
    forms = {k: f"0x{v:06X}" for k, v in spec.ids.items()}
    return tes4 + out, strings, seq, forms


def text_languages(node, found):
    if isinstance(node, dict):
        if "en" in node and all(isinstance(v, str) for v in node.values()):
            found.update(node.keys())
        for v in node.values():
            text_languages(v, found)
    elif isinstance(node, list):
        for v in node:
            text_languages(v, found)
    return found


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("--dialogue", help="dialogue/v0.2/lines.json")
    ap.add_argument("--config", help="dialogue/v0.2/config.json")
    ap.add_argument("--out", required=True)
    ap.add_argument("--l10n-out", help="folder for translation mods (one subfolder per language code)")
    ap.add_argument("--forms", help="write EditorID -> local FormID map (JSON)")
    a = ap.parse_args()
    raw = json.load(open(a.spec, encoding="utf-8"))
    if a.dialogue and a.config:
        import build_dialogue
        cfg, lines = build_dialogue.load_pair(a.config, a.dialogue)
        raw = build_dialogue.merge_spec(raw, cfg, lines)
    elif a.dialogue or a.config:
        die("--dialogue and --config must be supplied together")
    name = os.path.splitext(raw["plugin"])[0]
    # Resolve the NPC specimen template relative to the spec file (both live in esp/src/).
    spec_dir = os.path.dirname(os.path.abspath(a.spec))
    if raw.get("npcs") and raw.get("npcTemplate"):
        p = raw["npcTemplate"]
        if not os.path.isabs(p):
            p = os.path.join(spec_dir, p)
        raw["npcTemplate"] = p
    if raw.get("appearanceJson") and not os.path.isabs(raw["appearanceJson"]):
        raw["appearanceJson"] = os.path.join(spec_dir, raw["appearanceJson"])
    esp, strings_en, seq, forms = build(raw, "en")
    os.makedirs(os.path.join(a.out, "Strings"), exist_ok=True)
    open(os.path.join(a.out, raw["plugin"]), "wb").write(esp)
    if seq:
        os.makedirs(os.path.join(a.out, "SEQ"), exist_ok=True)
        open(os.path.join(a.out, "SEQ", name + ".seq"), "wb").write(seq)
    if raw.get("localized", True):
        for lang in LANGUAGES:   # missing language files show LOOKUP FAILED, so ship English under every name
            for kind, data in strings_en.items():
                open(os.path.join(a.out, "Strings", f"{name}_{lang}.{kind.upper()}"), "wb").write(data)
        for code in sorted(text_languages(raw, set()) - {"en"}):
            if not a.l10n_out:
                break
            _, strings, _, _ = build(raw, code)
            folder = os.path.join(a.l10n_out, code, "Strings")
            os.makedirs(folder, exist_ok=True)
            for kind, data in strings.items():
                open(os.path.join(folder, f"{name}_{LANG_CODES[code]}.{kind.upper()}"), "wb").write(data)
    if a.forms:
        json.dump({"plugin": raw["plugin"], "forms": forms}, open(a.forms, "w", encoding="utf-8"), indent=2)
    print(f"{raw['plugin']}: {len(esp)} bytes, {len(forms)} forms, seq={len(seq) // 4} quest(s)")


if __name__ == "__main__":
    main()