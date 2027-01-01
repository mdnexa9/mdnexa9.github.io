import { C,arenaRadius,aim,direction,distance2,NONE,SWING,SUPER,BOLT,GUARD } from './sim.js'

const steps=[[-1,0],[1,0],[0,-1],[0,1],[-1,-1],[1,1],[-1,1],[1,-1]]

// React to visible attacks only. Estimate where each of the eight movement
// choices would end up, including the remaining knockback and the ring edge.
function evade(s,p,heading) {
  if(p.stun || p.shield) return null
  let threat,action,frames=Infinity
  for(const w of s.waves) {
    if(w.id===p.id || (w.hitMask & (1<<p.id))) continue
    const reaction=(s.rng+p.id*7+s.tick-w.age+w.id*11)>>>0
    if(w.age<2+reaction%3) continue
    const x=p.x-w.x,z=p.z-w.z,[dx,dz]=direction(w.aim),len=Math.hypot(dx,dz)
    const circular=w.action===SUPER
    const dist=circular?Math.hypot(x,z):(x*dx+z*dz)/len
    const eta=Math.ceil((dist-C.body)/C.waveSpeed)-w.age
    if(eta<0 || eta>10 || eta>=frames) continue
    if(!circular && Math.abs(dx*z-dz*x)/len>C.boltWidth+300) continue
    // Guard a ring as it arrives. For a line, prefer a sidestep if possible.
    if(eta<=2 && reaction%(circular?3:5)!==0) return [0,0,heading,GUARD]
    if(circular) continue
    threat=w
    action=BOLT
    frames=Math.max(1,eta)
  }
  for(const other of s.players) {
    if(other===p || other.dead) continue
    if(other.swing>1 && other.swing-1<frames && !(other.hitMask & (1<<p.id)) &&
        distance2(other,p)<(C.reach+700)**2) {
      threat=other
      action=SWING
      frames=other.swing-1
    }
  }
  if(!threat) return null
  const [dx,dz]=direction(threat.aim)
  let motion=null,best=-Infinity
  const friction=C.friction/100
  const inertia=(1-friction**frames)/(1-friction)
  for(const [mx,mz] of steps) {
    const stride=C.speed*frames*(mx && mz ? .707 : 1)
    const end={x:p.x+p.vx*inertia+mx*stride,z:p.z+p.vz*inertia+mz*stride}
    const radius=Math.hypot(end.x,end.z)
    if(radius>arenaRadius(s.players.length)-500) continue
    const x=end.x-threat.x,z=end.z-threat.z
    const clearance=action===BOLT?Math.abs(dx*z-dz*x)/Math.hypot(dx,dz):Math.hypot(x,z)
    const score=clearance-radius*.09
    if(score>best) {best=score;motion=[mx,mz,heading,0]}
  }
  return motion
}

// Bots use the same movement, recovery and action limits as humans.
export function bot(s,p) {
  if(p.dead) return NONE
  let enemy,near=Infinity,close=0
  for(const other of s.players) {
    if(other.dead || other.shield || other===p) continue
    const d=distance2(p,other)
    if(d<4600**2) close++
    if(d<near) { near=d; enemy=other }
  }
  const attacker=s.players[p.source]
  if(attacker && s.tick<p.until && !attacker.dead && !attacker.shield && near>C.reach**2) {
    enemy=attacker
    near=distance2(p,enemy)
  }
  const retreat=p.x*p.x+p.z*p.z > (arenaRadius(s.players.length)-1800)**2
  const target = retreat || !enemy ? {x:0,z:0} : enemy
  const x=target.x-p.x,z=target.z-p.z
  const facing=enemy ? aim(enemy.x-p.x,enemy.z-p.z) : aim(x,z)
  const dodge=evade(s,p,facing)
  if(dodge) return dodge
  if(!retreat && p.cd>6) return [0,0,facing,0]
  let action=0
  if((s.tick+3*p.id+Math.floor(s.tick/45)*(p.id+1))%8===0) {
    const phase=(s.tick+p.id*37+s.rng%90)%90
    if(enemy && phase<16 && near>2500**2) action=close>=2 || (s.tick+p.id)%4===0 ? SUPER : BOLT
    if(!action && near<(C.reach-150)**2) action=SWING
  }
  return [Math.abs(x)*2<Math.abs(z)?0:Math.sign(x),
    Math.abs(z)*2<Math.abs(x)?0:Math.sign(z),facing,action]
}
