const fraudTypes=['UPI Mule Network','Account Takeover','Phishing / Vishing','Card-Not-Present','ATM / Card Skimming','Loan Application Fraud','Cheque Manipulation','Insider / Privileged Misuse'];
const channels=['UPI','Internet Banking','IMPS','Debit Card','ATM','Loan Origination','Cheque'];
const circles=['Mumbai','New Delhi','Kolkata','Chennai','Bengaluru','Hyderabad','Ahmedabad','Lucknow','Bhopal','Patna','Guwahati','Chandigarh'];
const segments=['Retail','Senior Citizen','SME','Corporate','NRI'];
const statuses=['Open','Investigating','Blocked','Cleared'];
const typeColours={'UPI Mule Network':'#d13f47','Account Takeover':'#d58a00','Phishing / Vishing':'#6d55b8','Card-Not-Present':'#00a7e1','ATM / Card Skimming':'#0a8f64','Loan Application Fraud':'#5b7c99','Cheque Manipulation':'#ad6a3c','Insider / Privileged Misuse':'#8e1b32'};
let seed=73621, alerts=[], filtered=[], currentPage=1, pageSize=12, scenarioSignals={newDevice:false,simSwap:false,riskyIP:false,remoteApp:false,mule:false,oddHour:false};
const $=id=>document.getElementById(id);
const scAmount=$('scAmount'), scVelocity=$('scVelocity'), scDistance=$('scDistance'), scAge=$('scAge'), scBeneficiary=$('scBeneficiary'), scFailed=$('scFailed'), scChannel=$('scChannel'), scSegment=$('scSegment');
const amountVal=$('amountVal'), velocityVal=$('velocityVal'), distanceVal=$('distanceVal'), ageVal=$('ageVal'), beneficiaryVal=$('beneficiaryVal'), failedVal=$('failedVal');
const scenarioScore=$('scenarioScore'), needleEl=$('needle'), scenarioDecision=$('scenarioDecision'), scenarioRationale=$('scenarioRationale'), scenarioFactors=$('scenarioFactors');
const thresholdEl=$('threshold'), thresholdValEl=$('thresholdVal'), precisionEl=$('precision'), recallEl=$('recall'), alertRateEl=$('alertRate'), tpEl=$('tp'), fnEl=$('fn'), fpEl=$('fp'), tnEl=$('tn'), darkToggleEl=$('darkToggle');
function rand(){seed=(seed*9301+49297)%233280;return seed/233280}
function pick(a){return a[Math.floor(rand()*a.length)]}
function money(n){return '₹'+Math.round(n).toLocaleString('en-IN')}
function riskClass(s){return s>=90?'Critical':s>=70?'High':s>=40?'Medium':'Low'}
function scoreColor(s){return s>=90?'var(--critical)':s>=70?'var(--danger)':s>=40?'var(--warn)':'var(--good)'}
function generateAlerts(n=72,append=false){if(!append) alerts=[]; const now=Date.now(); for(let i=0;i<n;i++){
  const channel=pick(channels); let type;
  if(channel==='UPI'||channel==='IMPS') type=rand()<.48?'UPI Mule Network':rand()<.72?'Account Takeover':'Phishing / Vishing';
  else if(channel==='Debit Card') type=rand()<.7?'Card-Not-Present':'ATM / Card Skimming';
  else if(channel==='ATM') type='ATM / Card Skimming'; else if(channel==='Loan Origination') type='Loan Application Fraud'; else if(channel==='Cheque') type='Cheque Manipulation'; else type=rand()<.45?'Account Takeover':rand()<.75?'Phishing / Vishing':'Insider / Privileged Misuse';
  const base={'UPI Mule Network':74,'Account Takeover':71,'Phishing / Vishing':66,'Card-Not-Present':58,'ATM / Card Skimming':55,'Loan Application Fraud':61,'Cheque Manipulation':57,'Insider / Privileged Misuse':78}[type];
  let score=Math.max(12,Math.min(99,Math.round(base+(rand()-.42)*42)));
  if(rand()<.18) score=Math.round(20+rand()*28);
  let amount=Math.round((300+Math.pow(rand(),2)*390000)/100)*100; if(type==='Insider / Privileged Misuse'||type==='Cheque Manipulation') amount*=3;
  const flags=[]; if(score>65) flags.push(pick(['New device','Velocity spike','New beneficiary','Geo anomaly','Risky IP','SIM change','Mule link','Unusual hour'])); if(score>82) flags.push(pick(['Remote-access signal','Shared device cluster','Rapid fund dispersion','Failed authentication','Profile change'])); if(score>92) flags.push('High-confidence network match');
  const status=score>=92?(rand()<.6?'Blocked':'Investigating'):score>=70?pick(['Open','Investigating','Blocked']):rand()<.28?'Cleared':'Open';
  alerts.push({id:'FD-'+String(100000+alerts.length+i).slice(-6),time:new Date(now-(alerts.length+i)*1000*60*(2+Math.floor(rand()*13))),account:'XXXXXX'+String(Math.floor(1000+rand()*8999)),circle:pick(circles),channel,amount,type,score,risk:riskClass(score),status,segment:pick(segments),flags,device:'DV-'+Math.floor(10000+rand()*89999),ip:'10.'+Math.floor(rand()*255)+'.'+Math.floor(rand()*255)+'.'+Math.floor(rand()*255),beneficiary:'BEN-'+Math.floor(100000+rand()*899999)});
 }
 alerts.sort((a,b)=>b.time-a.time); refreshAll();
}
function showView(id){document.querySelectorAll('.view').forEach(v=>v.classList.remove('active'));document.getElementById(id).classList.add('active');document.querySelectorAll('.navbtn[data-view]').forEach(b=>b.classList.toggle('active',b.dataset.view===id));const mn=document.getElementById('mobileNav');if(mn)mn.value=id;window.scrollTo(0,0);if(id==='dashboard')setTimeout(drawCharts,30);}
document.querySelectorAll('.navbtn[data-view]').forEach(b=>b.onclick=()=>showView(b.dataset.view));document.getElementById('mobileNav').onchange=e=>showView(e.target.value);
function refreshAll(){updateKPIs();populateFilters();applyFilters();renderLatest();renderControls();renderFeatureImportance();drawCharts();}
function updateKPIs(){let high=alerts.filter(a=>a.score>=70),protectedVal=alerts.filter(a=>a.status==='Blocked').reduce((s,a)=>s+a.amount,0);document.getElementById('kpiScanned').textContent=(alerts.length*18457).toLocaleString('en-IN');document.getElementById('kpiHigh').textContent=high.length;document.getElementById('kpiProtected').textContent=money(protectedVal);let inv=alerts.filter(a=>['Investigating','Blocked','Cleared'].includes(a.status)).length;document.getElementById('kpiConversion').textContent=(inv?Math.round(alerts.filter(a=>a.status==='Blocked').length/inv*100):0)+'%';}
function populateFilters(){const fill=(id,vals)=>{let s=document.getElementById(id),first=s.options[0].outerHTML;s.innerHTML=first+vals.map(v=>`<option>${v}</option>`).join('')};if(document.getElementById('channelFilter').options.length===1){fill('channelFilter',channels);fill('typeFilter',fraudTypes)}}
['searchBox','riskFilter','channelFilter','typeFilter','statusFilter','minAmount'].forEach(id=>document.getElementById(id)?.addEventListener('input',()=>{currentPage=1;applyFilters()}));
function applyFilters(){const q=(document.getElementById('searchBox')?.value||'').toLowerCase(),risk=document.getElementById('riskFilter')?.value||'all',channel=document.getElementById('channelFilter')?.value||'all',type=document.getElementById('typeFilter')?.value||'all',status=document.getElementById('statusFilter')?.value||'all',min=Number(document.getElementById('minAmount')?.value||0);filtered=alerts.filter(a=>(!q||[a.id,a.circle,a.type,a.account,a.channel].join(' ').toLowerCase().includes(q))&&(risk==='all'||a.risk===risk)&&(channel==='all'||a.channel===channel)&&(type==='all'||a.type===type)&&(status==='all'||a.status===status)&&a.amount>=min);renderTable()}
function renderTable(){const start=(currentPage-1)*pageSize,rows=filtered.slice(start,start+pageSize);document.getElementById('caseRows').innerHTML=rows.map(a=>`<tr><td class="mono">${a.id}</td><td>${a.time.toLocaleTimeString([],{hour:'2-digit',minute:'2-digit'})}</td><td class="mono">${a.account}</td><td>${a.circle}</td><td>${a.channel}</td><td><b>${money(a.amount)}</b></td><td>${a.type}</td><td><span class="badge ${a.risk.toLowerCase()}">${a.risk}</span></td><td><span class="score" style="color:${scoreColor(a.score)}">${a.score}</span><div class="scorebar"><span style="width:${a.score}%;background:${scoreColor(a.score)}"></span></div></td><td><span class="badge status-${a.status.toLowerCase()}">${a.status}</span></td><td><button class="btn small" onclick="openCase('${a.id}')">Review</button></td></tr>`).join('');document.getElementById('filterCount').textContent=filtered.length+' matching alerts';const pages=Math.max(1,Math.ceil(filtered.length/pageSize));if(currentPage>pages)currentPage=pages;document.getElementById('pageInfo').textContent=`Showing ${filtered.length?start+1:0}-${Math.min(start+pageSize,filtered.length)} of ${filtered.length}`;document.getElementById('pageButtons').innerHTML=Array.from({length:Math.min(pages,7)},(_,i)=>`<button class="${currentPage===i+1?'active':''}" onclick="goPage(${i+1})">${i+1}</button>`).join('')}
function goPage(p){currentPage=p;renderTable()}
function resetFilters(){['searchBox','minAmount'].forEach(id=>document.getElementById(id).value='');['riskFilter','channelFilter','typeFilter','statusFilter'].forEach(id=>document.getElementById(id).value='all');currentPage=1;applyFilters()}
function renderLatest(){const list=alerts.filter(a=>a.score>=70).slice(0,7);document.getElementById('latestAlerts').innerHTML=list.map(a=>`<div class="alertitem" onclick="openCase('${a.id}')"><span class="riskdot" style="background:${scoreColor(a.score)}"></span><div><b>${a.type}</b><p>${a.circle} · ${a.channel} · score ${a.score}</p></div><span class="alertamt">${money(a.amount)}</span></div>`).join('')}
function renderControls(){const controls=[['Device intelligence',91],['Velocity controls',87],['Beneficiary risk',82],['Geo-behaviour',76],['Network analytics',69],['Customer warnings',64]];document.getElementById('controlEffectiveness').innerHTML=controls.map(([n,v])=>`<div class="imp-row"><span>${n}</span><div class="impbar"><span style="width:${v}%"></span></div><b>${v}%</b></div>`).join('')}
function renderFeatureImportance(){const fs=[['Mule-network proximity',100],['Transaction velocity',89],['Device trust score',83],['Beneficiary age',74],['Authentication anomalies',67],['Customer baseline deviation',61],['IP / network risk',55],['Geographic inconsistency',48]];document.getElementById('featureImportance').innerHTML=fs.map(([n,v])=>`<div class="imp-row"><span>${n}</span><div class="impbar"><span style="width:${v}%"></span></div><b>${v}</b></div>`).join('')}
function drawCharts(){drawTrend();drawRegions();drawDonut()}
function prepCanvas(id){const c=document.getElementById(id);if(!c)return null;const r=c.getBoundingClientRect(),d=window.devicePixelRatio||1;c.width=r.width*d;c.height=r.height*d;const x=c.getContext('2d');x.scale(d,d);return {c,x,w:r.width,h:r.height}}
function drawTrend(){const o=prepCanvas('trendChart');if(!o)return;const {x,w,h}=o;const metric=document.getElementById('trendMetric').value;let vals=Array.from({length:14},(_,i)=>metric==='alerts'?Math.round(24+Math.sin(i/2)*8+i*.8+(i%3)*3):Math.round(38+Math.cos(i/2)*11+i*1.2));const pad={l:35,r:15,t:15,b:28},max=Math.max(...vals)*1.15;x.clearRect(0,0,w,h);x.strokeStyle=getComputedStyle(document.body).getPropertyValue('--line');x.lineWidth=1;x.font='10px Segoe UI';x.fillStyle=getComputedStyle(document.body).getPropertyValue('--muted');for(let i=0;i<5;i++){let y=pad.t+(h-pad.t-pad.b)*i/4;x.beginPath();x.moveTo(pad.l,y);x.lineTo(w-pad.r,y);x.stroke();x.fillText(Math.round(max*(1-i/4)),4,y+3)}const pts=vals.map((v,i)=>[pad.l+(w-pad.l-pad.r)*i/(vals.length-1),pad.t+(h-pad.t-pad.b)*(1-v/max)]);let grad=x.createLinearGradient(0,pad.t,0,h-pad.b);grad.addColorStop(0,'rgba(0,167,225,.30)');grad.addColorStop(1,'rgba(0,167,225,0)');x.beginPath();pts.forEach((p,i)=>i?x.lineTo(...p):x.moveTo(...p));x.lineTo(pts[pts.length-1][0],h-pad.b);x.lineTo(pts[0][0],h-pad.b);x.closePath();x.fillStyle=grad;x.fill();x.beginPath();pts.forEach((p,i)=>i?x.lineTo(...p):x.moveTo(...p));x.strokeStyle='#007eb5';x.lineWidth=2.5;x.stroke();pts.forEach(p=>{x.beginPath();x.arc(p[0],p[1],3,0,Math.PI*2);x.fillStyle='#fff';x.fill();x.strokeStyle='#007eb5';x.stroke()});for(let i=0;i<14;i+=2)x.fillText('W'+(i+1),pts[i][0]-7,h-8)}
document.getElementById('trendMetric').onchange=drawTrend;
function drawRegions(){const o=prepCanvas('regionChart');if(!o)return;const {x,w,h}=o;let agg={};alerts.forEach(a=>agg[a.circle]=(agg[a.circle]||0)+a.score);let data=Object.entries(agg).sort((a,b)=>b[1]-a[1]).slice(0,7),max=Math.max(...data.map(d=>d[1]));x.clearRect(0,0,w,h);x.font='10px Segoe UI';data.forEach(([n,v],i)=>{let y=12+i*28,bw=(w-105)*v/max;x.fillStyle=getComputedStyle(document.body).getPropertyValue('--muted');x.fillText(n,0,y+10);x.fillStyle='#e7eff4';x.fillRect(80,y,w-100,11);let g=x.createLinearGradient(80,0,w-20,0);g.addColorStop(0,'#00a7e1');g.addColorStop(1,'#003b71');x.fillStyle=g;x.fillRect(80,y,bw,11);x.fillStyle=getComputedStyle(document.body).getPropertyValue('--muted');x.fillText(v,84+bw,y+10)})}
function drawDonut(){let high=alerts.filter(a=>a.score>=70),counts={};high.forEach(a=>counts[a.type]=(counts[a.type]||0)+1);let top=Object.entries(counts).sort((a,b)=>b[1]-a[1]).slice(0,5),total=top.reduce((s,d)=>s+d[1],0),p=0,parts=[];top.forEach(([n,v])=>{let start=p,end=p+v/total*100;parts.push(`${typeColours[n]} ${start}% ${end}%`);p=end});document.getElementById('fraudDonut').style.background=`conic-gradient(${parts.join(',')})`;document.getElementById('donutTotal').textContent=high.length;document.getElementById('donutLegend').innerHTML=top.map(([n,v])=>`<div><span class="swatch" style="background:${typeColours[n]}"></span><span>${n}</span><b>${v}</b></div>`).join('')}
function openCase(id){const a=alerts.find(x=>x.id===id);if(!a)return;document.getElementById('drawerTitle').textContent=a.id+' - '+a.risk+' risk';document.getElementById('drawerSub').textContent=a.type+' · '+a.channel;let recommendation=a.score>=90?'Place an immediate protective hold subject to approved policy, contact the customer through a verified channel, trace beneficiary flow and escalate for urgent investigation.':a.score>=70?'Apply step-up verification or temporary risk control, contact the customer, review linked devices and beneficiaries, and prioritise investigator assessment.':a.score>=40?'Queue for contextual review and monitor related transactions before imposing customer-impacting action.':'Allow while retaining passive monitoring and feedback.';document.getElementById('drawerBody').innerHTML=`<div class="detailgrid"><div class="detail"><small>Amount</small><b>${money(a.amount)}</b></div><div class="detail"><small>Risk score</small><b style="color:${scoreColor(a.score)}">${a.score} / 100</b></div><div class="detail"><small>Masked account</small><b>${a.account}</b></div><div class="detail"><small>Customer segment</small><b>${a.segment}</b></div><div class="detail"><small>Banking circle</small><b>${a.circle}</b></div><div class="detail"><small>Status</small><b>${a.status}</b></div><div class="detail"><small>Device</small><b>${a.device}</b></div><div class="detail"><small>Beneficiary</small><b>${a.beneficiary}</b></div></div><div class="card" style="box-shadow:none;margin-top:13px;background:var(--soft)"><div class="cardhead"><h3>Recommended action</h3></div><p style="font-size:11px;line-height:1.6;margin:0">${recommendation}</p></div><h3 style="font-size:13px;margin-top:17px">Risk drivers</h3><div class="factorlist">${a.flags.length?a.flags.map((f,i)=>`<div class="factor"><span>${f}</span><strong>+${Math.max(5,22-i*5)}</strong></div>`).join(''):'<div class="subtle">No material high-risk drivers.</div>'}</div><h3 style="font-size:13px;margin-top:17px">Event timeline</h3><div class="timeline"><div class="timeitem"><b>${a.time.toLocaleTimeString()} - Transaction received</b><p>${a.channel} instruction for ${money(a.amount)}</p></div><div class="timeitem"><b>+0.3 sec - Signals enriched</b><p>Device, beneficiary, network and behavioural features joined.</p></div><div class="timeitem"><b>+0.7 sec - Risk score generated</b><p>${a.score}/100 with ${a.flags.length} material reason code(s).</p></div><div class="timeitem"><b>+1.0 sec - Case workflow</b><p>Alert routed to simulated fraud operations queue.</p></div></div><div class="actions" style="margin-top:16px"><button class="btn" onclick="setStatus('${a.id}','Cleared')">Clear</button><button class="btn primary" onclick="setStatus('${a.id}','Investigating')">Investigate</button><button class="btn danger" onclick="setStatus('${a.id}','Blocked')">Protective block</button></div>`;document.getElementById('drawer').classList.add('open');document.getElementById('overlay').classList.add('show')}
function closeDrawer(){document.getElementById('drawer').classList.remove('open');document.getElementById('overlay').classList.remove('show')}
function setStatus(id,status){let a=alerts.find(x=>x.id===id);a.status=status;closeDrawer();refreshAll();toast(`${id} updated to ${status}`)}
function exportCSV(){const data=filtered.length?filtered:alerts;const rows=[['Alert ID','Time','Masked Account','Circle','Channel','Amount INR','Suspected Pattern','Risk','Score','Status','Signals'],...data.map(a=>[a.id,a.time.toISOString(),a.account,a.circle,a.channel,a.amount,a.type,a.risk,a.score,a.status,a.flags.join('|')])];const csv=rows.map(r=>r.map(v=>'"'+String(v).replaceAll('"','""')+'"').join(',')).join('\n');const blob=new Blob([csv],{type:'text/csv'}),url=URL.createObjectURL(blob),link=document.createElement('a');link.href=url;link.download='SBI_Fraud_Detective_Simulated_Alerts.csv';link.click();URL.revokeObjectURL(url);toast('Simulated alert data exported')}
function generateNewBatch(){seed=Math.floor(Math.random()*999999);generateAlerts(25,true);toast('25 new simulated transactions added')}
function toast(msg){const t=document.getElementById('toast');t.textContent=msg;t.classList.add('show');setTimeout(()=>t.classList.remove('show'),2600)}
// Scenario simulator
const scenarioInputs=['scAmount','scVelocity','scDistance','scAge','scBeneficiary','scFailed','scChannel','scSegment'];scenarioInputs.forEach(id=>document.getElementById(id).addEventListener('input',updateScenario));document.querySelectorAll('.toggle').forEach(t=>t.onclick=()=>{t.classList.toggle('on');scenarioSignals[t.dataset.signal]=t.classList.contains('on');updateScenario()});
function updateScenario(){let amount=+scAmount.value,velocity=+scVelocity.value,distance=+scDistance.value,age=+scAge.value,beneficiary=+scBeneficiary.value,failed=+scFailed.value,channel=scChannel.value;amountVal.textContent=money(amount);velocityVal.textContent=velocity;distanceVal.textContent=distance+' km';ageVal.textContent=age+' months';beneficiaryVal.textContent=beneficiary+' days';failedVal.textContent=failed;let factors=[],score=5;const add=(name,pts)=>{score+=pts;factors.push([name,pts])};if(amount>250000)add('Very high transaction amount',15);else if(amount>100000)add('High transaction amount',10);else if(amount>50000)add('Above-normal amount',5);if(velocity>=10)add('Extreme transaction velocity',20);else if(velocity>=5)add('Rapid transaction velocity',12);if(distance>1200)add('Major geographic deviation',15);else if(distance>300)add('Geographic deviation',8);if(age<1)add('Newly opened account',13);else if(age<6)add('Young account',7);if(beneficiary<1)add('New beneficiary',15);else if(beneficiary<7)add('Recently added beneficiary',9);if(failed>=5)add('Repeated authentication failure',14);else if(failed>=2)add('Authentication friction',6);if(scenarioSignals.newDevice)add('Untrusted device',11);if(scenarioSignals.simSwap)add('Recent SIM change',15);if(scenarioSignals.riskyIP)add('High-risk network',10);if(scenarioSignals.remoteApp)add('Remote-access application indicator',17);if(scenarioSignals.mule)add('Known mule-network connection',24);if(scenarioSignals.oddHour)add('Unusual transaction time',5);if(channel==='Loan Origination'&&age<6)add('Thin relationship for credit request',6);score=Math.min(99,score);scenarioScore.textContent=score;let risk=riskClass(score),badge=document.getElementById('scenarioClass');badge.textContent=risk;badge.className='badge '+risk.toLowerCase();needleEl.style.transform=`rotate(${-90+score*1.8}deg)`;let decision,color,reason;if(score>=90){decision='Protect, pause and urgently investigate';color='var(--critical)';reason='High-confidence combination of transaction, identity, device or network anomalies. Apply only approved controls, verified customer contact and documented human review.'}else if(score>=70){decision='Step-up verification and priority review';color='var(--danger)';reason='Multiple material anomalies justify real-time friction and fast investigator assessment before funds disperse.'}else if(score>=40){decision='Contextual review and enhanced monitoring';color='var(--warn)';reason='Moderate anomalies are present, but automatic blocking may create disproportionate customer friction.'}else{decision='Allow with passive monitoring';color='var(--good)';reason='The available signals do not indicate material fraud risk. Continue normal monitoring and retain feedback.'}scenarioDecision.textContent=decision;scenarioDecision.style.color=color;scenarioRationale.textContent=reason;scenarioFactors.innerHTML=factors.sort((a,b)=>b[1]-a[1]).slice(0,7).map(([n,p])=>`<div class="factor"><span>${n}</span><strong>+${p}</strong></div>`).join('')||'<div class="subtle">No material risk factors activated.</div>';return {score,risk,factors,decision}}
function setSignal(name,v){scenarioSignals[name]=v;document.querySelector(`.toggle[data-signal="${name}"]`).classList.toggle('on',v)}
function resetScenario(){scAmount.value=25000;scVelocity.value=2;scDistance.value=15;scAge.value=36;scBeneficiary.value=60;scFailed.value=0;scChannel.value='UPI';scSegment.value='Retail';Object.keys(scenarioSignals).forEach(k=>setSignal(k,false));updateScenario()}
function loadPreset(p){resetScenario();if(p==='upi'){scAmount.value=180000;scVelocity.value=12;scDistance.value=470;scAge.value=2;scBeneficiary.value=0;setSignal('newDevice',true);setSignal('mule',true);setSignal('oddHour',true);scChannel.value='UPI'}if(p==='ato'){scAmount.value=95000;scVelocity.value=5;scDistance.value=1800;scBeneficiary.value=1;scFailed.value=6;setSignal('newDevice',true);setSignal('simSwap',true);setSignal('remoteApp',true);scChannel.value='Internet Banking'}if(p==='card'){scAmount.value=145000;scVelocity.value=4;scDistance.value=940;setSignal('newDevice',true);setSignal('riskyIP',true);setSignal('oddHour',true);scChannel.value='Debit Card'}if(p==='loan'){scAmount.value=420000;scAge.value=1;scVelocity.value=7;scFailed.value=3;setSignal('riskyIP',true);scChannel.value='Loan Origination'}if(p==='insider'){scAmount.value=500000;scVelocity.value=3;scDistance.value=0;setSignal('oddHour',true);setSignal('riskyIP',true);scChannel.value='Internet Banking';scSegment.value='Corporate'}if(p==='benign'){scAmount.value=18000;scVelocity.value=1;scDistance.value=1500;scAge.value=72;scBeneficiary.value=250;scChannel.value='Debit Card';setSignal('newDevice',false)}updateScenario();toast('Scenario loaded')}
function addScenarioAlert(){let r=updateScenario(),type=r.score>=80&&scenarioSignals.mule?'UPI Mule Network':scenarioSignals.simSwap||scenarioSignals.remoteApp?'Account Takeover':scChannel.value==='Debit Card'?'Card-Not-Present':scChannel.value==='Loan Origination'?'Loan Application Fraud':'Phishing / Vishing';alerts.unshift({id:'FD-'+Math.floor(800000+Math.random()*199999),time:new Date(),account:'XXXXXX'+Math.floor(1000+Math.random()*8999),circle:'Mumbai',channel:scChannel.value,amount:+scAmount.value,type,score:r.score,risk:r.risk,status:'Open',segment:scSegment.value,flags:r.factors.map(f=>f[0]).slice(0,3),device:'DV-SCENARIO',ip:'Simulated',beneficiary:'BEN-SCENARIO'});refreshAll();showView('cases');toast('Scenario added to case queue')}
// Threshold simulation
thresholdEl.addEventListener('input',()=>{let t=+thresholdEl.value;thresholdValEl.textContent=t;let pr=Math.min(96,65+(t-40)*.62),rc=Math.max(58,98-(t-40)*.72),rate=Math.round(910-(t-40)*13.4);precisionEl.textContent=pr.toFixed(1)+'%';recallEl.textContent=rc.toFixed(1)+'%';alertRateEl.textContent=rate;tpEl.textContent=Math.round(440*rc/100);fnEl.textContent=440-Math.round(440*rc/100);fpEl.textContent=Math.round((440*rc/100)*(100/pr-1));tnEl.textContent=9560-Math.round((440*rc/100)*(100/pr-1))});
// Theme and init
darkToggleEl.onclick=()=>{document.body.classList.toggle('dark');setTimeout(drawCharts,20)};window.addEventListener('resize',()=>setTimeout(drawCharts,80));
generateAlerts(84);resetScenario();


