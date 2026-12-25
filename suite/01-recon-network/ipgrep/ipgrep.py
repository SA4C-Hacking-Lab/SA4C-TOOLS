#!/usr/bin/env python3
"""ipgrep - extract and classify IPv4/IPv6 addresses (with ports/CIDR) from files, dirs and APKs."""
import ipaddress
import json
import os
import re
import sys
from collections import Counter

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from common import Parser, die
from textscan import defang_host, iter_sources, segments

OCT = r"(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)"
V4_RE = re.compile(r"(?<![\w.])(%s(?:\.%s){3})(?::(\d{1,5}))?(?:/(\d{1,2}))?(?![\w]|\.\d)" % (OCT, OCT))
V6_RE = re.compile(r"(?<![\w:])([0-9A-Fa-f:]{3,39})(?![\w:])")


DOC_NETS = [ipaddress.ip_network(n) for n in ("192.0.2.0/24", "198.51.100.0/24", "203.0.113.0/24", "2001:db8::/32")]


def classify(ip):
    if any(ip.version == n.version and ip in n for n in DOC_NETS):
        return "documentation"
    if ip.is_loopback:
        return "loopback"
    if ip.is_unspecified:
        return "unspecified"
    if ip.is_multicast:
        return "multicast"
    if ip.is_link_local:
        return "link-local"
    if ip.is_private:
        return "private"
    if ip.is_reserved:
        return "reserved"
    return "public" if ip.is_global else "other"


def main():
    p = Parser("ipgrep", "Extract IPv4/IPv6 addresses (ports, CIDR) from binaries, text, dirs and APKs; classify them.", [
        "ipgrep libnative.so --public -u            # unique public IPs",
        "ipgrep app.apk -z --public -p              # inside APK, show ip:port",
        "ipgrep dump.bin -4 --no-reserved -c        # count, skipping 0.0.0.0/127.x/etc.",
        "ipgrep capture.txt -6 -u",
        "ipgrep ./out -r --cidr -u                  # networks like 10.0.0.0/8",
        "ipgrep sample.bin --public --defang -u     # safe-to-share output",
        "ipgrep sample.bin -o -C 20 --public        # offsets + 20 chars of context",
    ])
    p.add_argument("paths", nargs="+", help="files, directories (-r), '-' for stdin, APK/ZIP (-z)")
    p.add_argument("-4", "--ipv4", action="store_true", help="IPv4 only")
    p.add_argument("-6", "--ipv6", action="store_true", help="IPv6 only")
    p.add_argument("--public", action="store_true", help="only globally routable addresses")
    p.add_argument("--private", action="store_true", help="only private (RFC1918/ULA) addresses")
    p.add_argument("--no-reserved", action="store_true",
                   help="drop loopback, unspecified, multicast, link-local, reserved and documentation (TEST-NET, 2001:db8::/32) addresses")
    p.add_argument("-p", "--ports", action="store_true", help="show ip:port when a port is attached")
    p.add_argument("--with-port", action="store_true", help="keep only matches that have a port")
    p.add_argument("--cidr", action="store_true", help="keep only matches written as a.b.c.d/nn")
    p.add_argument("-e", "--encoding", choices=["ascii", "utf16", "both"], default="both",
                   help="string encodings to scan (default both)")
    p.add_argument("-z", "--zip", action="store_true", help="look inside ZIP/APK/JAR members")
    p.add_argument("-r", "--recursive", action="store_true", help="recurse into directories")
    p.add_argument("-u", "--unique", action="store_true", help="remove duplicates")
    p.add_argument("-o", "--offsets", action="store_true", help="show file offsets")
    p.add_argument("-s", "--source", action="store_true", help="show source file / zip member")
    p.add_argument("-C", "--context", type=int, default=0, metavar="N", help="show N characters of surrounding text")
    p.add_argument("-c", "--count", action="store_true", help="summary: occurrences per address")
    p.add_argument("--defang", action="store_true", help="defang output (1[.]2[.]3[.]4)")
    p.add_argument("--max-mb", type=int, default=256, help="skip files larger than this (default 256)")
    p.add_argument("--json", action="store_true", help="JSON output")
    a = p.parse_args()

    want4 = a.ipv4 or not a.ipv6
    want6 = a.ipv6 or not a.ipv4
    results, seen = [], set()

    def accept(addr, cat, port, cidr):
        if a.public and cat != "public":
            return False
        if a.private and cat != "private":
            return False
        if a.no_reserved and cat in ("loopback", "unspecified", "multicast", "link-local", "reserved", "documentation"):
            return False
        if a.with_port and not port:
            return False
        if a.cidr and not cidr:
            return False
        return True

    for label, data in iter_sources(a.paths, a.recursive, a.zip, a.max_mb << 20):
        for off0, width, text in segments(data, a.encoding):
            cands = []
            if want4:
                for m in V4_RE.finditer(text):
                    port = m.group(2) if m.group(2) and int(m.group(2)) <= 65535 else None
                    cidr = m.group(3) if m.group(3) and int(m.group(3)) <= 32 else None
                    cands.append((m.start(), m.end(), m.group(1), port, cidr, 4))
            if want6:
                for m in V6_RE.finditer(text):
                    s = m.group(1)
                    if s.count(":") < 2 or s == "::" or not re.search(r"[0-9A-Fa-f]", s):
                        continue
                    cands.append((m.start(), m.end(), s, None, None, 6))
            for st, en, s, port, cidr, ver in cands:
                try:
                    ip = ipaddress.ip_address(s)
                except ValueError:
                    continue
                cat = classify(ip)
                if not accept(ip, cat, port, cidr):
                    continue
                shown = str(ip) + ("/" + cidr if cidr else "")
                if a.ports and port:
                    shown = ("[%s]:%s" % (ip, port)) if ver == 6 else "%s:%s" % (shown, port)
                key = shown
                if a.unique and key in seen:
                    continue
                seen.add(key)
                r = {"address": str(ip), "version": ver, "class": cat, "port": port, "cidr": cidr,
                     "offset": off0 + width * st, "source": label, "text": shown}
                if a.context:
                    r["context"] = text[max(0, st - a.context):en + a.context]
                results.append(r)

    if a.count:
        c = Counter((r["text"], r["class"]) for r in results)
        if a.json:
            print(json.dumps([{"address": k, "class": cl, "count": n} for (k, cl), n in c.most_common()], indent=2))
        else:
            for (k, cl), n in c.most_common():
                print("%6d  %-11s %s" % (n, cl, defang_host(k) if a.defang else k))
        return
    if a.json:
        print(json.dumps(results, indent=2))
        return
    for r in results:
        line = ""
        if a.offsets:
            line += "0x%08x  " % r["offset"]
        line += "%-40s [%s]" % (defang_host(r["text"]) if a.defang else r["text"], r["class"])
        if a.source or a.zip or a.recursive:
            line += "  <%s>" % r["source"]
        if a.context:
            line += "   ..." + re.sub(r"\s+", " ", r["context"]) + "..."
        print(line)
    print("%d result(s)" % len(results), file=sys.stderr)


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        pass
