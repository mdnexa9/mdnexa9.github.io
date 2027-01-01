import * as T from '../vendor/three.module.min.js'

export const suits=[
  0xffb31e,0xff5263,0x8564ff,0x17dbaa,0x38baff,0xff68c6,0xb4ed38,0xff782b,
  0x466aff,0xf9f6ed,0x08a477,0xe44084,0xf4eb42,0x36ecff,0xb47b51,0xc989ff
]
const dark=0x192646, trim=0x394770, white=0xfff9de, light=0x65ffff
const TAU=2*Math.PI
const cube=new T.BoxGeometry(), gem=new T.OctahedronGeometry(), rock=new T.DodecahedronGeometry()
const hex=new T.CylinderGeometry(1,1,1,8)
const temp=new T.Object3D(), vector=new T.Vector3(), tint=new T.Color()
const rounded=new Map()

function bevel(w,h,d,r) {
  const key=[w,h,d,r].join()
  if(rounded.has(key)) return rounded.get(key)
  const box=new T.BoxGeometry(w,h,d,4,4,4), pos=box.attributes.position
  const center=new T.Vector3(), size=new T.Vector3(w/2-r,h/2-r,d/2-r)
  const min=size.clone().negate()
  for(let i=0;i<pos.count;i++){
    vector.fromBufferAttribute(pos,i)
    center.copy(vector).clamp(min,size)
    vector.sub(center).normalize().multiplyScalar(r).add(center)
    pos.setXYZ(i,vector.x,vector.y,vector.z)
  }
  rounded.set(key,box)
  return box
}

// Bake rigid parts into one triangle buffer per independently moving piece.
class Model {
  positions=[]
  colors=[]
  add(shape,color,x,y,z,w=1,h=1,d=1,rz=0,ry=0,rx=0) {
    temp.position.set(x,y,z)
    temp.rotation.set(rx,ry,rz,'YXZ')
    temp.scale.set(w,h,d)
    temp.updateMatrix()
    tint.set(color)
    const pos=shape.attributes.position, idx=shape.index
    for(let i=0;i<(idx?.count ?? pos.count);i++) {
      vector.fromBufferAttribute(pos,idx?idx.getX(i):i).applyMatrix4(temp.matrix)
      this.positions.push(vector.x,vector.y,vector.z)
      this.colors.push(tint.r,tint.g,tint.b)
    }
  }
  box(c,x,y,z,w,h,d,r=0,rz=0,ry=0,rx=0) {
    if(r) this.add(bevel(w,h,d,r),c,x,y,z,1,1,1,rz,ry,rx)
    else this.add(cube,c,x,y,z,w,h,d,rz,ry,rx)
  }
  mesh(material) {
    const g=new T.BufferGeometry()
    g.setAttribute('position',new T.Float32BufferAttribute(this.positions,3))
    g.setAttribute('color',new T.Float32BufferAttribute(this.colors,3))
    g.computeVertexNormals()
    return new T.Mesh(g,material)
  }
}

