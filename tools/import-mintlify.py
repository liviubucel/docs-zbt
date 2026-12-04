from pathlib import Path
import re, json, shutil, yaml, os
root=Path(__file__).resolve().parents[1]
os.chdir(root)
fern=Path('fern')
cfg=yaml.safe_load((fern/'docs.yml').read_text())
shutil.copytree(fern/'assets/probo-docs',Path('images/probo-docs'),dirs_exist_ok=True)
routes={}
for lang in ('ro','en'):
 for f in (fern/'pages'/lang).rglob('*.mdx'):
  rel=f.relative_to(fern/'pages')
  if 'compliance-reference' in rel.parts:
   dest=Path(str(rel).replace('compliance-reference','compliance',1))
   routes['/'+str(rel.with_suffix(''))]='/'+str(dest.with_suffix(''))
  else:
   dest=Path(lang)/f.name
   if f.stem=='introduction':dest=Path(lang)/'index.mdx'
   routes['/'+lang+'/'+{'introduction':'introducere' if lang=='ro' else 'introduction','cybersecurity':'managed-cybersecurity','hosting':'managed-hosting','developers':'api-and-integrations','account-support':'acces-si-suport' if lang=='ro' else 'account-and-support'}.get(f.stem,f.stem)]='/'+str(dest.with_suffix(''))
  dest.parent.mkdir(parents=True,exist_ok=True)
  s=f.read_text()
  s=re.sub(r'(?m)^layout: (?:overview|custom|guide|page)\s*$', '',s)
  s=re.sub(r'(?m)^hide-(?:toc|feedback|nav-links):.*$', '',s)
  s=s.replace('<CardGroup','<Columns').replace('</CardGroup>','</Columns>')
  s=re.sub(r'<Callout intent="([^"]+)"[^>]*>',lambda m:'<'+{'warning':'Warning','error':'Danger','tip':'Tip','note':'Note','info':'Info'}.get(m[1],'Info')+'>',s)
  # closing callouts need the same element as their nearest opening
  stack=[]
  def close(m):
   if m[0]=='</Callout>':return '</'+(stack.pop() if stack else 'Info')+'>'
   stack.append(m[1]);return m[0]
  s=re.sub(r'<(Warning|Danger|Tip|Note|Info)>|</Callout>',close,s)
  s=re.sub(r'(?:\.\./)+assets/probo-docs/','/images/probo-docs/',s)
  s=re.sub(r'<video\b([^>]*)>',lambda m:'<video'+m[1].replace('class=','className=').replace('playsinline','playsInline')+'>',s)
  dest.write_text(s)
# Rewrite all internal links only outside fenced code.
for lang in ('ro','en'):
 for f in Path(lang).rglob('*.mdx'):
  s=f.read_text(); parts=re.split(r'(?ms)(^```[^\n]*\n.*?^```[ \t]*$)',s)
  for i in range(0,len(parts),2):
   t=parts[i]
   t=re.sub(r'/(ro|en)/compliance-reference/',r'/\1/compliance/',t)
   for a,b in sorted(routes.items(),key=lambda x:-len(x[0])):
    t=re.sub(re.escape(a)+r'(?=[#)"\s])',lambda m:b,t)
   t=t.replace('](/contact)','](https://www.zebrabyte.ro/)').replace('](/pricing)','](https://www.zebrabyte.ro/)')
   parts[i]=t
  f.write_text(''.join(parts))
def entry(x):
 if 'page' in x:
  rel=Path(x['path'].removeprefix('./pages/'))
  target=str(rel.with_suffix('')).replace('compliance-reference','compliance',1)
  return target
 return {'group':x['section'].replace(' — upstream, not enabled',' (upstream)').replace(' — subject to verification',' (upstream)'), 'expanded':False,'pages':[entry(y) for y in x['contents']]}
def groups(lang):
 sec=next(t for t in cfg['navigation'] if t['tab']==lang)
 ref=next(x for x in sec['layout'] if x.get('slug')=='compliance-reference')
 return [entry(x) for x in ref['contents']]
languages=[]
for lang in ('ro','en'):
 ro=lang=='ro'
 ref=groups(lang)
 product=[x for x in ref if isinstance(x,dict) and x['group'] in ('Product guides','Ghiduri de produs')]
 tech=[x for x in ref if isinstance(x,dict) and x not in product]
 tabs=[
 {'tab':'Acasă' if ro else 'Home','groups':[{'group':'Începe aici' if ro else 'Start here','pages':[lang+'/index',lang+'/account-support']}]},
 {'tab':'Compliance','groups':[{'group':'Prezentare' if ro else 'Overview','pages':[lang+'/compliance/index']}]+product},
 {'tab':'Cybersecurity','groups':[{'group':'Managed Cybersecurity','pages':[lang+'/cybersecurity']}]},
 {'tab':'Hosting','groups':[{'group':'Managed Hosting','pages':[lang+'/hosting']}]},
 {'tab':'Resurse' if ro else 'Resources','groups':[{'group':'Informații' if ro else 'Information','pages':[lang+'/developers',lang+'/enterprise',lang+'/releases',lang+'/legal-notices']}]+tech}
 ]
 languages.append({'language':lang,'tabs':tabs})
c={'$schema':'https://mintlify.com/docs.json','theme':'maple','name':'ZebraByte Documentation','description':'Product documentation for ZebraByte Compliance, Cybersecurity and Hosting.','colors':{'primary':'#087443','light':'#51DDA0','dark':'#075D38'},'logo':{'light':'/images/zbt-negru.svg','dark':'/images/zbt-alb.svg'},'favicon':'/images/iconZebraByte.png','fonts':{'family':'Inter'},'icons':{'library':'lucide'},'appearance':{'default':'system','strict':False},'background':{'color':{'light':'#FFFFFF','dark':'#101114'}},'navigation':{'languages':languages},'navbar':{'links':[{'label':'Website','href':'https://www.zebrabyte.ro/'},{'label':'Support','href':'https://help.zebrabyte.ro/'}],'primary':{'type':'button','label':'Customer portal','href':'https://portal.zebrabyte.ro/'}},'contextual':{'options':['copy','view','chatgpt','claude','mcp']},'footer':{'links':[{'header':'ZebraByte','items':[{'label':'Website','href':'https://www.zebrabyte.ro/'},{'label':'Compliance','href':'https://app.zebrabyte.ro/'}]},{'header':'Support','items':[{'label':'Help centre','href':'https://help.zebrabyte.ro/'},{'label':'Service status','href':'https://zbtstatus.com/'}]},{'header':'Legal','items':[{'label':'Open-source notices','href':'/en/legal-notices'}]}]}}
Path('docs.json').write_text(json.dumps(c,indent=2,ensure_ascii=False)+'\n')
print('Imported EN',len(list(Path('en/compliance').rglob('*.mdx'))),'RO',len(list(Path('ro/compliance').rglob('*.mdx'))))
