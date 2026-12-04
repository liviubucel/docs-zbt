import re, json, subprocess, hashlib, shutil, html
from pathlib import Path
from collections import Counter
import yaml
root=Path('fern'); source=Path('../upstream/src/content/docs/docs'); manifest=json.loads(Path('migration/coverage.json').read_text())
local=Path.home()/'.local/zbt-wix-release-312'
assert manifest['source']['commit']=='2ce094544a736eebb9db266c63a20fdc21684bee'
assert not root.exists()
(root/'pages').mkdir(parents=True)
shutil.copytree('migration/fern-foundation/assets',root/'assets')
(root/'fern.config.json').write_text(json.dumps({'organization':'zebrabyte','version':'5.240.0'},indent=2)+'\n')
paths={e['path'] for e in manifest['entries'] if e['kind']=='page'}
def url(p):
    return '/'+p.removesuffix('.mdx').removesuffix('/index') if p!='index.mdx' else '/overview'
def pathlink(m):
    raw=m[0]; x=m[1]; anchor=m[2] or ''
    for p in [x+'.mdx',x+'/index.mdx']:
        if p in paths: return url(p)+anchor
    if x=='': return '/overview'+anchor
    return raw
def attrs(t):
    return dict(re.findall(r'([\w-]+)\s*=\s*"([^"]*)"',t,re.S))
def title(s):return re.sub(r'\bProbo\b','ZebraByte',s)
def writepage(e):
    p=e['path']; f=source/p
    raw=f.read_bytes() if e['source']=='upstream' else subprocess.check_output(['git','-C',str(local),'show',manifest['historical']['commit']+':src/content/docs/docs/'+p])
    assert hashlib.sha256(raw).hexdigest()==e['sha256'],p
    s=raw.decode(); fm=re.match(r'\A---\s*\n(.*?)\n---\s*\n',s,re.S); assert fm,p
    meta=yaml.safe_load(fm[1]); body=s[fm.end():]
    diagrams={}
    # Protect fenced examples and inline code; never rewrite executable identifiers.
    blocks=[]
    def hold(m):
        blocks.append(m[0]);return f'ZZZFERNPROTECTED{len(blocks)-1}ZZZ'
    body=re.sub(r'(?ms)^[ \t]*(\x60{3,}|~{3,})[^\n]*\n.*?^[ \t]*\1[ \t]*$',hold,body)
    for name,rel in re.findall(r'^import\s+(\w+)\s+from\s+["\x27]([^"\x27]+\.mermaid)\?raw["\x27]\s*;?\s*$',body,re.M):
        d=str((Path(p).parent/rel))
        entry=next((r for r in manifest['entries'] if r['path']==d),None)
        if entry:
            diagram=(source/d).read_text() if (source/d).exists() else subprocess.check_output(['git','-C',str(local),'show',manifest['historical']['commit']+':src/content/docs/docs/'+d]).decode()
            diagrams[name]=diagram
    body=re.sub(r'^import [^\n]*(?:\n[^;\n]*?)*? from ["\x27][^"\x27]+["\x27];[ \t]*$', '', body, flags=re.M)
    body=re.sub(r'^import [^\n]*$', '', body,flags=re.M)
    def linkcard(m):
        a=attrs(m[0]); return '\n\n- ['+a.get('title','Related documentation')+']('+a.get('href','#')+')'+(' — '+a['description'] if a.get('description') else '')+'\n\n'
    body=re.sub(r'<LinkCard\b[^>]*?/>',linkcard,body,flags=re.S)
    def diagram(m):
        name=re.search(r'chart=\{(\w+)\}',m[0]); a=attrs(m[0]); d=diagrams.get(name[1] if name else '')
        if not d: return '\n\n> Diagram requires source review: '+a.get('caption','')+'\n\n'
        block='\n\n'+('> '+a['caption']+'\n\n' if a.get('caption') else '')+'\x60\x60\x60mermaid\n'+d.rstrip()+'\n\x60\x60\x60\n\n'
        return hold(re.match(r'[\s\S]*',block))
    body=re.sub(r'<MermaidDiagram\b[^>]*?/>',diagram,body,flags=re.S)
    def screenshot(m):
        a=attrs(m[0]);return '\n\n> Screenshot to replace with ZebraByte capture: '+a.get('alt','Illustration')+' (source: \x60'+a.get('src','unresolved')+'\x60).\n\n'
    body=re.sub(r'<DocImage\b[^>]*?/>',screenshot,body,flags=re.S)
    body=re.sub(r'<Badge\b[^>]*?/>',lambda m:'**'+attrs(m[0]).get('text','Status')+'**',body,flags=re.S)
    body=re.sub(r'<(?:TabItem|AccordionStep)\b[^>]*>',lambda m:'\n\n**'+attrs(m[0]).get('label',attrs(m[0]).get('title','Option'))+'**\n\n',body)
    body=re.sub(r'<Aside\b[^>]*>',lambda m:'\n\n**'+attrs(m[0]).get('title',attrs(m[0]).get('type','Note').capitalize())+'**\n\n',body)
    body=re.sub(r'</?(?:CardGrid|Steps|Tabs|TabItem|PageTabs|AccordionSteps|AccordionStep|Aside|GlossaryTable)\b[^>]*>','\n',body)
    body=re.sub(r'^:::([a-z]+)(?:\[([^\]]+)\])?[ \t]*$',lambda m:'\n**'+(m[2] or m[1].capitalize())+'**\n',body,flags=re.M)
    body=re.sub(r'^:::[ \t]*$','',body,flags=re.M)
    # Glossary HTML table is flattened without losing descriptions and links.
    body=re.sub(r'<tr\b[^>]*>\s*<td>(.*?)</td>\s*<td>(.*?)</td>\s*</tr>',lambda m:'\n\n**'+re.sub(r'\s+',' ',m[1]).strip()+'**\n\n'+re.sub(r'\s+',' ',m[2]).strip()+'\n',body,flags=re.S)
    body=re.sub(r'<a\s+href="([^"]+)"[^>]*>(.*?)</a>',r'[\2](\1)',body,flags=re.S)
    body=body.replace('{" "}',' ')
    body=re.sub(r'</?(?:div|span|table|thead|tbody|tr|td|th)\b[^>]*>','',body)
    def markdown_link(m):
        suffix=m[1] or ''; anchor=m[2] or ''
        for candidate in [suffix+'.mdx',suffix+'/index.mdx']:
            if candidate in paths:return '('+url(candidate)+anchor+')'
        if not suffix:return '(/overview'+anchor+')'
        return m[0]
    body=re.sub(r'\(/docs(?:/([^)\s#]*))?(#[^)\s]*)?\)',markdown_link,body)
    # Replace only prose brand tokens; don't modify URLs, inline code, or fenced blocks.
    body=re.sub(r'(\x60+[^\n]*?\x60+|https?://[^\s<>)]+)',hold,body)
    body=title(body)
    body=re.sub(r'ZZZFERNPROTECTED(\d+)ZZZ',lambda m:blocks[int(m[1])],body)
    new={'title':title(str(meta.get('title',Path(p).stem))),'description':title(str(meta.get('description',''))),'slug':url(p).lstrip('/')}
    warning='> **Migration review — not a published ZebraByte feature reference.** Adapted from upstream documentation. Product availability, examples, endpoints, screenshots and operational claims must be verified against ZebraByte before publication.\n\n'
    if e['source']=='historical':warning+='> **Historical source:** this page no longer appears in the current upstream tree. Determine whether to retain, replace or retire it.\n\n'
    dst=root/'pages'/p;dst.parent.mkdir(parents=True,exist_ok=True)
    dst.write_text('---\n'+yaml.safe_dump(new,allow_unicode=True,sort_keys=False)+'---\n\n'+warning+body.strip()+'\n')
    return {'page':new['title'],'path':'./pages/'+p}
