import{g as f,a as S}from"./dungeon-stats.9eSBck2Q.js";import{c as y}from"./utils-state.DbsNhppa.js";import{m as r}from"./index.module.foBmDhwm.js";import"./preact.module.g_4W7WOn.js";import{d as l,h as u}from"./hooks.module.D5u9QIvO.js";import{C as w}from"./cards.qBXK5apo.js";import{S as x}from"./slay-map.L3qoqhzg.js";function I(){const[t,d]=l(),[a,c]=l();if(u(()=>{const n=new URLSearchParams(window.location.search);c(n.get("id"))},[]),u(()=>{if(!a){d(null);return}f(a).then(n=>{d(n),console.log(n)})},[a]),!a)return r`<p>Add ?id=1234 (and use a real ID) to the URL to see a specific run.</p>`;if(t===void 0)return r`<h1>Loading statistics for run no. ${a}...</h1>`;if(!t)return r`<h1>Run no. ${a} not found</h1>`;const e=t.gameState,p=new Intl.DateTimeFormat("en",{dateStyle:"long",hour12:!1}).format(new Date(e.createdAt)),s=e.endedAt-e.createdAt,i=Math.floor(s/(1e3*60*60)),h=Math.floor(s%(1e3*60*60)/(1e3*60)),m=Math.floor(s/1e3%60),$=`${i>0?`${i}h `:""}${h}m ${m}s`,o=e.dungeon.graph?S(e.dungeon):null;return console.log("extraStats",o),r`
		<header class="Header">
			<h1>Slay the Web run no. ${t.id}</h1>
		</header>

		<div class="Box Box--text">
			<p>
				<em>${t.player}</em> made it to floor ${e.dungeon.y} and
				<strong> ${e.won?"won":"lost"}</strong>.
			</p>
			<p>The run took ${$} on ${p}.</p>
			<p>
				Player made ${t.gamePast.length} moves over ${t.gameState.turn} turns,<br />
				and ended with ${e.player.currentHealth}/${e.player.maxHealth} health.
			</p>

			${o&&r`<p>You encountered ${o.encountered} monsters. And killed ${o.killed} of them.</p>`}
		</div>

		<div class="Box">
			<p>
				Inspect the raw JSON data for the run
				<a href=${`https://api.slaytheweb.cards/api/runs/${t.id}`}
					>api.slaytheweb.cards/api/runs/${t.id}</a
				>.
			</p>
		</div>

		<div class="Box">
			<p>Final deck had ${e.deck.length} cards:</p>
			<div class="Cards Cards--grid Cards--mini">
				${e.deck.map(n=>{try{return w({card:y(n)})}catch(g){return console.warn(`Skipping card "${n}": ${g.message}`),null}}).filter(Boolean)}
			</div>
		</div>

		${e.dungeon.graph&&r`<${x}
				dungeon=${t.gameState.dungeon}
				x=${e.dungeon.x}
				y=${e.dungeon.y}
				scatter=${20}
				debug=${!0}
			><//>`}
	`}export{I as default};
//# sourceMappingURL=run-stats.DaO8GkRN.js.map
