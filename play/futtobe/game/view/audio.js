// Short, non-musical Web Audio effects. All voices end and disconnect.
let context
export function unlock() {
  if(!window.AudioContext) return
  context ??= new AudioContext()
  if(context.state==='suspended') context.resume()
}
export function closeSound(){ context?.close() }
const voices={
  click:[380,670,.055,'sine'], super:[255,32,.48,'triangle'], swing:[260,50,.13,'triangle'],
  bolt:[1100,70,.26,'sawtooth'], block:[670,1040,.12,'sine'],
  hit:[145,31,.19,'sawtooth'], fall:[440,65,.47,'triangle'], score:[320,1250,.35,'square']
}
export function effect(type,volume=1) {
  if(!context || !voices[type]) return
  if(type==='super' || type==='bolt') volume*=.55
  const [start,end,duration,wave]=voices[type], t=context.currentTime
  const source=context.createOscillator(),gain=context.createGain()
  source.type=wave
  source.frequency.setValueAtTime(start,t)
  source.frequency.exponentialRampToValueAtTime(end,t+duration)
  gain.gain.setValueAtTime(.001,t)
  gain.gain.linearRampToValueAtTime(volume*(wave==='sine'?.135:.065),t+.008)
  gain.gain.exponentialRampToValueAtTime(.0001,t+duration)
  source.connect(gain).connect(context.destination)
  source.onended=()=>{source.disconnect();gain.disconnect()}
  source.start()
  source.stop(t+duration)
}
