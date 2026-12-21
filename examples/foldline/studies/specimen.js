const byId = id => document.getElementById(id)
byId('substitute').addEventListener('click', e=>{
  const swapped=byId('example').classList.toggle('fallback')
  e.currentTarget.setAttribute('aria-pressed',swapped)
  byId('faces').textContent=swapped?
    'Georgia, Arial and a local monospace if available. Check the actual rendering.' :
    'Fraunces, DM Sans and IBM Plex Mono. Local Latin web fonts.'
})

const colors=getComputedStyle(document.documentElement)
function brightness(color){
  const raw=colors.getPropertyValue('--color-'+color.toLowerCase()).trim()
  const c=raw.slice(1).match(/../g).map(n=>parseInt(n,16)/255)
  const [r,g,b]=c.map(x=>x<=0.04045?x/12.92:((x+.055)/1.055)**2.4)
  return r*.2126+g*.7152+b*.0722
}
function colorTrial(){
  const fg=byId('ink').value,bg=byId('stock').value
  const [a,b]=[brightness(fg),brightness(bg)].sort((x,y)=>y-x)
  const ratio=(a+.05)/(b+.05)
  const slip=byId('placard')
  slip.style.color='var(--color-'+fg.toLowerCase()+')'
  slip.style.backgroundColor='var(--color-'+bg.toLowerCase()+')'
  slip.setAttribute('aria-label','Collection 018 at counter A. '+fg+' on '+bg.toLowerCase()+'.')
  let verdict = ratio>=4.5?'Meets the contrast threshold.':'Below the contrast threshold.'
  if(fg==='Pine' && bg==='Oat') verdict+=' Matches the counter rule.'
  else verdict+=' Outside the counter rule.'
  byId('contrast-result').textContent=ratio.toFixed(2)+' to 1. '+verdict
}
for(const name of ['ink','stock']) byId(name).addEventListener('change',colorTrial)
byId('fix').addEventListener('click',()=>{
  byId('ink').value='Pine'
  byId('stock').value='Oat'
  colorTrial()
})
colorTrial()

for(const k of ['Stock','Ink','Proof','Pickup','Fold','Trim']){
  const box=document.createElement('div')
  for(const size of [16,20,24,40]){
    const img=document.createElement('img')
    img.src='../art/icon-'+k.toLowerCase()+'.svg'
    img.alt=''
    img.width=img.height=size
    box.append(img)
  }
  const caption=document.createElement('span')
  caption.textContent=k
  box.append(caption)
  document.querySelector('.iconwall').append(box)
}

const play=byId('play'), time=byId('time'), plate=byId('coral')
const pref=matchMedia('(prefers-reduced-motion: reduce)')
const duration=1600
let id=null, origin, start, current=duration, attempted=false
function clamp(v){return Math.min(1,Math.max(v,0))}
function draw(ms){
  current=Math.round(Math.min(ms,duration))
  const u=pref.matches?Number(current>=760):clamp((current-320)/880)
  plate.style.transform='translateX('+(pref.matches?0:13*(1-u)**3)+'%)'
  plate.style.opacity=pref.matches?u:clamp((current-320)/300)
  time.value=Math.round(current/10)*10
  time.setAttribute('aria-valuetext',time.value+' milliseconds')
  document.querySelector('output').value=time.value+' ms'
  const cue=u===1?'Both inks':u===0?'Pine only':'Adding coral'
  byId('print').setAttribute('aria-label','Two-ink flower. '+cue)
  if (byId('phase').textContent!==cue) byId('phase').textContent=cue
}
function interrupt(){
  if(id!==null) cancelAnimationFrame(id)
  id=null
  play.textContent=pref.matches?"Reduced motion":current>0&&current<duration?'Resume':attempted?'Replay':'Play impression'
}
function finish(){draw(duration);interrupt()}
function tick(now){
  draw(start+now-origin)
  if(current>=duration) finish()
  else id=requestAnimationFrame(tick)
}
play.addEventListener('click',()=>{
  if(pref.matches) return
  if(id!==null){ interrupt(); return }
  start=current>=duration?0:current
  draw(start)
  attempted=true
  origin=performance.now()
  play.textContent='Pause'
  id=requestAnimationFrame(tick)
})
byId('rest').addEventListener('click',finish)
time.addEventListener('input',()=>{draw(+time.value);interrupt()})
function preferences(){
  finish()
  play.disabled=pref.matches
  if(pref.matches) play.textContent='Reduced motion'
}
pref.addEventListener('change',preferences)
document.addEventListener('visibilitychange',()=>{if(document.hidden) interrupt()})
preferences()
