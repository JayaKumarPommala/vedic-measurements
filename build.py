"""Build a fully static, searchable edition. Run with Python 3, lxml and Pandoc."""
import hashlib, os, re, shutil, subprocess, runpy
from pathlib import Path
from html import escape
from lxml import html,etree
out=Path('dist')
out.mkdir(exist_ok=True)
(out/".nojekyll").touch()
shutil.copytree('static',out,dirs_exist_ok=True)
for f in ('study.md','Ujjain_Shadow.py','Ujjain_Shadow.png'):
    shutil.copy(f,out)
runpy.run_path('art.py')
source=Path('study.md').read_text()
assert 'chatgpt.com/library' not in source and 'sandbox:' not in source
doc=html.fromstring(subprocess.run(['pandoc','-f','gfm+tex_math_dollars','--mathml','--wrap=none','--no-highlight','-t','html5'],input=source.replace(r'_{\rm noon}',r'_{\mathrm{noon}}'),text=True,check=True,capture_output=True).stdout)
assert source.count('$$')%2==0
assert len(doc.xpath('//math'))==source.count('$$')//2
def txt(el):return el.text_content().strip()
def raw(el):return html.tostring(el,encoding='unicode',with_tail=False)
def label(el):return re.sub(r'^(?:Appendix [A-C]|\d+(?:\.\d+)?)\.? ','',txt(el))
def icon(k):return '<svg class="icon" aria-hidden="true"><use href="#i-'+k+'"/></svg>'
def a(url,name):return f'<a href="#{url}">{escape(name)}</a>'
# Attach the existing Markdown identifiers to their actual headings.
for e in doc.xpath('./p[a[@id]]'):
    h=e.getnext()
    assert h.tag in ('h2','h3','h4')
    h.set('id',e[0].get('id'))
    doc.remove(e)
for b in doc.xpath('.//blockquote'):
    if re.search('[ऀ-ॿ]',txt(b)):
        b.set('lang','sa')
        after=b.getnext()
        if after is not None and after.tag=='p' and after.find('em') is not None:after.set('class','iast')
for e in doc.xpath('.//a[starts-with(@href,"https://")]'):
    e.set('rel','noopener noreferrer');e.set('target','_blank')
toc=doc.xpath('./h2[@id="contents"]')[0]
groups=[]
for t in toc.itersiblings():
    if t.tag=='h2':break
    if t.tag=='p' and t.find('strong') is not None and txt(t)!='Appendices':
        parts=txt(t).split('. ',1)
        if len(parts)==2:groups.append((parts[0],parts[1],[]))
    if t.tag=='table':
        for row in t.xpath('.//tbody/tr'):
            tag=row.find('td/a').get('href')[1:]
            if tag not in ['sanskrit','calendar','methods']:groups[-1][2].append(tag)
chapters=[ch for _,_,g in groups for ch in g]
assert len(chapters)==15 and len(set(chapters))==15
pages={}
key=None
for e in doc:
    if e.tag=='h2':
        key=e.get('id')
        if key=='contents':key=None
        else:pages[key]=[e,[]]
    elif key and e.tag!='hr':
        if e.tag=='p' and (e.xpath('./a[@href="#contents"]') or key=="calendar" and e.xpath('./a[@href="#m01"]') and txt(e).startswith("Jan") or re.match(r'^[IV]+\. ',txt(e))):continue
        pages[key][1].append(e)
def title(k):return label(pages[k][0])
def readtime(k):return f'{max(1,round(sum(len(txt(e).split()) for e in pages[k][1])/190))} min'
home=[]
side=[a('contents','Table of contents'),a('overview','Main findings')]
for part,g,keys in groups:
    home.append(f'<section class="part"><div><span class="cap">Part {part}</span><h3>{escape(g)}</h3></div><div class="rows">')
    side.append(f'<div class="sidegroup">Part {part}</div>')
    for k in keys:
        n=chapters.index(k)+1
        sub=''.join(a(e.get('id'),txt(e)) for e in pages[k][1] if e.tag=='h3')
        time=readtime(k)
        home.append(f'<div class="row"><a href="#{k}"><span class="num">{n:02}</span><strong>{escape(title(k))}</strong><small>{time}</small></a><button class="expand" aria-label="Sections of chapter {n}" aria-controls="sub{n}" aria-expanded="false"></button></div><div class="sub" id="sub{n}" hidden>{sub}</div>')
        side.append(a(k,str(n)+'. '+title(k)))
    home.append('</div></section>')
