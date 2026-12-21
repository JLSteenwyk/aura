(mode) => {
  const errors=[], panels=[];
  const page=document.documentElement;
  if (page.scrollWidth>innerWidth+1) errors.push('horizontal overflow on the page');
  const number=n=>Math.round(n*100)/100;
  const visible=el=>el.checkVisibility({checkOpacity:true,checkVisibilityCSS:true});
  const outside=(r,b,x=true,y=true)=>x&&(r.left<b.left-1.5||r.right>b.right+1.5)||y&&(r.top<b.top-1.5||r.bottom>b.bottom+1.5);
  const sized=mode==='frames', key=sized?'frame':'panel', selector='[data-'+key+']';
  const frames=[...document.querySelectorAll(selector)];
  // Only author-marked text is measured. A computed color elsewhere in the
  // DOM cannot establish the ground beneath an image, gradient or overlay.
  const rgb=value=>{
    const parts=/^rgb\((\d+), (\d+), (\d+)\)$/.exec(value);
    return parts ? parts.slice(1).map(Number) : null;
  };
  const light=channels=>channels.reduce((sum,x,i)=>{
    const v=x/255;
    return sum+[.2126,.7152,.0722][i]*(v<=.04045?v/12.92:((v+.055)/1.055)**2.4);
  },0);
  function reading(el,container){
    const css=getComputedStyle(el);
    const role=el.dataset.read||'label',goal=role==='headline'?11:8;
    const width=container.getBoundingClientRect().width;
    const label=el.dataset.zone||el.closest('[data-zone]')?.dataset.zone||el.innerText?.trim().slice(0,52)||role;
    let plain=true,unscaled=el instanceof HTMLElement&&css.writingMode==='horizontal-tb';
    for(let a=el;a;a=a.parentElement){
      const st=getComputedStyle(a);
      if(st.opacity!=='1'||st.filter!=='none'||st.mixBlendMode!=='normal')plain=false;
      if(st.transform!=='none'||st.scale!=='none'||st.rotate!=='none'||parseFloat(st.zoom)!==1)unscaled=false;
    }
    const px=parseFloat(css.fontSize),size=unscaled&&width?px*360/width:null;
    const issues=[];
    if(size===null)issues.push('Inspect transformed lettering at the intended size.');
    else if(size<goal)issues.push('Reads at '+size.toFixed(1)+' px in a 360 px preview. Enlarge the text or simplify the layout.');
    const ink=rgb(css.color),ground=rgb(css.backgroundColor);
    let contrast=null;
    if(ink&&ground&&plain&&css.backgroundImage==='none'&&css.webkitTextFillColor===css.color){
      const a=light(ink),b=light(ground);
      contrast=(Math.max(a,b)+.05)/(Math.min(a,b)+.05);
      if(contrast<4.5)issues.push('Check the solid text pair at small size. Contrast is below 4.5 to 1.');
    }
    return {role,label,px:number(px),at360:size===null?null:number(size),face:css.fontFamily,
      foreground:css.color,background:css.backgroundColor,contrast,issues};
  }
  if(!frames.length) errors.push('mark each export with data-'+key);
  for(const [i,frame] of frames.entries()){
    const id=(sized?'Frame ':'Panel ')+(i+1), b=frame.getBoundingClientRect();
    const item={index:i+1,label:frame.dataset[key],x:number(b.left+scrollX),y:number(b.top+scrollY),width:number(b.width),height:number(b.height)};
    if(sized){
      item.alt=frame.dataset.alt||frame.getAttribute('aria-label')||'';
      if(b.width!==innerWidth||b.height!==innerHeight)
        errors.push(id+' measures '+item.width+' × '+item.height+', expected '+innerWidth+' × '+innerHeight+'. Recompose the frame at this size.');
      if(item.x!==0||!Number.isInteger(item.y)) errors.push(id+' needs whole pixel bounds at the left edge');
      for(const peer of panels) if(Math.abs(peer.y-item.y)<innerHeight)
        errors.push(id+' overlaps frame '+peer.index);
    }
    for(const image of frame.querySelectorAll('img')){
        const css=getComputedStyle(image);
        if(!visible(image)||css.objectFit!=='fill'||!image.naturalHeight) continue;
        const w=image.clientWidth-parseFloat(css.paddingLeft)-parseFloat(css.paddingRight);
        const h=image.clientHeight-parseFloat(css.paddingTop)-parseFloat(css.paddingBottom);
        // Allow rounding at both edges of a small or very thin image.
        const ratio=image.naturalWidth/image.naturalHeight;
        if(w&&h&&Math.abs(w-ratio*h)>1+ratio)
          errors.push(id+' stretches image: '+(image.alt||image.getAttribute('src')||'image').slice(0,60));
    }
    const read=[...frame.querySelectorAll('[data-read]')].filter(el=>visible(el)&&el.getClientRects().length);
    const container=sized?frame:frame.closest('[data-board]')||frame;
    if(read.length)item.readings=read.map(el=>reading(el,container));
    panels.push(item);
    if(!visible(frame)||b.width<=0||b.height<=0) errors.push(id+' is hidden or empty');
    if(frame.parentElement.closest(selector)) errors.push(id+' is nested');
    if(b.left<-.5 || b.top<-.5 || b.bottom>document.documentElement.scrollHeight+1) errors.push(id+' outside document');
    const walk=document.createTreeWalker(frame, NodeFilter.SHOW_TEXT);
    let node;
    while(node=walk.nextNode()){
      const parent=node.parentElement;
      if(!node.data.trim()||parent.closest('script,style,title,desc,[data-bleed]')) continue;
      const range=document.createRange();
      range.selectNodeContents(node);
      const boxes=[...range.getClientRects()].filter(r=>r.width>0&&r.height>0);
      if(!boxes.length||getComputedStyle(parent).visibility!=='visible') continue;
      const text=node.data.trim().slice(0,54);
      if(boxes.some(q=>outside(q,b))){
        errors.push(id+' text outside panel: '+text);
        continue;
      }
      for(let a=parent;a && a!==frame;a=a.parentElement){
        const css=getComputedStyle(a);
        const x=['clip','hidden','auto','scroll'].includes(css.overflowX);
        const y=['clip','hidden','auto','scroll'].includes(css.overflowY);
        if((x||y)&&boxes.some(q=>outside(q,a.getBoundingClientRect(),x,y))){
          errors.push(id+' text clipped inside '+a.localName+': '+text);break;
        }
      }
    }
    // An author can mark independent content groups to catch unintentional collisions.
    const zones=[...frame.querySelectorAll('[data-zone]')].filter(visible);
    zones.forEach((el,j)=>{
      const r=el.getBoundingClientRect();
      if(outside(r,b)) errors.push(id+' zone outside panel: '+el.dataset.zone);
      for(const peer of zones.slice(j+1)){
        if(el.contains(peer)) continue;
        const t=peer.getBoundingClientRect();
        if(Math.min(r.right,t.right)-Math.max(r.left,t.left)>1&&Math.min(r.bottom,t.bottom)-Math.max(r.top,t.top)>1)
          errors.push(id+' overlapping zones: '+el.dataset.zone+' / '+peer.dataset.zone);
      }
    });
  }
  return {errors:[...new Set(errors)],panels};
}