// ---- FastAPI agent integration ----
const api = async (path, options={}) => {
  const response = await fetch(path, {headers:{'Content-Type':'application/json', ...(options.headers||{})}, ...options});
  if(!response.ok){let detail='Request failed'; try{detail=(await response.json()).detail||detail}catch(_e){} throw new Error(detail)}
  const type=response.headers.get('content-type')||'';
  return type.includes('application/json') ? response.json() : response.text();
};

async function loadAlertsFromApi(){
  try{
    const data=await api('/api/alerts?limit=500');
    alerts=data.map(a=>({...a,time:new Date(a.time)}));
    refreshAll(); populateAgentCaseSelect(); setApiStatus(true);
  }catch(error){
    console.warn('API unavailable; retaining browser fallback',error); setApiStatus(false);
  }
}

function setApiStatus(ok){
  const el=document.getElementById('apiStatus'); if(!el)return;
  el.textContent=ok?'API connected':'Browser fallback'; el.className='badge '+(ok?'low':'high');
}

async function generateNewBatch(){
  try{await api('/api/alerts/batch?count=25',{method:'POST'});await loadAlertsFromApi();toast('25 agent-evaluated simulated transactions added')}
  catch(error){seed=Math.floor(Math.random()*999999);generateAlerts(25,true);toast('API unavailable - browser simulation used')}
}

