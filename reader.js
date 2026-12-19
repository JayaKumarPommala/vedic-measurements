'use strict';
const one = s => document.querySelector(s);
const all = s => [...document.querySelectorAll(s)];
const byId = id => document.getElementById(id);
const root = document.documentElement;
const homeTitle = document.title;
const contents = byId('contents');
const progress = byId('progress');
const settings = byId('settings');
const nav = byId('nav');
const dialog = one('dialog');
const query = byId('query');
let active, currentNav;
function highlight(id) {
  if (id === currentNav) return;
  currentNav = id;
  for (const item of all('#nav a')) {
    const selected = item.hash === '#' + id;
    item.classList.toggle('selected',selected);
    if (selected) item.setAttribute('aria-current','page');
    else item.removeAttribute('aria-current');
  }
}
function scrollState() {
  if (!active) {
    progress.style.width = '0';
    highlight(contents.getBoundingClientRect().top < 145 ? 'contents' : 'home');
  } else {
    progress.style.width = Math.min(100,100*scrollY/Math.max(1,root.scrollHeight-innerHeight))+'%';
  }
}
function route() {
  const target = byId(location.hash.slice(1)) || byId('home');
  active = target.closest('article');
  if (target.matches('details.passage')) target.open=true;
  root.classList.toggle('reading',!!active);
  for (const page of all('article')) page.classList.toggle('active',page===active);
  document.title = active ? active.querySelector('h1').textContent + ' · Vedic Measurements' : homeTitle;
  if (active) {
    highlight((target.id==='pi'||target.id.startsWith('pi-')) ? 'pi' : ['sanskrit','calendar','methods'].includes(active.id) ? active.id : active.id==='overview' ? 'home' : 'contents');
    for (const item of all('aside a')) item.classList.toggle('selected',item.hash==='#'+active.id);
    const link = one('aside .selected');
    if (link) one('aside').scrollTop = link.offsetTop - one('aside').clientHeight/2;
  }
  if (active && active!==target || target===contents) target.scrollIntoView();
  else scrollTo(0,0);
  if (location.hash) {
    target.tabIndex=-1;
    target.focus({preventScroll:true});
  }
  scrollState();
}
window.addEventListener('hashchange',route);
window.addEventListener('scroll',scrollState,{passive:true});
window.addEventListener('resize',scrollState);
route();
function alignAnchor() {
  const hash=location.hash;
  const pos=scrollY;
  document.fonts.ready.then(()=>{
    // Re-align deep links after web fonts finish loading, unless the reader moved.
    const target=byId(hash.slice(1));
    if(hash===location.hash && target && active && active!==target && Math.abs(scrollY-pos)<12) target.scrollIntoView();
  });
}
alignAnchor();
window.addEventListener('hashchange',alignAnchor);

const toggles = all('.expand');
function expand(button,on) {
  byId(button.getAttribute('aria-controls')).hidden=!on;
  button.setAttribute('aria-expanded',String(on));
}
function expanded() {return toggles.every(b=>b.getAttribute('aria-expanded')==='true')}
function updateExpand() {
  byId('expand').innerHTML=expanded()?'Collapse all <span>−</span>':'Expand all <span>+</span>';
}
for (const b of toggles) b.onclick=()=>{
  expand(b,b.getAttribute('aria-expanded')!=='true');
  updateExpand();
};
byId('expand').onclick=()=>{
  const on=!expanded();
  toggles.forEach(b=>expand(b,on));
  updateExpand();
};
function panels(menu,options) {
  nav.classList.toggle('open',menu);
  byId('menu').setAttribute('aria-expanded',String(menu));
  settings.hidden=!options;
  byId('type').setAttribute('aria-expanded',String(options));
}
function refreshSettings() {
  for (const b of all('#settings button')) {
    const key=Object.keys(b.dataset)[0];
    b.setAttribute('aria-pressed',String(root.dataset[key]===b.dataset[key]));
    b.onclick=()=>{
      // Hold the first visible paragraph or calendar row in place during reflow.
      const edge=one('header').getBoundingClientRect().bottom+26;
      const line=active && [...active.querySelectorAll('tr,h1,h3,h4,p,li,pre,figure')].find(el=>el.getBoundingClientRect().bottom>edge);
      const top=line?.getBoundingClientRect().top;
      root.dataset[key]=b.dataset[key];
      if(line && active.contains(line)) scrollBy(0,line.getBoundingClientRect().top-top);
      try {localStorage.setItem(key,b.dataset[key])} catch {}
      refreshSettings();
      scrollState();
    };
  }
}
refreshSettings();
for (const button of all('.show-passages')) {
  const passages=[...button.closest('article').querySelectorAll('.passage')];
  const expanded=()=>passages.every(node=>node.open);
  const update=()=>{
    button.textContent=(expanded()?'Collapse':'Expand')+' all passages in this chapter';
    scrollState();
  };
  button.onclick=()=>{
    const show=!expanded();
    for (const node of passages) node.open=show;
    update();
  };
  for (const node of passages) node.addEventListener('toggle',update);
}
document.addEventListener('click',event=>{
  const el=event.target;
  if (el.closest('#menu')) panels(!nav.classList.contains('open'),false);
  else if (el.closest('#type')) panels(false,settings.hidden);
  else if (!el.closest('#settings')) panels(false,false);
  const anchor=el.closest('a[href^="#"]');
  if (anchor && !event.metaKey && !event.ctrlKey) {
    if (dialog.open) dialog.close();
    if (anchor.hash===location.hash) {event.preventDefault();route()}
  }
});

