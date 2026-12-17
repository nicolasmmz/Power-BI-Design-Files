import json, sys, os, glob, re
from jsonschema import Draft7Validator
from referencing import Registry, Resource

ROOT = sys.argv[1]  # schemas repo root (contains fabric/)
OUT = sys.argv[2]
PREFIX = "https://developer.microsoft.com/json-schemas/"

def retrieve(uri):
    path = os.path.join(ROOT, uri.replace(PREFIX, ""))
    with open(path) as f:
        return Resource.from_contents(json.load(f))

reg = Registry(retrieve=retrieve)
bad = 0
for p in sorted(glob.glob(OUT + "/**/*", recursive=True)) + glob.glob(OUT + "/**/.platform", recursive=True):
    if os.path.isdir(p) or p.endswith(".tmdl") or "BaseThemes" in p or p.endswith(".gitignore") or p.endswith(".md"):
        continue
    doc = json.load(open(p))
    sid = doc.get("$schema")
    if not sid:
        continue
    schema = retrieve(sid).contents
    errs = list(Draft7Validator(schema, registry=reg).iter_errors(doc))
    rel = p.replace(OUT, "")
    if errs:
        bad += 1
        print("FAIL", rel)
        for e in errs[:8]:
            print("   ", list(e.absolute_path), e.message[:300])
    else:
        print("ok  ", rel)
print("failures:", bad)
