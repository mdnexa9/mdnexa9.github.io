import { VERSION,LONE_WAIT_MS,INPUT_DELAY,CODE,ID,NAME,MAX_SIGNAL,ROOM_SIZES,ROOM_PING,ROOM_PONG,fits,integer } from './protocol.js'
import { C } from '../game/sim.js'
import { Mesh } from './mesh.js'
import { Lockstep } from './lockstep.js'
import { RoomSocket } from './socket.js'

export function newCode() {
  const alphabet='ABCDEFGHJKLMNPQRSTUVWXYZ23456789'
  return Array.from(crypto.getRandomValues(new Uint8Array(16)),b=>alphabet[b&31]).join('')
}

export class Lobby {
  members=[]
  early=new Map()
  cancelled=new Set()
  constructor(code,capacity,prefs,hooks) {
    if(!CODE.test(code)) throw Error('Invalid room code.')
    this.hooks=hooks
    const url=new URL('/api/room/'+code,location.href)
    url.protocol=location.protocol==='https:'?'wss:':'ws:'
    if(capacity) {
      url.searchParams.set('create','1')
      url.searchParams.set('size',capacity)
    }
    const ws=this.ws=new RoomSocket(url)
    ws.onopen=()=>this.send('join',prefs.name)
    ws.onmessage=e=>{
      if(this.closed || e.data===ROOM_PONG) return
      try {
        if(!fits(e.data,MAX_SIGNAL)) throw Error()
        const msg=JSON.parse(e.data)
        if(!Array.isArray(msg) || msg[0]!==VERSION) throw Error()
        this.handle(...msg.slice(1))
      } catch {this.fail('Room protocol error. Reload to check for updates.')}
    }
    ws.onclose=e=>{
      if(e.reason==='Ready deadline expired') this.expire()
      else this.fail('Room unavailable or signaling quota reached. Check your code or try later. Solo is still available.')
    }
    this.timer=setTimeout(()=>this.fail('Signaling timed out. Try again later.'),12000)
  }
  send(...msg) {
    if(this.closed) return
    if(this.ws.readyState!==1 || this.ws.bufferedAmount>65536) return this.fail('Signaling unavailable.')
    try {this.ws.send(JSON.stringify([VERSION,...msg]))}
    catch {this.fail('Signaling unavailable.')}
  }
  showReadyDeadline(remaining) {
    clearInterval(this.readyTimer)
    this.readyTimer=null
    if(!remaining) return this.hooks.readyDeadline(null)
    const end=performance.now()+remaining
    const show=()=>{
      const seconds=Math.max(0,Math.ceil((end-performance.now())/1000))
      this.hooks.readyDeadline(seconds)
      if(!seconds) {
        clearInterval(this.readyTimer)
        this.readyTimer=null
      }
    }
    this.readyTimer=setInterval(show,250)
    show()
  }
  show() {
    if(this.playing) return
    const mine=this.members.find(m=>m.id===this.mesh.id)
    const complete=this.members.length>=2 && this.members.every(p=>p===mine || this.mesh.has(p.id))
    this.hooks.room(this.members,this.mesh,!!(complete&&!this.session),mine?.ready)
    if(complete && this.canLaunch) {
      this.canLaunch=false
      this.send('launch',this.session.params.id)
    }
  }
  stopCountdown() {
    clearTimeout(this.countdownTimer)
    this.starting=this.canLaunch=false
  }
  buildMesh(epoch) {
    this.mesh?.close()
    this.epoch=epoch
    this.mesh=new Mesh(this.id,{
      signal:(id,data)=>this.send('signal',id,data,epoch),
      error:reason=>this.session?this.session.fail(reason):this.fail(reason),
      change:()=>this.show(),
      message:(id,msg)=>{
        if(this.aborting || (msg[0]==='sync' && this.cancelled.has(msg[1]?.id))) return
        if(this.session) this.session.receive(id,msg,performance.now())
        else if(msg[0]==='sync' && !this.early.has(id)) this.early.set(id,msg)
        else this.fail('Unexpected peer message.')
      }
    })
  }
  abort(reason) {
    if(!this.session) return this.fail(reason)
    if(this.aborting) return
    this.aborting=reason
    this.stopCountdown()
    clearTimeout(this.timer)
    this.timer=setTimeout(()=>this.fail('Room did not respond. Try joining again.'),12000)
    this.send('abort',this.session.params.id)
  }
  reportLive() {
    if(!this.live && !this.reportedLive && !this.aborting) {
      this.reportedLive=true
      this.send('live',this.session.params.id)
    }
  }
  handle(type,d,arg,epoch,remaining) {
    if(type==='error') return this.fail(String(d).slice(0,128))
    if(type==='ready-timeout') return this.expire()
    if(this.aborting && ['freeze','rewind','resume'].includes(type)) return
    if(type==='welcome' && !this.id && ID.test(d)) {
      this.id=d
      this.heartbeat=setInterval(()=>{
        if(this.ws.readyState===WebSocket.OPEN && this.ws.bufferedAmount<65536) this.ws.send(ROOM_PING)
      },25000)
      return
    }
    if(type==='room' && this.id && ID.test(epoch) && integer(remaining,0,LONE_WAIT_MS) &&
      Array.isArray(d) && ROOM_SIZES.includes(arg) && d.length<=arg &&
      d.every(m=>typeof m.name==='string' && NAME.test(m.name) && typeof m.ready==='boolean')) {
      clearTimeout(this.timer)
      this.stopCountdown()
      if(this.session) {
        this.cancelled.add(this.session.params.id)
        this.session.close()
        this.session=null
        this.early.clear()
        this.hooks.recover()
      }
      this.playing=this.reportedLive=this.live=false
      this.revision=null
      this.aborting=null
      this.capacity=arg
      this.members=d
      if(this.epoch!==epoch || this.mesh?.closed) {
        this.early.clear()
        this.buildMesh(epoch)
      }
      this.mesh.update(d.map(m=>m.id))
      for(const id of this.early.keys()) if(!this.mesh.links.has(id)) this.early.delete(id)
      this.show()
      this.showReadyDeadline(remaining)
      return
    }
    if(type==='signal') {
      if(!this.aborting && epoch===this.epoch && this.members.some(m=>m.id===d))
        return this.mesh.receive(d,arg)
      return
    }
    if(type==='proposal' && !this.session && this.members.every(m=>m.ready) &&
      d.delay===INPUT_DELAY && JSON.stringify(d.roster)===JSON.stringify(this.members.map(m=>[m.id,m.name]))) {
      clearTimeout(this.timer)
      if(this.members.some(m=>m.id!==this.id && !this.mesh.has(m.id)))
        return this.send('abort',d.id)
      this.timer=setTimeout(()=>this.abort('Match confirmation timed out.'),12000)
      this.session=new Lockstep(d,this.mesh,{
        ...this.hooks,
        ready:p=>this.send('confirm',p.id,p.config,p.initial),
        step:inputs=>{
          this.hooks.step(inputs)
          if(this.session?.state.tick===C.hz) this.reportLive()
        },
        finish:()=>{
          if(!this.live) return this.reportLive()
          this.send('finished',this.session.params.id)
          if(!this.closed) this.hooks.finish()
        },
        error:reason=>this.abort(reason)
      })
      this.show()
      this.session.hello()
      for(const [id,msg] of this.early) this.session.receive(id,msg,performance.now())
      this.early.clear()
      return
    }
    if(type==='starting' && this.session && d===this.session.params.id) {
      if(this.starting || this.aborting) return
      this.starting=true
      this.countdownTimer=setTimeout(()=>{
        this.canLaunch=true
        this.show()
      },2000)
      this.show()
      return
    }
    if(type==='go' && this.session && d===this.session.params.id) {
      if(this.aborting) return
      clearTimeout(this.timer)
      this.timer=setTimeout(()=>this.abort('Match start timed out.'),12000)
      this.stopCountdown()
      this.playing=true
      this.hooks.play(this.session)
      this.session.start(performance.now())
      return
    }
    if(type==='live' && this.playing && this.session && d===this.session.params.id) {
      if(this.aborting) return
      clearTimeout(this.timer)
      this.live=true
      if(this.session.status==='verified') {
        this.send('finished',this.session.params.id)
        if(!this.closed) this.hooks.finish()
      }
      return
    }
    if(type==='freeze' && this.live && this.session && ID.test(d) && Array.isArray(arg) &&
      arg.length>=2 && arg.includes(this.id) && new Set(arg).size===arg.length &&
      arg.every(id=>this.session.ids.includes(id))) {
      this.revision=d
      this.survivors=arg
      const tick=this.session.freeze(arg)
      clearTimeout(this.timer)
      this.timer=setTimeout(()=>this.abort('Match resynchronization timed out.'),15000)
      this.send('frozen',d,tick)
      return
    }
    if(type==='rewind' && this.session && this.revision && d===this.revision) {
      try {this.send('resynced',d,this.session.prepare(d,arg,this.survivors))}
      catch {this.abort('Could not restore the match state.')}
      return
    }
    if(type==='resume' && this.session?.pending && d===this.revision) {
      clearTimeout(this.timer)
      this.revision=null
      this.session.resume(performance.now())
      return
    }
    if(type==='finished' && this.session?.done && d===this.session.params.id) {
      this.close(false)
      return
    }
    throw Error('Unexpected message')
  }
  fail(reason) {
    if(this.closed) return
    const {error}=this.hooks
    this.close()
    error(reason)
  }
  expire() {
    if(this.closed) return
    const {expire}=this.hooks
    this.close()
    expire()
  }
  close(notify=true) {
    if(this.closed) return
    this.closed=true
    clearTimeout(this.timer)
    clearInterval(this.heartbeat)
    clearInterval(this.readyTimer)
    this.stopCountdown()
    const ws=this.ws
    ws.onopen=ws.onmessage=ws.onclose=null
    if(notify && ws.readyState===WebSocket.OPEN) {
      try {ws.send(JSON.stringify([VERSION,'leave']))} catch {}
    }
    if(ws.readyState<WebSocket.CLOSING) ws.close(1000)
    this.session?.close()
    this.mesh?.close()
    this.session=this.mesh=this.hooks=null
    this.members=[]
    this.survivors=null
    this.early.clear()
    this.cancelled.clear()
  }
}
