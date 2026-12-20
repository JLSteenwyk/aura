async ({target, avoid, maxLines, replacement}) => {
  function one(css) {
    const matches = document.querySelectorAll(css);
    if(matches.length!==1) throw Error('Expected exactly one match for '+css);
    return matches[0];
  }
  const box=one(target), panel=box.closest('[data-panel]');
  if (!panel) throw Error('The text must be inside a data-panel');
  if (box===panel||box.closest('svg,script,style')) throw Error('Choose an HTML text element within a panel');
  const neighbors=avoid.map(name=>[name,one(name)]);
  for (const [name,item] of neighbors) {
    if(!panel.contains(item)||box.contains(item)||item.contains(box))
      throw Error('Choose separate neighbors on the same panel: '+name);
  }
  const wait=async()=>{
    await new Promise(resolve=>requestAnimationFrame(resolve));
    await Promise.race([document.fonts.ready,new Promise(r=>setTimeout(r,4000))]);
    await new Promise(resolve=>requestAnimationFrame(resolve));
  };
  function measure() {
    const issues=new Set(), lines=[], text=[];
    const visible=el=>el.checkVisibility({checkOpacity:true,checkVisibilityCSS:true});
    if (!visible(box)) throw Error('Invisible text: '+target);
    const walk=document.createTreeWalker(box,NodeFilter.SHOW_TEXT);
    let node;
    while (node=walk.nextNode()){
      if (!node.data.trim()||!visible(node.parentElement)) continue;
      const r=document.createRange();
      r.selectNodeContents(node);
      for(const rect of r.getClientRects()){
        if(!rect.width||!rect.height) continue;
        if(!lines.some(y=>Math.abs(y-rect.top)<rect.height*.4)) lines.push(rect.top);
        text.push(rect);
        for(let el=node.parentElement;el;el=el.parentElement){
          const b=el.getBoundingClientRect(),css=getComputedStyle(el);
          const clips=v=>['hidden','clip','scroll','auto'].includes(v);
          if((el===panel||clips(css.overflowX))&&(rect.left<b.left-1.5||rect.right>b.right+1.5))
            issues.add(el===panel?'outside panel width':'clipped horizontally');
          if((el===panel||clips(css.overflowY))&&(rect.top<b.top-1.5||rect.bottom>b.bottom+1.5))
            issues.add(el===panel?'outside panel height':'clipped vertically');
          if(el===panel)break;
        }
      }
    }
    if(!text.length) issues.add('no visible text');
    if(lines.length>maxLines) issues.add('line budget exceeded');
    for (const [name,item] of neighbors) {
      if(!visible(item)) {issues.add('hidden neighbor '+name);continue}
      const b=item.getBoundingClientRect();
      if (text.some(r=>Math.min(r.right,b.right)-Math.max(r.left,b.left)>1 &&
                    Math.min(r.bottom,b.bottom)-Math.max(r.top,b.top)>1))
        issues.add('text touches '+name);
    }
    if(document.fonts.status!=='loaded'||[...document.fonts].some(f=>f.status==='error'))
      issues.add('inspect font loading');
    return {lines:lines.length,issues:[...issues]};
  }
  const before=measure();
  box.textContent=replacement;
  await wait();
  const after=measure();
  return {index:[...document.querySelectorAll('[data-panel]')].indexOf(panel),before,after};
}
