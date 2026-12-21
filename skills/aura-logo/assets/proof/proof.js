"use strict";
// Fit the whole input, including the artist's built-in clear space.
const $ = (key, where = document) => where.querySelector(key);
const each = key => Array.from(document.querySelectorAll(key));
const panels = [];
const levels = [16, 24, 32, 64];
const field = $("#color"), size = $("#size"), msg = $("#msg");
let loading = false;

function create(id) {
  const card = $("#card").content.firstElementChild.cloneNode(true);
  card.id = "slot-" + id;
  $("h2", card).id = "title-" + id;
  card.setAttribute("aria-labelledby", "title-" + id);
  $(".flag", card).textContent = id;
  const file = $("input", card);
  file.id = "file-" + id;
  file.setAttribute("aria-label", "Image " + id);
  const choose = $(".choose", card), clear = $(".clear", card);
  choose.setAttribute("aria-label", "Choose file for " + id);
  clear.setAttribute("aria-label", "Clear " + id);
  const row = {card, id, art:null};
  choose.onclick = () => file.click();
  file.onchange = async () => {
    const picked = file.files[0];
    file.value = "";
    if (!picked || loading) return;
    await work(async () => {
      if (!/\.(?:png|webp|jpe?g|svg)$/i.test(picked.name)) throw Error("Use a static SVG, PNG, JPEG or WebP.");
      const src = URL.createObjectURL(picked);
      try {
        const image = await load(src);
        for (const other of panels) if (other.art?.demo) assign(other, null);
        assign(row, {src, image, name:picked.name});
        return "Showing local files. Change either version or the surface. The PNG omits filenames.";
      } catch (error) {
        URL.revokeObjectURL(src);
        throw error;
      }
    });
  };
  clear.onclick = () => {
    assign(row, null);
    choose.focus();
    msg.textContent = "Slot " + id + " cleared.";
    refresh();
  };
  $("#cards").append(card);
  panels.push(row);
}

function assign(row, art) {
  if (row.art && !row.art.demo) URL.revokeObjectURL(row.art.src);
  row.art = art;
  $(".filename",row.card).textContent = art?.name || "Empty";
  $(".filled",row.card).hidden = !art;
  $(".blank",row.card).hidden = !!art;
  row.card.dataset.filled = String(Boolean(art));
  $(".clear",row.card).disabled = !art;
  const strip = $(".strip",row.card);
  strip.replaceChildren();
  if (!art) {
    for (const c of row.card.querySelectorAll("canvas")) {c.width = c.height = 1;c.removeAttribute("aria-label");}
    return;
  }
  for (const n of levels) {
    const fig = document.createElement("figure"), cap = document.createElement("figcaption");
    const box = document.createElement("div"), img = new Image(n,n);
    box.className = "well";
    img.alt = art.name + " in a " + n + " CSS pixel square";
    img.src = art.src;
    box.append(img);
    cap.textContent = n + " px";
    fig.append(box,cap);
    strip.append(fig);
  }
}

async function load(src) {
  const image = new Image();
  image.src = src;
  try {
    await image.decode();
    if (!image.naturalWidth || !image.naturalHeight) throw Error();
    const trial = raster(image,16);
    trial.getContext("2d").getImageData(0,0,1,1);
  } catch {
    throw Error("The image could not be read. Check the original or try a static PNG.");
  }
  return image;
}

async function work(job) {
  if (loading) return;
  loading = true;
  document.body.dataset.ready = "false";
  for (const b of each(".choose,.clear,#save,#demo,#name")) b.disabled = true;
  try {
    msg.textContent = await job();
    document.body.dataset.result = "ok";
  } catch (e) {
    msg.textContent = e.message;
    document.body.dataset.result = "error";
  } finally {
    loading = false;
    for (const b of each(".choose,#demo,#name")) b.disabled = false;
    for (const row of panels) $(".clear",row.card).disabled = !row.art;
    refresh();
    document.body.dataset.ready = "true";
  }
}

function demo(name) {
  return work(async () => {
    const keys = name ? ["foldline","mark-small"] : ["mark","mark-small"];
    const images = await Promise.all(keys.map(k=>load(sampleArt[k])));
    for (const [i,key] of keys.entries()) assign(panels[i], {
      src:sampleArt[key], image:images[i], demo:true, name:[name ? "Full signature" : "Standard F","Small F"][i]
    });
    size.value = 16;
    field.value = "#fff5df";
    return name ? "Foldline example. Where does the name stop being legible?" : "Foldline example. Choosing your own file replaces the demo pair.";
  });
}

