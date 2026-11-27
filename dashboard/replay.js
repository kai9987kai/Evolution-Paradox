const el=id=>document.getElementById(id);
const svg=(body,w=360,h=132)=>`<svg class="chart" viewBox="0 0 ${w} ${h}" role="img">${body}</svg>`;
const line=(x,y,u,v,color="#adb9aa")=>`<line x1="${x}" y1="${y}" x2="${u}" y2="${v}" stroke="${color}"/>`;
const label=(x,y,s)=>`<text x="${x}" y="${y}">${s}</text>`;
function chart(values,t,max,unit){
  const x=i=>30+310*i/(values.length-1), y=v=>103-80*v/max;
  const path=values.map((v,i)=>(i?"L":"M")+x(i)+" "+y(v)).join(" ");
  return svg(line(30,103,340,103)+line(x(t),18,x(t),103,"#af8439")+
    label(3,27,max)+label(12,106,"0")+label(30,122,"0")+label(300,122,"tick "+(values.length-1))+
    label(48,13,unit)+`<path d="${path}" fill="none" stroke="#227057" stroke-width="2"/>`);
}
for(const name of Object.keys(LAB.worlds))el("world").add(new Option(name.replaceAll("-"," · "),name));
el("world").value="diversity-diverse-changing";
function draw(){
  const d=LAB.worlds[el("world").value], t=+el("tick").value, rows=d.history, r=rows[t], living=d.maps[t];
  el("clock").textContent=t+" / 63";
  el("counts").textContent=r.pop+" organisms · "+r.genotypes+" genotypes · "+r.births+" births";
  el("cells").innerHTML=Array.from({length:8},(_,i)=>`<div class="patch"><small>Patch ${i+1}</small>${living.filter(a=>a[1]===i).map(a=>`<span title="Organism ${a[0]}"></span>`).join("")}</div>`).join("");
  for(const [id,metric,max,unit] of [["pop","pop",40,"organisms"],["learning","accuracy",1,"fraction correct"],["innovation","solutions",24,"successful tuples"]]){
    el(id).innerHTML=chart(rows.map(r=>r[metric]),t,max,unit);
  }
  el("traits").innerHTML=svg(["Bias","Memory","Defence","Sharing"].map((s,i)=>{
    const count=living.filter(a=>a[i+2]).length;
    return label(3,18+29*i,s)+`<rect x="65" y="${7+29*i}" width="${210*count/Math.max(1,r.pop)}" height="14" fill="#538663"/>`+label(285,18+29*i,count+" / "+r.pop);
  }).join(""));
  if(el("tree").parentElement.open){
    const family=d.lineage.filter(a=>a[2]<=t+1), py=id=>10+id*6, px=b=>10+b*8, byId=new Map(family.map(a=>[a[0],a]));
    el("tree").innerHTML=svg(family.map(([id,parent,b])=>(parent===null?"":line(px(byId.get(parent)[2]),py(parent),px(b),py(id)))+`<circle cx="${px(b)}" cy="${py(id)}" r="2.1" fill="#226952"><title>Organism ${id}, parent ${parent??"founder"}</title></circle>`).join(""),540,20+6*family.length);
  }
}
el("tick").oninput=el("world").onchange=draw;
el("tree").parentElement.ontoggle=draw;
let timer;
el("play").onclick=()=>{
  if(timer){clearInterval(timer);timer=null;el("play").textContent="Play";return;}
  el("play").textContent="Pause";
  timer=setInterval(()=>{el("tick").value=(+el("tick").value+1)%64;draw()},250);
};
const points=LAB.aggregates.filter(r=>r.stage==="primary");
const px=v=>40+270*v/16, py=v=>106-80*v/16;
const edge=points.filter(p=>!points.some(q=>q!==p&&q.genotypes>=p.genotypes&&q.post_pop>=p.post_pop&&(q.genotypes>p.genotypes||q.post_pop>p.post_pop))).sort((a,b)=>a.genotypes-b.genotypes);
el("frontier").innerHTML=svg(line(40,106,325,106)+line(40,20,40,106)+label(40,122,"0")+label(210,122,"mean genotypes → 16")+label(4,14,"post-shock organisms (0–16)")+
  edge.slice(1).map((p,i)=>line(px(edge[i].genotypes),py(edge[i].post_pop),px(p.genotypes),py(p.post_pop),"#be8533")).join("")+
  points.map(p=>`<circle cx="${px(p.genotypes)}" cy="${py(p.post_pop)}" r="3" fill="#286a55"><title>${p.cell}: ${p.genotypes.toFixed(2)} genotypes, ${p.post_pop.toFixed(2)} organisms</title></circle>`).join(""));
el("contrast").textContent="Mean difference "+LAB.stats.effect.toFixed(2)+" organisms (95% paired interval "+LAB.stats.interval.map(v=>v.toFixed(2)).join(" to ")+").";
function economy(){
 const d=LAB.economy,t=+el("econ").value,r=d.trace[t];
 el("econTime").textContent=t+" / 51";
 el("supplyText").textContent="Seed "+d.seed+" · Delivered "+r.delivered+" · Stocks "+Object.entries(r.stock).map(([k,v])=>k+" "+v).join(", ")+". Input-limited routes: "+(r.blocked.join(", ")||"none")+".";
 const nodes={power:[32,34],mineral:[180,34],waste:[75,149],A:[33,94],B:[121,94],C:[211,94],D:[285,94],E:[325,145]};
 const edges=[["power","A",0],["A","B",1],["mineral","C",2],["A","C",3],["B","D",4],["C","D",4],["D","E",5],["C","E",5],["waste","B",6],["B","C",2]];
 let graph="";
 for(const [a,b,i] of edges){
   const [x,y]=nodes[a],[u,v]=nodes[b],used=r.routes[i];
   const bend=(i===3?36:(a==="B"&&b==="D"?-30:0));
   graph+=`<path d="M${x} ${y} Q${(x+u)/2} ${(y+v)/2+bend} ${u} ${v}" fill="none" stroke="${used?"#217456":"#9b9f96"}" stroke-width="${used?2:1}" stroke-dasharray="${used?"none":"3 3"}"><title>${a} → ${b}, ${used} actions</title></path>`;
 }
 for(const [name,[x,y]] of Object.entries(nodes)){
   graph+=`<rect x="${x-22}" y="${y-10}" width="44" height="20" rx="4" fill="#e4eddb"/><text x="${x}" y="${y+3}" text-anchor="middle">${name} · ${r.stock[name]}</text>`;
 }
 el("network").innerHTML=svg(graph,360,172);
 el("supplyChart").innerHTML=chart(d.trace.map(r=>r.delivered),t,3,"final units delivered per tick");
}
el("econ").oninput=economy;
draw();economy();