async function setStatus(id,status){
  try{await api(`/api/alerts/${encodeURIComponent(id)}`,{method:'PATCH',body:JSON.stringify({status})});await loadAlertsFromApi();closeDrawer();toast(`${id} updated to ${status}`)}
  catch(error){let a=alerts.find(x=>x.id===id);if(a)a.status=status;closeDrawer();refreshAll();toast(`Local update only: ${error.message}`)}
}

function currentScenarioPayload(){return {
  amount:+scAmount.value,velocity_10m:+scVelocity.value,distance_km:+scDistance.value,
  account_age_months:+scAge.value,beneficiary_age_days:+scBeneficiary.value,
  failed_auth_attempts:+scFailed.value,channel:scChannel.value,customer_segment:scSegment.value,
  new_device:scenarioSignals.newDevice,sim_swap:scenarioSignals.simSwap,risky_ip:scenarioSignals.riskyIP,
  remote_access_app:scenarioSignals.remoteApp,mule_link:scenarioSignals.mule,odd_hour:scenarioSignals.oddHour,
  rapid_fund_dispersion:scenarioSignals.mule && +scVelocity.value>=5,circle:'Mumbai'
}}

async function addScenarioAlert(){
  try{const created=await api('/api/alerts',{method:'POST',body:JSON.stringify({scenario:currentScenarioPayload()})});await loadAlertsFromApi();showView('cases');toast(`${created.id} created by the agent ensemble`)}
  catch(error){toast(`Could not create API case: ${error.message}`)}
}

