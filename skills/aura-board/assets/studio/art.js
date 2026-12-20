/* Three constructions with different silhouettes. All paths stay in local, editable coordinates. */
(() => {
  'use strict';
  const { sin, cos, PI } = Math;
  const tau = 2 * PI;
  const { dot, box, mix, cut, transform, put, stroke, label, balance, legible, grain, gradient } =
    AuraDraw;

  function pulse(c, s, fg, accent, bg) {
    const phase = s * 0.026;
    const n = 68;
    c.lineWidth = 0.012;
    for (let i = 0; i <= n; i++) {
      const t = i / n,
        u = t * 2 - 1,
        q = t * tau + phase;
      const rx = 0.57 + 0.14 * cos(q * 1.94) - 0.058 * sin(q * 3.2);
      const ry = 0.262 + 0.12 * Math.pow(cos(q), 2);
      c.beginPath();
      c.ellipse(0.16 * sin(q * 1.18), u * 0.93, rx, ry, -0.46 * cos(q - 0.12) + 0.08, 0, tau);
      c.strokeStyle = mix(fg, accent, Math.pow(t, 3.8) * 0.74);
      c.stroke();
    }
  }
  function fold(c, s, fg, accent, bg) {
    const count = 34 + (s % 10);
    const phase = 0.12 + s * 0.053;
    const vertex = (i, amount = 1) => {
      const a = (tau * i) / count;
      const r = amount * (0.855 + 0.178 * sin(3 * a + phase) + 0.053 * cos(7 * a - phase));
      return [r * cos(a), r * sin(a)];
    };
    const half = (a, b, x, col, dark) => {
      const g = c.createLinearGradient(0, 0, ...b);
      g.addColorStop(0, mix(dark, bg, 0.4));
      g.addColorStop(0.32, mix(dark, col, 0.68));
      g.addColorStop(1, col);
      c.fillStyle = g;
      c.beginPath();
      c.moveTo(...x);
      c.lineTo(...a);
      c.lineTo(...b);
      c.closePath();
      c.lineWidth = 0.0012;
      c.strokeStyle = g;
      c.fill();
      c.stroke();
    };
    for (let i = 0; i < count; i++) {
      const a = (tau * i) / count;
      const intensity = 0.53 + 0.46 * cos(a + 2.45);
      const high = mix(fg, accent, 0.12 + 0.63 * intensity);
      const low = mix(fg, bg, 0.32 + 0.47 * intensity);
      const x = [0.075, -0.03];
      const peak = vertex(i + 0.46, 1.04);
      half(vertex(i, 0.89), peak, x, high, low);
      half(peak, vertex(i + 1, 0.89), x, low, bg);
    }
  }
  function blocks(c, s, fg, accent, bg) {
    const n = 5 + (s % 4);
    for (let j = 0; j < 2; j++) {
      transform(c, 0, 0, j * 180, () => {
        cut(c, -1, -1, 2, 1, () => {
          for (let i = 0; i < n; i++) {
            const w = 1.55 / n;
            c.beginPath();
            c.moveTo(i * w, 1.02);
            c.lineTo((i + 1) * w, 0);
            c.lineTo((i + 2.26) * w, 0);
            c.lineTo((i + 1.19) * w, 1.02);
            c.closePath();
            c.fillStyle = (i + j) % 2 ? accent : fg;
            c.fill();
          }
          dot(c, 2, 1, 0.715, j ? fg : accent);
          dot(c, 2, 1, 0.27, bg);
        });
      });
    }
  }
  function shape(c, b, x, y, r, a, front, back, bg) {
    const fn = { signal: pulse, fold, block: blocks }[b.style];
    transform(c, x, y, a, () => {
      c.scale(r, r);
      fn(c, b.v.seed, front, back, bg);
    });
  }
  function mark(c, b, x, y, w, h, color, align = 0.5, key) {
    if (b.assets.logo) {
      const ar = b.assets.logo.ratio;
      const span = Math.min(w, h * ar);
      put(c, b.assets.logo, x + (w - span) * align, y, span, h, null, b.report, key);
      return;
    }
    const text = b.v.name.trim();
    if (!text) return;
    const icon = b.v.mark;
    const gap = icon ? 0.139 : 0;
    const bold = b.assets.display
      ? b.title.weight
      : b.v.display === 'Bricolage Grotesque'
        ? 730
        : b.title.weight;
    c.save();
    c.font = bold + ' 100px "' + b.title.family + '"';
    c.letterSpacing = '-2.8px';
    const m = c.measureText(text);
    c.restore();
    const ascent = Math.max(1, m.actualBoundingBoxAscent + m.actualBoundingBoxDescent);
    const aspect = (m.actualBoundingBoxLeft + m.actualBoundingBoxRight) / ascent;
    const size = Math.min(h, w / (aspect + (icon ? 1 : 0) + gap));
    const total = Math.min(w, size * (aspect + (icon ? 1 : 0) + gap));
    const start = x + (w - total) * align;
    const radius = size * 0.5;
    if (icon)
      transform(c, start + radius, y + h * 0.5, -20, () => {
        c.lineWidth = radius * 0.195;
        c.lineCap = 'round';
        for (let j = -3; j <= 3; j++) {
          const x = j * radius * 0.289,
            extent = radius * 0.89 * [1, 0.866, 0.665, 0.336][Math.abs(j)];
          stroke(c, x, -extent, x, extent, color, radius * 0.202);
        }
      });
    const inset = icon ? size * (1 + gap) : 0;
    label(c, text, b.title, start + inset, y + (h - size) * 0.5, total - inset, size, color, {
      size: (size * 100) / ascent,
      align: 0.5,
      spacing: -0.028,
      weight: bold,
      key,
      report: b.report,
    });
  }
  function checkLogo(asset, ground, report) {
    // Assess visibility of the supplied mark before texture. Never recolor an original.
    const sample = AuraDraw.canvas(128, 80),
      ctx = sample.getContext('2d');
    box(ctx, 0, 0, 128, 80, ground);
    put(ctx, asset, 0, 0, 128, 80, null);
    const raw = ctx.getImageData(0, 0, 128, 80).data;
    const paper = AuraDraw.rgb(ground);
    let visible = 0;
    for (let j = 0; j < raw.length; j += 4) {
      if (paper.some((ch, i) => Math.abs(ch - raw[j + i]) > 36)) visible++;
    }
    if (visible < 30)
      report.issues.add(
        'The logo nearly disappears. Inspect its background and choose the right original.'
      );
  }
  function signature(c, b, w, h) {
    const ground = b.v.paper === 'dark' ? b.ink : b.paper;
    const fg = legible(ground, b.ink, b.paper);
    box(c, 0, 0, w, h, ground);
    if (b.assets.logo) checkLogo(b.assets.logo, ground, b.report);
    grain(c, w, h, 0.016);
    const g = c.createLinearGradient(0, 0, w, 0.62 * h);
    g.addColorStop(0, '#180e2130');
    g.addColorStop(0.26, '#2b142300');
    g.addColorStop(0.78, '#180e2100');
    g.addColorStop(1, '#180e2112');
    box(c, 0, 0, w, h, g);
    mark(c, b, 0.09 * w, 0.275 * h, 0.82 * w, 0.45 * h, fg, 0.5, 'Signature');
  }
  function poster(c, b, w, h, small = false) {
    const { v, style, ink, paper, tint, accent, assets, title, body, report } = b;
    const art = assets.visual;
    const folded = style === 'fold',
      solid = style === 'block';
    const bg = folded ? tint : solid ? paper : accent;
    const fg = legible(bg, ink, paper);
    const suffix = v.detail || v.address;
    const headline = balance(c, v.headline, title, v.headline.length > 26 ? 3 : 2);
    const measure = {
      emphasis: b.emphasis,
      ...(small ? {} : { report, bg, key: 'Headline', minimum: 11 }),
    };
    box(c, 0, 0, w, h, bg);
    if (folded) {
      const edge = art ? 0.585 : 0.54;
      if (art) put(c, art, 0, 0, w, h * edge, b.visualFocus, report, 'Hero');
      else
        cut(c, 0, 0, w, h * edge, () =>
          shape(
            c,
            b,
            w * 0.53,
            h * 0.24,
            Math.max(0.29 * w, 0.43 * h),
            -16 + v.seed * 0.3,
            ink,
            accent,
            bg
          )
        );
      stroke(c, 0, edge * h, w, h * edge, fg, Math.max(w * 0.002, 1));
      const flat = v.headline.replace(/\n/g, ' ');
      label(
        c,
        flat.length > 31 ? balance(c, flat, title, 2) : flat,
        title,
        w * 0.06,
        h * (edge + 0.042),
        w * 0.88,
        h * (0.809 - edge),
        fg,
        { size: w * 0.144, leading: 0.92, spacing: -0.02, ...measure }
      );
      if (suffix)
        label(c, suffix, body, 0.062 * w, 0.85 * h, 0.87 * w, 0.08 * h, fg, {
          size: 0.043 * w,
          spacing: 0,
        });
    } else if (solid) {
      const sx = w * (b.spread ? 0.56 : 0.49);
      box(c, sx, 0, w - sx, h, ink);
      if (art) put(c, art, sx, 0, w - sx, h, b.visualFocus, report, 'Hero');
      else
        cut(c, sx, 0, w - sx, h, () =>
          shape(c, b, (w - sx) * 0.5, h * 0.48, Math.max(w * 0.279, h * 0.52), 90, accent, tint, ink)
        );
      if (suffix)
        label(c, suffix, body, w * 0.039, h * 0.062, sx - w * 0.083, h * 0.072, fg, {
          size: w * 0.036,
          spacing: -0.013,
        });
      stroke(c, w * 0.04, h * 0.2, sx - w * 0.04, h * 0.2, fg, 0.004 * w);
      label(c, headline.toUpperCase(), title, w * 0.038, h * 0.24, sx - w * 0.079, h * 0.54, fg, {
        size: w * 0.145,
        weight: b.assets.display
          ? title.weight
          : v.display === 'Bricolage Grotesque'
            ? 800
            : title.weight,
        leading: 0.89,
        vertical: 1,
        ...measure,
      });
      stroke(c, w * 0.04, h * 0.874, sx - w * 0.04, h * 0.874, fg, 0.004 * w);
    } else {
      // An isolated plate needs breathing room. Bend the type around it on narrow sheets.
      const plate = art && v.artFit === 'contain';
      const stagger = plate && w / h < 1.48;
      if (stagger) put(c, art, 0.401 * w, 0.375 * h, 0.57 * w, h * 0.587, null, report, 'Hero');
      else if (plate) put(c, art, 0.54 * w, 0.055 * h, 0.434 * w, h * 0.89, null, report, 'Hero');
      else if (art) put(c, art, 0.538 * w, 0, 0.462 * w, h, b.visualFocus, report, 'Hero');
      else
        cut(c, 0.516 * w, 0, w * 0.484, h, () =>
          shape(c, b, 0.285 * w, h * 0.509, 0.296 * w, 10 + v.seed * 0.17, ink, paper, bg)
        );
      label(
        c,
        headline,
        title,
        w * 0.056,
        h * (stagger ? 0.067 : 0.092),
        w * (stagger ? 0.8 : plate ? 0.475 : 0.44),
        h * (stagger ? 0.304 : 0.6),
        fg,
        { size: 0.157 * w, leading: 0.949, vertical: 0, spacing: -0.021, ...measure }
      );
      if (suffix)
        label(c, suffix, body, w * 0.058, h * 0.815, w * (stagger ? 0.337 : 0.434), h * 0.084, fg, {
          size: w * 0.047,
          spacing: -0.012,
        });
    }
  }
  window.AuraArt = { shape, mark, signature, poster };
})();
