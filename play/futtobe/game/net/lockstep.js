import { C,create,step,checksum,configHash,NONE,validInput } from '../game/sim.js'
import { VERSION,INPUT_DELAY,ID,NAME,HASH,MAX_ONLINE,integer } from './protocol.js'

const CHECK=150, FUTURE=60, WAIT=6000, LIMIT=240000
const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b)
const validHash=s=>typeof s==='string' && HASH.test(s)
export class Lockstep {
  buffer=new Map()
  reports=new Map()
  synced=new Set()
  confirmed=new Set()
  started=false
  done=false
  status='syncing'
  log=[]
  waitSince=null
  rtt=null
  ping=-1
  constructor(params,mesh,hooks) {
    const {id,seed,delay,roster}=params
    if(typeof id!=='string' || !ID.test(id) || !integer(seed,1,0xffffffff)
        || delay!==INPUT_DELAY || !Array.isArray(roster) || !integer(roster.length,2,MAX_ONLINE)
        || roster.some(([key,name],i)=>typeof key!=='string' || !ID.test(key) ||
           typeof name!=='string' || !NAME.test(name) || (i>0 && key<=roster[i-1][0]))) throw Error('Invalid proposal')
    this.mesh=mesh
    this.hooks=hooks
    this.ids=roster.map(p=>p[0])
    this.active=new Set(this.ids.map((_,i)=>i))
    this.revision=id
    this.me=this.ids.indexOf(mesh.id)
    this.peers=roster.length-1
    if(this.me<0 || this.ids.some(k=>k!==mesh.id && !mesh.has(k)) || mesh.links.size!==this.peers)
      throw Error('Incomplete mesh')
    this.state=create(seed,roster.length)
    this.baseline=structuredClone(this.state)
    this.params={id,seed,delay,roster,version:VERSION,config:configHash,tick:0,initial:checksum(this.state)}
    this.next=delay
    for(let t=0;t<delay;t++) this.buffer.set(t,this.ids.map(()=>NONE))
    this.expected=this.ids.map(()=>delay)
    this.nextCheck=this.ids.map(()=>CHECK)
    this.finalTick=null
  }
  hello() {this.mesh.all(['sync',this.params])}
  send(...msg) {return this.mesh.all([this.revision,...msg])}
  // The signaling room releases the match only after every participant has
  // verified the complete proposal directly on every open channel.
  start(now) {
    if(this.done || this.started || this.synced.size!==this.peers) return this.fail('Incomplete start confirmation.')
    this.started=true
    this.mesh.started=true
    this.origin=this.lastProgress=now
    this.status='OK'
    this.hooks.start(this.state,this.params.roster.map(p=>p[1]),this.me)
    this.sample(now)
  }
  // Hidden tabs can lose animation frames. Peer inputs drive the clock there,
  // with a timer for quiet channels and timeout checks.
  setBackground(hidden) {
    clearInterval(this.backgroundTimer)
    this.backgroundTimer=hidden && !this.done
      ? setInterval(()=>this.frame(performance.now()),1000/C.hz)
      : null
  }
  freeze(roster) {
    this.suspended=true
    this.pending=null
    this.mesh.update(roster)
    this.hooks.notice('Player left. Synchronizing the match…',C.ticks)
    return this.state.tick
  }
  prepare(revision,tick,roster) {
    if(!integer(tick,this.baseline.tick,this.state.tick)) throw Error('Invalid resume tick.')
    const state=structuredClone(this.baseline)
    for(let t=state.tick;t<tick;t++) step(state,this.log[t-this.baseline.tick])
    if(state.tick!==tick) throw Error('Cannot replay to the resume tick.')
    const active=new Set(roster.map(id=>this.ids.indexOf(id)))
    for(const p of state.players) {
      if(active.has(p.id) || !p.hp) continue
      Object.assign(p,{hp:0,dead:-1,outAt:Math.max(1,tick),guard:0,channel:0,swing:0,shield:0})
    }
    const alive=state.players.filter(p=>p.hp>0)
    state.winner=alive.length>1?null:alive[0]?.id??-1
    this.pending=state
    this.revision=revision
    this.active=active
    this.peers=active.size-1
    this.buffer.clear()
    this.reports.clear()
    this.confirmed.clear()
    this.verified=false
    this.endHash=null
    this.finalTick=null
    this.waitSince=null
    this.rtt=null
    this.ping=-1
    this.next=tick+this.params.delay
    this.expected=this.ids.map(()=>this.next)
    this.nextCheck=this.ids.map((_,i)=>active.has(i)?(Math.floor(tick/CHECK)+1)*CHECK:Infinity)
    for(let t=tick;t<this.next;t++) this.buffer.set(t,this.ids.map(()=>NONE))
    return checksum(state)
  }
  resume(now) {
    const state=this.pending
    this.pending=null
    this.baseline=structuredClone(state)
    this.log.length=0
    this.state=state
    this.origin=now-state.tick*1000/C.hz
    this.lastProgress=now
    this.suspended=this.done=false
    this.status='OK'
    this.hooks.resync(this.state,this.params.roster.map(p=>p[1]),this.me)
    if(state.winner!==null) {
      this.verified=true
      this.endHash=checksum(state)
      this.confirmed=new Set(this.mesh.links.keys())
      this.finish()
    }
  }
  receive(id,msg,now) {
    if((this.done || this.suspended) && !this.pending) return
    const i=this.ids.indexOf(id)
    if(i===this.me || !this.active.has(i)) return
    if(msg[0]==='sync' && msg.length===2) {
      const t=msg[1]
      if(!equal(t,this.params)) return this.fail('Start parameters differ.')
      if(this.synced.has(id)) return
      this.synced.add(id)
      if(this.synced.size===this.peers) this.hooks.ready(this.params)
      return
    }
    const [revision,type,t,data,extra]=msg
    if(revision!==this.revision) return
    if(!this.synced.has(id)) return this.fail('Unconfirmed sender.')
    if(type==='i' && msg.length===4 && validInput(data) && integer(t,this.params.delay,C.ticks-1)) {
      if(t<this.expected[i]) {
        const old=this.buffer.get(t)?.[i] ?? (this.pending?undefined:this.log[t-this.baseline.tick]?.[i])
        if(!equal(data,old)) this.fail('Conflicting duplicate input.')
        return
      }
      if(t!==this.expected[i] || t>this.state.tick+FUTURE) return this.fail('Invalid input sequence.')
      this.expected[i]++
      this.insert(i,t,data)
      if(this.backgroundTimer) this.frame(now)
      return
    }
    if(type==='check' && msg.length===5 && validHash(data) && integer(t,1,C.ticks)) {
      const final=extra!==null, next=this.nextCheck[i]
      if(final && (!Array.isArray(extra) || extra.length!==this.ids.length ||
          !extra.every(hp=>integer(hp,0,C.maxHp)) || extra.filter(Boolean).length>1))
        return this.fail('Invalid final health.')
      // A terminal tick replaces the upcoming periodic check, including when
      // the final knockout falls exactly on a checkpoint.
      if(t>this.state.tick+FUTURE || t<=next-CHECK || t>next || (!final && (t!==next || t===C.ticks)))
        return this.fail('Invalid checksum sequence.')
      if(final) {
        if((this.finalTick!==null && this.finalTick!==t) ||
            (!this.pending && this.state.tick>=t && (this.state.tick!==t || this.state.winner===null)))
          return this.fail('Desync at final tick.')
        this.finalTick=t
      }
      this.nextCheck[i]=final?Infinity:next+CHECK
      this.report(i,t,data,extra)
      return
    }
    if(type==='ack' && msg.length===3 && validHash(t) && this.nextCheck[i]===Infinity) {
      if(this.endHash && this.endHash!==t) return this.fail('Final checksum mismatch.')
      this.endHash=t
      this.confirmed.add(id)
      this.finish()
      return
    }
    if(type==='ping' && msg.length===3 && integer(t,0,LIMIT)) {
      this.mesh.send(id,[this.revision,'pong',t])
      return
    }
    if(type==='pong' && msg.length===3 && integer(t,0,LIMIT)) {
      if(this.ping===t) this.rtt=Math.max(this.rtt??0,Math.round(now-this.origin-t))
      return
    }
    this.fail('Invalid peer input. Match cancelled.')
  }
  insert(i,t,input) {
    if(!this.buffer.has(t)) this.buffer.set(t,this.ids.map((_,index)=>this.active.has(index)?null:NONE))
    this.buffer.get(t)[i]=input
  }
  // Producer has its own clock. It keeps filling a bounded lookahead even
  // if a missing remote input blocks the consumer.
  sample(now) {
    if(!this.started || this.done || this.suspended) return
    const current=Math.max(0,now-this.origin)
    const connected=Array.from(this.mesh.links.keys()).every(id=>this.mesh.has(id))
    if(current>LIMIT || now-this.lastProgress>(connected?WAIT:15000)) return this.fail('Peer timeout. Match cancelled.')
    if(this.state.winner!==null) return
    if(this.nextCheck.some((tick,i)=>i!==this.me && this.state.tick-tick>=CHECK)) {
      return this.fail('Missing checksum. Match cancelled.')
    }
    if(!connected) return
    const target=Math.min(Math.floor(current*C.hz/1000)+this.params.delay,
      this.state.tick+this.params.delay+6,C.ticks-1)
    while(this.next<=target && !this.done) {
      const input=this.buffer.get(this.next)?.[this.me]??this.hooks.sample()
      this.insert(this.me,this.next,input)
      if(!this.send('i',this.next,input)) return
      this.next++
    }
    if(current-this.ping>2000) {
      this.ping=Math.floor(current)
      this.rtt=null
      this.send('ping',this.ping)
    }
  }
  frame(now) {
    if(this.done || !this.started || this.suspended) return 1
    this.sample(now)
    const goal=Math.max(0,(now-this.origin)*C.hz/1000)
    const end=Math.min(C.ticks,Math.floor(goal),this.state.tick+10)
    while(!this.done && this.state.winner===null && this.state.tick<end) {
      const t=this.state.tick, row=this.buffer.get(t)
      if(!row || row.includes(null)) {
        this.waitSince??=now
        if(now-this.waitSince>180 && this.status!=='waiting') {
          this.status='waiting'
          this.hooks.notice('Waiting for inputs…',C.ticks)
        }
        break
      }
      if(this.status==='waiting'){this.status='OK';this.hooks.notice('',1)}
      this.waitSince=null
      this.buffer.delete(t)
      this.log.push(row)
      this.hooks.step(row)
      if(this.done) break
      this.lastProgress=now
      const final=this.state.winner!==null
      if(this.finalTick!==null && (final ? t+1!==this.finalTick : t+1>=this.finalTick)) {
        this.fail('Desync at final tick.')
        break
      }
      if(final || (t+1)%CHECK===0) {
        const hash=checksum(this.state), health=final?this.state.players.map(p=>p.hp):null
        if(final) {
          this.finalTick=t+1
          this.hooks.notice('Verifying result…',C.ticks)
        }
        if(!this.send('check',t+1,hash,health)) break
        this.report(this.me,t+1,hash,health)
      }
    }
    return Math.max(0,Math.min(1,goal-this.state.tick))
  }
  report(i,t,hash,health) {
    const report=this.reports.get(t)??{hash,health,who:new Set()}
    if(report.hash!==hash || !equal(report.health,health)) return this.fail('Desync at tick '+t+'. Match cancelled.')
    report.who.add(i)
    this.reports.set(t,report)
    if(report.who.size!==this.active.size) return
    this.reports.delete(t)
    if(health!==null) {
      if(this.endHash && this.endHash!==hash) return this.fail('Final checksum mismatch.')
      this.endHash=hash
      this.verified=true
      if(this.send('ack',hash)) this.finish()
    }
  }
  finish() {
    if(!this.verified || this.confirmed.size!==this.peers || this.done) return
    this.done=true
    this.setBackground(false)
    this.status='verified'
    this.hooks.finish()
  }
  fail(reason) {
    if(this.done) return
    const {error}=this.hooks
    this.status='cancelled'
    this.close()
    error(reason)
  }
  close() {
    if(this.closed) return
    this.closed=true
    this.done=true
    this.setBackground(false)
    this.mesh.close()
    this.buffer.clear()
    this.reports.clear()
    this.synced.clear()
    this.confirmed.clear()
    this.log.length=0
    this.pending=this.baseline=this.hooks=null
  }
}
