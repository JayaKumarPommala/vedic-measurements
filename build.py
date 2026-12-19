"""Build a fully static, searchable edition. Run with Python 3, lxml and Pandoc."""
import hashlib, os, re, shutil, subprocess, runpy
from pathlib import Path
from manuscript import prepare_leaves
from html import escape
from lxml import html,etree
out=Path('dist')
out.mkdir(exist_ok=True)
(out/".nojekyll").touch()
shutil.copytree('static',out,dirs_exist_ok=True)
for f in ('Ujjain_Shadow.py','Ujjain_Shadow.png'):
    shutil.copy(f,out)
runpy.run_path('art.py')
source=Path('study.md').read_text()
assert 'chatgpt.com/library' not in source and 'sandbox:' not in source
doc=html.fromstring(subprocess.run(['pandoc','-f','gfm+tex_math_dollars','--mathml','--wrap=none','--no-highlight','-t','html5'],input=source.replace(r'_{\rm noon}',r'_{\mathrm{noon}}'),text=True,check=True,capture_output=True).stdout)
assert source.count('$$')%2==0
assert len(doc.xpath('//math'))==source.count('$$')//2
def txt(el):return el.text_content().strip()
def raw(el):
    content=html.tostring(el,encoding='unicode',with_tail=False)
    return leaves[el]+content+'</figure>' if el in leaves else content
def label(el):return re.sub(r'^(?:Appendix [A-C]|\d+(?:\.\d+)?)\.? ','',txt(el))
def icon(k):return '<svg class="icon" aria-hidden="true"><use href="#i-'+k+'"/></svg>'
def a(url,name):return f'<a href="#{url}">{escape(name)}</a>'
# Attach the existing Markdown identifiers to their actual headings.
for e in doc.xpath('./p[a[@id]]'):
    h=e.getnext()
    assert h.tag in ('h2','h3','h4')
    h.set('id',e[0].get('id'))
    doc.remove(e)
def align_transliteration(b, p):
    # An English paragraph with an emphasized term is still ordinary prose.
    if p is None or p.tag!='p' or len(p)!=1 or p[0].tag!='em' or txt(p)!=txt(p[0]):
        return
    p.set('class','iast')
    if b.get('class')=='prose' or len(p[0]):
        return
    # Follow the manuscript's explicit breaks. A single line may contain
    # several daṇḍas, or end in an ellipsis in an excerpt.
    lines=txt(b).splitlines()
    roman=p[0].text
    marks=re.compile(r'[।॥…]|\|{1,2}')
    tokens=list(marks.finditer(roman))
    ends=[]
    used=0
    for line in lines[:-1]:
        symbols=marks.findall(line)
        if not symbols or not line.rstrip().endswith(symbols[-1]):
            return
        for symbol in symbols:
            if used>=len(tokens) or tokens[used].group() not in (symbol,{'।':'|','॥':'||'}.get(symbol)):
                return
            used+=1
        end=tokens[used-1].end()
        if not roman[end:].startswith(' ') or not roman[end:].strip():
            return
        ends.append(end)
    p.set('class','iast verse-lines')
    if ends:
        p[0].text=None
        start=0
        for end in ends+[len(roman)]:
            span=etree.SubElement(p[0],'span')
            span.text=roman[start:end]
            if end<len(roman):span.tail=' '
            start=end+1

for b in doc.xpath('.//blockquote'):
    if re.search('[ऀ-ॿഀ-ൿ]',txt(b)):
        b.set('lang','sa')
        if b.xpath('preceding-sibling::h4[1][@id="a71"]'):b.set('lang','pra')
        if re.search('[ഀ-ൿ]',txt(b)):b.set('lang','ml')
        if b.find('.//br') is None and len(txt(b))>80:b.set('class','prose')
        align_transliteration(b,b.getnext())
# Exclude headings, references, equations and short labels from justification.
for p in doc.xpath('./p[not(@class) and not(math) and not(br)]'):
    prose=''.join(p.xpath('.//text()[not(ancestor::a) and not(ancestor::strong)]'))
    if len(prose.strip())>=80:
        p.set('class','reading-copy')
for e in doc.xpath('.//a[starts-with(@href,"https://")]'):
    e.set('rel','noopener noreferrer');e.set('target','_blank')
