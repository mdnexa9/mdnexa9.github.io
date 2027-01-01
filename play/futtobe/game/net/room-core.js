/* Futtobe room coordinator.
 *
 * Port of the original Cloudflare Durable Object room relay (MIT, (c) 2026
 * Tingwei) to plain browser JavaScript. One member of each room (the client
 * with the lowest id) runs this state machine; every message travels over the
 * free Supabase Realtime broadcast channel (see socket.js). The wire protocol
 * is unchanged, so the game code in lobby.js / mesh.js / lockstep.js is the
 * same as in the original project.
 */
import { C } from '../game/sim.js'
import { VERSION, INPUT_DELAY, ID, NAME, HASH, MAX_SIGNAL, ROOM_SIZES, LONE_WAIT_MS, validSignal, fits, integer } from './protocol.js'

const JOIN_TIMEOUT = 10000
const DENIED = 'Room unavailable or signaling quota reached. Check your code or try later. Solo is still available.'
const randomID = () => Array.from(crypto.getRandomValues(new Uint8Array(8)), b => b.toString(16).padStart(2, '0')).join('')

export class RoomCore {
  sockets = new Map()
  /* hooks.send(id, [type, d, arg, initial])  -> deliver a server message
     hooks.close(id, errorText|null, reason)  -> close one client link        */
  constructor(hooks) {
    this.send = hooks.send
    this.close = hooks.close
  }
  list(except) {
    return [...this.sockets.values()].filter(a => a.id !== except && !a.sent).sort((p, q) => p.id < q.id ? -1 : 1)
  }
  players(except) { return this.list(except).filter(a => a.name) }
  emit(a, ...args) { this.send(a.id, args) }

  add(id, opts = {}) {
    this.tick()
    const now = Date.now()
    const open = [...this.sockets.values()].filter(a => !a.sent)
    const create = !!opts.create
    if (create && open.length) return { ok: false, reason: DENIED }
    const capacity = create ? Number(opts.size) : (open[0]?.capacity ?? (ROOM_SIZES.includes(Number(opts.size)) ? Number(opts.size) : 4))
    if (!ROOM_SIZES.includes(capacity) || open.length >= capacity || open.some(a => a.match))
      return { ok: false, reason: DENIED }
    const takeover = !!opts.takeover
    const a = {
      id, epoch: takeover ? randomID() : (open[0]?.epoch ?? randomID()), capacity, since: now, readyBy: 0,
      name: takeover ? (typeof opts.name === 'string' && NAME.test(opts.name) ? opts.name : null) : null,
      ready: false, window: now, count: 0, total: 0
    }
    this.sockets.set(id, a)
    this.emit(a, 'welcome', a.id)
    return { ok: true }
  }

  expireRoom(now) {
    const sockets = this.list()
    if (!sockets.some(a => a.readyBy && now >= a.readyBy)) return false
    for (const a of sockets) {
      a.sent = true
      this.emit(a, 'ready-timeout')
      this.close(a.id, null, 'Ready deadline expired')
      this.sockets.delete(a.id)
    }
    return true
  }
  tick() {
    const now = Date.now()
    if (this.expireRoom(now)) return
    for (const a of [...this.sockets.values()]) {
      if (!a.name && !a.sent && now - a.since >= JOIN_TIMEOUT) this.drop(a.id, 'Join timed out.')
    }
  }
  drop(id, reason) {
    if (!this.sockets.has(id)) return
    this.close(id, reason, 'Room closed')
    this.leave(id)
  }
  leave(id) {
    const a = this.sockets.get(id)
    if (!a || a.sent) return
    a.sent = true
    const named = !!a.name
    const remaining = this.players(id)
    this.sockets.delete(id)
    if (!named) return
    if (remaining.length && remaining.every(p => p.finished)) return this.finishRound(remaining)
    if (a.active && remaining.length >= 2) {
      for (const p of remaining) p.matchPlayers = remaining.length
      return this.freezeRound(remaining)
    }
    this.publish(true, id)
  }

  publish(reset = false, except) {
    const users = this.players(except)
    const epoch = reset && users.some(p => p.match) ? randomID() : null
    if (reset) for (const a of users) {
      if (epoch) a.epoch = epoch
      a.ready = false
      a.match = null
      a.confirm = null
      a.matchPlayers = 0
      a.countdown = false
      a.launch = false
      a.go = false
      a.live = false
      a.active = false
      a.revision = null
      a.frozen = null
      a.resumeHash = null
      a.finished = false
    }
    const waiting = users.find(p => p.readyBy) ?? (users.length === 1 ? users[0] : null)
    let remaining = 0
    if (waiting) {
      const now = Date.now()
      waiting.readyBy = users.some(p => p !== waiting && p.ready) ? 0 : (waiting.readyBy || now + LONE_WAIT_MS)
      if (waiting.readyBy) remaining = Math.max(0, waiting.readyBy - now)
    }
    const list = users.map(a => ({ id: a.id, name: a.name, ready: a.ready }))
    for (const a of users) this.emit(a, 'room', list, a.capacity, a.epoch, remaining)
    if (users.length < 2 || !users.every(p => p.ready)) return
    const proposal = {
      id: randomID(), delay: INPUT_DELAY, roster: list.map(m => [m.id, m.name]),
      seed: crypto.getRandomValues(new Uint32Array(1))[0] || 1
    }
    for (const a of users) {
      a.match = proposal.id
      a.matchPlayers = users.length
      this.emit(a, 'proposal', proposal)
    }
  }
  freezeRound(users) {
    const revision = randomID(), roster = users.map(p => p.id)
    for (const a of users) {
      a.revision = revision
      a.frozen = null
      a.resumeHash = null
      a.finished = false
      this.emit(a, 'freeze', revision, roster)
    }
  }
  finishRound(users) {
    for (const a of users) {
      if (a.sent) continue
      a.sent = true
      this.emit(a, 'finished', a.match)
      this.close(a.id, null, 'Match finished')
      this.sockets.delete(a.id)
    }
  }

