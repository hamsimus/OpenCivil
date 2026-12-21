/* SPDX-License-Identifier: GPL-3.0-only */
"use strict";
const $ = id => document.getElementById(id);
const state = { project: "", currency: "", items: [], estimates: [], estimate: "", busy: false };
const kinds = {contract:"Sözleşme", estimate:"Keşif", new:"Yeni fiyat", revised:"Revize"};
function status(message, error=false) {
  $("status").textContent=message; $("status").classList.toggle("error",error);
}
async function request(path, method="GET", body) {
  const options={method,cache:"no-store"};
  if(body!==undefined){options.headers={"Content-Type":"application/json"};options.body=JSON.stringify(body);}
  const r=await fetch(path,options);
  const data=await r.json();
  if(!r.ok) throw Error(typeof data.detail==="string"?data.detail:JSON.stringify(data.detail||data));
  return data;
}
function run(fn) {
  return async event=>{
    if(event)event.preventDefault();
    if(state.busy)return;
    state.busy=true; document.body.inert=true;
    try{await fn(event);}catch(e){status(e.message||String(e),true);}
    finally{state.busy=false;document.body.inert=false;}
  };
}
function base(){return "/api/projects/"+encodeURIComponent(state.project);}
function formData(form){return Object.fromEntries(new FormData(form).entries());}
function decimal(value) {
  const s=String(value).trim().replace(",",".");
  if(!/^\d+(\.\d{1,9})?$/.test(s))throw Error("Geçerli bir negatif olmayan sayı girin (en fazla 9 ondalık).");
  return s;
}
function options(select, rows, selected, placeholder="Seçiniz") {
  select.replaceChildren(new Option(placeholder,""));
  for(const row of rows)select.add(new Option(row.label,String(row.id)));
  if(rows.some(r=>String(r.id)===String(selected)))select.value=String(selected);
}
function row(body){const tr=document.createElement("tr");body.append(tr);return tr;}
function cell(tr, value, className="") {
  const td=document.createElement("td");td.className=className;
  if(value instanceof Node)td.append(value);else td.textContent=value??"—";
  tr.append(td);return td;
}
function input(value,label){const el=document.createElement("input");el.value=value??"";el.setAttribute("aria-label",label);return el;}
function button(text,handler){const b=document.createElement("button");b.type="button";b.textContent=text;b.addEventListener("click",run(handler));return b;}
function changed(tr){tr.classList.add("dirty");}
function dirty(){return !!document.querySelector("tr.dirty, #pricing.dirty");}
function canReload(){return !dirty()||window.confirm("Kaydedilmemiş tablo düzenlemeleri silinecek. Devam edilsin mi?");}
window.addEventListener("beforeunload",event=>{if(dirty()){event.preventDefault();event.returnValue="";}});
function cents(s) {
  const m=/^(-?)(\d+)(?:\.(\d{1,2}))?$/.exec(String(s));
  if(!m)throw Error("Beklenmeyen parasal sonuç.");
  const n=BigInt(m[2])*100n+BigInt((m[3]||"").padEnd(2,"0"));
  return m[1]?-n:n;
}
function displayDecimal(value){
  const [integer,fraction]=String(value).split(".");
  return BigInt(integer).toLocaleString("tr-TR")+(fraction ? ","+fraction : "");
}
function amount(n) {
  const a=n<0n?-n:n;return (n<0n?"−":"")+(a/100n).toLocaleString("tr-TR")+","+String(a%100n).padStart(2,"0")+" "+state.currency;
}
function sum(rows,key){return rows.reduce((n,r)=>n+cents(r[key]),0n);}
function clearComparison(){$("report").disabled=true;$("report").onclick=null;$("scenario-totals").hidden=true;$("comparison-rows").replaceChildren();$("comparison-total").textContent="—";}
async function loadProjects(preferred=state.project){
  const projects=await request("/api/projects");
  options($("project"),projects.map(p=>({id:p.id,label:p.name+" · "+p.currency})),preferred,"Proje seçiniz");
  if(!$("project").value&&projects.length)$("project").value=String(projects[0].id);
  state.project=$("project").value;state.currency=projects.find(p=>String(p.id)===state.project)?.currency||"";
  await loadWorkspace();
}
async function loadWorkspace(){
  $("workspace").hidden=true;
  clearComparison();$("rebar-result").textContent="";
  if(!state.project){status("Başlamak için yerel bir proje oluşturun.");return;}
  const [items,estimates]=await Promise.all([request(base()+"/items"),request(base()+"/estimates")]);
  state.items=items;state.estimates=estimates;
  renderItems();
  const itemOptions=items.map(i=>({id:i.id,label:i.code+" · "+i.description}));
  options($("price-item"),itemOptions,$("price-item").value);
  if(!$("price-item").value&&items.length)$("price-item").value=String(items[0].id);
  const estOptions=estimates.map(e=>({id:e.id,label:e.name}));
  for(const id of ["estimate-select","compare-a","compare-b"])options($(id),estOptions,$(id).value);
  if(!$("estimate-select").value&&estimates.length)$("estimate-select").value=String(estimates[0].id);
  state.estimate=$("estimate-select").value;
  await loadRegisters();await loadPricing();await loadPrices();await loadEstimate();
  $("workspace").hidden=false;
  status("Proje hazır · veriler yerel SQLite çalışma alanından okunuyor.");
}
function renderItems(){
  const body=$("item-rows");body.replaceChildren();
  for(const i of state.items){
    const tr=row(body);tr.dataset.search=(i.code+" "+i.description).toLocaleLowerCase("tr");
    cell(tr,i.code);const edit=input(i.description,i.code+" açıklama");edit.className="description";edit.maxLength=2000;
    edit.addEventListener("input",()=>changed(tr));cell(tr,edit);cell(tr,i.unit);
    cell(tr,button("Kaydet",async()=>{
      await request(base()+"/items/"+i.id,"PATCH",{description:edit.value});
      i.description=edit.value;tr.dataset.search=(i.code+" "+i.description).toLocaleLowerCase("tr");
      tr.classList.remove("dirty");status("Poz açıklaması kaydedildi. Diğer ekranlar yenilemede güncellenir.");
    }));
  }filterItems();
}
function filterItems(){const q=$("search").value.toLocaleLowerCase("tr");for(const tr of $("item-rows").children)tr.hidden=!tr.dataset.search.includes(q);}
async function loadPrices(){
  const body=$("price-rows");body.replaceChildren();
  const id=$("price-item").value;if(!id)return;
  for(const p of await request(base()+"/items/"+id+"/prices")){
    const tr=row(body);cell(tr,kinds[p.kind]||p.kind);cell(tr,p.version);cell(tr,displayDecimal(p.amount)+" "+state.currency,"money");cell(tr,p.source);
  }
}
async function updateTotal(){
  const rows=await request(base()+"/estimates/"+state.estimate+"/lines");
  $("estimate-total").textContent=amount(sum(rows,"total"));clearComparison();return rows;
}
async function loadEstimate(){
  const body=$("estimate-rows");body.replaceChildren();$("estimate-total").textContent="—";
  if(!state.estimate)return;
  const existing=await updateTotal();const mapped=new Map(existing.map(r=>[r.id,r]));
  const byItem=new Map(state.items.map(item=>[item.id,[]]));
  for(const p of await request(base()+"/price-options"))byItem.get(p.item_id)?.push(p);
  const prices=state.items.map(item=>byItem.get(item.id));
  for(let n=0;n<state.items.length;n++){
    const i=state.items[n], saved=mapped.get(i.id),tr=row(body);
    cell(tr,i.code);cell(tr,i.description);cell(tr,i.unit);
    const sel=document.createElement("select");sel.setAttribute("aria-label",i.code+" fiyat versiyonu");
    options(sel,prices[n].map(p=>({id:p.id,label:(kinds[p.kind]||p.kind)+" v"+p.version+" · "+displayDecimal(p.amount)})),saved?.price_id,"Fiyat seç");
    const qty=input(saved?.quantity??"",i.code+" miktar");qty.inputMode="decimal";
    for(const el of [sel,qty])el.addEventListener("input",()=>changed(tr));
    cell(tr,sel);cell(tr,qty);const total=cell(tr,saved ? amount(cents(saved.total)) : "—","money");
    const save=button("Kaydet",async()=>{
      if(!sel.value)throw Error("Önce fiyat versiyonu seçin.");
      await request(base()+"/estimates/"+state.estimate+"/lines/"+i.id,"PUT",{price_id:Number(sel.value),quantity:decimal(qty.value)});
      const rows=await updateTotal();const stored=rows.find(r=>r.id===i.id);
      total.textContent=amount(cents(stored.total));qty.value=stored.quantity;tr.classList.remove("dirty");status(i.code+" keşif satırı kaydedildi.");
    });
    save.disabled=!prices[n].length;cell(tr,save);
  }
}
for(const b of document.querySelectorAll("nav button"))b.addEventListener("click",()=>{
  for(const other of document.querySelectorAll("nav button"))other.classList.toggle("active",other===b);
  for(const p of document.querySelectorAll(".page"))p.hidden=p.id!==b.dataset.page;
});
$("project").addEventListener("change",run(async()=>{if(!canReload()){$("project").value=state.project;return;}const id=$("project").value;state.estimate="";for(const key of ["estimate-select","compare-a","compare-b","price-item"])$(key).value="";await loadProjects(id);}));
$("project-form").addEventListener("submit",run(async e=>{if(!canReload())return;const p=await request("/api/projects","POST",formData(e.target));e.target.reset();await loadProjects(String(p.id));status("Yeni proje kaydedildi.");}));
$("item-form").addEventListener("submit",run(async e=>{if(!canReload())return;await request(base()+"/items","POST",formData(e.target));e.target.reset();await loadWorkspace();status("Poz eklendi.");}));
$("search").addEventListener("input",filterItems);
$("price-item").addEventListener("change",run(loadPrices));
$("price-form").addEventListener("submit",run(async e=>{if(!canReload())return;const id=$("price-item").value;if(!id)throw Error("Poz seçin.");const d=formData(e.target);d.amount=decimal(d.amount);await request(base()+"/items/"+id+"/prices","POST",d);e.target.querySelector('[name="amount"]').value="";e.target.querySelector('[name="source"]').value="";await loadWorkspace();status("Yeni fiyat versiyonu kaydedildi.");}));
$("estimate-form").addEventListener("submit",run(async e=>{if(!canReload())return;const r=await request(base()+"/estimates","POST",formData(e.target));e.target.reset();await loadWorkspace();$("estimate-select").value=String(r.id);state.estimate=String(r.id);await loadEstimate();status("Keşif oluşturuldu.");}));
$("estimate-select").addEventListener("change",run(async()=>{if(!canReload()){$("estimate-select").value=state.estimate;return;}state.estimate=$("estimate-select").value;await loadWorkspace();}));
$("compare-form").addEventListener("submit",run(async()=>{
  const a=$("compare-a").value,b=$("compare-b").value;
  if(!a||!b||a===b)throw Error("İki farklı keşif seçin.");
  clearComparison();
  const data=await request(base()+"/comparison?"+new URLSearchParams({a,b}));
  for(const r of data){
    const tr=row($("comparison-rows"));
    cell(tr,r.code);cell(tr,r.unit);
    for(const x of [r.a,r.b]){
      cell(tr,x ? displayDecimal(x.quantity) : null);
      cell(tr,x ? kinds[x.kind]+" v"+x.version+" · "+displayDecimal(x.amount) : null,"money");
      cell(tr,x ? amount(cents(x.total)) : null,"money");
    }
    cell(tr,r.quantity_a_minus_b,"money");cell(tr,amount(cents(r.difference_a_minus_b)),"money");
  }
  $("scenario-totals").hidden=false;
  $("total-a").textContent=amount(sum(data,"total_a"));
  $("total-b").textContent=amount(sum(data,"total_b"));
  $("comparison-total").textContent=amount(sum(data,"difference_a_minus_b"));
  $("report").disabled=!data.length;
  $("report").onclick=()=>downloadComparison(a,b,data);
  status("Kayıtlı keşifler karşılaştırıldı. Kaydedilmemiş değişiklikler dahil değildir.");
}));
for(const id of ["compare-a","compare-b"])$(id).addEventListener("change",clearComparison);
$("rebar-form").addEventListener("submit",run(async e=>{$("rebar-result").textContent="";const data=formData(e.target);for(const k in data)data[k]=decimal(data[k]);const r=await request("/api/calculations/rebar-balance","POST",data);$("rebar-result").textContent=["Mevcut: "+r.available_kg+" kg","Tüketilen: "+r.consumed_kg+" kg","Açıklanamayan fark: "+r.residual_kg+" kg","Fark oranı: "+(r.residual_pct??"Hesaplanamaz")+(r.residual_pct===null?"":" %"),r.needs_reconciliation?"Uyarı: kütle dengesi kontrol edilmeli.":"Farkın nedenini ayrıca doğrulayın."].join("\n");status("Kütle dengesi hesaplandı (kayıt oluşturulmadı).");}));
initRegisters();
initPricing();
run(async()=>{await request("/api/health");await loadProjects();})();

function downloadComparison(a,b,data){
  const rows=[["Proje","Para","A","B","Poz","Birim","A miktar","A fiyat ID","A fiyat","A tutar",
    "B miktar","B fiyat ID","B fiyat","B tutar","Miktar A-B","Tutar A-B"]];
  const literal=value=>"'"+String(value).replace(/[\t\r\n]/g," ");
  for(const r of data){
    const fields=[state.project,literal(state.currency),a,b,literal(r.code),literal(r.unit)];
    for(const side of [r.a,r.b])fields.push(side?.quantity,side?.price_id,side?.amount,side?.total);
    rows.push([...fields,r.quantity_a_minus_b,r.difference_a_minus_b]);
  }
  const file=new Blob(["\uFEFF",rows.map(r=>r.join("\t")).join("\r\n")],{type:"text/tab-separated-values"});
  const link=document.createElement("a");
  link.href=URL.createObjectURL(file);
  link.download="opencivil-"+state.project+"-"+a+"-"+b+".tsv";
  link.click();
  setTimeout(()=>URL.revokeObjectURL(link.href),10000);
}
