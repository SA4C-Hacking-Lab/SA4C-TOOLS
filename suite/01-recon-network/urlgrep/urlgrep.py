#!/usr/bin/env python3
"""urlgrep - extract URLs, emails, domains and system paths from binaries, text, dirs and APKs."""
import json
import os
import re
import sys
from collections import Counter
from urllib.parse import urlsplit

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from common import Parser, die
from textscan import defang_host, iter_sources, segments

SCHEMES = r"(?:https?|ftps?|sftp|wss?|ssh|rtsp|rtmps?|mqtts?|tcp|udp|file|content|intent|market|ldaps?|smb|git)"
URL_RE = re.compile(r"(?i)\b%s://[^\s\"'<>\\\x00-\x1f\x7f`^{}|]{2,}" % SCHEMES)
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]{1,64}@(?:[A-Za-z0-9-]+\.)+[A-Za-z]{2,24}")
DOMAIN_RE = re.compile(r"(?i)\b(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+([a-z]{2,24})\b")
PATH_RE = re.compile(r"(?<![\w/.-])/(?:system|data|sdcard|storage|proc|sys|dev|vendor|mnt|cache|apex|product|odm|etc|tmp|bin|sbin|lib|lib64|usr|var|opt)(?:/[A-Za-z0-9._@+-]+)+")
TLDS = set("""com net org io info biz co me app dev xyz ru cn de uk in bd br fr jp kr us tk top site online cloud
    ai tv cc ly ws to eu nl it es se no fi pl cz ch at be dk gr hu ie il ir pk ph id vn th tr ua za ar mx cl nz au ca
    sg hk tw my club shop store tech pro page link live work space website xyz icu cyou buzz click gdn men loan win
    bid stream download party review trade date racing science""".split())
EXT_TLDS = set("so sh py rs md pl js xml png jpg jpeg gif webp svg txt so dex apk jar zip gz class java kt".split())
PKG_PREFIXES = ("java.", "javax.", "android.", "androidx.", "kotlin.", "kotlinx.", "dalvik.", "libcore.",
                "sun.", "com.android.", "com.google.android.", "org.apache.", "org.json.", "org.w3c.", "org.xml.")
NOISE = {"schemas.android.com", "www.w3.org", "w3.org", "ns.adobe.com", "xmlpull.org", "www.xmlpull.org",
         "apache.org", "www.apache.org", "java.sun.com", "schemas.microsoft.com", "localhost",
         "schemas.openxmlformats.org", "purl.org", "www.opengis.net", "xml.org", "json-schema.org",
         "www.slf4j.org", "example.com", "www.example.com", "developer.android.com"}


def host_of(url):
    try:
        return (urlsplit(url).hostname or "").lower()
    except ValueError:
        return ""


def defang(kind, v):
    if kind == "url":
        scheme, _, rest = v.partition("://")
        host, sl, tail = rest.partition("/")
        s = re.sub(r"(?i)^http", "hxxp", scheme) + "[:]//" + defang_host(host)
        return s + (sl + tail if sl else "")
    if kind == "email":
        return defang_host(v.replace("@", "[@]"))
    if kind == "domain":
        return defang_host(v)
    return v


