import { C,create,step,SUPER,GUARD } from './game/sim.js'
import { Lobby,newCode } from './net/lobby.js'
import { CODE,ROOM_SIZES } from './net/protocol.js'
import { Controls } from './game/controls.js'
import { bot } from './game/bot.js'
import { buildScene } from './view/scene.js'
import { suits } from './view/models.js'
import { unlock,effect,closeSound } from './view/audio.js'

const $=id=>document.getElementById(id)
const panel=$('panel'),canvas=$('arena'),hud=$('hud'),menu=$('menu')
const prefs={name:'Player',sound:true,debug:false,soloSize:4,roomSize:4}
const winsKey='futtobe.soloWins'
let soloWins=0
try {
  const saved=JSON.parse(localStorage.getItem('futtobe'))
  for(const key of Object.keys(prefs)) if(typeof saved?.[key]===typeof prefs[key]) prefs[key]=saved[key]
  // Import wins from older versions before the next settings change.
  if(Number.isSafeInteger(saved?.wins) && saved.wins>0 && localStorage.getItem(winsKey)===null) {
    soloWins=saved.wins
    localStorage.setItem(winsKey,String(soloWins))
  }
} catch {}
const save=()=>{try {localStorage.setItem('futtobe',JSON.stringify(prefs))} catch {}}
// Settings in an older tab must never overwrite wins from another game.
function refreshWins() {
  try {
    const stored=Number(localStorage.getItem(winsKey))
    if(Number.isSafeInteger(stored)) soloWins=Math.max(soloWins,stored)
  } catch {}
  $('wins').textContent=soloWins
}
function recordWin() {
  refreshWins()
  $('wins').textContent=++soloWins
  try {
    localStorage.setItem(winsKey,String(soloWins))
    return true
  } catch {return false}
}
window.addEventListener('storage',event=>{
  if(event.key===winsKey || event.key===null) {
    if(event.newValue===null) soloWins=0
    refreshWins()
  }
})
window.addEventListener('pageshow',refreshWins)
const safeName=value=>String(value).trim().replace(/[^a-zA-Z0-9 _-]/g,'').slice(0,12) || 'Player'
prefs.name=safeName(prefs.name)
const sound=(type,level)=>{if(prefs.sound && !document.hidden) effect(type,level)}
const icon=()=>$('sound').querySelector('use').setAttribute('href',prefs.sound?'#audio':'#mute')
function button(label,fn,style='action') {
  const b=document.createElement('button')
  b.textContent=label
  b.className=style
  b.onclick=fn
  panel.append(b)
  return b
}
function dialog(title,content='',back=home) {
  panel.innerHTML='<h2></h2>'+content
  panel.firstChild.textContent=title
  panel.oncancel=e=>{e.preventDefault();back()}
  if(!panel.open) panel.showModal()
}
function errorPage(reason) {
  dialog('Unable to play','<p></p>')
  panel.querySelector('p').textContent=reason
  button('Main menu',home)
}
let view
try {view=buildScene(canvas)} catch(err) {
  dialog('WebGL 2 required','<p>Enable hardware acceleration and reload this page.</p>',()=>{})
  throw err
}
let state=null,paused=false,me=0,names=[],elapsed=0,prevTime=0,noticeUntil=0
let look=192,match=null,lobby=null
const controls=new Controls()
const touchKeys=$('touchKeys'), activeTouches=new Map()
function clearKeys() {
  for(const [pointer,key] of activeTouches) {
    delete key.dataset.held
    if(key.hasPointerCapture(pointer)) key.releasePointerCapture(pointer)
  }
  activeTouches.clear()
  controls.reset(look)
}
function clearMatch() {
  clearKeys()
  match?.close()
  match=state=null
  names=[]
  paused=false
  hud.hidden=true
  menu.hidden=false
  $('ranking').replaceChildren()
  view.end()
}
function home() {
  lobby?.close()
  lobby=null
  clearMatch()
  panel.close()
  panel.replaceChildren()
  panel.oncancel=null
  refreshWins()
  $('debug').hidden=!prefs.debug
  icon()
}
document.addEventListener('click',e=>{
  if(e.target.closest('button')) {unlock();sound('click')}
},true)
$('sound').onclick=()=>{prefs.sound=!prefs.sound;icon();save()}
$('settings').onclick=()=>{
  dialog('Settings','<label>Nickname<input id="name" maxlength="12" autocomplete="off"></label>'+
    '<label>Sound effects<input type="checkbox" id="effects"></label>'+
    '<label>Debug overlay · F3<input type="checkbox" id="stats"></label>')
  $('name').value=prefs.name
  $('effects').checked=prefs.sound
  $('stats').checked=prefs.debug
  button('Save',()=>{
    prefs.name=safeName($('name').value)
    prefs.sound=$('effects').checked
    prefs.debug=$('stats').checked
    save()
    home()
  },'action gold')
  button('Cancel',home,'link')
}
$('how').onclick=()=>{
  dialog('How to play','<p>Last fighter standing wins! Start with 100 HP. Hits cost HP and a fall costs 10 HP. At zero, you’re out. After 3 minutes, everyone loses 5 HP per second.</p>'+
    '<div class="row"><kbd>WASD / Arrows</kbd>Move</div>'+
    '<div class="row"><kbd>Mouse</kbd>Aim · gold ring marks target</div>'+
    '<div class="row"><kbd>Space</kbd>Auto-aim & swing</div><div class="row"><kbd>Left click</kbd>Swing toward cursor</div>'+
    '<p>Hold Z or X for continuous waves across the arena. Guard just before impact to block all damage. Keep holding to take 1 HP per hit with no knockback.</p>'+
    '<div class="row"><kbd>Z / Right click</kbd>Ring wave · all directions</div>'+
    '<div class="row"><kbd>X</kbd>Line wave · straight ahead</div>'+
    '<div class="row"><kbd>C</kbd>Guard · move at full speed</div>')
  button('Got it',home,'action gold')
}
function ranking(ps,final=false) {
  // Keep the player's own HP in the top row, and sort only the results.
  const order=ps.slice().sort((a,b)=>final ? b.hp-a.hp || b.outAt-a.outAt : (b.id===me)-(a.id===me))
  const rows=document.createElement('div')
  rows.className='board health'+(ps.length>4?' large':'')
  for(const p of order) {
    const row=document.createElement('div')
    row.className=p.id===me?'row mine':'row'
    row.dataset.player=p.id
    row.innerHTML='<i></i><span></span><b></b><div class="life"><div></div></div>'
    row.style.setProperty('--suit','#'+suits[p.id].toString(16).padStart(6,'0'))
    row.children[1].textContent=names[p.id]+(me===p.id?' • You':'')
    rows.append(row)
  }
  updateHealth(rows,final)
  return rows
}
function updateHealth(rows,final=false) {
  let alive=0
  for(const row of rows.children) {
    const p=state.players[row.dataset.player]
    if(p.hp) alive++
    if(row.dataset.hp===String(p.hp)) continue
    row.dataset.hp=p.hp
    row.classList.toggle('out',!p.hp && !final)
    row.classList.toggle('low',p.hp>0 && p.hp<=25)
    row.children[2].textContent=final?p.hp+' HP · '+p.score+' KO':p.hp?p.hp+' HP':'OUT'
    row.lastChild.firstChild.style.width=p.hp*100/C.maxHp+'%'
  }
  if(final) return
  $('alive').textContent=alive+' alive'
  const eliminated=!state.players[me].hp
  $('spectate').hidden=!eliminated || state.winner!==null
  $('super').hidden=eliminated
  touchKeys.hidden=eliminated
  $('retry').hidden=!!match
}
function notice(text,ticks=32) {
  $('notice').textContent=text
  noticeUntil=state.tick+ticks
}
let lastTime
const skills=[...document.querySelectorAll('.binding span')]
function updateHUD(healthChanged=false) {
  const p=state.players[me]
  for(const [i,slot] of skills.entries()) {
    const active=(p.guard?GUARD:p.channel)===SUPER+i
    const label=active?(p.guard?'GUARDING':'FIRING'):'HOLD'
    if(slot.lastChild.textContent!==label) {
      slot.lastChild.textContent=label
      slot.classList.toggle('active',active)
    }
  }
  const secs=Math.ceil((C.regulation-state.tick)/C.hz)
  if(secs!==lastTime) {
    $('time').parentElement.classList.toggle('overtime',secs<=0)
    $('time').textContent=secs<=0?'Overtime':Math.floor(secs/60)+':'+String(secs%60).padStart(2,'0')
    lastTime=secs
  }
  if(healthChanged) updateHealth($('ranking').firstChild)
  if(noticeUntil && state.tick>=noticeUntil){noticeUntil=0;$('notice').textContent=''}
}
function start(s,players,id) {
  state=s
  names=players
  me=id
  look=s.players[id].aim
  elapsed=0
  paused=false
  clearKeys()
  menu.hidden=true
  hud.hidden=false
  panel.close()
  view.start(s)
  $('ranking').replaceChildren(ranking(state.players))
  notice('Fight!',25)
  updateHUD()
  prevTime=performance.now()
  match?.setBackground(document.hidden)
}
function sizePicker(key,options) {
  if(!options.includes(prefs[key])) prefs[key]=4
  for(const n of options) {
    const label=document.createElement('label'),radio=document.createElement('input')
    radio.type='radio'
    radio.name=key
    radio.value=n
    radio.checked=n===prefs[key]
    radio.onchange=()=>{prefs[key]=n;save()}
    label.append(radio,String(n))
    $(key).append(label)
  }
}
sizePicker('soloSize',[...ROOM_SIZES,12,16])
const bots=['Pip','Nova','Mint','Sky','Rose','Lime','Dash','Bolt','Snow','Fern','Rio','Sunny','Ice','Mocha','Iris']
function solo(){
  const s=create(crypto.getRandomValues(new Uint32Array(1))[0]||1,prefs.soloSize)
  start(s,[prefs.name,...bots.slice(0,prefs.soloSize-1)],0)
}
$('soloBtn').onclick=solo
$('retry').onclick=()=>{if(!match && !paused && state && !state.players[me].hp) solo()}
function multiplayer(code='') {
  dialog('Multiplayer','<div id="roomSize" class="sizes" role="group" aria-label="Room capacity">Max players</div>')
  sizePicker('roomSize',ROOM_SIZES)
  button('Create room',()=>openRoom(newCode(),prefs.roomSize),'action gold')
  const input=document.createElement('input')
  input.id='code'
  input.value=code
  input.placeholder='16-character room code'
  input.maxLength=16
  input.autocomplete='off'
  input.setAttribute('aria-label','Room code')
  panel.append(input)
  const join=()=>{
    const value=input.value.trim().toUpperCase()
    if(CODE.test(value)) openRoom(value)
    else {input.setCustomValidity('Enter a valid 16-character room code.');input.reportValidity()}
  }
  input.oninput=()=>input.setCustomValidity('')
  input.onkeydown=e=>{if(e.key==='Enter')join()}
  button('Join room',join)
  const note=document.createElement('small')
  note.textContent='Direct WebRTC connections can expose your network address. Play with people you trust.'
  panel.append(note)
  button('Back',home,'link')
}
$('multiBtn').onclick=()=>multiplayer()
function openRoom(code,capacity) {
  let ready
  function showRoom(recovered=false) {
    dialog('Private room','<div class="roomCode"></div><div class="board"></div><p id="connection">Connecting…</p><small id="readyDeadline" hidden></small>')
    panel.querySelector('.roomCode').textContent=code
    if(recovered) {
      const note=document.createElement('small')
      note.textContent='You are still in the same room. Ready up to play again.'
      panel.append(note)
    }
    const copy=button('Copy invite link',async()=>{
      const link=location.origin+location.pathname+'#room='+code
      try {await navigator.clipboard.writeText(link);copy.textContent='Link copied!'}
      catch {window.prompt('Copy this invitation',link)}
    },'link')
    ready=button('Ready',()=>lobby.send('ready',!lobby.members.find(m=>m.id===lobby.mesh.id).ready),'action gold')
    ready.disabled=true
    button('Leave room',home,'link')
  }
  showRoom()
  try {
    lobby=new Lobby(code,capacity,prefs,{
      room(members,mesh,complete,isReady) {
        const board=panel.querySelector('.board')
        board.replaceChildren()
        for(const [i,m] of members.entries()) {
          const mine=m.id===mesh.id
          const row=document.createElement('div')
          row.className='row'
          row.innerHTML='<i></i><span></span><small></small>'
          row.firstChild.style.background='#'+suits[i].toString(16).padStart(6,'0')
          row.children[1].textContent=m.name+(mine?' • You':'')
          row.lastChild.textContent=mesh.links.get(m.id)?.failed?'Disconnected':
            m.ready?'Ready':mine||mesh.has(m.id)?'Connected':'Linking…'
          board.append(row)
        }
        ready.disabled=!complete
        ready.textContent=isReady?'Unready':'Ready'
        const status=lobby.starting?'Starting soon…':lobby.session?'Checking match…':members.length<2?'Invite another player':
          complete?'Ready up to start':Array.from(mesh.links.values()).some(link=>link.failed)?
            'Peer unavailable · try leaving and rejoining':'Connecting peers…'
        $('connection').textContent=members.length+'/'+lobby.capacity+' players · '+status
      },
      readyDeadline(seconds) {
        const timer=$('readyDeadline')
        if(!timer) return
        timer.hidden=seconds===null
        const text=seconds===null?'':`Room closes in ${seconds}s unless another player is ready.`
        if(timer.textContent!==text) timer.textContent=text
      },
      play(session){match=session},
      recover() {
        clearMatch()
        showRoom(true)
      },
      resync(s,players,id) {
        start(s,players,id)
        notice('Match resumed',45)
      },
      start,sample,step:advance,notice,finish:conclude,
      expire() {
        home()
        dialog('Room closed','<p>No other player was ready before the 60-second countdown ended.</p>')
        button('Multiplayer',()=>multiplayer(),'action gold')
        button('Main menu',home,'link')
      },
      error(reason) {
        const wasPlaying=!!match
        home()
        errorPage(reason)
        if(wasPlaying) $('debug').hidden=true
      }
    })
  } catch {errorPage('Could not open signaling. Try a secure browser or play solo.')}
}
function conclude() {
  paused=true
  clearKeys()
  const {players:ps,winner}=state
  if(!match) {
    // MD Nexa: solo result goes to the arena board (KOs + win bonus by field size).
    const score=Math.round((state.players[me].score||0)*20+(winner===me?50*Math.max(0,names.length-1):0))
    if(score>0) { try { if(window.parent&&window.parent!==window) window.parent.postMessage({type:'mdn:score',score,game:'futtobe'},'*') } catch {} }
  }
  const title=winner===-1?'Draw!':winner===me?'Victory!':names[winner]+' wins!'
  dialog(title,'<p>'+(winner===-1?'No survivors':'Last fighter standing')+'</p>')
  if(!match && winner===me) {
    const saved=recordWin()
    const result=document.createElement('div')
    result.className='win-total badge'
    result.innerHTML='<svg aria-hidden="true"><use href="#cup"/></svg>SOLO WINS <strong></strong><b>+1</b>'
    result.querySelector('strong').textContent=soloWins
    panel.querySelector('p').replaceWith(result)
    if(!saved) {
      const warning=document.createElement('small')
      warning.textContent='Could not save this win. It counts in this tab only.'
      panel.append(warning)
    }
  }
  panel.append(ranking(ps,true))
  if(match) {
    button('New room',()=>{home();$('multiBtn').click()},'action gold')
  } else button('Play again',solo,'action gold')
  button('Main menu',home,'link')
}
function pause() {
  if(!state || paused || panel.open) return
  clearKeys()
  paused=!match
  const resume=()=>{paused=false;panel.close();prevTime=performance.now()}
  dialog(match?'Leave match?':'Paused',match?'<p>The match can continue if at least two players stay in the room.</p>':'',resume)
  button('Resume',resume,'action gold')
  button('Main menu',home,'link')
}
$('exit').onclick=pause
window.addEventListener('keydown',e=>{
  if(e.key==='F3'){
    e.preventDefault()
    prefs.debug=!prefs.debug
    $('debug').hidden=!prefs.debug
    save()
  }
  if(!state || paused || panel.open || e.ctrlKey || e.altKey || e.metaKey) return
  if(e.repeat) return
  if(controls.key(e.code||e.key,true)) e.preventDefault()
  if(e.key==='Escape'){e.preventDefault();pause()}
})
window.addEventListener('keyup',e=>controls.key(e.code||e.key,false))
touchKeys.addEventListener('pointerdown',e=>{
  const key=e.target.closest('[data-key]')
  if(!key || e.button!==0 || !state || paused || panel.open || touchKeys.hidden) return
  e.preventDefault()
  key.setPointerCapture(e.pointerId)
  activeTouches.set(e.pointerId,key)
  key.dataset.held=''
  controls.key(key.dataset.key,true,e.pointerId)
})
function releaseTouch(e) {
  const key=activeTouches.get(e.pointerId)
  if(!key) return
  activeTouches.delete(e.pointerId)
  controls.key(key.dataset.key,false,e.pointerId)
  if(!Array.from(activeTouches.values()).includes(key)) delete key.dataset.held
}
for(const event of ['pointerup','pointercancel','lostpointercapture'])
  touchKeys.addEventListener(event,releaseTouch)
