async ({ render, wait }) => {
  const frame = () => new Promise(resolve => requestAnimationFrame(resolve));
  const delay = ms => new Promise(resolve => setTimeout(resolve, ms));
  const intersects = element => {
    const b = element.getBoundingClientRect();
    return b.bottom > 0 && b.top < innerHeight && b.right > 0 && b.left < innerWidth;
  };
  if (render) for (const im of document.images) im.loading = 'eager';
  await frame();
  const start = performance.now();
  let stable = 0;
  let previous = '';
  while (performance.now() - start < wait && (stable < 3 || (!render && performance.now() - start < 950))) {
    const targets = [...document.images].filter(im => render || intersects(im));
    let done = false;
    await Promise.race([
      Promise.allSettled([document.fonts.ready, ...targets.map(im => im.decode())]).then(() => done=true),
      delay(450)
    ]);
    await delay(100);
    const signature = JSON.stringify([document.body.scrollHeight, document.fonts.status, document.body.innerText.length,
      ...targets.map(im => [im.currentSrc, im.naturalWidth, Math.round(im.getBoundingClientRect().top)])]);
    stable = done && previous === signature ? stable + 1 : 0;
    previous = signature;
  }
  await frame();
  return {stable:stable>=3,
    missingImages:[...document.images].filter(im=>(render || intersects(im)) && !im.naturalWidth)
      .map(im => (im.currentSrc || im.src || im.alt || 'no source').split('?')[0].slice(0,180)),
    failedFonts:[...document.fonts].filter(f=>['error','loading'].includes(f.status)).map(f=>f.family),
    loadedFonts:[...document.fonts].filter(f=>f.status==='loaded').map(f=>[f.family,f.weight,f.style]).slice(0,64)};
}
