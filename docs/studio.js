(() => {
  "use strict";
  const $=id=>document.getElementById(id);
  const all=selector=>Array.from(document.querySelectorAll(selector));
  const studies=[
    ['swatches','Swatches','indigo, violet, coral and gold'],
    ['canopy','Canopy','violet, teal and lime'],
    ['afterglow','Afterglow','plum, pink and gold']
  ];
  all('.tone').forEach((button,i)=>button.addEventListener('click',()=>{
    const [name,label,colors]=studies[i];
    $('swatches').src='brand/'+name+'.svg';
    $('swatches').alt='A fan of seven swatches in '+colors;
    $('tone').textContent='0'+(i+1)+'  /  '+label;
    all('.tone').forEach(b=>b.setAttribute('aria-pressed',String(b===button)));
  }));

  const routes={
    new:{label:'Brand or idea',example:'A neighborhood print shop',detail:'What matters most?',hint:'Who it’s for, where it will appear, what to keep…',study:'Discovery interview only',next:'Answer the first question. When you have a brief, choose the visual idea to carry forward.'},
    assets:{label:'Brand name',example:'Foldline',detail:'Assets and decisions to preserve',hint:'Point to the master logo, existing guide or files. Name any locked choices.',study:'Inventory and gaps only',next:'Attach the original brand files or point Aura to the project folder. A reference can guide the layout while the subject keeps its own identity.'},
    site:{label:'Brand name',example:'Tacit Labs',detail:'What should the study cover?',hint:'For example, compare the homepage and an article on desktop and phone.',study:'Website study only',next:'Provide a public page or dated captures you can share. The observed site stays separate from any new proposals.'}
  };
  const demos={
    new:{subject:'Nightjar, guided bird walks at dusk',details:'Compare posters and pocket tickets for Pine Ridge, 18 May at 20:30. Use “Listen after dark.” as the line. Prioritize recognition at a busy trailhead.',outcome:'board'},
    assets:{subject:'Foldline',details:'Use the supplied Foldline art folder, brand.json and fonts. Retain the folded F and both inks. Demonstrate the open press at Studio 4, Saturday at 10:30. Keep practical details in pine on oat or the reverse.',outcome:'all'},
    site:{subject:'Tacit Labs',url:'https://www.tacitlabs.co/',details:'Compare the homepage with an editorial page on desktop and phone. Verify which fonts actually rendered. Keep observed evidence separate from inferred rules.',outcome:'study'}
  };
  const outcomes={
    combined:'Make a six-panel identity board and a short guide with reusable design values.',
    guide:'Make a short guide with practical examples and reusable typed design values. Skip the full board.',
    board:'Make one six-panel identity board with separate PNGs and editable artwork.',
    book:'Make an illustrated brand book with editable pages and a PDF checked page by page.',
    all:'Make a six-panel board with separate exports, quick guidelines with reusable values, and an illustrated brand book. Include editable sources and a checked PDF.'
  };
  const layouts={
    portrait:'Include a 1600 × 2000 px portrait PNG with two columns and three rows.',
    wide:'Include a 1600 × 900 px wide PNG with three columns and two rows.',
    pair:'Also export two numbered 1200 × 1350 px PNGs. Put the identity overview first and a complementary application study second. Check them side by side.',
    four:'Also export four numbered 1600 × 900 px PNGs. Combine related panels, lead with the signature idea and check the set in a two-by-two grid.',
    master:'Keep the master layout only. Skip extra image sizes.'
  };
  const studyOnly={
    new:'Finish with a short discovery brief and the unresolved questions. Stop before proposing a visual identity.',
    assets:'Return an inventory of assets, binding decisions, conflicts and open questions. Leave the originals untouched.',
    site:'Return an evidence table with links, dates, page roles and uncertainties. Stop after the study.'
  };
  const roles={
    inspire:{label:'Your brand or idea',example:'A small publishing house',detail:'What do you like about the reference?',hint:'Mention a detail to learn from and any choices that are already fixed.',study:'Reference study only',next:'Attach your own identity assets if available. Identify which parts of the reference you find useful.'},
    format:{label:'Your brand or idea',example:'A ceramics studio',detail:'What should the presentation borrow?',hint:'For example, match the rhythm of the panels and preserve my logo, colors and language.',study:'Layout study only',next:'Provide your own identity assets. The reference informs composition and presentation only.'}
  };
  const state={drafts:new Map(),route:'new'};
  const sizing=$('start').elements.namedItem('sizing');
  const readDraft=()=>({...Object.fromEntries(['subject','url','use','details','outcome'].map(k=>[k,$(k).value])),sizing:sizing.value});
  function publicLink(raw){
    if(!raw)return '';
    const url=new URL(/^[a-z][a-z0-9+.-]*:/i.test(raw)&&!/^[-\w.]+:\d+(\/|$)/.test(raw)?raw:'https://'+raw);
    const sensitive=k=>/^(?:access[_-]?token|auth|authorization|code_verifier|api[_-]?key|key|pass(?:word)?|session(?:id)?|signature|sig|token|x-amz-signature)$/i.test(k);
    if(!['http:','https:'].includes(url.protocol)||!url.hostname||/\s/.test(decodeURIComponent(url.hostname))||url.username||url.password||
        [...url.searchParams.keys(),...new URLSearchParams(url.hash.slice(1)).keys()].some(sensitive)){
      throw new Error();
    }
    return url.href;
  }
  function renderPrompt(){
    const route=state.route, role=route==='site'?$('use').value:'subject';
    const reference=role!=='subject',model=roles[role]||routes[route];
    $('subject-label').textContent=model.label;
    $('detail-label').textContent=model.detail;
    $('subject').placeholder=model.example;
    $('details').placeholder=model.hint;
    $('explore').textContent=model.study;
    const name=$('subject').value.trim(),details=$('details').value.trim();
    const raw=route==='site'?$('url').value.trim():'';
    const study=$('outcome').value==='study';
    const hasBoard=['combined','board','all'].includes($('outcome').value);
    $('image-sizes').hidden=!hasBoard;
    const parts=[];
    let site='',error='';
    try{site=publicLink(raw)}
    catch{error='Check the address. Use a public HTTP or HTTPS page without sign-in details or private codes.'}
    $('url').setAttribute('aria-invalid',String(Boolean(error)));
    $('link-note').textContent=error||'Use a public page without private access codes.';
    const submit=document.querySelector('[data-copy="compose-text"]');
    submit.disabled=!!error;
    submit.setAttribute('aria-describedby',error?'link-note':'next-note');
    if(route==='new') parts.push('Help me develop '+(name||'a new brand')+'. Start with a short discovery interview. Ask one useful question at a time and let me answer.');
    if(route==='assets') parts.push('Work from my existing materials for '+(name||'this brand')+'. Inspect the files first. Preserve confirmed choices and identify any gaps. Keep my originals intact.');
    if(reference){
      const source=site||'the public site I provide';
      parts.push('My project is '+(name||'a separate brand')+'. Preserve my confirmed assets and voice. Use '+source+(role==='format'?' only as a presentation reference. Study pacing, hierarchy and spacing.':' as inspiration. Cite the source and explain the transferable design principles.')+' Keep its identity, wording, claims and artwork out of my brand.');
    }else if(route==='site'){
      parts.push('Document '+(name||'the existing brand')+(site?' at '+site:' from the public website I provide')+'. Compare the first page with an ordinary second page at desktop and phone widths. Cite the sources. Separate published standards, observations and inferences. Keep this a faithful study.');
    }
    if(details) parts.push(details);
    if(study){
      parts.push(reference?'Return a short, sourced study of the reference and how it might help my project. Stop before design work.':studyOnly[route]);
    }else{
      if(route==='new') parts.push('Show me two or three distinct visual directions using the same real content on a prominent piece and its smallest use. Pause for my choice before building the final materials.');
      if(route==='assets'||reference) parts.push('If a new visual direction is needed, show two or three comparable proofs and pause for my choice. Otherwise continue with the established identity.');
      const outcome=outcomes[$('outcome').value];
      parts.push((route==='new'?'After I choose, '+outcome.replace(/^Make/,'make'):outcome)+(route==='site'&&!reference?' Label proposed applications as studies.':''));
      if(hasBoard)parts.push('Carry one distinctive idea from the source through two applications. Give me a finished preview and editable source. Keep the original fonts and raw evidence out of the image download.');
      if(hasBoard)parts.push(layouts[sizing.value]+(sizing.value==='master'?'':' Preserve the master, recompose for the chosen size and check the final pixels and phone preview.'));
    }
    $('compose-text').textContent='$aura '+parts.join('\n\n');
    $('next-note').textContent=study&&route==='new'?'Answer one question at a time. The interview ends with a brief, leaving creative direction open.':model.next;
    document.querySelector('.ready .copy-message').textContent='';
  }
  function chooseRoute(route,demo,save=true){
    if(save) state.drafts.set(state.route,readDraft());
    state.route=route;
    const draft=demo||state.drafts.get(route)||{};
    $('start').elements.namedItem('route').value=route;
    $('web').hidden=route!=='site';
    for(const k of ['subject','url','details'])$(k).value=draft[k]||'';
    $('use').value=draft.use||'subject';
    $('outcome').value=draft.outcome||'combined';
    sizing.value=draft.sizing||'portrait';
    renderPrompt();
  }
  $('start').addEventListener('input',event=>{
    if(event.target.name==='route') chooseRoute(event.target.value);
    else renderPrompt();
  });
  $('start').addEventListener('submit',e=>e.preventDefault());
  chooseRoute($('start').elements.namedItem('route').value,readDraft(),false);
  let saved=null;
  $('reset').addEventListener('click',()=>{
    if(saved){
      state.drafts=saved.drafts;
      chooseRoute(saved.route,null,false);
      saved=null;
      $('reset').textContent='Reset';
    }else chooseRoute(state.route,{});
    $('subject').focus();
  });
  all('[data-brief]').forEach(b=>b.addEventListener('click',()=>{
    if(!saved){
      const drafts=new Map(state.drafts);
      drafts.set(state.route,readDraft());
      saved={route:state.route,drafts};
    }
    $('reset').textContent='Restore my brief';
    chooseRoute(b.dataset.brief,demos[b.dataset.brief]);
    $('brief').scrollIntoView({block:'start'});
    $('subject').focus({preventScroll:true});
  }));
  all('[data-copy]').forEach(b=>b.addEventListener('click',async()=>{
    const target=$(b.dataset.copy), status=b.parentElement.nextElementSibling;
    let copied=false;
    try{
      await navigator.clipboard.writeText(target.textContent);
      copied=true;
    }catch{
      const range=document.createRange(),selection=window.getSelection();
      target.focus({preventScroll:true});
      range.selectNodeContents(target);
      selection.removeAllRanges();
      selection.addRange(range);
      try{copied=document.execCommand('copy')}catch{copied=false}
      if(copied){selection.removeAllRanges();b.focus({preventScroll:true})}
    }
    status.textContent=copied?'Prompt copied.':'Prompt selected. Use your device’s Copy command.';
  }));

  const rows=auraCatalog;
  const groupList=['All',...new Set(rows.map(x=>x.phase))];
  let group='All', selected=rows[0], matches=rows.slice();
  function normal(s){return s.toLowerCase().replace(/[^\p{L}\p{N}]+/gu,' ').trim()}
  function fillDetail(row,move){
    selected=row;
    $('picked').textContent=row.title;
    $('phase').textContent=row.phase+'  /  $'+row.id;
    for(const k of ['summary','lesson','result','check'])$(k).textContent=row[k];
    $('try-text').textContent=row.prompt;
    $('example-link').href=row.url;
    $('example-link').textContent=row.link+' ↗';
    $('instructions').href='docs/read/'+row.id+'.html';
    document.querySelector('.recipe .copy-message').textContent='';
    const choice=$('choices');
    for(const a of choice.children){
      if(a.dataset.skill===selected.id){
        a.setAttribute('aria-current','true');
        if(a.offsetTop-choice.offsetTop<choice.scrollTop||a.offsetTop+a.offsetHeight-choice.offsetTop>choice.scrollTop+choice.clientHeight)
          choice.scrollTop=a.offsetTop-choice.offsetTop-choice.clientHeight/2+a.offsetHeight/2;
      }else a.removeAttribute('aria-current');
    }
    if(move){
      if(matchMedia('(max-width:800px)').matches)$('detail').scrollIntoView({block:'start'});
      $('picked').focus({preventScroll:true});
    }
  }
  function navigate(row,move=true){
    const ref='#'+row.id;
    if(location.hash!==ref){
      try{history.pushState(null,'',ref)}
      catch{location.hash=ref}
    }
    fillDetail(row,move);
  }
  function filter(){
    const words=normal($('find').value).split(' ').filter(Boolean);
    matches=rows.filter(r=>{
      if(group!=='All'&&group!==r.phase)return false;
      const corpus=normal([r.id,r.title,r.tags,r.summary].join(' '));
      return words.every(w=>corpus.includes(w));
    });
    for(const b of $('categories').children)b.setAttribute('aria-pressed',String(b.textContent===group));
    $('count').textContent=matches.length+' of '+rows.length+' skills';
    $('choices').replaceChildren();
    $('no-match').hidden=matches.length!==0;
    $('detail').hidden=matches.length===0;
    $('prev').disabled=$('next').disabled=matches.length<2;
    if(!matches.length)return;
    for(const row of matches){
      const a=document.createElement('a'),number=document.createElement('span');
      a.href='#'+row.id;
      a.dataset.skill=row.id;
      number.textContent=String(1+rows.indexOf(row)).padStart(2,'0');
      a.append(number,document.createTextNode(row.title));
      a.addEventListener('click',e=>{
        if(e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;
        e.preventDefault();
        navigate(row);
      });
      $('choices').append(a);
    }
    fillDetail(matches.includes(selected)?selected:matches[0],false);
  }
  function readHash(first=false){
    const row=rows.find(x=>'#'+x.id===location.hash);
    if(!row)return;
    selected=row;
    if(!matches.includes(selected)){
      group='All';$('find').value='';filter();
    }
    fillDetail(row,false);
    if(first||!inView($('detail'))){
      const anchor=matchMedia('(max-width:800px)').matches?'detail':'skills';
      $(anchor).scrollIntoView({block:'start'});
    }
  }
  function inView(element){
    const r=element.getBoundingClientRect();
    return r.top<innerHeight*.6 && r.bottom>innerHeight*.25;
  }
  for(const name of groupList){
    const b=document.createElement('button');
    b.type='button';b.textContent=name;
    b.addEventListener('click',()=>{group=name;filter()});
    $('categories').append(b);
  }
  $('find').addEventListener('input',filter);
  $('clear').addEventListener('click',()=>{group='All';$('find').value='';filter();$('find').focus()});
  for(const [id,dir] of [['prev',-1],['next',1]]){
    $(id).addEventListener('click',()=>{
      const i=(matches.indexOf(selected)+dir+matches.length)%matches.length;
      navigate(matches[i],false);
    });
  }
  window.addEventListener('hashchange',()=>readHash());
  $('picked').setAttribute('aria-live','polite');
  filter();
  window.addEventListener('load',()=>readHash(true));
})();
