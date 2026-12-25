#!/usr/bin/env python3
"""SEO / GEO block for the Kino page.

Reads the song list (tracks), the videos and the synced lyrics (LRC) straight from index.html and writes,
between <!--seo:…--> markers, everything search engines and AI crawlers need without running JavaScript:
  - JSON-LD (WebSite, MusicGroup with tracks, VideoObjects) in <head>
  - the song list pre-rendered into <ul id="list"> (the player script re-renders the same markup)
  - all lyrics as plain text (visually hidden, readable by screen readers and crawlers)
plus sitemap.xml and llms.txt in the repo root.

Run after changing songs, videos or lyrics:  python3 tools/seo.py
Public texts never name Liv's origin or an album.
"""
import json, re, html, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://livhaibara.com/"
INDEX = ROOT / "index.html"
s = INDEX.read_text(encoding="utf8")

DESC = ("Liv Haibara is a virtual singer-songwriter whose voice, look and music videos are created with ai. "
        "her songs are about growing up, falling apart and getting back up.")
SAME_AS = ["https://www.youtube.com/@LivHaibara", "https://instagram.com/livhaibara", "https://open.spotify.com/artist/2YwkUSfIEphwkiw4DEV4Xy", "https://music.apple.com/us/artist/liv-haibara/6850327063", "https://music.amazon.de/artists/B0HX69C6KT/liv-haibara", "https://link.deezer.com/s/35kJtyClgADqCu5Z0cODc", "https://music.youtube.com/channel/UCyN1_lPSwvFYfKbuVHLG92g"]
# YouTube videos linked from the page: id, title, description, thumbnail, upload date
VIDEOS = [
    ("5grffrXqHL8", "kitsune", "Video for kitsune by Liv Haibara.", SITE + "img/v-kitsune.jpg", "2026-12-25"),
    ("roPny9lefkg", "low battery", "Video for low battery by Liv Haibara.", SITE + "img/dance.jpg", "2026-12-16"),
    ("BuKVDAEpF24", "lighthouse (dance version)", "Dance version of lighthouse by Liv Haibara.", SITE + "img/v-pier-dance.jpg", "2026-12-21"),
    ("mlbh4p1RkFc", "first snow", "Music video for first snow by Liv Haibara.", SITE + "img/first-snow.jpg", "2026-12-16"),
    ("7mJeiP_wJI0", "lighthouse (music video)", "Music video for lighthouse by Liv Haibara.", SITE + "img/v-lighthouse.jpg", "2026-12-21"),
]

# ---- read songs and lyrics from the page
tr = re.search(r"const tracks=\[(.*?)\n\];", s, re.S).group(1)
tracks = [dict(t=m[1], d=m[2], sp=m[3], am=m[4]) for m in re.finditer(r'\{t:"([^"]+)",d:"([^"]+)"(?:,sp:"([^"]+)",am:"([^"]+)")?', tr)]
lrc = json.loads(re.search(r"const LRC=(\{.*?\});\n", s, re.S).group(1))
slug = lambda t: re.sub(r"\s+", "-", t.lower())
iso = lambda d: "PT%dM%02dS" % tuple(int(x) for x in d.split(":"))

def block(name, content):
    global s
    pat = re.compile(r"<!--seo:%s-->.*?<!--/seo:%s-->" % (name, name), re.S)
    assert pat.search(s), "marker missing: " + name
    s = pat.sub(lambda m: "<!--seo:%s-->%s<!--/seo:%s-->" % (name, content, name), s, count=1)

