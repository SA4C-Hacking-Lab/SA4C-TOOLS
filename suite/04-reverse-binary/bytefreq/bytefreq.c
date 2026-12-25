/*
 * bytefreq - byte frequency analyzer (histogram, entropy, chi-square, heat map).
 * Written in C for speed on large files; single file, only libc + libm.
 * Build:  sh build.sh        (or: make)        Created by Liton Islam
 */
#define _POSIX_C_SOURCE 200809L
#define _FILE_OFFSET_BITS 64
#include <ctype.h>
#include <errno.h>
#include <getopt.h>
#include <langinfo.h>
#include <locale.h>
#include <math.h>
#include <stdarg.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/ioctl.h>
#include <unistd.h>

#define VERSION "1.0.0"
#define CREDIT "Created by Liton Islam"
#define MAXL 80

static int g_color, g_uni, g_width = 72;

/* ------------------------------------------------------------ styling */
static const char *paint(const char *code, const char *text) {
    static char buf[24][640];
    static int k = 0;
    if (!g_color || !code) return text;
    k = (k + 1) % 24;
    snprintf(buf[k], sizeof buf[k], "\033[%sm%s\033[0m", code, text);
    return buf[k];
}

static int vlen(const char *s) {
    int n = 0;
    for (; *s; s++) {
        if (*s == '\033') { while (*s && *s != 'm') s++; if (!*s) break; continue; }
        if (((unsigned char)*s & 0xC0) != 0x80) n++;
    }
    return n;
}

static void fmt_int(unsigned long long v, char *out, size_t cap) {
    char tmp[32];
    int n = snprintf(tmp, sizeof tmp, "%llu", v), j = 0;
    for (int i = 0; i < n && (size_t)j + 2 < cap; i++) {
        if (i && (n - i) % 3 == 0) out[j++] = ',';
        out[j++] = tmp[i];
    }
    out[j] = 0;
}

static void human(unsigned long long n, char *out, size_t cap) {
    const char *u[] = {"B", "KiB", "MiB", "GiB", "TiB"};
    double d = (double)n; int i = 0;
    while (d >= 1024.0 && i < 4) { d /= 1024.0; i++; }
    if (i == 0) snprintf(out, cap, "%llu B", n); else snprintf(out, cap, "%.1f %s", d, u[i]);
}

static void bar(char *out, size_t cap, double frac, int width, const char *color) {
    static const char *part[] = {"", "\xe2\x96\x8f", "\xe2\x96\x8e", "\xe2\x96\x8d", "\xe2\x96\x8c",
                                 "\xe2\x96\x8b", "\xe2\x96\x8a", "\xe2\x96\x89"};
    char body[512] = "", track[512] = "";
    if (frac < 0) frac = 0;
    if (frac > 1) frac = 1;
    if (width < 1) width = 1;
    if (g_uni) {
        double cells = frac * width; int full = (int)cells, idx = (int)((cells - full) * 8), used = full;
        for (int i = 0; i < full; i++) strcat(body, "\xe2\x96\x88");
        if (idx && full < width) { strcat(body, part[idx]); used++; }
        for (int i = used; i < width; i++) strcat(track, "\xc2\xb7");
    } else {
        int n = (int)(frac * width + 0.5);
        for (int i = 0; i < n; i++) strcat(body, "#");
        for (int i = n; i < width; i++) strcat(track, ".");
    }
    snprintf(out, cap, "%s%s", paint(color, body), paint("90", track));
}

static void heading(const char *text) {
    int fill = g_width - (int)strlen(text) - 6;
    char line[256] = "";
    if (fill < 2) fill = 2;
    for (int i = 0; i < fill && i < 120; i++) strcat(line, g_uni ? "\xe2\x94\x81" : "=");
    printf("\n%s %s %s\n", paint("36", g_uni ? "\xe2\x94\x81\xe2\x94\x81" : "=="), paint("1", text), paint("36", line));
}

/* ------------------------------------------------------------ boxes */
typedef struct { char *l[MAXL]; int n; } Lines;

static void addl(Lines *L, const char *fmt, ...) {
    char buf[1024];
    va_list ap;
    if (L->n >= MAXL) return;
    va_start(ap, fmt); vsnprintf(buf, sizeof buf, fmt, ap); va_end(ap);
    L->l[L->n++] = strdup(buf);
}

static void rep(const char *s, int n) { for (int i = 0; i < n; i++) fputs(s, stdout); }

