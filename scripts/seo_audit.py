#!/usr/bin/env python3
"""Read-only SEO/GEO audit of a live site. Python 3.9+, no dependencies.

  python3 seo_audit.py https://example.com            # home page + up to 20 sitemap pages
  python3 seo_audit.py https://example.com --max 50
  python3 seo_audit.py https://example.com/page --only # just this URL
  python3 seo_audit.py https://example.com --json out.json

Sees only the raw server HTML, as AI crawlers do. It does not know rankings,
index status or whether a text is any good: use Search Console / Webmaster and read the page.
"""
import argparse, collections, concurrent.futures as cf, gzip, json, re, ssl, sys, time
import urllib.error, urllib.parse as up, urllib.request as ur
from html.parser import HTMLParser

UA = "Mozilla/5.0 (compatible; seo-geo-audit/1.0)"
LIMIT = 6_000_000
BOTS = ["Googlebot", "bingbot", "YandexBot", "YandexAdditional", "OAI-SearchBot", "ChatGPT-User",
        "Claude-SearchBot", "Claude-User", "PerplexityBot", "Applebot", "meta-webindexer",
        "Google-Extended", "GPTBot", "ClaudeBot"]
TRAINING = {"Google-Extended", "GPTBot", "ClaudeBot"}
PROBE = {
    "Googlebot": "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)",
    "bingbot": "Mozilla/5.0 (compatible; bingbot/2.0; +http://www.bing.com/bingbot.htm)",
    "YandexBot": "Mozilla/5.0 (compatible; YandexBot/3.0; +http://yandex.com/bots)",
    "OAI-SearchBot": "Mozilla/5.0 (compatible; OAI-SearchBot/1.0; +https://openai.com/searchbot)",
    "Claude-SearchBot": "Mozilla/5.0 (compatible; Claude-SearchBot/1.0)",
    "PerplexityBot": "Mozilla/5.0 (compatible; PerplexityBot/1.0; +https://perplexity.ai/perplexitybot)",
}
SKIP_TEXT = {"script", "style", "noscript", "template", "svg", "head"}


