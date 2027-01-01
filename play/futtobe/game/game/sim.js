// Units are millimetres and ticks. The simulation owns all mutable game state.
export const C = Object.freeze({
  rules: 9, hz: 30, regulation: 5400, ticks: 6000, radius: 16500, spawnRadius: 7300,
  extraRadius: 750, maxPlayers: 16,
  body: 620, speed: 244, friction: 85, maxImpulse: 760,
  reach: 3500, arcRatio: 15, power: 590, cooldown: 15, active: 4, stun: 4,
  waveSpeed: 850, wavePeriod: 18, boltWidth: 1350, superPower: 200, boltPower: 400,
  parry: 6,
  maxHp: 100, damage: Object.freeze([0,2,2,3]), fallDamage: 10, overtimeDamage: 5,
  credit: 90, respawn: 42, shield: 54
})
export const SWING=1, SUPER=2, BOLT=3, GUARD=4
export const NONE = Object.freeze([0, 0, 0, 0])
export const arenaRadius=n=>C.radius+Math.max(0,n-4)*C.extraRadius
export function validInput(i) {
  return Array.isArray(i) && i.length === 4 && i.every(Number.isInteger)
    && Math.abs(i[0]) <= 1 && Math.abs(i[1]) <= 1
    && i[2] >= 0 && i[2] <= 255 && i[3] >= 0 && i[3] <= GUARD
}

// The 256 aim directions divide the perimeter of a square into equal steps.
export function aim(x, z) {
  if (!x && !z) return 0
  const a = Math.abs(x) >= Math.abs(z)
    ? (x > 0 ? 0 : 128) + 32*z/x
    : (z > 0 ? 64 : 192) - 32*x/z
  return Math.round(a + 256) & 255
}
export function direction(a) {
  const t = ((a + 32) & 63) - 32
  return [[32,t],[-t,32],[-32,-t],[t,-32]][((a+32) >> 6) & 3]
}
const sq = (x,z) => x*x + z*z
export const distance2 = (a,b) => sq(a.x-b.x,a.z-b.z)
const div = (n,d) => Math.trunc(n/d) || 0
// Floor square root corrected at integer boundaries, including perfect squares.
function length(x,z) {
  const n = sq(x,z)
  let r = Math.floor(Math.sqrt(n))
  while (r*r > n) r--
  while ((r+1)*(r+1) <= n) r++
  return r
}
function rand(s,n) {
  let a = s.rng
  a ^= a << 13
  a ^= a >>> 17
  a ^= a << 5
  s.rng = a >>> 0
  return s.rng % n
}
function spawn(s,p,n) {
  const radius=C.spawnRadius+arenaRadius(n)-C.radius
  if(p.falls) {
    const [x,z]=direction(rand(s,256)), d=length(100*x,100*z)
    p.x=div(x*100*radius,d)
    p.z=div(z*100*radius,d)
  } else {
    // Space slots by angle, then quantize to millimetres before simulation.
    const angle=p.id*2*Math.PI/n
    p.x=Math.round(-Math.sin(angle)*radius) || 0
    p.z=Math.round(Math.cos(angle)*radius) || 0
  }
  Object.assign(p,{vx:0,vz:0,aim:aim(-p.x,-p.z),dead:0,shield:p.falls ? C.shield : 0,cd:0,
    stun:0,guard:0,channel:0,started:0,swing:0,strikeAim:0,hitMask:0,source:-1,until:0 })
}
export function create(seed,n=4) {
  if (!Number.isInteger(n) || n<2 || n>C.maxPlayers || !Number.isInteger(seed) || seed<1 || seed>0xffffffff)
    throw new RangeError('Invalid match parameters')
  // null while playing, player id on victory, -1 on simultaneous elimination.
  const s = {tick:0,rng:seed,players:[],waves:[],winner:null}
  for (let id=0; id<n; id++) {
    const p = {id,hp:C.maxHp,outAt:0,score:0,falls:0}
    spawn(s,p,n)
    s.players.push(p)
  }
  return s
}
function move(p,[x,z,a,action]) {
  p.aim = a
  if (p.shield) p.shield--
  if (p.cd) p.cd--
  if (p.stun) p.stun--
  if (p.swing) p.swing--
  p.guard = action===GUARD && !p.stun ? p.guard+1 : 0
  const stride = x && z ? div(C.speed*707,1000) : C.speed
  const speed = p.stun ? 0 : stride
  p.x += p.vx + x*speed
  p.z += p.vz + z*speed
  p.vx = div(p.vx*C.friction,100)
  p.vz = div(p.vz*C.friction,100)
}
function separate(a,b) {
  if (a.dead || b.dead || distance2(a,b) >= (2*C.body)**2) return
  const x = b.x-a.x, z = b.z-a.z, d = length(x,z)
  const amount = C.body - (d >> 1)
  const dx = d ? div(x*amount,d) : amount, dz = d ? div(z*amount,d) : 0
  a.x -= dx
  a.z -= dz
  b.x += dx
  b.z += dz
}

// Test the strip crossed during this step, including the fighter's body.
export function inRange(a,b,action) {
  const x=b.x-a.x,z=b.z-a.z,d2=sq(x,z)
  const [ax,az]=direction(a.swing ? a.strikeAim : a.aim)
  const dot=ax*x+az*z,len2=sq(ax,az)
  if(action===SWING) return dot>0 && d2<=C.reach**2 && C.arcRatio*dot*dot>=len2*d2
  const lo=Math.max(0,(a.age-1)*C.waveSpeed-C.body)
  const hi=a.age*C.waveSpeed+C.body
  if(action===SUPER) return d2>=lo*lo && d2<=hi*hi
  return dot>0 && dot*dot>=len2*lo*lo && dot*dot<=len2*hi*hi &&
    (ax*z-az*x)**2<=len2*C.boltWidth**2
}
const powers=[0,C.power,C.superPower,C.boltPower]

