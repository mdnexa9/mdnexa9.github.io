// A classic script can still explain how to start local play when file: blocks ESM.
if (location.protocol==='file:') {
  document.getElementById('menu').hidden=true
  document.getElementById('local').showModal()
} else {
  import('./app.js').catch(error=>{
    console.error(error)
    const panel=document.getElementById('panel')
    if(!panel.open) {
      panel.textContent='Could not load Futtobe. Reload the page to try again.'
      panel.showModal()
    }
  })
}
