/* FotoKalendář – ukázková verze běžící jen v prohlížeči.
   Nahrazuje serverové API (api/...) – data se ukládají do localStorage. */
(function(){
const DATA = window.DEMO_DATA;              // {media:{f:{w,h,date,dsrc,who}}, templates:[...], version}
const KEY = 'fk-demo-v1';
const SETS = DATA.sets, SET0 = Object.keys(SETS)[0];
const MONTHS = ["leden","únor","březen","duben","květen","červen","červenec","srpen","září","říjen","listopad","prosinec"];
const EMPTY = {sel:{},who:{},cap:{},move:{},out:{},crop:{},date:{},fill:{},col:{},dny:{}};
const clone = o => JSON.parse(JSON.stringify(o));
const cap = s => s[0].toUpperCase()+s.slice(1);

/* ---------- datum ---------- */
const D = (y,m,d) => new Date(Date.UTC(y,m-1,d));
const iso = d => d.toISOString().slice(0,10);
const addDays = (d,n) => new Date(d.getTime()+n*864e5);
const wd = d => (d.getUTCDay()+6)%7;                 // pondělí = 0
function isoWeek(d){const t=addDays(d,3-wd(d));const j=D(t.getUTCFullYear(),1,4);return 1+Math.round(((t-j)/864e5-3+wd(j))/7)}
const rng = (m,s) => m.getUTCFullYear()==s.getUTCFullYear()
  ? `${m.getUTCDate()}. ${m.getUTCMonth()+1}.–${s.getUTCDate()}. ${s.getUTCMonth()+1}. ${s.getUTCFullYear()}`
  : `${m.getUTCDate()}. ${m.getUTCMonth()+1}. ${m.getUTCFullYear()}–${s.getUTCDate()}. ${s.getUTCMonth()+1}. ${s.getUTCFullYear()}`;

function makeSlots(tpl, year){
  const out=[], t=tpl.type, n=+tpl.count||0;
  if(t=='weekly'||t=='biweekly'){
    const j1=D(year,1,1), start=addDays(j1,-wd(j1)), step=t=='weekly'?7:14;
    for(let i=0;i<n;i++){const m=addDays(start,step*i), s=addDays(m,step-1);
      const label=t=='weekly'?`Týden ${isoWeek(m)}`:`Týdny ${isoWeek(m)}–${isoWeek(addDays(m,7))}`;
      out.push({id:String(i+1),label,sub:rng(m,s),from:iso(m),to:iso(s)})}
  }else if(t=='monthly'||t=='bimonthly'){
    const k=t=='monthly'?1:2;
    for(let i=0;i<n;i++){const m0=(k*i)%12, y=year+Math.floor(k*i/12);
      const a=D(y,m0+1,1), b=addDays(D(y,m0+1+k,1),-1);
      const label=k==1?`${cap(MONTHS[m0])} ${y}`:`${cap(MONTHS[m0])}–${MONTHS[(m0+1)%12]} ${y}`;
      out.push({id:String(i+1),label,sub:'',from:iso(a),to:iso(b)})}
  }else for(let i=0;i<n;i++)out.push({id:String(i+1),label:`Strana ${i+1}`,sub:'',from:null,to:null});
  return out;
}
function naturalSlot(ds, slots, year, tpl){
  if(!ds||tpl.type=='free')return null;
  const mo=+ds.slice(5,7), da=+ds.slice(8,10);
  for(const y of [year,year-1,year+1]){
    let c=D(y,mo,da); if(c.getUTCMonth()+1!=mo)c=D(y,mo,28); const ci=iso(c);
    for(const s of slots)if(s.from&&s.from<=ci&&ci<=s.to)return s.id;
  }
  return null;
}

/* ---------- úložiště ---------- */
function seedOne(sada){
  const tpl=DATA.templates.find(t=>t.id=='cdsm-skn-02')||DATA.templates[0];
  const p={name:'Ukázka – '+sada,source:sada,year:2027,template:tpl,recursive:false,sort:'slot',noexif_u:true,state:clone(EMPTY),version:1};
  // předvyplnit „kdo je na fotce“ a pár výběrů, ať ukázka není prázdná
  for(const [f,m] of Object.entries(DATA.media)) if(m.who) p.state.who[f]=m.who;
  const pay=payload('ukazka',p); let n=0;
  for(const i of pay.items){ if(n>=14)break; if(i.nat!='U'&&i.nat!='T'&&!p.state.sel[i.nat]){p.state.sel[i.nat]=i.f;n++} }
  const first=pay.items.find(i=>i.w>i.h&&!Object.values(p.state.sel).includes(i.f));
  if(first){p.state.sel.T=first.f; p.state.move[first.f]='T'; p.state.cap[first.f]=sada+' 2027'}
  return p;
}
function seed(){const projects={};for(const s of Object.keys(SETS))projects[slug(s)]=seedOne(s);return {projects,templates:[]}}
let DB;
try{DB=JSON.parse(localStorage.getItem(KEY)||'null')}catch(e){}
if(!DB||DB.v!=DATA.version){DB=seed();DB.v=DATA.version}
const save=()=>{try{localStorage.setItem(KEY,JSON.stringify(DB))}catch(e){}};
save();
window.demoReset=()=>{if(!confirm('Vrátit ukázku do původního stavu? Vaše změny v ukázce se smažou.'))return;
  try{localStorage.removeItem(KEY)}catch(e){} location.hash='';location.reload()};

const templates=()=>{const own=DB.templates.map(t=>({...t,group:'Vlastní šablony'}));const ids=new Set(own.map(t=>t.id));return own.concat(DATA.templates.filter(t=>!ids.has(t.id)))};
function slug(s){return (s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,''))||'projekt'}

function payload(pid,p){
  const tpl=p.template, year=+p.year, slots=makeSlots(tpl,year);
  const sr=tpl.slot.w_px/tpl.slot.h_px, tr=tpl.title?tpl.title.w_px/tpl.title.h_px:null;
  const files=SETS[p.source]||SETS[SET0];
  const items=files.map(f=>[f,DATA.media[f]]).sort((a,b)=>a[1].date<b[1].date?-1:a[1].date>b[1].date?1:a[0]<b[0]?-1:1).map(([f,m])=>{
    const man=f in p.state.date, d=p.state.date[f]||m.date, r=m.w/m.h;
    const shape=Math.abs(r-sr)/sr<.015?'S':(tr&&Math.abs(r-tr)/tr<.015?'T':'?');
    const nodate=p.noexif_u!==false&&!man&&m.dsrc=='soubor';
    const nat=(p.sort||'slot')!='slot'||nodate?null:(shape=='T'?'T':naturalSlot(d,slots,year,tpl));
    return {f,w:m.w,h:m.h,date:d,dsrc:man?'ručně':m.dsrc,nat:nat||'U',shape,dslot:nodate?null:naturalSlot(d,slots,year,tpl)};
  });
  return {id:pid,name:p.name,source:p.source,year:p.year,template:tpl,recursive:false,
    export_dir:'stáhne se jako ZIP soubor',sort:p.sort||'slot',noexif_u:p.noexif_u!==false,
    slots,items,state:p.state,version:p.version};
}
function applyOps(p,ops){
  const st=p.state;
  for(const o of ops||[]){ if(!(o.k in EMPTY))continue; const d=st[o.k]=st[o.k]||{}; const i=String(o.id);
    if(o.sub!=null){const dd=d[i]=d[i]||{}; if(o.v==null){delete dd[o.sub]; if(!Object.keys(dd).length)delete d[i]} else dd[o.sub]=o.v; continue}
    if(o.v==null)delete d[i]; else d[i]=o.v }
  p.version++;
}

/* ---------- ořez a export v prohlížeči ---------- */
function autocrop(m,r){              // jednoduchý návrh: střed, mírně posunutý nahoru
  const ir=m.w/m.h;
  if(ir>r){const w=r/ir; return [(1-w)/2,0,w,1]}
  const h=ir/r; return [0,Math.max(0,(1-h)*0.35),1,h];
}
const loadImg=src=>new Promise((ok,ko)=>{const i=new Image();i.onload=()=>ok(i);i.onerror=ko;i.src=src});
function avgColor(img,box){const c=document.createElement('canvas');c.width=c.height=1;const x=c.getContext('2d');
  x.drawImage(img,box[0],box[1],box[2],box[3],0,0,1,1);const d=x.getImageData(0,0,1,1).data;return `rgb(${d[0]},${d[1]},${d[2]})`}
async function renderPage(f,c,size,fill){
  const img=await loadImg('demo/p/'+f.split('/').map(encodeURIComponent).join('/'));
  const W=img.naturalWidth,H=img.naturalHeight, R=size.w_px/size.h_px;
  const box=[c[0]*W,c[1]*H,c[2]*W,c[3]*H];
  const cv=document.createElement('canvas');cv.width=size.w_px;cv.height=size.h_px;const x=cv.getContext('2d');
  const cr=box[2]/box[3];
  if(Math.abs(cr-R)/R<=.015){x.drawImage(img,...box,0,0,cv.width,cv.height);return cv}
  // jiný poměr – doplnit okraje
  if(fill=='blur'||!fill){x.filter=`blur(${Math.round(cv.width/60)}px) brightness(0.92)`;
    const s=Math.max(cv.width/W,cv.height/H);x.drawImage(img,(cv.width-W*s)/2,(cv.height-H*s)/2,W*s,H*s);x.filter='none'}
  else{x.fillStyle=fill=='avg'?avgColor(img,box):fill;x.fillRect(0,0,cv.width,cv.height)}
  let w,h; if(cr>R){w=cv.width;h=w/cr}else{h=cv.height;w=h*cr}
  x.drawImage(img,...box,(cv.width-w)/2,(cv.height-h)/2,w,h);return cv;
}
const EXP={};
async function runExport(pid){
  const st=EXP[pid]={status:'běží',done:0,total:0};
  try{
    const p=DB.projects[pid], pay=payload(pid,p), tpl=p.template, S=p.state;
    const order=(tpl.title?[['T','000',tpl.title]]:[]).concat(pay.slots.map((s,i)=>[s.id,String(i+1).padStart(3,'0'),tpl.slot]));
    const label={T:'Titulní strana'};pay.slots.forEach(s=>label[s.id]=s.label+(s.sub?' ('+s.sub+')':''));
    st.total=order.length;st.missing=[];st.dir='Klikněte na tlačítko níže – stáhne se ZIP se všemi stranami.';
    if(!window.JSZip)throw new Error('nepodařilo se načíst knihovnu pro ZIP');
    const zip=new JSZip(), caps=[], rows=['poradi;slot;soubor;popisek;osoby'];
    for(const [sid,num,size] of order){
      const f=S.sel[sid];
      if(!f||!DATA.media[f]){st.missing.push(label[sid]);caps.push('');rows.push(`${num};${label[sid]};;;`);st.done++;continue}
      const col=(S.col||{})[sid];
      if(col&&col.cells&&col.cells.length&&window.colRects){
        const cv=document.createElement('canvas');cv.width=size.w_px;cv.height=size.h_px;const x=cv.getContext('2d');
        x.fillStyle=col.c||'#ffffff';x.fillRect(0,0,cv.width,cv.height);
        const rs=colRects(col.l,cv.width,cv.height,col.g||0);
        for(const [k,cell] of col.cells.entries()){const img=await loadImg('demo/p/'+cell.f.split('/').map(encodeURIComponent).join('/'));const r=rs[k],q=colSrc(img,cell,r);x.drawImage(img,q[0],q[1],q[2],q[3],r[0],r[1],r[2],r[3])}
        zip.file(num+'.jpg',await new Promise(ok=>cv.toBlob(ok,'image/jpeg',.92)));
        const cp=S.cap[f]||'';caps.push(cp);rows.push(`${num};${label[sid]};${col.cells.map(c=>c.f).join(' + ')};${cp.replace(/;/g,',')};`);
        st.done++;continue}
      const key=sid=='T'?'T':'S', c=(S.crop[f]||{})[key]||autocrop(DATA.media[f],size.w_px/size.h_px);
      const cv=await renderPage(f,c,size,(S.fill||{})[f]||'blur');
      const blob=await new Promise(ok=>cv.toBlob(ok,'image/jpeg',.92));
      zip.file(num+'.jpg',blob);
      const cp=S.cap[f]||'';caps.push(cp);rows.push(`${num};${label[sid]};${f};${cp.replace(/;/g,',')};${(S.who[f]||'').replace(/;/g,',')}`);
      st.done++;
    }
    zip.file('popisky.txt',(tpl.title?caps.slice(1):caps).join('\n')+'\n');
    zip.file('prehled.csv','﻿'+rows.join('\n')+'\n');
    st.blob=await zip.generateAsync({type:'blob'});
    st.files=st.done-st.missing.length;st.status='hotovo';
  }catch(e){st.status='chyba: '+e.message}
}
function download(blob,name){const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=name;document.body.appendChild(a);a.click();setTimeout(()=>{URL.revokeObjectURL(a.href);a.remove()},2000)}

/* ---------- API ---------- */
const NOPE='V ukázkové verzi to nejde – stáhněte si plnou verzi programu.';
async function handle(path,q,method,body){
  const parts=path.split('/').filter(Boolean).map(decodeURIComponent);  // ['api',...]
  const a=parts.slice(1);
  if(a[0]=='version')return {version:'ukázka',local:true};
  if(a[0]=='settings')return {jen_tento_pc:true,running_local:true};
  if(a[0]=='update')return {newer:false};
  if(a[0]=='network'||a[0]=='qr')throw [400,NOPE];
  if(a[0]=='doc'){const r=await fetch_('docs/'+({navod:'NAVOD.md',sablony:'SABLONY.md'}[a[1]]||'NAVOD.md'));return new Response(await r.text(),{status:r.status})}
  if(a[0]=='templates'){
    if(method=='POST'){const t={...body};t.id=t.id||slug(t.name);delete t.source;t.group='Vlastní šablony';
      DB.templates=DB.templates.filter(x=>x.id!=t.id).concat([t]);save()}
    return templates()}
  if(a[0]=='projects'){
    if(method=='POST'){let pid=slug(body.name),b=pid,n=2;while(DB.projects[pid])pid=`${b}-${n++}`;
      const tpl=templates().find(t=>t.id==body.template);
      DB.projects[pid]={name:body.name,source:SETS[body.source]?body.source:SET0,year:+body.year,template:tpl,recursive:false,sort:body.sort||'slot',noexif_u:body.noexif_u!==false,state:clone(EMPTY),version:0};
      save();return {id:pid}}
    return Object.entries(DB.projects).map(([id,p])=>({id,name:p.name,year:p.year,template:p.template.name,source:p.source,selected:Object.keys(p.state.sel).length}))}
  if(a[0]=='fs'){const pth=q.get('path')||'';
    if(!SETS[pth])return {path:'',dirs:Object.keys(SETS).map(s=>({name:s,path:s}))};
    return {path:pth,parent:'',dirs:[],images:SETS[pth].length}}
  if(a[0]=='p'){
    const pid=a[1],p=DB.projects[pid]; if(!p)throw [404,'projekt neexistuje'];
    const sub=a[2]||'';
    if(sub==''||sub=='scan')return payload(pid,p);
    if(sub=='settings'&&method=='POST'){if(SETS[body.source])p.source=body.source;for(const k of ['name','year','sort','noexif_u'])if(k in body)p[k]=k=='year'?+body[k]:body[k];
      if(body.template)p.template=body.template;p.version++;save();return payload(pid,p)}
    if(sub=='state'){const v=+(q.get('v')||-1);return v==p.version?{version:v,same:true}:{version:p.version,state:p.state}}
    if(sub=='ops'&&method=='POST'){applyOps(p,body);save();return {version:p.version,state:p.state}}
    if(sub=='autocrop'){const f=a.slice(3).join('/');return {crop:autocrop(DATA.media[f],+q.get('r'))}}
    if(sub=='export'){if(method=='POST'){if(EXP[pid]?.status=='běží')throw [409,'export už běží'];runExport(pid)}
      const e=EXP[pid]||{status:'nic'};const {blob,...rest}=e;return rest}
    if(sub=='open-export'){const e=EXP[pid];if(!e?.blob)throw [404,'export zatím není hotový'];
      download(e.blob,`${slug(p.name)}-do-tisku.zip`);return {ok:true}}
  }
  throw [404,'nenalezeno'];
}
const fetch_=window.fetch.bind(window);
window.fetch=async function(u,o){
  const s=typeof u=='string'?u:u.url;
  if(!/^api\//.test(s))return fetch_(u,o);
  const url=new URL(s,location.href), method=(o&&o.method)||'GET';
  let body=null;try{body=o&&o.body?JSON.parse(o.body):null}catch(e){}
  try{const r=await handle(url.pathname.replace(/^.*?\/api\//,'api/'),url.searchParams,method,body);
    if(r instanceof Response)return r;
    return new Response(JSON.stringify(r),{status:200,headers:{'Content-Type':'application/json'}})}
  catch(e){const [st,msg]=Array.isArray(e)?e:[500,String(e&&e.message||e)];
    return new Response(JSON.stringify({error:msg}),{status:st,headers:{'Content-Type':'application/json'}})}
};

/* ---------- obrázky: api/p/<id>/thumb|preview/<soubor> -> statické soubory ---------- */
const rw=v=>{const m=/^(?:.*\/)?api\/p\/[^/]+\/(thumb|preview)\/(.+)$/.exec(v||'');return m?`demo/${m[1]=='thumb'?'t':'p'}/${m[2]}`:v};
const desc=Object.getOwnPropertyDescriptor(HTMLImageElement.prototype,'src');
Object.defineProperty(HTMLImageElement.prototype,'src',{get(){return desc.get.call(this)},set(v){desc.set.call(this,rw(v))},configurable:true});
const fix=el=>{if(el.tagName=='IMG'){const s=el.getAttribute('src');const n=rw(s);if(n!==s)el.setAttribute('src',n)}};
new MutationObserver(ms=>{for(const m of ms){
  if(m.type=='attributes')fix(m.target);
  else m.addedNodes.forEach(n=>{if(n.nodeType==1){fix(n);n.querySelectorAll&&n.querySelectorAll('img').forEach(fix)}})}})
  .observe(document.documentElement,{subtree:true,childList:true,attributes:true,attributeFilter:['src']});

/* ---------- pruh „ukázková verze“ ---------- */
function banner(){
  if(document.getElementById('demoBar'))return;
  const b=document.createElement('div');b.id='demoBar';
  b.innerHTML=`<b>🐣 Ukázková verze</b> – běží jen v prohlížeči, změny se ukládají jen u vás. Fotky jsou ukázkové, export se stáhne jako ZIP.
   <a href="https://github.com/Kubacul/FotoKalendar/releases/latest/download/FotoKalendar-windows.zip">⬇ Stáhnout plnou verzi (Windows)</a>
   <a href="https://github.com/Kubacul/FotoKalendar" target="_blank">O programu</a>
   <a href="#" onclick="demoReset();return false">↺ Obnovit ukázku</a>`;
  document.body.prepend(b);
}
const css=document.createElement('style');
css.textContent=`#demoBar{background:#fff3c4;border-bottom:1px solid #e8d27a;padding:6px 14px;font-size:13px;display:flex;gap:14px;flex-wrap:wrap;align-items:center}#demoBar a{white-space:nowrap}`;
document.head.appendChild(css);
if(document.body)banner();else document.addEventListener('DOMContentLoaded',banner);
})();
