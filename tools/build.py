#!/usr/bin/env python3
"""build the hub and one page per tool, from tools/tools.json.

no dependencies, no framework. run it after you change tools.json, a readme
or tools/post.css:

    python3 tools/build.py

it reads from github, at build time, the created date of every repo, the date
of its newest commit and the tag and date of its newest release, and bakes them
into the pages. the pages make no api call in the browser.

it writes the pages into the folder root and the same pages into public/,
which is the folder the site serves.
"""

import datetime
import html
import json
import re
import shutil
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://saintmarzi-repos.freebuff.site"
ICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'"
        "%3E%3Crect width='64' height='64' rx='13' fill='%232c2c2c'/%3E%3Ctext x='32' y='45' "
        "text-anchor='middle' font-family='Helvetica,Arial,sans-serif' font-size='42' "
        "font-weight='600' fill='%23fff'%3Es%3C/text%3E%3C/svg%3E")
MONTHS = ("jan", "feb", "mar", "apr", "may", "jun",
          "jul", "aug", "sep", "oct", "nov", "dec")


# ---------------------------------------------------------------- github

def _get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "saintmarzi-repos-build"})
    with urllib.request.urlopen(req, timeout=20) as res:
        return json.load(res)


def github_dates(repo):
    """created date of the repo, date of the newest commit of its default branch."""
    try:
        meta = _get("https://api.github.com/repos/" + repo)
        created = (meta.get("created_at") or "")[:10]
        branch = meta.get("default_branch") or "main"
        commits = _get("https://api.github.com/repos/%s/commits?sha=%s&per_page=1"
                       % (repo, branch))
        edited = (commits[0]["commit"]["committer"]["date"] or "")[:10]
        return created, edited
    except Exception as error:
        # no date, no guess. a date that is already stored stays as it is.
        print("  no dates for %s: %s" % (repo, error))
        return None, None


def github_release(repo):
    """tag and date of the newest release, without the v."""
    try:
        data = _get("https://api.github.com/repos/" + repo + "/releases/latest")
        tag = (data.get("tag_name") or "").lstrip("v")
        day = (data.get("published_at") or "")[:10]
        return tag, day
    except Exception as error:
        print("  no release for %s: %s" % (repo, error))
        return None, None


def refresh(tools):
    """fill created, edited, version and released from github. never guess."""
    changed = False
    for tool in tools:
        if not tool.get("repo"):
            continue
        created, edited = github_dates(tool["repo"])
        if created is not None and tool.get("created", "") != created:
            tool["created"] = created
            changed = True
        if edited is not None and tool.get("edited", "") != edited:
            tool["edited"] = edited
            changed = True
        # a tool that lists its own files keeps the version it names in
        # tools.json, so the line and the links never point at two versions.
        if tool.get("download") and not tool.get("downloads"):
            version, day = github_release(tool["repo"])
            if version is not None and tool.get("version", "") != version:
                tool["version"] = version
                changed = True
            if day is not None and tool.get("released", "") != day:
                tool["released"] = day
                changed = True
    return changed


def day_text(iso):
    """2026-12-12 becomes 12 dec 2026."""
    if not iso:
        return ""
    try:
        d = datetime.date.fromisoformat(iso)
    except ValueError:
        return ""
    return "%d %s %d" % (d.day, MONTHS[d.month - 1], d.year)


# ---------------------------------------------------------------- markdown

def _resolve(url, repo):
    """turn a relative readme link into a link on github."""
    url = url.strip()
    if re.match(r"^[a-z]+:", url) or url.startswith("#") or url.startswith("//"):
        return url
    return "https://github.com/%s/blob/HEAD/%s" % (repo, url.lstrip("./"))


def _resolve_image(url, repo):
    url = url.strip()
    if re.match(r"^[a-z]+:", url) or url.startswith("//"):
        return url
    return "https://raw.githubusercontent.com/%s/HEAD/%s" % (repo, url.lstrip("./"))


def _bold_italic(s):
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![\w*])\*([^*\s][^*]*?)\*(?![\w*])", r"<em>\1</em>", s)
    return s


