/* Artwork for two fictional tea tins. Change lettering and paths here.
   Unwrapped coordinates are 2000 × 1000. The front is centered on x=1000. */
(function(){
'use strict';
const {sin,cos,PI}=Math;
const designs=[
  {sun:'#ff5427',sky:'#f5f381',ink:'#0b3838',water:'#1a9895',foam:'#eff3bf',title:'First Light',kind:'GREEN TEA',label:'No. 01',desc:'An early start',number:'01'},
  {sun:'#ffd870',sky:'#ff7040',ink:'#371e46',water:'#9a3561',foam:'#ffe8b4',title:'Late Sun',kind:'BLACK TEA',label:'No. 02',desc:'A slower afternoon',number:'02'}
];
function text(c,word,x,y,w,size,weight,align='center',tracking=0,mono=false){
  c.save();
  c.fillStyle=c.ink;
  c.font=mono?size+'px Menlo, Consolas, monospace':weight+' '+size+'px Bricolage, Arial, sans-serif';
  c.textAlign=align;
  c.letterSpacing=tracking+'px';
  const width=c.measureText(word).width;
  c.translate(x,y);
  if(w)c.scale(w/width,1);
  c.fillText(word,0,0);
  c.restore();
}
function wave(c,y,color,phase,height){
  c.fillStyle=color;
  c.beginPath();
  c.moveTo(0,1000);
  for(let x=0;x<=2000;x+=2){
    const t=x*PI/1000;
    const delta=height*(.74*sin(t*4+phase)+.31*cos(t*7-phase)+.11*sin(t*13-phase*.5));
    c.lineTo(x,y+delta);
  }
  c.lineTo(2000,1000);
  c.fill();
}
function seal(c,x,y,r){
  c.save();c.translate(x,y);
  c.fillStyle=c.ink;
  c.beginPath();c.arc(0,0,r,Math.PI,2*Math.PI);c.fill();
  for(let i=0;i<4;i++)c.fillRect(-r,r*(.11+i*.235),2*r,r*.12);
  c.restore();
}
function draw(label,index){
  const variant=designs[index];
  const c=label.getContext('2d',{willReadFrequently:true});
  c.save();
  c.scale(label.width/2000,label.height/1000);
  c.fillStyle=variant.sky;c.fillRect(0,0,2000,1000);
  c.ink=variant.ink;
  // A circular sun crosses the horizon at different elevations on each tin.
  const cx=index?1032:964,cy=index?527:458;
  c.fillStyle=variant.sun;
  c.beginPath();c.arc(cx,cy,145,0,PI*2);c.fill();
  wave(c,541,variant.water,index?-.76:.88,47);
  wave(c,648,variant.ink,index?-1.72:1.97,65);
  c.save();c.clip();
  // Three glints are screen-printed in the negative.
  c.fillStyle=variant.sky;
  [0,1,2].forEach(i=>{
    const x=1126+i*13,y=686+i*17;
    c.beginPath(); c.moveTo(x,y); c.bezierCurveTo(x-26,y+10,x-49,y+10,x-90+i*25,y+24);
    c.bezierCurveTo(x-40,y+19,x-8,y+2,x,y);c.fill();
  });
  c.restore();
  seal(c,1000,86,30);
  text(c,'Daymark',997,225,438,106,735,'center',-4.5);
  text(c,'LOOSE   LEAF   TEA',1000,284,241,22,630,'center',2.6,true);
  c.ink=variant.foam;
  text(c,variant.title,998,826,354,81,625,'center',-2.3);
  text(c,variant.kind,1000,887,null,25,540,'center',3.2,true);
  text(c,'60 g',1000,959,null,23,500,'center',.4,true);
  c.ink=variant.ink;
  for(const x of [404,1596]){
    c.save();
    c.translate(x,240);
    c.rotate(-Math.PI/2);
    text(c,x<1000?'SERIES  /  '+variant.number:'DAYMARK',0,0,208,26,600,'center',1.2,true);
    c.restore();
  }
  text(c,'Daymark',214,151,226,54,730,'center',-2.3);
  text(c,variant.title,213,229,195,42,535,'center',-1.4);
  text(c,variant.desc,213,276,null,23,525);
  seal(c,1805,144,54);
  text(c,variant.kind,1805,250,null,24,600,'center',2,true);
  text(c,'SERIES  /  '+variant.number,1805,294,null,21,600,'center',1.1,true);
  c.ink=variant.foam;
  for(const x of [230,1756]){
    text(c,x===230?'CONCEPT PACK':'DAYMARK',x,838,null,25,560,'center',2.1,true);
    text(c,x===230?'For review only':'Loose leaf tea',x,886,null,26,550);
  }
  c.restore();
}
window.WrapArt={draw,designs};
})();
