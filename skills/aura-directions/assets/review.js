(() => {
  'use strict';
  const $=id=>document.getElementById(id);
  const all=s=>[...document.querySelectorAll(s)];
  const original=all('.gallery article');
  const gallery=document.querySelector('.gallery');
  const modal=$('viewer');
  const show=()=>{
    const view=$('view').value;
    gallery.dataset.view=view;
    for(const role of ['primary','secondary']){
      const skip=(view==='primary'||view==='secondary')&&role!==view;
      for(const proof of all('.'+role))proof.hidden=skip;
    }
  };
  $('turn').addEventListener('click',()=>{
    gallery.append(gallery.firstElementChild);
    $('order').textContent='Display order is now '+all('.gallery article').map(a=>a.dataset.code).join(', ')+'. Your notes stay with each design.';
  });
  $('why').addEventListener('click',e=>{
    const reveal=e.target.getAttribute('aria-expanded')==='false';
    e.target.setAttribute('aria-expanded',String(reveal));
    e.target.textContent=reveal?'Hide design notes':'Reveal design notes';
    all('.note').forEach(n=>n.hidden=!reveal);
    $('reading').hidden=!reveal||!$('reading').textContent;
  });
  $('view').addEventListener('change',show);
  if(matchMedia("(max-width:840px)").matches)$('view').value="distance";
  show();
  for(const button of all('.proof')){
    button.addEventListener('click',()=>{
      $('detail').textContent=button.closest('article').dataset.code+' / '+button.dataset.view;
      $('large').src=button.querySelector('img').src;
      $('large').alt=button.querySelector('img').alt;
      $('large').classList.remove('native');
      $('fit').textContent='Actual size';
      modal.showModal();
      modal.querySelector('.canvas').scrollTo(0,0);
    });
  }
  $('fit').addEventListener('click',()=>{
    const native=$('large').classList.toggle('native');
    $('fit').textContent=native?'Fit to screen':'Actual size';
  });
  $('close').addEventListener('click',()=>modal.close());
  modal.addEventListener('click',e=>{if(e.target===modal)modal.close()});
  window.addEventListener('load',()=>{
    const flags=[];
    for(const role of ['primary','secondary']){
      const ims=all('.'+role+' img');
      if(ims.some(i=>!i.naturalWidth)){flags.push('A proof is unavailable. Check the files before comparing.');continue}
      const ratios=ims.map(i=>i.naturalWidth/i.naturalHeight);
      if(ratios.length&&Math.max(...ratios)/Math.min(...ratios)>1.01)flags.push('The '+role+' proofs have different proportions. Check scale before choosing.');
      if(new Set(ims.map(i=>i.src)).size<ims.length)flags.push('Some '+role+' images repeat. Check the artwork before choosing.');
    }
    $('caution').textContent=flags.join(' ');
  });
  const steps={
    refine:'Refine the selected direction and show me the revised proof. Wait before expanding it.',
    board:'Make the six-panel identity board with separate panel exports and editable source.',
    guide:'Write the quick guidelines with examples and reusable design values.',
    both:'Build the six-panel board and quick guidelines with reusable values.',
    book:'Make the illustrated brand book with editable pages and a checked PDF.',
    all:'Build the board, quick guidelines with reusable values and illustrated brand book. Include editable sources and a checked PDF.'
  };
  function answer(){
    const code=$('choice').value;
    const row=original.find(r=>r.dataset.code===code);
    $('next').hidden=!row;
    const parts=['$aura Continue the '+$('brand').textContent+' direction review, '+$('edition').textContent+'.'];
    if(row){
      parts.push('I choose '+code+' (“'+row.dataset.name+'”) for the next step. '+steps[$('scope').value]+' Keep other approvals and release decisions separate.');
    }else if(code==='again'){
      parts.push('Leave the current options unselected. Use this feedback to show me two or three fresh directions on the same content. Pause for my choice.');
    }else{
      parts.push('I have not chosen a direction. Help me compare the tradeoffs against the brief, then wait for my choice.');
    }
    for(const a of original){
      const value=a.querySelector('textarea').value.trim();
      if(value)parts.push('On direction '+a.dataset.code+' — '+value);
    }
    if($('changes').value.trim())parts.push($('changes').value.trim());
    $('reply').textContent=parts.join('\n\n');
    $('copied').textContent='';
  }
  for(const control of all('#response select,textarea'))control.addEventListener('input',answer);
  answer();
  $('copy').addEventListener('click',async()=>{
    try{await navigator.clipboard.writeText($('reply').textContent);$('copied').textContent='Response copied.'}
    catch{
      const range=document.createRange(),selection=window.getSelection();
      $('reply').focus();
      range.selectNodeContents($('reply'));
      selection.removeAllRanges();
      selection.addRange(range);
      $('copied').textContent='Text selected. Use Copy on your device.';
    }
  });
})();