leaves=prepare_leaves(doc)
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
extras={'sanskrit':'Source texts','calendar':'Ujjain calendar','methods':'Methods & sources'}
for k,t in extras.items():side.append(a(k,t))
# Every chapter refers to a single copy of the source reading in Appendix A.
readings={}
reading=None
for el in pages['sanskrit'][1]:
    if el.tag=='h3':reading=None
    elif el.tag=='h4':
        reading=el.get('id')
        readings[reading]=(txt(el).split('. ',1)[1],[])
    elif reading:readings[reading][1].append(el)
assert list(readings)==[f'a{i:02}' for i in range(1,76)]
locations={key:[] for key in readings}
def references(el):
    if el.tag!='p' or not txt(el).startswith('Read A'):return []
    keys=[x[1:] for x in el.xpath('./a/@href')]
    assert keys and all(x in readings for x in keys)
    return keys
def inline(key,chapter):
    heading,body=readings[key]
    target=f'{chapter}-{key}'
    assert target not in locations[key],target
    locations[key].append(target)
    expanded=' open' if key in ('a01','a27','a42','a67','a68','a69','a70','a72','a73') else ''
    return (f'<details class="passage" id="{target}" data-reading="{key}"{expanded}>'
            f'<summary><span>{key.upper()}</span>{escape(heading)}</summary>'
            +'<div class="passage-body">'+''.join(raw(node) for node in body)
            +'<div class="passage-link">'+a(key,'View '+key.upper()+' in the appendix')+'</div></div></details>')
