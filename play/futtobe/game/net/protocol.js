export const VERSION=10
export const LONE_WAIT_MS=60000
export const ROOM_PING='room:ping', ROOM_PONG='room:pong'
export const ROOM_SIZES=Object.freeze([2,4,6,8])
export const MAX_ONLINE=ROOM_SIZES.at(-1)
export const INPUT_DELAY=3
export const CODE=/^[A-HJ-NP-Z2-9]{16}$/
export const ID=/^[a-f0-9]{16}$/
export const NAME=/^[a-zA-Z0-9 _-]{1,12}$/
export const HASH=/^[0-9a-f]{8}$/
export const MAX_SIGNAL=16384
export function integer(x,min,max){return Number.isInteger(x)&&x>=min&&x<=max}
export function fits(raw,limit) {
  return typeof raw==='string' && raw.length<=limit && new TextEncoder().encode(raw).length<=limit
}
export function validSignal(d) {
  if(!d || typeof d!=='object' || Array.isArray(d)) return false
  if(d.type==='offer'||d.type==='answer')
    return Object.keys(d).length===2 && typeof d.sdp==='string' && d.sdp.startsWith('v=0') && d.sdp.length<=12000
  return Object.keys(d).every(k=>['candidate','sdpMid','sdpMLineIndex','usernameFragment'].includes(k))
    && typeof d.candidate==='string' && d.candidate.startsWith('candidate:') && d.candidate.length<1024
    && integer(d.sdpMLineIndex,0,8) && typeof d.sdpMid==='string' && d.sdpMid.length<16
    && (d.usernameFragment==null || (typeof d.usernameFragment==='string' && d.usernameFragment.length<=256))
}
