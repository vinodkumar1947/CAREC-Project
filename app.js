'use strict';
const $ = id => document.getElementById(id);
const repository = 'vinodkumar1947/CAREC-Project';
const github = 'https://github.com/' + repository;
const ready = 'is:issue is:open label:ready -label:blocked no:assignee';
document.querySelectorAll('[data-path]').forEach(a => a.href = github+'/'+a.dataset.path);
$('more').href = github+'/issues?q='+encodeURIComponent(ready);
const labels = {
  "test_faults_deterministically_stop[fault0-COMMAND_STALE]": "Stale command",
  "test_faults_deterministically_stop[fault1-SENSOR_STALE]": "Stale sensor",
  "test_faults_deterministically_stop[fault2-LOCALIZATION_INVALID]": "Invalid localization",
  "test_faults_deterministically_stop[fault3-OBSTACLE_STOP]": "Forward obstacle",
  "test_emergency_stop_latches_until_authorized_reset": "Emergency stop latch",
  "test_commands_are_limited": "Velocity limits",
  "test_reverse_motion_is_not_blocked_by_forward_obstacle": "Reverse motion",
  "test_simulation_is_repeatable": "Repeatable trajectory",
  "test_simulator_rejects_invalid_timestep": "Invalid time step"
};
function el(tag,text,cls) {
  const node = document.createElement(tag);
  node.textContent = text;
  if(cls) node.className = cls;
  return node;
}
let evidence = snapshot;
function showEvidence(data) {
  evidence = data;
  $('revision').href = github+'/tree/'+data.revision+'/tests/unit';
  $('revision').textContent = data.revision.slice(0,8);
  $('date').textContent = data.date;
  $('total').textContent = data.tests.length+' passed';
  $('results').replaceChildren(...data.tests.map(name=>{
    const row=el('div',labels[name] || name);
    row.title=name;
    return row;
  }));
  if(data.run) {
    const link = el('a','GitHub Actions run');
    link.href = github+'/actions/runs/'+data.run;
    $('origin').replaceChildren(link);
  }
}
showEvidence(snapshot);
['Foundation','Digital wheelchair','Manual simulation','Assisted driving','Autonomous navigation','AI perception','Hardware prototype','Hardware in the loop','Controlled wheelchair testing'].forEach((name,i)=>{
  const row=el('li','');
  row.append(el('span','0'+i,'number'),name);
  $('road').append(row);
});
function progress(data,live) {
  const n=data.overall_percent;
  if(!Number.isFinite(n)||n<0||n>100||!Array.isArray(data.progress)||typeof data.milestone!=='string') return;
  const rows=data.progress.map(p=>{
    const r=el('div',p.deliverable,'row');
    r.append(el('b',p.earned+' / '+p.weight));
    return r;
  });
  $('points').replaceChildren(...rows);
  $('pct').textContent=n+'%';
  $('fill').style.width=n+'%';
  $('phase').textContent=data.milestone.replaceAll('-',' ').replace(/\b[a-z]/g,c=>c.toUpperCase());
  $('baseline').textContent=data.safety_scenarios;
  $('asof').textContent='Scorecard · '+data.updated;
  $('source').textContent=live?'GitHub main':'Saved snapshot';
}
function tasks(items,live) {
  const list=items.filter(i=>Number.isInteger(i.number)&&!i.pull_request);
  $('count').textContent=list.length;
  $('taskStatus').textContent=(live?'GitHub issues checked on page load. ':'Saved issue list from '+snapshot.date+'. ')+
    (list.length?'Check comments and prerequisites before claiming a task.':'No matching tasks found. Check GitHub for updates.');
  $('tasks').replaceChildren(...list.map(i=>{
    const a=el('a','');
    a.href=github+'/issues/'+i.number;
    a.append(el('span','#'+i.number,'number'),i.title);
    return a;
  }));
}
async function fresh(url,render) {
  try {
    const r=await fetch(url,{cache:'no-store',signal:AbortSignal.timeout(9000)});
    if(r.ok) render(await r.json(),true);
  } catch { /* The dated snapshot remains visible offline. */ }
}
progress(snapshot.progress,false);
tasks(snapshot.tasks,false);
fresh('https://raw.githubusercontent.com/'+repository+'/main/evaluation/status.json',progress);
fresh('https://api.github.com/search/issues?per_page=100&q='+encodeURIComponent('repo:'+repository+' '+ready),d=>tasks(d.items,true));

