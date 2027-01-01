"""Extract matrix.json from the markdown of the CCRU Pandemonium page: python3 extract.py page.md > matrix.json"""
import json, re, sys
t = open(sys.argv[1]).read()
t = t[t.index("Mesh-00"):t.index("**Decadence**")]
t = re.sub(r"<br>", " ", t).replace("\\", "").replace("**", "")
t = re.sub(r"\s+", " ", t)
rows = []
for chunk in re.split(r"(?=Mesh-\d\d)", t):
    if not chunk.startswith("Mesh-"): continue
    mesh = int(chunk[5:7])
    name = re.match(r"Mesh-\d\d[:.]? *([A-Z][a-z]+(?: Mur)?)", chunk).group(1)
    hi, lo = map(int, re.search(r"Net[- ]Span (\d)::(\d)", chunk).groups())
    pitch = re.search(r"Pitch (Null|Ana ?-\d|Cth ?-\d)", chunk).group(1)
    cls = re.search(r"(Chronodemon|Amphidemon|Xenodemon)", chunk).group(1)
    gates = {}
    for verb, tail in re.findall(r"([Cc]licks|Ciphers?|Haunts) ((?:Gt-\d+(?:, )?)+)", chunk):
        gates.setdefault(verb.rstrip("s").lower(), []).extend(int(g) for g in re.findall(r"Gt-(\d+)", tail))
    rites = [r for r in re.findall(r"Rt-[123]:\[(\d+)\]", chunk)]
    rows.append({"mesh": mesh, "name": name, "net_span": [hi, lo], "pitch": pitch, "class": cls, "gates": gates, "rites": rites})
json.dump({"source": "http://ccru.net/digithype/pandemonium.htm", "demons": rows}, sys.stdout, indent=1)
