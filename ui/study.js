(() => {
'use strict';
const $ = selector => document.querySelector(selector);
const {course, courses, chapters, cards, past} = JSON.parse($('#data').textContent);
const byId = new Map(cards.map(c => [c.id,c]));
const chapter = n => chapters.find(ch => ch.n === Number(n));
const pad = n => String(n).padStart(2,'0');
const h = s => String(s ?? '').replace(/[&<>"']/g, x => ({'&':'&amp;','<':'&lt;','>':'&gt;', '"':'&quot;',"'":'&#39;'}[x]));
const rich = s => h(s).replace(/[A-Za-zωα-ωΑ-Ω0-9]+(?:[-/.][A-Za-z0-9]+)+/g, m => `<span class="nw">${m}</span>`);
const paths = {
 practice:'M6 5V3h12v2M3 10h18v11H3zM4.5 6.5h15M9 15.5l2 2 4-4',
 notes:'M12 6C9 3.5 5 3.5 2 4v15c3-.5 7-.5 10 2 3-2.5 7-2.5 10-2V4c-3-.5-7-.5-10 2zm0 0v15',
 shelf:'M5 3h13a1 1 0 0 1 1 1v17H6a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2zm-1 16a2 2 0 0 1 2-2h13M10 3v8l2.5-1.8L15 11V3',
 search:'M17.5 10.5a7 7 0 1 1-14 0 7 7 0 0 1 14 0zm-2 5 5.5 5.5',
 down:'M6 9l6 6 6-6', next:'M5 12h14m-6-6 6 6-6 6', right:'m9 5 7 7-7 7',
 back:'M19 12H5m6 6-6-6 6-6', check:'M4 12l5 5L20 6', x:'M6 6l12 12M18 6 6 18',
 star:'M6.5 3.5h11a1 1 0 0 1 1 1V21L12 16.5 5.5 21V4.5a1 1 0 0 1 1-1z',
 list:'M9 6h12M9 12h12M9 18h12M3 5.9h1m-1 6h1m-1 6h1',
 edit:'m4 16-1 5 5-1L21 7l-4-4L4 16zm10-10 4 4',
 clock:'M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 0 1 19 0zM12 6v6l4 2',
 repeat:'M4 5v6h6m-6 0a8.3 8.3 0 1 1 1.4 6',
 flip:'M7 4h13v14H7zM3 7v14h13',
 study:'m5 12 4.5 4.5L19 7m-7 14a9 9 0 1 0 0-18 9 9 0 0 0 0 18',
 change:'M4 9h16l-4-4m4 10H4l4 4',
 undo:'M9 5l-6 6 6 6M3 11h11a6 6 0 0 1 6 6v2',
 past:'M14 3H6a1 1 0 0 0-1 1v16a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1V8zM14 3v5h5M9 12h6M9 16h4',
};
function icon(type, cls='') {
  return `<svg class="ic ${cls}" viewBox="0 0 24 24" aria-hidden="true"><path d="${paths[type]}"/></svg>`;
}
function btn(act, text, cls='', extra='') {
  return `<button type="button" data-act="${act}" class="${cls}" ${extra}>${text}</button>`;
}
const read = k => { try {return localStorage.getItem(k);} catch (_) {return null;} };
const json = k => {try {return JSON.parse(read(k));} catch (_) {return null;} };
function put(k, value) {
  try {localStorage.setItem(k,value);} catch (_) {
    $('#notice').textContent='当前浏览器无法保存进度，关闭页面后本次记录可能丢失。';
    $('#notice').hidden=false;
  }
}
const storageKey = 'wenxi:1:'+course.id;
let today = dayKey();
let state = createReview(cards,json(storageKey),json(course.legacy+'_known'),today);
if (!chapter(state.chapter)) state.chapter=0;
const save = () => put(storageKey,JSON.stringify(state));
const item = c => state.items[c.id];
const modes = {mixed:'混合练习',recall:'回忆题',choice:'单选题'};
const labels = {all:'综合练习',due:'到期复习',errors:'错题',saved:'收藏',unseen:'未练',seen:'已练',retry:'本轮错题',single:'单题练习',past:'历年题'};
const tabs = past ? {practice:'练习',past:'历年题',notes:'章节笔记',shelf:'复习本'} : {practice:'练习',notes:'章节笔记',shelf:'复习本'};
const modal = $('#modal');
const root = document.documentElement;
const panel = $('#panel');
let mode = 'practice', section = 0, shelf = 'errors', toastTimer, draftTimer, undoData, searchText = '', showAllPast = false;
const themeKey='wenxi:theme', fontKey='wenxi:font';
let theme=read(themeKey)||read(course.legacy+'_theme')||'auto';
let size=Math.max(15,Math.min(22,Number(read(fontKey)||read(course.legacy+'_fs'))||17));
const dark = matchMedia('(prefers-color-scheme: dark)');
function appearance() {
  const night=theme==='dark'||(theme==='auto' && dark.matches);
  root.dataset.theme=night?'dark':'light';
  root.style.setProperty('--fs',size+'px');
  $('meta[name=theme-color]').content=night?'#18201f':'#f6f5ef';
}
appearance(); dark.addEventListener?.('change',appearance);
$('#search').innerHTML=icon('search');
function toast(msg) {
  clearTimeout(toastTimer);
  $('#toast').textContent=msg;
  $('#toast').classList.add('shown');
  toastTimer=setTimeout(()=>$('#toast').classList.remove('shown'),1900);
}
function go(hash) {
  if (modal.open) close();
  if (location.hash==='#'+hash) router(); else location.hash=hash;
}
function openPanel(title,body,wide=false,focusInput=false) {
  panel.innerHTML=`<header class="dialog-head"><h2 id="modal-title">${h(title)}</h2>${btn('close',icon('x'),'small','aria-label="关闭"')}</header><div class="dialog-body">${body}</div>`;
  modal.className=wide?'wide':'';
  if (!modal.open) modal.showModal();
  document.body.classList.add('modal-open');
  if (focusInput) panel.querySelector('input')?.focus();
  else panel.querySelector('.dialog-head button').focus({preventScroll:true});
}
function close(){if(modal.open) modal.close();document.body.classList.remove('modal-open');}
modal.addEventListener('close',()=>{if (!modal.open) document.body.classList.remove('modal-open');});
modal.addEventListener('click',e=>{if(e.target===modal) close();});
function router() {
  close();
  const [hash,arg]=location.hash.slice(1).split('/');
  mode=Object.hasOwn(tabs,hash)?hash:'practice';
  section = mode==='notes' && chapter(arg) ? Number(arg) : 0;
  if (mode==='shelf' && ['saved','errors','due','seen','unseen'].includes(arg)) shelf=arg;
  document.title=course.title+' · '+tabs[mode]+' · 温习';
  render();
  window.scrollTo(0,0);
}
function primaryKey(){return ['all',state.chapter,state.mode,state.size].join(':');}
function bySource(src) {
  return cards.filter(c=>{
    const p=item(c);
    if(src==='errors')return p?.wrong;
    if(src==='saved')return p?.star;
    if(src==='due')return dueOn(p,today);
    if(src==='unseen')return p?.due==null;
    if(src==='seen')return p?.due!=null;
    return true;
  });
}
function filtered(ch=state.chapter, m=state.mode) {
  return cards.filter(c=>(!ch||c.ch===ch)&&(m==='mixed'||(m==='choice')===!!c.choices));
}
function current() { return state.rounds[state.active]; }
function start(src='all', renew=false, ids=null) {
  const key = src==='all'?primaryKey():src;
  state.active=key;
  if(!state.rounds[key] || renew) {
    const deck = src==='all'?filtered():bySource(src);
    const chosen=ids||choose(src==='seen'?deck:deck,state,src,today);
    state.rounds[key]=Object.assign(newRound(chosen,today),{src});
    save();
  }
  undoData=null;
  save();
}
function practice(src='all',renew=false,ids=null) {
  start(src,renew,ids);
  go('practice');
}
function scoreLabel(p) {
  if (!p || p.due==null) return '未练';
  if (p.due<=today) return '今天复习';
  if (p.due===today+1) return '明天复习';
  return `${p.due-today} 天后复习`;
}
function starBtn(c) {
  const liked = !!item(c)?.star;
  return btn('star',icon('star'), 'small star'+(liked?' marked':''),`aria-label="${liked?'取消收藏':'收藏此题'}" title="${liked?'取消收藏':'收藏此题'}" aria-pressed="${liked}" data-id="${c.id}"`);
}
function render() {
  if (!current()) start();
  $('#nav').innerHTML=Object.entries(tabs).map(([id,t])=>`<a href="#${id}" ${mode===id?'aria-current="page"':''}>${icon(id)}<span>${t}</span></a>`).join('');
  const r=current();
  const sel=(act,label)=>btn(act,h(label)+icon('down'),'select','aria-haspopup="dialog"');
  let filters='';
  if(mode==='practice') {
    if(r.src==='all')filters=sel('chapter',state.chapter?'第 '+pad(state.chapter)+' 章':'全部章节')+sel('mode',modes[state.mode])+sel('size',state.size+' 题');
    else if(r.src==='past')filters=btn('pasthome',icon('back')+'历年题主页','textlink')+`<span class="scope">历年题 · ${h(pastScopeLabel())}</span>`;
    else if(r.src==='single'&&byId.get(r.ids[0])?.past)filters=btn('pasthome',icon('back')+'返回历年题','textlink')+`<span class="scope">单题练习</span>`;
    else filters=btn('normal',icon('back')+'返回练习','textlink')+`<span class="scope">${labels[r.src]}</span>`;
  } else if(mode==='past') {
    filters=`<span>共 ${pastPool().length} 道相关回忆题</span>`+sel('size','每轮 '+state.size+' 题');
  } else if(mode==='notes') {
    filters= section?btn('index',icon('back')+'全部章节','textlink')+sel('notes-switch','第 '+pad(section)+' 章'):
      `<span>共 ${chapters.length} 章</span>`+btn('search',icon('search')+'查笔记','textlink');
  } else filters=`<span>已练 ${bySource('seen').length} / ${cards.length} 题</span>`+sel('size','每轮 '+state.size+' 题');
  $('#filters').innerHTML=filters;
  $('#body').innerHTML=mode==='practice'?practiceView(r):mode==='past'?pastView():mode==='notes'?notesView():shelfView();
}
function practiceView(r) {
  if (!r.queue.length) return summary(r);
  const id=r.queue[0],c=byId.get(id), choice=!!c.choices;
  const repeat=!!r.attempts[id]&&(!r.answer||r.attempts[id]>1);
  const total=r.ids.length;
  const step=r.ids.filter(n=>r.attempts[n] && (n!==id||repeat)).length;
  const currentIndex = Math.min(total,step+1);
  const trail=r.ids.map((n,i)=>`<i class="${i<step?'passed':i===step?'here':''}"></i>`).join('');
  const stamp = repeat ? `<span class="red">${icon('repeat')}再练</span>` : dueOn(item(c),today)&&!r.answer?'<span>到期</span>':'';
  let content='';
  if(choice) {
    content=`<div class="options">`+r.order.map((n,j)=>{
      const picked=r.answer?.selection===n;
      const cls=r.answer?(n===0?' right':picked?' wrong':' faint'):'';
      const side= r.answer && (n===0||picked) ? icon(n===0?'check':'x') : '';
      return btn('choose',`<span class="letter">${'ABC'[j]}</span><span>${rich(c.choices[n])}</span>${side}`,'option'+cls,`data-value="${n}" ${r.answer?'disabled':''}`);
    }).join('')+`</div>`;
  } else if(!r.revealed) {
    content=`<textarea maxlength="1600" rows="3" id="draft" autocomplete="off" aria-label="写下回忆的内容" placeholder="先在心里回答，或在这里写下要点…">${h(r.draft)}</textarea>`;
  } else if(r.draft.trim())content=`<div class="draft">${h(r.draft)}</div>`;
  if (r.answer||r.revealed) {
    const miss=r.answer?.quality==='again';
    const text=choice?(miss?'选错了，正确答案是 '+c.choices[0]:'答对了'):'参考答案';
    const paras=String(c.a).split(/\n+/).filter(s=>s.trim()).map(s=>`<p>${rich(s)}</p>`).join('');
    content+=`<div class="solution${miss?' miss':''}" role="status"><strong>${h(text)}</strong>${paras}${pastAnswerMeta(c)}</div>`;
  }
  let actions='';
  if(r.answer) {
    const miss=r.answer.quality==='again';
    const tip=miss&&r.attempts[id]<3 && r.ids.length>1 ? (r.queue.length>=3?'隔两题再练':'本轮再练') : scoreLabel(item(c));
    actions=`<small class="when">${tip}</small>`+btn('advance',(r.queue.length===1 && !(miss&&r.attempts[id]<3&&r.ids.length>1)?'查看结果':'下一题')+icon('next'),'primary');
  } else if(r.revealed) {
    actions=`<div class="rate">${btn('grade','没想起','again','data-value="again"')}${btn('grade','有点模糊','hard','data-value="hard"')}${btn('grade','记住了','primary','data-value="good"')}</div>`;
  } else if(!choice) actions=btn('reveal','对照答案'+icon('down'),'primary');
  else actions=btn('unknown','想不起来'+icon('right'),'soft');
  const foot=`<footer class="foot ${r.revealed&&!r.answer?'rating':''}">${btn('note',icon('notes')+'查笔记','textlink',`data-id="${id}"`)}<div class="end">${actions}</div></footer>`;
  const due=bySource('due').length;
  const info=undoData?btn('undo',icon('undo')+'撤销上题','subtle'):'';
  const below=`<div class="under">${info || (due && r.src==='all'?btn('due',icon('clock')+`${due} 题到期`,'subtle'):'<span></span>')}${r.queue.length>1&&!r.answer&&!r.revealed?btn('skip','稍后再答'+icon('next'),'subtle'):''}</div>`;
  return `<article class="paper exercise"><div class="topline"><div class="counter"><b>${pad(currentIndex)}</b><span>/</span>${pad(total)}</div><div class="track" aria-hidden="true">${trail}</div>${stamp}${starBtn(c)}</div>
    <div class="meta"><span>${c.past?'历年题 · '+h(c.past.kind):choice?'单选':'回忆'}</span><em></em>第 ${pad(c.ch)} 章　${h(chapter(c.ch).title)}</div>
    <h2 id="question" tabindex="-1">${rich(c.q)}</h2>${c.past?pastBadgeLine(c):''}${content}${foot}</article>${below}`;
}
function pastBadgeLine(c) {
  const tags=`<div class="past-tags"><span class="pt-times">${c.past.times>=2?'考过 '+c.past.times+' 次':(c.past.times===1?'考过 1 次':'年份未标考点')}</span><span>${h(c.past.group)}</span>${c.past.verify?'<span class="pt-warn">答案待核对</span>':''}</div>`;
  const hits=c.past.hits.length?`<div class="past-hits">${c.past.hits.map(x=>`<span>${h(x)}</span>`).join('')}</div>`:'';
  return tags+hits;
}
function pastPaperById(id){return (past?.papers||[]).find(p=>String(p.id)===String(id));}
function pastAnswerMeta(c) {
  if(!c.past)return '';
  const links=c.past.papers.map(id=>{const p=pastPaperById(id);return p?`<a href="${h(p.url)}" target="_blank" rel="noopener">原帖 ${h(p.tid||id)} ↗</a>`:'';}).join('');
  return `<div class="past-source">答案来源：${h(c.past.answerSource)}${links?`<span class="ps-links">${links}</span>`:''}</div>`+
    (c.past.note?`<div class="past-note">${h(c.past.note)}</div>`:'');
}
function pastPool(hotOnly=false) {
  return cards.filter(c=>c.past&&(!state.pastChapter||c.ch===state.pastChapter)&&(!state.pastGroup||c.past.group===state.pastGroup)&&(!hotOnly||c.past.times>=2));
}
function pastScopeLabel() {
  const parts=[];
  if(state.pastGroup)parts.push(state.pastGroup);
  if(state.pastChapter)parts.push('第 '+pad(state.pastChapter)+' 章');
  return parts.length?parts.join(' · '):'全部来源';
}
function startPast(renew=false,hotOnly=false) {
  const key=hotOnly?'past-hot':'past';
  const scope=[state.pastChapter||0,state.pastGroup||''].join('|');
  let round=state.rounds[key];
  if(renew||!round||round.scope!==scope||!round.queue.length){
    const deck=pastPool(hotOnly).length?pastPool(hotOnly):pastPool(false);
    const ids=choose(deck,state,'past',today);
    state.rounds[key]=Object.assign(newRound(ids,today),{src:'past',scope,hot:hotOnly});
  }
  state.active=key;undoData=null;save();go('practice');
}
function pastView() {
  const pmeta=past||{note:'',papers:[],examInfo:[],groups:[]};
  const all=pastPool(false),ranked=all.slice().sort((a,b)=>b.past.weight-a.past.weight||b.past.times-a.past.times||a.ch-b.ch);
  const hot=ranked.filter(c=>c.past.times>=2);
  const shown=showAllPast?ranked:ranked.slice(0,45);
  const groups=pmeta.groups.length>1;
  const examInfo=pmeta.examInfo.length?`<div class="paper past-info-box"><h3>题型与考情参考</h3>${pmeta.examInfo.map(it=>`<div class="pi-row"><b>${h(it.label)}</b><p>${h(it.text)}</p>${it.url?`<a href="${h(it.url)}" target="_blank" rel="noopener">${h(it.source||'查看出处')} ↗</a>`:''}</div>`).join('')}</div>`:'';
  const papers=(pmeta.papers||[]).map(pp=>{
    const items=pp.items.map((it,i)=>it.card
      ?`<div class="pi-item"><button class="pi-q" data-act="single" data-id="${it.card}"><small>${i+1}</small><span>${h(it.t)}</span></button>${icon('right')}</div>`
      :`<div class="pi-item plain"><small>${i+1}</small><p>${h(it.t)}</p></div>`).join('');
    return `<details class="chunk"><summary>${h(pp.term)}${pp.group?' · '+h(pp.group):''}（${pp.items.length} 条）${icon('down')}</summary><div class="prose"><p class="pi-note">${h(pp.title)}${pp.note?'　'+h(pp.note):''}</p><p><a href="${h(pp.url)}" target="_blank" rel="noopener">CC98 原帖 #${h(pp.tid||pp.id)} ↗</a></p>${items}</div></details>`;
  }).join('');
  return `<div class="past-wrap">
    <article class="paper past-hero"><div class="meta"><span>历年回忆题优先</span></div><h2>先背反复考过的题</h2><p class="past-lead">${h(pmeta.note)}</p>
      <div class="past-cta">${btn('paststart',(state.rounds.past?.queue.length?'继续刷历年题':'开始刷历年题')+icon('next'),'primary')}${hot.length&&hot.length<all.length?btn('past-hot',`高频必练（${hot.length}）`,'outline'):''}</div>
      <div class="past-filters">${selPastChapter(all)}${groups?selPastGroup(all):''}${btn('past-renew',icon('repeat')+'换一批','textlink')}</div>
    </article>
    ${examInfo}
    <section class="paper past-rank"><div class="pr-head"><h3>优先题榜（按考频与班级排序）</h3><small>${ranked.length} 题</small></div>
      <p class="pr-hint">点题目立即单练；点右侧书签加入收藏。年份标签在题目下方。</p>
      <div class="list-cards">${shown.map(c=>`<div class="task"><button data-act="single" data-id="${c.id}"><small>第 ${pad(c.ch)} 章 · ${h(c.past.kind)} · ${c.past.times>=2?'考过 '+c.past.times+' 次':(c.past.times===1?'考过 1 次':'年份未标考点')}${state.pastGroup?'':' · '+h(c.past.group)}</small><span>${h(c.q)}</span></button>${starBtn(c)}</div>`).join('')}</div>
      ${ranked.length>shown.length?btn('past-all',`展开全部 ${ranked.length} 题`,'outline past-more'):''}
    </section>
    ${papers?`<section class="paper past-papers"><h3>原卷回忆汇编与出处</h3><p class="pr-hint">保留原帖的分题原貌；编号行可点即练（已整理成卡的题），纯文字行为原帖考点概述或未单独制卡的题目。一切为考生回忆，非官方真题。</p>${papers}</section>`:''}
  </div>`;
}
function selPastChapter(all){return btn('pastchapter',(state.pastChapter?'第 '+pad(state.pastChapter)+' 章':'全部章节')+icon('down'),'small-btn','aria-haspopup="dialog"');}
function selPastGroup(all){return btn('pastgroup',(state.pastGroup||'全部来源')+icon('down'),'small-btn','aria-haspopup="dialog"');}
function summary(r) {
  if(!r.ids.length) return `<div class="paper empty"><h2>这个范围没有可练的题</h2>${btn('normal','回到综合练习','primary')}</div>`;
  const count = Object.values(r.first).filter(s=>s==='good').length;
  const difficult=r.ids.filter(id=>r.first[id]!=='good');
  let copy=difficult.length?`有 ${difficult.length} 题需要巩固，明天会再出现。`:'这轮都答对了。到期后会优先出现。';
  const again= r.src==='all'?btn('more','再练一轮'+icon('next'),'primary'):r.src==='past'?btn('past-renew','再抽一轮历年题'+icon('next'),'primary'):(r.src==='single'&&byId.get(r.ids[0])?.past)?btn('pasthome','返回历年题主页'+icon('next'),'primary'):btn('normal','回到练习'+icon('next'),'primary');
  return `<article class="paper summary"><div class="meta">本轮完成</div><h2>首次答对或想起 <b>${count} / ${r.ids.length}</b> 题</h2><p>${copy}</p><div class="summary-actions">${difficult.length?btn('retry',icon('repeat')+'再练薄弱题','outline'):''}${again}</div>${difficult.length?listCards(difficult.map(id=>byId.get(id))):''}</article>${undoData?`<div class="under">${btn('undo',icon('undo')+'撤销上题','subtle')}</div>`:''}`;
}
function listCards(list) {
  return `<div class="list-cards">${list.map(c=>`<div class="task"><button data-act="single" data-id="${c.id}"><small>${c.past?'历年题 · '+h(c.past.kind)+' · ':'第 '+pad(c.ch)+' 章　'}${scoreLabel(item(c))}</small><span>${h(c.q)}</span></button>${starBtn(c)}</div>`).join('')}</div>`;
}
function shelfView() {
  const list=bySource(shelf).sort((a,b)=>(item(a)?.due||0)-(item(b)?.due||0));
  const nav=['errors','saved','due','unseen','seen'].map(k=>`<a href="#shelf/${k}" ${k===shelf?'aria-current="page"':''}>${labels[k]} <span>${bySource(k).length}</span></a>`).join('');
  const blank={saved:'点题目右上角的书签，把想再看的题放在这里。',errors:'答错或没想起的题会收进这里，隔天独立答对后移出。',due:'今天没有到期题。学过的题将按记忆情况分天再练。',unseen:'所有题都练过了。',seen:'完成第一题后，这里会保留练习记录。'}[shelf];
  return `<section class="paper shelf"><div class="tabs">${nav}</div>${list.length?
    `<div class="list-top"><small>${shelf==='errors'?'隔天独立答对后移出错题。':`本轮 ${Math.min(list.length,state.size)} 题`}</small>${btn('special','开始练习'+icon('next'),'primary')}</div>`+listCards(list):
    `<div class="empty"><p>${blank}</p>${btn('home','去练习'+icon('next'),'primary')}</div>`}</section>`;
}
function notesView() {
  if(!section) return `<div class="paper contents">${chapters.map(ch=>{
    const arr=cards.filter(c=>c.ch===ch.n);
    const done=arr.filter(c=>item(c)?.due!=null).length;
    return `<a href="#notes/${ch.n}"><i>${pad(ch.n)}</i><b>${h(ch.title)}</b><small>${done} / ${arr.length}</small>${icon('right')}</a>`;
  }).join('')}</div>`;
  const ch=chapter(section);
  const points=ch.points.map(([q,a])=>`<details class="point"><summary>${h(q)}${icon('down')}</summary><p>${h(a)}</p></details>`).join('');
  const notes=ch.notes.map(s=>`<details class="chunk"><summary>${h(s.title)}${icon('down')}</summary><div class="prose">${s.html}</div></details>`).join('');
  return `<article class="paper chapter"><div class="chapter-top"><h2>${h(ch.title)}</h2>${btn('drill','练本章'+icon('next'),'primary',`data-value="${ch.n}"`)}</div><h3>回忆要点</h3>${points}${notes?'<h3>查阅笔记</h3>'+notes:''}</article>`;
}
function options(title, options, action, selected) {
  openPanel(title,`<div class="menu">${options.map(([value,label,count])=>btn(action,h(label)+(count!=null?`<small>${count}</small>`:'')+(value===selected?icon('check'):''),value===selected?'chosen':'',`data-value="${value}"`)).join('')}</div>`);
}
function searchBar(placeholder,value='') {
  return `<label class="searchbox">${icon('search')}<input id="query" autocomplete="off" spellcheck="false" type="search" placeholder="${placeholder}" aria-label="${placeholder}" value="${h(value)}"></label><div id="hits"></div>`;
}
const plainText=markup=>{
  const tmp=document.createElement('div');tmp.innerHTML=markup;return tmp.textContent;
};
let searchIndex;
function showCourses(q='') {
  const list=courses.filter(c=>c.title.toLowerCase().includes(q.toLowerCase().trim()));
  const base=location.protocol==='file:'?'https://hentai-joshu.github.io/':new URL(course.path?'../':'./',location.href).href;
  $('#hits').innerHTML=`<div class="menu courses">${list.map(c=>{
    const url = new URL(c.path?c.path+'/':'./',base).href;
    return c.id===course.id?btn('close',h(c.title)+icon('check'),'chosen'):`<a href="${h(url)}">${h(c.title)}${icon('right')}</a>`;
  }).join('')||'<p class="empty">没有匹配的课程</p>'}</div>`;
}
function search(q='') {
  searchText=q.trim();
  if (!searchText) {
    $('#hits').innerHTML=`<p class="hint">输入术语、缩写或题目关键词</p>`;
    return;
  }
  if(!searchIndex) {
    searchIndex=chapters.flatMap(ch=>[
      ...ch.points.map(([title,text])=>({ch:ch.n,title,text})),
      ...ch.notes.map(s=>({ch:ch.n,id:s.id,title:s.title,text:plainText(s.html)})),
    ]).concat(cards.map(c=>({ch:c.ch,card:c.id,title:c.q,text:(c.choices?.[0]||'')+c.a})));
  }
  const needle=searchText.toLowerCase();
  const found=searchIndex.map((s,i)=>[s,i,s.title.toLowerCase().indexOf(needle),s.text.toLowerCase().indexOf(needle)]).filter(x=>x[2]>=0||x[3]>=0).sort((a,b)=>Number(b[2]>=0)-Number(a[2]>=0));
  const limit=Number($('#hits').dataset.limit)||35;
  const mark=s=>{
    const i=s.toLowerCase().indexOf(needle);
    return i<0?h(s):h(s.slice(0,i))+'<mark>'+h(s.slice(i,i+needle.length))+'</mark>'+h(s.slice(i+needle.length));
  };
  $('#hits').innerHTML=(found.length?`<p class="hint">${found.length} 条结果</p>`:'<p class="hint">没有找到，试试更短的关键词。</p>')+found.slice(0,limit).map(([s,i,t,x])=>
    btn('hit',`<small>第 ${pad(s.ch)} 章　${s.card?(byId.get(s.card)?.past?'历年题':'练习题'):s.id?'笔记':'回忆要点'}</small><b>${mark(s.title)}</b><span>${mark(s.text.slice(Math.max(0,x-22),Math.max(x,0)+48))}</span>`,'hit',`data-value="${i}"`)).join('')+(found.length>limit?btn('expand','再显示 35 条','textlink'): '');
}
function find(q='') {
  openPanel('搜索本课',searchBar('搜索笔记和题目',q),true,true);
  $('#query').oninput=e=>{$('#hits').dataset.limit=35;search(e.target.value);};
  search(q);
}
let lastNote = null;
const STOP = /^(患者|治疗|营养|选择|属于|下列|关于|正确|的是|什么|如何|进行|可以|哪些|主要|及其|中哪|哪种|通过|临床|护理|疾病|病人|哪项|这一|那个|根据|以下|各项|分子|分母|之比|各是|什么关|的关系|是何|是何物|意思|称为|叫做|代表|表明|是指|有哪|几点|哪些情|哪方面)$/;
function keywordWeights(text, isQuery) {
  const map = new Map();
  const add = (w, wt) => { w = w.toLowerCase(); if (!STOP.test(w)) map.set(w, Math.max(map.get(w) || 0, wt)); };
  for (const w of (text.match(/[A-Za-z][A-Za-z0-9-]{1,}/g) || [])) add(w, w.length >= 4 ? 4 : 2);
  for (const seg of text.match(/[一-龥]+/g) || []) {
    const n = isQuery ? 3 : 4;
    if (seg.length >= n) for (let i = 0; i + n <= seg.length; i++) {
      const w = seg.slice(i, i + n);
      if (n === 3 && (STOP.test(w) || /^[的与和及或在中内后前时者]/.test(w) || /[的了的和是在中是]/.test(w[1]) && n === 2)) continue;
      add(w, n === 3 ? (isQuery ? 5 : 3) : 4);
    }
  }
  return map;
}
function noteFor(c, fromSearch = false, full = false) {
  const ch = chapter(c.ch);
  const s = ch.notes.find(s => s.id === (c.ref || c.id));
  const src = s ? s.html : `<p>${h(c.text || c.a || '')}</p>`;
  const query = fromSearch ? searchText : (c.q + ' ' + (c.a || ''));
  const weights = keywordWeights(query, true);
  // Specific terms carry enough meaning to filter table rows.
  const specific = [...weights.entries()].filter(([w, wt]) => wt >= 3 && (/[一-龥]/.test(w) ? w.length >= 3 && wt >= 5 : w.length >= 4)).map(([w]) => w);
  if (!fromSearch) {
    const r = current();
    (r.hinted ||= {})[c.id] = true;
    save();
  }
  lastNote = {c, fromSearch, full, weights};
  let body = src, partial = false;
  if (s && !full) {
    const box = document.createElement('div');
    box.innerHTML = src;
    const kids = [...box.children];
    const blocks = kids.map(el => ({html: el.outerHTML, text: el.textContent.toLowerCase(), tag: el.tagName}));
    // Only score blocks with a distinctive term, not generic 2-char matches.
    const scored = blocks.map(b => [...weights.entries()].reduce((sum, [k, wt]) => sum + (wt >= 3 && b.text.includes(k) ? wt : 0), 0));
    const top = Math.max(...scored, 0);
    if (top > 0) {
      const chosen = new Set();
      scored.forEach((sc, i) => { if (sc >= Math.max(3, top * .35)) chosen.add(i); });
      for (const i of [...chosen]) {
        if (/^(P|H4)$/.test(kids[i].tagName) && i + 1 < kids.length && /^(DIV|TABLE|UL|OL)$/.test(kids[i + 1].tagName) && !chosen.has(i + 1)) chosen.add(i + 1);
      }
      let chars = 0;
      const ordered = [...chosen].sort((a, b) => a - b).filter(i => { if (chars > 3600) return false; chars += blocks[i].text.length; return true; });
      if (ordered.length && ordered.length < blocks.length) { partial = true; body = ordered.map(i => blocks[i].html).join(''); }
    }
  }
  const actions = fromSearch
    ? btn('back-results', icon('back') + '搜索结果', 'textlink') + btn('openchapter', '打开本章' + icon('next'), 'textlink', `data-value="${ch.n}"`)
    : btn('openchapter', '本章笔记', 'textlink', `data-value="${ch.n}"`) + btn('close', '继续答题' + icon('next'), 'primary');
  const head = `<div class="note-title"><h3>${h(s?.title || c.title || c.q)}</h3><span class="note-tools">${partial ? btn('note-full', '展开全节', 'textlink') : ''}</span></div>`;
  openPanel('第 ' + ch.n + ' 章', `<div class="note-wrap">${head}<div class="prose">${body}</div></div><div class="modal-bottom">${actions}</div>`, true);
  const rootNode = $('.note-wrap .prose');
  const terms = [...weights.keys()].filter(k => k.length >= 2 && (specific.includes(k) || weights.get(k) >= 4)).slice(0, 16);
  const scoreText = t => specific.reduce((sum, k) => sum + (t.toLowerCase().includes(k) ? (weights.get(k) || 1) : 0), 0);
  // In a long table, show rows that mention the question's specific terms first.
  let filteredRows = 0;
  for (const table of rootNode.querySelectorAll('table')) {
    const rows = [...table.querySelectorAll('tr')];
    const bodyRows = rows.filter(r => !r.querySelector('th'));
    if (bodyRows.length < 8 || !specific.length) continue;
    const match = bodyRows.filter(r => scoreText(r.textContent) > 0);
    if (!match.length || match.length >= bodyRows.length) continue;
    for (const r of bodyRows) if (scoreText(r.textContent) === 0) { r.dataset.dim = '1'; filteredRows++; }
    break;
  }
  if (filteredRows) {
    const bar = document.createElement('div');
    bar.className = 'note-filter';
    bar.innerHTML = `<span>已只显示与问题直接相关的行（隐藏 ${filteredRows} 行）</span>` + btn('note-allrows', '显示全部行', 'textlink');
    rootNode.prepend(bar);
  }
  if (terms.length) highlightTerms(rootNode, terms);
  // Scroll to the strongest visible match rather than the top of the modal.
  const candidates = [...rootNode.querySelectorAll('tr:not([data-dim]), p, li, blockquote')];
  let best = null, bestScore = -1;
  for (const el of candidates) {
    if (el.closest('tr[data-dim]')) continue;
    const sc = scoreText(el.textContent);
    if (sc > bestScore) { bestScore = sc; best = el; }
  }
  const target = (specific.length && bestScore > 0 ? best : null) || rootNode.querySelector('mark') || rootNode;
  const bodyEl = $('.dialog-body');
  bodyEl.scrollTop = Math.max(0, target.getBoundingClientRect().top - bodyEl.getBoundingClientRect().top + bodyEl.scrollTop - 18);
}
function highlightTerms(rootNode, terms) {
  const walker = document.createTreeWalker(rootNode, NodeFilter.SHOW_TEXT);
  const nodes = [];
  for (let n = walker.nextNode(); n; n = walker.nextNode()) nodes.push(n);
  for (const node of nodes) {
    const text = node.data, lower = text.toLowerCase(), hits = [];
    for (const k of terms) {
      const kl = k.toLowerCase();
      let at = lower.indexOf(kl);
      while (at >= 0) { hits.push([at, at + kl.length]); at = lower.indexOf(kl, at + kl.length); }
    }
    if (!hits.length) continue;
    hits.sort((a, b) => a[0] - b[0] || b[1] - a[1]);
    const merged = [];
    for (const h of hits) if (!merged.length || h[0] >= merged[merged.length - 1][1]) merged.push(h);
    const frag = document.createDocumentFragment();
    let pos = 0;
    for (const [a, b] of merged) {
      if (a < pos) continue;
      frag.append(text.slice(pos, a));
      const mark = document.createElement('mark'); mark.textContent = text.slice(a, b); frag.append(mark);
      pos = b;
    }
    frag.append(text.slice(pos));
    node.replaceWith(frag);
  }
}
function displaySettings() {
  const radio = (action,items,active) => `<div class="radios">${items.map(([key,label])=>btn(action,label,active===key?'on':'',`data-value="${key}" aria-pressed="${key===active}"`)).join('')}</div>`;
  openPanel('字体与外观',`<h3>字号</h3>${radio('font',[[15,'较小'],[17,'标准'],[19,'大'],[22,'特大']],size)}<h3>外观</h3>${radio('theme',[['light','浅色'],['dark','深色'],['auto','跟随系统']],theme)}<p class="example">${h(course.title)} · 练习与笔记</p>`);
}
function grade(quality,selection=null) {
  const r=current(); if (r.answer || !r.queue.length) return;
  const id=r.queue[0];
  if(quality==='good' && r.hinted?.[id]) quality='hard';
  undoData={key:state.active,id,round:JSON.stringify(r),item:{...state.items[id]}};
  assess(state,r,quality,today,selection);
  save();render();
  if (selection!=null || r.answer) revealFoot();
}
function revealFoot() {
  const f=$('.foot'); if(!f) return;
  const bottom=f.getBoundingClientRect().bottom;
  const inset=matchMedia('(max-width: 660px)').matches?$('#nav').offsetHeight+12:20;
  if(bottom>innerHeight-inset)window.scrollBy({top:bottom-innerHeight+inset,behavior:'instant'});
}
function freshQuestion() {
  save(); render();
  window.scrollTo(0,0);
  $('#question')?.focus({preventScroll:true});
}
function act(action,value,id) {
  const r=current();
  const c=byId.get(id||r?.queue[0]);
  switch(action) {
    case 'display':displaySettings();break;
    case 'theme':theme=value;put(themeKey,theme);appearance();displaySettings();break;
    case 'font':size=+value;put(fontKey,value);appearance();displaySettings();break;
    case 'close':close();break;
    case 'courses':
      openPanel('切换课程',searchBar('搜索课程'),false,false);showCourses();
      $('#query').oninput=e=>showCourses(e.target.value);break;
    case 'search':find();break;
    case 'expand':$('#hits').dataset.limit=Number($('#hits').dataset.limit||35)+35;search(searchText);break;
    case 'hit':{
      const target=searchIndex[+value];
      if(target.card) practice('single',true,[target.card]);else noteFor(target,true);break;
    }
    case 'back-results':find(searchText);break;
    case 'note':noteFor(c);break;
    case 'note-full':if(lastNote)noteFor(lastNote.c,lastNote.fromSearch,true);break;
    case 'note-allrows':{
      $('.note-wrap .prose').querySelectorAll('tr[data-dim]').forEach(tr=>delete tr.dataset.dim);
      $('.note-wrap .note-filter')?.remove();break;
    }
    case 'openchapter':go('notes/'+value);break;
    case 'index':go('notes');break;
    case 'chapter':case 'notes-switch':{
      const choices=chapters.map(ch=>[ch.n,pad(ch.n)+'　'+ch.title,filtered(ch.n,'mixed').length+' 题']);
      if(action==='chapter')choices.unshift([0,'全部章节',cards.length+' 题']);
      options('选择章节',choices,action==='chapter'?'setchapter':'openchapter',action==='chapter'?state.chapter:section);break;
    }
    case 'mode':options('选择题型',Object.entries(modes).map(([key,label])=>[key,label,filtered(state.chapter,key).length+' 题']),'setmode',state.mode);break;
    case 'size':options('每轮题数',[5,10,20].map(n=>[n,n+' 题']),'setsize',state.size);break;
    case 'setsize':
      state.size=+value;save();close();
      if(mode==='practice'&&(!current()||current().src==='all'))practice();else render();break;
    case 'pasthome':go('past');break;
    case 'paststart':startPast(false,false);break;
    case 'past-hot':startPast(false,true);break;
    case 'past-renew':startPast(true,state.active==='past-hot');break;
    case 'past-all':showAllPast=!showAllPast;render();break;
    case 'pastchapter':{
      const opts=[[0,'全部章节',cards.filter(x=>x.past).length+' 题']].concat(chapters.map(ch=>[ch.n,pad(ch.n)+'　'+ch.title,cards.filter(x=>x.past&&x.ch===ch.n).length+' 题']));
      options('历年题章节范围',opts,'set-pastchapter',state.pastChapter||0);break;
    }
    case 'set-pastchapter':state.pastChapter=+value;save();close();render();break;
    case 'pastgroup':{
      const opts=[['','全部班级来源',cards.filter(x=>x.past).length+' 题']].concat((past?.groups||[]).map(g=>[g,g,cards.filter(x=>x.past&&x.past.group===g).length+' 题']));
      options('按来源筛选',opts,'set-pastgroup',state.pastGroup||'');break;
    }
    case 'set-pastgroup':state.pastGroup=value;save();close();render();break;
    case 'setmode':state.mode=value;practice();break;
    case 'setchapter':case 'drill':
      state.chapter=+value;
      if(action==='drill'||!filtered().length)state.mode='mixed';
      practice('all',state.rounds[primaryKey()]?.queue.length===0);break;
    case 'single':practice('single',true,[c.id]);break;
    case 'more':practice('all',true);break;
    case 'retry':practice('retry',true,r.ids.filter(n=>r.first[n]!=='good'));break;
    case 'normal':practice();break;
    case 'home':go('practice');break;
    case 'due':practice('due',true);break;
    case 'special':practice(shelf,true);break;
    case 'choose':if(c?.choices)grade(+value===0?'good':'again',+value);break;
    case 'unknown':grade('again');break;
    case 'grade':if(r.revealed) grade(value);break;
    case 'advance':advance(r);freshQuestion();break;
    case 'reveal':if(c&&!c.choices&&!r.answer){r.revealed=true;save();render();revealFoot();}break;
    case 'skip':
      if(r.queue.length>1 && !r.answer) {
        (r.drafts ||= {})[c.id]=r.draft;
        r.queue.push(r.queue.shift());r.draft=r.drafts[r.queue[0]]||'';
        r.order=mix([0,1,2]);r.revealed=false;freshQuestion();
      }break;
    case 'star':{
      const p=state.items[c.id] ||= {};
      p.star=!p.star;save();
      if(mode==='shelf')render();else document.querySelectorAll(`.star[data-id="${c.id}"]`).forEach(el=>el.outerHTML=starBtn(c));
      toast(p.star?'已加入收藏':'已取消收藏');break;
    }
    case 'undo':{
      if(!undoData || undoData.key!==state.active)break;
      const {key,id:qid,round,item:old}=undoData;
      state.items[qid]={...old,star:state.items[qid]?.star};
      const restored=JSON.parse(round);
      if(r.queue.length&&r.draft)(restored.drafts ||= {})[r.queue[0]]=r.draft;
      state.rounds[key]=restored;undoData=null;freshQuestion();break;
    }
  }
}
document.addEventListener('click',e=>{
  const b=e.target.closest('button[data-act]');
  if(!b || b.disabled)return;
  act(b.dataset.act,b.dataset.value,b.dataset.id);
});
document.addEventListener('input',e=>{
  if(e.target.id==='draft') {
    current().draft=e.target.value;
    clearTimeout(draftTimer);draftTimer=setTimeout(save,220);
  }
});
document.addEventListener('keydown',e=>{
  if(e.isComposing||e.repeat)return;
  if((e.metaKey||e.ctrlKey)&&e.key.toLowerCase()==='k'){e.preventDefault();find();return;}
  if(modal.open || mode!=='practice' || e.altKey || e.metaKey || e.ctrlKey || e.target.matches('textarea,input,summary,[contenteditable]'))return;
  const r=current();if(!r.queue.length)return;
  const c=byId.get(r.queue[0]);
  const j=['1','2','3'].indexOf(e.key);
  if([' ','Enter','ArrowRight'].includes(e.key)) {
    if(r.answer)act('advance');else if(!c.choices && !r.revealed)act('reveal');else return;
  } else if(j>=0&&!r.answer) {
    if(c.choices)act('choose',r.order[j]);else if(r.revealed)act('grade',['again','hard','good'][j]);else return;
  } else if(e.key.toLowerCase()==='b')act('star');
  else if(e.key==='ArrowLeft'&&undoData)act('undo');else return;
  e.preventDefault();
});
window.addEventListener('hashchange',router);
window.addEventListener('pagehide',()=>{if(draftTimer){clearTimeout(draftTimer);draftTimer=null;save();}});
function checkDay() {
  const next=dayKey();
  if(next===today) return;
  today=next;undoData=null;state=createReview(cards,state,null,today);start();render();
}
document.addEventListener('visibilitychange',()=>{if(!document.hidden)checkDay();});
window.addEventListener('pageshow',e=>{if(e.persisted){state=createReview(cards,json(storageKey),null,today);undoData=null;render();}checkDay();});
window.addEventListener('storage',e=>{
  if(e.key===storageKey && e.newValue){state=createReview(cards,json(storageKey),null,today);undoData=null;render();}
  if(e.key===themeKey||e.key===fontKey){theme=read(themeKey)||theme;size=+read(fontKey)||size;appearance();}
});
router();save();
if('serviceWorker' in navigator && location.protocol!=='file:')navigator.serviceWorker.register('./sw.js',{updateViaCache:'none'}).catch(()=>{});
})();
