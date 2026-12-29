'use strict';
const $=id=>document.getElementById(id);
const names={greedy:'Priority-first',optimal:'Constraint-aware'};
let data=null,counter=0;
const nf=n=>Number(n).toLocaleString('en-US');
function query(){return new URLSearchParams(Object.fromEntries(['seed','n','capacity','absence'].map(k=>[k,$(k).value])))}
function row(body,values){let tr=document.createElement('tr');values.forEach(x=>{let td=document.createElement('td');td.textContent=x;tr.append(td)});body.append(tr);return tr}
function detail(){
 if(!data)return;const method=$('method').value,v=data.methods[method],filter=$('filter').value;
 $('days').replaceChildren();v.workload.forEach(a=>{
 let tr=row($('days'),[a.analyst,...a.days]);[...tr.cells].slice(1).forEach((td,i)=>{let d=a.days[i];td.style.background=d?'rgba(40,110,104,'+(0.12+0.65*d/Math.max(1,data.capacity))+')':'#f1f2f0';td.style.color=d>=data.capacity*.8&&d>0?'#102b29':'#20313d'})});
 $('skillBars').replaceChildren();v.by_skill.forEach(s=>{let t=document.createElement('div');t.className='skill';let label=document.createElement('span');label.textContent=s.skill;let track=document.createElement('div');track.className='track';let fill=document.createElement('div');fill.className='fill';fill.style.width=(s.total?s.scheduled/s.total*100:0)+'%';track.append(fill);let val=document.createElement('span');val.textContent=s.scheduled+'/'+s.total;t.append(label,track,val);$('skillBars').append(t)});
 $('unassigned').textContent=Object.entries(v.unscheduled_reasons).map(([k,n])=>k+': '+n).join(' • ')||'No unscheduled cases.';
 $('cases').replaceChildren();v.rows.filter(r=>filter==='all'||(filter==='scheduled')===!!r.slot).sort((a,b)=>b.value-a.value||a.case.localeCompare(b.case)).forEach(r=>row($('cases'),[r.case+' / '+r.skill,'D'+r.release+'–D'+r.deadline,r.value,r.excluded||'—',r.slot?r.analyst+' · day '+r.day:r.reason]));
 let p=new URLSearchParams(data.query);p.set('method',method);$('download').href='/api/plan.csv?'+p;
}
async function run(e){e?.preventDefault();let k=++counter,p=query();$('status').textContent='Computing both assignments…';try{const r=await fetch('/api/plan?'+p);if(!r.ok)throw Error('Invalid inputs.');const x=await r.json();if(k!==counter)return;data=x;data.query=p.toString();$('comparison').replaceChildren();Object.entries(x.methods).forEach(([m,v])=>row($('comparison'),[names[m],v.scheduled+' / '+v.total_cases,nf(v.captured_value)+' / '+nf(v.total_value),v.slots-v.scheduled,v.avg_wait==null?'—':v.avg_wait.toFixed(2)+' d']));let a=x.methods.greedy,b=x.methods.optimal;$('status').textContent=b.slots+' available slots • '+nf(b.captured_value-a.captured_value)+' additional fictional value units vs heuristic.';detail()}catch(err){if(k===counter)$('status').textContent=err.message+' Previously computed plan unchanged.'}}
$('settings').addEventListener('submit',run);$('method').addEventListener('change',detail);$('filter').addEventListener('change',detail);run();
