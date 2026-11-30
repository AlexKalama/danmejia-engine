"""set_default.py <index.html> <var_id> <value-or-@file>: write a variable's default into data-composition-variables
(so `check`, preview and the sample render use it). Escapes ' for the single-quoted attribute."""
import html, json, re, sys
p, vid, val = sys.argv[1:4]
if val.startswith("@"): val = open(val[1:]).read().strip()
s = open(p).read()
m = re.search(r"data-composition-variables='(.*?)'>", s, re.S)
decl = json.loads(html.unescape(m.group(1)))
for d in decl:
    if d["id"] == vid: d["default"] = type(d["default"])(val) if not isinstance(d["default"], str) else val
txt = "[\n    " + ",\n    ".join(json.dumps(d, ensure_ascii=False) for d in decl) + "\n  ]"
s = s[:m.start(1)] + txt.replace("'", "&#39;") + s[m.end(1):]
open(p, "w").write(s); print("set", vid)
