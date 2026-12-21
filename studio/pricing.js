/* SPDX-License-Identifier: GPL-3.0-only */
"use strict";
const pricingState = {item:"", revision:"", revisions:[], rates:[]};

function enableGrid(body) {
  body.addEventListener("keydown", event => {
    if(event.target.tagName !== "INPUT" || event.isComposing) return;
    if(!["ArrowUp","ArrowDown","Enter"].includes(event.key)) return;
    event.preventDefault();
    const td = event.target.closest("td");
    const rows = [...body.rows].filter(r => !r.hidden);
    const step = event.key==="ArrowUp" || event.shiftKey ? -1 : 1;
    const next = rows[rows.indexOf(td.parentElement)+step]?.cells[td.cellIndex]?.querySelector("input");
    if(next){next.focus();next.select();}
  });
}

function editedAnalysis(){
  recordEdit();
  $("pricing").classList.add("dirty");
  $("propose").disabled=true;
  $("analysis-result").textContent="Kaydedilmemiş değişiklikler";
  $("trace").textContent="";
  for(const td of $("analysis-lines").querySelectorAll(".derived"))td.textContent="—";
}

function appendResource(r, coefficient="", total=null){
  const tr=row($("analysis-lines"));
  cell(tr,tr.rowIndex);
  tr.dataset.rate=r.rate_id ?? r.id;
  cell(tr,r.code+" v"+(r.rate_version ?? r.version)+" · "+r.description);
  cell(tr,r.unit);cell(tr,r.source);cell(tr,r.rate,"money");
  const edit=input(coefficient,r.code+" katsayı");
  edit.inputMode="decimal";
  edit.addEventListener("input",editedAnalysis);
  cell(tr,edit);cell(tr,total,"money derived");
  const actions=cell(tr,button("Çoğalt",()=>{appendResource(r,edit.value);editedAnalysis();}));
  actions.append(button("Sil",()=>{tr.remove();editedAnalysis();}));
}

function renderRates(){
  const q=$("rate-search").value.toLocaleLowerCase("tr");
  $("rates").replaceChildren();
  for(const r of pricingState.rates){
    if(![r.code,r.description,r.source].join(" ").toLocaleLowerCase("tr").includes(q))continue;
    const tr=row($("rates"));
    cell(tr,r.code+" v"+r.version);cell(tr,r.description);
    cell(tr,$("rate-form").querySelector('option[value="'+r.category+'"]').textContent);
    cell(tr,r.unit);cell(tr,r.rate+" "+state.currency,"money");cell(tr,r.source);
    cell(tr,button("Ekle",()=>{
      if(!pricingState.item)throw Error("Önce poz seçin.");
      appendResource(r);editedAnalysis();
    }));
  }
}

function showRevision(){
  const id=$("revision").value;
  pricingState.revision=id;
  const entry=pricingState.revisions.find(r=>String(r.id)===id);
  const s=entry?.snapshot;
  $("pricing").classList.remove("dirty");
  $("analysis-lines").replaceChildren();
  $("markup").value=s?.markup_pct ?? "";
  $("trace").textContent=s ? JSON.stringify(s,null,2) : "";
  $("propose").disabled=!s || !!entry.price_id;
  $("analysis-result").textContent=s ?
    "Doğrudan "+s.direct_cost+" + ilave "+s.markup_amount+" → Öneri "+s.proposed_unit_price+
    " "+s.output.currency+"/"+s.output.unit+(entry.price_id?" · Fiyat #"+entry.price_id:"") : "";
  for(const line of s?.lines ?? [])appendResource(line,line.coefficient,line.amount);
  resetHistory();
}

function analysisPath(item){return base()+"/items/"+item+"/analyses";}
async function loadRevisions(item, selected=""){
  const revisions=item ? await request(analysisPath(item)) : [];
  pricingState.item=item;
  pricingState.revisions=revisions;
  options($("revision"),revisions.map(r=>({id:r.id,label:"R"+r.revision+" · "+r.snapshot.proposed_unit_price})),selected,"Yeni analiz");
  showRevision();
}

async function loadPricing(){
  $("rate-form").reset();$("rate-search").value="";
  pricingState.rates=await request(base()+"/rates");
  renderRates();
  options($("output"),state.items.map(i=>({id:i.id,label:i.code+" · "+i.unit+" · "+i.description})),
    state.items[0]?.id);
  await loadRevisions($("output").value);
}

