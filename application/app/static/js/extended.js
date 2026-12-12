(() => {
"use strict";
const money = n => "₹" + (Number(n || 0) / 100).toLocaleString("en-IN",{minimumFractionDigits:2,maximumFractionDigits:2});
async function call(url,opts={}) {
  const method=(opts.method||"GET").toUpperCase(), headers={...(opts.headers||{})};
  if(!["GET","HEAD","OPTIONS"].includes(method)){
    const c=await fetch("/api/csrf-token",{credentials:"same-origin"});
    const d=await c.json(); headers["X-CSRFToken"]=d.csrf_token;
    headers["Content-Type"]="application/json";
  }
  const r=await fetch(url,{...opts,method,headers,credentials:"same-origin"});
  if(!r.ok){const d=await r.json().catch(()=>({}));throw Error(d.error||"Request failed");}
  return r.headers.get("content-type")?.includes("json")?r.json():r.text();
}
function add(tag,attrs={},parent=document.body){
 const e=document.createElement(tag); Object.entries(attrs).forEach(([k,v])=>k==="text"?e.textContent=v:e.setAttribute(k,v)); parent.appendChild(e); return e;
}
function init(){
 if(document.getElementById("finance-plus"))return;
 const main=document.querySelector("#app-screen .main-content"); if(!main)return;
 const nav=add("section",{id:"finance-plus",class:"page-section hidden"},main);
 const title=add("h2",{text:"Finance Plus"},nav);
 const tabs=add("div",{},nav); tabs.style.cssText="display:flex;gap:8px;flex-wrap:wrap;margin:12px 0";
 const panel=add("div",{},nav);
 const names=["Overview","Income","Savings goals","Recurring","Reports"];
 function tab(name){const b=add("button",{type:"button",text:name},tabs);b.style.cssText="padding:9px 13px;border:1px solid #888;border-radius:8px;cursor:pointer";b.onclick=()=>load(name); }
 names.forEach(tab);
 const navButton=add("button",{type:"button",text:"Finance Plus"},document.querySelector("#app-screen nav")||document.querySelector("#app-screen .sidebar")||main);
 navButton.style.cssText="margin:8px;padding:9px;border-radius:8px;cursor:pointer";
 navButton.onclick=()=>{document.querySelectorAll("#app-screen .page-section").forEach(x=>x.classList.add("hidden"));nav.classList.remove("hidden");load("Overview");};
 function field(label,type="text",value=""){const wrap=add("label",{text:label+" "},panel);const input=add("input",{type,value},wrap);input.style.cssText="display:block;margin:5px 0 12px;padding:9px;max-width:320px;width:100%";return input;}
 function button(label,fn){const b=add("button",{type:"button",text:label},panel);b.style.cssText="padding:9px 14px;margin:5px;border-radius:7px;cursor:pointer";b.onclick=fn;return b;}
 function msg(t){add("p",{text:t},panel);}
 async function load(name){
  panel.replaceChildren(); title.textContent="Finance Plus — "+name;
  try{
   if(name==="Overview"){
    const r=await call("/api/reports/summary");
    msg("Income: "+money(r.income_paise));msg("Expenses: "+money(r.expenses_paise));msg("Balance: "+money(r.balance_paise));
    msg("Category breakdown:");
    r.category_breakdown.forEach(x=>msg(x.category+": "+money(x.amount_paise)));
   } else if(name==="Income"){
    const list=await call("/api/income");list.incomes.forEach(x=>msg(x.date+" · "+x.source+" · "+x.description+" · "+money(x.amount_paise)));
    const source=field("Source"),desc=field("Description"),amt=field("Amount INR","number"),day=field("Date","date",new Date().toISOString().slice(0,10));
    button("Add income",async()=>{try{await call("/api/income",{method:"POST",body:JSON.stringify({source:source.value,description:desc.value,amount:amt.value,date:day.value})});load(name);}catch(e){alert(e.message);}});
   } else if(name==="Savings goals"){
    const list=await call("/api/savings-goals");list.goals.forEach(x=>{msg(x.name+" · "+money(x.saved_paise)+" / "+money(x.target_paise)+" · "+x.progress+"%");button("Contribute to "+x.name,async()=>{const v=prompt("Contribution amount in INR");if(v)try{await call("/api/savings-goals/"+x.id+"/contributions",{method:"POST",body:JSON.stringify({amount:v})});load(name);}catch(e){alert(e.message);}});});
    const n=field("Goal name"),t=field("Target INR","number"),d=field("Target date (optional)","date");
    button("Create goal",async()=>{try{await call("/api/savings-goals",{method:"POST",body:JSON.stringify({name:n.value,target:t.value,target_date:d.value||null})});load(name);}catch(e){alert(e.message);}});
   } else if(name==="Recurring"){
    const list=await call("/api/recurring");list.recurring.forEach(x=>msg(x.kind+" · "+x.description+" · "+money(x.amount_paise)+" · "+x.frequency+" · next "+x.next_date+" · "+(x.active?"Active":"Paused")));
    const kind=field("Type (income or expense)"),desc=field("Description"),amt=field("Amount INR","number"),freq=field("Frequency (daily, weekly, monthly, yearly)"),day=field("Next date","date",new Date().toISOString().slice(0,10)),source=field("Income source (income only)"),cat=field("Expense category ID (expense only)","number");
    msg("Recurring schedules are saved for tracking; they do not automatically post transactions.");
    button("Save recurring schedule",async()=>{try{await call("/api/recurring",{method:"POST",body:JSON.stringify({kind:kind.value,description:desc.value,amount:amt.value,frequency:freq.value,next_date:day.value,source:source.value,category_id:cat.value})});load(name);}catch(e){alert(e.message);}});
   } else if(name==="Reports"){
    const start=field("Start date","date",new Date(new Date().getFullYear(),0,1).toISOString().slice(0,10)),end=field("End date","date",new Date().toISOString().slice(0,10));
    button("Show report",async()=>{try{const r=await call("/api/reports/summary?start_date="+start.value+"&end_date="+end.value);msg("Income: "+money(r.income_paise));msg("Expenses: "+money(r.expenses_paise));msg("Net balance: "+money(r.balance_paise));r.category_breakdown.forEach(x=>msg(x.category+": "+money(x.amount_paise)));}catch(e){alert(e.message);}});
    button("Download CSV",()=>{window.location.href="/api/reports/export.csv?start_date="+start.value+"&end_date="+end.value;});
   }
  }catch(e){msg("Could not load this section: "+e.message);}
 }
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
const observer=new MutationObserver(()=>{if(document.querySelector("#app-screen:not(.hidden)"))init();});
observer.observe(document.documentElement,{subtree:true,attributes:true,attributeFilter:["class"]});
})();