function exportCSV(){window.location.href='/api/export.csv'}

async function loadAgentDefinitions(){
  const target=document.getElementById('agentDefinitions');if(!target)return;
  try{
    const agentsData=await api('/api/agents');
    target.innerHTML=agentsData.map(a=>`<div class="agent-card"><span class="badge low">${a.autonomy}</span><h3>${escapeHtml(a.name)}</h3><p>${escapeHtml(a.purpose)}</p><ul>${a.controls.map(c=>`<li>${escapeHtml(c)}</li>`).join('')}</ul></div>`).join('');
    setApiStatus(true);
  }catch(error){target.innerHTML=`<div class="api-error">Agent definitions could not be loaded: ${escapeHtml(error.message)}</div>`;setApiStatus(false)}
}

function populateAgentCaseSelect(){
  const select=document.getElementById('agentCaseSelect');if(!select)return;
  const selected=select.value;
  select.innerHTML=alerts.slice(0,100).map(a=>`<option value="${a.id}">${a.id} · ${a.risk} · ${a.type}</option>`).join('');
  if(selected && alerts.some(a=>a.id===selected))select.value=selected;
  select.onchange=()=>{renderAgentTrace(select.value);loadNetworkGraph()};
  if(select.value)renderAgentTrace(select.value);
}

