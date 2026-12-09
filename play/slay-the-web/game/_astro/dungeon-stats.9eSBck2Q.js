import{p as l}from"./immer.Cm8Ovnu0.js";import{s as u}from"./utils-state.DbsNhppa.js";import{m as c}from"./index.module.foBmDhwm.js";import"./preact.module.g_4W7WOn.js";import"./hooks.module.D5u9QIvO.js";const o="https://api.slaytheweb.cards/api/runs";function h(t){return l(t,e=>{e.endedAt||(e.endedAt=Date.now()),delete e.dungeon?.paths,delete e.drawPile,delete e.hand,delete e.discardPile,delete e.exhaustPile,e.deck=e.deck.map(n=>n.name)})}async function y(t,e){const n={player:e||"Unknown entity",gameState:h(t.state),gamePast:t.past.list.map(a=>({action:a.action,turn:a.state.turn,player:a.state.player}))};return fetch(o,{method:"POST",headers:{Accept:"application/json","Content-Type":"application/json"},body:JSON.stringify(n)})}function i(t){return t.gameState?.dungeon?.graph&&t.gameState.dungeon.graph.forEach(e=>{e.forEach(n=>{n.edges&&(n.edges=u(n.edges))})}),t}async function k(){const t=await fetch(o);if(!t.ok)throw new Error(`Could not fetch runs: ${t.status}`);const e=await t.json();return e.runs=e.runs.map(i),e}async function E(t){const e=await fetch(`${o}/${t}`);if(!e.ok)return null;const n=await e.json();return n.gameState.dungeon?i(n):null}function H({dungeon:t}){const e=p(t);return c`
		<h2>Dungeon stats</h2>
		<ul>
			<li>Enemies encountered: ${e.encountered}</li>
			<li>Enemies killed: ${e.killed}</li>
			<li>Total enemies health: ${e.maxHealth}</li>
			<li>Final health count: ${e.finalHealth}</li>
		</ul>
	`}const p=t=>{const e={killed:0,encountered:0,maxHealth:0,finalHealth:0};if(!t.graph)throw new Error("Missing dungeon graph");return t.pathTaken.forEach(([n,a])=>{const r=t.graph[a][n];r.room?.monsters&&(e.encountered+=r.room.monsters.length,r.room.monsters.forEach(s=>{s.currentHealth<=0&&(e.killed+=1),e.finalHealth+=s.currentHealth,e.maxHealth+=s.maxHealth}))}),e};export{H as D,p as a,k as b,E as g,y as p};
//# sourceMappingURL=dungeon-stats.9eSBck2Q.js.map
