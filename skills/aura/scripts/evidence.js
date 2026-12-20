(() => {
  const mode=document.getElementById('role');
  const refresh=()=>document.querySelectorAll('[data-kind]').forEach(row=>row.hidden=row.dataset.kind!==mode.value);
  mode.addEventListener('change',refresh);
  refresh();
  function locate(button,scroll){
    const root=button.closest('.inspect');
    const figure=root.querySelector('figure');
    const marker=figure.querySelector('.locator');
    const row=button.closest('.sample');
    const back=figure.querySelector('.return');
    const state=scroll&&button.getAttribute('aria-pressed')==='true';
    for(const prior of root.querySelectorAll('button[aria-pressed=true]')){
      prior.setAttribute('aria-pressed','false');
      prior.closest('.sample').classList.remove('focused');
    }
    back.hidden=marker.hidden=state;
    if(state)return;
    ['left','top','width','height'].forEach((key,i)=>marker.style[key]=button.dataset.box.split(',')[i]+'%');
    button.setAttribute('aria-pressed','true');
    row.classList.add('focused');
    back.href='#'+row.id;
    if(scroll&&(matchMedia('(max-width:760px)').matches||figure.getBoundingClientRect().bottom>innerHeight)){
      marker.scrollIntoView({block:'center'});
      back.focus({preventScroll:true});
    }
  }
  document.querySelectorAll('[data-box]').forEach(b=>b.addEventListener('click',()=>locate(b,true)));
  function follow(){
    const el=document.getElementById(location.hash.slice(1));
    const hit=el?.classList.contains('sample')&&el.querySelector('[data-box]');
    if(hit&&!matchMedia('(max-width:760px)').matches)locate(hit,false);
  }
  window.addEventListener('hashchange',follow);
  window.addEventListener('load',follow);
})();