function raster(image,n,canvas=document.createElement("canvas")) {
  canvas.width = canvas.height = n;
  const ctx = canvas.getContext("2d");
  const k = n / Math.max(image.naturalWidth,image.naturalHeight);
  const w = image.naturalWidth*k, h = image.naturalHeight*k;
  ctx.imageSmoothingEnabled = true;
  ctx.imageSmoothingQuality = "high";
  ctx.drawImage(image,(n-w)/2,(n-h)/2,w,h);
  return canvas;
}

function refresh() {
  const n = Number(size.value);
  $("#size-label").textContent = n + " px";
  $("#color-label").textContent = field.value.toUpperCase();
  document.documentElement.style.setProperty("--ground", field.value);
  for (const b of each("[data-paper]")) b.setAttribute("aria-pressed", String(b.dataset.paper===field.value));
  for (const b of each("[data-size]")) b.setAttribute("aria-pressed", String(Number(b.dataset.size)===n));
  for (const {art,card} of panels) {
    if (!art) continue;
    const actual = raster(art.image,n,$(".actual",card));
    const zoom = $(".zoom",card), box = zoom.parentElement;
    const factor = Math.max(1,Math.floor(Math.min(box.clientHeight-10,box.clientWidth-10,208)/n));
    zoom.width = zoom.height = n * factor;
    const ctx = zoom.getContext("2d");
    ctx.imageSmoothingEnabled = false;
    ctx.drawImage(actual,0,0,zoom.width,zoom.height);
    for (const canvas of [actual,zoom]) {
      const label = n + " px  /  " + (canvas === actual ? "1× raster" : factor + "× view");
      canvas.closest("figure").querySelector("figcaption").textContent = label;
      canvas.setAttribute("aria-label",art.name+" · "+label);
    }
  }
  $("#save").disabled = loading || !panels.some(r=>r.art);
}

async function download() {
  await document.fonts.ready;
  const n = Number(size.value), paper = field.value;
  const active = panels.filter(r=>r.art);
  if (!active.length) return;
  const canvas = document.createElement("canvas");
  canvas.width = 1040;
  canvas.height = 158 + active.length*356;
  const ctx = canvas.getContext("2d");
  ctx.fillStyle = "#f8f6ef";
  ctx.fillRect(0,0,canvas.width,canvas.height);
  function text(t,x,y,pt=14) {
    ctx.fillStyle = "#241e32";
    ctx.font = pt > 18 ? "570 "+pt+"px Bricolage,Arial,sans-serif" : pt+"px monospace";
    const width = ctx.measureText(t).width;
    const left = x - width*({start:0,left:0,center:0.5,right:1}[ctx.textAlign] || 0);
    if (left < 20 || left+width > canvas.width-20) throw Error("Text is wider than the output. Check your browser fonts.");
    ctx.fillText(t,x,y);
  }
  text("Aura   /   Logo proof",40,56,31);
  ctx.textAlign = "right";
  text("1× RASTER    /    "+paper.toUpperCase()+"    /    "+n+" PX TEST",996,51);
  ctx.textAlign = "start";
  active.forEach(({id,art},i)=>{
    const y = 86+i*356;
    const factor = Math.floor(256/n);
    text(id,42,y+146,28);
    ctx.fillStyle = paper;
    ctx.fillRect(92,y,904,286);
    for (const [j,v] of [...levels,n,n].entries()) {
      const b = raster(art.image,v), span = j===5 ? factor*n : v;
      const x = [144,232,324,432,606,832][j];
      ctx.imageSmoothingEnabled = false;
      ctx.drawImage(b,x-Math.floor(span/2),y+143-Math.floor(span/2),span,span);
      ctx.textAlign = "center";
      text(v+" px"+(j===5 ? " · "+factor+"× view" : j===4 ? " · test" : ""),x,y+311);
      ctx.textAlign = "start";
    }
  });
  text("Read at 100%. Compare the supplied masters on the intended device before setting a minimum.",40,canvas.height-38,15);
  const png = await new Promise((ok)=>canvas.toBlob(ok,"image/png"));
  if (!png) throw Error("Could not export the proof.");
  const link = document.createElement("a");
  link.download = "logo-proof-"+n+"px.png";
  link.href = URL.createObjectURL(png);
  link.click();
  setTimeout(()=>URL.revokeObjectURL(link.href),10000);
  return "Saved the raster test and its magnified view. Check the live images separately.";
}

create("A");
create("B");
for (const b of each("[data-paper]")) {
  b.style.backgroundColor = b.dataset.paper;
  b.onclick = () => { field.value = b.dataset.paper; refresh(); };
}
for (const b of each("[data-size]")) b.onclick = () => {size.value=b.dataset.size;refresh();};
field.oninput = size.oninput = refresh;
$("#demo").onclick = () => demo(false);
$("#name").onclick = () => demo(true);
$("#save").onclick = () => work(download);
window.addEventListener("resize",refresh);
demo(false);