// Keep Devanagari vowel signs. Remove combining accents only from Latin spellings.
const fold = s => s.normalize('NFD').toLowerCase().replace(/[\u0300-\u036f]/g,'').replace(/\s+/g,' ').trim();
let index, readingsOnly;
function buildIndex(){
  const records=[];
  for (const page of all('article')) {
    let rec;
    for (const node of page.children) {
      if (node.matches('h1,h3,h4')) {
        rec={id:node.id||page.id,title:node.textContent.trim(),body:'',reading:page.id==='sanskrit' && node.tagName==='H4'};
        records.push(rec);
      } else if(rec && !node.matches('.back,.steps,.months,button,.passage')) {
        // Ignore hidden TeX annotations and visual line breaks when searching.
        if (node.matches('.formula')) {
          rec.body+=' '+node.querySelector('math semantics').firstElementChild.textContent;
          continue;
        }
        if (node.dataset.citation) rec.body+=' '+node.dataset.citation;
        rec.body+=' '+node.textContent.replace(/\s+/g,' ').trim();
      }
    }
  }
  for (const rec of records) {
    rec.body=rec.body.trim();
    rec.heading=fold(rec.title);
    rec.content=fold(rec.body);
  }
  return records;
}
function search(){
  index ||= buildIndex();
  const term=fold(query.value);
  const hits=index.filter(r=>(!readingsOnly||r.reading)&&(r.heading.includes(term)||r.content.includes(term)));
  if(term) hits.sort((a,b)=>Number(b.heading.includes(term))-Number(a.heading.includes(term)));
  const results=byId('results');
  results.replaceChildren();
  results.scrollTop=0;
  byId('count').textContent=hits.length ? (term ? hits.length+' matching '+(hits.length===1?'section':'sections') : readingsOnly?'All '+hits.length+' readings':'Browse all sections') : 'No matches. Try a shorter word or a verse number.';
  for (const hit of hits) {
    const link=document.createElement('a'),title=document.createElement('b'),snippet=document.createElement('span');
    link.href='#'+hit.id;
    title.textContent=hit.title;
    const pos=Math.max(0,hit.content.indexOf(term)-36);
    snippet.textContent=(pos?'…':'')+hit.body.slice(pos,pos+122)+(hit.body.length>pos+122?'…':'');
    link.append(title,snippet);
    results.append(link);
  }
}
function openSearch(scope) {
  readingsOnly=scope==='sanskrit';
  query.value='';
  query.placeholder=readingsOnly?'Search original text, IAST or number':'Search chapters, verses and calendar';
  search();
  dialog.showModal();
  query.focus();
}
for (const b of all('[data-search]')) b.onclick=()=>openSearch(b.dataset.search);
query.oninput=search;
query.onkeydown=e=>{
  if (e.key==='Enter') {e.preventDefault();one('#results a')?.click()}
  if (e.key==='ArrowDown') {e.preventDefault();one('#results a')?.focus()}
};
byId('close').onclick=()=>dialog.close();
dialog.onclick=e=>{
  const r=dialog.getBoundingClientRect();
  if(e.target===dialog && (e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom))dialog.close();
};
document.addEventListener('keydown',e=>{
  if(e.key==='Escape')panels(false,false);
  if(e.key==='/'&&!e.ctrlKey&&!e.metaKey&&!e.altKey&&!dialog.open){
    e.preventDefault();
    panels(false,false);
    openSearch('all');
  }
});

