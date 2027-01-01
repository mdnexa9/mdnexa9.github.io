import {aim,C,direction,SWING,SUPER,BOLT,GUARD} from './sim.js'

const movement=new Set(['ArrowUp','ArrowDown','ArrowLeft','ArrowRight','KeyW','KeyS','KeyA','KeyD'])
const specials={KeyZ:SUPER,KeyX:BOLT,KeyC:GUARD,MouseRight:SUPER}

// Assist only generates an aim angle for the local input. The simulation
// validates the actual contact against the same range and arc for everyone.
export function assistedAim(p,players,heading,pointer,bolt=false) {
  const [fx,fz]=direction(heading)
  const limit=bolt?Infinity:C.reach+450
  let target=null,best=Infinity
  for(const other of players) {
    if(other.id===p.id || other.dead || other.shield) continue
    const x=other.x-p.x,z=other.z-p.z,d=Math.hypot(x,z)
    if(!d || d>limit) continue
    const alignment=(fx*x+fz*z)/(d*Math.hypot(fx,fz))
    // A click on a helmet projects above the feet in the oblique camera.
    const over=pointer && Math.abs(pointer[0]-x)<940 &&
      pointer[1]-z>=-2100 && pointer[1]-z<=500
    if(pointer && !over && alignment<.8) continue
    const score=over ? -10000+Math.hypot(pointer[0]-x,pointer[1]-z+940)
      : d+(1-alignment)*(pointer ? 5200 : bolt ? 2400 : 650)+(d>C.reach && !bolt?2000:0)
    if(score<best) {best=score;target=other}
  }
  return target
}

export class Controls {
  keys=new Set()
  keySources=new Map()
  constructor() {this.reset(192)}
  reset(heading=this.heading) {
    this.keys.clear()
    this.keySources.clear()
    this.mouse=false
    this.heading=heading
    this.target=null
    this.held=this.tap=false
    this.special=0
  }
  key(code,down,source='keyboard') {
    // Physical codes are independent of Shift, Caps Lock and the current IME.
    if(code.length===1) code='Key'+code.toUpperCase()
    if(!movement.has(code) && code!=='Space' && !specials[code]) return false
    const held=this.keySources.get(code)
    if(!down) {
      held?.delete(source)
      if(!held?.size) {
        this.keySources.delete(code)
        this.keys.delete(code)
      }
    } else if(held) held.add(source)
    else {
      this.keySources.set(code,new Set([source]))
      this.keys.add(code)
      if(code.startsWith('Arrow') || code==='Space') this.mouse=false
      if(code==='Space') this.tap=true
      if(specials[code]) this.special=specials[code]
    }
    if(!this.mouse && (this.x || this.z)) this.heading=aim(this.x,this.z)
    return true
  }
  get x() {
    return (this.keys.has('KeyD')||this.keys.has('ArrowRight'))-
      (this.keys.has('KeyA')||this.keys.has('ArrowLeft'))
  }
  get z() {
    return (this.keys.has('KeyS')||this.keys.has('ArrowDown'))-
      (this.keys.has('KeyW')||this.keys.has('ArrowUp'))
  }
  point(x,y) {
    this.mouse=true
    this.mx=x
    this.my=y
  }
  button(button,down) {
    if(button===2) this.key('MouseRight',down)
    if(button===0) {
      this.held=down
      if(down) this.tap=true
    }
  }
  face(view,p,players=[],bolt=false) {
    const pointer=this.mouse && !this.keys.has('Space') ? view.cursor(this.mx,this.my,p) : null
    if(pointer && Math.hypot(...pointer)>180) this.heading=aim(...pointer)
    this.target=assistedAim(p,players,this.heading,pointer,bolt)
    return this.target ? aim(this.target.x-p.x,this.target.z-p.z) : this.heading
  }
  get specialAction() {
    if(this.keys.has('KeyC')) return GUARD
    if(this.special) return this.special
    // Set order gives priority to the most recently held wave.
    let held=0
    for(const key of this.keys) if(specials[key]) held=specials[key]
    return held
  }
  sample(view,p,players) {
    const cast=p.dead ? 0 : this.specialAction
    const attack=this.tap || this.held || this.keys.has('Space')
    const heading=this.face(view,p,players,cast===BOLT)
    // Buffer taps through brief hit stun or the end of a swing.
    this.special=this.special && cast && p.stun>1 ? cast : 0
    this.tap=this.tap && !cast && !p.dead && p.cd<=6 && (p.stun>1 || p.cd>1)
    return [this.x,this.z,heading,cast || (attack?SWING:0)]
  }
}