canvas.addEventListener('pointermove',e=>{
  if(e.pointerType!=='touch' && state && !paused && (e.movementX || e.movementY)) controls.point(e.clientX,e.clientY)
})
canvas.addEventListener('touchstart',e=>e.preventDefault(),{passive:false})
// Mouse events report each button transition even when another button is held.
canvas.addEventListener('mousedown',e=>{
  if(!state || paused) return
  if(e.button===0) controls.point(e.clientX,e.clientY)
  controls.button(e.button,true)
})
canvas.addEventListener('contextmenu',e=>{if(state) e.preventDefault()})
window.addEventListener('mouseup',e=>controls.button(e.button,false))
canvas.addEventListener('pointercancel',clearKeys)
window.addEventListener('blur',clearKeys)
document.addEventListener('visibilitychange',()=>{
  if(document.hidden) clearKeys()
  if(match) match.setBackground(document.hidden)
  else if(document.hidden) pause()
})
window.addEventListener('resize',()=>view.resize())
function sample() {
  if(document.hidden || panel.open || !state.players[me].hp) return [0,0,look,0]
  return controls.sample(view,state.players[me],state.players)
}
function advance(inputs) {
  view.remember(state)
  const events=step(state,inputs)
  view.effects(state,events)
  let healthChanged=state.tick>C.regulation && state.tick%C.hz===0
  if(state.tick===C.regulation) notice('Overtime! −5 HP / sec',60)
  for(const e of events) {
    const mine=e.id===me
    if(e.type==='fall' || e.type==='hit' || e.type==='block') healthChanged=true
    if(e.type==='fall') {
      if(mine) notice('Ring out! −'+e.damage+' HP',C.respawn)
    } else if(e.type==='out') {
      if(mine) {clearKeys();notice('Knocked out!')}
      else if(e.from===me) {notice('Knockout!');sound('score')}
      else if(state.players[me].hp) notice(names[e.id]+' is out',24)
    } else if(mine && e.type==='block' && !e.damage) notice('Perfect block!',12)
    if(mine || e.from===me || e.type==='hit' || e.type==='super' || e.type==='bolt') sound(e.type,mine || e.from===me ? 1:.25)
  }
  updateHUD(healthChanged)
}
let frames=0,stamp=0
const interval=1000/C.hz
function frame(now) {
  // Leave GPU headroom while the menu is open or solo play is paused.
  if(document.hidden || ((!state || paused) && now-prevTime<1000/30)) {
    requestAnimationFrame(frame)
    return
  }
  const dt=Math.max(0,Math.min(250,now-prevTime))
  prevTime=now
  if(state && !paused) {
    look=controls.face(view,state.players[me],state.players)
    if(match) elapsed=match.frame(now)*interval
    else {
      elapsed+=dt
      while(elapsed>=interval && state.winner===null) {
        elapsed-=interval
        advance(state.players.map(p=>p.id===me?sample():bot(state,p)))
      }
      if(state.winner!==null) conclude()
    }
  }
  const info=view.render(state,Math.min(elapsed/interval,1),me,look,now/1000,controls.target)
  frames++
  if(now-stamp>=500) {
    const ms=(now-stamp)/frames
    if(prefs.debug) $('debug').textContent=Math.round(1000/ms)+' FPS · '+ms.toFixed(1)+' ms · '+info.render.calls+
      ' draws\nTick '+(state?.tick??0)+' · '+(match?.peers??0)+' peers · RTT '+(match?.rtt??'—')+' ms\nDesync '+(match?.status??'—')+
      ' · '+info.memory.geometries+' geometries'
    frames=0
    stamp=now
  }
  requestAnimationFrame(frame)
}
window.addEventListener('pagehide',e=>{
  if(e.persisted) return home()
  lobby?.close()
  match?.close()
  view.dispose()
  closeSound()
})
home()
const invite=new URLSearchParams(location.hash.slice(1)).get('room')
if(invite && CODE.test(invite)) {
  history.replaceState(null,'',location.pathname)
  multiplayer(invite)
}
requestAnimationFrame(frame)
