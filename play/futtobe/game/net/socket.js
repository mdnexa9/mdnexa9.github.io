/* Futtobe room socket — the free room relay on Supabase Realtime.
 *
 * Drops in for WebSocket in lobby.js: same events (onopen / onmessage /
 * onclose), same send() / close() calls, same room protocol. The room is a
 * public Supabase Realtime channel named "futtobe:room:<CODE>":
 *   - Presence lists who is in the room (one track call on join, one with the
 *     player name; never per message).
 *   - The member with the lowest id runs RoomCore (room-core.js) and relays
 *     the protocol messages over Broadcast events "c2s" (client -> room) and
 *     "s2c" (room -> one client).
 *   - If that member leaves, the next lowest id takes over and sends a fresh
 *     room state (the lobby returns to the ready screen).
 * Free plan limits used: 256 KB per broadcast (signals are <= 16 KB),
 * 100 messages/s. No server to deploy and no account to pay for: the
 * Supabase project the arena already uses is the server.
 */
import { VERSION, ROOM_PING, ROOM_SIZES, CODE, ID } from './protocol.js'
import { RoomCore } from './room-core.js'

const DENIED = 'Room unavailable or signaling quota reached. Check your code or try later. Solo is still available.'
const randId = () => Array.from(crypto.getRandomValues(new Uint8Array(8)), b => b.toString(16).padStart(2, '0')).join('')

function loadScript(src) {
  return new Promise((resolve, reject) => {
    const s = document.createElement('script')
    s.src = src
    s.async = true
    s.onload = () => resolve()
    s.onerror = () => reject(new Error('script'))
    ;(document.head || document.documentElement).appendChild(s)
  })
}

export class RoomSocket {
  readyState = 0
  bufferedAmount = 0
  constructor(url) {
    const u = new URL(String(url), location.href)
    const parts = u.pathname.split('/').filter(Boolean)
    this.code = parts[parts.length - 1] || ''
    this.create = u.searchParams.has('create')
    const size = Number(u.searchParams.get('size') || 4)
    this.capacity = ROOM_SIZES.includes(size) ? size : 4
    this.id = randId()
    this.closed = false
    this.everOpen = false
    this.joined = false
    this.myName = null
    this.trackedName = null
    this.joinRaw = null
    this.leaderId = null
    this.core = null
    this.pending = new Map()
    this.tickTimer = null
    this.guard = null
    this.soloTimer = null
    this.sb = null
    this.channel = null
    this.onopen = this.onmessage = this.onclose = null
    if (!CODE.test(this.code)) {
      setTimeout(() => this._fail(DENIED), 0)
      return
    }
    this._open()
  }

  async _open() {
    try {
      if (!window.MDN_SOCIAL_CONFIG || !window.MDN_SOCIAL_CONFIG.url) await loadScript('/play/social/config.js?v=1')
      if (!window.supabase || typeof window.supabase.createClient !== 'function') await loadScript('/play/social/vendor/supabase.js?v=2.121.0')
      if (this.closed) return
      const c = window.MDN_SOCIAL_CONFIG || {}
      if (!c.url || !c.anonKey || !window.supabase || typeof window.supabase.createClient !== 'function') throw new Error('offline')
      this.sb = window.supabase.createClient(c.url, c.anonKey, {
        auth: { persistSession: false, autoRefreshToken: false, detectSessionInUrl: false, storageKey: 'mdn-rt-room' },
        realtime: { params: { eventsPerSecond: 60 } }
      })
      const ch = this.channel = this.sb.channel('futtobe:room:' + this.code, {
        config: { broadcast: { self: false, ack: false }, presence: { key: this.id } }
      })
      ch.on('broadcast', { event: 'c2s' }, msg => this._onC2S(msg && msg.payload))
      ch.on('broadcast', { event: 's2c' }, msg => this._onS2C(msg && msg.payload))
      ch.on('presence', { event: 'sync' }, () => this._onPresence())
      ch.subscribe(status => {
        if (this.closed) return
        if (status === 'SUBSCRIBED') {
          try { Promise.resolve(this.channel.track({ id: this.id, name: null })).catch(() => {}) } catch (e) {}
        } else if (status === 'CHANNEL_ERROR' || status === 'TIMED_OUT' || status === 'CLOSED') {
          this._fail(DENIED)
        }
      })
      this.guard = setTimeout(() => { if (!this.everOpen) this._fail('Signaling timed out. Try again later.') }, 12000)
    } catch (e) {
      this._fail('Could not open signaling. Try a secure browser or play solo.')
    }
  }

