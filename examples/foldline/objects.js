// One source for the physical pieces and their flat proofs.
{
  const pieces = {
    cover: `<div class="zine">
    <div class="row"><img src="art/foldline.svg" alt="Foldline"><span>01</span></div>
    <h2>Ink <em>notes</em></h2>
    <div class="flower-art"></div>
  </div>`,
    card: `<div class="sample"><div class="radials"></div></div>`,
    ticket: `<div class="ticket">
    <div class="row"><img src="art/mark-reverse.svg" alt="Foldline"><span class="label">Studio 4</span></div>
    <h2>Open press</h2>
    <div class="row info"><span>Saturday</span><span>10:30</span></div>
    <div class="number label">Nº 018</div>
  </div>`,
  }
  for (const mount of document.querySelectorAll('[data-piece]')) {
    const t = document.createElement('template')
    t.innerHTML=pieces[mount.dataset.piece]
    mount.replaceWith(t.content)
  }
}
