import{n as v,e as N}from"./dungeon.ddO-VQVr.js";import{d as D,r as P,i as S}from"./utils-state.DbsNhppa.js";import{m as y}from"./index.module.foBmDhwm.js";import{C as E}from"./preact.module.g_4W7WOn.js";import"./hooks.module.D5u9QIvO.js";class R extends E{constructor(){super(),this.didDrawPaths=!1}componentDidMount(){this.drawPathsDebounced=D(this.drawPaths.bind(this),300,{trailing:!0}),this.setState({universe:42}),this.drawPaths()}componentDidUpdate(e){const t=this.props.dungeon.id!==e?.dungeon.id,s=this.props.scatter!==e?.scatter;(t||!this.didDrawPaths)&&(this.drawPathsDebounced(),this.scatterNodes()),s&&this.didDrawPaths&&(this.scatterNodes(),this.drawPathsDebounced()),this.resizeObserver||(this.resizeObserver=new ResizeObserver(()=>{this.drawPathsDebounced()}),this.resizeObserver.observe(this.base))}componentWillUnmount(){this.resizeObserver&&(this.resizeObserver.disconnect(),this.resizeObserver=null),this.drawPathsDebounced&&this.drawPathsDebounced.cancel()}scatterNodes(){const e=Number(this.props.scatter);if(!e)return;this.props.debug&&console.log("scattering map nodes with a type"),this.base.querySelectorAll("slay-map-node[type]").forEach(s=>{s.style.transform=`translate3d(
				${P(-e,e)}%,
				${P(-e,e)}%,
				0)
			`})}drawPaths(){if(!this.props.dungeon.paths)return;if(!this.base){this.props.debug&&console.warn("drawPaths: this.base missing (called too early)");return}if(!this.base.childNodes[0]){this.props.debug&&console.warn("drawPaths: DOM not ready (no childNodes)");return}this.props.debug&&console.time("drawPaths"),this.props.debug&&console.groupCollapsed(`drawing ${this.props.dungeon.paths.length} paths`);const t=this.base.querySelectorAll("svg.paths");for(const s of t)s.remove();this.props.dungeon.paths.forEach((s,r)=>{this.drawPath(s,r)}),this.didDrawPaths=!0,this.props.debug&&console.groupEnd(),this.props.debug&&console.timeEnd("drawPaths")}drawPath(e,t){const s=this.props.dungeon.graph,r=this.base,i=this.props.debug;if(!r){i&&console.warn("drawPath: containerElement missing");return}const u=([n,h])=>s[n][h],g=([n,h])=>{const p=r.childNodes[n];return p?p.childNodes[h]:(i&&console.warn(`drawPath: childNodes[${n}] missing, DOM not ready`),null)},a=`path${t}`;let o=r.querySelector(`svg#${a}`);o&&o.remove(),o=document.createElementNS("http://www.w3.org/2000/svg","svg"),o.id=a,o.classList.add("paths"),r.appendChild(o),i&&console.groupCollapsed(`drawing path on x${t}`,e),e.forEach((n,h)=>{const p=u(n[0]),m=u(n[1]),c=g(n[0]),b=g(n[1]);if(!c||!b){i&&console.warn("drawPath: DOM nodes not ready, skipping path");return}const l=$(c,r),w=$(b,r);if(!l.top){i&&console.warn("drawPath: element positions not ready");return}const d=document.createElementNS("http://www.w3.org/2000/svg","line");d.setAttribute("x1",String(l.left+l.width/2)),d.setAttribute("y1",String(l.top+l.height/2)),d.setAttribute("x2",String(w.left+w.width/2)),d.setAttribute("y2",String(w.top+w.height/2)),o.appendChild(d),d.setAttribute("length",String(d.getTotalLength())),c.setAttribute("linked",!0),b.setAttribute("linked",!0),i&&console.log(`Move ${h}`,{from:p,to:m})}),i&&console.groupEnd()}nodeSelect({x:e,y:t}){this.props.debug&&console.log("nodeSelect",{x:e,y:t}),this.props.onSelect({x:e,y:t})}render(e){const{dungeon:t,x:s,y:r,freeNavigation:i}=e;if(!t.graph)throw new Error("No graph to render. This should not happen?",t);const u=t.graph[r][s];return y`
			<slay-map class=${this.props.debug?"debug":""} style=${{"--rows":t.graph.length,"--columns":t.graph[1].length}}>
				${t.graph.map((g,a)=>y`
						<slay-map-row current=${a===r}>
							${g.map((o,n)=>{const h=a===r&&n===s,p=u.edges.includes(o.id),m=S(t.graph[r][s].room),c=i?!!o.type:p&&m;return y`<slay-map-node
									key=${`${a}${n}`}
									type=${!!o.type}
									node-type=${o.type}
									current=${h}
									can-visit=${!!c}
									did-visit=${o.didVisit}
									onClick=${()=>this.nodeSelect({x:n,y:a})}
									title=${v(o.type)}
								>
									<span>${N(o.type)}</span>
								</slay-map-node>`})}
						</slay-map-row>
					`)}
			</slay-map>
		`}}function $(f,e){if(!f)throw new Error("Could not find DOM node for graph row node");if(!e)throw new Error("missing container");const t=e.getBoundingClientRect(),s=f.getBoundingClientRect();return{top:s.top-t.top,left:s.left-t.left,width:s.width,height:s.height}}export{R as S};
//# sourceMappingURL=slay-map.L3qoqhzg.js.map
