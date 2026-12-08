"""Self-contained explorer of a complete, corpus-scoped reference snapshot."""

import json

from se_math_ops.exploration.structural import Graph


def render_html(graph: Graph, report: dict, sections: list) -> str:
    """Embed evidence safely; all corpus text is displayed with textContent."""
    records = []
    for label, record in graph.records.items():
        records.append(
            [
                label,
                record['kind'],
                record['typecode'],
                record['math'],
                record['section'],
                record['line'],
                graph.deps[label],
                record.get('credits', []),
                record.get('bibliography_tags', []),
                record.get('cross_references', []),
                record.get('comment', ''),
                record.get('essential_hypotheses', []),
            ]
        )
    payload = json.dumps(
        {'records': records, 'report': report, 'sections': sections},
        ensure_ascii=False,
        separators=(',', ':'),
    ).replace('<', '\\u003c')
    return TEMPLATE.replace('/*PAYLOAD*/', payload)


TEMPLATE = r'''<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Math Ops · Structural Observatory</title>
<style>
:root{color-scheme:light;--ink:#142d40;--blue:#146c94;--line:#ccdbe1;--paper:#f4f7f8}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:15px system-ui,sans-serif}
header{background:#142d40;color:white;padding:25px 4vw}h1{margin:0 0 8px;font-size:29px}h2{font-size:21px}h3{font-size:16px}
main{padding:18px 3vw}section,article{background:white;border:1px solid var(--line);border-radius:8px;padding:18px;margin-bottom:16px}
.grid{display:grid;grid-template-columns:minmax(260px,1fr) minmax(420px,2fr);gap:16px}.muted{color:#516875;font-size:13px}
input,select,button{font:inherit;padding:7px;border:1px solid #a5bac6;border-radius:4px;background:white;color:var(--ink)}
button{cursor:pointer}button:hover{background:#e4f2f6}button:focus-visible,a:focus-visible{outline:3px solid #de8b25}
label{display:inline-block;margin:4px 8px 7px 0}input{max-width:100%}a{color:#12618a}table{border-collapse:collapse;width:100%}
td,th{padding:7px;text-align:left;border-bottom:1px solid #e2eaee;vertical-align:top}th{font-size:12px;text-transform:uppercase}
.scroll{max-height:440px;overflow:auto}.expr{font-family:ui-monospace,monospace;white-space:pre-wrap;overflow-wrap:anywhere;background:#eef4f6;padding:12px}
.notice{border-left:4px solid #d28b28;padding-left:12px}.pill{display:inline-block;padding:5px 9px;background:#e7f1f5;border-radius:5px;margin:3px}
svg{width:100%;height:330px;background:#f8fbfc}pre{white-space:pre-wrap;overflow-wrap:anywhere}details{margin-top:12px}
@media(max-width:850px){.grid{grid-template-columns:1fr}main{padding:10px}}
</style>
<header><h1>Mathematical Observatory</h1><div>MO-009 · Exploratory structural analysis · Recorded dependencies</div><p id="identity"></p></header>
<main><section><div id="counts"></div><p class="notice">Edges represent distinct normalized reference-table labels, not decoded proof steps. Frequency is not mathematical importance. Structural similarity does not establish mathematical equivalence. Proof correctness has not been checked by this analysis.</p>
<details><summary>Methods, provenance and available evidence</summary><pre id="methods"></pre></details></section>
<div class="grid"><section><h2>Find a statement</h2><label>Label or expression <input id="search" placeholder="e.g. syl, addcom, ph"></label><br>
<label>Kind <select id="kind"><option value="">All kinds</option></select></label><label>Section <select id="section"><option value="">All sections</option></select></label>
<p id="searchCount" class="muted"></p><div id="results" class="scroll"></div><button id="prev">Previous</button> <button id="next">Next</button></section>
<article><h2 id="label">Select a statement</h2><div id="meta"></div><div id="expression" class="expr"></div><p id="comment"></p><div id="source"></div>
<details><summary>Attribution and recorded hypotheses</summary><pre id="credits"></pre></details>
<h3>Explore the neighborhood</h3><label>Relationship <select id="direction"><option value="direct">Direct references</option><option value="users">Proofs using this statement</option><option value="transitive">Transitive references</option><option value="ancestors">Transitive users</option><option value="associated">Co-occurring references</option></select></label>
<label>Filter results <input id="neighborFilter" placeholder="label or expression"></label><p id="neighborCount" class="muted"></p><svg id="network" role="img" aria-label="Selected statement and first twenty neighborhood relationships"></svg>
<div id="neighbors" class="scroll"></div><button id="nprev">Previous</button> <button id="nnext">Next</button></article></div>
<section><h2>Dependency-count distribution</h2><p class="muted">Distinct recorded references per proof. Hover a bar for its exact count; logarithmic count axis.</p><svg id="histogram" role="img" aria-label="Histogram of dependency counts"></svg><div id="distribution"></div></section>
<section><h2>Explore recurring and unexpected relationships</h2><label>View <select id="pattern"><option value="most_referenced_assertions">Most referenced assertions</option><option value="most_referenced">Most referenced, including syntax</option><option value="frequent_pairs">Frequent pairs</option><option value="rare_pairs">Rare observed pairs</option><option value="repeated_stars">Repeated exact dependency sets</option><option value="cross_sections">Cross-section references</option></select></label>
<p id="patternNote" class="notice"></p><div id="patterns" class="scroll"></div></section></main>
<script>
'use strict';
const DATA=/*PAYLOAD*/;
const R=DATA.report, rows=DATA.records, by=new Map(rows.map(r=>[r[0],r])), users=new Map(rows.map(r=>[r[0],[]]));
for(const r of rows)for(const d of r[6])users.get(d).push(r[0]);
const sections=new Map(DATA.sections.map(s=>[s.index,s.title]));
const el=id=>document.getElementById(id), text=(id,v)=>el(id).textContent=v;
const node=(tag,value)=>{const n=document.createElement(tag);if(value!==undefined)n.textContent=value;return n};
function pick(label){const b=node('button',label);b.onclick=()=>select(label);return b}
function labels(parent,ls){for(const l of ls){parent.append(pick(l),' ')}}
function table(parent,headers,data){parent.replaceChildren();const t=node('table'),tr=node('tr');headers.forEach(h=>tr.append(node('th',h)));t.append(tr);for(const cells of data){const row=node('tr');for(const c of cells){const td=node('td');if(c instanceof Node)td.append(c);else td.textContent=String(c);row.append(td)}t.append(row)}parent.append(t)}
text('identity',`${R.source.corpus_title} · ${R.source.revision} · ${R.source.license}`);
for(const [k,v] of Object.entries(R.counts))el('counts').append(Object.assign(node('span',`${k.replaceAll('_',' ')}: ${v.toLocaleString()}`),{className:'pill'}));
text('methods',JSON.stringify({edge_semantics:R.edge_semantics,parameters:R.parameters,unavailable:R.unavailable,source:R.source,manifest:R.manifest,input_sha256:R.input_sha256,validation:R.validation},null,2));
for(const k of [...new Set(rows.map(r=>r[1]))].sort()){const o=node('option',k);o.value=k;el('kind').append(o)}
for(const [i,title] of sections){const o=node('option',title);o.value=i;el('section').append(o)}
let page=0,npage=0,selected='',matches=[],neighbors=[];
const PAGE=40;
function search(){const q=el('search').value.toLowerCase(),kind=el('kind').value,sec=el('section').value;
matches=rows.filter(r=>(!kind||r[1]===kind)&&(!sec||r[4].includes(Number(sec)))&&(!q||(r[0]+' '+r[3]).toLowerCase().includes(q)));
matches.sort((a,b)=>users.get(b[0]).length-users.get(a[0]).length||a[0].localeCompare(b[0]));
page=Math.min(page,Math.max(0,Math.ceil(matches.length/PAGE)-1));text('searchCount',`${matches.length.toLocaleString()} matches · page ${page+1} · sorted by distinct referencing proofs`);
table(el('results'),['Statement','Using proofs'],matches.slice(page*PAGE,(page+1)*PAGE).map(r=>[pick(r[0]),users.get(r[0]).length]));
el('prev').disabled=page===0;el('next').disabled=(page+1)*PAGE>=matches.length}
for(const id of ['search','kind','section'])el(id).oninput=()=>{page=0;search()};
el('prev').onclick=()=>{page--;search()};el('next').onclick=()=>{page++;search()};
function select(label){selected=label;npage=0;const r=by.get(label);text('label',label);text('expression',r[2]+' '+r[3]);text('comment',r[10]);
text('meta',`${r[1]} · ${r[4].map(i=>sections.get(i)).join(' / ')} · ${r[6].length} direct references · ${users.get(label).length} using proofs`);
text('credits',JSON.stringify({source_local_credits:r[7],bibliography_tags:r[8],comment_cross_references:r[9],essential_hypotheses:r[11],note:'Contributor credit, historical antecedents and derivation are distinct relations.'},null,2));
el('source').replaceChildren();const a=node('a',`Pinned source · line ${r[5]}`);a.href=`https://github.com/metamath/set.mm/blob/${encodeURIComponent(R.source.revision)}/set.mm#L${r[5]}`;a.target='_blank';a.rel='noopener';el('source').append(a,' · ');
const b=node('a','Current Metamath rendering (may differ)');b.href=`https://us.metamath.org/mpeuni/${encodeURIComponent(label)}.html`;b.target='_blank';b.rel='noopener';el('source').append(b);neighborhood()}
function closure(reverse){const seen=new Map([[selected,0]]),queue=[selected];let trunc=false;for(let i=0;i<queue.length;i++){const l=queue[i],edges=reverse?users.get(l):by.get(l)[6];for(const d of edges)if(!seen.has(d)){if(seen.size>10000){trunc=true;continue}seen.set(d,seen.get(l)+1);queue.push(d)}}seen.delete(selected);return {list:[...seen].map(([l,d])=>[l,d]),trunc}}
function neighborhood(){if(!selected)return;const mode=el('direction').value;let truncated=false;
if(mode==='direct')neighbors=by.get(selected)[6].map(l=>[l,1]);
else if(mode==='users')neighbors=users.get(selected).map(l=>[l,1]);
else if(mode==='associated'){const counts=new Map();for(const p of users.get(selected))for(const d of by.get(p)[6])if(d!==selected)counts.set(d,(counts.get(d)||0)+1);neighbors=[...counts].sort((a,b)=>b[1]-a[1]||a[0].localeCompare(b[0]));}
else{const result=closure(mode==='ancestors');neighbors=result.list;truncated=result.trunc}
const q=el('neighborFilter').value.toLowerCase(),total=neighbors.length;
neighbors=neighbors.filter(([l])=>!q||(l+' '+by.get(l)[3]).toLowerCase().includes(q));
npage=Math.min(npage,Math.max(0,Math.ceil(neighbors.length/PAGE)-1));
text('neighborCount',`${neighbors.length.toLocaleString()} matching / ${total.toLocaleString()} reached${truncated?' · TRUNCATED at 10,000 nodes':''} · page ${npage+1}. Graph shows first 20 matching relationships; transitive lines indicate reachability, not direct edges.`);
table(el('neighbors'),['Statement',mode==='associated'?'Shared proofs':'Shortest distance','Expression'],neighbors.slice(npage*PAGE,(npage+1)*PAGE).map(([l,n])=>[pick(l),n,by.get(l)[2]+' '+by.get(l)[3]]));
el('nprev').disabled=npage===0;el('nnext').disabled=(npage+1)*PAGE>=neighbors.length;drawNetwork(neighbors.slice(0,20))}
for(const id of ['direction','neighborFilter'])el(id).oninput=()=>{npage=0;neighborhood()};
el('nprev').onclick=()=>{npage--;neighborhood()};el('nnext').onclick=()=>{npage++;neighborhood()};
const NS='http://www.w3.org/2000/svg';function svg(tag,attrs){const n=document.createElementNS(NS,tag);for(const [k,v] of Object.entries(attrs))n.setAttribute(k,v);return n}
function drawNetwork(list){const host=el('network');host.replaceChildren();host.setAttribute('viewBox','0 0 760 330');
for(let i=0;i<list.length;i++){const x=i<10?120:640,y=25+(i%10)*31;host.append(svg('line',{x1:380,y1:165,x2:x,y2:y,stroke:'#b6cbd6'}));const t=svg('text',{x,y,'text-anchor':'middle',fill:'#146c94',tabindex:0,role:'button'});t.textContent=list[i][0];t.style.cursor='pointer';t.onclick=()=>select(list[i][0]);t.onkeydown=e=>{if(e.key==='Enter')select(list[i][0])};host.append(t)}
host.append(svg('rect',{x:295,y:145,width:170,height:36,rx:6,fill:'#142d40'}));const t=svg('text',{x:380,y:168,'text-anchor':'middle',fill:'white'});t.textContent=selected;host.append(t)}
const dist=R.dependency_distribution; text('distribution',`Minimum ${dist.min} · Median ${dist.median} · 90th percentile ${dist.p90} · Maximum ${dist.max}`);
const hist=el('histogram');hist.setAttribute('viewBox','0 0 1000 330');const maxY=Math.max(...dist.histogram.map(x=>Math.log1p(x[1])),1);
for(const [degree,count] of dist.histogram){const h=270*Math.log1p(count)/maxY,bar=svg('rect',{x:45+degree/(dist.max+1)*920,y:285-h,width:Math.max(1,920/(dist.max+1)),height:h,fill:'#146c94'});const title=svg('title',{});title.textContent=`${degree} dependencies: ${count} proofs`;bar.append(title);hist.append(bar)}
for(const [x,y,label] of [[45,310,'0 references'],[850,310,`${dist.max} references`],[45,14,'log(1 + proof count)']]){const t=svg('text',{x,y,fill:'#142d40'});t.textContent=label;hist.append(t)}
function patterns(){const mode=el('pattern').value,list=R[mode];let headers,data;
if(mode.startsWith('most_')){text('patternNote','Distinct referencing proofs; expressions retain source notation. Syntax prevalence may reflect formalization conventions.');headers=['Statement','Using proofs','Expression'];data=list.map(r=>[pick(r.label),r.distinct_referencing_proofs,r.typecode+' '+r.math])}
else if(mode.endsWith('pairs')){text('patternNote',`Pairs among the ${R.parameters.pair_vocabulary.length} most referenced assertion labels; all proofs included. Rare = observed support 1–2; absent pairs excluded. Lift uses independent marginals as a descriptive baseline, not a significance test. Examples are capped at five.`);headers=['Pair','Proofs','Lift','Example proofs'];data=list.map(p=>{const a=node('div'),b=node('div');labels(a,p.labels);labels(b,p.examples);return [a,p.proofs,p.lift.toFixed(3),b]})}
else if(mode==='repeated_stars'){text('patternNote','Exact labeled outgoing-reference sets with at least two dependencies, repeated across distinct proofs. These are shared star subgraphs; no claim of isomorphism, proof equivalence or common mathematical mechanism.');headers=['Dependencies','Proofs','Examples'];data=list.map(p=>{const a=node('div'),b=node('div');labels(a,p.dependencies);labels(b,p.examples);return[a,p.proofs,b]})}
else{text('patternNote','Directed proof → reference edges across deepest recorded section headers. Editorial boundaries are not a mathematical-domain classification.');headers=['From → To','Edges','Example edges'];data=list.map(p=>{const a=node('div');for(const edge of p.examples){labels(a,edge);a.append(node('br'))}return[p.sections.map(i=>sections.get(i)).join(' → '),p.edges,a]})}
table(el('patterns'),headers,data)}
el('pattern').onchange=patterns;search();patterns();select(by.has('syl')?'syl':rows[0][0]);
</script></html>'''