export function pilot(i,material) {
  const paint=suits[i], body=new Model(), hammer=new Model()
  const group=new T.Group(),legs=[]
  for(const side of [-1,1]) {
    const boot=new Model(),hip=.84
    boot.box(dark,0,.52-hip,0,.45,.74,.52,.1,side*.15)
    boot.box(dark,0,.16-hip,.1,.71,.29,.99,.09,0,side*.13)
    boot.box(paint,0,.34-hip,.1,.66,.4,.91,.1,0,side*.13)
    boot.box(white,0,.43-hip,.5,.39,.13,.17,.04,0,side*.13)
    const leg=boot.mesh(material)
    leg.name='pilot-'+i+(side===1?'-right':'-left')
    leg.position.set(.39*side,hip,-.15*side)
    legs.push(leg)
    group.add(leg)
  }
  body.box(dark,0,1,0,1.18,1.04,.93,.21)
  body.box(paint,0,1.21,0,1.34,.72,1,.23)
  body.box(trim,0,.84,0,1.24,.23,1,.08)
  body.box(white,0,.85,.51,.36,.23,.06,.03)
  body.box(dark,0,.85,.55,.2,.12,.035)
  body.box(0xff3c32,0,1.59,0,1.58,.39,1.29,.17,-.06)
  body.box(0xe32438,.64,1.57,-.53,.54,.51,.43,.15)
  // Double scarf tails with folds.
  body.box(0xff352b,1.23,1.69,-.74,1.18,.46,.15,0,.24,-.14)
  body.box(0xe42135,2,1.83,-.65,.66,.45,.16,0,-.1,-.16)
  body.box(0xff4634,2.53,1.87,-.59,.69,.4,.15,0,.28,-.04)
  body.box(0xe3263b,1.49,1.34,-.87,1.48,.29,.13,0,-.15,-.1)
  // Helmet, raised centre racing stripe, inset visor and cyan optics.
  body.box(paint,0,2.5,0,2.13,1.76,1.78,.49)
  body.box(white,0,2.52,0,.33,1.78,1.83,.155)
  body.box(dark,0,2.41,.558,2.02,1.28,.89,.43)
  body.box(trim,0,2.39,.69,1.91,1.14,.74,.355)
  body.box(0x101b38,0,2.39,.746,1.83,1.07,.76,.35)
  for(const side of [-1,1]) {
    body.box(light,side*.396,2.41,1.128,.161,.445,.09,.043,-side*.1)
    body.add(hex,dark,side*1.043,2.39,0,.464,.26,.464,Math.PI/2)
    body.add(hex,paint,side*1.18,2.39,0,.351,.12,.351,Math.PI/2)
    body.add(hex,white,side*1.25,2.39,0,.18,.048,.18,Math.PI/2)
  }
  body.box(0x354266,-.38,2.77,1.083,.45,.064,.043,.015,.07)
  body.add(hex,dark,0,3.416,-.21,.16,.13,.16)
  body.box(trim,0,3.605,-.21,.073,.36,.073)
  body.add(rock,light,0,3.83,-.21,.18,.18,.18)
  body.box(paint,.88,1.17,.05,.52,.56,.71,.17,.5)
  body.box(dark,1.12,.89,.34,.64,.64,.74,.18,-.18)
  body.box(trim,1.17,.91,.52,.56,.32,.49,.13)
  body.box(dark,-.84,1.17,.15,.49,.47,.63,.16,-.37)
  body.box(paint,-.94,1.13,.43,.57,.48,.55,.17,-.25)
  hammer.box(dark,0,1.09,0,.255,3.36,.255,.06)
  for(let i=0;i<5;i++) hammer.box(trim,0,.46+i*.211,0,.27,.114,.27,0,-.14)
  hammer.box(paint,0,-.6,0,.395,.2,.395,.055)
  hammer.box(dark,0,0,0,.65,.61,.7,.18)
  hammer.box(trim,.08,.05,.28,.44,.34,.25,.1)
  hammer.box(paint,0,1.77,0,.52,.45,.53,.08)
  hammer.box(dark,0,2.52,0,2.66,1.48,1.28,.22)
  hammer.box(trim,0,2.52,0,1.35,1.54,1.34,.17)
  for(const side of [-1,1]) {
    hammer.box(paint,side*1.08,2.52,0,.39,1.6,1.46,.105)
    hammer.box(dark,side*1.38,2.52,0,.34,1.49,1.36,.085)
    hammer.box(light,side*1.245,2.52,0,.138,1.62,1.48,.059)
    hammer.box(trim,side*1.56,2.52,0,.12,1.16,1.03,.05)
  }
  hammer.box(dark,0,2.52,.691,.894,.894,.1,.049,Math.PI/4)
  hammer.box(paint,0,2.52,.758,.597,.597,.04,0,Math.PI/4)
  hammer.box(white,0,2.52,.782,.319,.319,.035,0,Math.PI/4)
  const torso=body.mesh(material), weapon=hammer.mesh(material), pivot=new T.Group()
  weapon.position.set(-1.09,1.07,.78)
  pivot.add(weapon)
  group.add(torso,pivot)
  return {group,torso,weapon,pivot,legs}
}