  message(id, raw) {
    const a = this.sockets.get(id)
    if (!a || a.sent) return
    const now = Date.now()
    if (!a.name && now - a.since >= JOIN_TIMEOUT) return this.tick()
    if (now - a.window >= 1000) { a.window = now; a.count = 0 }
    if (++a.count > 64 || !fits(raw, MAX_SIGNAL)) return this.drop(id, 'Signaling limit reached.')
    let msg
    try { msg = JSON.parse(raw) } catch { return this.drop(id, 'Malformed message.') }
    if (!Array.isArray(msg) || msg[0] !== VERSION) return this.drop(id, 'Incompatible client.')
    const [, type, d, arg, initial] = msg
    if (type === 'leave' && msg.length === 2) { this.leave(id); return }
    if (++a.total > 400) return this.drop(id, 'Signaling limit reached.')
    if (!a.name) {
      if (this.expireRoom(now)) return
      if (type !== 'join' || msg.length !== 3 || typeof d !== 'string' || !NAME.test(d) ||
        [...this.sockets.values()].some(p => p.id !== id && !p.sent && p.match)) return this.drop(id, 'Invalid join request.')
      a.name = d
      const other = [...this.sockets.values()].find(p => p.id !== id && !p.sent && p.name)
      a.epoch = other?.epoch ?? a.epoch
      this.publish(true)
      return
    }
    if (type === 'signal' && msg.length === 5 && typeof d === 'string' && ID.test(d) && d !== a.id && validSignal(arg)) {
      if (initial !== a.epoch || a.go) return
      const peer = [...this.sockets.values()].find(p => p.id === d && p.name && !p.sent)
      if (arg.type && arg.type !== (a.id < d ? 'offer' : 'answer')) return this.drop(id, 'Invalid destination.')
      if (peer?.epoch === a.epoch) this.send(peer.id, ['signal', a.id, arg, a.epoch])
      return
    }
    if (type === 'ready' && msg.length === 3 && typeof d === 'boolean') {
      if (this.expireRoom(now)) return
      if (a.match) return
      a.ready = d
      this.publish()
      return
    }
    if (type === 'confirm' && msg.length === 5 && typeof d === 'string' && ID.test(d) &&
      typeof arg === 'string' && HASH.test(arg) && typeof initial === 'string' && HASH.test(initial)) {
      if (d !== a.match) return
      a.confirm = arg + initial
      const users = this.players()
      if (users.some(p => p.match !== d || (p.confirm && p.confirm !== a.confirm))) {
        for (const p of users) this.drop(p.id, 'Inconsistent match parameters.')
        return
      }
      if (users.length !== a.matchPlayers || !users.every(p => p.confirm) || users.some(p => p.countdown)) return
      for (const p of users) {
        p.countdown = true
        this.emit(p, 'starting', d)
      }
      return
    }
    if (type === 'launch' && msg.length === 3 && typeof d === 'string' && ID.test(d)) {
      if (d !== a.match || !a.countdown || a.go) return
      a.launch = true
      const users = this.players()
      if (users.length !== a.matchPlayers || !users.every(p => p.match === d && p.launch)) return
      for (const p of users) {
        p.go = true
        this.emit(p, 'go', d)
      }
      return
    }
    if (type === 'abort' && msg.length === 3 && typeof d === 'string' && ID.test(d)) {
      if (d === a.match) this.publish(true)
      return
    }
    if (type === 'live' && msg.length === 3 && typeof d === 'string' && ID.test(d)) {
      if (d !== a.match || !a.go || a.active) return
      a.live = true
      const users = this.players()
      if (users.length !== a.matchPlayers || !users.every(p => p.match === d && p.live)) return
      for (const p of users) {
        p.active = true
        this.emit(p, 'live', d)
      }
      return
    }
    if (type === 'frozen' && msg.length === 4 && typeof d === 'string' && ID.test(d) && integer(arg, 0, C.ticks)) {
      if (!a.active || d !== a.revision || a.frozen !== null) return
      a.frozen = arg
      const users = this.players()
      if (users.length !== a.matchPlayers || !users.every(p => p.revision === d && p.frozen !== null)) return
      const tick = Math.min(...users.map(p => p.frozen))
      for (const p of users) this.emit(p, 'rewind', d, tick)
      return
    }
    if (type === 'resynced' && msg.length === 4 && typeof d === 'string' && ID.test(d) &&
      typeof arg === 'string' && HASH.test(arg)) {
      if (!a.active || d !== a.revision || a.frozen === null || a.resumeHash) return
      a.resumeHash = arg
      const users = this.players()
      if (users.length !== a.matchPlayers || !users.every(p => p.revision === d && p.resumeHash)) return
      if (users.some(p => p.resumeHash !== arg)) { this.publish(true); return }
      for (const p of users) {
        p.revision = null
        this.emit(p, 'resume', d)
      }
      return
    }
    if (type === 'finished' && msg.length === 3 && typeof d === 'string' && ID.test(d)) {
      if (d !== a.match || !a.active || a.revision) return
      a.finished = true
      const users = this.players()
      if (users.length === a.matchPlayers && users.every(p => p.finished)) return this.finishRound(users)
      return
    }
    this.drop(id, 'Invalid signaling message.')
  }
}