def _inline(text, repo):
    """inline markdown on one run of text. html in the source stays inert."""
    tokens = []

    def hold(chunk):
        tokens.append(chunk)
        return "\x00%d\x00" % (len(tokens) - 1)

    def code_span(m):
        return hold("<code>" + html.escape(m.group(1), quote=False) + "</code>")

    def image(m):
        alt, url = m.group(1), m.group(2)
        return hold('<img src="%s" alt="%s">' % (
            html.escape(_resolve_image(url, repo), quote=True),
            html.escape(alt, quote=True)))

    def link(m):
        label, url = m.group(1), m.group(2)
        return hold('<a href="%s">%s</a>' % (
            html.escape(_resolve(url, repo), quote=True),
            _bold_italic(html.escape(label, quote=False))))

    text = re.sub(r"`([^`]+)`", code_span, text)
    text = re.sub(r"!\[([^\]]*)\]\(([^)\s]+)\)", image, text)
    text = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, text)
    text = html.escape(text, quote=False)
    text = _bold_italic(text)

    def autolink(m):
        url = m.group(0)
        tail = ""
        while url and url[-1] in ".,;:)":
            tail = url[-1] + tail
            url = url[:-1]
        return '<a href="%s">%s</a>%s' % (url, url, tail)

    text = re.sub(r"https?://[^\s<\x00]+", autolink, text)

    def restore(m):
        return tokens[int(m.group(1))]
    return re.sub(r"\x00(\d+)\x00", restore, text)


LIST_ITEM = re.compile(r"^\s*([-*+]|\d+\.)\s+")


def markdown(text, repo):
    """render the readme to html. headings, lists, tables, code, links."""
    lines = text.replace("\r\n", "\n").split("\n")
    out = []
    i = 0
    first_block = True

    def is_block_start(line):
        return (not line.strip()
                or line.startswith("```")
                or re.match(r"^#{1,6}\s", line)
                or LIST_ITEM.match(line)
                or re.match(r"^(-{3,}|\*{3,}|_{3,})$", line.strip())
                or line.lstrip().startswith("|"))

    while i < len(lines):
        line = lines[i]

        if not line.strip():
            i += 1
            continue

        if line.startswith("```"):
            lang = line[3:].strip()
            i += 1
            block = []
            while i < len(lines) and not lines[i].startswith("```"):
                block.append(lines[i])
                i += 1
            i += 1
            cls = ' class="language-%s"' % html.escape(lang, quote=True) if lang else ""
            out.append("<pre><code%s>%s</code></pre>" % (
                cls, html.escape("\n".join(block), quote=False)))
            first_block = False
            continue

        heading = re.match(r"^(#{1,6})\s+(.*?)\s*#*$", line)
        if heading:
            level = len(heading.group(1))
            label = _inline(heading.group(2), repo)
            # the readme title repeats the tool name, which the page already shows
            if not (level == 1 and first_block):
                tag = "h2" if level <= 2 else ("h3" if level == 3 else "h4")
                out.append("<%s>%s</%s>" % (tag, label, tag))
            i += 1
            first_block = False
            continue

        if re.match(r"^(-{3,}|\*{3,}|_{3,})$", line.strip()):
            out.append("<hr>")
            i += 1
            first_block = False
            continue

        if line.lstrip().startswith("|") and i + 1 < len(lines) and \
                re.match(r"^\s*\|[\s:|-]+\|\s*$", lines[i + 1]):
            def cells(row):
                return [c.strip() for c in row.strip().strip("|").split("|")]
            head = cells(line)
            i += 2
            rows = []
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                rows.append(cells(lines[i]))
                i += 1
            out.append("<table>")
            out.append("<thead><tr>" + "".join(
                "<th>%s</th>" % _inline(c, repo) for c in head) + "</tr></thead>")
            out.append("<tbody>")
            for row in rows:
                out.append("<tr>" + "".join(
                    "<td>%s</td>" % _inline(c, repo) for c in row) + "</tr>")
            out.append("</tbody></table>")
            first_block = False
            continue

        if LIST_ITEM.match(line):
            ordered = bool(re.match(r"^\s*\d+\.\s+", line))
            items = []
            while i < len(lines):
                m = LIST_ITEM.match(lines[i])
                if not m or bool(re.match(r"^\s*\d+\.\s+", lines[i])) != ordered:
                    break
                item = [lines[i][m.end():].strip()]
                i += 1
                while i < len(lines) and lines[i].strip() and \
                        not LIST_ITEM.match(lines[i]) and \
                        lines[i].startswith((" ", "\t")) and \
                        not lines[i].lstrip().startswith("|"):
                    item.append(lines[i].strip())
                    i += 1
                items.append(" ".join(item))
                if i < len(lines) and not lines[i].strip():
                    j = i
                    while j < len(lines) and not lines[j].strip():
                        j += 1
                    if j < len(lines) and LIST_ITEM.match(lines[j]) and \
                            bool(re.match(r"^\s*\d+\.\s+", lines[j])) == ordered:
                        i = j
                        continue
                    break
            tag = "ol" if ordered else "ul"
            out.append("<%s>" % tag)
            for item in items:
                out.append("<li>%s</li>" % _inline(item, repo))
            out.append("</%s>" % tag)
            first_block = False
            continue

        para = [line.strip()]
        i += 1
        while i < len(lines) and not is_block_start(lines[i]):
            para.append(lines[i].strip())
            i += 1
        out.append("<p>%s</p>" % _inline(" ".join(para), repo))
        first_block = False

    return "\n".join(out)


