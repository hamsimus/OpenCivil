/* SPDX-License-Identifier: GPL-3.0-only */
"use strict";
let templates, registerKey, registerGroup;

let registerData, registerPage=0;
const pageSize=50;

function renderRegisterPage(page){
  const q=$("register-search").value.toLocaleLowerCase("tr");
  const rows=registerData.rows.filter(r=>r.values.some(v=>v.toLocaleLowerCase("tr").includes(q)));
  const pages=Math.max(1,Math.ceil(rows.length/pageSize));
  registerPage=Math.min(pages-1,Math.max(0,page));
  $("register-body").replaceChildren();
  rows.slice(registerPage*pageSize,(registerPage+1)*pageSize).forEach(registerRow);
  if(!registerData.rows.length)registerRow();
  $("register-back").disabled=registerPage===0;
  $("register-next").disabled=registerPage===pages-1;
  $("register-page").textContent=(registerPage+1)+" / "+pages+" · "+rows.length+" sonuç";
}

function registerDirty(){
  return !!document.querySelector("#register-body .dirty");
}

function registerUrl(key){return base()+"/registers/"+key;}

function registerSummary(data){
  const totals=Object.entries(data.totals).map(([label,value])=>label+" ∑ "+value);
  $("register-summary").textContent=[data.rows.length+" kayıt · "+state.currency,...totals].join("   |   ");
}

function registerRow(record){
  const tr=row($("register-body"));
  const fields=templates[registerKey].columns;
  const inputs=fields.map((field,i)=>{
    const el=input(record?.values[i],field.label);
    el.maxLength=500;
    if(field.numeric)el.inputMode="decimal";
    el.oninput=()=>changed(tr);
    cell(tr,el);
    return el;
  });
  const version=cell(tr,record ? "R"+record.revision : "Yeni");
  const actions=cell(tr,button("Kaydet",async()=>{
    const values=inputs.map((el,i)=>fields[i].numeric && el.value.trim() ? decimal(el.value) : el.value.trim());
    if(!values[0])throw Error(fields[0].label+" girin.");
    const path=registerUrl(registerKey);
    const saved=await request(path,"POST",{values,entry:record?.id,revision:record?.revision});
    record={...saved,values};
    inputs.forEach((el,i)=>el.value=values[i]);
    version.textContent="R"+record.revision;
    tr.classList.remove("dirty");
    status("Altlık satırı kaydedildi.");
    registerData=await request(path);
    registerSummary(registerData);
    if(!registerDirty())renderRegisterPage(registerPage);
  }));
  actions.append(button("Vazgeç",()=>{
    if(!record){tr.remove();return;}
    inputs.forEach((el,i)=>el.value=record.values[i]);
    tr.classList.remove("dirty");
    if(!registerDirty())renderRegisterPage(registerPage);
  }));
  return inputs[0];
}

async function loadRegisters(group,key){
  templates ??=await request("/api/registers");
  const groups=[...new Set(Object.values(templates).map(t=>t.group))];
  group ??=groups[0];
  const choices=Object.keys(templates).filter(k=>templates[k].group===group);
  key ??=choices[0];
  const data=await request(registerUrl(key));
  registerKey=key;
  registerGroup=group;
  for(const [select,ids,selected] of [[$("register-group"),groups,group],[$("register-key"),choices,key]]){
    select.replaceChildren(...ids.map(id=>new Option(templates[id]?.name ?? id,id)));
    select.value=selected;
  }
  $("register-search").value="";
  $("register-title").textContent=templates[key].name;
  $("register-head").replaceChildren();
  const header=row($("register-head"));
  for(const label of [...templates[key].columns.map(c=>c.label),"Sürüm","İşlem"]){
    const th=document.createElement("th");th.textContent=label;header.append(th);
  }
  registerData=data;
  renderRegisterPage(0);
  registerSummary(data);
}

function initRegisters(){
  enableGrid($("register-body"));
  $("register-add").onclick=()=>registerRow().focus();
  $("register-search").oninput=()=>{
    if(registerDirty()){
      status("Aramadan önce düzenlenen satırları kaydedin veya değişikliklerden vazgeçin.",true);
      return;
    }
    renderRegisterPage(0);
  };
  for(const [id,step] of [["register-back",-1],["register-next",1]]){
    $(id).onclick=()=>{
      if(!registerDirty()||canReload())renderRegisterPage(registerPage+step);
    };
  }
  for(const id of ["register-group","register-key"]){
    $(id).onchange=run(async()=>{
      const group=$("register-group").value;
      const key=id==="register-key" ? $("register-key").value : undefined;
      $("register-group").value=registerGroup;
      $("register-key").value=registerKey;
      if(document.querySelector("#register-body .dirty")&&!canReload())return;
      await loadRegisters(group,key);
    });
  }
}
