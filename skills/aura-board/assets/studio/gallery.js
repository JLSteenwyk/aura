/* The same portable gallery is used by the canvas editor and for custom Aura proofs.
   The manifest supplies labels and relative paths only. No rendering code or inputs ship. */
(() => {
  'use strict';
  const esc = (value) =>
    String(value).replace(
      /[&<>"']/g,
      (k) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[k]
    );
  function controls() {
    const links = Array.from(document.querySelectorAll('a[data-kind]'));
    const select = document.querySelector('select'),
      image = document.querySelector('#hero');
    const full = document.querySelector('#full'),
      go = document.querySelector('#go');
    const desc = document.querySelector('#description');
    function activate(i) {
      const a = links[i] || links[0];
      for (const link of links) link.removeAttribute('aria-current');
      a.setAttribute('aria-current', 'true');
      select.selectedIndex = links.indexOf(a);
      image.src = go.href = full.href = a.href;
      image.alt = desc.value = a.dataset.alt;
      go.setAttribute('aria-label', 'Open PNG · ' + a.innerText.replace(/\s+/g, ' ') + ' in a new tab');
      document.querySelector('#file').textContent = a.getAttribute('href').split('/').at(-1);
      document.querySelector('#caption').hidden = !desc.value;
      document.querySelector('#copy').textContent = 'Copy text';
    }
    links.forEach((link, i) =>
      link.addEventListener('click', (e) => {
        if (e.button || e.metaKey || e.shiftKey || e.ctrlKey || e.altKey) return;
        e.preventDefault();
        activate(i);
      })
    );
    select.onchange = () => activate(select.selectedIndex);
    document.querySelector('#copy').onclick = async (e) => {
      const btn = e.currentTarget;
      try {
        await navigator.clipboard.writeText(desc.value);
        btn.textContent = 'Copied';
      } catch {
        desc.focus();
        desc.select();
        btn.textContent = 'Selected · copy now';
      }
    };
    activate(0);
  }
  function gallery({ name, note = '', files }) {
    if (!name || !Array.isArray(files) || !files.length)
      throw Error('Give the gallery a name and at least one image.');
    const rows = files.map((item) => {
      if (!/^(?:[a-z0-9][a-z0-9_-]*\/)?[a-z0-9][a-z0-9_-]*\.png$/i.test(item.file))
        throw Error('Use plain relative PNG names in the gallery.');
      const text = esc(item.title);
      const dims = Number(item.width) + ' × ' + Number(item.height);
      return { ...item, text, dims, alt: esc(item.alt || item.title) };
    });
    const isPanel = (r) => r.kind === 'panel';
    const primary = rows.filter((r) => !isPanel(r)),
      panels = rows.filter(isPanel);
    if (!primary.length) primary.push(...panels.splice(0));
    const first = primary[0];
    const nav = primary
      .map(
        (r, i) =>
          `<a href="${r.file}" data-kind="layout" data-alt="${r.alt}" ${i === 0 ? 'aria-current="true"' : ''}><span>${r.text}</span><small>${r.dims}</small></a>`
      )
      .join('');
    const thumbs = panels
      .map(
        (r) =>
          `<a data-kind="panel" data-alt="${r.alt}" href="${r.file}"><img alt="" src="${r.file}">${r.text}</a>`
      )
      .join('');
    const list = [...primary, ...panels].map((r) => `<option>${r.text} · ${r.dims}</option>`).join('');
    return `<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>${esc(name)} · Identity study</title>
<style>
:root{font:16px/1.46 "Helvetica Neue",Arial,sans-serif;background:#f3f3f1;color:#171819}
*{box-sizing:border-box}body,h1,figure,p{margin:0}main{display:grid;grid-template-columns:minmax(266px,324px) minmax(0,1fr);grid-template-areas:"title art" "nav art" "panels art" "note art";min-height:100svh;align-content:center;column-gap:5vw;padding:35px 4.4vw;margin:auto;max-width:1680px}
h1{font-size:clamp(32px,3.2vw,54px);font-weight:550;letter-spacing:-.05em;line-height:1.04;overflow-wrap:anywhere}
h2,header span{display:block;font-size:12px;letter-spacing:.09em;text-transform:uppercase;font-weight:500;color:#555957;margin:0 0 14px}
a{color:inherit;text-decoration:none}a:hover,button:hover{color:#5036af}a:focus-visible,button:focus-visible,select:focus-visible,textarea:focus-visible{outline:3px solid #6048bf;outline-offset:4px}
header{grid-area:title;align-self:end}
.controls{grid-area:nav;padding:24px 0 20px;align-self:center}
nav{max-height:50svh;overflow:auto;border-top:1px solid #c4c4c2}
nav a{display:flex;align-items:center;gap:9px;justify-content:space-between;padding:11px 2px;border-bottom:1px solid #c4c4c2;overflow-wrap:anywhere}
nav a:before{content:"";width:11px;height:11px;border-radius:50%;border:1px solid #7b7d7c;flex:none}
nav a[aria-current]:before{background:#191a1b;box-shadow:inset 0 0 0 2px #f3f3f1;border-color:#191a1b}
nav small{margin-left:auto;flex:none;font-size:13px;color:#525253;font-variant-numeric:tabular-nums}
[aria-current]{font-weight:650}
#go{display:flex;gap:10px;justify-content:space-between;background:#171819;color:white;border-radius:4px;padding:12px 15px;margin-top:19px;font-size:15px}
#go:hover{background:#493391}
figure{grid-area:art;align-self:center;min-width:0;display:grid;justify-items:center;align-items:center}
#full{width:fit-content;max-width:100%;cursor:zoom-in}
#hero{width:auto;max-width:100%;height:auto;max-height:calc(100svh - 112px);display:block;box-shadow:0 1px 3px #14182529,0 12px 32px #14182520}
figcaption{font:12px ui-monospace,monospace;color:#60605f;padding-top:14px;overflow-wrap:anywhere;min-width:0;max-width:100%}
select{display:none}
section{grid-area:panels;align-self:center}
.thumbs{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}
.thumbs a{display:grid;gap:5px;font-size:13px;overflow-wrap:anywhere}
.thumbs img{display:block;width:100%;outline:1px solid #0002;outline-offset:-1px}
.thumbs [aria-current] img{outline:2px solid #4531a7;outline-offset:2px}
footer{grid-area:note;align-self:start;font-size:14px;color:#505153;overflow-wrap:anywhere}
footer p{margin:18px 0}
summary{cursor:pointer;font-weight:530}details{margin-top:12px}
textarea{display:block;width:100%;margin-top:8px;font:14px/1.4 Arial,sans-serif;color:#404044;padding:8px}
button{color:#342675;background:none;border:0;font:inherit;padding:7px 0;cursor:pointer}
@media(max-width:860px){
main{grid-template-columns:minmax(0,1fr);grid-template-areas:"title" "nav" "art" "panels" "note";align-content:start;max-width:740px;padding:20px 4vw 36px}
nav{display:none}header span{margin-bottom:8px}#hero{max-height:none;width:100%}.controls{display:flex;gap:9px;padding:16px 0}
select{display:block;flex:1;border:1px solid #b9b9b7;min-width:0;color:inherit;font:500 14px Arial,sans-serif;background:white;padding:0 6px;border-radius:4px}
#go{margin:0;font-size:13px;padding:12px 10px}section{margin-top:24px}figcaption{font-size:11px}
}
</style></head><body><main>
<header><span>Identity study</span><h1>${esc(name)}</h1></header>
<div class="controls"><nav aria-label="Layouts">${nav}</nav><select aria-label="Image">${list}</select><a id="go" href="${first.file}" target="_blank" rel="noopener">Open PNG <span aria-hidden="true">↗</span></a></div>
<figure><a id="full" href="${first.file}" target="_blank" rel="noopener"><img id="hero" alt="${first.alt}" src="${first.file}"></a><figcaption id="file"></figcaption></figure>
${thumbs ? '<section><h2>Individual panels</h2><div class="thumbs">' + thumbs + '</div></section>' : ''}
<footer><p>${esc(note)}</p><details id="caption"><summary>Image description</summary><textarea id="description" aria-label="Image description" rows="5" readonly></textarea><button id="copy">Copy text</button></details></footer>
</main><script>(${controls.toString()})();</script></body></html>`;
  }
  window.AuraGallery = gallery;
})();
