"use strict";
(()=>{
const $=id=>document.getElementById(id);
const txt=(id,value)=>$(id).textContent=value;
const num=n=>n==null?'—':n.toLocaleString('en-CA',{maximumFractionDigits:1});
const pct=n=>n==null?'—':n.toFixed(1)+'%';
const diff=n=>n>0?'+'+num(n):num(n);
const date=s=>new Date(s+'T12:00:00Z').toLocaleDateString('en-CA',{year:'numeric',month:'short',day:'numeric',timeZone:'UTC'});
const month=s=>s.length===4?s:new Date(s+'-01T12:00:00Z').toLocaleDateString('en-CA',{month:'short',year:'numeric',timeZone:'UTC'});
const control=id=>$(id).value;
function node(tag,text,cls){
  const n=document.createElement(tag);
  if(text!=null)n.textContent=text;
  if(cls)n.className=cls;
  return n;
}
function options(id,values,selected,format=v=>v){
  const elem=$(id);
  elem.replaceChildren(...values.map(v=>new Option(format(v),v)));
  if(values.includes(selected))elem.value=selected;
}
function link(url,label){
  const a=node('a',label);
  if(url.startsWith('https://'))a.href=url;
  return a;
}
function chartBar(label,number,share,colour){
  const row=node('div'),line=node('div',null,'line'),track=node('div',null,'track'),bar=node('span',null,'fill');
  line.append(node('span',label),node('strong',number));
  bar.style.width=Math.min(100,Math.max(0,share||0))+'%';
  if(colour)bar.style.background=colour;
  track.setAttribute('aria-hidden','true');
  track.append(bar);
  row.append(line);
  if(share!=null)row.append(track);
  return row;
}
function table(id,labels,rows,selected=-1){
  const t=node('table'),head=t.createTHead().insertRow(),body=t.createTBody();
  for(const x of labels){const h=node('th',x);h.scope='col';head.append(h)}
  rows.forEach((values,i)=>{
    const row=body.insertRow();
    if(i===selected)row.className='selected';
    values.forEach((x,j)=>{
      const td=node(j?'td':'th');
      if(!j)td.scope='row';
      if(x instanceof Node)td.append(x);else td.textContent=x;
      row.append(td);
    });
  });
  $(id).replaceChildren(t);
}
const initial=new URLSearchParams(location.hash.slice(1));
function pick(id,fallback){
  const v=initial.get(id);
  $(id).value=[...$(id).options].some(o=>o.value===v)?v:fallback;
}
$('share').addEventListener('click',async()=>{
  const state=new URLSearchParams();
  document.querySelectorAll('main select[id]').forEach(e=>state.set(e.id,e.value));
  const url=new URL(location.href);url.hash=state;
  try{await navigator.clipboard.writeText(url.href);txt('copied','Link copied.')}
  catch{const a=link(url.href,'Open this view to copy its address');$('copied').replaceChildren(a)}
});
document.addEventListener('change',()=>txt('copied',''));
const {reports,rolling,details}=DATA;
const paired=Object.keys(reports).filter(k=>rolling[k]).sort();
const labels={region:'CBSA region',order_type:'Order type',inadmissibility:'Inadmissibility',escort:'Escort status'};
const ref={region:'1',order_type:'3',inadmissibility:'2',escort:'5'};
const notes={
  region:'CBSA uses seven operational regions. Three of these cover different parts of Ontario. Where a removal was handled does not establish where a person lived.',
  order_type:'CBSA distinguishes departure, exclusion and deportation orders. The conditions attached to each type differ. See the source for its definitions.',
  escort:'This shows whether a person was escorted. It cannot establish why a person left or how CBSA verified the departure.',
  inadmissibility:'These are CBSA’s administrative categories. A count under criminality cannot be interpreted as the total number with a criminal record. The source footnote lists several reasons grouped under “Others”.'
};
const category=k=>k==='Others Tablenote 2'?'Others (CBSA note 2)':k;
function compare(){
  const key=control('period'),record=reports[key],current=rolling[key];
  const a=record.enforced_in_month,b=current.total,gap=b-a;
  const max=Math.max(1,...paired.flatMap(k=>[reports[k].enforced_in_month,rolling[k].total]));
  txt('fixed',num(a));txt('rolling',num(b));
  txt('fixeddate','Orders enforced · As of '+date(record.reported_as_of));
  txt('rollingdate','Orders enforced · Series through '+(current.through?date(current.through):month(key)));
  $('fixedBar').style.width=100*a/max+'%';$('rollingBar').style.width=100*b/max+'%';
  txt('result',month(key)+' · '+(gap===0?'The counts agree.':'The rolling figure is '+num(Math.abs(gap))+' '+(gap>0?'higher':'lower')+' than the report to Parliament.'));
  txt('scale','Both bars run from 0 to '+num(max)+' orders, the highest count across the paired months. Rolling table saved '+date(current.checked)+'.');
  $('reporturl').href=record.url;
  $('inventoryLink').href=record.url;
  txt('inventoryLink',month(key)+' report to Parliament');
  const list=paired.slice().reverse();
  table('overlap',['Month','Parliament','Rolling','Gap'],list.map(m=>{
    const fixed=reports[m].enforced_in_month,rollingCount=rolling[m].total;
    const button=node('button',month(m),'linklike');
    button.type='button';
    button.onclick=()=>{
      $('period').value=m;changeMonth();$('period').focus({preventScroll:true});$('question').scrollIntoView();
    };
    return [button,num(fixed),num(rollingCount),node('span',diff(rollingCount-fixed),'delta')];
  }),list.indexOf(key));
  txt('stock',num(record.inventory_total)+' people in the reported inventories on '+date(record.reported_as_of));
  const fields=[['no_known_impediment','In progress · No known obstacle'],['administrative_impediments','In progress · Administrative obstacles'],['legislative_regulatory_stays','Legislative and regulatory stays'],['unable_to_locate','CBSA unable to locate the person']];
  $('inventoryBars').replaceChildren(...fields.map(([k,name])=>chartBar(name,num(record[k]),100*record[k]/record.inventory_total,'var(--orange)')));
  for(const [id,group,field]of [['admin','ii','administrative_impediments'],['legal','iii','legislative_regulatory_stays']]){
    const subs=details[key]?.[group];
    $(id).replaceChildren(...(subs?Object.entries(subs).map(([label,n])=>chartBar(label,num(n),100*n/record[field],'var(--orange)')):[node('p','No breakdown in this capture.')]));
  }
}
const available=()=>Object.keys(rolling).filter(k=>k.length===(control('span')==='month'?7:4)).sort().reverse();
function setPeriod(preferred){
  options('chosen',available(),preferred,month);
}
function setDimension(){
  const record=rolling[control('chosen')];
  const choices=Object.keys(labels).filter(k=>record[k]);
  options('dimension',choices,control('dimension'),k=>labels[k]);
}
function setSeries(){
  const names=new Set();
  for(const k of available())Object.keys(rolling[k][control('dimension')]||{}).forEach(name=>names.add(name));
  const optionsList=['All categories',...names];
  options('series',optionsList,control('series'),category);
}
function chart(){
  const key=control('chosen'),d=control('dimension'),info=rolling[key],values=info[d],part=control('series');
  txt('total',month(key)+' · '+num(info.total)+' orders enforced');
  txt('context',notes[d]);
  $('categories').replaceChildren(...Object.entries(values).map(([k,n])=>{
    const share=info.total?100*n/info.total:null;
    return chartBar(category(k),num(n)+' · '+pct(share),share);
  }));
  const dates=available();
  const value=k=>part==='All categories'?rolling[k].total:rolling[k][d]?.[part];
  const max=Math.max(1,...dates.map(k=>value(k)??0));
  txt('timeScale',category(part)+' · Scale 0 to '+num(max)+' enforced orders. A dash indicates no separate figure.');
  const rows=dates.map(k=>{
    const cell=node('div',null,'cell'),track=node('div',null,'track'),fill=node('div',null,'fill');
    const n=value(k),total=rolling[k].total;
    fill.style.width=(100*(n??0)/max)+'%';track.append(fill);cell.append(track,node('span',num(n)));
    return [month(k),cell,n!=null&&total>0?pct(100*n/total):'—'];
  });
  table('history',['Period','Orders','Share of total'],rows,dates.indexOf(key));
  txt('breakdown','Rolling table '+ref[d]+(control('span')==='month'?'.2':'.1'));
  txt('through','Saved '+date(info.checked)+(info.through?' · Coverage through '+date(info.through):''));
}
function changeMonth(){
  compare();$('span').value='month';setPeriod(control('period'));setDimension();setSeries();chart();
}
options('period',[...paired].reverse(),paired.at(-1),month);
pick('period',paired.includes('2026-09')?'2026-09':paired.at(-1));
compare();
pick('span','month');setPeriod(control('period'));pick('chosen',control('chosen'));setDimension();pick('dimension','order_type');setSeries();pick('series','Deportation order');chart();
$('period').onchange=changeMonth;
$('span').onchange=()=>{setPeriod(control('period'));setDimension();setSeries();chart()};
$('chosen').onchange=()=>{setDimension();setSeries();chart()};
$('dimension').onchange=()=>{setSeries();chart()};
$('series').onchange=chart;
const datasets={removals:'Monthly reports',inventory_detail:'Reasons for delay',rolling_stats:'Rolling tables'};
for(const [key,name]of Object.entries(datasets)){
  const [saved,file]=DATA.last[key],li=node('li');
  li.append(link('https://raw.githubusercontent.com/jsdyer/removalrecord/main/captures/'+file,name+' (CSV)'),document.createTextNode(' · Checked '+date(saved)));
  $('downloads').append(li);
}
})();