side.append('<div class="sidegroup">Appendices</div>')
extras={'sanskrit':'Sanskrit texts','calendar':'Ujjain calendar','methods':'Methods & sources'}
for k,t in extras.items():side.append(a(k,t))
articles=[]
for i,(k,(heading,els)) in enumerate(pages.items()):
    cap='Chapter '+str(chapters.index(k)+1).zfill(2)+'  /  '+readtime(k)+' read' if k in chapters else 'Study overview' if k=='overview' else txt(heading).split('.')[0]
    articles.append(f'<article data-page="{k}" id="{k}" tabindex="-1"><div class="cap">{cap}</div><h1>{escape(title(k))}</h1>')
    for e in els:
        s=raw(e)
        if e.tag=='table':
            if k=='length' and e.xpath('preceding-sibling::h3[1][starts-with(@id, "pi-")]'):
                e.set('class','comparison')
                headers=[txt(c) for c in e.xpath('./thead/tr/th')]
                for row in e.xpath('./tbody/tr'):
                    assert len(row)==len(headers)
                    for cell,name in zip(row,headers):
                        cell.set('data-label',name)
                s=raw(e)
            s='<div class="scroll" tabindex="0" role="region" aria-label="Scrollable table">'+s+'</div>'
        elif e.tag=='p' and e.find('math') is not None:s='<div class="formula">'+s+'</div>'
        if k=='calendar' and e.tag=='p' and e==els[0]:
            s+='<figure><a href="Ujjain_Shadow.png"><img loading="lazy" src="Ujjain_Shadow.png" alt="2026 modeled displacement of the Ujjain shadow at noon and crossings during daylight"></a></figure><div class="months">'+''.join(a(f'm{j+1:02}',n) for j,n in enumerate('Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()))+'</div>'
        if k=='sanskrit' and e==els[0]:s+='<button class="primary" data-search="sanskrit">'+icon('search')+' Search 66 readings</button>'
        if k=='sanskrit' and e.tag=='h4':
            s='<div class="back">'+a('source-index','Sanskrit index')+'</div>'+s
        articles.append(s)
    nav=list(pages)
    def step(j,sign):
        dest=nav[j] if 0<=j<len(nav) else 'contents'
        name=title(dest) if dest!='contents' else 'Table of contents'
        return f'<a href="#{dest}"><small>{sign}</small>{escape(name)}</a>'
    articles.append('<div class="steps">'+step(i-1,'Previous')+step(i+1,'Next')+'</div></article>')
tpl=Path('template.html').read_text()
# Refresh the stylesheet and reader script when their contents change.
css_version=hashlib.sha256((out/'style.css').read_bytes()).hexdigest()[:12]
tpl=tpl.replace('href="style.css"',f'href="style.css?v={css_version}"')
sha=os.environ.get('GITHUB_SHA','')
if re.fullmatch('[0-9a-f]{40}',sha):
    tpl=tpl.replace('</title>',f'</title>\n<meta name="revision" content="{sha}">')
js_version=hashlib.sha256((out/'reader.js').read_bytes()).hexdigest()[:12]
tpl=tpl.replace('src="reader.js"',f'src="reader.js?v={js_version}"')
for token,value in [('CHAPTERS',home),('SIDEBAR',side),('READER',articles)]:
    tpl=tpl.replace('<!--'+token+'-->','\n'.join(value))
(out/'index.html').write_text(tpl)
tree=html.fromstring(tpl)
ids=tree.xpath('//@id')
assert len(ids)==len(set(ids)),[i for i in ids if ids.count(i)>1]
anchors={v[1:] for v in tree.xpath('//a[starts-with(@href,"#")]/@href')}
assert anchors<=set(ids),anchors-set(ids)
assert set(re.findall(r'<a id="([^"]+)"',source))<=set(ids)
for x in tree.xpath('//a/@href|//img/@src|//script/@src|//link/@href'):
    if not x.startswith(('https:','http:','#')):assert (out/x.split('?',1)[0]).is_file(),x
assert len(tree.xpath('//article[@id="calendar"]//tbody/tr'))==365
assert len(tree.xpath('//article[@id="calendar"]//a[@href="#m12"]'))==1
assert len(tree.xpath('//article[@id="sanskrit"]/h4'))==66
assert len(tree.xpath('//blockquote'))==len(doc.xpath('//blockquote'))
print('Verified',len(anchors),'internal targets, 15 chapters, 66 readings, 365 days and all display equations.')

