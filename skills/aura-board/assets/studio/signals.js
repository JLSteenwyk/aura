/* A color used on a button is a lead. Keep the page, role and state that support it. */
(() => {
  'use strict';
  const trim = (v, n = 100) => (typeof v === 'string' ? v.replace(/\s+/g, ' ').trim().slice(0, n) : '');
  const byte = (n) => n.toString(16).padStart(2, '0').toUpperCase();
  function opaque(raw) {
    const s = trim(raw);
    if (/^#[0-9a-f]{6}$/i.test(s)) return s.toUpperCase();
    const m = s.match(
      /^rgba?\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})(?:\s*,\s*1(?:\.0*)?)?\s*\)$/
    );
    return m && m.slice(1, 4).every((v) => +v < 256)
      ? '#' +
          m
            .slice(1, 4)
            .map((n) => byte(+n))
            .join('')
      : null;
  }
  function reference(raw) {
    try {
      const u = new URL(raw);
      if (['http:', 'https:'].includes(u.protocol) && !u.username && !u.password)
        return u.origin + u.pathname;
    } catch {}
    return '';
  }
  function semantic(row) {
    if (row.overlay) return 'Overlay';
    // Legacy observations predate the overlay marker. Treat familiar consent
    // controls outside the main content as leads for review, never delete them.
    if (
      row.region === 'body' &&
      /^(?:a|button|p|small)$/.test(row.tag) &&
      /^(?:we value your privacy|do not sell or share|cookie (?:policy|settings|preferences)|(?:accept|reject|manage|allow) (?:all )?cookies)\b/i.test(
        trim(row.example)
      )
    )
      return 'Possible notice';
    if (row.accentOf) return 'Accent';
    if (row.tag === 'h1') return 'Headline';
    if (row.tag === 'button' || row.role === 'button') return 'Button';
    if (['header', 'navigation', 'nav'].includes(row.region)) return 'Navigation';
    if (row.tag === 'a') return 'Link';
    if (row.tag === 'p') return 'Body';
    if (/^h[234]$/.test(row.tag) || row.role === 'heading') return 'Heading';
    if (['section', 'main', 'article', 'body'].includes(row.tag)) return 'Section';
    return 'Other';
  }
  function collect(entries) {
    if (!Array.isArray(entries) || entries.length < 1 || entries.length > 12)
      throw Error('Choose one to twelve observations or token files.');
    const sources = [],
      paints = new Map(),
      faces = new Map(),
      images = [],
      warnings = new Set(),
      headlines = [];
    function add(map, value, role, where, attr, example) {
      if (!value) return;
      const item = map.get(value) || {
        value,
        roles: new Set(),
        sources: new Set(),
        evidence: new Map(),
      };
      item.roles.add(role);
      item.sources.add(where.source);
      const key = [
        role,
        where.source,
        where.view,
        attr,
        role === 'Token' || role === 'Accent' ? where.locator : '',
      ].join(':');
      if (!item.evidence.has(key))
        item.evidence.set(key, { ...where, role, attr, example: trim(example, 72) });
      map.set(value, item);
    }
    function tokens(obj, parts, depth = 0, inherited = '') {
      if (!obj || typeof obj !== 'object' || depth > 12) return;
      const type = obj.$type || inherited;
      const value = obj.$value;
      if (value !== undefined) {
        const path = parts.join('.');
        const spot = { source: sources.length - 1, view: 'file', locator: path };
        if (type === 'color') {
          let color;
          if (typeof value === 'string') color = opaque(value);
          else if (value?.colorSpace === 'srgb' && (value.alpha ?? 1) === 1) {
            const nums = value.components;
            if (
              Array.isArray(nums) &&
              nums.length === 3 &&
              nums.every((n) => Number.isFinite(n) && n >= 0 && n <= 1)
            ) {
              color = '#' + nums.map((n) => byte(Math.round(255 * n))).join('');
              if (value.hex && opaque(value.hex) !== color)
                throw Error('The components and hex disagree for ' + path + '.');
            } else if (!nums) color = opaque(value.hex);
          }
          if (color) add(paints, color, 'Token', spot, 'value', path);
          else warnings.add('Only resolved, opaque sRGB tokens are shown.');
        } else if (type === 'fontFamily') {
          const first = Array.isArray(value) ? value[0] : value;
          if (typeof first === 'string' && !first.startsWith('{'))
            add(faces, trim(first), 'Token', spot, 'fontFamily', path);
        }
        return;
      }
      for (const [k, v] of Object.entries(obj))
        if (!k.startsWith('$')) tokens(v, [...parts, k], depth + 1, type);
    }
    for (const [source, record] of entries.entries()) {
      if (!record || typeof record !== 'object' || Array.isArray(record))
        throw Error('Choose observations.json or a resolved tokens.json.');
      if (!record.views) {
        if (record.format || record.decisions || record.brief)
          throw Error(
            'Open board projects with Open. For brand records, export resolved tokens first.'
          );
        sources.push({ name: 'Tokens ' + (source + 1), date: '' });
        tokens(record, []);
        if (![...paints.values(), ...faces.values()].some((s) => s.sources.has(source)))
          throw Error('No resolved color or family tokens found in file ' + (source + 1) + '.');
        continue;
      }
      const url = reference(record.requested || record.views?.desktop?.url);
      if (!url) throw Error('This observation has no usable page URL.');
      sources.push({ name: url, date: trim(record.captured, 10) });
      let rows = 0;
      for (const [view, info] of Object.entries(record.views)) {
        if (!['phone', 'desktop'].includes(view) || !Array.isArray(info?.samples)) continue;
        if (info.notices?.length || info.stable === false)
          warnings.add('Review load notices and captures for ' + url + '.');
        for (const row of info.samples.slice(0, 100)) {
          const styles = row?.styles;
          if (!styles) continue;
          rows++;
          const role = semantic(row),
            example = row.example;
          const spot = {
            source,
            view,
            locator: trim(row.locator, 480),
            inView: !!row.inViewport,
            complex: !!row.complexSurface,
          };
          if (role === 'Headline' && example)
            headlines.push({ ...spot, text: trim(example, 90), cut: example.length >= 90 });
          if (role === 'Accent' && row.accentOf && example) {
            const word = trim(example, 32);
            const line = trim(row.accentOf);
            if (word && !word.includes(' ') && line.includes(word))
              headlines.push({ ...spot, text: line, emphasis: word, cut: line.length >= 90 });
          }
          if (example) add(paints, opaque(styles.color), role, spot, 'text', example);
          add(paints, opaque(styles.backgroundColor), role, spot, 'fill', example);
          if (example && Array.isArray(row.glyphFonts)) {
            const totalGlyphs = row.glyphFonts.reduce(
              (n, f) => n + (Number.isInteger(f?.glyphCount) && f.glyphCount > 0 ? f.glyphCount : 0),
              0
            );
            for (const font of row.glyphFonts) {
              if (!Number.isInteger(font?.glyphCount) || font.glyphCount <= 0) continue;
              const name = trim(font?.familyName);
              if (!name) continue;
              const facts = {
                ...spot,
                face: trim(font.postScriptName),
                size: trim(styles.fontSize),
                weight: trim(styles.fontWeight),
                glyphs: font.glyphCount,
                sampleGlyphs: totalGlyphs,
                fontStyle: trim(styles.fontStyle),
              };
              if (row.accentOf) facts.line = trim(row.accentOf);
              add(faces, name, role, facts, 'rendered', example);
            }
          }
        }
        for (const art of (info.artwork || []).slice(0, 40)) {
          if (!['img', 'svg'].includes(art?.type)) continue;
          if (
            !['nav', 'navigation', 'header', 'footer'].includes(art.region) &&
            !/\b(logo|wordmark|lockup)\b/i.test(art.label || '')
          )
            continue;
          images.push({
            source,
            view,
            locator: trim(art.locator, 480),
            label: trim(art.label),
            hint: reference(art.sourceHint),
            kind: art.type,
          });
        }
      }
      if (!rows) throw Error('No desktop or phone samples in ' + url + '.');
    }
    if (
      new Set(
        sources
          .map((s) => reference(s.name))
          .filter(Boolean)
          .map((h) => new URL(h).hostname)
      ).size > 1
    )
      warnings.add('Multiple hosts. Check the subject and keep reference brands separate.');
    const priority = [
      'Token',
      'Headline',
      'Accent',
      'Button',
      'Body',
      'Heading',
      'Link',
      'Navigation',
      'Section',
      'Other',
      'Overlay',
      'Possible notice',
    ];
    function order(map) {
      return Array.from(map.values(), (v) => {
        const roles = [...v.roles].sort((a, b) => priority.indexOf(a) - priority.indexOf(b));
        const evidence = Array.from(v.evidence.values()).sort(
          (a, b) => priority.indexOf(a.role) - priority.indexOf(b.role)
        );
        const content = evidence.filter((e) => e.role !== 'Overlay' && e.role !== 'Possible notice');
        const caution = !content.length
          ? 'Only seen on a dialog or possible notice'
          : map === faces && content.every((e) => e.glyphs && e.sampleGlyphs >= 3 * e.glyphs)
            ? 'Small share of sampled glyphs. Inspect fallback.'
            : '';
        return {
          value: v.value,
          pages: v.sources.size,
          roles,
          evidence,
          ...(caution ? { caution } : {}),
        };
      }).sort(
        (a, b) =>
          Number(!!a.caution) - Number(!!b.caution) ||
          b.pages - a.pages ||
          priority.indexOf(a.roles[0]) - priority.indexOf(b.roles[0]) ||
          b.roles.length - a.roles.length
      );
    }
    return {
      format: 'aura-evidence/1',
      sources,
      warnings: [...warnings],
      colors: order(paints),
      families: order(faces),
      headlines,
      images,
    };
  }
  window.AuraSignals = { collect, opaque };
})();
