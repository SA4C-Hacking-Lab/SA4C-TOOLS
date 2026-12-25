"""Shared minimal ELF parser (stdlib only): segments, sections, dynamic table, symbols.

Works on 32/64-bit, little/big endian, and still finds dynamic symbols when the
section header table was stripped (common for Android native libraries).
"""
import struct

STT = {0: "NOTYPE", 1: "OBJECT", 2: "FUNC", 3: "SECTION", 4: "FILE", 5: "COMMON", 6: "TLS", 10: "IFUNC"}
STB = {0: "LOCAL", 1: "GLOBAL", 2: "WEAK", 10: "UNIQUE"}
SHT = {0: "NULL", 1: "PROGBITS", 2: "SYMTAB", 3: "STRTAB", 4: "RELA", 5: "HASH", 6: "DYNAMIC",
       7: "NOTE", 8: "NOBITS", 9: "REL", 11: "DYNSYM", 14: "INIT_ARRAY", 15: "FINI_ARRAY"}


class ELFError(ValueError):
    pass


def cstr(buf, off):
    if off < 0 or off >= len(buf):
        return ""
    e = buf.find(b"\0", off)
    return buf[off:e if e != -1 else len(buf)].decode("utf-8", "replace")


class ELF:
    def __init__(self, data):
        if data[:4] != b"\x7fELF" or len(data) < 52:
            raise ELFError("not an ELF file")
        if data[4] not in (1, 2) or data[5] not in (1, 2):
            raise ELFError("invalid ELF class/endianness")
        self.data = data
        self.is64 = data[4] == 2
        self.en = "<" if data[5] == 1 else ">"
        try:
            if self.is64:
                h = struct.unpack_from(self.en + "HHIQQQIHHHHHH", data, 16)
            else:
                h = struct.unpack_from(self.en + "HHIIIIIHHHHHH", data, 16)
        except struct.error:
            raise ELFError("truncated ELF header")
        (self.type, self.machine, _v, self.entry, self.phoff, self.shoff, _f, _eh,
         self.phentsize, self.phnum, self.shentsize, self.shnum, self.shstrndx) = h
        self.segments = self._parse_segments()
        self.sections = self._parse_sections()

    # ---- parsing
    def _parse_segments(self):
        segs = []
        if not self.phnum or self.phentsize < (56 if self.is64 else 32):
            return segs
        for i in range(min(self.phnum, 512)):
            o = self.phoff + i * self.phentsize
            try:
                if self.is64:
                    t, fl, off, va, _pa, fsz, msz, al = struct.unpack_from(self.en + "IIQQQQQQ", self.data, o)
                else:
                    t, off, va, _pa, fsz, msz, fl, al = struct.unpack_from(self.en + "IIIIIIII", self.data, o)
            except struct.error:
                break
            segs.append({"type": t, "flags": fl, "offset": off, "vaddr": va,
                         "filesz": fsz, "memsz": msz, "align": al})
        return segs

    def _parse_sections(self):
        secs = []
        if not self.shoff or not self.shnum or self.shentsize < (64 if self.is64 else 40):
            return secs
        for i in range(min(self.shnum, 4096)):
            o = self.shoff + i * self.shentsize
            try:
                if self.is64:
                    t = struct.unpack_from(self.en + "IIQQQQIIQQ", self.data, o)
                else:
                    t = struct.unpack_from(self.en + "IIIIIIIIII", self.data, o)
            except struct.error:
                break
            nm, typ, fl, addr, off, sz, link, info, _al, es = t
            secs.append({"index": i, "name_off": nm, "type": typ, "flags": fl, "addr": addr,
                         "offset": off, "size": sz, "link": link, "info": info, "entsize": es, "name": ""})
        if self.shstrndx < len(secs):
            ss = secs[self.shstrndx]
            tab = self.data[ss["offset"]:ss["offset"] + ss["size"]]
            for s in secs:
                s["name"] = cstr(tab, s["name_off"])
        return secs

    # ---- helpers
    def v2o(self, va):
        for s in self.segments:
            if s["type"] == 1 and s["vaddr"] <= va < s["vaddr"] + s["filesz"]:
                return va - s["vaddr"] + s["offset"]
        return None

    def section_at(self, off):
        for s in self.sections:
            if s["type"] != 8 and s["size"] and s["offset"] <= off < s["offset"] + s["size"]:
                return s
        return None

    def section_by_name(self, name):
        return [s for s in self.sections if s["name"] == name]

    def sym_section(self, shndx):
        if shndx == 0:
            return "UND"
        if shndx == 0xfff1:
            return "ABS"
        if shndx == 0xfff2:
            return "COMMON"
        if shndx < len(self.sections):
            return self.sections[shndx]["name"]
        return str(shndx)

    def dynamic(self):
        """tag -> first value (works from PT_DYNAMIC, so no section headers needed)."""
        out = {}
        esz = 16 if self.is64 else 8
        fmt = self.en + ("qQ" if self.is64 else "iI")
        for s in self.segments:
            if s["type"] == 2:
                for o in range(s["offset"], s["offset"] + s["filesz"], esz):
                    try:
                        tag, val = struct.unpack_from(fmt, self.data, o)
                    except struct.error:
                        break
                    if tag == 0:
                        break
                    out.setdefault(tag, val)
        return out

    # ---- symbols
    def _read_syms(self, off, n, strdata, scope):
        res, esz = [], 24 if self.is64 else 16
        for i in range(1, n):
            o = off + i * esz
            try:
                if self.is64:
                    nm, info, other, shndx, val, size = struct.unpack_from(self.en + "IBBHQQ", self.data, o)
                else:
                    nm, val, size, info, other, shndx = struct.unpack_from(self.en + "IIIBBH", self.data, o)
            except struct.error:
                break
            res.append({"name": cstr(strdata, nm), "value": val, "size": size,
                        "type": STT.get(info & 15, str(info & 15)), "bind": STB.get(info >> 4, str(info >> 4)),
                        "vis": other & 3, "shndx": shndx, "scope": scope})
        return res

    def _gnu_hash_count(self, o):
        try:
            nb, symoff, bloom, _sh = struct.unpack_from(self.en + "IIII", self.data, o)
            bo = o + 16 + bloom * (8 if self.is64 else 4)
            buckets = struct.unpack_from(self.en + "%dI" % nb, self.data, bo)
            co = bo + nb * 4
            mx = max(buckets) if buckets else 0
            if mx < symoff:
                return symoff
            i = mx
            for _ in range(1 << 20):
                h = struct.unpack_from(self.en + "I", self.data, co + (i - symoff) * 4)[0]
                i += 1
                if h & 1:
                    return i
        except struct.error:
            pass
        return 0

    def _dyn_fallback(self):
        d = self.dynamic()
        if 6 not in d or 5 not in d:
            return []
        so, sto = self.v2o(d[6]), self.v2o(d[5])
        if so is None or sto is None:
            return []
        n = 0
        try:
            if 4 in d and self.v2o(d[4]) is not None:
                n = struct.unpack_from(self.en + "II", self.data, self.v2o(d[4]))[1]
            elif 0x6ffffef5 in d and self.v2o(d[0x6ffffef5]) is not None:
                n = self._gnu_hash_count(self.v2o(d[0x6ffffef5]))
        except struct.error:
            n = 0
        if not n or n > 1000000:
            return []
        strsz = d.get(10)
        strdata = self.data[sto:sto + strsz] if strsz else self.data[sto:]
        return self._read_syms(so, n, strdata, "dyn")

    def symbols(self):
        out, got_dyn = [], False
        esz = 24 if self.is64 else 16
        for sec in self.sections:
            if sec["type"] in (2, 11) and sec["size"] and sec["link"] < len(self.sections):
                st = self.sections[sec["link"]]
                strdata = self.data[st["offset"]:st["offset"] + st["size"]]
                scope = "static" if sec["type"] == 2 else "dyn"
                got_dyn = got_dyn or sec["type"] == 11
                out.extend(self._read_syms(sec["offset"], sec["size"] // esz, strdata, scope))
        if not got_dyn:
            out.extend(self._dyn_fallback())
        return out
