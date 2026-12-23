const icons={
 info:'M12 21a9 9 0 1 1 0-18a9 9 0 1 1 0 18M12 11v5M12 7.5v.5',
 book:'M12 6Q8 3 2 5V20Q8 18 12 21Q16 18 22 20V5Q16 3 12 6V21',
 down:'M6 9l6 6 6-6',prev:'M9 5l7 7-7 7',next:'M15 5l-7 7 7 7',play:'M6 4l13 8-13 8Z',
 plus:'M5 12h14M12 5v14',minus:'M5 12h14',
 prefs:'M3 5h6m4 0h8M3 12h11m4 0h3M3 19h3m4 0h11M9 5a2 2 0 1 0 4 0a2 2 0 1 0-4 0M14 12a2 2 0 1 0 4 0a2 2 0 1 0-4 0M6 19a2 2 0 1 0 4 0a2 2 0 1 0-4 0',
 close:'M6 6l12 12M6 18L18 6',full:'M3 9V3H9M15 3h6v6M21 15v6h-6M9 21H3v-6',
 focus:'M2 12Q12 -2 22 12Q12 26 2 12ZM9 12a3 3 0 1 0 6 0a3 3 0 1 0-6 0M3 3l18 18',
 restore:'M4 6h16M4 12h16M4 18h16'
}
for(const el of document.querySelectorAll('[data-icon]')){
 el.insertAdjacentHTML('afterbegin','<svg aria-hidden="true" viewBox="0 0 24 24"><path d="'+icons[el.dataset.icon]+'"/></svg>')
 if(el.title)el.setAttribute('aria-label',el.title)
}
const compact=matchMedia('(max-width:760px)')
function arrangeBar(){
 q(compact.matches?'#smallZoom':'#wideZoom').append(q('#zoomControls'))
}
compact.onchange=arrangeBar
arrangeBar()
function toggleFocus(on){
 document.body.classList.toggle('focus',on)
 q('#restore').hidden=!on
 layout()
 if(on)q('#restore').focus({preventScroll:true})
 else q('#focus').focus({preventScroll:true})
}
q('#focus').onclick=()=>toggleFocus(true)
q('#restore').onclick=()=>toggleFocus(false)
q('#prefs').ontoggle=()=>q('#preferences').setAttribute('aria-expanded',String(q('#prefs').matches(':popover-open')))
function refreshBar(){
 const name=data.names[Number(activeChapter)-1]
 q('#surah').options[0].textContent=name
 q('#surah').selectedIndex=0
 q('#surah').title=name
 q('#readerBar').style.setProperty('--position',page/604*100+'%')
 q('#playChapter').title='تشغيل '+name
 q('#playChapter').setAttribute('aria-label','تشغيل '+name)
}
