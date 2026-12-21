/* All placements, from the comparison to individual PNGs, render the same project. */
(() => {
  'use strict';
  const {
    dot,
    box,
    mix,
    cut,
    put,
    stroke,
    label,
    balance,
    legible,
    contrast,
    gradient,
    design,
    canvas,
  } = AuraDraw;
  const { poster, signature, shape, mark } = AuraArt;
  const { desk, front, ticket, cast } = AuraObjects;
  function type(c, b, w, h) {
    const { ink, paper, v, title, body, report } = b;
    const fg = legible(ink, paper, b.tint);
    box(c, 0, 0, w, h, ink);
    const stacked =
      b.spread ||
      report.width / w > 2.5 ||
      title.label.length > 12 ||
      body.label.length > 12 ||
      b.style === 'fold';
    for (const [i, f] of [title, b.secondary].entries()) {
      const l = stacked ? 0.044 * w : (0.056 + i * 0.471) * w;
      const t = stacked ? (i * 0.5 + 0.046) * h : 0.08 * h;
      const max = stacked ? 0.302 * w : 0.411 * w;
      const txt =
        i && b.emphasis
          ? b.emphasis.word.slice(0, 8)
          : stacked
            ? 'Ag'
            : b.style === 'block'
              ? 'Rr'
              : 'Aa';
      label(c, txt, f, l, t, max, h * (stacked ? 0.4 : 0.524), fg, {
        size: w * 0.294,
        spacing: -0.012,
      });
      const x = stacked ? 0.384 * w : l;
      const wrap =
        stacked &&
        (b.spread || report.width / w > 2.5) &&
        f.label.length > (b.spread ? 11 : 13) &&
        f.label.includes(' ');
      const y = stacked ? t + (wrap ? 0.012 : 0.085) * h : 0.673 * h;
      const space = stacked ? 0.58 * w : max;
      label(
        c,
        wrap ? balance(c, f.label, f) : f.label,
        f,
        x,
        y,
        space,
        h * (wrap ? 0.234 : 0.112),
        fg,
        {
          size: w * (b.spread ? 0.096 : report.width / w > 2.5 ? 0.082 : 0.064),
          leading: 1.02,
          spacing: -0.012,
          key: i ? (b.emphasis ? 'Accent face' : 'Text face') : 'Display face',
          report,
          bg: ink,
          weight: f.weight,
        }
      );
      const role =
        (i ? (b.emphasis ? 'Accent' : 'Text') : 'Display') + (f.face ? '' : '  /  ' + f.weight);
      label(
        c,
        role,
        body,
        x,
        y + (wrap ? 0.272 : 0.141) * h,
        space,
        0.092 * h,
        legible(ink, mix(fg, ink, 0.2), fg),
        { size: w * (b.spread ? 0.084 : 0.047), spacing: -0.014 }
      );
    }
    if (stacked) stroke(c, w * 0.055, h * 0.5, w * 0.945, h * 0.5, mix(fg, ink, 0.3), w * 0.0018);
    else stroke(c, w * 0.058, h * 0.633, w * 0.94, h * 0.633, mix(fg, ink, 0.34), w * 0.002);
  }
  function palette(c, b, w, h) {
    const { v, ink, paper, report, body, mono } = b;
    const tight = b.spread || report.width / w > 2.5;
    const stacked = tight || v.colors.some((col) => col.name.length > 11) || b.style === 'block';
    const order = b.style === 'fold' ? [2, 0, 1, 3] : [3, 2, 0, 1];
    order.forEach((id, i) => {
      const { name, hex } = v.colors[id];
      const x = stacked ? 0 : Math.round(w / 2) * (i % 2);
      const y = stacked ? Math.round((h * i) / 4) : Math.round(h / 2) * Math.floor(i / 2);
      const width = stacked ? w : w / 2,
        height = stacked ? h / 4 : h / 2;
      const fg = legible(hex, ink, paper);
      box(c, x, y, Math.ceil(width) + 1, Math.ceil(height) + 1, hex);
      const inset = w * 0.0475;
      const hh = Math.min(height * 0.58, w * (b.spread ? 0.118 : 0.085));
      const code = stacked ? 0.407 * w : 0.402 * w;
      if (name)
        label(
          c,
          name,
          body,
          x + inset,
          stacked ? y + (height - hh) / 2 : y + 0.134 * height,
          stacked ? 0.48 * w : 0.402 * w,
          hh,
          fg,
          {
            size: w * (b.spread ? 0.098 : tight ? 0.087 : 0.068),
            spacing: -0.021,
            bg: hex,
            key: 'Color ' + (id + 1),
            report,
          }
        );
      label(
        c,
        hex,
        mono,
        stacked ? w - inset - code : x + inset,
        stacked ? y + (height - hh) / 2 : y + height * 0.673,
        code,
        hh,
        fg,
        {
          size: w * (b.spread ? 0.1 : tight ? 0.09 : 0.055),
          spacing: -0.022,
          align: stacked ? 1 : 0,
          bg: hex,
          key: 'Hex ' + (id + 1),
          report,
        }
      );
    });
  }
  function site(c, b, w, h, mobile) {
    const { v, assets, paper, ink, tint, accent, title, body, style } = b;
    const asset = mobile ? assets.phone : assets.screen;
    if (asset) {
      put(
        c,
        asset,
        0,
        0,
        w,
        h,
        mobile ? v.focus.phone : v.focus.screen,
        b.report,
        mobile ? 'Phone' : 'Desktop'
      );
      return;
    }
    const bg = v.paper === 'dark' ? ink : paper,
      fg = legible(bg, ink, paper);
    box(c, 0, 0, w, h, bg);
    const pad = w * 0.068,
      nav = mobile ? h * 0.113 : h * 0.173;
    mark(c, b, pad, nav * 0.173, w * (mobile ? 0.545 : 0.278), nav * 0.63, fg, 0);
    const x = w - pad;
    for (const j of [-1, 0, 1])
      stroke(
        c,
        x - w * (mobile ? 0.097 : 0.051),
        nav * 0.5 + j * nav * 0.1,
        x,
        nav * 0.5 + j * nav * 0.1,
        fg,
        nav * 0.028
      );
    stroke(c, pad, nav, w - pad, nav, mix(fg, bg, 0.4), h * 0.002);
    const art = mobile ? [0, h * 0.152, w, h * 0.4] : [0.545 * w, 0.233 * h, 0.455 * w, 0.7 * h];
    if (assets.visual) put(c, assets.visual, ...art, b.visualFocus);
    else
      cut(c, ...art, () => {
        const aw = art[2],
          ah = art[3];
        box(c, 0, 0, aw, ah, style === 'signal' ? tint : accent);
        shape(
          c,
          b,
          aw * 0.49,
          ah * 0.505,
          Math.max(aw, ah) * (style === 'signal' ? 0.442 : 0.54),
          32,
          ink,
          style === 'signal' ? accent : tint,
          paper
        );
      });
    const l = mobile ? pad : w * 0.07;
    const sw = mobile ? w - 2 * pad : w * 0.431;
    const y = mobile ? h * 0.59 : h * 0.26;
    label(c, balance(c, v.headline, title), title, l, y, sw, mobile ? h * 0.18 : h * 0.355, fg, {
      emphasis: b.emphasis,
      size: w * (mobile ? 0.14 : 0.119),
      leading: 0.954,
      spacing: -0.02,
    });
    if (v.detail)
      label(
        c,
        v.detail,
        body,
        l,
        mobile ? h * 0.795 : h * 0.646,
        sw,
        h * (mobile ? 0.048 : 0.072),
        fg,
        { size: w * (mobile ? 0.063 : 0.036), spacing: -0.008 }
      );
    if (v.action) {
      const by = (mobile ? 0.874 : 0.785) * h,
        bw = mobile ? sw : w * 0.344,
        bh = (mobile ? 0.081 : 0.128) * h;
      box(c, l, by, bw, bh, fg, style === 'block' ? 0 : bh / 2);
      label(c, v.action, body, l + 0.094 * bw, by, bw * 0.812, bh, bg, {
        size: bh * 0.49,
        spacing: -0.012,
        align: 0.5,
      });
    }
  }
  function web(c, b, w, h) {
    const { paper, tint, ink, assets } = b;
    box(c, 0, 0, w, h, gradient(c, w, h, mix(paper, tint, 0.44), mix(tint, ink, 0.195)));
    // A supplied capture stands on its own. Never fabricate its missing companion.
    const onlyMobile = assets.phone && !assets.screen,
      onlyDesktop = assets.screen && !assets.phone;
    // Give each supplied capture its own silhouette. Tall pages can lose the bottom,
    // but never the left edge of their navigation or a letter of the heading.
    const separate = !!assets.phone && !!assets.screen;
    const desktopRatio = assets.screen ? Math.max(1.12, assets.screen.ratio) : 1.68;
    const phoneRatio = assets.phone ? Math.max(0.39, assets.phone.ratio) : 0.488;
    const ph = Math.min(
      h * (onlyMobile ? 0.828 : 0.73),
      w * (onlyMobile ? 0.76 : separate ? 0.56 : 0.662),
      (w * (onlyMobile ? 0.8 : 0.226)) / phoneRatio
    );
    const pw = ph * phoneRatio;
    const gap = 0.027 * w + ph * 0.016;
    const dw = Math.min(
        w * (onlyDesktop ? 0.864 : separate ? 0.887 : 0.803) - (separate ? pw + gap : 0),
        h * (onlyDesktop ? 0.79 : separate ? 0.67 : 0.726) * desktopRatio
      ),
      dh = dw / desktopRatio;
    const left = (w - dw - (separate ? pw + gap : 0)) * 0.5;
    if (!onlyMobile) {
      const x = onlyDesktop || separate ? left : w * 0.059,
        y = (h - dh) * (onlyDesktop ? 0.5 : separate ? 0.425 : 0.368);
      cast(c, w * 0.038, w * 0.023, () => box(c, x, y, dw, dh, '#15131c', dw * 0.026));
      cut(c, x, y, dw, dh, () => site(c, b, dw, dh, false), dw * 0.025);
    }
    if (!onlyDesktop) {
      const x = onlyMobile ? (w - pw) * 0.5 : separate ? left + dw + gap : w * 0.936 - pw;
      const y = onlyMobile ? (h - ph) / 2 : (h - ph) * 0.705;
      const frame = ph * 0.016;
      cast(c, pw * 0.086, pw * 0.059, () =>
        box(c, x - frame, y - frame, pw + frame * 2, ph + frame * 2, '#16161c', pw * 0.161)
      );
      cut(c, x, y, pw, ph, () => site(c, b, pw, ph, true), pw * 0.133);
    }
  }
  const panels = { signature, poster, type, palette, object: desk, web };
  const panelNames = [
    'Signature',
    'Headline',
    'Typography',
    'Palette',
    'Physical application',
    'Digital application',
  ];
  const formats = {
    overview: [1200, 1350],
    portrait: [1600, 2000],
    compact: [1200, 1350],
    wide: [1600, 900],
    master: [2880, 2482],
    compare: [2400, 1530],
    campaign: [1600, 900],
    object: [1600, 900],
    system: [1600, 900],
    web: [1600, 900],
    applications: [1200, 1350],
    cover: [1200, 1200],
    ticket: [1380, 600],
  };
  const names = Object.keys(panels);
  formats.direction = [1200, 1350];
  for (const name of names) formats['panel-' + name] = [1376, 774];
  function plan(kind, w, h, style) {
    const pad = kind === 'master' ? 40 : kind === 'wide' ? 12 : kind === 'compact' ? 15 : 20;
    if (kind === 'master')
      return names.map((name, i) => [
        name,
        44 + (i % 2) * 1416,
        40 + Math.floor(i / 2) * 814,
        1376,
        774,
      ]);
    if (kind === 'wide') {
      const W = w - 4 * pad,
        Y = Math.floor((h - 3 * pad) / 2),
        X = Math.round(W * 0.334);
      return [
        ['signature', pad, pad, X, Y],
        ['poster', X + 2 * pad, pad, X, Y],
        ['type', 2 * X + 3 * pad, pad, W - 2 * X, Y],
        ['palette', pad, 2 * pad + Y, X - 41, Y],
        ['object', X - 41 + 2 * pad, 2 * pad + Y, X + 82, Y],
        ['web', 2 * X + 41 + 3 * pad, 2 * pad + Y, W - 2 * X - 41, Y],
      ];
    }
    const full = h - 4 * pad,
      span = w - 3 * pad;
    const ratio = style === 'fold' ? 0.421 : style === 'block' ? 0.465 : 0.428;
    const sizes = [Math.round(full * 0.346), Math.round(full * 0.3)];
    sizes.push(full - sizes[0] - sizes[1]);
    const cuts = [ratio, 0.515, 0.572],
      out = [];
    let y = pad;
    for (let i = 0; i < 3; i++) {
      const x = Math.round(span * cuts[i]);
      out.push(
        [names[2 * i], pad, y, x, sizes[i]],
        [names[2 * i + 1], pad + x + pad, y, span - x, sizes[i]]
      );
      y += sizes[i] + pad;
    }
    return out;
  }
  // Names occupy their own band above the artwork. Reuse the posters and
  // tickets when the reviewer edits a label.
  function comparisonNames(c, names) {
    box(c, 0, 0, c.canvas.width, 120, '#E8E6E2');
    const cap = { family: 'DM Sans', weight: 600 };
    names.forEach((name, i) => {
      const line = String.fromCharCode(65 + i) + '   /   ' + name;
      label(c, line, cap, 52 + i * 776, 51, 744, 48, '#191920', {
        size: 41,
        spacing: -0.015,
      });
    });
  }
  function comparison(c, entries) {
    box(c, 0, 0, c.canvas.width, c.canvas.height, '#E8E6E2');
    comparisonNames(
      c,
      entries.map((entry) => entry.label)
    );
    for (const [i, { design: d }] of entries.entries()) {
      const x = 52 + i * 776,
        y = 132,
        W = 744;
      d.report.regions.push({ name: 'poster', x, y, width: W, height: 770 });
      cut(c, x, y, W, 770, () => poster(c, d, W, 770));
      d.report.regions.push({ name: 'card', x: x + 44, y: 1052, width: W - 88, height: 285 });
      cast(c, 24, 12, () => box(c, x + 44, 1052, W - 88, 285, '#14111a'));
      cut(c, x + 44, 1052, W - 88, 285, () => ticket(c, d, W - 88, 285));
    }
  }
  function compare(states, labels) {
    const w = states.length * 776 + 72,
      h = 1530;
    const surface = canvas(w, h);
    const report = { width: w, height: h, text: [], issues: new Set(), regions: [] };
    const entries = states.map((state, i) => ({
      design: design(state, state.value.style, report),
      label: labels[i],
    }));
    const ctx = surface.getContext('2d', { alpha: false });
    comparison(ctx, entries);
    report.issues = [...report.issues];
    return { surface, report, rename: (names) => comparisonNames(ctx, names) };
  }
  function draw(state, kind, style = state.value.style, target) {
    if (!Object.hasOwn(formats, kind)) throw Error('Unknown size.');
    const [w, h] =
      kind === 'cover' && state.value.object === 'print'
        ? [1029, 1374]
        : kind === 'ticket' && state.value.object === 'print'
          ? [1292, 628]
          : formats[kind];
    const surface = target || canvas(w, h);
    if (surface.width !== w) surface.width = w;
    if (surface.height !== h) surface.height = h;
    const c = surface.getContext('2d', { alpha: false });
    const report = { width: w, height: h, text: [], issues: new Set(), regions: [] };
    const b = design(state, style, report);
    b.spread = kind === 'overview' || kind === 'system' || kind === 'campaign';
    if (b.v.emphasis.trim() && !b.emphasis)
      report.issues.add('The accent word must match a complete word in the headline.');
    if (new Set(b.v.colors.map((s) => s.hex)).size < 4)
      report.issues.add('Some swatches repeat. Check that this is intentional.');
    const bg = mix('#26252E', b.tint, 0.108);
    box(c, 0, 0, w, h, bg);
    const panel = (name, x, y, W, H, choice = b) => {
      report.regions.push({ name, x, y, width: W, height: H });
      if (kind === 'master') {
        // Shadows and anti-aliasing can depend on the origin of a canvas. Paint each
        // plate at (0, 0), exactly as it will be exported, and copy it one to one.
        const flat = canvas(W, H),
          ctx = flat.getContext('2d', { alpha: false });
        box(ctx, 0, 0, W, H, bg);
        cut(ctx, 0, 0, W, H, () => panels[name](ctx, choice, W, H));
        c.drawImage(flat, x, y);
        flat.width = flat.height = 1;
      } else cut(c, x, y, W, H, () => panels[name](c, choice, W, H));
    };
    if (['portrait', 'wide', 'compact', 'master'].includes(kind)) {
      for (const rect of plan(kind, w, h, style)) panel(...rect);
    } else if (kind.startsWith('panel-')) panel(kind.slice(6), 0, 0, w, h);
    else if (kind === 'compare') {
      comparison(
        c,
        AuraProject.routes.map((route) => ({
          design: design(state, route, report),
          label: AuraProject.styles[route].name,
        }))
      );
    } else if (kind === 'direction') {
      box(c, 0, 0, w, h, '#E8E6E2');
      panel('poster', 36, 36, 1128, 807);
      cast(c, 19, 11, () => box(c, 132, 898, 936, 407, '#14111a'));
      cut(c, 132, 898, 936, 407, () => ticket(c, b, 936, 407));
    } else if (kind === 'campaign') {
      panel('signature', 18, 18, 605, 864);
      panel('poster', 641, 18, 941, 864);
    } else if (kind === 'system') {
      panel('type', 18, 18, 789, 864);
      panel('palette', 825, 18, 757, 864);
    } else if (kind === 'overview') {
      panel('signature', 15, 15, 513, 667);
      panel('poster', 543, 15, 642, 667);
      panel('type', 15, 697, 597, 638);
      panel('palette', 627, 697, 558, 638);
    } else if (kind === 'applications') {
      panel('object', 15, 15, 1170, 744);
      panel('web', 15, 774, 1170, 561);
    } else if (kind === 'cover') front(c, b, w, h);
    else if (kind === 'ticket') ticket(c, b, w, h);
    else panel(kind, 0, 0, w, h);
    const utility = report.text.filter(
      (t) =>
        !b.v.colors.some((col) => col.hex === t.foreground) &&
        ['#000000', '#FFFFFF'].includes(t.foreground)
    );
    report.utilityInks = [...new Set(utility.map((t) => t.foreground))];
    report.issues = [...report.issues];
    return { surface, report };
  }
  window.AuraBoard = { formats, draw, compare, plan, names, panelNames };
})();