articles=[]
for i,(k,(heading,els)) in enumerate(pages.items()):
    cap='Chapter '+str(chapters.index(k)+1).zfill(2)+'  /  '+readtime(k)+' read' if k in chapters else 'Study overview' if k=='overview' else txt(heading).split('.')[0]
    articles.append(f'<article data-page="{k}" id="{k}" tabindex="-1"><div class="cap">{cap}</div><h1>{escape(title(k))}</h1>')
    if any(references(e) for e in els):
        articles.append('<button class="show-passages" type="button">Expand all passages in this chapter</button>')
    for e in els:
        keys=references(e)
        if keys:
            articles.extend(inline(key,k) for key in keys)
            continue
        s=raw(e)
        if e.tag=='table':
            # Keep native table relationships, including in the stacked view.
            headers=e.xpath('./thead/tr/th')
            rows=e.xpath('./tbody/tr')
            assert headers and rows and all(len(row)==len(headers) for row in rows)
            # Explicit roles preserve the table structure for readers whose
            # accessibility tree follows the CSS display mode.
            for tag,role in [('thead','rowgroup'),('tbody','rowgroup'),('tr','row'),
                             ('th','columnheader'),('td','cell')]:
                for node in e.iter(tag):
                    node.set('role',role)
            e.set('role','table')
            for th in headers:
                th.set('scope','col')
            for row in rows:
                for cell,th in zip(row,headers):
                    cell.set('data-label',txt(th))
                    if len(cell):
                        # Keep rich text and links together as one flex item.
                        value=html.Element('span')
                        value.text,cell.text=cell.text,None
                        value.extend(list(cell))
                        cell.append(value)
            if len(headers)==2 and max(len(txt(cell)) for row in rows for cell in row)<20:
                e.set('class','compact')
            elif k=='calendar':
                e.set('class','daily')
            elif max(len(txt(cell)) for row in rows for cell in row[1:])>36:
                e.set('class','descriptive')
            s='<div class="table-frame">'+raw(e)+'</div>'
        elif e.tag=='p' and e.find('math') is not None:s='<div class="formula">'+s+'</div>'
        if k=='calendar' and e.tag=='p' and e==els[0]:
            s+='<figure><a href="Ujjain_Shadow.png"><img loading="lazy" src="Ujjain_Shadow.png" alt="2026 modeled displacement of the Ujjain shadow at noon and crossings during daylight"></a></figure><div class="months">'+''.join(a(f'm{j+1:02}',n) for j,n in enumerate('Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()))+'</div>'
        if k=='sanskrit' and e==els[0]:s+='<button class="primary" data-search="sanskrit">'+icon('search')+f' Search {len(readings)} readings</button>'
        if k=='sanskrit' and e.tag=='h4':
            key=e.get('id')
            context=[a(loc,'Chapter '+str(chapters.index(loc.rsplit('-',1)[0])+1)) for loc in locations[key]]
            s='<div class="back">'+' · '.join([a('source-index','Source index')]+context)+'</div>'+s
        articles.append(s)
    nav=list(pages)
    def step(j,sign):
        dest=nav[j] if 0<=j<len(nav) else 'contents'
        name=title(dest) if dest!='contents' else 'Table of contents'
        return f'<a href="#{dest}"><small>{sign}</small>{escape(name)}</a>'
    articles.append('<div class="steps">'+step(i-1,'Previous')+step(i+1,'Next')+'</div></article>')
# Keep the public Markdown download readable offline, with the same placements.
markdown_bodies=dict(re.findall(
    r'^#### (A\d+)\. [^\n]+\n\n([\s\S]+?)(?=\n\n[^\n]*\[Contents\]\(#contents\))',
    source,re.M))
assert set(markdown_bodies)=={key.upper() for key in readings}
def markdown_passages(match):
    blocks=[]
    for key in re.findall(r'\[Read (A\d+)\]',match.group()):
        heading=escape(readings[key.lower()][0])
        body=markdown_bodies[key]
        assert '<a id=' not in body and '> ' in body,key
        blocks.append(f'<details>\n<summary>{key} · {heading}</summary>\n\n{body}\n\n[View {key} in the appendix](#{key.lower()})\n\n</details>')
    return '\n\n'.join(blocks)
download=re.sub(r'^\[Read A\d+\].*$',markdown_passages,source,flags=re.M)
assert download.count('<details>')==sum(map(len,locations.values()))
(out/'study.md').write_text(download)

tpl=Path('template.html').read_text().replace('READING_COUNT',str(len(readings)))
# Refresh the stylesheet and reader script when their contents change.
assert (out/'manuscript.webp').is_file()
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
assert len(tree.xpath('//div[@class="formula"]/p/math/semantics/annotation'))==source.count('$$')//2
assert not tree.xpath('//merror|//table//math')
ids=tree.xpath('//@id')
assert len(ids)==len(set(ids)),[i for i in ids if ids.count(i)>1]
anchors={v[1:] for v in tree.xpath('//a[starts-with(@href,"#")]/@href')}
assert anchors<=set(ids),anchors-set(ids)
assert set(re.findall(r'<a id="([^"]+)"',source))<=set(ids)
for x in tree.xpath('//a/@href|//img/@src|//script/@src|//link/@href'):
    if not x.startswith(('https:','http:','#')):assert (out/x.split('?',1)[0]).is_file(),x
for table in tree.xpath('//article//table'):
    labels=[txt(th) for th in table.xpath('./thead/tr/th[@scope="col"]')]
    assert labels and all(labels)
    for row in table.xpath('./tbody/tr'):
        assert row.xpath('./td/@data-label')==labels
assert len(tree.xpath('//article[@id="calendar"]//tbody/tr'))==365
assert len(tree.xpath('//article[@id="calendar"]//a[@href="#m12"]'))==1
assert len(tree.xpath('//article[@id="sanskrit"]/h4'))==len(readings)
assert len(tree.xpath('//blockquote[not(ancestor::details)]'))==len(doc.xpath('//blockquote'))
# The caption is outside the quotation so it cannot change the source text.
assert len(tree.xpath('//figure[@class="leaf"]/figcaption[strong and span]'))==len(tree.xpath('//blockquote[@lang]'))
assert not tree.xpath('//blockquote[@lang and not(parent::figure[@class="leaf"])]')
for key,targets in locations.items():
    appendix=[txt(html.fromstring(leaves[node]+'</figure>')) for node in readings[key][1] if node in leaves]
    assert appendix,key
    for target in targets:
        assert appendix==[txt(c) for c in tree.get_element_by_id(target).xpath('.//figcaption')],target
    assert targets, f'No chapter reference to {key}'
    passages=[txt(node) for node in readings[key][1] if node.tag=='blockquote']
    assert passages,key
    for target in targets:
        assert passages==[txt(node) for node in tree.get_element_by_id(target).xpath('.//blockquote')],target
print('Verified',len(anchors),'internal targets, 15 chapters,',len(readings),'readings, 365 days and',source.count('$$')//2,'equations.')

# The Pages runner includes Chrome. Keep local text-only builds dependency-free.
if os.environ.get('GITHUB_ACTIONS') and shutil.which('google-chrome'):
    runpy.run_path('tests/verses.py')['check']()
