import{c as s}from"./utils-state.DbsNhppa.js";import{m as p}from"./index.module.foBmDhwm.js";import{C as l}from"./preact.module.g_4W7WOn.js";import"./hooks.module.D5u9QIvO.js";import{C as a}from"./cards.qBXK5apo.js";class u extends l{constructor(r){super(r),this.state={flipped:!1}}handleClick(){this.setState({flipped:!this.state.flipped})}render(r,d){const{card:t,gameState:e}=r,i=s(t.name,!0);return p`
			<div
				class="CardBox"
				flipped=${d.flipped?"":null}
				onClick=${()=>this.handleClick()}
			>
				${a({card:t,gameState:e})}
				${a({card:i,gameState:e})}
			</div>
		`}}export{u as default};
//# sourceMappingURL=card-pair.DtEE_4jV.js.map
