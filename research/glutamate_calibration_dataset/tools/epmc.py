"""Small read-only helper for the literature work: search Europe PMC, fetch an abstract or open-access full text, and print
sentences that contain numbers near given keywords. It never writes outside /tmp/qpr_cache and prints only what the source says.
Usage:
  python epmc.py search "query" [n]
  python epmc.py abs PMID_or_DOI
  python epmc.py full PMCID "regex" [width]
"""
from __future__ import annotations
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path
CACHE = Path("/tmp/qpr_cache")
CACHE.mkdir(exist_ok=True)
BASE = "https://www.ebi.ac.uk/europepmc/webservices/rest"


def _get(url: str) -> str:
    key = CACHE / (re.sub(r"[^A-Za-z0-9]", "_", url)[-180:])
    if key.exists():
        return key.read_text()
    req = urllib.request.Request(url, headers={"User-Agent": "NeuroAdapt-research/1.0"})
    txt = urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "replace")
    key.write_text(txt)
    return txt


def search(q: str, n: int = 8):
    url = f"{BASE}/search?query={urllib.parse.quote(q)}&resultType=core&format=json&pageSize={n}"
    d = json.loads(_get(url))
    out = []
    for r in d.get("resultList", {}).get("result", []):
        out.append(dict(au=(r.get("authorString") or "")[:30], id=r.get("pmid") or r.get("id"), pmcid=r.get("pmcid"), doi=r.get("doi"), year=r.get("pubYear"), title=r.get("title", "")[:110],
                        journal=r.get("journalTitle"), oa=r.get("isOpenAccess"), cited=r.get("citedByCount"), type=(r.get("pubTypeList") or {}).get("pubType")))
    return out


def abstract(ident: str):
    q = f"EXT_ID:{ident}" if ident.isdigit() else f"DOI:{ident}"
    d = json.loads(_get(f"{BASE}/search?query={urllib.parse.quote(q)}&resultType=core&format=json"))
    r = d["resultList"]["result"][0]
    return dict(title=r.get("title"), authors=r.get("authorString", "")[:120], journal=r.get("journalTitle"), year=r.get("pubYear"), doi=r.get("doi"), pmid=r.get("pmid"),
                pmcid=r.get("pmcid"), oa=r.get("isOpenAccess"), abstract=re.sub("<[^>]+>", "", r.get("abstractText", "") or "NO ABSTRACT"))


def fulltext(pmcid: str) -> str:
    xml = _get(f"{BASE}/{pmcid}/fullTextXML")
    xml = re.sub(r"<xref[^>]*>.*?</xref>", "", xml)
    txt = re.sub(r"<[^>]+>", " ", xml)
    return re.sub(r"\s+", " ", txt)


def snippets(pmcid: str, rx: str, width: int = 260, maxn: int = 8):
    t = fulltext(pmcid)
    out = []
    for m in re.finditer(rx, t, flags=re.I):
        out.append(t[max(0, m.start() - width): m.end() + width])
        if len(out) >= maxn:
            break
    return out


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "search":
        for r in search(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 8):
            print(r)
    elif cmd == "abs":
        a = abstract(sys.argv[2])
        print({k: v for k, v in a.items() if k != "abstract"})
        print(a["abstract"])
    elif cmd == "full":
        for s in snippets(sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 260):
            print("...", s, "...\n")


def pmcpage_text(pmcid: str) -> str:
    """Plain text of the PMC article page (works for articles that Europe PMC does not serve as XML). Read-only."""
    import html
    h = _get(f"https://pmc.ncbi.nlm.nih.gov/articles/{pmcid}/")
    h = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", h, flags=re.S)
    t = html.unescape(re.sub(r"<[^>]+>", " ", h))
    t = re.sub(r"\s+", " ", t)
    i = t.find("References 1.")
    return t[:i] if i > 0 else t


def snip_any(pmcid: str, rx: str, width: int = 220, maxn: int = 4) -> list:
    try:
        t = fulltext(pmcid)
    except Exception:
        t = pmcpage_text(pmcid)
    out = []
    last = -10**9
    for m in re.finditer(rx, t, flags=re.I):
        if m.start() - last < width:
            continue
        out.append(t[max(0, m.start() - width): m.end() + width])
        last = m.start()
        if len(out) >= maxn:
            break
    return out
