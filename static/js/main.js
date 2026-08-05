const $ = s => document.querySelector(s);
const $$ = s => Array.from(document.querySelectorAll(s));
function esc(s){return String(s||'').replace(/[&<>"']/g,m=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m]))}
function formatText(t){return esc(t).replace(/\*\*\*|\*\*|__/g,'').replace(/\n/g,'<br>').replace(/(^|<br>)[-•] /g,'$1<span class="pretty-bullet">•</span> ')}
function setOut(id,text){const el=$('#'+id); if(el)el.innerHTML=`<div class="result-card-show"><div class="result-glow"></div><div class="ai-output">${formatText(text)}</div></div>`}
function loading(id,text='Working...'){const el=$('#'+id); if(el)el.innerHTML=`<div class="result-card-show"><i class="fa-solid fa-circle-notch fa-spin"></i> ${esc(text)}</div>`}
async function postJSON(url,data){const r=await fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});return await r.json()}

// theme
(function(){const b=$('#themeToggle'); if(!b)return; if(localStorage.theme==='dark')document.body.classList.add('dark'); b.onclick=()=>{document.body.classList.toggle('dark'); localStorage.theme=document.body.classList.contains('dark')?'dark':'light'}})();
function openWechat(){$('#wechatModal').style.display='flex'}
function closeWechat(){$('#wechatModal').style.display='none'}

// draggable AI bubble, never disappears permanently
(function(){const b=$('#floatingAi'); if(!b)return; let drag=false,moved=false,ox=0,oy=0,downAt=0;
 const start=e=>{drag=true;moved=false;downAt=Date.now();const p=e.touches?e.touches[0]:e;const r=b.getBoundingClientRect();ox=p.clientX-r.left;oy=p.clientY-r.top;b.style.cursor='grabbing'};
 const move=e=>{if(!drag)return;const p=e.touches?e.touches[0]:e;let left=Math.max(8,Math.min(innerWidth-82,p.clientX-ox));let top=Math.max(70,Math.min(innerHeight-82,p.clientY-oy)); if(Math.abs(left-b.offsetLeft)>4||Math.abs(top-b.offsetTop)>4)moved=true;b.style.left=left+'px';b.style.top=top+'px';b.style.right='auto';b.style.bottom='auto'};
 const end=()=>{if(!drag)return;drag=false;b.style.cursor='grab';localStorage.setItem('aiBubble',JSON.stringify({left:b.style.left,top:b.style.top})); if(!moved && Date.now()-downAt<250) location.href='/assistant'};
 b.addEventListener('mousedown',start); addEventListener('mousemove',move); addEventListener('mouseup',end); b.addEventListener('touchstart',start,{passive:true}); addEventListener('touchmove',move,{passive:false}); addEventListener('touchend',end);
 try{let p=JSON.parse(localStorage.getItem('aiBubble')||'null'); if(p){b.style.left=p.left;b.style.top=p.top;b.style.right='auto';b.style.bottom='auto'}}catch{}
 const clampNow=()=>{const r=b.getBoundingClientRect(); if(r.left<0||r.top<60||r.left>innerWidth-60||r.top>innerHeight-60){b.style.left='auto';b.style.top='auto';b.style.right='24px';b.style.bottom='90px';localStorage.removeItem('aiBubble')}};
 setTimeout(clampNow,50); addEventListener('resize',clampNow);
 b.style.display='grid'; b.style.opacity='1'; b.style.visibility='visible';
})();

// assistant
async function sendChat(){const inp=$('#chatQuestion'), box=$('#chatMessages'); if(!inp||!box||!inp.value.trim())return; const q=inp.value.trim(); box.insertAdjacentHTML('beforeend',`<div class="msg user">${formatText(q)}</div>`); inp.value=''; box.scrollTop=box.scrollHeight; box.insertAdjacentHTML('beforeend',`<div class="msg bot" id="thinking"><i class="fa-solid fa-circle-notch fa-spin"></i> Thinking...</div>`); try{const data=await postJSON('/api/chat',{question:q}); $('#thinking')?.remove(); box.insertAdjacentHTML('beforeend',`<div class="msg bot">${formatText(data.answer)}</div>`)}catch(e){$('#thinking')?.remove(); box.insertAdjacentHTML('beforeend',`<div class="msg bot">Connection problem. Check your API key and terminal.</div>`)} box.scrollTop=box.scrollHeight}
(function(){const inp=$('#chatQuestion'); if(!inp)return; const params=new URLSearchParams(location.search); const prompt=params.get('prompt'); if(prompt){inp.value=prompt; setTimeout(()=>inp.focus(),100)}})();
async function moodPick(mood){loading('moodResult','Building your mood rescue card...'); const data=await postJSON('/api/mood',{mood}); setOut('moodResult',data.recommendation)}

// tools
function openTool(name,btn){$$('.tool-tab').forEach(x=>x.classList.remove('active')); btn?.classList.add('active'); $$('.tool-panel').forEach(p=>p.classList.remove('active')); $('#tool-'+name)?.classList.add('active')}
async function askPhrase(){const custom=$('#phraseText')?.value.trim(); const preset=$('#phraseSelect')?.value || ''; const text=custom || preset; if(!text)return; loading('phraseResult','Asking Gemini for natural Chinese...'); const d=await postJSON('/api/phrase',{text}); setOut('phraseResult',d.answer)}
function budgetCalc(){
 const total=Number($('#totalBudget')?.value||0); const style=$('#budgetStyle')?.value||'balanced';
 if(total<=0)return setOut('budgetResult','Enter your total monthly budget first, for example 1800 RMB.');
 const profiles={
  balanced:{food:.42,transport:.10,study:.12,social:.14,phone:.07,emergency:.15,label:'Balanced student life'},
  saving:{food:.45,transport:.09,study:.10,social:.08,phone:.06,emergency:.22,label:'Saving mode'},
  exam:{food:.44,transport:.08,study:.18,social:.06,phone:.07,emergency:.17,label:'Exam month mode'},
  social:{food:.38,transport:.11,study:.10,social:.22,phone:.07,emergency:.12,label:'More social activities'}
 };
 const prof=profiles[style]||profiles.balanced; const r=x=>Math.round(total*x);
 const items=[['Food and canteen',r(prof.food),'Daily meals, simple groceries, backup snacks'],['Transport',r(prof.transport),'Metro, bus, shared bike, occasional taxi'],['Study needs',r(prof.study),'Printing, books, supplies, software'],['Social and rest',r(prof.social),'Cafe study, outings, small treats'],['Phone and internet',r(prof.phone),'Mobile data and small digital costs'],['Emergency reserve',r(prof.emergency),'Protected money: do not spend unless needed']];
 const html=`<div class="budget-hero"><span class="tag">${prof.label}</span><h2>${total} RMB monthly plan</h2><p>This plan starts from the total budget you entered and automatically divides it into practical student-life categories.</p></div><div class="budget-bars">${items.map(([name,amt,note])=>`<div class="budget-row"><div><b>${name}</b><small>${note}</small></div><strong>${amt} RMB</strong><span style="width:${Math.max(8,amt/total*100)}%"></span></div>`).join('')}</div><p class="mt-3"><b>Smart rule:</b> protect food, transport, and emergency money first. Adjust social spending only after the basics are safe.</p>`;
 const el=$('#budgetResult'); if(el)el.innerHTML=`<div class="result-card-show pro-budget">${html}</div>`;
}
function addGpaRow(){const div=document.createElement('div');div.className='gpa-row';div.innerHTML='<input class="inputx" type="number" min="0" max="100" placeholder="Course mark /100"><input class="inputx" type="number" min="0.5" max="8" step="0.5" placeholder="Credits">';$('#gpaMarks')?.appendChild(div)}
function scheduleNotification(){const title=$('#notifyTitle')?.value||'Study reminder', time=$('#notifyTime')?.value; if(!time)return setOut('notifyResult','Choose a time first.'); const [h,m]=time.split(':').map(Number); const target=new Date(); target.setHours(h,m,0,0); if(target<new Date())target.setDate(target.getDate()+1); const ms=target-new Date(); const saved=JSON.parse(localStorage.getItem('studyReminders')||'[]'); saved.push({title,time:target.toISOString()}); localStorage.setItem('studyReminders',JSON.stringify(saved)); Notification.requestPermission().then(p=>{ if(p==='granted'){setTimeout(()=>{if(navigator.serviceWorker?.controller){navigator.serviceWorker.controller.postMessage({type:'notify',title:'StudyMate China',body:title});}else new Notification('StudyMate China',{body:title,icon:'/static/images/favicon.svg'});},ms); setOut('notifyResult',`Reminder saved for ${target.toLocaleString()}\n\nIt is stored in this browser and will notify when the browser allows background notifications. For guaranteed always-on reminders, deploy the app with a server scheduler.`)} else setOut('notifyResult',`Reminder saved for ${target.toLocaleString()}\n\nBrowser notifications are blocked, so allow notification permission to receive pop-ups.`)})}

// survival score
async function calcScore(){const vals=$$('.score-q').map(i=>parseInt(i.value)); loading('scorePreview','Opening your survival profile...'); const d=await postJSON('/api/survival-score',{answers:vals}); localStorage.setItem('survivalResult',JSON.stringify(d)); location.href=`/score-result?score=${d.score}&level=${encodeURIComponent(d.level)}`}
function renderScorePage(){const host=$('#scoreHost'); if(!host)return; const d=JSON.parse(localStorage.getItem('survivalResult')||'{}'); const score=d.score||parseInt(host.dataset.score||72); const level=d.level||host.dataset.level||'Growing Explorer'; const badges=d.badges||['Campus Ready','Routine Builder','Food Finder']; const plan=d.plan||['Set up payment and maps','Save three food backups','Build a weekly study routine','Ask one safe person for help']; host.innerHTML=`<div class="score-stage pro-result"><p class="eyebrow"><i class="fa-solid fa-bolt"></i> Survival profile unlocked</p><div class="score-ring"><div class="score-number">${score}</div><span>/100</span></div><h1>${level}</h1><p class="lead">Your result shows how strong your daily campus systems are: food, routes, study, support, and confidence.</p><div class="badge-row my-4">${badges.map(b=>`<a class="badge-x" href="/posts?q=${encodeURIComponent(b)}">${b}</a>`).join('')}</div><h2>Your next missions</h2><div class="grid grid-2 mt-4">${plan.map((x,i)=>`<a href="${['/tools','/posts?q=food','/planner','/dashboard'][i%4]}" class="mission-card lift"><span>0${i+1}</span><b>${x}</b><small>Open mission</small></a>`).join('')}</div><div class="row-actions justify-content-center"><a href="/survival-lab" class="btn-main">Retake mission</a><a href="/assistant?prompt=${encodeURIComponent('Explain my survival score '+score+' and make a personal improvement plan.') }" class="btn-soft">Ask AI to explain</a></div></div>`; for(let i=0;i<60;i++){setTimeout(()=>{let c=document.createElement('div');c.className='confetti';c.style.left=Math.random()*100+'vw';c.style.background=['#7c3aed','#06b6d4','#f59e0b','#ec4899'][i%4];document.body.appendChild(c);setTimeout(()=>c.remove(),2400)},i*8)}} renderScorePage();

// gallery + live cards
function openGallery(title,img,text){const m=$('#galleryModal'); if(!m)return; m.classList.add('show'); m.innerHTML=`<div class="modal-card"><img src="${img}"><div class="pad"><button class="btn-soft float-end" onclick="document.getElementById('galleryModal').classList.remove('show')">Close</button><h2>${esc(title)}</h2><p class="lead">${esc(text)}</p><a class="btn-main" href="/posts?q=${encodeURIComponent(title.split(' ')[0])}">Explore related articles</a></div></div>`}
function openLiveCard(title,text,link){const m=$('#galleryModal'); if(!m)return; m.classList.add('show'); m.innerHTML=`<div class="modal-card live-modal"><div class="pad"><button class="btn-soft float-end" onclick="document.getElementById('galleryModal').classList.remove('show')">Close</button><span class="tag">Live campus action</span><h2>${esc(title)}</h2><p class="lead">${esc(text)}</p><a class="btn-main" href="${link}">Open feature</a></div></div>`}

// city
async function loadCity(city){const box=$('#cityInfo'); const map=$('#cityMap'); if(!box)return; $$('.city-chip').forEach(b=>b.classList.toggle('active',b.dataset.city===city)); const d=await fetch('/api/city/'+city).then(r=>r.json()); box.innerHTML=`<img class="article-img" style="height:280px;border-radius:28px" src="${d.image}"><div class="pad"><h2>${d.name}</h2><p>${d.best}</p><div class="badge-row justify-content-start">${d.spots.map(s=>`<span class="tag">${s}</span>`).join('')}</div><p class="mt-3"><b>Student tip:</b> ${d.tip}</p></div>`; if(map)map.src=`https://www.google.com/maps?q=${encodeURIComponent(d.name+' China')}&output=embed`}

// games
function initGame(type){const b=$('#gameBoard'); if(!b)return; if(type==='quiz'){const qs=[['坐出租车前最好保存什么？','中文地址','英文昵称'],['迷路时第一步应该做什么？','打开地图并出示中文地址','随便一直走'],['坐高铁前必须确认什么？','具体车站名称','只看城市名字'],['点外卖前应该检查什么？','地址和电话号码','只看图片'],['考试周最需要提前准备什么？','复习计划和资料','等到最后一晚'],['到新城市旅游前应该保存什么？','离线地图和酒店地址','随机问路'],['遇到校园通知看不懂时应该怎么办？','截图并请同学或老师确认','直接忽略'],['手机快没电但要出门时应该做什么？','带充电宝或先充电','不管它'],['想省钱时最稳定的选择是什么？','学校食堂','每天点贵外卖'],['中文不流利时最好的方法是什么？','准备短句并勇敢使用','完全不说话']];let i=0,score=0;const show=()=>{let q=qs[i];b.innerHTML=`<h2>中国生存问答</h2><p class="lead">第 ${i+1}/${qs.length} 题</p><h3>${q[0]}</h3><div class="game-options mt-4"><button class="game-choice" onclick="gameAns(true)">${q[1]}</button><button class="game-choice" onclick="gameAns(false)">${q[2]}</button></div>`};window.gameAns=(ok)=>{if(ok)score++;i++; if(i<qs.length)show(); else b.innerHTML=`<div class="score-stage"><div class="score-number">${score}/${qs.length}</div><h2>${score>=8?'校园高手':'继续训练'}</h2><p class="lead">问答完成。你可以把这些场景放进课堂展示，说明系统支持互动学习。</p><a class="btn-main" href="/survival-lab">Open survival test</a></div>`};show()}
 if(type==='memory'){let cards=['清真','地铁','图书馆','宿舍','支付','地址','清真','地铁','图书馆','宿舍','支付','地址'].sort(()=>Math.random()-.5),open=[],matched=0;b.innerHTML=`<h2>Chinese Word Memory</h2><p class="lead">Match all pairs. Each word is useful on campus.</p><div class="grid grid-4">${cards.map(c=>`<button class="game-choice memory-card" data-v="${c}" onclick="memFlip(this)">?</button>`).join('')}</div><div id="memResult" class="big-result"></div>`;window.memFlip=(el)=>{if(el.classList.contains('done')||open.includes(el))return;el.textContent=el.dataset.v;open.push(el);if(open.length===2){if(open[0].dataset.v===open[1].dataset.v){open.forEach(x=>x.classList.add('done'));matched+=2;open=[];if(matched===cards.length)setOut('memResult','Excellent. You matched all campus words.')}else setTimeout(()=>{open.forEach(x=>x.textContent='?');open=[]},650)}}}
 if(type==='route'){b.innerHTML=`<h2>Route Rescue Mission</h2><p class="lead">Click the steps in the safest order.</p><div class="game-options"><button class="game-choice" onclick="route(1)">Save address in Chinese</button><button class="game-choice" onclick="route(2)">Screenshot route</button><button class="game-choice" onclick="route(3)">Check battery</button><button class="game-choice" onclick="route(4)">Leave dorm</button></div><div id="routePath" class="timeline mt-4"></div><div id="routeResult" class="big-result"></div>`;let arr=[];window.route=(n)=>{arr.push(n);$('#routePath').innerHTML=arr.map(x=>['','Address','Screenshot','Battery','Leave'][x]).join(' → '); if(arr.length===4){let ok=arr.join('')==='1234'; setOut('routeResult',ok?'Excellent route plan. You prepared before leaving.':'Try again: address → route screenshot → battery → leave dorm.'); arr=[]; setTimeout(()=>{$('#routePath').innerHTML=''},1000)}}}}

async function saveMood(){const mood=$('#moodName')?.value||'focused', note=$('#moodNote')?.value||'', intensity=$('#moodIntensity')?.value||5; const data=await postJSON('/api/mood-tracker',{mood,note,intensity}); const h=$('#moodHistory'); if(h)h.innerHTML=data.history.map(x=>`<div class="mood-history-card"><b>${esc(x.mood)}</b> <span class="tag">${x.intensity}/10</span><p>${esc(x.note||'No note')}</p><span class="tiny">${x.created_at}</span></div>`).join('')}

if($('#cityInfo'))loadCity('zhengzhou'); if($('#gameBoard'))initGame('quiz');


// Safety recovery: keep AI buddy visible on every page
window.addEventListener('load',()=>{const b=document.getElementById('floatingAi'); if(b){b.style.display='grid'; b.style.opacity='1'; b.style.visibility='visible'; if(!b.style.left && !b.style.right){b.style.right='25px'; b.style.bottom='92px';}}});

function toggleCampusVideo(){
 const v=document.getElementById('campusVideo');
 if(!v)return;
 if(v.paused){v.play().catch(()=>{});} else {v.pause();}
}
(function(){
 const v=document.getElementById('campusVideo');
 if(!v)return;
 v.muted=true; v.loop=true; v.playsInline=true;
 const start=()=>v.play().catch(()=>{});
 document.addEventListener('DOMContentLoaded',start);
 setTimeout(start,300);
})();


// Final campus video modal behavior.
// Homepage preview stays muted for browser autoplay; full view plays with sound after user click.
function openCampusVideo(){
  const modal = document.getElementById('videoModal');
  const fullVideo = document.getElementById('fullCampusVideo');
  const preview = document.getElementById('campusVideo');
  if(!modal || !fullVideo) return;
  if(preview) preview.pause();
  modal.classList.add('open');
  modal.setAttribute('aria-hidden','false');
  fullVideo.muted = false;
  fullVideo.currentTime = 0;
  fullVideo.play().catch(()=>{});
}
function closeCampusVideo(){
  const modal = document.getElementById('videoModal');
  const fullVideo = document.getElementById('fullCampusVideo');
  const preview = document.getElementById('campusVideo');
  if(fullVideo) fullVideo.pause();
  if(modal){
    modal.classList.remove('open');
    modal.setAttribute('aria-hidden','true');
  }
  if(preview){
    preview.muted = true;
    preview.play().catch(()=>{});
  }
}
document.addEventListener('keydown', (e)=>{
  if(e.key === 'Escape') closeCampusVideo();
});
document.addEventListener('DOMContentLoaded', ()=>{
  const preview = document.getElementById('campusVideo');
  if(preview){
    preview.muted = true;
    preview.loop = true;
    preview.play().catch(()=>{});
  }
  const bubble = document.getElementById('floatingAi');
  if(bubble){
    bubble.style.display='grid';
    bubble.style.opacity='1';
    bubble.style.visibility='visible';
    bubble.onclick = () => { window.location.href = '/assistant'; };
  }
});
