import re, unicodedata, json
TEX = "/home/user/amin_gouda/paper_v7.3/IJFM_SUBMISSION_LATEX/manuscript_ijfm_cas_sc.tex"
MD = "/home/user/amin_gouda/paper_v7.3/MANUSCRIPT_IJFM_v7.3.md"
BIB = "/home/user/amin_gouda/paper_v7.3/IJFM_SUBMISSION_LATEX/references.bib"
def norm(s):
    s = unicodedata.normalize("NFKD", s); s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z]", "", s.lower())
md = open(MD, encoding="utf-8").read()
keys = re.findall(r"@\w+\{([^,]+),", open(BIB, encoding="utf-8").read())
# candidate rendered citations in md: "Name et al., 2021" | "Name and Name, 2021" | "Name, 2021"
cands = set(re.findall(r"((?:de )?[A-Z][A-Za-zÀ-ÿğç'’\- ]*?(?: et al\.| and [A-Z][A-Za-zÀ-ÿ'’\- ]+?)?, (?:19|20)\d\d[a-z]?)", md))
cands |= set(a + ", " + y for a, y in re.findall(r"((?:de )?[A-Z][A-Za-zÀ-ÿğç'’\- ]*?(?: et al\.| and [A-Z][A-Za-zÀ-ÿ'’\- ]+?)?) \(((?:19|20)\d\d[a-z]?)\)", md))
cm = {}
for k in keys:
    m = re.match(r"(.+?)(\d{4}[a-z]?)$", k)
    if not m: continue
    name, yr = m.group(1), m.group(2)
    hits = [c for c in cands if c.endswith(yr) and norm(c.split(",")[0].split(" et al")[0].split(" and ")[0]).startswith(norm(name)[:6])]
    hits = sorted(set(h.strip() for h in hits), key=len)
    if hits: cm[k] = hits[0]
missing = [k for k in keys if k not in cm]
json.dump(cm, open("/tmp/claude-0/s/062788710400/scratchpad/v8/text/citemap.json", "w"), ensure_ascii=False, indent=0)
print(len(keys), "keys;", len(cm), "mapped; missing:", missing)
for k in ["ISO2024", "EFSA2021", "BlancoMiguez2023", "deSantAnna2025", "ArraizFernandez2026", "Bokulich2013", "Topcuoglu2020", "Foxx2025", "Salter2014", "OSullivan2015"]:
    print(k, "->", cm.get(k))
