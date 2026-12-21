(() => {
  const $ = s => document.querySelector(s);
  const all = s => [...document.querySelectorAll(s)];
  const menu = $('#menu');
  menu.hidden = false;
  const toggle = open => {
    menu.setAttribute('aria-expanded', String(open));
    $('#nav').classList.toggle('open', open);
  };
  menu.onclick = () => toggle(menu.getAttribute('aria-expanded') !== 'true');
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape' && $('#nav').classList.contains('open')) {
      toggle(false);
      menu.focus();
    }
  });
  document.addEventListener('click', e => {
    if (!menu.contains(e.target)) toggle(false);
  });
  const tones = all('.tone');
  if (tones.length) {
    $('.optics figcaption').hidden = false;
    tones.forEach((button,i) => button.onclick = () => {
      const color = button.dataset.color;
      document.body.dataset.tone = color;
      const halo = $('#halo');
      halo.src = 'brand/' + color + '.webp';
      halo.alt = 'Aura’s rounded triangular mark drawn in ' + button.dataset.description + ' light';
      $('#palette').textContent = '0' + (i+1) + ' / ' + button.getAttribute('aria-label');
      tones.forEach(t => t.setAttribute('aria-pressed', String(t === button)));
    });
  }
  for (const b of all('[data-copy]')) {
    b.hidden = false;
    const label = b.querySelector('span');
    const original = label.textContent;
    let timer;
    b.onclick = async () => {
      const target = document.getElementById(b.dataset.copy);
      try {
        await navigator.clipboard.writeText(target.textContent.trim());
        label.textContent = 'Copied';
      } catch {
        const range = document.createRange();
        range.selectNodeContents(target);
        const sel = window.getSelection();
        sel.removeAllRanges();
        sel.addRange(range);
        label.textContent = 'Selected · copy manually';
      }
      clearTimeout(timer);
      timer = setTimeout(() => label.textContent = original, 2600);
    };
  }
  if ($('.assistants')) {
    const prompt = $('#try');
    const [name, ...words] = prompt.textContent.split(' ');
    const task = words.join(' ');
    const formats = [prompt.textContent, '/' + name.slice(1) + ' ' + task,
      'Use the ' + name.slice(1) + ' skill. ' + task];
    const buttons = all('.assistants button');
    $('.assistants').hidden = false;
    buttons.forEach((b, i) => b.onclick = () => {
      buttons.forEach(item => item.setAttribute('aria-pressed', String(item === b)));
      prompt.textContent = formats[i];
    });
  }
  if (!$('#search')) return;
  $('.filter').hidden = false;
  const phases = all('.phases button');
  const entries = all('.catalog a');
  const input = $('#search');
  const params = new URLSearchParams(location.search);
  input.value = params.get('q') || '';
  let phase = phases.find(b => b.textContent === params.get('phase')) || phases[0];
  function filter() {
    const q = input.value.toLowerCase().trim().split(/\s+/);
    phases.forEach(b => b.setAttribute('aria-pressed', String(b === phase)));
    for (const a of entries) {
      const words = [a.textContent, a.dataset.phase, a.dataset.tags].join(' ').toLowerCase();
      a.hidden = (phase !== phases[0] && a.dataset.phase !== phase.textContent) || !q.every(w => words.includes(w));
    }
    const count = entries.filter(a => !a.hidden).length;
    $('#count').textContent = count + (count === 1 ? ' skill' : ' skills');
    $('#nothing').hidden = count !== 0;
    const next = new URL(location.href);
    next.search = '';
    if (input.value) next.searchParams.set('q',input.value);
    if (phase !== phases[0]) next.searchParams.set('phase',phase.textContent);
    if (location.protocol !== 'file:') history.replaceState(null,'',next);
  }
  phases.forEach(b => b.onclick = () => {phase = b; filter();});
  input.oninput = filter;
  $('#nothing button').onclick = () => {input.value='';phase=phases[0];filter();input.focus();};
  filter();
})();