# ---------------------------------------------------------------- pages

HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>@TITLE@</title>
<meta name="description" content="@DESC@">
<link rel="canonical" href="@URL@">
<link rel="icon" href="@ICON@">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta property="og:type" content="website">
<meta property="og:site_name" content="saint marzi">
<meta property="og:title" content="@TITLE@">
<meta property="og:description" content="@DESC@">
<meta property="og:url" content="@URL@">
<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="@TITLE@">
<meta name="twitter:description" content="@DESC@">
<meta name="theme-color" content="#0e0e0e" media="(prefers-color-scheme: dark)">
<meta name="theme-color" content="#f4f4f2" media="(prefers-color-scheme: light)">
<style>
@CSS@
</style>
</head>
<body>
"""

HUB = """<div class="wrap">
  <header class="top">
    <a class="brand" href="https://saintmarzi.freebuff.site">saint marzi</a>
    <p class="tagline">programs &amp; plugins</p>
  </header>
  <div class="sortbar">
    <label class="sortlab" for="sort">sort</label>
    <span class="sel">
      <select id="sort">
        <option value="new">newest first</option>
        <option value="old">oldest first</option>
        <option value="edited" selected>last edited</option>
        <option value="az">a&ndash;z</option>
        <option value="za">z&ndash;a</option>
      </select>
      <span class="caret" aria-hidden="true"></span>
    </span>
  </div>
  <main id="list">
@ROWS@
  </main>
@FOOT@
</div>
<script>
(function(){
  var s = document.getElementById("sort"), l = document.getElementById("list");
  var rows = [].slice.call(l.querySelectorAll(".row"));
  function key(r, k){ return r.getAttribute("data-" + k) || ""; }
  s.addEventListener("change", function(){
    var v = s.value, byName = v === "az" || v === "za", k = (v === "new" || v === "old") ? "created" : "edited";
    rows.sort(function(a, b){
      var x, y;
      if (byName) {
        x = key(a, "name").toLowerCase(); y = key(b, "name").toLowerCase();
        if (x === y) return 0;
        return (x < y ? -1 : 1) * (v === "az" ? 1 : -1);
      }
      x = key(a, k); y = key(b, k);
      if (!x) return 1;
      if (!y) return -1;
      if (x === y) return 0;
      return (x < y ? -1 : 1) * (v === "old" ? 1 : -1);
    });
    rows.forEach(function(r){ l.appendChild(r); });
  });
})();
</script>
</body>
</html>
"""

ROW = """    <article class="row" data-name="@NAME@" data-created="@CREATED@" data-edited="@EDITED@">
      <a class="thumb" href="/@SLUG@"><picture><source media="(prefers-color-scheme: light)" srcset="/@PREVIEWL@"><img src="/@PREVIEW@" width="120" height="75" alt="preview of @NAME@"></picture></a>
      <div class="rmain">
        <h2 class="rname"><a href="/@SLUG@">@NAME@</a></h2>
        <p class="rline">@LINE@</p>
@DATES@
        <p class="rlinks">@LINKS@</p>
      </div>
    </article>
"""

TOOL = """<div class="wide">
  <div id="post">
    <div class="toprow">
      <a class="alltools" href="/">&#8592; all tools</a>
      <a class="back" href="https://saintmarzi.freebuff.site">saint marzi</a>
    </div>
    <header class="apphead">
      <div class="ident">
        <img class="appicon" src="/@ICONFILE@" width="64" height="64" alt="@NAME@ icon">
        <div class="idtext">
          <h1>@NAME@</h1>
          <p class="pline">@LINE@</p>
@VERSION@
        </div>
      </div>
      <div class="act">
@DOWNLOAD@
@SMALL@
@DATES@
      </div>
    </header>