navtree={}
for e in manifest['entries']:
    p=e['path']
    if e['kind']=='diagram':
        raw=(source/p).read_bytes() if (source/p).exists() else subprocess.check_output(['git','-C',str(local),'show',manifest['historical']['commit']+':src/content/docs/docs/'+p])
        assert hashlib.sha256(raw).hexdigest()==e['sha256']
        dst=root/'assets'/'diagrams'/p;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(raw);continue
    node=navtree
    for seg in Path(p).parts[:-1]:node=node.setdefault(seg,{})
    node[Path(p).name]=writepage(e)
def contents(node):
    rows=[]
    for k,v in sorted(node.items(),key=lambda kv:(0 if kv[0]=='index.mdx' else 1,kv[0])):
        if k.endswith('.mdx'):rows.append(v)
        else:rows.append({'section':k.replace('-',' ').title(),'contents':contents(v)})
    return rows
cfg={'instances':[{'url':'zebrabyte.docs.buildwithfern.com'}],'title':'ZebraByte Documentation','logo':{'light':'./assets/zbt-light.svg','dark':'./assets/zbt-dark.svg','href':'https://www.zebrabyte.ro/'},'favicon':'./assets/favicon.svg','colors':{'accent-primary':{'light':'#15803D','dark':'#07C983'}},'navigation':contents(navtree)}
(root/'docs.yml').write_text(yaml.safe_dump(cfg,allow_unicode=True,sort_keys=False,width=120))
print(json.dumps({'pages':len(list((root/'pages').rglob('*.mdx'))),'diagrams':len(list((root/'assets'/'diagrams').rglob('*.mermaid'))),'manifest':len(manifest['entries'])}))


# Preserve editorial source separately; it is not a customer guide.
p=root/'pages/product/access-review/_api-key-template.mdx'
target=Path('migration/editorial-templates/_api-key-template.mdx')
target.parent.mkdir(exist_ok=True,parents=True)
p.rename(target)
def remove_template(rows):
    for row in rows[:]:
        if row.get('path')=='./pages/product/access-review/_api-key-template.mdx':rows.remove(row)
        elif 'contents' in row:remove_template(row['contents'])
remove_template(cfg['navigation'])
(root/'docs.yml').write_text(yaml.safe_dump(cfg,allow_unicode=True,sort_keys=False,width=120))
p=root/'pages/product/notifications.mdx'
def video_review(m):
    a=re.search(r'aria-label="([^"]*)"',m[0]); sources=re.findall(r'src="([^"]*)"',m[0]);return '\n\n> Video to replace with a ZebraByte recording: '+(a[1] if a else 'Workflow demonstration')+' (source files: '+', '.join(chr(96)+x+chr(96) for x in sources)+').\n\n'
s,n=re.subn(r'<video\b[\s\S]*?</video>',video_review,p.read_text());assert n==2;p.write_text(s)