class NoRedirect(ur.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


OPENER = ur.build_opener(NoRedirect, ur.HTTPSHandler(context=ssl.create_default_context()))


def norm(url):
    """Percent-encode non-ASCII, punycode the host, drop the fragment."""
    p = up.urlsplit(url)
    host = p.hostname or ""
    try:
        host = host.encode("idna").decode()
    except UnicodeError:
        pass
    if p.port:
        host += f":{p.port}"
    return up.urlunsplit((p.scheme.lower(), host, up.quote(p.path or "/", safe="/%:@!$&'()*+,;=~-._"),
                          up.quote(p.query, safe="=&%:@!$'()*+,;/?~-._"), ""))


def fetch(url, ua=UA, timeout=20, hops=6):
    """Return dict: chain, status, url, headers, body, error."""
    chain, cur = [], norm(url)
    for _ in range(hops):
        if up.urlsplit(cur).scheme not in ("http", "https"):
            return dict(chain=chain, status=0, url=cur, headers={}, body=b"", error="unsupported scheme")
        req = ur.Request(cur, headers={"User-Agent": ua, "Accept": "text/html,application/xml;q=0.9,*/*;q=0.8",
                                       "Accept-Encoding": "gzip"})
        try:
            r = OPENER.open(req, timeout=timeout)
        except urllib.error.HTTPError as e:
            r = e
        except Exception as e:
            return dict(chain=chain, status=0, url=cur, headers={}, body=b"", error=f"{type(e).__name__}: {e}")
        status = r.status if hasattr(r, "status") else r.code
        # Repeated headers (several X-Robots-Tag lines) must not be lost.
        h = {}
        for k, v in r.headers.items():
            k = k.lower()
            h[k] = f"{h[k]}, {v}" if k in h else v
        chain.append((status, cur))
        if status in (301, 302, 303, 307, 308) and h.get("location"):
            r.close()
            cur = norm(up.urljoin(cur, h["location"].split(",")[0] if h["location"].count("http") > 1 else h["location"]))
            continue
        try:
            body = r.read(LIMIT)
        except Exception as e:
            return dict(chain=chain, status=status, url=cur, headers=h, body=b"", error=f"read: {e}")
        if h.get("content-encoding") == "gzip" or body[:2] == b"\x1f\x8b":
            try:
                body = gzip.decompress(body)
            except Exception:
                pass
        return dict(chain=chain, status=status, url=cur, headers=h, body=body, error="")
    return dict(chain=chain, status=0, url=cur, headers={}, body=b"", error="redirect loop or too many hops")


def text_of(res):
    m = re.search(r"charset=([\w-]+)", res["headers"].get("content-type", ""), re.I) or \
        re.search(rb"<meta[^>]+charset=[\"']?([\w-]+)", res["body"][:3000], re.I)
    enc = "utf-8"
    if m:
        enc = m.group(1) if isinstance(m.group(1), str) else m.group(1).decode()
    try:
        return res["body"].decode(enc, "replace")
    except LookupError:
        return res["body"].decode("utf-8", "replace")


# ---------- robots.txt (RFC 9309: most specific group, longest rule, Allow wins ties) ----------
def parse_robots(txt):
    groups, agents, open_group, maps = collections.defaultdict(list), [], False, []
    for raw in txt.splitlines():
        line = raw.split("#", 1)[0].strip()
        if ":" not in line:
            continue
        k, v = (x.strip() for x in line.split(":", 1))
        k = k.lower()
        if k == "user-agent":
            if not open_group:
                agents = []
            agents.append(v.lower())
            groups[v.lower()]
            open_group = True
        elif k in ("allow", "disallow"):
            open_group = False
            for a in agents:
                groups[a].append((k, v))
        elif k == "sitemap":
            maps.append(v)
        else:
            open_group = False
    return groups, maps


def allowed(groups, bot, path):
    b = bot.lower()
    names = [b] + (["yandex"] if b == "yandexbot" else [])
    # YandexAdditional and Google-Extended are opt-out tokens: general rules do not mean an opt-out.
    if b in ("yandexadditional", "google-extended"):
        names = [b] + (["yandexadditionalbot"] if b == "yandexadditional" else [])
        rules = next((groups[n] for n in names if n in groups), [])
    else:
        rules = next((groups[n] for n in names if n in groups), groups.get("*", []))
    best = (-1, True)
    for kind, pat in rules:
        if not pat:
            continue
        rx = "".join(".*" if c == "*" else re.escape(c) for c in pat.rstrip("$")) + ("$" if pat.endswith("$") else "")
        if re.match(rx, path):
            cand = (len(pat), kind == "allow")
            if cand > best:
                best = cand
    return best[1]


# ---------- HTML ----------
class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title = ""; self.h = []; self.meta = collections.defaultdict(list); self.canon = []
        self.hreflang = []; self.links = []; self.ld = []; self.lang = ""; self.noalt = 0; self.imgs = 0
        self.text = []; self._stack = []; self._buf = None; self._kind = None; self.nojs = []

    def handle_starttag(self, tag, attrs):
        a = {k: (v or "") for k, v in attrs}
        if tag == "body":
            self._stack = []
        elif self._buf and self._kind != "ld":
            self._buf.append(" ")
        if tag == "html":
            self.lang = a.get("lang", "")
        elif tag == "meta":
            k = (a.get("name") or a.get("property") or "").lower()
            if k:
                self.meta[k].append(a.get("content", "").strip())
        elif tag == "link":
            rel = a.get("rel", "").lower().split()
            if "canonical" in rel:
                self.canon.append(a.get("href", "").strip())
            if "alternate" in rel and a.get("hreflang"):
                self.hreflang.append((a["hreflang"].lower(), a.get("href", "").strip()))
        elif tag == "a" and "href" in a:
            self.links.append(a["href"].strip())
        elif tag == "img":
            self.imgs += 1
            self.noalt += "alt" not in a
        # The first <title> only: inline SVG icons have their own.
        if tag == "title" and not self.title and "svg" not in self._stack:
            self._buf, self._kind = [], "title"
        elif re.fullmatch(r"h[1-6]", tag):
            self._buf, self._kind = [], tag
        elif tag == "script" and a.get("type", "").lower() == "application/ld+json":
            self._buf, self._kind = [], "ld"
        if tag in SKIP_TEXT:
            self._stack.append(tag)

    def handle_endtag(self, tag):
        if self._kind and (tag == self._kind or (self._kind == "ld" and tag == "script")):
            s = "".join(self._buf)
            if self._kind == "ld":
                self.ld.append(s)
            else:
                s = re.sub(r" ([.,:;!?»)])", r"\1", " ".join(s.split()))
                if self._kind == "title":
                    self.title = s
                else:
                    self.h.append((self._kind, s))
            self._buf = self._kind = None
        if tag in self._stack:
            while self._stack and self._stack.pop() != tag:
                pass
        if tag == "body":
            self._stack = []

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag in SKIP_TEXT and self._stack and self._stack[-1] == tag:
            self._stack.pop()

    def handle_data(self, d):
        if self._buf is not None:
            self._buf.append(d)
        if self._stack:
            return
        if d.strip():
            self.text.append(d.strip())


def ld_types(node, out):
    if isinstance(node, list):
        for n in node:
            ld_types(n, out)
    elif isinstance(node, dict):
        t = node.get("@type")
        if t:
            out.extend(t if isinstance(t, list) else [t])
        for v in node.values():
            if isinstance(v, (dict, list)):
                ld_types(v, out)
    return out


def strip_www(h):
    return h[4:] if h.startswith("www.") else h


def same(a, b):
    return norm(a) == norm(b)


def audit_page(url, groups, host):
    r = fetch(url)
    f = []  # (level, message)
    d = dict(url=url, final=r["url"], status=r["status"], hops=len(r["chain"]) - 1, findings=f)
    if r["status"] != 200:
        f.append(("P0", f"не отвечает 200: {r['status'] or r['error']}"))
        return d
    if d["hops"]:
        f.append(("P2", f"редирект ({d['hops']}) → {r['url']}"))
    if d["hops"] > 1:
        f.append(("P2", "цепочка редиректов длиннее одного шага"))
    if "html" not in r["headers"].get("content-type", "html"):
        d["type"] = r["headers"].get("content-type")
        return d
    src = text_of(r)
    p = Page()
    try:
        p.feed(src)
        p.close()
    except Exception as e:
        f.append(("P2", f"HTML разобран не полностью: {e}"))
    parts = up.urlsplit(r["url"])
    path = parts.path + (f"?{parts.query}" if parts.query else "")
    text = " ".join(p.text)
    d.update(title=p.title, description=(p.meta.get("description") or [""])[0], h1=[t for k, t in p.h if k == "h1"],
             lang=p.lang, chars=len(text), canonical=p.canon, hreflang=p.hreflang, bytes=len(r["body"]))

    robots = " ".join(p.meta.get("robots", []) + p.meta.get("googlebot", []) + p.meta.get("yandex", [])
                      + [r["headers"].get("x-robots-tag", "")]).lower()
    d["noindex"] = bool(re.search(r"\b(noindex|none)\b", robots))
    if d["noindex"]:
        f.append(("P0", f"noindex ({robots.strip()[:80]}): если страница должна быть в поиске, это блокер"))
    if "nosnippet" in robots or re.search(r"max-snippet:\s*0\b", robots):
        f.append(("P1", "запрещён сниппет: страница не попадёт в AI Overviews"))
    blocked = [b for b in ("Googlebot", "bingbot", "YandexBot", "OAI-SearchBot", "Claude-SearchBot", "PerplexityBot")
               if not allowed(groups, b, path)]
    if blocked:
        f.append(("P0", "закрыта в robots.txt для: " + ", ".join(blocked)))

    if not p.canon:
        f.append(("P2", "нет canonical"))
    elif len(set(p.canon)) > 1:
        f.append(("P1", f"несколько разных canonical: {p.canon}"))
    else:
        c = up.urljoin(r["url"], p.canon[0])
        if not p.canon[0].startswith("http"):
            f.append(("P2", f"canonical не абсолютный: {p.canon[0]}"))
        if strip_www((up.urlsplit(c).hostname or "")) != strip_www(host):
            f.append(("P0", f"canonical ведёт на другой домен: {c}"))
        elif not same(c, r["url"]):
            f.append(("P1", f"canonical на другую страницу: {c}"))
    og = (p.meta.get("og:url") or [""])[0]
    if og and strip_www(up.urlsplit(up.urljoin(r["url"], og)).hostname or "") != strip_www(host):
        f.append(("P1", f"og:url на другом домене: {og}"))

    if not p.title:
        f.append(("P1", "нет title"))
    elif len(p.title) < 15:
        f.append(("P2", f"title слишком общий: «{p.title}». Нужны категория и для кого"))
    elif len(p.title) > 75:
        f.append(("P3", f"title {len(p.title)} знаков, вероятно обрежется"))
    if not d["description"]:
        f.append(("P2", "нет description"))
    if len(d["h1"]) != 1:
        f.append(("P1" if not d["h1"] else "P3", f"H1 на странице: {len(d['h1'])}"))
    elif not d["h1"][0]:
        f.append(("P2", "H1 пустой"))
    if len(text) < 600:
        f.append(("P1", f"в серверном HTML только {len(text)} знаков текста: проверь, не рисует ли его JavaScript"))
    if not p.lang:
        f.append(("P3", "нет атрибута lang у <html>"))
    if "viewport" not in p.meta:
        f.append(("P2", "нет meta viewport"))
    if p.noalt:
        f.append(("P3", f"картинок без атрибута alt: {p.noalt} из {p.imgs}"))

    types = []
    for s in p.ld:
        try:
            ld_types(json.loads(s), types)
        except Exception as e:
            f.append(("P1", f"JSON-LD не разбирается: {e}"))
    d["schema"] = sorted(set(map(str, types)))
    if "FAQPage" in types or "HowTo" in types:
        f.append(("P3", "FAQPage/HowTo больше не дают сниппет в Google (не ошибка)"))

    junk = [u for u in p.links + p.canon + [og] if re.search(r"(^|/)(undefined|null|NaN)(/|$|\?)|localhost|127\.0\.0\.1", u)]
    if junk:
        f.append(("P1", f"битые адреса в ссылках: {sorted(set(junk))[:3]}"))
    internal = set()
    for u in p.links:
        try:
            full = up.urljoin(r["url"], u)
            s = up.urlsplit(full)
            if s.scheme in ("http", "https") and strip_www(s.hostname or "") == strip_www(host):
                internal.add(norm(full))
        except ValueError:
            continue
    internal.discard(norm(r["url"]))
    d["links"] = sorted(internal)
    if not internal:
        f.append(("P1", "нет ни одной внутренней ссылки <a href> в HTML"))
    if p.hreflang:
        langs = [l for l, _ in p.hreflang]
        dup = [l for l, n in collections.Counter(langs).items() if n > 1]
        if dup:
            f.append(("P2", f"hreflang повторяется: {dup}"))
        if not any(same(up.urljoin(r["url"], u), r["url"]) for _, u in p.hreflang):
            f.append(("P2", "hreflang без ссылки на саму страницу"))
        bad = [l for l in langs if l != "x-default" and not re.fullmatch(r"[a-z]{2,3}(-[a-z]{4})?(-([a-z]{2}|\d{3}))?", l)
               or l.endswith("-uk")]
        if bad:
            f.append(("P2", f"сомнительные коды hreflang: {bad}"))
    return d


def sitemap_urls(starts, cap=20000):
    seen, urls, notes, queue = set(), [], [], list(starts)
    while queue and len(seen) < 60 and len(urls) < cap:
        sm = queue.pop(0)
        if sm in seen:
            continue
        seen.add(sm)
        r = fetch(sm)
        if r["status"] != 200:
            notes.append(f"{sm} → {r['status'] or r['error']}")
            continue
        t = text_of(r)
        locs = [re.sub(r"^<!\[CDATA\[|\]\]>$", "", x.strip()).replace("&amp;", "&")
                for x in re.findall(r"<(?:\w+:)?loc>\s*(.*?)\s*</(?:\w+:)?loc>", t, re.S)]
        if "<sitemapindex" in t[:3000]:
            queue += locs
        elif locs:
            urls += locs
            mods = re.findall(r"<lastmod>\s*(.*?)\s*</lastmod>", t)
            if len(mods) > 5 and len(set(mods)) == 1:
                notes.append(f"{sm}: у всех {len(mods)} страниц одинаковый lastmod")
        else:
            notes.append(f"{sm}: не похоже на sitemap XML")
    return list(dict.fromkeys(urls)), notes


def sample(urls, n):
    """Spread the sample over first path segments so one big section does not hide the rest."""
    b = collections.OrderedDict()
    for u in urls:
        seg = up.urlsplit(u).path.strip("/").split("/")[0]
        b.setdefault(seg, []).append(u)
    out = []
    while len(out) < n and any(b.values()):
        for k in b:
            if b[k] and len(out) < n:
                out.append(b[k].pop(0))
    return out


def main():
    ap = argparse.ArgumentParser(description="Проверка сайта для поиска и нейросетей (только чтение)")
    ap.add_argument("url")
    ap.add_argument("--max", type=int, default=20, help="сколько страниц из sitemap проверить")
    ap.add_argument("--only", action="store_true", help="проверить только этот URL")
    ap.add_argument("--json", metavar="ФАЙЛ", help="сохранить полный результат")
    a = ap.parse_args()
    start = a.url if "://" in a.url else "https://" + a.url
    t0, site = time.time(), []
    home = fetch(start)
    if not home["status"]:
        sys.exit(f"Сайт не открылся: {home['error']}")
    base = up.urlsplit(home["url"])
    root, host = f"{base.scheme}://{base.netloc}", base.hostname
    if base.scheme != "https":
        site.append(("P1", "сайт открывается без HTTPS"))

    rb = fetch(root + "/robots.txt")
    rtxt = text_of(rb) if rb["status"] == 200 and "<html" not in text_of(rb)[:500].lower() else ""
    groups, maps = parse_robots(rtxt)
    if rb["status"] == 429 or rb["status"] >= 500 or not rb["status"]:
        site.append(("P0", f"robots.txt: ответ {rb['status'] or rb['error']}. Роботы могут считать закрытым весь сайт, пока файл не ответит 200 или 404"))
    elif not rtxt:
        site.append(("P2", f"robots.txt: ответ {rb['status']}, правил нет (для роботов это «всё разрешено»)"))
    access = {b: allowed(groups, b, base.path or "/") for b in BOTS}
    closed = [b for b in BOTS if not access[b] and b not in TRAINING]
    if closed:
        site.append(("P0", "robots.txt закрывает стартовую страницу для: " + ", ".join(closed)))
    if any(not access[b] for b in TRAINING):
        site.append(("P3", "закрыты обучающие метки/роботы: " + ", ".join(b for b in TRAINING if not access[b]) + " (решение владельца)"))

    with cf.ThreadPoolExecutor(6) as ex:
        pr = dict(zip(PROBE, ex.map(lambda b: fetch(home["url"], PROBE[b]), PROBE)))
    usual = len(home["body"]) or 1
    for b, r in pr.items():
        if r["status"] != home["status"]:
            site.append(("P1", f"с User-Agent {b} ответ {r['status'] or r['error']} вместо {home['status']}: проверь CDN/файрвол по логам "
                               "(поддельного робота могли отсечь правильно)"))
        elif len(r["body"]) < usual * 0.5:
            site.append(("P1", f"с User-Agent {b} страница вдвое меньше обычной: заглушка или клоакинг?"))

    nf = fetch(f"{root}/seo-audit-net-takoy-stranicy-{int(t0)}")
    if nf["status"] == 200:
        site.append(("P1", "несуществующая страница отвечает 200 (soft 404)"))
    if base.scheme == "https":
        h = fetch(f"http://{base.netloc}/")
        if h["status"] and not h["url"].startswith("https"):
            site.append(("P1", "http не перенаправляет на https"))
    if host.count(".") == 1 or host.startswith("www."):
        alt = strip_www(host) if host.startswith("www.") else "www." + host
        r = fetch(f"https://{alt}/")
        if r["status"] == 200 and up.urlsplit(r["url"]).hostname == alt:
            site.append(("P1", f"{alt} и {host} открываются оба: нужен редирект на один"))
    ll = fetch(root + "/llms.txt")
    has_llms = ll["status"] == 200 and "html" not in ll["headers"].get("content-type", "")

    urls, notes = ([], [])
    pages = [home["url"]]
    if not a.only:
        urls, notes = sitemap_urls(maps or [root + "/sitemap.xml"])
        site += [("P2", n) for n in notes]
        if not urls:
            site.append(("P1", "не найден рабочий sitemap"))
        elif not maps:
            site.append(("P3", "sitemap не указан в robots.txt"))
        foreign = [u for u in urls if strip_www(up.urlsplit(u).hostname or "") != strip_www(host)]
        if foreign:
            site.append(("P0", f"в sitemap чужой домен: {len(foreign)} адресов, например {foreign[0]}"))
        own = [u for u in urls if u not in foreign and norm(u) != norm(home["url"])]
        pages += sample(own, max(0, a.max))
    with cf.ThreadPoolExecutor(6) as ex:
        res = list(ex.map(lambda u: audit_page(u, groups, host), pages))

    in_map = {norm(u) for u in urls}
    for d in res[1:]:
        if norm(d["url"]) in in_map and (d["hops"] or d.get("noindex") or d["status"] != 200):
            d["findings"].append(("P1", "лежит в sitemap, хотя не должна (редирект, noindex или ошибка)"))
    for key, name in (("title", "title"), ("description", "description")):
        c = collections.defaultdict(list)
        for d in res:
            if d.get(key) and not d.get("noindex"):
                c[d[key]].append(d["final"])
        for v, us in c.items():
            if len(set(us)) > 1:
                site.append(("P2", f"одинаковый {name} у {len(set(us))} страниц: «{v[:70]}»"))
    by = {norm(d["final"]): d for d in res if d.get("hreflang")}
    for u, d in by.items():
        for l, t in d["hreflang"]:
            o = by.get(norm(up.urljoin(u, t)))
            if o and o is not d and not any(norm(up.urljoin(o["final"], x)) == u for _, x in o["hreflang"]):
                d["findings"].append(("P2", f"hreflang {l} не взаимный: {t}"))
    linked = set().union(*[set(d.get("links", [])) for d in res]) if res else set()
    orphans = [d["final"] for d in res[1:] if d["status"] == 200 and norm(d["final"]) not in linked]

    # ---------- report ----------
    print(f"# {root}  ({time.strftime('%Y-%m-%d')}, {time.time() - t0:.0f} с)")
    print(f"Sitemap: {len(urls)} адресов. Проверено страниц: {len(res)}. llms.txt: {'есть' if has_llms else 'нет'} (необязателен).")
    print("robots.txt, доступ к стартовой странице: " + ", ".join(f"{b} {'да' if v else 'НЕТ'}" for b, v in access.items()))
    print("\n## Сайт целиком")
    for lv, m in sorted(site) or [("OK", "замечаний нет")]:
        print(f"- [{lv}] {m}")
    print("\n## Замечания по страницам")
    agg = collections.defaultdict(list)
    for d in res:
        for lv, m in d["findings"]:
            agg[(lv, m)].append(d["url"])
    for (lv, m), us in sorted(agg.items(), key=lambda x: (x[0][0], -len(x[1]))):
        print(f"- [{lv}] {m} — {len(us)}: {us[0]}" + (f" и ещё {len(us) - 1}" if len(us) > 1 else ""))
    if not agg:
        print("- замечаний нет")
    if orphans and len(res) > 3:
        print(f"\nНе нашлось ссылок с проверенных страниц на {len(orphans)} из {len(res) - 1} "
              f"(это только выборка, проверь вручную): {', '.join(orphans[:5])}")
    print("\n## Страницы")
    for d in res:
        print(f"- {d['status']} {d['final']} | текст {d.get('chars', 0)} зн. | title: {d.get('title', '')[:80]} | "
              f"H1: {(d.get('h1') or [''])[0][:60]} | {', '.join(d.get('schema', [])[:8]) or 'без JSON-LD'}")
    print("\nНе проверено: индексация и позиции, качество текста, верность фактов, скорость у реальных людей, внешние упоминания.")
    if a.json:
        with open(a.json, "w", encoding="utf-8") as fh:
            json.dump(dict(root=root, access=access, site=site, sitemap=len(urls), pages=res), fh, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
