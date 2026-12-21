(async function(){
'use strict';
const $=id=>document.getElementById(id);
const all=q=>[...document.querySelectorAll(q)];
const scene=$('scene'),flat=$('flat');
const body=scene.getContext('2d',{alpha:false});
const desk=flat.getContext('2d',{alpha:false,willReadFrequently:true});
const initial=()=>({image:null,filename:'',paper:'#fff5df',scale:100,kind:'logo',angle:0,texture:null});
const tins=[initial(),initial()];
const pressed=(button,value)=>button.setAttribute('aria-pressed',String(value));
const artNote=msg=>$('art-status').textContent=msg;
const status=msg=>$('render-status').textContent=msg;
let chosen=0,ground='chalk',pair=true,model=null,key=null,handle=null,drag=null;
const current=()=>tins[chosen];
const visible=()=>pair?tins:[current()];
const label=tin=>tin.image?tin.filename:WrapArt.designs[tins.indexOf(tin)].title;
function makeTexture(index){
  const tin=tins[index],im=tin.image;
  desk.save();
  desk.fillStyle=tin.paper;
  desk.fillRect(0,0,flat.width,flat.height);
  desk.imageSmoothingEnabled=true;
  desk.imageSmoothingQuality='high';
  if(im){
    const bounds=tin.kind==='logo'?[352*tin.scale/100,502*tin.scale/100]:[flat.width,flat.height];
    const k=Math.min(bounds[0]/im.naturalWidth,bounds[1]/im.naturalHeight);
    const width=k*im.naturalWidth,height=k*im.naturalHeight;
    desk.drawImage(im,(flat.width-width)/2,(flat.height-height)/2,width,height);
  }else{
    WrapArt.draw(flat,index);
  }
  desk.restore();
  tin.texture=desk.getImageData(0,0,flat.width,flat.height);
}
function preview(renderer,ctx){
  const set=visible();
  ctx.putImageData(renderer.paint(set.map(t=>t.texture),set.map(t=>t.angle)),0,0);
}
function syncGuide(){
  $('guide').style.backgroundPositionX=(current().angle*flat.getBoundingClientRect().width/360)+'px';
}
function draw(){
  handle=null;
  const id=[scene.width,pair,ground].join('/');
  if(id!==key){model=WrapScene.build(scene.width,pair,ground);key=id}
  preview(model,body);
  scene.setAttribute('aria-label',visible().map(t=>'Tin '+(tins.indexOf(t)+1)+', '+label(t)+', '+t.angle+' degrees').join('. ')+'. On '+ground+'.');
  document.body.dataset.ready='true';
}
function request(){
  document.body.dataset.ready="false";
  if(handle===null)handle=requestAnimationFrame(draw);
}
function rotate(angle){
  const tin=current();
  tin.angle=Math.round(Math.max(-180,Math.min(180,angle)));
  $('angle').value=tin.angle;
  $('angle').setAttribute('aria-valuetext',tin.angle+' degrees');
  $('degrees').value=tin.angle+'°';
  syncGuide();
  request();
}
function setMode(){
  const tin=current();
  $('kind').value=tin.kind;
  $('paper').value=tin.paper;
  $('size').value=tin.scale;
  $('percent').value=tin.scale+'%';
  $('sample').textContent=tin.paper.toUpperCase();
  $('paper-line').hidden=!tin.image;
  $('scale-line').hidden=!tin.image||tin.kind!=='logo';
  $('restore').disabled=!tin.image;
  $('label-name').textContent=tin.image?tin.filename:'Daymark / '+label(tin);
  flat.setAttribute('aria-label','Flat artwork for tin '+(chosen+1)+'. '+label(tin)+'.');
  const padding=tin.image&&tin.kind==='wrap'&&Math.abs(tin.image.naturalWidth/tin.image.naturalHeight-2)>.005;
  if(padding)artNote('This image has a different aspect ratio. The full image is centered with extra paper around it.');
  else if(tin.image&&tin.kind==='wrap'&&tin.image.naturalWidth<2000&&!/\.svg$/i.test(tin.filename))artNote('Check the small text closely. Your label has fewer than 2000 pixels across.');
  else if(tin.image)artNote('Artwork placed on tin '+(chosen+1)+'.');
  else artNote('');
}
function choose(index){
  chosen=index;
  const tin=current();
  pressed($('tin-a'),chosen===0);pressed($('tin-b'),chosen===1);
  desk.putImageData(tin.texture,0,0);
  setMode();
  rotate(tin.angle);
}
function remake(){
  makeTexture(chosen);
  setMode();
  request();
}
function layout(paired){
  pair=paired;
  pressed($('pair'),paired);pressed($('one'),!paired);
  request();
}
function event(id,name,action){$(id).addEventListener(name,action)}
function click(id,action){event(id,'click',action)}
click('one',()=>layout(false));
click('pair',()=>layout(true));
click('tin-a',()=>choose(0));
click('tin-b',()=>choose(1));
click('front',()=>rotate(0));
click('back',()=>rotate(180));
event('angle','input',()=>rotate(+$('angle').value));
event('size','input',()=>{current().scale=+$('size').value;remake()});
event('kind','change',()=>{current().kind=$('kind').value;remake()});
event('paper','input',()=>{current().paper=$('paper').value;remake()});
event('guides','change',()=>{$('guide').hidden=!$('guides').checked;syncGuide()});
for(const b of all('[data-ground]')){
  b.addEventListener('click',()=>{
    ground=b.dataset.ground;
    for(const item of all('[data-ground]'))pressed(item,item===b);
    request();
  });
}
new ResizeObserver(syncGuide).observe(flat);
event('scene','pointerdown',e=>{
  if(!e.isPrimary||e.button!==0)return;
  const r=scene.getBoundingClientRect();
  if(pair)choose(e.clientX<r.left+r.width*.52?0:1);
  drag={previous:e.clientX,angle:current().angle,scale:520/r.width,id:e.pointerId};
  scene.setPointerCapture(e.pointerId);
});
event('scene','pointermove',e=>{
  if(!drag||e.pointerId!==drag.id)return;
  drag.angle-=(e.clientX-drag.previous)*drag.scale;
  drag.previous=e.clientX;
  const next=((drag.angle+180)%360+360)%360-180;
  rotate(next);
});
event('scene','lostpointercapture',()=>{drag=null});
click('pick',()=>$('file').click());
let upload=0;
event('file','change',async()=>{
  const file=$('file').files[0];
  $('file').value='';
  if(!file)return;
  if(!/^image\/(png|jpeg|webp|svg\+xml)$/.test(file.type)){
    artNote('Choose an SVG, PNG, JPEG or WebP image.');return;
  }
  const token=++upload,index=chosen;
  document.body.dataset.upload='reading';
  const image=new Image(),url=URL.createObjectURL(file);
  try{
    image.src=url;
    await image.decode();
    if(token!==upload||index!==chosen)return;
    if(!image.naturalWidth||!image.naturalHeight)throw new Error('Missing dimensions');
    // Test canvas readback on an isolated surface before replacing an active texture.
    const scratch=document.createElement('canvas').getContext('2d');
    scratch.drawImage(image,0,0,2,2);
    scratch.getImageData(0,0,2,2);
    tins[index]={...tins[index],image,filename:file.name,angle:0};
    makeTexture(index);
    choose(index);
    document.body.dataset.upload='ready';
  }catch{
    document.body.dataset.upload='error';
    artNote('The file could not be read. Try an outlined SVG with a viewBox or a PNG.');
  }finally{URL.revokeObjectURL(url)}
});
click('restore',()=>{
  upload++;
  tins[chosen]=initial();
  makeTexture(chosen);
  choose(chosen);
});
function save(canvas,name){
  return new Promise((resolve,reject)=>canvas.toBlob(blob=>{
    if(!blob){reject(new Error('PNG unavailable'));return}
    const a=document.createElement('a');
    a.href=URL.createObjectURL(blob);
    a.download=name+'.png';
    document.body.append(a);a.click();a.remove();
    setTimeout(()=>URL.revokeObjectURL(a.href),30000);
    resolve();
  },'image/png'));
}
click('save-label',async()=>{
  try{await save(flat,'aura-label-'+(chosen+1))}
  catch{artNote('Could not create the label PNG. Check the artwork and try again.')}
});
click('save-scene',async()=>{
  const b=$('save-scene');
  b.disabled=true;status('Rendering 2250 × 1800…');
  try{
    await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
    const large=WrapScene.build(2250,pair,ground);
    const canvas=document.createElement('canvas');
    canvas.width=large.width;canvas.height=large.height;
    preview(large,canvas.getContext('2d',{alpha:false}));
    await save(canvas,'aura-'+(pair?'pair':'tin-'+(chosen+1))+'-'+ground);
    status('PNG prepared. Your editable original is unchanged.');
  }catch{status('Could not create the scene PNG. Try the latest desktop browser.')}
  finally{b.disabled=false}
});
try{
  await document.fonts.load('735 108px Bricolage');
  status('');
}catch{status('The demo font could not load. Keep the folder together for the intended lettering.')}
makeTexture(1);
makeTexture(0);
choose(0);
})();