function initPricing(){
  initBatch();
  for(const id of ["item-rows","estimate-rows","analysis-lines"])enableGrid($(id));
  $("markup").addEventListener("input",editedAnalysis);
  $("rate-search").addEventListener("input",renderRates);
  $("rate-form").addEventListener("submit",run(async e=>{
    const data=formData(e.target);
    data.rate=decimal(data.rate);
    await request(base()+"/rates","POST",data);
    pricingState.rates=await request(base()+"/rates");
    e.target.reset();$("rate-search").value="";renderRates();status("Rayiç sürümü kaydedildi.");
  }));
  $("output").addEventListener("change",run(async()=>{
    const item=$("output").value;
    $("output").value=pricingState.item;
    if($("pricing").classList.contains("dirty") && !canReload())return;
    await loadRevisions(item);
    $("output").value=item;
  }));
  $("revision").addEventListener("change",()=>{
    if($("pricing").classList.contains("dirty") && !canReload())$("revision").value=pricingState.revision;
    else showRevision();
  });
  $("save-analysis").addEventListener("click",run(async()=>{
    const item=pricingState.item;
    if(!item || !$("analysis-lines").rows.length)throw Error("Poz seçin ve rayiç ekleyin.");
    const rows=[...$("analysis-lines").rows].map(tr=>({
      rate_id:Number(tr.dataset.rate), coefficient:decimal(tr.querySelector("input").value)
    }));
    const saved=await request(analysisPath(item),"POST",{rows,markup_pct:decimal($("markup").value)});
    await loadRevisions(item,saved.id);
    status("Analiz revizyonu kaydedildi.");
  }));
  $("propose").addEventListener("click",run(async()=>{
    if(document.querySelector("#estimate-rows .dirty"))throw Error("Önce keşif düzenlemelerini kaydedin.");
    const id=pricingState.revision;
    const revision=pricingState.revisions.find(r=>String(r.id)===id);
    const s=revision.snapshot;
    if(!window.confirm(s.output.code+" · R"+revision.revision+" · "+s.proposed_unit_price+
      " "+s.output.currency+"/"+s.output.unit+"\nKaynak ve katsayıları kontrol ettiniz mi? Öneri oluşturulsun mu?"))return;
    await request(base()+"/analyses/"+id+"/proposal","POST",{});
    await loadRevisions(pricingState.item,id);
    $("price-item").value=pricingState.item;
    await loadPrices();await loadEstimate();
    status("Öneri oluşturuldu. Keşifte kullanmak için fiyat sürümünü seçip kaydedin.");
  }));
}

// History belongs to the active draft only, never to saved revisions.
let historyIndex=0;
const drafts=[];
function draft(){
  return {markup:$("markup").value, lines:[...$("analysis-lines").rows].map((tr,i)=>{
    tr.cells[0].textContent=i+1;
    return [Number(tr.dataset.rate),tr.querySelector("input").value];
  })};
}
function updateHistory(){
  $("batch-undo").disabled=historyIndex===0;
  $("batch-redo").disabled=historyIndex===drafts.length-1;
}
function resetHistory(){
  drafts.splice(0,drafts.length,draft());
  historyIndex=0;
  updateHistory();
}
function recordEdit(){
  const current=draft();
  if(JSON.stringify(current)===JSON.stringify(drafts[historyIndex]))return;
  drafts.splice(historyIndex+1,Infinity,current);
  if(drafts.length>51)drafts.shift();
  historyIndex=drafts.length-1;
  updateHistory();
}
function moveHistory(step){
  const entry=drafts[historyIndex+step];
  if(!entry)return;
  historyIndex+=step;
  $("markup").value=entry.markup;
  $("analysis-lines").replaceChildren();
  const rates=new Map(pricingState.rates.map(r=>[r.id,r]));
  for(const [id,value] of entry.lines)appendResource(rates.get(id),value);
  editedAnalysis();
  updateHistory();
}
function initBatch(){
  let selected=[], values=[];
  $("batch-undo").onclick=()=>moveHistory(-1);
  $("batch-redo").onclick=()=>moveHistory(1);
  $("batch-open").onclick=()=>{
    const first=$("first-row").valueAsNumber,last=$("last-row").valueAsNumber;
    const inputs=[...$("analysis-lines").querySelectorAll("input")];
    if(!Number.isInteger(first)||!Number.isInteger(last)||first<1||last<first||last>inputs.length||last>500){
      status("Mevcut satırlar içinde geçerli bir aralık seçin (1–500).",true);
      return;
    }
    selected=inputs.slice(first-1,last);
    $("batch-input").value="";
    $("batch-preview").textContent=selected.length+" satır seçildi.";
    $("batch-apply").disabled=true;
    $("batch").showModal();
  };
  $("batch-cancel").onclick=()=>$("batch").close();
  $("batch-input").oninput=()=>{
    $("batch-apply").disabled=true;
    try{
      const lines=$("batch-input").value.replace(/\n$/,"").split("\n");
      if(lines.length!==1 && lines.length!==selected.length)throw Error("Satır sayısı seçimle uyuşmuyor.");
      values=selected.map((_,i)=>{
        const raw=lines.length===1 ? lines[0] : lines[i];
        if(raw.includes("\t") || raw.length>40)throw Error("Tek sütun ve en fazla 40 karakter girin.");
        const value=decimal(raw);
        const [whole,fraction=""]=value.split(".");
        if(BigInt(whole+fraction.padEnd(9,"0"))>10n**24n)throw Error("Katsayı sınırı aşıldı.");
        return value;
      });
      $("batch-preview").textContent=selected.map((el,i)=>
        el.closest("tr").rowIndex+" · "+el.getAttribute("aria-label")+"  "+(el.value||"—")+" → "+values[i]).join("\n");
      $("batch-apply").disabled=false;
    }catch(error){$("batch-preview").textContent=error.message;}
  };
  $("batch-apply").onclick=()=>{
    selected.forEach((el,i)=>el.value=values[i]);
    editedAnalysis();
    $("batch").close();
  };
}
