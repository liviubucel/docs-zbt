"""Add all imported guides to the draft Fern site without modifying production."""
from pathlib import Path
import yaml
root=Path(__file__).resolve().parents[1]
docs=root/"fern"
config=docs/"docs.yml"
cfg=yaml.safe_load(config.read_text())
def title(path):
    return yaml.safe_load(path.read_text().split("---",2)[1])["title"]
def entries(directory,lang):
    result=[]
    if (directory/"index.mdx").exists():
        p=directory/"index.mdx"
        result.append({"page":title(p),"slug":"index","path":"./"+p.relative_to(docs).as_posix()})
    for p in sorted(directory.glob("*.mdx")):
        if p.name=="index.mdx":continue
        result.append({"page":title(p),"slug":p.stem,"path":"./"+p.relative_to(docs).as_posix()})
    names={"product":"Product guides" if lang=="en" else "Ghiduri de produs","developers":"Developer reference — upstream, not enabled" if lang=="en" else "Referințe pentru dezvoltatori — upstream","deployment":"Deployment reference — subject to verification" if lang=="en" else "Referințe de implementare"}
    dirs=sorted((p for p in directory.iterdir() if p.is_dir()),key=lambda p:({"product":0,"developers":1,"deployment":2,"getting-started":0}.get(p.name,3),p.name))
    for p in dirs:
        sub=entries(p,lang)
        if sub:result.append({"section":names.get(p.name,p.name.replace("-"," ").title()),"slug":p.name,"contents":sub})
    return result
for lang in ("ro","en"):
    sect=next(s for s in cfg["navigation"] if s.get("slug")==lang)
    path=docs/"pages"/lang/"compliance-reference"
    imported={"section":"ZebraByte Compliance","slug":"compliance-reference","contents":entries(path,lang)}
    old=[x for x in sect["contents"] if x.get("slug")!="compliance-reference" and not str(x.get("path","")).endswith(("/compliance.mdx","/compliance-workflows.mdx"))]
    sect["contents"]=old[:2]+[imported]+old[2:]
config.write_text("# yaml-language-server: $schema=https://schema.buildwithfern.dev/docs-yml.json\n"+yaml.safe_dump(cfg,allow_unicode=True,sort_keys=False,width=150))