@DETAIL@
    <section id="readme" class="sect readme">
      <p class="label">readme</p>
@README@
    </section>
@FOOT@
  </div>
</div>
@METER@
@GALLERYJS@
</body>
</html>
"""

GALLERY = """    <div class="detail">
      <figure class="gallery">
        <picture class="bigwrap">
          <source id="shotLight" media="(prefers-color-scheme: light)" srcset="/@SRCL@">
          <img class="big" id="shot" src="/@SRC@" width="900" height="563" alt="@ALT@">
        </picture>
        <div class="thumbs" id="thumbs" role="group" aria-label="pictures">
@THUMBS@
        </div>
        <figcaption>@LINE@</figcaption>
      </figure>
      <ol class="features">
@FEATURES@
      </ol>
    </div>
"""

GALLERY_PLAIN = """    <div class="detail plain">
      <ol class="features">
@FEATURES@
      </ol>
    </div>
"""

THUMB = """          <button class="thumb@ON@" type="button" data-src="/@SRC@" data-src-l="/@SRCL@" data-alt="@ALT@" aria-label="picture @N@"><picture><source media="(prefers-color-scheme: light)" srcset="/@THUMBL@"><img src="/@THUMB@" width="120" height="75" alt=""></picture></button>"""

FEATURE = """        <li><span class="fnum">@N@</span><div><h3>@TITLE@</h3><p>@TEXT@</p></div></li>"""

GALLERYJS = """<script>
(function(){
  var big = document.getElementById("shot"), lit = document.getElementById("shotLight");
  var t = [].slice.call(document.querySelectorAll(".thumbs .thumb"));
  if (!big || !t.length) return;
  var i = 0;
  function show(n){
    i = (n + t.length) % t.length;
    big.src = t[i].getAttribute("data-src");
    big.alt = t[i].getAttribute("data-alt");
    if (lit) lit.srcset = t[i].getAttribute("data-src-l") || t[i].getAttribute("data-src");
    t.forEach(function(b, k){ b.classList.toggle("is-on", k === i); });
  }
  t.forEach(function(b, k){ b.addEventListener("click", function(){ show(k); }); });
  document.addEventListener("keydown", function(e){
    if (e.key !== "ArrowLeft" && e.key !== "ArrowRight") return;
    var a = document.activeElement;
    if (a && /^(INPUT|SELECT|TEXTAREA)$/.test(a.tagName)) return;
    e.preventDefault();
    show(i + (e.key === "ArrowRight" ? 1 : -1));
  });
})();
</script>
"""

DOWNLOAD = """        <div class="actions">
          <button class="uselink" id="useOnline" type="button">use online</button>
          <div class="dlwrap">
            <div class="split">
              <a class="splitmain" id="dlMain" href="https://github.com/renderdrx-cmd/saintmeter-native/releases/latest">download for windows</a>
              <button class="splitarrow" id="dlMore" type="button" aria-expanded="false" aria-controls="dlMenu" aria-label="all downloads"><span aria-hidden="true">&#9662;</span></button>
            </div>
            <div class="dlmenu hide" id="dlMenu"></div>
          </div>
        </div>
"""

DOWNLOAD_PLAIN = """        <div class="actions">
          <div class="dlwrap">
            <div class="split">
              <a class="splitmain" id="dlMain" href="https://github.com/@REPO@/releases/latest">download for windows</a>
              <button class="splitarrow" id="dlMore" type="button" aria-expanded="false" aria-controls="dlMenu" aria-label="all downloads"><span aria-hidden="true">&#9662;</span></button>
            </div>
            <div class="dlmenu hide" id="dlMenu"></div>
          </div>
        </div>
"""

FOOT = """    <footer class="foot">
      <a href="https://www.instagram.com/saint.marzi/" target="_blank" rel="noopener noreferrer">instagram</a>
      <span class="sep" aria-hidden="true">&middot;</span>
      <a href="/privacy">privacy</a>
      <span class="sep" aria-hidden="true">&middot;</span>
      <a href="/terms">terms</a>
      <span class="sep" aria-hidden="true">&middot;</span>
      <a href="/accessibility">accessibility</a>
    </footer>
