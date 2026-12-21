() => {
  const root = document.documentElement;
  function locator(el) {
    const path=[];
    for (; el && el!==root; el=el.parentElement) {
      const index=Array.from(el.parentElement.children).indexOf(el)+1;
      path.unshift(el.localName+':nth-child('+index+')');
    }
    return ['html',...path].join(' > ');
  }
  function visible(el) {
    const {width,height}=el.getBoundingClientRect();
    return width>0 && height>0 && el.checkVisibility({checkOpacity:true,checkVisibilityCSS:true});
  }
  const touching=r=>r.top<innerHeight && r.bottom>0 && r.left<innerWidth && r.right>0;
  const rect=r=>[r.left,r.top,r.width,r.height].map(n=>Math.round(n*100)/100);
  const overlaps=(a,b)=>Math.min(a.right,b.right)>Math.max(a.left,b.left) &&
                        Math.min(a.bottom,b.bottom)>Math.max(a.top,b.top);
  const shorten=(s,n)=>Array.from((s||'').trim().replace(/\s+/g,' ')).slice(0,n).join('');
  // Give a designer a lead to check in the original page. Never save inline payloads,
  // credentials, fragments or signed image parameters.
  function imageSource(raw) {
    if(!raw) return '';
    try {
      const u = new URL(raw, document.baseURI);
      if(!['https:', 'http:'].includes(u.protocol) || u.username || u.password) return '';
      return (u.origin + u.pathname).slice(0, 520);
    } catch {return ''}
  }
  function region(el){
    const group=el.closest("nav,header,aside,main,footer,article,dialog,[role=navigation],[role=main],[role=dialog]");
    return group?.getAttribute('role')||group?.localName||"body";
  }
  // Ignore pointer-events. Some decorative siblings paint behind live text.
  const media=[], artwork=[];
  for (const el of document.querySelectorAll('body,body *')){
    if(!visible(el)) continue;
    const type=el.localName, direct=el.matches('img,video,canvas,svg');
    if(!direct&&getComputedStyle(el).backgroundImage==='none')continue;
    const b=el.getBoundingClientRect();
    media.push(b);
    if(artwork.length<32 && (direct||el.getAttribute("role")==="img")){
      const label=el.getAttribute('alt')||el.getAttribute('aria-label')||
        (type==='svg'?el.querySelector('title')?.textContent:'');
      const row={type,region:region(el),locator:locator(el),label:shorten(label,88),box:rect(b),inViewport:touching(b)};
      if(type==='img'){
        row.naturalPixels=[el.naturalWidth,el.naturalHeight];
        const source=imageSource(el.currentSrc||el.src);
        if(source)row.sourceHint=source;
      }
      if(type==='svg'){
        row.viewBox=shorten(el.getAttribute('viewBox'),80);
        const colors=new Set();
        for(const shape of Array.from(el.querySelectorAll('path,rect,circle,polygon,line,use')).slice(0,48)){
          if(!visible(shape)||shape.closest('defs,clipPath,mask,symbol'))continue;
          const css=getComputedStyle(shape);
          for(const value of [css.fill,css.stroke])if(value!=='none'&&!value.includes("url("))colors.add(value);
        }
        row.paintHints=Array.from(colors).slice(0,8);
      }
      artwork.push(row);
    }
  }
  function paint(el,b,styles){
    let surface=null;
    const warnings=new Set();
    for(let a=el;a;a=a.parentElement){
      const s=getComputedStyle(a);
      if(s.backgroundImage!=='none')warnings.add('image or gradient');
      if(s.opacity!=='1')warnings.add('opacity');
      if(s.mixBlendMode!=='normal')warnings.add('blend mode');
      if(s.filter!=='none'||s.backdropFilter!=='none')warnings.add('filter');
      for(const pseudo of ["::before","::after"]){
        const p=getComputedStyle(a,pseudo);
        if(!['none','normal'].includes(p.content)&&p.display!=='none'&&(p.backgroundImage!=='none'||p.backgroundColor!=='rgba(0, 0, 0, 0)'))warnings.add('pseudo-element');
      }
      if(surface===null && s.backgroundColor!=='rgba(0, 0, 0, 0)')surface=s.backgroundColor;
    }
    if([surface,styles.color].some(c=>c&&(/^(?:rgba|hsla)\(/.test(c)||c.includes(' / '))))warnings.add('translucent color');
    const possibleMediaOverlap=media.some(r=>overlaps(r,b));
    if(possibleMediaOverlap)warnings.add('media in these bounds');
    return {surfaceHint:surface,complexSurface:warnings.size>0,possibleMediaOverlap,review:[...warnings]};
  }
  const seen=new Map();
  const selectors='body,header,nav,main,h1,h2,h3,h4,p,button,[role=button],[role=heading],a,small,label,blockquote,section,article,footer,li,figcaption,dt,dd';
  const scripts=['Latin','Han','Arabic','Cyrillic','Devanagari','Hangul','Greek','Hebrew','Thai','Hiragana','Katakana'].map(name=>
    [name,new RegExp('\\p{Script='+name+'}','u')]);
  // Short shifts inside a headline often disappear in a group of identical h2s.
  // Keep the changed run and its surrounding line together as distinct evidence.
  const heading='h1,h2,h3,h4,[role=heading]';
  const emphasis=':is('+heading+') :is(span,i,em,b,strong,mark,small,a)';
  // Separate overlays from page content even when their typography is identical.
  const overlays='dialog,[role="dialog"],[role="alertdialog"],[aria-modal="true"],[id*="cookie-banner" i],[class*="cookie-banner" i],[class*="cookie-consent" i],[id*="cookieconsent" i],[id*="onetrust-banner" i],[class*="cky-consent" i]';
  for(const el of document.querySelectorAll(selectors+','+emphasis)){
    if(!visible(el))continue;
    const css=getComputedStyle(el), tag=el.localName, landmark=region(el);
    const host=el.matches(emphasis)?el.closest(heading):null;
    let accentOf='';
    if(host && host!==el){
      const base=getComputedStyle(host);
      if(['fontFamily','fontWeight','fontStyle','color','fontVariationSettings'].some(k=>base[k]!==css[k])){
        accentOf=shorten(host.innerText,100);
      }else if(!el.matches(selectors))continue;
    }
    const styles=Object.fromEntries(['fontFamily','fontSize','fontWeight','fontStyle','lineHeight','letterSpacing',
        'fontOpticalSizing','fontVariationSettings','fontFeatureSettings','direction','writingMode','textTransform',
        'color','backgroundColor','borderRadius','borderTopColor','borderTopWidth'].map(k=>[k,css[k]]));
    const b=el.getBoundingClientRect(), top=touching(b);
    const example=['body','main','section','article','footer'].includes(tag)?'':shorten(el.innerText,90);
    const writingSystems=scripts.filter(([,test])=>test.test(example)).map(([name])=>name);
    const language=shorten(el.closest("[lang]")?.lang,36);
    const layers=paint(el,b,styles);
    const role=shorten(el.getAttribute("role"),40);
    const overlay=!!el.closest(overlays);
    const id=JSON.stringify([landmark,tag,role,language,writingSystems,styles,layers,!!accentOf,overlay]);
    const prior=seen.get(id);
    if(prior&&(prior.inViewport||!top)){prior.occurrences++;continue}
    seen.set(id,{tag,role,region:landmark,language,writingSystems,locator:locator(el),example,inViewport:top,
        ...(accentOf?{accentOf}:{}),...(overlay?{overlay}:{}),
        occurrences:(prior?.occurrences||0)+1,box:rect(b),styles,...layers});
  }
  const rank=r=>(r.tag==="h1"?8:0)+(r.inViewport?4:0)+(r.example?2:0)+(r.tag==="h2"?1:0)+(r.accentOf?3:0);
  const samples=[...seen.values()].sort((a,b)=>rank(b)-rank(a)).slice(0,80);
  const links=[];
  for(const a of document.links){
    if(links.length>=10)break;
    if(!visible(a)||!/brand|media kit|press kit|design system|identity|guidelines/i.test(a.textContent||''))continue;
    try{
      const url=new URL(a.href);
      if(!['https:','http:'].includes(url.protocol)||url.password||url.username)continue;
      links.push({text:shorten(a.innerText,80),href:url.origin+url.pathname});
    }catch{continue}
  }
  return {title:shorten(document.title,180),language:root.lang,direction:getComputedStyle(root).direction,
    viewport:[innerWidth,innerHeight],pageOffset:[scrollX,scrollY],samples,links,artwork,
    distinctStylesSeen:seen.size,contentWidth:root.scrollWidth};
}
