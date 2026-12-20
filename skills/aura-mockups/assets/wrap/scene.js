/* Daymark / Aura. Orthographic camera looking down on cylindrical paper wraps.
   The label is unrolled once around the surface. The seam faces away at 0 degrees.
   The floor, contact shadows, rounded bands and lid are rendered independently. */
(function(){
'use strict';
const {sqrt,pow,exp,sin,cos,asin,atan2,floor,round,abs,min,max,PI}=Math;
const tau=2*PI,H=PI,base=.054,top=base+H,cap=top+.222;
const pitch=.237, ca=cos(pitch),sa=sin(pitch), slope=sa/ca;
const clamp=x=>max(0,min(x,1)), sq=x=>x*x;
const bell=(d,w)=>exp(-sq(d/w));
const palettes={
  chalk:[[213,206,191],[255,248,232]],
  mist:[[176,181,200],[222,227,247]],
  moss:[[142,157,142],[214,225,202]],
  apricot:[[225,172,150],[250,218,183]]
};
function build(width,pair=true,palette='chalk'){
  const height=round(width*.8);
  const size=width*height,scene=new ImageData(width,height);
  const cans=pair?[[-.89,.79],[.94,-.74]]:[[0,0]];
  const scale=(pair?5.93:5.59)/width;
  const map=new Int8Array(size);
  const u=new Float32Array(size), v=new Float32Array(size), light=new Float32Array(size),glaze=new Float32Array(size);
  const pixels=scene.data;
  const [low,high]=palettes[palette];
  let seed=52983422;
  function random(){seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed/4294967296}
  const grain=()=>random()+random()+random()-1.5;
  const horizon=1.645;
  const floorAt=(x,z)=>{
    let ao=0,shadow=0;
    for(const center of cans){
      const dx=x-center[0],dz=z-center[1];
      const d=max(0,sqrt(dx*dx+dz*dz)-.983);
      ao+=.45*exp(-d*28)+.25*exp(-d*4.7)+.13*exp(-d*1.35);
      // Ray toward a large source above camera left. Widen the penumbra with height.
      const t=max(0,min(cap*.937,dx*.81-dz*.586));
      const projected=sqrt(sq(dx-t*.81)+sq(dz+t*.586));
      const f=.105+t*.245;
      const weight=(1-.15*t)*(1-clamp((projected-1)/f*.5+.5));
      shadow=max(shadow,weight);
    }
    const fill=1.03-.143*x+.036*z+.021*sin(1.7*x+1.15*z);
    const warm=clamp(fill-.37);
    const q=.76+.19*fill+.055*sin(.53*z+.24*x)+(x+z)*.006;
    const dim=max(.19,1-ao-.31*shadow);
    const tint=grain()*5+.32*sin(x*1155-z*341);
    return [0,1,2].map(i=>((1-warm)*low[i]+warm*high[i])*dim*q*(1-shadow*(2-i)*.022)+tint);
  };
  function topMetal(dx,dz,r,back){
    // Brushed lid with a raised rim and a pressed inset ring.
    const angle=atan2(dz,dx), shine=.5+.5*cos(angle*2-.86);
    let L=188+30*shine-15*dx+13*dz+8*cos(angle*4+.2)+5*sin(r*1460)+grain()*9;
    L+=41*bell(r-.977,.013)-61*bell(r-.956,.009)+27*bell(r-.935,.01);
    L-=19*bell(r-.802,.013);
    L+=(26-43*dz)*bell(r-.816,.012)+(16*dx-9)*bell(r-.792,.012);
    L-=16*bell(r-.996,.005);
    if(back)L-=4;
    return [L+5,L+3,L-1];
  }
  function sideMetal(nx,nz,y,back){
    const profile=123+22*nz+40*bell(nx+.71,.19)+67*bell(nx+.49,.16)-50*bell(nx+.12,.2)+22*bell(nx-.19,.22)-51*bell(nx-.62,.165)+83*bell(nx-.9,.085);
    const low=y<base, d=low?y:cap-y;
    let L=profile+grain()*11+sin(y*1753)*4+sin(y*407)*2;
    L+=65*bell(d-.006,.006)-35*bell(d-.035,.009)+12*bell(d-.047,.007);
    if(!low){
      L+=29*bell(d-.018,.016)-26*bell(d-.181,.006)+27*bell(d-.195,.008)-76*bell(d-.219,.007);
      if(back)L-=15*bell(nx+.89,.15);
    }else L=L*.84-24+22*bell(y-.034,.011)-39*bell(y-.049,.006);
    L*=1-.35*bell(abs(nx)-1,.016);
    return [L+9,L+4,L-2];
  }
  for(let py=0,k=0;py<height;++py){
    const sy=(height/2-py-.5)*scale+horizon;
    for(let px=0;px<width;++px,++k){
      const x=(px+.5-width/2)*scale;
      let rgb=null;
      for(let i=0;i<cans.length;i++){
        const [cx,cz]=cans[i], dx=x-cx;
        if(abs(dx)>1.012)continue;
        const zcap=(ca*cap-sy)/sa-cz, rr=dx*dx+zcap*zcap;
        if(rr<1.012*1.012){
          rgb=topMetal(dx,zcap,sqrt(rr),i);
          break;
        }
        const zrim=sqrt(max(0,1.012*1.012-dx*dx));
        const rimHeight=(sy+(cz+zrim)*sa)/ca;
        if(rimHeight>=top&&rimHeight<=cap){
          rgb=sideMetal(dx/1.012,zrim/1.012,rimHeight,i);
          break;
        }
        if(abs(dx)>1)continue;
        const dz=sqrt(max(0,1-dx*dx)),y=(sy+(cz+dz)*sa)/ca;
        if(y<0||y>top)continue;
        if(y<base){
          rgb=sideMetal(dx,dz,y,i);
          break;
        }
        const surfaceLight=clamp(-dx*.8+dz*.61);
        let strength=.586+.421*pow(surfaceLight,.75)+.084*dz+.067*bell(dx-.85,.21);
        const noise=grain();
        const reflection=6*bell(dx+.61,.18)+24*bell(dx-.91,.087)+12*bell(dx+.91,.09)+2.9*noise;
        strength*=1-.27*exp(-.5*sq((y-top)/.038))-.105*exp(-.5*sq((y-base)/.102))-.06*bell(abs(dx)-.99,.021);
        strength+=.013*noise;
        if(i===1){
          strength*=1-.23*bell(dx+.897,.38)*clamp((top-y)/.52);
        }
        map[k]=i+1;
        u[k]=.5+asin(dx)/tau;
        v[k]=1-(y-base)/H;
        light[k]=strength;
        glaze[k]=reflection;
        break;
      }
      if(map[k])continue;
      if(!rgb)rgb=floorAt(x,-sy/sa);
      pixels[k*4]=rgb[0];pixels[k*4+1]=rgb[1];pixels[k*4+2]=rgb[2];pixels[k*4+3]=255;
    }
  }
  function paint(labels,angles){
    for(let k=0;k<size;k++){
      if(!map[k])continue;
      const a=map[k]-1,tex=labels[a],W=tex.width,H=tex.height;
      const un=u[k]+angles[a]/360;
      const x=(un-floor(un))*W-.5,y=min(H-1,max(0,v[k]*H-.5));
      const X=floor(x),Y=floor(y),dx=x-X,dy=y-Y;
      const x0=X>=0?X:W-1,x1=X+1===W?0:X+1;
      const y0=Y*W,y1=min(Y+1,H-1)*W;
      const b=(x0+y0)*4,c=(x1+y0)*4,d=(x0+y1)*4,e=(x1+y1)*4;
      const data=tex.data;
      let f=light[k],g=glaze[k];
      const seam=un-round(un);
      if(abs(seam)<.003)f*=1-.19*bell(seam-.0009,.00072)+.08*bell(seam+.0009,.0011);
      for(let j=0;j<3;j++){
        const upper=data[b+j]+dx*(data[c+j]-data[b+j]);
        const lower=data[d+j]+dx*(data[e+j]-data[d+j]);
        pixels[k*4+j]=f*(upper+(lower-upper)*dy)+g;
      }
      pixels[k*4+3]=255;
    }
    return scene;
  }
  return {paint,width,height};
}
window.WrapScene={build};
})();