  /* ---------- WebSocket surface used by lobby.js ---------- */
  send(raw) {
    if (this.closed || this.readyState !== 1) return
    if (typeof raw !== 'string') { try { raw = String(raw) } catch (e) { return } }
    if (raw === ROOM_PING) return
    let msg = null
    try { msg = JSON.parse(raw) } catch (e) {}
    if (Array.isArray(msg) && msg[0] === VERSION && msg[1] === 'join' && msg.length === 3 && typeof msg[2] === 'string') {
      this.joinRaw = raw
      this.myName = msg[2]
      if (this.trackedName !== this.myName) { this.trackedName = this.myName; this._trackName() }
    }
    if (this.core) { this.core.message(this.id, raw); return }
    this._broadcast('c2s', { from: this.id, data: raw })
  }
  close() {
    if (this.closed) return
    this.closed = true
    this.readyState = 3
    this._cleanup()
    this.onopen = this.onmessage = this.onclose = null
  }

  /* ---------- transport ---------- */
  _broadcast(event, payload) {
    if (!this.channel) return
    try { Promise.resolve(this.channel.send({ type: 'broadcast', event, payload })).catch(() => {}) } catch (e) {}
  }
  _deliver(data) {
    if (this.closed) return
    try { if (typeof this.onmessage === 'function') this.onmessage({ data }) } catch (e) { try { console.error(e) } catch (e2) {} }
  }
  _trackName() {
    if (!this.channel) return
    const state = { id: this.id, name: this.myName, l: !!this.core }
    try { Promise.resolve(this.channel.track(state)).catch(() => {}) } catch (e) {}
  }
  _trackLeader() {
    if (!this.channel) return
    try { Promise.resolve(this.channel.track({ id: this.id, name: this.myName, l: true })).catch(() => {}) } catch (e) {}
  }
  _cleanup() {
    clearTimeout(this.guard); clearTimeout(this.soloTimer); clearInterval(this.tickTimer)
    this.guard = this.soloTimer = this.tickTimer = null
    this.core = null
    this.pending = new Map()
    try { if (this.channel) this.channel.untrack().catch(() => {}) } catch (e) {}
    try { if (this.sb && this.channel) this.sb.removeChannel(this.channel) } catch (e) {}
    try { if (this.sb && this.sb.realtime && this.sb.realtime.disconnect) this.sb.realtime.disconnect() } catch (e) {}
    this.channel = null; this.sb = null
  }
  _fail() {
    if (this.closed) return
    this.closed = true
    this.readyState = 3
    this._cleanup()
    const cb = this.onclose
    this.onopen = this.onmessage = this.onclose = null
    try { if (typeof cb === 'function') cb({ code: 1006, reason: '' }) } catch (e) {}
  }
  _serverClose(reason) {
    if (this.closed) return
    this.closed = true
    this.readyState = 3
    this._cleanup()
    const cb = this.onclose
    this.onopen = this.onmessage = this.onclose = null
    try { if (typeof cb === 'function') cb({ code: 1000, reason: String(reason || '') }) } catch (e) {}
  }
  _openSocket() {
    if (this.everOpen || this.closed) return
    this.everOpen = true
    clearTimeout(this.guard)
    this.readyState = 1
    try { if (typeof this.onopen === 'function') this.onopen({}) } catch (e) { try { console.error(e) } catch (e2) {} }
  }