def main():
    p = Parser("urlgrep", "Extract URLs, emails, domains and Android/Unix paths from files, dirs and APKs.", [
        "urlgrep classes.dex -u                 # unique URLs and emails",
        "urlgrep app.apk -z -u -N               # scan inside the APK, drop XML-namespace noise",
        "urlgrep app.apk -z -t url -c           # count URLs per host",
        "urlgrep lib.so -t url,domain,path -o   # with file offsets",
        "urlgrep ./extracted -r -S http,https --hosts -u",
        "urlgrep sample.bin --defang -u         # safe-to-share output (hxxp[:]//evil[.]com)",
        "urlgrep dump.bin -g 'api|login' -i     # regex filter on results",
    ])
    p.add_argument("paths", nargs="+", help="files, directories (-r), '-' for stdin, APK/ZIP (-z)")
    p.add_argument("-t", "--types", default="url,email", help="comma list: url,email,domain,path (default url,email)")
    p.add_argument("-S", "--scheme", metavar="S[,S]", help="only URLs with these schemes (http,https,content,...)")
    p.add_argument("-e", "--encoding", choices=["ascii", "utf16", "both"], default="both",
                   help="string encodings to scan (default both)")
    p.add_argument("-z", "--zip", action="store_true", help="look inside ZIP/APK/JAR members")
    p.add_argument("-r", "--recursive", action="store_true", help="recurse into directories")
    p.add_argument("-u", "--unique", action="store_true", help="remove duplicates")
    p.add_argument("-o", "--offsets", action="store_true", help="show file offsets")
    p.add_argument("-s", "--source", action="store_true", help="show the source file / zip member")
    p.add_argument("-g", "--grep", metavar="REGEX", help="keep only results matching regex")
    p.add_argument("-i", "--ignore-case", action="store_true", help="case-insensitive --grep")
    p.add_argument("-v", "--invert", action="store_true", help="invert --grep")
    p.add_argument("-N", "--ignore-noise", action="store_true", help="drop XML namespaces, localhost, example hosts")
    p.add_argument("--hosts", action="store_true", help="print only the host part of URLs")
    p.add_argument("-c", "--count", action="store_true", help="summary: count per host/domain/email")
    p.add_argument("--defang", action="store_true", help="defang output (hxxp[:]//example[.]com)")
    p.add_argument("--max-mb", type=int, default=256, help="skip files larger than this (default 256)")
    p.add_argument("--json", action="store_true", help="JSON output")
    a = p.parse_args()

    types = set(x.strip().lower() for x in a.types.split(","))
    bad = types - {"url", "email", "domain", "path"}
    if bad:
        die("unknown type(s): %s" % ", ".join(sorted(bad)))
    schemes = set(x.strip().lower() for x in a.scheme.split(",")) if a.scheme else None
    rx = None
    if a.grep:
        try:
            rx = re.compile(a.grep, re.I if a.ignore_case else 0)
        except re.error as e:
            die("bad regex: %s" % e)

    results, seen = [], set()
    for label, data in iter_sources(a.paths, a.recursive, a.zip, a.max_mb << 20):
        for off0, width, text in segments(data, a.encoding):
            found = []
            if "url" in types:
                for m in URL_RE.finditer(text):
                    v = m.group().rstrip(".,;:)]}'!*")
                    if schemes and v.split("://", 1)[0].lower() not in schemes:
                        continue
                    found.append(("url", v, m.start()))
            if "email" in types:
                for m in EMAIL_RE.finditer(text):
                    tld = m.group().rsplit(".", 1)[-1].lower()
                    if tld not in EXT_TLDS:
                        found.append(("email", m.group(), m.start()))
            if "domain" in types:
                for m in DOMAIN_RE.finditer(text):
                    d, tld = m.group().lower(), m.group(1).lower()
                    if tld in TLDS and tld not in EXT_TLDS and not d.startswith(PKG_PREFIXES):
                        found.append(("domain", d, m.start()))
            if "path" in types:
                for m in PATH_RE.finditer(text):
                    found.append(("path", m.group(), m.start()))
            for kind, v, st in found:
                host = host_of(v) if kind == "url" else (v.split("@")[-1].lower() if kind == "email" else v.lower())
                if a.ignore_noise and (host in NOISE or host.endswith(".w3.org")):
                    continue
                if rx and bool(rx.search(v)) == a.invert:
                    continue
                shown = host if (a.hosts and kind == "url") else v
                key = (kind, shown)
                if a.unique and key in seen:
                    continue
                seen.add(key)
                results.append({"type": kind, "value": shown, "host": host,
                                "offset": off0 + width * st, "source": label})

    if a.count:
        c = Counter((r["type"], r["host"] or r["value"]) for r in results)
        if a.json:
            print(json.dumps([{"type": t, "value": v, "count": n} for (t, v), n in c.most_common()], indent=2))
        else:
            for (t, v), n in c.most_common():
                print("%6d  %-6s %s" % (n, t, defang(t if t != "url" else "domain", v) if a.defang else v))
        return
    if a.json:
        if a.defang:
            for r in results:
                r["value"] = defang(r["type"], r["value"])
        print(json.dumps(results, indent=2))
        return
    multi = a.source or len(a.paths) > 1 or a.zip or a.recursive
    for r in results:
        v = defang(r["type"], r["value"]) if a.defang else r["value"]
        line = ""
        if a.offsets:
            line += "0x%08x  " % r["offset"]
        if "url" in types and len(types) > 1:
            line += "%-6s " % r["type"]
        line += v
        if a.source or (multi and a.source is not False and (a.zip or a.recursive)):
            line += "    [%s]" % r["source"]
        print(line)
    print("%d result(s)" % len(results), file=sys.stderr)


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        pass