// Swings originate at the fighter, waves keep their launch position.
function collectAttacks(s,inputs,events) {
  const attacks=[]
  for(const p of s.players) {
    if(p.dead) continue
    const action=inputs[p.id][3]
    const channel=action===SUPER || action===BOLT ? action : 0
    if(p.channel!==channel) {
      p.channel=channel
      p.started=s.tick
    }
    if(p.stun) {p.channel=0;continue}
    if(p.guard) {
      p.swing=0
      continue
    }
    if(channel) {
      // Release or switch at any time. Previously launched fronts keep travelling.
      p.swing=p.shield=0
      if((s.tick-p.started)%C.wavePeriod===0) {
        s.waves.push({id:p.id,action,x:p.x,z:p.z,aim:p.aim,age:0,hitMask:0})
        events.push({type:action===SUPER?'super':'bolt',id:p.id,aim:p.aim})
      }
      continue
    }
    if(action===SWING && !p.cd) {
      p.swing=C.active
      p.hitMask=0
      p.strikeAim=p.aim
      p.cd=C.cooldown
      p.shield=0
      events.push({type:'swing',id:p.id,aim:p.aim})
    }
    if(p.swing) attacks.push(p)
  }
  const radius=arenaRadius(s.players.length)
  s.waves=s.waves.filter(w=>w.age*C.waveSpeed<=radius+length(w.x,w.z)+C.body)
  for(const wave of s.waves) wave.age++
  return attacks.concat(s.waves)
}

function resolveHits(s,attacks,damage,events) {
  for(const target of s.players) {
    if(target.dead || target.shield) continue
    const bit=1<<target.id
    let strongest=0
    for(const origin of attacks) {
      const action=origin.action ?? SWING
      if(origin.id===target.id || (origin.hitMask & bit) || !inRange(origin,target,action)) continue
      origin.hitMask|=bit

      const blocked=target.guard>0
      const power=blocked ? 0 : powers[action]
      const loss=blocked ? Number(target.guard>C.parry) : C.damage[action]
      if(!blocked) {
        const [x,z]=action===BOLT ? direction(origin.aim) : [target.x-origin.x,target.z-origin.z]
        const d=length(x,z) || 1
        target.vx+=div(power*x,d)
        target.vz+=div(power*z,d)
        if(action===SWING) target.stun=C.stun
      }
      if(loss && (!strongest || power>strongest)) {
        strongest=power
        target.source=origin.id
        target.until=s.tick+C.credit+1
      }
      damage[target.id]+=loss
      events.push({type:blocked?'block':'hit',id:target.id,from:origin.id,damage:loss})
    }
    if(!strongest) continue
    const limit=Math.max(C.maxImpulse,strongest)
    const speed=length(target.vx,target.vz)
    if(speed>limit) {
      target.vx=div(target.vx*limit,speed)
      target.vz=div(target.vz*limit,speed)
    }
  }
}

export function step(s,inputs) {
  if (s.winner!==null || s.tick>=C.ticks) return []
  const ps = s.players, events = []
  if (inputs.length!==ps.length || !inputs.every(validInput)) throw new TypeError('Invalid inputs')
  for (const p of ps) {
    if (!p.hp) continue
    if (p.dead) {
      if (--p.dead) continue
      spawn(s,p,ps.length)
      events.push({type:'spawn',id:p.id})
    }
    move(p,inputs[p.id])
  }
  for (const a of ps) for (let j=a.id+1; j<ps.length; j++) separate(a,ps[j])

  // Defer permanent elimination until all attacks on this tick have landed.
  // That lets two lethal swings trade even when their player ids differ.
  const damage=ps.map(()=>0), radius=arenaRadius(ps.length)
  for (const p of ps) {
    if (p.dead || sq(p.x,p.z) <= radius**2) continue
    const from = p.until > s.tick ? p.source : -1
    damage[p.id]=C.fallDamage
    p.guard=p.channel=p.swing=0
    p.dead = C.respawn
    p.falls++
    events.push({type:'fall',id:p.id,from,damage:C.fallDamage})
  }
  const attacks=collectAttacks(s,inputs,events)
  resolveHits(s,attacks,damage,events)
  const drain=s.tick>=C.regulation && (s.tick+1)%C.hz===0 ? C.overtimeDamage : 0
  let alive=0,last=-1
  for(const p of ps) {
    if(!p.hp) continue
    const loss=damage[p.id]
    // Overtime also applies off the island and through spawn shields.
    const lethal=loss>=p.hp
    p.hp=Math.max(0,p.hp-loss-drain)
    if(!p.hp) {
      const from=lethal && p.until>s.tick ? p.source : -1
      if(from>=0) ps[from].score++
      p.dead=-1
      p.outAt=s.tick+1
      p.channel=p.guard=p.swing=p.shield=0
      events.push({type:'out',id:p.id,from})
      continue
    }
    alive++
    last=p.id
  }
  s.tick++
  if(alive<=1) s.winner=last
  return events
}

// Stable key ordering for objects, preserve entity order for arrays. FNV-1a.
export function checksum(state) {
  const str = JSON.stringify(state,(_,v) => v && typeof v==='object' && !Array.isArray(v)
    ? Object.fromEntries(Object.keys(v).sort().map(k => [k,v[k]])) : v)
  let h = 2166136261
  for (let i=0; i<str.length; i++) h = Math.imul(h ^ str.charCodeAt(i),16777619)
  return (h>>>0).toString(16).padStart(8,'0')
}
export const configHash = checksum(C)