  /* ---------- coordinator (leader) ---------- */
  _becomeLeader(members) {
    this.leaderId = this.id
    this.pending = new Map()
    this.core = new RoomCore({
      send: (id, args) => this._sendTo(id, args),
      close: (id, err, reason) => this._closePeer(id, err, reason)
    })
    const takeover = members.size > 1 || !this.create || this.joined
    let rejected = null
    for (const [id, m] of members) {
      const me = id === this.id
      const res = this.core.add(id, {
        create: me && this.create && !this.joined && members.size === 1,
        size: this.capacity,
        name: takeover && m && m.name ? m.name : null,
        takeover
      })
      if (!res.ok && me) rejected = res.reason
    }
    if (rejected && !this.joined) { this._fail(rejected); return }
    this._trackLeader()
    if (this.joinRaw && this.core.sockets.get(this.id) && !this.core.sockets.get(this.id).name) {
      this.core.message(this.id, this.joinRaw)
    } else if (takeover) {
      this.core.publish(true)
    }
    clearInterval(this.tickTimer)
    this.tickTimer = setInterval(() => { if (this.core && !this.closed) this.core.tick() }, 500)
  }
  _syncLeader(members) {
    for (const [id] of members) {
      if (this.core.sockets.has(id)) continue
      const res = this.core.add(id, { create: false, size: this.capacity })
      if (res.ok) this._flushPending(id)
    }
    for (const id of [...this.core.sockets.keys()]) if (!members.has(id)) this.core.leave(id)
  }
  _demote() {
    clearInterval(this.tickTimer)
    this.tickTimer = null
    this.core = null
    this.pending = new Map()
  }
  _flushPending(id) {
    const arr = this.pending.get(id)
    if (!arr) return
    this.pending.delete(id)
    for (const raw of arr) if (this.core) this.core.message(id, raw)
  }
  _sendTo(id, args) {
    if (this.closed) return
    const data = JSON.stringify([VERSION, ...args])
    if (id === this.id) { this._deliver(data); return }
    this._broadcast('s2c', { to: id, data })
  }
  _closePeer(id, errorText, reason) {
    if (this.closed) return
    if (id === this.id) {
      if (errorText) this._deliver(JSON.stringify([VERSION, 'error', errorText]))
      if (!this.closed) this._serverClose(reason)
      return
    }
    this._broadcast('s2c', { to: id, data: errorText ? JSON.stringify([VERSION, 'error', errorText]) : null, close: reason })
  }

  /* ---------- incoming ---------- */
  _onC2S(payload) {
    if (this.closed || !payload || typeof payload.data !== 'string' || typeof payload.from !== 'string' || !ID.test(payload.from)) return
    if (!this.core) return
    if (!this.core.sockets.has(payload.from)) {
      const arr = this.pending.get(payload.from) || []
      if (arr.length < 8) arr.push(payload.data)
      this.pending.set(payload.from, arr)
      return
    }
    this.core.message(payload.from, payload.data)
  }
  _onS2C(payload) {
    if (this.closed || !payload || payload.to !== this.id) return
    if (typeof payload.data === 'string') {
      try {
        const m = JSON.parse(payload.data)
        if (Array.isArray(m) && m[0] === VERSION && m[1] === 'room') {
          this.joined = true
          if (ROOM_SIZES.includes(m[3])) this.capacity = m[3]
          if (Array.isArray(m[2]) && !m[2].some(x => x && x.id === this.id) && this.joinRaw) {
            if (this.core) this.core.message(this.id, this.joinRaw)
            else this._broadcast('c2s', { from: this.id, data: this.joinRaw })
          }
        }
      } catch (e) {}
      this._deliver(payload.data)
    }
    if (payload.close) this._serverClose(payload.close)
  }
  _members() {
    const map = new Map()
    try {
      const state = (this.channel && this.channel.presenceState && this.channel.presenceState()) || {}
      for (const key in state) {
        const list = state[key] || []
        for (const p of list) {
          if (p && typeof p.id === 'string' && ID.test(p.id)) {
            const name = typeof p.name === 'string' && p.name ? p.name : null
            map.set(p.id, { name, leader: p.l === true })
          }
        }
      }
    } catch (e) {}
    const own = map.get(this.id)
    if (own) { if (!own.name && this.myName) own.name = this.myName; if (this.core) own.leader = true }
    else map.set(this.id, { name: this.myName, leader: !!this.core })
    return map
  }
  _onPresence() {
    if (this.closed) return
    const members = this._members()
    this._openSocket()
    if (this.core) { this._syncLeader(members); return }
    let leadId = null
    for (const [id, m] of members) if (m.leader && id !== this.id) { leadId = id; break }
    if (!leadId) {
      if (!this.create && !this.joined) {
        if (!this.soloTimer) this.soloTimer = setTimeout(() => {
          if (!this.closed && !this.core && !this.joined) this._fail(DENIED)
        }, 1500)
        return
      }
      const minId = [...members.keys()].sort()[0]
      if (minId === this.id) this._becomeLeader(members)
      return
    }
    this.leaderId = leadId
    if (this.soloTimer) { clearTimeout(this.soloTimer); this.soloTimer = null }
  }
}