static void box(const char *title, Lines *L) {
    const char *tl = g_uni ? "\xe2\x95\xad" : "+", *tr = g_uni ? "\xe2\x95\xae" : "+";
    const char *bl = g_uni ? "\xe2\x95\xb0" : "+", *br = g_uni ? "\xe2\x95\xaf" : "+";
    const char *h = g_uni ? "\xe2\x94\x80" : "-", *v = g_uni ? "\xe2\x94\x82" : "|";
    char top[256];
    int inner = g_width - 4;
    snprintf(top, sizeof top, " %s ", paint("1;36", title));
    printf("%s%s%s", tl, h, top);
    rep(h, inner + 2 - vlen(top) - 1);
    printf("%s\n", tr);
    for (int i = 0; i < L->n; i++) {
        printf("%s %s", v, L->l[i]);
        rep(" ", inner - vlen(L->l[i]));
        printf(" %s\n", v);
        free(L->l[i]);
    }
    printf("%s", bl); rep(h, inner + 2); printf("%s\n", br);
    L->n = 0;
}

/* ------------------------------------------------------------ helpers */
static const char *chlabel(int b, char *buf) {
    if (b == 0) return "NUL";
    if (b == 9) return "\\t";
    if (b == 10) return "\\n";
    if (b == 13) return "\\r";
    if (b == 32) return "SP";
    if (b > 32 && b < 127) { buf[0] = '\''; buf[1] = (char)b; buf[2] = '\''; buf[3] = 0; return buf; }
    return "";
}

static const char *verdict(double e) {
    if (e >= 7.5) return "very high: packed/crypto?";
    if (e >= 6.5) return "high: packed or dense";
    if (e >= 4.0) return "medium: code / mixed";
    if (e >= 1.0) return "low: text / structured";
    return "very low: padding / zeros";
}

static void json_str(const char *s) {
    putchar('"');
    for (; *s; s++) {
        if (*s == '"' || *s == '\\') { putchar('\\'); putchar(*s); }
        else if ((unsigned char)*s < 0x20) printf("\\u%04x", (unsigned char)*s);
        else putchar(*s);
    }
    putchar('"');
}

static void short_name(const char *name, int max, char *out, size_t cap) {
    int n = (int)strlen(name);
    if (n <= max) { snprintf(out, cap, "%s", name); return; }
    const char *p = name + n - (max - 1);
    while (((unsigned char)*p & 0xC0) == 0x80) p++;
    snprintf(out, cap, "%s%s", g_uni ? "\xe2\x80\xa6" : "~", p);
}

static void usage(FILE *f) {
    fprintf(f,
"usage: bytefreq [options] FILE|-\n\n"
"Byte frequency analyzer: entropy, chi-square, byte classes, 16x16 heat map and top bytes.\n\n"
"options:\n"
"  -o, --offset N     start at byte offset N (dec or 0x hex)\n"
"  -n, --length N     analyze only N bytes\n"
"  -t, --top N        show the N most frequent bytes (default 10, 0 = off)\n"
"  -s, --sort KEY     order for the byte list: freq (default) or byte\n"
"  -a, --all          list all 256 byte values (sorted by byte unless -s given)\n"
"  -m, --missing      list byte values that never occur (as ranges)\n"
"      --no-grid      hide the 16x16 heat map\n"
"      --csv          CSV output (byte,hex,count,percent)\n"
"      --json         JSON output\n"
"      --ascii        plain ASCII drawing characters\n"
"      --no-color     disable colors\n"
"  -V, --version      show version\n"
"  -h, --help         show this help\n\n"
"Examples:\n"
"  bytefreq firmware.bin\n"
"  bytefreq blob.dat -t 20 -s byte\n"
"  bytefreq libfoo.so -o 0x1000 -n 4096 --no-grid\n"
"  bytefreq data.bin -m          # which byte values are unused?\n"
"  bytefreq data.bin --json\n\n"
"------------------------------------------------\n%s\n", CREDIT);
}

/* ------------------------------------------------------------ main */
/* Locale support on Android (bionic) is minimal and setlocale() often fails for
 * en_US.UTF-8, so decide from the environment first (LC_ALL > LC_CTYPE > LANG). */
