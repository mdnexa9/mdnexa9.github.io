import {ID,VERSION,MAX_ONLINE,fits,validSignal} from './protocol.js'

const iceServers=[{urls:'stun:stun.cloudflare.com:3478'}]
const label='futtobe-'+VERSION
export class Mesh {
  links=new Map()
  closed=false
  constructor(id,callbacks) {
    this.id=id
    this.callbacks=callbacks
  }
  has(id) {
    const link=this.links.get(id)
    return !link?.failed && link?.dc?.readyState==='open'
  }
  unavailable(id,link) {
    if(!link || this.links.get(id)!==link) return
    // A peer losing its data channel does not remove it from the room roster.
    link.failed=true
    this.callbacks.change()
  }
  fail(reason) {
    if(!this.closed) {
      const {error}=this.callbacks
      this.close()
      error(reason)
    }
  }
  update(ids) {
    const wanted=ids.filter(x=>x!==this.id)
    if(this.closed || !ids.includes(this.id) || ids.length>MAX_ONLINE || new Set(ids).size!==ids.length
      || ids.some(id=>!ID.test(id))) throw Error('Invalid roster')
    for(const id of this.links.keys()) if(!wanted.includes(id)) this.remove(id)
    for(const id of wanted) if(!this.links.has(id)) this.add(id)
  }
  add(id) {
    const pc=new RTCPeerConnection({iceServers}), initiator=this.id<id
    const link={pc,dc:null,pending:[],seen:new Set(),chain:Promise.resolve()}
    this.links.set(id,link)
    const active=()=>this.links.get(id)===link
    const disconnected=()=>this.unavailable(id,link)
    const connected=()=>{
      clearTimeout(link.timer)
      if(!active()) return
      link.failed=false
      this.callbacks.change()
    }
    const emit=d=>{if(active() && !this.started) this.callbacks.signal(id,d)}
    link.timer=setTimeout(disconnected,18000)
    pc.onicecandidate=e=>{if(e.candidate?.candidate) emit(e.candidate.toJSON())}
    pc.onconnectionstatechange=()=>{
      if(['closed','failed','disconnected'].includes(pc.connectionState)) disconnected()
      else if(pc.connectionState==='connected' && link.dc?.readyState==='open') connected()
    }
    const attach=dc=>{
      if(!active() || link.dc || dc.label!==label || !dc.ordered || dc.maxRetransmits!==null || dc.maxPacketLifeTime!==null) {
        dc.close()
        disconnected()
        return
      }
      link.dc=dc
      dc.onopen=connected
      dc.onerror=dc.onclose=disconnected
      let count=0,last=performance.now()
      dc.onmessage=e=>{
        if(!active()) return
        const now=performance.now()
        if(now-last>1000){last=now;count=0}
        try {
          if(++count>180 || !fits(e.data,1024)) throw Error()
          const m=JSON.parse(e.data)
          if(!Array.isArray(m) || m[0]!==VERSION || m[1]!==id) throw Error()
          this.callbacks.message(id,m.slice(2))
        } catch {this.fail('Invalid peer message. Match cancelled.')}
      }
    }
    pc.ondatachannel=e=>initiator?e.channel.close():attach(e.channel)
    if(initiator) {
      attach(pc.createDataChannel(label,{ordered:true}))
      link.chain=pc.createOffer().then(d=>pc.setLocalDescription(d)).then(()=>emit(pc.localDescription.toJSON())).catch(disconnected)
    }
  }
  receive(id,data) {
    const link=this.links.get(id)
    if(!link || !validSignal(data)) return this.fail('Invalid ICE or SDP.')
    const {pc,seen,pending}=link, key=JSON.stringify(data)
    if(seen.has(key)) return
    if(seen.size>=64) return this.fail('Too many signaling messages.')
    seen.add(key)
    link.chain=link.chain.then(async()=>{
      if(this.links.get(id)!==link) return
      if(!data.type) {
        if(!pc.remoteDescription) pending.push(data)
        else await pc.addIceCandidate(data)
        return
      }
      if(pc.remoteDescription || data.type!==(id<this.id?'offer':'answer')) throw Error()
      await pc.setRemoteDescription(data)
      if(this.links.get(id)!==link) return
      for(const item of pending) await pc.addIceCandidate(item)
      pending.length=0
      if(data.type==='offer' && this.links.get(id)===link) {
        await pc.setLocalDescription(await pc.createAnswer())
        if(this.links.get(id)===link) this.callbacks.signal(id,pc.localDescription.toJSON())
      }
    }).catch(()=>this.unavailable(id,link))
  }
  send(id,payload) {
    const link=this.links.get(id),dc=link?.dc
    const raw=JSON.stringify([VERSION,this.id,...payload])
    if(dc?.readyState!=='open') {
      this.unavailable(id,link)
      return false
    }
    if(!fits(raw,1024) || dc.bufferedAmount>65536) {
      this.fail('Peer network congested.')
      return false
    }
    try {dc.send(raw);return true} catch {this.unavailable(id,link);return false}
  }
  all(payload) {
    for(const id of this.links.keys()) if(!this.send(id,payload)) return false
    return true
  }
  remove(id) {
    const link=this.links.get(id)
    if(!link) return
    this.links.delete(id)
    clearTimeout(link.timer)
    link.pc.onicecandidate=link.pc.onconnectionstatechange=link.pc.ondatachannel=null
    if(link.dc) {
      link.dc.onopen=link.dc.onerror=link.dc.onclose=link.dc.onmessage=null
      link.dc.close()
    }
    link.pc.close()
    link.pending.length=0
    link.seen.clear()
  }
  close(){
    if(this.closed) return
    this.closed=true
    for(const id of this.links.keys()) this.remove(id)
    this.callbacks=null
  }
}