function renderAgentTrace(id){
  const alert=alerts.find(a=>a.id===id);const target=document.getElementById('agentTrace');if(!target)return;
  if(!alert||!alert.agent_trace){target.innerHTML='';return}
  target.innerHTML='<h3 style="font-size:12px;margin:5px 0">Agent decision trace</h3>'+alert.agent_trace.map(step=>`<div class="trace-step"><b>${escapeHtml(step.agent)} · ${step.score_delta>=0?'+':''}${step.score_delta} points</b><p>${escapeHtml(step.summary)}</p><p><strong>Evidence:</strong> ${step.evidence.map(escapeHtml).join('; ')}</p></div>`).join('');
}

async function askInvestigationAgent(){
  const id=document.getElementById('agentCaseSelect').value,q=document.getElementById('agentQuestion').value.trim(),target=document.getElementById('copilotAnswer');
  if(!id||!q)return;target.innerHTML='<b>Analysing the selected simulated case...</b>';
  try{
    const result=await api(`/api/investigate/${encodeURIComponent(id)}`,{method:'POST',body:JSON.stringify({question:q})});
    target.innerHTML=`<b>${escapeHtml(result.answer)}</b><p><strong>Evidence</strong></p><ul>${result.evidence.map(x=>`<li>${escapeHtml(x)}</li>`).join('')}</ul><p><strong>Next actions</strong></p><ul>${result.next_actions.map(x=>`<li>${escapeHtml(x)}</li>`).join('')}</ul><p class="subtle"><strong>Limitations:</strong> ${result.limitations.map(escapeHtml).join('; ')}</p>`;
    renderAgentTrace(id);await loadNetworkGraph();
  }catch(error){target.innerHTML=`<span class="api-error">${escapeHtml(error.message)}</span>`}
}
function runQuickInvestigation(){showView('agents');askInvestigationAgent()}

