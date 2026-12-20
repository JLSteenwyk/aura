// A deterministic repeating grain plate. Keep the original lettering sharp.
{
  const plate=document.createElement('canvas')
  plate.width=plate.height=512
  const ctx=plate.getContext('2d')
  let z=10202
  function random(){ z=(z*16807)%2147483647;return z/2147483647 }
  const im=ctx.createImageData(512,512)
  for(let i=0;i<im.data.length;i+=4){
    const v= Math.floor(random()*256)
    im.data[i]=im.data[i+1]=im.data[i+2]=v
    im.data[i+3]=255
  }
  ctx.putImageData(im,0,0)
  document.documentElement.style.setProperty('--grain','url("'+plate.toDataURL()+'")')
}
