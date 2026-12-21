(() => {
  'use strict';
  const $ = (id) => document.getElementById(id);
  const P = AuraProject,
    B = AuraBoard;
  const make = (tag, txt, cn) => {
    const e = document.createElement(tag);
    if (txt !== undefined) e.textContent = txt;
    if (cn) e.className = cn;
    return e;
  };
  const button = (txt, on, cn) => {
    const btn = make('button', txt, cn);
    btn.onclick = on;
    return btn;
  };
  const input = (kind, label) => {
    const el = make('input');
    el.type = kind;
    el.setAttribute('aria-label', label);
    return el;
  };
  let state,
    prior = [],
    next = [],
    pending = 0,
    group = '',
    mode = 'portrait',
    phone = false,
    noteTimer,
    review,
    rendered;
  let epoch = 0;
  function notify(text) {
    clearTimeout(noteTimer);
    const el = $('status');
    el.hidden = !text;
    el.textContent = text;
    noteTimer = setTimeout(() => (el.hidden = true), 5200);
  }
  const message = (err) => notify(err?.message || String(err));
  function download(data, name) {
    const a = make('a');
    a.download = name;
    a.href = URL.createObjectURL(data);
    document.body.append(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 60000);
  }
  function change(value, buttonGroup = '') {
    if (!state) return;
    epoch++;
    const now = performance.now();
    if (!buttonGroup || group !== buttonGroup || now - pending > 900) {
      prior.push(state);
      if (prior.length > 32) prior.shift();
    }
    pending = now;
    group = buttonGroup;
    next = [];
    state = { ...state, value };
    queue();
  }
  function field(key, value, collect = false) {
    const v = { ...state.value, [key]: value };
    if (key === 'name' && value !== state.value.name && state.value.mark) {
      v.mark = false;
      $('mark').checked = false;
    }
    change(v, collect ? key : '');
  }
  function record() {
    const original = state.value;
    return {
      ...original,
      assets: { ...original.assets },
      colors: original.colors.map((v) => ({ ...v })),
      focus: { ...original.focus },
    };
  }
  async function load(value, reset = false) {
    const id = ++epoch;
    const fresh = await P.prepare(value, state);
    if (id !== epoch) throw Error('A newer edit was kept. Try opening the file again.');
    if (state) {
      prior.push(state);
      if (prior.length > 32) prior.shift();
    }
    next = [];
    group = '';
    state = P.use(fresh, state);
    if (reset) {
      mode = 'portrait';
      phone = false;
      $('sources').hidden = true;
      $('records').replaceChildren();
      tab('copy');
    }
    sync();
    draw();
  }
  function step(undo) {
    const source = undo ? prior : next;
    if (!source.length) return;
    ++epoch;
    (undo ? next : prior).push(state);
    state = P.use(source.pop(), state);
    group = '';
    sync();
    draw();
  }
  function tab(id) {
    document.querySelectorAll('[data-tab]').forEach((btn) => {
      const selected = btn.dataset.tab === id;
      btn.setAttribute('aria-pressed', selected);
      $(btn.dataset.tab).hidden = !selected;
    });
    document.querySelector('.scroll').scrollTop = 0;
  }
  // Some engines sample only a few source pixels when a full board becomes a thumbnail.
  // Halve it in stages so fine linework and small type stay visible. Keep exports untouched.
  function downsample(source, display) {
    let current = source;
    while (current.width > 2 * display.width && current.height > 2 * display.height) {
      const step = AuraDraw.canvas(current.width / 2, current.height / 2);
      const ctx = step.getContext('2d', { alpha: false });
      ctx.imageSmoothingEnabled = true;
      ctx.drawImage(current, 0, 0, step.width, step.height);
      if (current !== source) current.width = current.height = 1;
      current = step;
    }
    const ctx = display.getContext('2d', { alpha: false });
    ctx.imageSmoothingEnabled = true;
    ctx.imageSmoothingQuality = 'high';
    ctx.drawImage(current, 0, 0, display.width, display.height);
    if (current !== source) current.width = current.height = 1;
  }
  function fit() {
    if (!rendered) return;
    const stage = $('stage'),
      el = rendered;
    const scale = Math.min(
      stage.clientWidth / el.width,
      stage.clientHeight / el.height,
      phone ? 360 / el.width : 1
    );
    const w = Math.floor(el.width * scale);
    $('sheet').style.width = w + 'px';
    $('sheet').style.height = Math.round((w * el.height) / el.width) + 'px';
    const display = $('art'),
      dpr = Math.min(devicePixelRatio || 1, 3);
    display.width = Math.max(1, Math.round(w * dpr));
    display.height = Math.max(1, Math.round(((w * el.height) / el.width) * dpr));
    downsample(el, display);
    $('size').textContent = review?.each
      ? review.count + ' images · ' + review.each.join(' × ') + (phone ? ' / ' + w + ' px' : '')
      : el.width + ' × ' + el.height + (phone ? '   /   ' + w + ' px view' : ' px');
  }
  function summary() {
    const v = state.value;
    const label = v.name || 'Untitled';
    if (mode === 'compare')
      return 'Three directions for ' + label + ' on a matched poster and small card.';
    return (
      label +
      ' · ' +
      P.styles[v.style].name +
      ' · ' +
      (v.headline || '').replace(/\s+/g, ' ') +
      '. ' +
      v.colors.map((c) => c.name + ' ' + c.hex).join(', ') +
      '.'
    );
  }
  let scheduled = 0;
  function queue() {
    if (!scheduled) scheduled = requestAnimationFrame(draw);
  }
  function draw() {
    cancelAnimationFrame(scheduled);
    scheduled = 0;
    if (!state) return;
    const v = state.value;
    const comparing = mode === 'compare';
    $('format').querySelector('[value="cover"]').textContent =
      v.object === 'record' ? 'Sleeve · 1200 × 1200' : 'Print artwork · 1029 × 1374';
    $('format').querySelector('[value="ticket"]').textContent =
      v.object === 'record' ? 'Small card · 1380 × 600' : 'Small card · 1292 × 628';
    $('format').hidden = comparing;
    $('chooseStudies').hidden = !comparing;
    if (!comparing) $('format').value = mode;
    $('compare').setAttribute('aria-pressed', comparing);
    $('single').setAttribute('aria-pressed', !comparing);
    $('phoneView').setAttribute('aria-pressed', phone);
    $('undo').disabled = !prior.length;
    $('redo').disabled = !next.length;
    $('number').textContent = String(v.seed).padStart(2, '0');
    $('overtone').hidden = !(v.name === 'Overtone' && v.mark);
    $('seed').disabled = !!v.assets.visual;
    $('seed').closest('.variation').hidden = !!v.assets.visual;
    $('second').textContent = v.emphasis.trim() ? 'Accent' : 'Text';
    $('caption').textContent = v.assets.visual
      ? 'Hero artwork replaces the illustration. Use Artwork to choose how it fits.'
      : P.styles[v.style].description;
    $('object').disabled = !!v.assets.print;
    $('custom-note').textContent = v.assets.print
      ? 'The supplied mockup replaces this scene.'
      : 'Use Artwork to replace the mockup with your own image.';
    $('mark').disabled = !!v.assets.logo || v.name !== 'Overtone';
    $('mark-note').hidden = $('mark').disabled;
    $('mark').parentElement.hidden = $('mark').disabled;
    if (v.assets.logo && v.mark) $('mark').checked = false;
    const result = ['pair', 'four'].includes(mode)
      ? AuraExport.arrangement(state, mode, rendered)
      : B.draw(state, mode, v.style, rendered);
    rendered = result.surface;
    document
      .querySelector('main')
      .classList.toggle('landscape', rendered.width / rendered.height > 1.32);
    $('art').setAttribute('aria-label', summary());
    review = result.report;
    for (const [i, r] of P.routes.entries()) {
      const el = $('route-' + r);
      el.setAttribute('aria-pressed', !comparing && r === v.style);
      const c = el.querySelector('canvas').getContext('2d', { alpha: false });
      AuraArt.poster(
        c,
        AuraDraw.design(state, r, { width: 480, issues: new Set(), text: [] }),
        480,
        300,
        true
      );
    }
    if (!v.name.trim()) review.issues.unshift('Add a brand name.');
    if (!v.headline.trim()) review.issues.unshift('Add a headline.');

    const count = review.issues.length;
    $('checks').classList.toggle('issue', count > 0);
    $('checks').querySelector('span').textContent = count ? count + ' to review' : 'Reading check';
    fit();
  }
  function sync() {
    const v = state.value;
    for (const k of [...Object.keys(P.fields), 'object', 'paper', 'seed']) $(k).value = v[k];
    $('mark').checked = v.mark;
    for (const k of ['display', 'text']) {
      const select = $(k);
      select.replaceChildren();
      for (const key of Object.keys(P.faces)) select.add(new Option(key, key));
      if (v.assets[k]) select.add(new Option(v.assets[k].family, 'custom'));
      select.value = v.assets[k] ? 'custom' : v[k];
    }
    for (const [i, col] of v.colors.entries()) {
      $('pick' + i).value = col.hex;
      $('hex' + i).value = col.hex;
      $('hex' + i).removeAttribute('aria-invalid');
      $('color' + i).value = col.name;
    }
    slots();
  }
  function setColor(i, key, val) {
    const v = record();
    v.colors[i][key] = val;
    if (key === 'hex') {
      $('pick' + i).value = val;
      $('hex' + i).value = val;
      $('hex' + i).removeAttribute('aria-invalid');
    }
    change(v, key + i);
  }
  function colors() {
    for (const [i, role] of ['Ink', 'Paper', 'Accent', 'Tint'].entries()) {
      const row = make('div', undefined, 'color');
      const picker = input('color', role + ' swatch');
      picker.id = 'pick' + i;
      picker.title = role;
      picker.oninput = () => setColor(i, 'hex', picker.value.toUpperCase());
      const name = input('text', role + ' label');
      name.id = 'color' + i;
      name.maxLength = 24;
      name.oninput = () => setColor(i, 'name', name.value);
      const hex = input('text', role + ' hex');
      hex.id = 'hex' + i;
      hex.maxLength = 7;
      hex.oninput = () => {
        const val = hex.value.replace(/^#/, '');
        if (/^[a-f\d]{6}$/i.test(val)) setColor(i, 'hex', '#' + val.toUpperCase());
        else hex.setAttribute('aria-invalid', 'true');
      };
      hex.onchange = () => {
        if (hex.hasAttribute('aria-invalid')) {
          hex.value = state.value.colors[i].hex;
          hex.removeAttribute('aria-invalid');
          notify('Use six hexadecimal digits. The last valid color was kept.');
        }
      };
      row.append(picker, name, hex);
      $('colors').append(row);
    }
  }
  function slots() {
    const area = $('assets');
    area.replaceChildren();
    for (const [k, title] of Object.entries(P.slots)) {
      const file = state.value.assets[k],
        font = ['display', 'text'].includes(k);
      const slot = make('div', undefined, 'asset'),
        row = make('div', undefined, 'row');
      const add = input('file', title);
      add.accept = font ? '.woff2,.woff,.otf,.ttf' : 'image/png,image/jpeg,image/svg+xml,image/webp';
      add.id = 'file-' + k;
      add.hidden = true;
      const go = button(file ? 'Replace' : 'Choose', () => add.click(), 'outline');
      go.setAttribute('aria-label', (file ? 'Replace ' : 'Choose ') + title);
      row.append(make('h3', title), go);
      add.onchange = async () => {
        const pick = add.files[0];
        if (!pick) return;
        const id = epoch;
        try {
          const selected = await P.readFile(k, pick);
          if (epoch !== id) throw Error('Try placing the file again after your last edit.');
          const v = record();
          v.assets[k] = selected;
          await load(v);
          notify('Placed ' + pick.name);
          $('file-' + k)
            .closest('.asset')
            .querySelector('button')
            .focus();
        } catch (e) {
          add.value = '';
          message(e);
        }
      };
      slot.append(row, add);
      if (file) {
        slot.append(make('span', file.name, 'file'));
        if (font) {
          const family = input('text', title + ' name');
          family.maxLength = 72;
          family.value = file.family;
          family.placeholder = 'Typeface label';
          family.onchange = async () => {
            const v = record();
            v.assets[k] = { ...file, family: family.value.trim() || file.family };
            try {
              await load(v);
            } catch (e) {
              message(e);
            }
          };
          slot.append(family);
        }
        if (!font) {
          const alt = input('text', title + ' image description');
          alt.maxLength = 320;
          alt.value = file.alt || '';
          alt.placeholder = 'Public image description';
          alt.oninput = () => {
            const v = record();
            v.assets[k] = { ...v.assets[k], alt: alt.value };
            change(v, 'alt-' + k);
          };
          slot.append(alt);
        }
        if (k === 'visual') {
          const fit = make('select');
          fit.setAttribute('aria-label', 'Hero artwork fit');
          fit.add(new Option('Fill the crop', 'cover'));
          fit.add(new Option('Show full artwork', 'contain'));
          fit.value = state.value.artFit;
          fit.onchange = () => {
            field('artFit', fit.value);
            slots();
            $('file-visual').closest('.asset').querySelector('select').focus();
          };
          slot.append(fit);
        }
        if (
          Object.hasOwn(state.value.focus, k) &&
          !(k === 'visual' && state.value.artFit === 'contain')
        ) {
          for (const [j, axis] of ['Horizontal', 'Vertical'].entries()) {
            const slider = input('range', title + ' ' + axis.toLowerCase() + ' focus');
            slider.id = 'focus-' + k + j;
            slider.min = 0;
            slider.max = 100;
            slider.value = state.value.focus[k][j];
            const label = make('label', axis + ' focus');
            label.htmlFor = slider.id;
            slider.oninput = () => {
              const v = record();
              const pair = [...v.focus[k]];
              pair[j] = +slider.value;
              v.focus[k] = pair;
              change(v, slider.id);
            };
            slot.append(label, slider);
          }
        }
        const remove = button(
          'Remove',
          async () => {
            const v = record();
            delete v.assets[k];
            try {
              await load(v);
              $('file-' + k)
                .closest('.asset')
                .querySelector('button')
                .focus();
            } catch (e) {
              message(e);
            }
          },
          'minor'
        );
        remove.setAttribute('aria-label', 'Remove ' + title);
        slot.append(remove);
      }
      area.append(slot);
    }
  }

  function evidence(raw) {
    const data = AuraSignals.collect(raw);
    const el = $('records');
    el.replaceChildren(
      make(
        'p',
        'Observed values are candidates. Pick a role, then a color. Open a row for the source and context.',
        'hint'
      )
    );
    for (const [i, s] of data.sources.entries())
      el.append(make('p', i + 1 + '  ·  ' + s.name + ' ' + s.date, 'hint'));
    data.warnings.forEach((w) => el.append(make('p', w, 'hint')));
    function byView(rows, key) {
      const found = new Map();
      for (const row of rows) {
        const id = row.source + ' ' + key(row);
        const current = found.get(id);
        if (current) current.views.add(row.view);
        else found.set(id, { ...row, views: new Set([row.view]) });
      }
      return found;
    }
    const samples = byView(
      [...data.headlines].sort((a, b) => Number(!!b.emphasis) - Number(!!a.emphasis)),
      (h) => h.text
    );
    if (samples.size) {
      const lines = make('details');
      lines.append(make('summary', 'Headlines and accents · ' + samples.size));
      lines.append(
        make('p', 'Check the wording against the original. A captured line may be shortened.', 'hint')
      );
      for (const h of samples.values()) {
        if (!h.text) continue;
        const item = make('div', undefined, 'line-sample');
        item.append(make('p', h.text));
        item.append(
          make(
            'p',
            h.source +
              1 +
              ' · ' +
              [...h.views].join(' + ') +
              (h.emphasis ? ' · Accent “' + h.emphasis + '”' : ''),
            'hint'
          )
        );
        if (!h.cut && h.text.length <= 90) {
          const btn = button(
            'Use headline',
            () => {
              const v = record();
              v.headline = h.text;
              v.emphasis = h.emphasis || '';
              change(v);
              sync();
              $('evidenceBox').close();
              tab('copy');
              $('headline').focus();
              notify(
                h.emphasis
                  ? 'Headline applied. Choose the verified accent face under Palette.'
                  : 'Headline applied. Check it against the source.'
              );
            },
            'outline'
          );
          btn.setAttribute('aria-label', 'Use headline · ' + h.text);
          item.append(btn);
        }
        lines.append(item);
      }
      el.append(lines);
    }
    const artwork = byView(data.images, (v) => v.hint || v.locator || v.label);
    if (artwork.size) {
      const images = make('details');
      images.append(make('summary', 'Logo and artwork clues · ' + artwork.size));
      images.append(
        make(
          'p',
          'Check the logo, rights and page location. Load an authorized original in Artwork. No images are downloaded by this review.',
          'hint'
        )
      );
      const unnamed = make('details');
      unnamed.append(make('summary', 'Unlabeled inline artwork'));
      for (const art of artwork.values()) {
        const parent = art.label || art.hint ? images : unnamed;
        parent.append(
          make(
            'p',
            art.source + 1 + ' · ' + [...art.views].join(' + ') + ' · ' + (art.label || art.kind),
            'hint'
          )
        );
        parent.append(make('p', art.hint || art.locator || 'Inline artwork', 'source-url'));
      }
      if (unnamed.childElementCount > 1) images.append(unnamed);
      el.append(images);
    }
    if (data.colors.length) el.append(make('h3', 'Colors'));
    const row = make('div', undefined, 'row');
    const role = make('select');
    role.setAttribute('aria-label', 'Assign color to');
    const current = () => {
      role.replaceChildren();
      state.value.colors.forEach((color, i) => role.add(new Option(i + 1 + ' · ' + color.name, i)));
    };
    current();
    row.append(make('h3', 'Apply to'), role);
    if (data.colors.length) el.append(row);
    function trace(item) {
      const more = make('details');
      more.append(
        make(
          'summary',
          item.roles.join(', ') + ' · ' + item.pages + (item.pages > 1 ? ' sources' : ' source')
        )
      );
      for (const evidence of item.evidence) {
        const { source, view, attr, example, role, complex, face, line, weight, size, glyphs } =
          evidence;
        more.append(
          make(
            'p',
            [
              source + 1,
              view,
              role,
              attr,
              face,
              size,
              weight,
              evidence.fontStyle,
              glyphs ? glyphs + ' of ' + evidence.sampleGlyphs + ' glyphs' : '',
              example,
              line,
              complex ? 'Check layers' : '',
              evidence.locator,
            ]
              .filter(Boolean)
              .join(' · '),
            'hint'
          )
        );
      }
      return more;
    }
    for (const item of data.colors) {
      const chip = make('i', undefined, 'chip');
      chip.style.background = item.value;
      const btn = button(
        item.value,
        () => {
          const n = +role.value;
          group = '';
          setColor(n, 'hex', item.value);
          $('evidenceBox').close();
          notify('Applied ' + item.value + ' to color ' + (n + 1) + '. Update its label if needed.');
        },
        'minor'
      );
      btn.prepend(chip);
      el.append(btn);
      if (item.caution) el.append(make('p', item.caution, 'hint'));
      el.append(trace(item));
    }
    el.append(
      make('h3', 'Type evidence'),
      make(
        'p',
        'A font name is a lead. Load a permitted face in Artwork to use it. Inspect fallback fonts and spacing glyphs.',
        'hint'
      )
    );
    for (const item of data.families) {
      el.append(make('p', item.value));
      if (item.caution) el.append(make('p', item.caution, 'hint'));
      el.append(trace(item));
    }
    $('sources').hidden = false;
    $('sources').onclick = () => {
      $('evidenceBox').scrollTop = 0;
      current();
      $('evidenceBox').showModal();
    };
    $('evidenceBox').showModal();
  }
  function check() {
    const el = $('notes');
    el.replaceChildren(
      make(
        'p',
        'These are review prompts. Estimates use a 360 px wide preview, an 8 px label guide and an 11 px headline guide. Inspect the rendered lettering and imagery too.',
        'hint'
      )
    );
    if (review.utilityInks.length)
      el.append(
        make(
          'p',
          'For contrast, some lettering uses ' +
            review.utilityInks.join(' and ') +
            ' outside the four swatches.',
          'hint'
        )
      );
    const list = make('ul');
    for (const note of review.issues) list.append(make('li', note));
    el.append(list);
    if (review.text.length) {
      const table = make('table');
      const header = make('tr');
      for (const col of ['Sample', 'At 360', 'Contrast']) header.append(make('th', col));
      table.append(header);
      for (const t of review.text) {
        const row = make('tr');
        [
          t.label,
          t.at360 + ' px',
          t.contrast === null ? 'Inspect' : t.contrast.toFixed(2) + '∶1',
        ].forEach((x) => row.append(make('td', x)));
        table.append(row);
      }
      el.append(table);
    }
    el.append(
      make(
        'p',
        'Contrast is measured on selected solid pairs before any texture. Uploaded images, mockup text, ornamental elements and type inside the screen need visual review.',
        'hint'
      )
    );
    $('proof').showModal();
  }
  async function output(which) {
    const snap = state,
      kind = mode;
    $('download').close();
    $('export').disabled = true;
    const id = P.slug(snap.value.name);
    try {
      if (which === 'png') {
        const { surface } = B.draw(snap, kind);
        const data = await AuraExport.png(surface);
        download(data, id + '-' + kind + '-' + surface.width + 'x' + surface.height + '.png');
        notify('PNG ready · ' + surface.width + ' × ' + surface.height);
      } else {
        notify('Building ' + which + '…');
        const entries = await AuraExport.package(snap, which);
        download(await AuraExport.zip(entries), id + '-' + which + '.zip');
        notify('ZIP ready. Extract it to open the viewer.');
      }
    } catch (e) {
      message(e);
    } finally {
      $('export').disabled = false;
    }
  }
  function options() {
    const v = state.value;
    if (!v.name.trim() || !v.headline.trim()) {
      notify('Add a brand name and headline before exporting.');
      tab('copy');
      return;
    }
    const el = $('options');
    el.replaceChildren();
    $('export-text').textContent =
      (mode === 'compare' ? 'Matched directions' : P.styles[v.style].name) +
      ' · ' +
      v.name +
      (review.issues.length ? ' · ' + review.issues.length + ' items to review' : '');
    const opt = (key, label, more) => {
      const btn = button(label, () => output(key));
      btn.dataset.export = key;
      btn.append(make('small', more));
      el.append(btn);
    };
    if (review.each) {
      opt(
        mode,
        mode === 'pair' ? 'Matched pair' : 'Four images',
        review.count + ' × ' + review.each.join(' × ')
      );
      $('download').showModal();
      return;
    }
    opt('png', 'Current image', [review.width, review.height].join(' × ') + ' PNG');
    if (mode === 'compare') opt('directions', 'Directions', 'Comparison + 3 proofs');
    else {
      opt('standard', 'Identity board', 'Portrait + master + 6 panels');
      opt('boards', 'All layouts', '4 layouts + 6 panels');
      opt('pair', 'Matched pair', '2 × 1200 × 1350');
      opt('four', 'Four images', '4 × 1600 × 900');
    }
    $('download').showModal();
  }
  async function open(input, action) {
    const files = Array.from(input.files);
    if (!files.length) return;
    try {
      await action(files);
    } catch (e) {
      message(e);
    } finally {
      input.value = '';
    }
  }
  async function studies(files) {
    if (files.length < 2 || files.length > 3)
      throw Error('Choose two or three saved projects together.');
    const states = await Promise.all(files.map(async (file) => P.prepare(await P.json(file))));
    return showStudies(
      states,
      states.map((s) => P.styles[s.value.style].name)
    );
  }
  async function tryDemo() {
    const states = await Promise.all(Object.values(AuraDemo).map((v) => P.prepare(v)));
    return showStudies(states, Object.keys(AuraDemo));
  }
  function showStudies(states, labels) {
    if (new Set(labels).size !== labels.length)
      labels.forEach((_, i) => (labels[i] = 'Study ' + (i + 1)));
    AuraExport.matched(states, labels);
    const dialog = $('round'),
      choices = $('round-choices'),
      save = $('round-download'),
      note = $('round-note');
    states.forEach((s) => P.use(s));
    const group = states.map((s, i) => {
      const key = String.fromCharCode(65 + i),
        el = make('div', undefined, 'round-option');
      const name = input('text', 'Direction ' + key + ' name');
      name.value = labels[i];
      name.maxLength = 32;
      name.oninput = () => {
        labels[i] = name.value.trim();
        paint(selected, name);
      };
      const choose = button(
        'Open ' + key,
        () => {
          dialog.close();
          load(s.value, true).catch(message);
        },
        'outline'
      );
      el.append(name, choose);
      return el;
    });
    choices.replaceChildren(...group);
    const views = $('round-views');
    let selected = -1;
    const tabs = ['All', ...states.map((_, i) => String.fromCharCode(65 + i))].map((key, i) => {
      const tab = button(key, () => paint(i - 1));
      tab.setAttribute('aria-label', i ? 'View ' + key : 'All directions');
      return tab;
    });
    views.replaceChildren(...tabs);
    let proof;
    const stage = $('round-art');
    const preview = AuraDraw.canvas(1, 1);
    preview.setAttribute('role', 'img');
    stage.replaceChildren(preview);
    // Fit to the actual stage, including after controls or labels wrap.
    function resize() {
      if (!proof) return;
      const room = stage.clientWidth,
        height = stage.clientHeight;
      if (!room || !height) return;
      const { surface } = proof;
      const ratio = surface.width / surface.height;
      const w = Math.min(room, Math.floor(height * ratio));
      preview.style.width = w + 'px';
      choices.style.setProperty('--proof-width', w + 'px');
      preview.width = Math.round(w * Math.min(devicePixelRatio || 1, 3));
      preview.height = Math.round(preview.width / ratio);
      downsample(surface, preview);
    }
    const refresh = new ResizeObserver(resize);
    function paint(target, edited) {
      try {
        AuraExport.matched(states, labels);
        for (const input of choices.querySelectorAll('[aria-invalid]')) {
          input.removeAttribute('aria-invalid');
          input.removeAttribute('aria-describedby');
        }
        const changed = !proof || selected !== target;
        if (changed) {
          const next = target < 0 ? B.compare(states, labels) : B.draw(states[target], 'direction');
          if (proof) proof.surface.width = proof.surface.height = 1;
          proof = next;
          selected = target;
          tabs.forEach((t, i) => t.setAttribute('aria-pressed', selected === i - 1));
          group.forEach((option, i) => (option.hidden = selected >= 0 && selected !== i));
        } else if (edited && selected < 0) {
          proof.rename(labels);
        }
        preview.setAttribute(
          'aria-label',
          states[0].value.name +
            ' comparison. ' +
            (selected < 0 ? labels.join(', ') : labels[selected]) +
            '. ' +
            states[0].value.headline
        );
        const help = 'Rename a direction or open it to edit the board.';
        note.classList.remove('problem');
        if (note.textContent !== help) note.textContent = help;
        save.disabled = false;
        if (changed || (edited && selected < 0)) resize();
      } catch (e) {
        if (edited) {
          edited.setAttribute('aria-invalid', 'true');
          edited.setAttribute('aria-describedby', note.id);
        } else {
          choices.querySelector('[aria-invalid]')?.focus();
        }
        note.classList.add('problem');
        note.textContent = e.message;
        save.disabled = true;
      }
    }
    dialog.showModal();
    paint(-1);
    refresh.observe(stage);
    let busy = false;
    dialog.oncancel = (e) => {
      if (busy) e.preventDefault();
    };
    dialog.onclose = () => {
      for (const s of states)
        for (const asset of Object.values(s.assets))
          if (asset.face) document.fonts.delete(asset.face);
      refresh.disconnect();
      if (proof) proof.surface.width = proof.surface.height = 1;
      stage.replaceChildren();
      choices.replaceChildren();
      views.replaceChildren();
      save.onclick = dialog.onclose = dialog.oncancel = null;
    };
    save.onclick = async () => {
      const controls = dialog.querySelectorAll('button,input');
      controls.forEach((el) => (el.disabled = true));
      busy = true;
      note.classList.remove('problem');
      note.textContent = 'Preparing proofs…';
      try {
        const entries = await AuraExport.studyPack(states, labels);
        download(await AuraExport.zip(entries), P.slug(states[0].value.name) + '-directions.zip');
        note.textContent = 'ZIP ready. Extract it to open the viewer.';
      } catch (e) {
        note.classList.add('problem');
        note.textContent = e.message;
      } finally {
        busy = false;
        controls.forEach((el) => (el.disabled = false));
      }
    };
  }
  async function start() {
    const tabs = document.querySelectorAll('[data-tab]');
    tabs.forEach((btn) => (btn.onclick = () => tab(btn.dataset.tab)));
    for (const k of Object.keys(P.fields)) $(k).oninput = () => field(k, $(k).value, true);
    for (const k of ['object', 'paper']) $(k).onchange = () => field(k, $(k).value);
    for (const k of ['display', 'text'])
      $(k).onchange = async () => {
        if ($(k).value === 'custom') return;
        const v = record();
        delete v.assets[k];
        v[k] = $(k).value;
        try {
          await load(v);
        } catch (e) {
          message(e);
        }
      };
    $('mark').onchange = () => field('mark', $('mark').checked);
    $('seed').oninput = () => field('seed', +$('seed').value, true);
    for (const [i, r] of P.routes.entries()) {
      const b = button(
        '',
        () => {
          if (state.value.style !== r) field('style', r);
          if (mode === 'compare') mode = $('format').value;
          draw();
        },
        'route'
      );
      b.id = 'route-' + r;
      b.dataset.style = r;
      const thumb = AuraDraw.canvas(480, 300);
      thumb.setAttribute('aria-hidden', 'true');
      b.append(thumb, make('span', String.fromCharCode(65 + i) + ' · ' + P.styles[r].name));
      $('routes').append(b);
    }
    colors();
    const setMode = (kind) => {
      mode = kind;
      draw();
    };
    $('single').onclick = () => setMode($('format').value);
    $('compare').onclick = () => setMode('compare');
    $('format').onchange = () => setMode($('format').value);
    $('phoneView').onclick = () => {
      phone = !phone;
      draw();
    };
    $('checks').onclick = check;
    $('fresh').onclick = () =>
      load(P.templates(false), true)
        .then(() => $('name').focus())
        .catch(message);
    $('demo').onclick = () => load(P.templates(true), true).catch(message);
    $('undo').onclick = () => step(true);
    $('redo').onclick = () => step(false);
    document.addEventListener('keydown', (e) => {
      if (
        (e.metaKey || e.ctrlKey) &&
        e.key.toLowerCase() === 'z' &&
        !e.target.closest('input,textarea,select,dialog')
      ) {
        e.preventDefault();
        step(!e.shiftKey);
      }
    });
    $('open').onclick = () => $('load').click();
    $('load').onchange = () => open($('load'), async (files) => load(await P.json(files[0]), true));
    $('overtone').onclick = () => tryDemo().catch(message);
    $('chooseStudies').onclick = () => $('studyFiles').click();
    $('studyFiles').onchange = () => open($('studyFiles'), studies);
    $('import').onclick = () => $('evidence').click();
    $('evidence').onchange = () =>
      open($('evidence'), async (files) => {
        if (files.length > 12 || files.reduce((n, f) => n + f.size, 0) > P.projectLimit)
          throw Error('Use up to 12 files, 48 MiB in total.');
        evidence(await Promise.all(files.map(P.json)));
      });
    document
      .querySelectorAll('dialog .close')
      .forEach((b) => (b.onclick = () => b.closest('dialog').close()));
    $('export').onclick = options;
    $('save').onclick = () => {
      try {
        const value = P.validate(state.value);
        const file = new Blob([JSON.stringify(value, null, 2) + '\n'], { type: 'application/json' });
        download(file, P.slug(value.name) + '.aura.json');
        notify('Project saved with its original artwork and fonts. Reopen it with Open.');
      } catch (e) {
        message(e);
      }
    };
    await load(P.templates(true));
    if (location.hash === '#overtone') await tryDemo();
    new ResizeObserver(fit).observe($('stage'));
    document.documentElement.dataset.ready = 'true';
  }
  window.auraReady = start();
  window.auraReady.catch(message);
})();