async function loadNetworkGraph(){
  const id=document.getElementById('agentCaseSelect')?.value,target=document.getElementById('networkCanvas');if(!id||!target)return;
  try{const graph=await api(`/api/network/${encodeURIComponent(id)}`);renderNetwork(graph,target)}catch(error){target.innerHTML=`<div class="api-error" style="padding:15px">${escapeHtml(error.message)}</div>`}
}

function renderNetwork(graph,target){
  target.innerHTML='';const w=target.clientWidth||520,h=target.clientHeight||360,cx=w/2,cy=h/2;
  const positions={};graph.nodes.forEach((node,index)=>{let x,y;if(index===0){x=cx;y=cy}else{const angle=(index-1)*Math.PI*2/Math.max(1,graph.nodes.length-1)-Math.PI/2;const radius=Math.min(w,h)*.34;x=cx+Math.cos(angle)*radius;y=cy+Math.sin(angle)*radius}positions[node.id]={x,y}});
  graph.edges.forEach(edge=>{const a=positions[edge.source],b=positions[edge.target];if(!a||!b)return;const dx=b.x-a.x,dy=b.y-a.y,length=Math.sqrt(dx*dx+dy*dy),angle=Math.atan2(dy,dx)*180/Math.PI;const el=document.createElement('div');el.className='network-edge';el.style.left=a.x+'px';el.style.top=a.y+'px';el.style.width=length+'px';el.style.transform=`rotate(${angle}deg)`;el.innerHTML=`<span>${escapeHtml(edge.relation)}</span>`;target.appendChild(el)});
  graph.nodes.forEach(node=>{const p=positions[node.id],el=document.createElement('div');el.className='network-node '+node.risk.toLowerCase();el.style.left=p.x+'px';el.style.top=p.y+'px';el.innerHTML=`${escapeHtml(node.label)}<br><span class="subtle">${escapeHtml(node.kind)}</span>`;target.appendChild(el)});
}

function escapeHtml(value){return String(value??'').replace(/[&<>'"]/g,ch=>({'&':'&amp;','<':'&lt;','>':'&gt;',"'":'&#039;','"':'&quot;'}[ch]))}

document.addEventListener('DOMContentLoaded',()=>{loadAlertsFromApi();loadAgentDefinitions();setTimeout(()=>{populateAgentCaseSelect();loadNetworkGraph()},700)});