for(const name of Object.keys(snapshot.runs)) $('mode').add(new Option(name,name));
const ns='http://www.w3.org/2000/svg';
for(let m=0;m<5;m++){
  const t=document.createElementNS(ns,'text');
  t.setAttribute('x',185+105*m); t.setAttribute('y',211);t.setAttribute('text-anchor','middle');
  t.textContent=m+' m';$('marks').append(t);
}
let timer;
const messages={
 'Obstacle stop':'At 0.60 m the supervisor stops forward motion. The obstacle clears at 5.6 s and motion resumes.',
 'Sensor timeout':'Sensor updates pause at 2.6 s. The supervisor stops motion when the reading is older than 250 ms. Fresh readings resume at 5.5 s.',
 'Emergency stop':'The stop is pressed at 3.6 s and released at 4.9 s. The latch keeps the output at zero for the rest of the run.'
};
function draw(){
  const step=Number($('time').value);
  const [x,v,reason,wall,pressed,age]=evidence.runs[$('mode').value][step];
  const pos=185+105*x;
  $('chair').setAttribute('transform','translate('+pos+' 0)');
  $('wheel').setAttribute('transform','rotate('+x*150+')');
  $('caster').setAttribute('transform','rotate('+x*418+')');
  $('trail').setAttribute('d','M185 186H'+pos);
  $('barrier').style.display=wall?'':'none';
  $('range').setAttribute('d','M'+pos+' 163H437');
  $('gap').setAttribute('x',(pos+437)/2);
  $('gap').textContent=(2.4-x).toFixed(2)+' m';
  $('speed').textContent=v.toFixed(2)+' m/s';
  $('distance').textContent=x.toFixed(2)+' m';
  $('reason').textContent=({OK:'Clear',OBSTACLE_STOP:'Blocked',SENSOR_STALE:'Stale',ESTOP_LATCHED:pressed?'Pressed':'Latched'})[reason];
  $('reason').style.color=v?'#68e2bc':'#ffbc77';
  $('clock').textContent=(step/10).toFixed(1)+' / 8 s';
  $('time').setAttribute('aria-valuetext',(step/10).toFixed(1)+' seconds, '+$('reason').textContent+', '+$('speed').textContent+', sensor age '+age+' milliseconds');
}
function pause(){
  clearInterval(timer);timer=null;
  $('play').textContent=+$('time').value===80?'↻':'▶';
  $('play').setAttribute('aria-label',+$('time').value===80?'Replay simulation':'Play simulation');
}
function reset(){
  $('time').value=0;pause();draw();
  $('explain').textContent='Request 0.50 m/s. '+messages[$('mode').value];
}
$('play').onclick=()=>{
  if(timer) return pause();
  if(+$('time').value===80)reset();
  $('play').textContent='Ⅱ';$('play').setAttribute('aria-label','Pause simulation');
  timer=setInterval(()=>{
    $('time').stepUp();draw();
    if(+$('time').value===80)pause();
  },100);
};
$('time').oninput=()=>{pause();draw()};
$('reset').onclick=reset;
$('mode').onchange=reset;
reset();

// Read JSON directly so a data refresh doesn't require a Pages rebuild.
fresh('https://raw.githubusercontent.com/'+repository+'/gh-pages/evidence.json',data=>{
  if(!/^[a-f0-9]{40}$/.test(data.revision) || !Number.isSafeInteger(data.run) ||
     !Array.isArray(data.tests) || !data.tests.length ||
     !Object.keys(snapshot.runs).every(name => data.runs[name].length===81 &&
       data.runs[name].every(f=>Array.isArray(f) && f.length===6 &&
         Number.isFinite(f[0]) && Number.isFinite(f[1])))) return;
  showEvidence(data);
  draw();
});
