/* Original light studies for Aura. No imported texture or image. */
function makeAura(canvas,style,side=850){
  canvas.width=canvas.height=side
  const c=canvas.getContext('2d')
  const {sin,cos,PI,sqrt,exp,abs,pow,min,max,atan2}=Math, tau=PI*2
  let seed=33861
  function rng(){seed=16807*seed%2147483647;return seed/2147483647}
  const clip=x=>x>1?1:x<0?0:x
  const bell=t=>exp(-t*t)
  const bg=[248,246,239]
  const palettes=[
    [[254,241,144],[251,137,33],[254,67,42],[232,23,110],[169,25,209],[84,31,225],[53,49,236],[25,90,248],[72,144,255],[171,180,255],[252,231,250]],
    [[235,255,145],[160,242,48],[48,191,106],[4,154,153],[15,74,148],[56,28,149],[114,60,178],[194,113,181],[254,185,143],[255,248,149]],
    [[255,236,180],[255,180,43],[250,65,19],[189,25,29],[117,24,56],[77,27,77],[144,44,132],[248,85,138],[255,167,156],[255,215,194]]
  ]
  const palette=palettes[style]
  const pixels=c.createImageData(side,side)
  const img=pixels.data
  let offset=0
  for(let y=0;y<side;y++) for(let x=0;x<side;x++){
    let xx=x/side*2-1,yy=y/side*2-1
    const a=atan2(yy,xx),d=sqrt(xx*xx+yy*yy),t=a+PI*.5
    // A deformed ring of dispersion. Use a slightly triangular aperture for the A.
    const w=style===0?.081*cos(t*3-.075)-.02*cos(t*2-.2):style===1?.04*sin(t*3-.4)+.065*sin(t*2):.071*cos(t*2-.5)+.031*sin(4*t)
    const outer=.80+w+.026*cos(t-2.7)
    const inner=.319+.039*cos(t*3+.01)+.010*sin(2*t)
    let z=(d-inner)/(outer-inner), p=z*.82+.18*sin(t+.2)
    let arc=1.5*sin(t+.55)
    const twist=.13*sin(t*2-.76)+.083*sin(t*3+.6)
    const u=z+twist
    const v=z+.139*sin(2*t+.7)
    let smooth=clip(.5+.65*cos(t+.46)-.27*z+.12*cos(3*t-2*z))
    let f=clip(.5+.401*cos(t-.26)+.24*(z-.5)+.16*sin(2*t-3*z))
    let caustic=.08*sin(26*u+arc-.48*cos(23*v))+.12*cos(13*u-arc)+.028*sin(50*p-5*t)
    let fine=.025*sin(170*v-16*t)+.016*cos(380*u+10*arc)
    let intensity= .65+.325*cos(6*u-2*t)+.26*cos(8*v+arc)+caustic+fine
    let shadow=clip(.55-intensity)*clip((z+.04)*5)*clip((1.13-z)*4)
    let light=clip(intensity-.59)*.55+.78*bell((v-.25-.09*cos(2*t))/.10)+.62*bell((u-.76)/.069)
    f=clip(f*.91+.05-.11*cos(5*z-3*t)+.11*caustic-.014*cos(59*p))
    let index=min(palette.length-2,Math.floor(f*(palette.length-1))),fac=f*(palette.length-1)-index
    let grain=19*(rng()+rng()+rng()-1.5)
    let b=clip(z<.5?bell(min(0,z)/(.1+.14*smooth)):bell(max(0,z-1)/(.05+.17*(1-smooth))))
    const edge=clip(min(z,1-z)*125+.65)
    const o=clip(.69*edge+.33*b)
    const shine=clip(light*.70+.76*bell((v+.11*sin(2*t)-.35)/.014)+.48*bell((u-.65+.043*sin(4*t))/.022))
    for(let channel=0;channel<3;channel++){
      let base=palette[index][channel]*(1-fac)+palette[index+1][channel]*fac
      let lit=base+(255-base)*shine
      lit=lit*(1-clip(shadow*.97))+[21,3,148][channel]*shadow
      img[offset++]=o*(lit+grain)+(1-o)*bg[channel]
    }
    img[offset++]=255*clip((.998-max(abs(xx),abs(yy)))/.078)
  }
  c.putImageData(pixels,0,0)
  return canvas
}