// Keep the full accessible MathML. For narrow columns, build a visual
// continuation at relations, then at arithmetic operators if still needed.
function layoutEquation(box, width) {
  if (!width) return;
  const source=box.firstElementChild;
  const math=source.querySelector('math');
  const style=getComputedStyle(box);
  const key=width+' '+style.getPropertyValue('--math-size')+' '+style.fontSize;
  if (box.dataset.layout===key) return;
  box.dataset.layout=key;
  box.querySelector('.math-wrap')?.remove();
  source.classList.remove('math-source');
  source.style.removeProperty('font-size');
  const limit=width-3;
  const font=parseFloat(getComputedStyle(source).fontSize);
  // Allow a small optical adjustment before introducing another line.
  function fit(line, element) {
    const natural=element.getBoundingClientRect().width;
    if (natural<=limit) return;
    line.style.fontSize=(font*limit/natural)+'px';
    const actual=element.getBoundingClientRect().width;
    if (actual>width) line.style.fontSize=(font*limit*limit/natural/actual)+'px';
  }
  if (math.getBoundingClientRect().width<=limit*1.07) {
    fit(source,math);
    return;
  }
  const row=math.querySelector('semantics > mrow');
  if (!row) {
    fit(source,math);
    return;
  }
  const tokens=[...row.children];
  const wrap=document.createElement('p');
  wrap.setAttribute('aria-hidden','true');
  wrap.className='math-wrap';
  box.append(wrap);
  source.classList.add('math-source');
  // Only consider top-level operators. Never divide a fraction, a root,
  // a parenthesized expression, or a number with its unit.
  const relations=new Set(['=','≈','≃','⇔','⟺','≤','≥','<','>']);
  const arithmetic=new Set(['+','−','×']);
  const op=i=>tokens[i]?.localName==='mo' ? tokens[i].textContent : '';
  const breaks=[];
  for (let i=1;i<tokens.length-1;i++) {
    const relation=relations.has(op(i));
    if (relation || (arithmetic.has(op(i)) && !relations.has(op(i-1)))) {
      breaks.push({at:i,relation});
    }
  }
  let start=0;
  while (start<tokens.length) {
    const line=math.cloneNode(false);
    wrap.append(line);
    function render(end) {
      const parts=tokens.slice(start,end);
      while (parts.at(-1)?.localName==='mspace') parts.pop();
      line.replaceChildren(...parts.map(t=>t.cloneNode(true)));
      return line.getBoundingClientRect().width;
    }
    let end=tokens.length;
    if (render(end)>limit*1.07) {
      const options=breaks.filter(b=>b.at>start);
      // Prefer complete equalities. If the next relation is too far away,
      // split the calculation into groups of factors or terms.
      const fits=b=>render(b.at)<=limit*1.07;
      const choices=options.slice().reverse();
      const cut=choices.find(b=>b.relation && fits(b)) || choices.find(fits) || options[0];
      if (cut) end=cut.at;
      render(end);
    }
    fit(line,line);
    start=end;
  }
}
if ('ResizeObserver' in window) {
  const equationObserver=new ResizeObserver(entries=>{
    for (const entry of entries) layoutEquation(entry.target,entry.contentRect.width);
  });
  for (const node of all('.formula')) equationObserver.observe(node);
}

// Fit only quotations whose longest unbroken word exceeds the ruled area.
// Read all widths together, and ignore height changes caused by the fit.
const leafMetrics = new WeakMap();
function fitLeaves(leaves) {
  const quotes = [];
  for (const leaf of leaves) {
    const quote = leaf.querySelector('blockquote');
    const width = quote.clientWidth;
    if (!width) continue;
    const key = width + ':' + getComputedStyle(quote).fontSize;
    if (leafMetrics.get(leaf) === key) continue;
    leafMetrics.set(leaf,key);
    quotes.push(quote);
  }
  for (const quote of quotes) quote.style.removeProperty('--source-size');
  const sizes = quotes.map(quote => {
    const width = quote.clientWidth;
    return quote.scrollWidth > width ? (width - 3) / quote.scrollWidth : 1;
  });
  quotes.forEach((quote,i) => {
    // At extreme zoom keep a readable minimum and allow local scrolling.
    if (sizes[i] < 1) quote.style.setProperty('--source-size','max(1rem,'+sizes[i]+'em)');
  });
}
if ('ResizeObserver' in window) {
  const leaves = all('.leaf');
  const observer = new ResizeObserver(entries => fitLeaves(entries.map(entry => entry.target)));
  for (const leaf of leaves) observer.observe(leaf);
  document.fonts.addEventListener('loadingdone',() => {
    for (const leaf of leaves) leafMetrics.delete(leaf);
    fitLeaves(leaves);
  });
}