"""


def fill(template, **values):
    out = template
    for key, value in values.items():
        out = out.replace("@%s@" % key, value)
    return out


def page(title, desc, url, css, body):
    head = fill(HEAD, TITLE=html.escape(title, quote=True),
                DESC=html.escape(desc, quote=True),
                URL=html.escape(url, quote=True),
                ICON=ICON, CSS=css)
    return head + body


def dates_html(tool, indent):
    """created and last edited, in small grey type. a missing date is left out."""
    parts = []
    if tool.get("created"):
        parts.append("created " + html.escape(tool["created"]))
    if tool.get("edited"):
        parts.append("last edited " + html.escape(tool["edited"]))
    if not parts:
        return ""
    return '%s<p class="rdates">%s</p>' % (indent, " &middot; ".join(parts))


def tool_links(tool, prefix):
    """the quiet links under a row. only the links the tool really has."""
    links = ['<a href="%s#readme">readme</a>' % prefix]
    if tool.get("repo"):
        links.append('<a href="https://github.com/%s">github</a>' % tool["repo"])
    if tool.get("download"):
        links.append('<a href="%s#download">download</a>' % prefix)
    return "\n          ".join(links)


def newest_first(tools):
    """the default order: last edited, newest first, a missing date last."""
    return sorted(tools, key=lambda t: (t.get("edited") or "", t.get("created") or ""),
                  reverse=True)


def features_html(tool):
    items = []
    for i, feature in enumerate(tool.get("features") or [], 1):
        items.append(fill(FEATURE, N="%02d" % i,
                          TITLE=html.escape(feature["title"]),
                          TEXT=html.escape(feature["text"])))
    return "\n".join(items)


def detail_html(tool):
    """the gallery on the left, the feature list on the right."""
    shots = tool.get("shots") or []
    features = features_html(tool)
    if not shots:
        return fill(GALLERY_PLAIN, FEATURES=features) if features else ""
    thumbs = []
    for n, shot in enumerate(shots, 1):
        thumbs.append(fill(THUMB,
                           ON=" is-on" if n == 1 else "",
                           SRC=html.escape(shot["src"], quote=True),
                           SRCL=html.escape(shot.get("src_light") or shot["src"], quote=True),
                           THUMB=html.escape(shot["thumb"], quote=True),
                           THUMBL=html.escape(shot.get("thumb_light") or shot["thumb"], quote=True),
                           ALT=html.escape(shot["alt"], quote=True),
                           N=str(n)))
    inner = fill(GALLERY,
                 SRC=html.escape(shots[0]["src"], quote=True),
                 SRCL=html.escape(shots[0].get("src_light") or shots[0]["src"], quote=True),
                 ALT=html.escape(shots[0]["alt"], quote=True),
                 THUMBS="\n".join(thumbs),
                 LINE=html.escape(tool["line"]),
                 FEATURES=features)
    return inner


def small_buttons(tool):
    if not tool.get("repo"):
        return ""
    rows = [
        '<a class="sbtn" href="https://github.com/%s">github</a>' % tool["repo"],
    ]
    if tool.get("download"):
        rows.append('<a class="sbtn" href="https://github.com/%s/releases">releases</a>'
                    % tool["repo"])
    return '        <div class="smallrow">\n          %s\n        </div>' % "\n          ".join(rows)


def version_html(tool):
    parts = []
    if tool.get("version"):
        parts.append("version " + html.escape(tool["version"]))
    if tool.get("released"):
        parts.append(html.escape(day_text(tool["released"]) or tool["released"]))
    if not parts:
        return ""
    return '          <p class="meta">%s</p>' % " &middot; ".join(parts)


def build():
    tools_path = ROOT / "tools" / "tools.json"
    tools = json.loads(tools_path.read_text(encoding="utf-8"))
    if refresh(tools):
        tools_path.write_text(json.dumps(tools, indent=2, ensure_ascii=False) + "\n",
                              encoding="utf-8")

    css = (ROOT / "tools" / "post.css").read_text(encoding="utf-8")
    meter = (ROOT / "tools" / "meter.html").read_text(encoding="utf-8")
    # a tool with a download and no online version gets the small download
    # script: the same buttons, without the meter behind them.
    plain = (ROOT / "tools" / "download.html").read_text(encoding="utf-8")
    # the note about an unsigned build is a per tool choice: tools.json asks for
    # it with "unsignedNote": true. no key, no note.
    note_css = (ROOT / "tools" / "note.css").read_text(encoding="utf-8")
    note_html = (ROOT / "tools" / "note.html").read_text(encoding="utf-8")

    # the hub
    rows = []
    for tool in newest_first(tools):
        rows.append(fill(ROW,
                         SLUG=tool["slug"],
                         NAME=html.escape(tool["name"]),
                         LINE=html.escape(tool["line"]),
                         PREVIEW=html.escape(tool["preview"], quote=True),
                         PREVIEWL=html.escape(tool.get("preview_light") or tool["preview"], quote=True),
                         CREATED=html.escape(tool.get("created") or "", quote=True),
                         EDITED=html.escape(tool.get("edited") or "", quote=True),
                         DATES=dates_html(tool, "        "),
                         LINKS=tool_links(tool, "/%s" % tool["slug"])))
    hub_body = fill(HUB, ROWS="\n".join(rows), FOOT=FOOT.rstrip("\n"))
    hub = page("saint marzi — programs & plugins",
               "programs and plugins by saint marzi: saintmeter, a loudness meter, "
               "saintphonecheck, the mix from the daw on your phone, and saintclip, "
               "a clipping tool for windows.",
               SITE + "/", css, hub_body)

    # one page per tool
    pages = []
    for tool in tools:
        readme = (ROOT / tool["readme"]).read_text(encoding="utf-8")
        repo = tool.get("repo") or ""
        unsigned_note = bool(tool.get("unsignedNote"))
        tool_css = css + ("\n" + note_css if unsigned_note else "")
        if tool.get("online"):
            download_block, script = DOWNLOAD, meter
        elif tool.get("download"):
            download_block = fill(DOWNLOAD_PLAIN, REPO=tool.get("repo") or "")
            script = fill(plain, REPO=tool.get("repo") or "",
                          FILES=json.dumps(tool.get("downloads") or [], ensure_ascii=False),
                          NAME=tool["name"], VERSION=tool.get("version") or "",
                          NOTE=note_html if unsigned_note else "")
        else:
            download_block, script = "", ""
        body = fill(TOOL,
                    SLUG=tool["slug"],
                    NAME=html.escape(tool["name"]),
                    LINE=html.escape(tool["line"]),
                    ICONFILE=html.escape(tool.get("icon") or tool["preview"], quote=True),
                    VERSION=version_html(tool),
                    DOWNLOAD=download_block,
                    SMALL=small_buttons(tool),
                    DATES=dates_html(tool, "          "),
                    DETAIL=detail_html(tool),
                    README=markdown(readme, repo),
                    FOOT=FOOT,
                    METER=script,
                    GALLERYJS=GALLERYJS if tool.get("shots") else "")
        pages.append((tool, page(
            "%s — %s" % (tool["name"], tool["line"]),
            "%s: %s. readme, github and download." % (tool["name"], tool["line"]),
            SITE + "/%s" % tool["slug"], tool_css, body)))

    (ROOT / "index.html").write_text(hub, encoding="utf-8")
    (ROOT / "public" / "index.html").write_text(hub, encoding="utf-8")
    for tool, text in pages:
        for base in (ROOT, ROOT / "public"):
            folder = base / tool["slug"]
            folder.mkdir(exist_ok=True)
            (folder / "index.html").write_text(text, encoding="utf-8")

    # the pages that do not change with the data
    for folder in ("privacy", "terms", "accessibility"):
        for src in (ROOT / folder).glob("*.html"):
            shutil.copy2(src, ROOT / "public" / folder / src.name)
    shutil.copy2(ROOT / "404.html", ROOT / "public" / "404.html")

    # the sitemap follows the tool list
    edited = [t.get("edited") or t.get("created") or "" for t in tools]
    hub_day = max(edited) if edited else ""
    urls = [(SITE + "/", hub_day, "1.0")]
    urls += [(SITE + "/%s" % t["slug"], t.get("edited") or t.get("created") or "",
              "0.8") for t in tools]
    entries = "\n".join(
        "  <url>\n    <loc>%s</loc>\n    <lastmod>%s</lastmod>\n"
        "    <changefreq>monthly</changefreq>\n    <priority>%s</priority>\n  </url>"
        % (loc, day, prio) for loc, day, prio in urls if day)
    (ROOT / "public" / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        "%s\n</urlset>\n" % entries, encoding="utf-8")

    for tool, _ in pages:
        print("  /%s/  %6d b  created %s  edited %s  v%s %s" % (
            tool["slug"], (ROOT / "public" / tool["slug"] / "index.html").stat().st_size,
            tool.get("created") or "-", tool.get("edited") or "-",
            tool.get("version") or "-", tool.get("released") or "-"))
    print("  /      %6d b" % (ROOT / "public" / "index.html").stat().st_size)


if __name__ == "__main__":
    build()