# ---- JSON-LD
liv = {"@id": SITE + "#liv"}
graph = [
    {"@type": "WebSite", "@id": SITE + "#website", "url": SITE, "name": "Liv Haibara", "inLanguage": "en", "publisher": liv},
    {"@type": "MusicGroup", "@id": SITE + "#liv", "name": "Liv Haibara", "alternateName": "ハイバラ", "url": SITE,
     "description": DESC, "image": SITE + "brand/og-a.jpg", "sameAs": SAME_AS,
     "track": {"@type": "ItemList", "numberOfItems": len(tracks), "itemListElement": [
         {"@type": "ListItem", "position": n + 1, "item": {"@type": "MusicRecording", "name": t["t"],
          "duration": iso(t["d"]), "url": SITE + "#" + slug(t["t"]), "byArtist": liv,
          **({"sameAs": [t["sp"], t["am"]]} if t.get("sp") else {})}} for n, t in enumerate(tracks)]}},
] + [
    {"@type": "VideoObject", "name": "Liv Haibara – " + title, "description": desc, "thumbnailUrl": thumb,
     "uploadDate": date, "embedUrl": "https://www.youtube-nocookie.com/embed/" + yt,
     "url": "https://www.youtube.com/watch?v=" + yt, "creator": liv} for yt, title, desc, thumb, date in VIDEOS
]
ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":"))
block("ld", '\n<script type="application/ld+json">%s</script>\n' % ld)

# ---- song list, same markup as the player script renders
block("list", "".join(
    '<li><button data-n="%d"><span class="th"><i></i><span class="eq"><i></i><i></i><i></i></span></span>'
    '<span class="t">%s</span><span class="d" id="d%d">%s</span></button></li>' % (n, html.escape(t["t"]), n, t["d"])
    for n, t in enumerate(tracks)))

# ---- lyrics as text
out = ['\n<div class="vh" id="lyrics"><h2>Lyrics</h2>']
for t in tracks:
    ev = lrc.get(t["t"], [])
    if not ev: continue
    lines = []
    for e in ev:
        if e[1]: lines.append(html.escape(e[1]) + (" " + html.escape(e[2]) if len(e) > 2 and e[2] and len(e) < 4 else ""))
        elif len(e) > 2: lines.append(html.escape(e[2]))
    out.append('<h3>%s</h3><p>%s</p>' % (html.escape(t["t"]), "<br>".join(lines)))
out.append("</div>\n")
block("lyrics", "".join(out))
INDEX.write_text(s, encoding="utf8")

# ---- sitemap.xml and llms.txt
(ROOT / "sitemap.xml").write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    "  <url><loc>%s</loc></url>\n</urlset>\n" % SITE, encoding="utf8")
llms = ["# Liv Haibara", "", "> " + DESC, "",
        "Liv Haibara is a virtual artist: vocals, visuals and videos are made with ai, the stories she sings about are human. "
        "Official website: %s" % SITE, "", "## Songs", ""]
llms += ["- [%s](%s#%s): song by Liv Haibara, %s, with synced lyrics on the website%s" % (t["t"], SITE, slug(t["t"]), t["d"],
          " · [spotify](%s) · [apple music](%s)" % (t["sp"], t["am"]) if t.get("sp") else "") for t in tracks]
llms += ["", "## Videos", ""]
llms += ["- [%s](https://www.youtube.com/watch?v=%s): %s" % (title, yt, desc) for yt, title, desc, _, _ in VIDEOS]
# the "how Liv came alive" section of the page, as plain text
how = re.search(r'<section class="how".*?</section>', s, re.S).group(0)
paras = [html.unescape(re.sub(r"<[^>]+>", "", p)).strip() for p in re.findall(r'<p(?: class="k")?>(.*?)</p>', how, re.S)]
llms += ["", "## How Liv came alive", ""] + [x for p in paras for x in (p, "")]
llms += ["## Listen", "", "- [Spotify](%s)" % SAME_AS[2], "- [Apple Music](%s)" % SAME_AS[3], "- [Amazon Music](%s)" % SAME_AS[4],
         "- [Deezer](%s)" % SAME_AS[5], "- [YouTube Music](%s)" % SAME_AS[6], "- [All platforms](https://artist.link/livhaibara)", "",
         "## Profiles", "", "- [YouTube](%s): music videos and songs" % SAME_AS[0], "- [Instagram](%s): @livhaibara" % SAME_AS[1],
         "", "## Contact", "", "- hello@livhaibara.com", ""]
(ROOT / "llms.txt").write_text("\n".join(llms), encoding="utf8")
print("ok:", [t["t"] for t in tracks])
