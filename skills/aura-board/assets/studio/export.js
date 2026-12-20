/* Only flattened proofs, public descriptions and the viewer are included in ZIPs. */
(() => {
  'use strict';
  const P = AuraProject,
    B = AuraBoard;
  const labels = {
    overview: 'Identity',
    portrait: 'Portrait',
    compact: 'Compact',
    wide: 'Wide',
    master: 'Master',
    compare: 'Compare',
    campaign: 'Identity',
    object: 'Physical application',
    system: 'Type and palette',
    web: 'Digital application',
    applications: 'Applications',
    cover: 'Print artwork',
    ticket: 'Small card',
  };
  const panels = B.names.map((k) => 'panel-' + k);
  const sets = {
    standard: ['portrait', 'master', ...panels],
    boards: ['portrait', 'compact', 'wide', 'master', ...panels],
    pair: ['overview', 'applications'],
    four: ['campaign', 'object', 'system', 'web'],
    directions: ['compare', ...P.routes.map((k) => 'route-' + k)],
  };
  function items(which) {
    if (Object.hasOwn(sets, which)) return sets[which];
    if (Object.hasOwn(B.formats, which)) return [which];
    throw Error('Unknown output set.');
  }
  // A 16:9 preview only. The download always contains the separate, full-resolution files.
  function arrangement(state, which, target) {
    if (!['pair', 'four'].includes(which)) throw Error('Choose the pair or four images.');
    const list = items(which),
      [w, h] = B.formats[list[0]];
    const width = 2 * w,
      height = list.length === 4 ? h * 2 : h;
    const surface = target || AuraDraw.canvas(width, height);
    if (surface.width !== width) surface.width = width;
    if (surface.height !== height) surface.height = height;
    const c = surface.getContext('2d', { alpha: false });
    const report = {
      width,
      height,
      text: [],
      issues: [],
      utilityInks: [],
      regions: [],
      each: [w, h],
      count: list.length,
    };
    for (const [i, kind] of list.entries()) {
      const piece = B.draw(state, kind);
      const x = (i % 2) * w,
        y = Math.floor(i / 2) * h;
      c.drawImage(piece.surface, x, y);
      piece.surface.width = piece.surface.height = 1;
      report.regions.push({ name: kind, x, y, width: w, height: h });
      for (const t of piece.report.text) {
        const at360 = +((t.px * 360) / width).toFixed(2);
        report.text.push({ ...t, label: i + 1 + ' · ' + t.label, at360 });
      }
      const small = piece.report.text.filter(
        (t) => (t.px * 360) / width < (t.label === 'Headline' ? 11 : 8)
      );
      if (small.length)
        report.issues.push(
          'Image ' +
            (i + 1) +
            ' has ' +
            small.length +
            ' small samples in the combined preview. Check the group and each image on its own.'
        );
      for (const note of piece.report.issues)
        if (!note.includes('360 px')) report.issues.push('Image ' + (i + 1) + ' · ' + note);
      report.utilityInks.push(...piece.report.utilityInks);
    }
    report.utilityInks = [...new Set(report.utilityInks)];
    // Indicate the seams without changing any individual output.
    AuraDraw.box(c, w - 4, 0, 8, height, '#EBEBF0');
    if (list.length === 4) AuraDraw.box(c, 0, h - 4, width, 8, '#EBEBF0');
    return { surface, report };
  }
  function describe(state, kind, route) {
    const { value: v, assets: a } = state;
    const title = v.headline.replace(/\s+/g, ' ').trim();
    const intro = v.name + '. ' + title;
    const sig = a.logo ? v.assets.logo.alt || v.name + ' signature.' : 'The ' + v.name + ' wordmark.';
    const device = a.visual ? v.assets.visual.alt || 'Supplied artwork.' : P.styles[route].description;
    const tangible = a.print
      ? v.assets.print.alt || v.name + ' physical application.'
      : v.object === 'record'
        ? 'Proposed record sleeve with a black vinyl disc.'
        : 'Proposed print cover with two stacks of cards.';
    const digital =
      a.screen || a.phone
        ? [
            a.screen && (v.assets.screen.alt || 'Desktop page.'),
            a.phone && (v.assets.phone.alt || 'Phone page.'),
          ]
            .filter(Boolean)
            .join(' ')
        : 'Proposed desktop and phone layouts.' + (v.action ? ' Action “' + v.action + '”.' : '');
    const fonts = [P.type(state, 'display').label, P.type(state, 'text').label].join(' and ') + '.';
    const inks = v.colors.map((t) => (t.name + ' ' + t.hex).trim()).join(', ') + '.';
    const about = [v.detail, v.address].filter(Boolean).join(' · ');
    const facts = {
      signature: sig,
      poster: intro + ' ' + device + ' ' + (v.detail || v.address),
      type: fonts,
      palette: inks,
      object: tangible,
      web: digital,
      overview:
        intro + ' ' + (v.detail || v.address) + ' ' + sig + ' ' + device + ' ' + fonts + ' ' + inks,
      system: fonts + ' ' + inks,
      campaign: intro + ' ' + sig + ' ' + device,
      applications: tangible + ' ' + digital,
      cover: intro + ' · Flat print artwork.',
      ticket: intro + ' · ' + (v.detail || v.address || v.name),
      direction:
        intro +
        ' · ' +
        P.styles[route].name +
        ' on a poster and small card. ' +
        device +
        ' ' +
        (v.detail || v.address),
      compare:
        intro +
        ' · Signal, Fold and Cut applied to the same poster and small card. ' +
        (v.detail || v.address),
    };
    return (
      facts[kind.replace('panel-', '')] ||
      [intro, about, sig, device, fonts, inks, tangible, digital].filter(Boolean).join(' ')
    );
  }
  function png(surface) {
    return new Promise((ok, fail) =>
      surface.toBlob(
        (blob) => (blob ? ok(blob) : fail(Error('No PNG returned by this browser.'))),
        'image/png'
      )
    );
  }
  async function render(state, id, index) {
    const v = state.value,
      root = P.slug(v.name);
    const panel = panels.indexOf(id),
      isDirection = id.startsWith('route-');
    const route = isDirection ? id.slice(6) : v.style,
      kind = isDirection ? 'direction' : id;
    const title =
      panel >= 0 ? B.panelNames[panel] : kind === 'direction' ? P.styles[route].name : labels[id];
    const { surface, report } = B.draw(state, kind, route);
    const { width, height } = surface;
    const num = String(panel >= 0 ? panel + 1 : index + 1).padStart(2, '0');
    const file =
      panel >= 0
        ? 'panels/' + num + '-' + B.names[panel] + '.png'
        : num + '-' + root + '-' + id + '-' + width + 'x' + height + '.png';
    const meta = {
      file,
      width,
      height,
      title,
      alt: describe(state, kind, route),
      kind: panel >= 0 ? 'panel' : 'layout',
    };
    const data = await png(surface);
    surface.width = 1;
    surface.height = 1;
    return { data, report, meta };
  }
  function matched(states, labels) {
    if (states.length < 2 || states.length > 3 || states.length !== labels.length)
      throw Error('Choose two or three saved projects.');
    const normalized = labels.map((s) => s.trim().toLowerCase());
    if (normalized.some((s) => !s || s.length > 32) || new Set(normalized).size !== states.length)
      throw Error('Give each project a different name, up to 32 characters.');
    const first = states[0].value;
    if (!first.name.trim() || !first.headline.trim()) throw Error('Supply a name and headline.');
    const copy = (s) => s.replace(/\s+/g, ' ').trim();
    for (const { value: v } of states.slice(1)) {
      for (const key of ['name', 'headline', 'detail', 'address', 'action']) {
        if (copy(v[key]) !== copy(first[key]))
          throw Error('Use the same ' + key + ' in each project. Line breaks may differ.');
      }
    }
  }
  async function study(states, labels, i) {
    matched(states, labels);
    const key = String.fromCharCode(64 + i);
    const state = states[i ? i - 1 : 0],
      v = state.value;
    const root = P.slug(v.name);
    const { surface, report } = i ? B.draw(state, 'direction') : B.compare(states, labels);
    const { width, height } = surface;
    const title = i ? key + ' · ' + labels[i - 1] : 'Compare';
    const alt =
      v.name +
      ' · ' +
      (i ? title : labels.join(', ')) +
      ' · ' +
      v.headline.replace(/\s+/g, ' ') +
      ' on a poster and small card.' +
      (v.detail ? ' ' + v.detail : '') +
      ' ' +
      (i
        ? v.assets.visual?.alt || P.styles[v.style].description
        : states
            .map(
              (s, j) =>
                labels[j] +
                '. ' +
                (s.value.assets.visual?.alt ||
                  (s.assets.visual ? 'Supplied artwork.' : P.styles[s.value.style].description))
            )
            .join(' '));
    const file =
      '0' +
      (i + 1) +
      '-' +
      root +
      '-' +
      (i ? key.toLowerCase() : 'compare') +
      '-' +
      width +
      'x' +
      height +
      '.png';
    const meta = { file, title, alt, width, height, kind: 'layout' };
    const data = await png(surface);
    surface.width = 1;
    surface.height = 1;
    return { meta, report, data };
  }
  async function studyPack(states, labels) {
    const files = [],
      entries = [],
      seen = [];
    for (let i = 0; i <= states.length; i++) {
      const { meta, data } = await study(states, labels, i);
      if (i) {
        const b = new Uint8Array(await data.arrayBuffer());
        if (seen.some((other) => other.length === b.length && b.every((v, j) => v === other[j])))
          throw Error('Two proofs are identical. Change the design before comparing.');
        seen.push(b);
      }
      files.push(meta);
      entries.push([meta.file, data]);
    }
    return withViewer(entries, files, states[0].value.name, true);
  }
  async function pack(state, which) {
    const files = [],
      entries = [];
    for (const [i, name] of items(which).entries()) {
      const { meta, data } = await render(state, name, i);
      files.push(meta);
      entries.push([meta.file, data]);
    }
    return withViewer(entries, files, state.value.name, which === 'directions' || which === 'compare');
  }
  function withViewer(entries, files, name, comparison) {
    const note = comparison
      ? 'Direction studies for review. No direction has been selected.'
      : 'Independent identity study. The layouts and mockups are proposals.';
    const viewer = AuraGallery({ name, note, files });
    entries.push(['index.html', new Blob([viewer], { type: 'text/html' })]);
    return entries;
  }
  // A small, uncompressed ZIP. PNGs are already compressed. Names are generated above.
  const crcTable = Array.from({ length: 256 }, (_, n) => {
    for (let i = 0; i < 8; i++) n = (n >>> 1) ^ (n & 1 ? 0xedb88320 : 0);
    return n >>> 0;
  });
  function crc32(data) {
    let sum = 0xffffffff;
    for (const value of data) sum = crcTable[(sum ^ value) & 255] ^ (sum >>> 8);
    return (sum ^ 0xffffffff) >>> 0;
  }
  function fields(...values) {
    const size = values.reduce((n, v) => n + (Array.isArray(v) ? 4 : 2), 0);
    const buffer = new ArrayBuffer(size),
      view = new DataView(buffer);
    let at = 0;
    for (const v of values) {
      if (Array.isArray(v)) {
        view.setUint32(at, v[0], true);
        at += 4;
      } else {
        view.setUint16(at, v, true);
        at += 2;
      }
    }
    return buffer;
  }
  async function zip(entries) {
    const body = [],
      directory = [];
    let offset = 0,
      length = 0;
    for (const [file, data] of entries) {
      const name = new TextEncoder().encode(file);
      const hash = crc32(new Uint8Array(await data.arrayBuffer()));
      const common = [20, 0x800, 0, 0, 33, [hash], [data.size], [data.size], name.length, 0];
      const head = fields([0x04034b50], ...common);
      const central = fields([0x02014b50], 20, ...common, 0, 0, 0, [0], [offset]);
      body.push(head, name, data);
      directory.push(central, name);
      length += central.byteLength + name.length;
      offset += head.byteLength + name.length + data.size;
    }
    const end = fields([0x06054b50], 0, 0, entries.length, entries.length, [length], [offset], 0);
    return new Blob([...body, ...directory, end], { type: 'application/zip' });
  }
  window.AuraExport = {
    items,
    describe,
    render,
    png,
    package: pack,
    zip,
    matched,
    study,
    studyPack,
    arrangement,
  };
})();
