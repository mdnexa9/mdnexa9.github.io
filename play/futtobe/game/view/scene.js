import * as T from '../vendor/three.module.min.js'
import { C,arenaRadius,direction,BOLT } from '../game/sim.js'
import { island,pilot,suits,cloud } from './models.js'

const unit=1/1000
const pi=Math.PI
const halfArc=Math.acos(1/Math.sqrt(C.arcRatio))
export function buildScene(canvas) {
  let sizeOfArena=C.radius*unit
  const renderer=new T.WebGLRenderer({canvas,alpha:true,antialias:true,powerPreference:'high-performance'})
  const scene=new T.Scene(), camera=new T.OrthographicCamera(-1,1,1,-1,.1,200)
  const home=new T.Group(), field=new T.Group(), sky=new T.Group()
  const key=new T.DirectionalLight(0xfff6dc,2.18)
  key.position.set(-6,10,5)
  const back=new T.DirectionalLight(0xb5ebff,1.45)
  back.position.set(3,4,-6)
  scene.add(home,field,sky,key,back,new T.HemisphereLight(0xfff9ff,0xa1a1e1,1.92))
  const paint=new T.MeshLambertMaterial({vertexColors:true})
  const flat=(color,opacity=1)=>new T.MeshBasicMaterial({color,opacity,transparent:opacity<1,depthWrite:opacity===1})
  const add=(parent,obj,x=0,y=0,z=0,size=1)=>{
    parent.add(obj)
    obj.position.set(x,y,z)
    obj.scale.setScalar(size)
    return obj
  }
  const circle=new T.CircleGeometry(1,32), shade=flat(0x153056,.25)
  function shadow(parent,r) {
    const m=add(parent,new T.Mesh(circle,shade),0,.04,0,r)
    m.rotation.x=-pi/2
    return m
  }
  const clouds=cloud(new T.MeshLambertMaterial({color:0xaddefd,emissive:0x9fd6ff,emissiveIntensity:.7}))
  const hazy=paint.clone()
  hazy.emissive.set(0x52b9fe)
  hazy.emissiveIntensity=.59
  const land=island(hazy,'pine')
  const scenery=[]
  function distant(obj,x,y,scale) {
    scenery.push({obj:add(sky,obj.clone()),x,y,scale})
  }
  for (const [x,y,r] of [[-.05,.34,.063],[.19,.95,.105],[.48,.89,.051],[1,.64,.096],
    [1,.26,.055],[.405,.49,.025],[.79,.89,.1],[-.1,.91,.14],[.755,.514,.082]]) distant(clouds,x,y,r)
  for(const [x,y,r] of [[-.018,.6,.104],[.442,.797,.056],[.969,.449,.074],
    [.51,.588,.033],[.41,.085,.017]]) distant(land,x,y,r)
  const hero=pilot(0,paint)
  const plinth=add(home,island(paint,'hero'),.32,0,0,3.28)
  plinth.rotation.y=.25
  add(home,hero.group)
  hero.group.rotation.y=-.5
  hero.group.rotation.z=-.055
  hero.weapon.scale.setScalar(.9)
  hero.weapon.position.x=-1.16
  hero.weapon.rotation.y=-.32
  shadow(home,1.3).scale.z=.86
  const arena=add(field,island(paint,'arena'))
  // Draw each travelling front against the arena plane in world metres.
  // Meshes are reused. The same launch position and direction feed collisions.
  const plane=new T.PlaneGeometry(2,2)
  const pool=[]
  function makeFront() {
    const material=new T.ShaderMaterial({
      transparent:true,depthWrite:false,
      uniforms:{origin:{value:new T.Vector2()},axis:{value:new T.Vector2()},
        front:{value:0},linearWave:{value:false},tint:{value:new T.Color()},
        radius:{value:sizeOfArena},width:{value:C.boltWidth*unit}},
      vertexShader:`
        varying vec2 ground;
        void main(){
          ground=(modelMatrix*vec4(position,1.)).xz;
          gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
        }`,
      fragmentShader:`
        varying vec2 ground;
        uniform vec2 origin,axis;
        uniform float front,radius,width;
        uniform bool linearWave;
        uniform vec3 tint;
        void main(){
          if(dot(ground,ground)>radius*radius) discard;
          vec2 p=ground-origin;
          float d=length(p), side=abs(p.x*axis.y-p.y*axis.x);
          float edge=0.,guide=0.;
          if(linearWave){
            d=dot(p,axis);
            if(d<0. || side>width+.06) discard;
            edge=smoothstep(width-.10,width,side);
            if(d>front) guide=.12+.56*edge;
          }
          float tail=front-d;
          float core=1.-smoothstep(.045,.155,abs(tail));
          float echo=1.-smoothstep(.02,.095,abs(tail-.51));
          float glow=max(0.,1.-abs(tail)/(linearWave?2.65:1.28));
          float alpha=max(guide,max(.96*core,.65*echo+.54*glow*glow));
          if(alpha<.01) discard;
          gl_FragColor=vec4(mix(tint,vec3(1.),.84*core),min(1.,alpha));
          #include <colorspace_fragment>
        }`
    })
    const item=add(field,new T.Mesh(plane,material),0,.12,0)
    item.rotation.x=-pi/2
    return item
  }
  function drawWaves(waves,id,blend) {
    while(pool.length<waves.length) pool.push(makeFront())
    for(const [i,item] of pool.entries()) {
      const w=waves[i]
      item.visible=!!w
      if(!w) continue
      const u=item.material.uniforms,line=w.action===BOLT
      item.scale.setScalar(sizeOfArena)
      u.radius.value=sizeOfArena
      u.origin.value.set(w.x*unit,w.z*unit)
      u.axis.value.set(...direction(w.aim)).normalize()
      u.linearWave.value=line
      u.front.value=(w.age-1+blend)*C.waveSpeed*unit
      u.tint.value.set(w.id===id?(line?0x008aff:0xffa000):0xf72958)
    }
  }
  const barPlane=new T.PlaneGeometry()
  const players=[]
  function makePlayer(i) {
    const color=suits[i]
    const avatar=pilot(i,paint)
    field.add(avatar.group)
    const hpBar=add(field,new T.Group())
    const barLayer=tint=>add(hpBar,new T.Mesh(barPlane,new T.MeshBasicMaterial({
      color:tint,depthTest:false,depthWrite:false,transparent:true
    })))
    const bg=barLayer(0x13264b), hpFill=barLayer(color)
    bg.scale.set(1.96,.27,1)
    bg.renderOrder=10
    hpFill.renderOrder=11
    const marker=add(field,new T.Mesh(new T.RingGeometry(.68,.79,32),flat(color)))
    marker.rotation.x=-pi/2
    const sweep=add(field,new T.Mesh(new T.RingGeometry(.50,1,32,1,-halfArc,2*halfArc),flat(0xfff3a0,.8)))
    const shield=add(field,new T.Mesh(new T.IcosahedronGeometry(1.29,1),flat(0x9effff,.32)))
    const guard=add(field,new T.Mesh(new T.IcosahedronGeometry(1.42,1),flat(0x95deff,.65)))
    guard.material.wireframe=true
    return {...avatar,marker,hpBar,hpFill,shadow:shadow(field,.87),sweep,shield,prev:new T.Vector2(),
      phase:0,stride:0,gait:0,travel:0,guard,shock:-100,
      swing:-100,hit:-100,angle:0}
  }
  const guide=add(field,new T.Group())
  const arc=add(guide,new T.Mesh(new T.RingGeometry(.955,1,40,1,-halfArc,2*halfArc),flat(0xffffff,.9)))
  const sector=add(guide,new T.Mesh(new T.RingGeometry(.26,.96,40,1,-halfArc,2*halfArc),flat(0xffffff,.14)))
  const arrow=add(guide,new T.Mesh(new T.CircleGeometry(.105,3),flat(0xffffff)),.85,0,.006)
  const lock=add(field,new T.Mesh(new T.RingGeometry(.94,1.03,32),flat(0xfff586,.95)))
  lock.rotation.x=-pi/2
  const pointer=add(field,new T.Mesh(new T.ConeGeometry(.22,.53,4),flat(0xffed20)))
  const bits=add(field,new T.InstancedMesh(new T.BoxGeometry(.13,.13,.13),flat(0xffffff),128))
  bits.frustumCulled=false
  const dummy=new T.Object3D(), tint=new T.Color()
  const fx=Array.from({length:128},()=>({start:-100}))
  let slot=0
  function effects(s,events) {
    // Subtract the previous knockback velocity. Only walking advances the gait.
    for(const p of s.players) {
      const a=players[p.id]
      const dx=p.x-a.prev.x-a.vx,dz=p.z-a.prev.y-a.vz
      const distance=Math.hypot(dx,dz)
      const moving=!p.dead && distance>55 && distance<C.speed*1.6
      a.phase=(a.phase+a.stride)%(2*pi)
      a.stride=moving ? distance*.00235 : 0
      a.gait=Math.max(0,Math.min(1,a.gait+(moving?.38:-.38)))
      if(moving) a.travel=Math.atan2(dx,dz)
    }
    for(const e of events) {
      const a=players[e.id],p=s.players[e.id]
      if(e.type==='swing') {a.swing=s.tick; a.angle=e.aim; continue}
      const shock=e.type==='super'
      if(shock) a.shock=s.tick
      if(e.type==='bolt') {a.swing=s.tick;a.angle=e.aim}
      if(e.type==='block') a.block=s.tick
      if(e.type==='hit') a.hit=s.tick
      if(e.type==='spawn') {a.prev.set(p.x,p.z);a.gait=a.stride=0}
      for(let i=0;i<(shock?40:19);i++) {
        const j=slot++%fx.length,f=fx[j]
        f.start=s.tick
        const speed=shock?.31+i%3*.032:.06+i%3*.03
        f.x=p.x*unit
        f.z=p.z*unit
        f.dx=Math.cos(i*2.4)*speed
        f.dz=Math.sin(i*2.4)*speed
        f.dy=.09+i%5*.046
        bits.setColorAt(j,tint.set(i%2 ? 0xffffff : shock?0xffc822:e.type==='bolt'?0x16eaff:
          e.type==='block'?0x78faff:suits[e.id]))
      }
      bits.instanceColor.needsUpdate=true
    }
  }
  let W,H,angle,mode
  function resize(play=mode) {
    mode=play
    field.visible=play
    home.visible=!play
    const aspect=innerWidth/innerHeight, portrait=aspect<.88
    angle=play?.772:.25
    H=play?Math.max(sizeOfArena*1.79,(sizeOfArena*2+3)/aspect):Math.max(7.35,portrait?8.6/aspect:13.9/aspect)
    W=H*aspect
    const x=play?0:W*(portrait?0:-.25)
    const y=play?.18:H*(portrait?-.092:.244)
    camera.position.set(x,60*Math.sin(angle)+y*Math.cos(angle),60*Math.cos(angle)-y*Math.sin(angle))
    camera.rotation.x=-angle
    Object.assign(camera,{left:-W/2,right:W/2,top:H/2,bottom:-H/2})
    camera.updateProjectionMatrix()
    renderer.setPixelRatio(Math.min(devicePixelRatio,1.5))
    renderer.setSize(innerWidth,innerHeight,false)
    for(const item of scenery) {
      const {obj,x,y,scale}=item
      obj.position.set((x-.5)*W,(.5-y)*H,-95).applyQuaternion(camera.quaternion).add(camera.position)
      obj.scale.setScalar(scale*H)
      obj.rotation.x=play?-.57:0
    }
  }
  function remember(s) {
    for(const p of s.players) {
      const a=players[p.id]
      a.prev.set(p.x,p.z)
      a.vx=p.vx
      a.vz=p.vz
    }
  }
  function start(s) {
    sizeOfArena=arenaRadius(s.players.length)*unit
    arena.scale.setScalar(sizeOfArena)
    while(players.length<s.players.length) players.push(makePlayer(players.length))
    resize(true)
    remember(s)
    for(const a of players) {
      a.hit=a.swing=a.shock=a.block=-100
      a.phase=a.stride=a.gait=0
      a.guard.visible=a.hpBar.visible=false
      a.group.visible=a.marker.visible=a.shadow.visible=a.sweep.visible=a.shield.visible=false
    }
    for(const f of fx) f.start=-100
  }
  function end() {
    for(const wave of pool.splice(0)) {
      wave.removeFromParent()
      wave.material.dispose()
    }
    for(const p of players.splice(0)) {
      for(const part of [p.group,p.hpBar,p.marker,p.shadow,p.sweep,p.shield,p.guard]) {
        part.removeFromParent()
        part.traverse(obj=>{
          if(!obj.isMesh) return
          if(obj.geometry!==barPlane && obj.geometry!==circle) obj.geometry.dispose()
          if(obj.material!==paint && obj.material!==shade) obj.material.dispose()
        })
      }
    }
    plane.dispose()
    barPlane.dispose()
    resize(false)
  }
  function cursor(mx,my,p) {
    return [(mx/innerWidth-.5)*W*1000-p.x, ((my/innerHeight-.5)*H-.18)*1000/Math.sin(angle)-p.z]
  }
  function draw(s,blend,id,look,time,target) {
    drawWaves(s.waves,id,blend)
    lock.visible=false
    const t=s.tick+blend
    for(const p of s.players) {
      const a=players[p.id], {group,prev,weapon,marker,pivot,sweep,shield}=a
      const dead=!!p.dead, age=t-a.swing, waveAge=t-a.shock
      const spinning=waveAge<12 && !p.guard
      const x=(prev.x+(p.x-prev.x)*blend)*unit,z=(prev.y+(p.z-prev.y)*blend)*unit
      const gone=p.outAt?t-p.outAt:C.respawn-p.dead+blend
      const size=dead ? Math.max(0,1-gone/12) : 1
      const hit=t-a.hit<5
      a.hpBar.visible=!dead
      if(!dead) {
        a.hpBar.quaternion.copy(camera.quaternion)
        a.hpBar.position.set(x,p.id===id?3.65:2.95,z)
        const fraction=p.hp/C.maxHp
        a.hpFill.scale.set(1.81*fraction,.14,1)
        a.hpFill.position.x=.905*(fraction-1)
        a.hpFill.material.color.set(hit?0xffffff:suits[p.id])
      }
      group.position.set(x,dead?3*(size-1):.045,z)
      group.visible=size>0
      group.scale.setScalar(size*(hit?.66:.59))
      group.rotation.z=hit?.23:0
      const [dx,dz]=direction(age<6?a.angle:p.id===id?look:p.aim)
      const rot=Math.atan2(dx,dz)
      group.rotation.y=rot
      const phase=a.phase+blend*a.stride, gait=a.gait
      const swing=Math.sin(phase)*gait, forward=Math.cos(a.travel-rot), sideways=Math.sin(a.travel-rot)
      for(let j=0;j<2;j++) {
        const side=j===0?-1:1, foot=a.legs[j]
        foot.position.y=.84+Math.max(0,side*Math.cos(phase))*.22*gait
        foot.position.z=-side*.15*(1-gait)
        foot.rotation.x=-side*swing*forward*.86
        foot.rotation.z=side*swing*sideways*.47
      }
      a.torso.position.y=pivot.position.y=.04*Math.sin(time*5)*(1-gait)+.15*Math.abs(swing)
      a.torso.rotation.x=.115*forward*gait
      a.torso.rotation.y=-swing*.13
      a.torso.rotation.z=.075*swing-.09*sideways*gait
      pivot.rotation.y=p.guard?-.7:spinning?-2*pi*(waveAge/12):age<6?2.65-age*.5:-swing*.14
      weapon.rotation.z=p.guard?.28:spinning?1.28:age<6?1.1:.78
      weapon.scale.setScalar(spinning?1+.48*Math.sin(waveAge*pi/12):1)
      marker.visible=a.shadow.visible=!dead
      marker.position.set(x,.064,z)
      marker.scale.setScalar(p.id===id?1.22:1)
      a.shadow.position.set(x,.045,z)
      sweep.visible=age<7&&!spinning&&!dead
      if(sweep.visible) {
        sweep.material.opacity=.91-age*.125
        sweep.position.set(x,.74,z)
        sweep.rotation.set(-pi/2,rot-pi/2,0,'YXZ')
        sweep.scale.setScalar(C.reach*unit)
      }
      a.guard.visible=!dead && !!p.guard
      a.guard.position.set(x,1,z)
      a.guard.rotation.y=time*1.6
      a.guard.material.color.set(t-a.block<5?0xffffff:0x6650ff)
      shield.visible=!dead && !!(p.shield || p.guard)
      shield.material.color.set(p.guard?0x6981ff:0x9effff)
      shield.material.opacity=t-a.block<5?.72:.32
      shield.position.set(x,1,z)
      if(p===target && !dead && !p.shield && !s.players[id].dead && !s.players[id].guard) {
        lock.visible=true
        lock.position.set(x,.105,z)
        lock.scale.setScalar(1+.06*Math.sin(time*12))
      }
      if(p.id===id) {
        guide.visible=!dead && !spinning && !p.channel && !p.guard
        pointer.visible=!dead
        guide.position.set(x,.07,z)
        guide.rotation.set(-pi/2,rot-pi/2,0,'YXZ')
        guide.scale.setScalar(C.reach*unit)
        arc.material.opacity=p.cd?.38:.95
        sector.material.opacity=p.cd?.055:.17
        arc.material.color.set(target?0xfff687:0xffffff)
        arrow.material.color.copy(arc.material.color)
        pointer.position.set(x,2.77+Math.sin(5*time)*.095,z)
        pointer.rotation.z=pi
      }
    }
    if(bits.instanceColor) {
      for(let i=0;i<fx.length;i++) {
        const f=fx[i],age=t-f.start
        if(age>14) dummy.scale.setScalar(0)
        else {
          dummy.position.set(f.x+age*f.dx,.66+age*f.dy-.012*age*age,f.z+age*f.dz)
          dummy.rotation.set(age*.4,age*.7,0)
          dummy.scale.setScalar(1.6-age*.11)
        }
        dummy.updateMatrix()
        bits.setMatrixAt(i,dummy.matrix)
      }
      bits.instanceMatrix.needsUpdate=true
    } else bits.count=0
    if(bits.instanceColor) bits.count=fx.length
  }
  function render(s,blend,id,look,time,target) {
    if(s) draw(s,blend,id,look,time,target)
    else {
      hero.torso.position.y=.036*Math.sin(time*2.7)
      hero.pivot.rotation.x=.036*Math.cos(time*2.7)
      hero.weapon.rotation.z=.592+.028*Math.sin(time*2.7)
    }
    renderer.render(scene,camera)
    return renderer.info
  }
  function dispose() {
    const resources=new Set()
    scene.traverse(o=>{
      if(o.isMesh) {resources.add(o.geometry);resources.add(o.material)}
      if(o.isInstancedMesh) resources.add(o)
    })
    for(const r of resources) r.dispose()
    renderer.dispose()
  }
  resize(false)
  return {resize,start,end,remember,cursor,effects,render,dispose}
}