static int env_says_utf8(void)
{
    static const char *vars[] = {"LC_ALL", "LC_CTYPE", "LANG"};
    for (int i = 0; i < 3; i++) {
        const char *v = getenv(vars[i]);
        if (v && *v) {
            char buf[64];
            size_t n = strlen(v);
            if (n >= sizeof buf) n = sizeof buf - 1;
            for (size_t k = 0; k < n; k++) buf[k] = (char)tolower((unsigned char)v[k]);
            buf[n] = 0;
            return strstr(buf, "utf-8") || strstr(buf, "utf8");
        }
    }
#ifdef __ANDROID__
    return 1; /* Android terminals are UTF-8; nothing set means "unknown", not "ASCII" */
#else
    return 0;
#endif
}

int main(int argc, char **argv) {
    static const struct option lo[] = {
        {"offset", 1, 0, 'o'}, {"length", 1, 0, 'n'}, {"top", 1, 0, 't'}, {"sort", 1, 0, 's'},
        {"all", 0, 0, 'a'}, {"missing", 0, 0, 'm'}, {"no-grid", 0, 0, 1}, {"csv", 0, 0, 2},
        {"json", 0, 0, 3}, {"ascii", 0, 0, 4}, {"no-color", 0, 0, 5}, {"version", 0, 0, 'V'},
        {"help", 0, 0, 'h'}, {0, 0, 0, 0}};
    unsigned long long offset = 0, length = 0; int have_len = 0, top = 10, sort_byte = 0, sort_set = 0;
    int all = 0, missing = 0, grid = 1, csv = 0, json = 0, force_ascii = 0, no_color = 0, c;
    setlocale(LC_ALL, "");
    while ((c = getopt_long(argc, argv, "o:n:t:s:amVh", lo, 0)) != -1) {
        char *end;
        switch (c) {
        case 'o': offset = strtoull(optarg, &end, 0); if (*end) { fprintf(stderr, "bytefreq: bad offset\n"); return 2; } break;
        case 'n': length = strtoull(optarg, &end, 0); have_len = 1; if (*end) { fprintf(stderr, "bytefreq: bad length\n"); return 2; } break;
        case 't': top = atoi(optarg); if (top < 0) top = 0; if (top > 256) top = 256; break;
        case 's':
            if (!strcmp(optarg, "byte")) sort_byte = 1; else if (!strcmp(optarg, "freq")) sort_byte = 0;
            else { fprintf(stderr, "bytefreq: --sort must be freq or byte\n"); return 2; }
            sort_set = 1; break;
        case 'a': all = 1; break;
        case 'm': missing = 1; break;
        case 1: grid = 0; break;
        case 2: csv = 1; break;
        case 3: json = 1; break;
        case 4: force_ascii = 1; break;
        case 5: no_color = 1; break;
        case 'V': printf("bytefreq %s - %s\n", VERSION, CREDIT); return 0;
        case 'h': usage(stdout); return 0;
        default: usage(stderr); return 2;
        }
    }
    if (optind >= argc) { usage(stderr); return 2; }
    if (all) { top = 256; if (!sort_set) sort_byte = 1; }

    g_color = isatty(1) && !no_color && !getenv("NO_COLOR");
#if defined(__ANDROID__) && __ANDROID_API__ < 26
    const char *cs = NULL; /* nl_langinfo() needs Android 8; env_says_utf8() covers older */
#else
    const char *cs = nl_langinfo(CODESET);
#endif
    {
        const char *term = getenv("TERM");
        int cs_utf8 = cs && (strstr(cs, "UTF-8") || strstr(cs, "utf8") || strstr(cs, "UTF8"));
        g_uni = !force_ascii && !getenv("LTOOLS_ASCII") && !(term && !strcmp(term, "dumb")) &&
                (cs_utf8 || env_says_utf8());
    }
    {
        struct winsize w;
        const char *cols = getenv("COLUMNS");
        if (isatty(1) && ioctl(1, TIOCGWINSZ, &w) == 0 && w.ws_col > 0) g_width = w.ws_col;
        else if (cols && atoi(cols) > 0) g_width = atoi(cols);
    }
    if (g_width < 36) g_width = 36;
    if (g_width > 100) g_width = 100;

    /* ---- read & count */
    const char *path = argv[optind];
    FILE *f = strcmp(path, "-") ? fopen(path, "rb") : stdin;
    if (!f) { fprintf(stderr, "bytefreq: %s: %s\n", path, strerror(errno)); return 1; }
    if (offset) {
        if (f != stdin && fseeko(f, (off_t)offset, SEEK_SET) == 0) { /* ok */ }
        else { unsigned char sk[65536]; unsigned long long left = offset;
            while (left) { size_t want = left > sizeof sk ? sizeof sk : (size_t)left, got = fread(sk, 1, want, f); if (!got) break; left -= got; } }
    }
    unsigned long long cnt[256] = {0}, total = 0;
    static unsigned char buf[1 << 20];
    for (;;) {
        size_t want = sizeof buf;
        if (have_len) { if (total >= length) break; if (length - total < want) want = (size_t)(length - total); }
        size_t got = fread(buf, 1, want, f);
        if (!got) break;
        for (size_t i = 0; i < got; i++) cnt[buf[i]]++;
        total += got;
    }
    if (f != stdin) fclose(f);
    if (total == 0) { fprintf(stderr, "bytefreq: no data to analyze\n"); return 1; }

    /* ---- statistics */
    double ent = 0, chi = 0, mean = 0, exp_ = (double)total / 256.0;
    int uniq = 0;
    for (int i = 0; i < 256; i++) {
        double d = (double)cnt[i] - exp_;
        chi += d * d / exp_;
        mean += (double)i * (double)cnt[i];
        if (cnt[i]) { uniq++; double p = (double)cnt[i] / (double)total; ent -= p * log2(p); }
    }
    mean /= (double)total;
    unsigned long long k_nul = cnt[0], k_ws = 0, k_ctl = 0, k_prn = 0, k_hi = 0;
    for (int i = 1; i < 256; i++) {
        if (i >= 0x80) k_hi += cnt[i];
        else if (i == 9 || i == 10 || i == 11 || i == 12 || i == 13 || i == 32) k_ws += cnt[i];
        else if (i < 32 || i == 127) k_ctl += cnt[i];
        else k_prn += cnt[i];
    }

    /* ---- machine formats */
    if (csv) {
        puts("byte,hex,count,percent");
        for (int i = 0; i < 256; i++) printf("%d,0x%02x,%llu,%.4f\n", i, i, cnt[i], 100.0 * (double)cnt[i] / (double)total);
        return 0;
    }
    if (json) {
        printf("{\"file\":"); json_str(path);
        printf(",\"offset\":%llu,\"bytes\":%llu,\"unique\":%d,\"entropy\":%.6f,\"chi_square\":%.4f,\"mean\":%.4f,\"counts\":[",
               offset, total, uniq, ent, chi, mean);
        for (int i = 0; i < 256; i++) printf("%s%llu", i ? "," : "", cnt[i]);
        puts("]}");
        return 0;
    }

    /* ---- summary box */
    Lines L = {{0}, 0};
    char a[64], b[64], name[300], eb[700], num[40];
    int inner = g_width - 4, bw;
    short_name(path, inner - 10, name, sizeof name);
    fmt_int(total, a, sizeof a); human(total, b, sizeof b);
    addl(&L, "%s  %s", paint("90", "File   "), name);
    addl(&L, "%s  %s B (%s)%s", paint("90", "Size   "), a, b,
         (offset || have_len) ? paint("33", " [range]") : "");
    addl(&L, "%s  %d / 256 byte values", paint("90", "Unique "), uniq);
    bw = inner - 20; if (bw < 6) bw = 6; if (bw > 40) bw = 40;
    bar(eb, sizeof eb, ent / 8.0, bw, ent >= 7.5 ? "31" : (ent >= 6.5 ? "33" : "32"));
    addl(&L, "%s  %s %.3f / 8", paint("90", "Entropy"), eb, ent);
    addl(&L, "%s  %s", paint("90", "        "), paint("90", verdict(ent)));
    if (total >= 1280) addl(&L, "%s  %.1f (random ~255)", paint("90", "Chi-sq "), chi);
    else addl(&L, "%s  n/a (needs >= 1,280 B)", paint("90", "Chi-sq "));
    snprintf(num, sizeof num, "%.2f", mean);
    addl(&L, "%s  %s (random 127.5)", paint("90", "Mean   "), num);
    box("bytefreq", &L);

    /* ---- byte classes */
    {
        struct { const char *n; unsigned long long v; const char *col; } cl[] = {
            {"NUL 0x00", k_nul, "90"}, {"Whitespace", k_ws, "36"},
            {"Control chars", k_ctl, "35"}, {"Printable ASCII", k_prn, "32"},
            {"High 0x80-0xFF", k_hi, "33"}};
        bw = inner - 23; if (bw < 6) bw = 6; if (bw > 36) bw = 36;
        for (int i = 0; i < 5; i++) {
            double fr = (double)cl[i].v / (double)total;
            bar(eb, sizeof eb, fr, bw, cl[i].col);
            fmt_int(cl[i].v, num, sizeof num);
            addl(&L, "%-15s %s %5.1f%%", cl[i].n, eb, 100.0 * fr);
        }
        box("Byte classes", &L);
    }

    /* ---- heat map */
    if (grid) {
        static const int ramp[] = {17, 18, 19, 25, 31, 37, 43, 79, 114, 149, 185, 220, 214, 208, 202, 196};
        static const char *shade = ".:-=+*#%@";
        unsigned long long mx = 0;
        for (int i = 0; i < 256; i++) if (cnt[i] > mx) mx = cnt[i];
        heading("Heat map");
        printf(" %s\n", paint("90", "row = high nibble, column = low"));
        printf("    ");
        for (int x = 0; x < 16; x++) printf("%s", paint("90", (char[]){(char)"0123456789ABCDEF"[x], ' ', 0}));
        printf("\n");
        for (int y = 0; y < 16; y++) {
            char lab[8];
            snprintf(lab, sizeof lab, "%X_ ", y);
            printf(" %s", paint("90", lab));
            for (int x = 0; x < 16; x++) {
                unsigned long long v = cnt[y * 16 + x];
                double t = v ? log1p((double)v) / log1p((double)mx) : 0.0;
                if (g_color) {
                    int col = v ? ramp[(int)(t * 15.0 + 0.5)] : 236;
                    printf("\033[48;5;%dm  \033[0m", col);
                } else {
                    char ch = v ? shade[(int)(t * 8.0 + 0.5)] : ' ';
                    printf("%c%c", ch, ch);
                }
            }
            printf("\n");
        }
        if (g_color) {
            printf("\n low ");
            for (int i = 0; i < 16; i += 2) printf("\033[48;5;%dm  \033[0m", ramp[i]);
            printf(" high\n %s\n", paint("90", "log scale, dark = never seen"));
        } else printf("\n shades: ' ' none .. '@' most\n %s\n", "(log scale)");
    }

    /* ---- top / all */
    if (top > 0) {
        int idx[256];
        for (int i = 0; i < 256; i++) idx[i] = i;
        if (!sort_byte)
            for (int i = 1; i < 256; i++) {            /* stable insertion sort by count desc */
                int k = idx[i], j = i - 1;
                while (j >= 0 && cnt[idx[j]] < cnt[k]) { idx[j + 1] = idx[j]; j--; }
                idx[j + 1] = k;
            }
        char title[64];
        snprintf(title, sizeof title, all ? "All byte values" : "Top %d bytes", top);
        heading(title);
        bw = g_width - 38; if (bw < 6) bw = 6; if (bw > 40) bw = 40;
        unsigned long long mxc = 0;
        for (int i = 0; i < 256; i++) if (cnt[i] > mxc) mxc = cnt[i];
        int shown = 0;
        for (int r = 0; r < 256 && shown < top; r++) {
            int by = idx[r]; char lb[8] = "";
            if (!cnt[by] && !sort_byte) break;
            if (!cnt[by] && !all) continue;
            bar(eb, sizeof eb, mxc ? (double)cnt[by] / (double)mxc : 0, bw, by >= 0x80 ? "33" : (by == 0 ? "90" : "32"));
            fmt_int(cnt[by], num, sizeof num);
            const char *lab = chlabel(by, lb);
            int lp = 4 - (int)strlen(lab);
            printf(" 0x%02X %s%*s %s %5.1f%% %s\n", by, paint("36", lab), lp > 0 ? lp : 0, "", eb,
                   100.0 * (double)cnt[by] / (double)total, num);
            shown++;
        }
    }

    /* ---- missing values */
    if (missing) {
        heading("Byte values that never occur");
        int first = 1, i = 0, any = 0;
        while (i < 256) {
            if (cnt[i]) { i++; continue; }
            int j = i; while (j + 1 < 256 && !cnt[j + 1]) j++;
            if (!first) printf(", ");
            if (j == i) printf("0x%02X", i); else printf("0x%02X-0x%02X", i, j);
            first = 0; any = 1; i = j + 1;
        }
        printf(any ? "\n" : "(none: all 256 values occur)\n");
        if (any) printf("%s\n", paint("90", "tip: small alphabet = text/hex/base64?"));
    }
    return 0;
}
