"""Reproducible English port of pinned MIT upstream; candidate pages require preview QA."""
from pathlib import Path
import re, json, shutil, html, yaml

root = Path(__file__).resolve().parents[1]
source = root / "upstream/probo-docs"
target = root / "fern/pages/en/compliance-reference"
assets = root / "fern/assets/probo-docs"
shutil.copytree(root / "upstream/probo-assets", assets, dirs_exist_ok=True)
pages = {}
for f in sorted(source.rglob("*.mdx")):
    raw = f.read_text()
    m = re.match(r"\A---\s*\n(.*?)\n---\s*\n",raw,re.S)
    if not m: raise ValueError(f"No frontmatter: {f}")
    fm = yaml.safe_load(m[1])
    if fm.get("draft") or f.name.startswith("_"): continue
    rel = f.relative_to(source)
    slug = str(rel.with_suffix(""))
    route = "/en/compliance-reference/" + slug
    original = "/docs/" + slug
    if rel.stem == "index": original = original.removesuffix("/index")
    pages[original] = (f,rel,route,fm,raw[m.end():])

def attr(s,key,default=""):
    m=re.search(r'\b'+key+r'\s*=\s*"([^"]*)"',s,re.S)
    return html.unescape(m[1]) if m else default

def brand(s):
    # Preserve code and literal URLs: they identify the real upstream protocol.
    parts=re.split(r'(`[^`\n]+`|https?://[^\s<>"\)]+)',s)
    for i in range(0,len(parts),2):
        parts[i]=re.sub(r'\bProbo Cloud\b','ZebraByte Compliance Cloud',parts[i])
        parts[i]=re.sub(r'\bProbo\b','ZebraByte Compliance',parts[i])
        parts[i]=parts[i].replace('ZebraByte Compliance is an open-source','ZebraByte Compliance is based on an open-source')
        parts[i]=parts[i].replace('ZebraByte Compliance is open source.','ZebraByte Compliance is based on open-source software.')
    return "".join(parts)

def rewrite_link(path):
    if path in ("/contact","/pricing"): return "https://www.zebrabyte.ro/"
    if path in pages: return pages[path][2]
    if path.rstrip("/") in pages: return pages[path.rstrip("/")][2]
    if path in ("/docs","/docs/"): return pages["/docs"][2]
    return path

def convert(f,rel,body):
    diagrams={}
    for m in re.finditer(r'^import\s+(\w+)\s+from\s+"([^"]+\.mermaid)\?raw";',body,re.M):
        diagrams[m[1]]=(f.parent/m[2]).read_text()
    blocks=[]
    def stash(m):
        blocks.append(m[0]); return f"@@ZBT_FENCE_{len(blocks)-1}@@"
    body=re.sub(r'^(`{3,}|~{3,})[^\n]*\n.*?^\1[ \t]*$',stash,body,flags=re.M|re.S)
    body=re.sub(r'^import\s+[^;]+?\s+from\s+["\'][^"\']+["\'];\s*$',"",body,flags=re.M)
    # Astro presentation components become portable Markdown/Fern components.
    body=re.sub(r'<LinkCard\b([^>]*?)/>',lambda m: '- **['+attr(m[1],"title")+']('+rewrite_link(attr(m[1],"href"))+')** — '+attr(m[1],"description"),body,flags=re.S)
    body=re.sub(r'</?(?:CardGrid|Steps|PageTabs|Tabs|AccordionSteps|GlossaryTable)\b[^>]*>','',body)
    body=re.sub(r'<TabItem\b([^>]*)>',lambda m:'\n### '+attr(m[1],"label")+'\n',body)
    body=body.replace('</TabItem>','')
    body=re.sub(r'<AccordionStep\b([^>]*)>',lambda m:'\n### '+attr(m[1],"title")+'\n',body).replace('</AccordionStep>','')
    body=re.sub(r'<Badge\b([^>]*?)/>',lambda m:attr(m[1],"text"),body,flags=re.S)
    def image(m):
        path=attr(m[1],"src")
        if path.startswith('/docs/'):
            import os
            path=os.path.relpath(assets/path.removeprefix('/docs/'),(target/rel).parent)
        return '!['+attr(m[1],"alt")+']('+path+')'
    body=re.sub(r'<DocImage\b([^>]*?)/>',image,body,flags=re.S)
    def mermaid(m):
        var=re.search(r'chart=\{(\w+)\}',m[1])
        if not var or var[1] not in diagrams: return m[0]
        caption=attr(m[1],"caption")
        return '\n'+caption+'\n\n```mermaid\n'+diagrams[var[1]].strip()+'\n```\n'
    body=re.sub(r'<MermaidDiagram\b([^>]*?)/>',mermaid,body,flags=re.S)
    body=re.sub(r'<Aside\b([^>]*)>',lambda m:'<Callout intent="'+{"caution":"warning","danger":"error","tip":"tip","note":"note"}.get(attr(m[1],"type"),"info")+'"'+(' title="'+attr(m[1],"title")+'"' if attr(m[1],"title") else '')+'>',body).replace('</Aside>','</Callout>')
    body=re.sub(r'^:::(note|tip|caution|danger|info|warning)(?:\[([^\]]+)\])?\s*$',lambda m:'<Callout intent="'+{"caution":"warning","danger":"error"}.get(m[1],m[1])+'"'+(' title="'+m[2]+'"' if m[2] else '')+'>',body,flags=re.M)
    body=re.sub(r'^:::\s*$','</Callout>',body,flags=re.M)
    body=re.sub(r'</?div\b[^>]*>','',body)
    body=re.sub(r'\{" "\}',' ',body)
    # Preserve original source media files and resolve relative image paths.
    import os
    def asset_link(m):
        p=assets/m[1].removeprefix('/docs/')
        return os.path.relpath(p,(target/rel).parent) if p.exists() else m[1]
    body=re.sub(r'(/docs/(?:access-review|notifications|compliance-portal)/[^\s"<>\)]+\.(?:webp|png|mp4|webm))',asset_link,body)
    body=re.sub(r'(?<=\()(/docs(?:/[A-Za-z0-9_./-]+)?)(?=[#\)])',lambda m:rewrite_link(m[1]),body)
    body=re.sub(r'(?<=href=")(/docs(?:/[A-Za-z0-9_./-]+)?)(?=[#"])',lambda m:rewrite_link(m[1]),body)
    body=brand(body)
    for i,b in enumerate(blocks): body=body.replace(f"@@ZBT_FENCE_{i}@@",b)
    return body.strip()+"\n"

manifest=[]
for original,(f,rel,route,fm,body) in pages.items():
    dest=target/rel
    dest.parent.mkdir(parents=True,exist_ok=True)
    header={k:brand(str(fm[k])) for k in ("title","description") if k in fm}
    dest.write_text("---\n"+yaml.safe_dump(header,allow_unicode=True,sort_keys=False)+"---\n\n"+convert(f,rel,body))
    manifest.append({"source":str(rel),"original_route":original,"candidate_route":route,"title":header.get("title","")})
(root/"upstream/fern-import-manifest.json").write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+"\n")
print("Converted",len(manifest),"English candidate pages; source templates excluded from display.")