function seeded(seed) {
  return () => ((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296)
}
export function island(material,kind) {
  const m=new Model(), rand=seeded(421), arena=kind==='arena'
  const n=arena?64:24
  const layer=(c,y,top,bottom,h) => m.add(new T.CylinderGeometry(top,bottom,h,n),c,0,y,0)
  layer(0x434c7a,-.315,1,.77,.44)
  layer(0x31406c,-.675,.79,.33,.47)
  layer(0x344567,-.17,1.01,1,.11)
  layer(0xffbd46,-.107,1.018,1.012,.045)
  layer(0x239877,-.059,1.019,1.014,.053)
  layer(arena?0x4dd19a:0x98df44,-.021,1,1.024,.042)
  for(let i=0;i<n;i++) {
    const a=i/n*TAU, x=Math.sin(a), z=Math.cos(a)
    m.add(rock,[0x52628c,0x384a74,0x657199,0x485681][i%4],x*.817,arena?-.51:-.36,z*.817,
      arena?.126:.2,.14+rand()*.36,.187,rand()*.45,a)
    m.add(rock,0x485680,x*.5,-.621,z*.5,.19,.27+rand()*.35,.2,rand(),a)
    if(arena) {
      m.box(i%4===0?0xfffecc:0xffb02a,.975*x,.001,.975*z,.083,.002,.029,0,0,a)
      if(i%2===0) m.box(0xc9ffe1,.89*x,.001,.89*z,.03,.002,.005,0,0,a)
    } else {
      m.add(rock,i%2?0x62c13d:0x73d634,x*.947,-.042,z*.947,.143,.064,.09,rand()*.3,a)
    }
  }
  if(arena) {
    for(const r of [.16,.175,.905,.936]) m.add(new T.RingGeometry(r,r+.005,96),0xb8f8b4,0,.0012,0,1,1,1,0,0,-Math.PI/2)
    for(let i=0;i<8;i++) {
      const a=i*TAU/8
      m.box(0x73e5a7,.54*Math.sin(a),.0005,.54*Math.cos(a),.003,.001,.68,0,0,a)
    }
    m.box(0xc9fbb7,0,.001,0,.145,.002,.145,0,0,Math.PI/4)
    m.box(0x48cf97,0,.002,0,.087,.002,.087,0,0,Math.PI/4)
  }
  for(let i=0;i<(arena?190:110);i++) {
    const a=rand()*TAU,r=Math.sqrt(rand())*.954
    const x=r*Math.sin(a),z=r*Math.cos(a)
    if(arena || r<.59) {
      m.box(arena?(i%2?0x5fdba2:0x48c991):(i%2?0xb4ec58:0x80d035),x,.0008,z,.012+rand()*.035,.001,.012,0,0,a)
    } else {
      const h=.035+rand()*.073
      m.add(gem,i%3?0x61bf31:0xc1f646,x,.006,z,.02,h,.02,rand()-.5,a)
      if(i%9===0) m.add(rock,0xfffaaf,x,.065,z,.036,.029,.036)
      if(i%11===0) m.add(rock,0x8e9f96,x,.015,z,.12,.081,.113,0,a)
    }
  }
  if(kind==='pine') {
    for(let i=0;i<5;i++) {
      const x=(i-2)*.31, h=1.02-Math.abs(x)*.73
      m.box(0x674365,x,.19,0,.09,.37,.08)
      for(let j=0;j<3;j++) m.add(new T.ConeGeometry(.34-j*.066,.77,7),
        [0x168c70,0x24ad70,0x60cc61][j],x,h*(.48+.29*j),0,1,h,1)
    }
  }
  return m.mesh(material)
}

export function cloud(material) {
  const m=new Model(),rand=seeded(11)
  for(let i=0;i<19;i++) {
    const x=rand()*6-3, h=.35+rand()*(1.75-Math.abs(x)*.55)
    m.add(rock,0xffffff,x,h*.31,rand(),.93,h,.91,.15,rand())
  }
  return m.mesh(material)
}
