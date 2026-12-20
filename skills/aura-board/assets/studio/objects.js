/* Physical proofs share the same surfaces as their flat counterparts. */
(() => {
  'use strict';
  const { PI, cos, sin } = Math;
  const { dot, box, mix, cut, transform, put, stroke, label, balance, legible, grain, gradient, seed } =
    AuraDraw;
  const { shape, mark } = AuraArt;
  const tau = 2 * PI;
  function cast(c, size, lift, fn) {
    c.save();
    const px = Math.hypot(c.getTransform().a, c.getTransform().b);
    c.shadowColor = '#100d15a1';
    c.shadowBlur = px * size;
    c.shadowOffsetX = px * lift * 0.55;
    c.shadowOffsetY = px * lift;
    fn();
    c.restore();
  }
  function vinyl(c, b, x, y, r) {
    cast(c, 0.123 * r, r * 0.066, () => dot(c, x, y, r, '#070711'));
    const foil = c.createConicGradient(0.12, x, y);
    [
      '#101013',
      '#25252B',
      '#67676d',
      '#272730',
      '#15151A',
      '#05060C',
      '#131316',
      '#26252B',
      '#3F3F46',
      '#23242A',
      '#0D0C11',
      '#07070A',
      '#101013',
    ].forEach((value, i) => foil.addColorStop(i / 12, value));
    dot(c, x, y, r, foil);
    const rand = seed(6314);
    for (let i = 0; i < 152; i++) {
      const radius = r * (0.38 + i * 0.00394);
      c.lineWidth = r * (i % 31 === 0 ? 0.0062 : 0.00184);
      c.strokeStyle = i % 31 === 0 ? '#0c0b0fc6' : rand() > 0.58 ? '#e8e9ed4f' : '#0a0a0c82';
      c.beginPath();
      c.arc(x, y, radius, 0, tau);
      c.stroke();
    }
    dot(c, x, y, 0.374 * r, '#131317');
    dot(c, x, y, 0.34 * r, b.tint);
    dot(c, x, y, 0.038 * r, b.ink);
    c.strokeStyle = '#ffffff40';
    c.lineWidth = r * 0.005;
    c.beginPath();
    c.arc(x, y, 0.987 * r, PI * 0.8, PI * 1.94);
    c.stroke();
    label(
      c,
      b.v.name,
      b.body,
      x - r * 0.248,
      y - r * 0.208,
      0.496 * r,
      0.09 * r,
      legible(b.tint, b.ink, b.paper),
      { align: 0.5 }
    );
  }
  function front(c, b, w, h, small = false) {
    const { ink, paper, accent, tint, title, body, style, v, assets } = b;
    const bg = style === 'fold' ? paper : style === 'block' ? tint : ink;
    const fg = legible(bg, paper, ink);
    const art = style === 'fold' ? [accent, ink] : style === 'block' ? [ink, accent] : [tint, accent];
    box(c, 0, 0, w, h, bg);
    const pad = w * 0.066;
    const branded = v.address || v.detail;
    if (assets.visual) put(c, assets.visual, 0, h * 0.203, w, 0.646 * h, b.visualFocus);
    else
      cut(c, 0, h * 0.196, w, h * 0.646, () =>
        shape(
          c,
          b,
          0.51 * w,
          0.319 * h,
          style === 'signal' ? 0.51 * w : 0.45 * w,
          style === 'signal' ? 45 : -16,
          art[0],
          art[1],
          bg
        )
      );
    label(c, v.headline.replace(/\s+/g, ' '), title, pad, h * 0.052, w - 2 * pad, h * 0.115, fg, {
      emphasis: b.emphasis,
      size: 0.124 * w,
      spacing: -0.024,
    });
    label(c, v.name, body, pad, h * 0.893, w * 0.415, 0.061 * h, fg, {
      size: w * 0.063,
      spacing: -0.024,
    });
    if (branded)
      label(c, branded, body, 0.508 * w, h * 0.893, 0.427 * w, 0.061 * h, fg, {
        size: w * 0.044,
        align: 1,
        spacing: -0.009,
      });
    if (small) grain(c, w, h, 0.035);
  }
  function ticket(c, b, w, h) {
    const { v, ink, paper, tint, accent, title, body, style, assets } = b;
    const bg = assets.logo ? (v.paper === 'light' ? paper : ink) : style === 'signal' ? paper : ink;
    const fg = legible(bg, ink, paper);
    const tab = style === 'signal' ? tint : accent;
    box(c, 0, 0, w, h, bg);
    const event = v.headline.replace(/\s+/g, ' ');
    const words = v.detail || v.address;
    const brand = (x, span) => mark(c, b, x, h * 0.09, span, h * 0.128, fg, 0);
    if (style === 'fold') {
      box(c, 0, 0, 0.245 * w, h, tab);
      if (assets.visual) put(c, assets.visual, 0, 0, w * 0.245, h, b.visualFocus);
      else
        cut(c, 0, 0, 0.245 * w, h, () =>
          shape(c, b, w * 0.118, h * 0.51, h * 0.39, 38, paper, ink, tab)
        );
      brand(w * 0.29, w * 0.45);
      label(c, event, title, w * 0.29, h * 0.305, w * 0.664, h * 0.268, fg, {
        emphasis: b.emphasis,
        size: w * 0.103,
        spacing: -0.015,
      });
      stroke(c, w * 0.29, h * 0.665, 0.95 * w, h * 0.665, fg, h * 0.005);
      label(c, words, body, 0.29 * w, 0.735 * h, 0.656 * w, 0.166 * h, fg, {
        size: w * 0.053,
        spacing: -0.015,
      });
    } else {
      const upper = style === 'block';
      const sw = upper ? 0.32 : 0.236;
      box(c, w * (1 - sw), 0, w * sw, h, tab);
      if (assets.visual) put(c, assets.visual, w * (1 - sw), 0, w * sw, h, b.visualFocus);
      else
        cut(c, w * (1 - sw), 0, w * sw, h, () =>
          shape(
            c,
            b,
            w * sw * 0.5,
            h * 0.51,
            h * (upper ? 0.57 : 0.41),
            upper ? 90 : 32,
            upper ? accent : ink,
            upper ? tint : accent,
            upper ? ink : tab
          )
        );
      brand(w * 0.05, w * 0.45);
      label(
        c,
        upper ? event.toUpperCase() : event,
        title,
        w * 0.048,
        h * 0.316,
        (0.905 - sw) * w,
        0.28 * h,
        fg,
        { emphasis: b.emphasis, size: w * 0.106, spacing: upper ? -0.017 : -0.018 }
      );
      label(c, words, body, w * 0.05, h * 0.727, (0.905 - sw) * w, 0.18 * h, fg, {
        size: w * 0.052,
        spacing: -0.008,
      });
    }
  }
  function desk(c, b, w, h) {
    if (b.assets.print) {
      put(c, b.assets.print, 0, 0, w, h, b.v.focus.print, b.report, 'Mockup');
      return;
    }
    const table = mix(b.paper, b.ink, 0.2);
    box(c, 0, 0, w, h, gradient(c, w, h, mix(table, '#FFFFFF', 0.25), mix(table, b.ink, 0.18)));
    grain(c, w, h, 0.046);
    const record = b.v.object === 'record';
    const k = Math.min(w / 1000, h / (record ? 567 : 588));
    c.save();
    c.translate(w * 0.5, h * 0.5);
    c.scale(k, k);
    if (record) vinyl(c, b, 177, -2, 218);
    const ww = record ? 455 : 343,
      hh = record ? 455 : 458;
    transform(c, record ? -108 : -189, 0, record ? -9 : -8, () => {
      cast(c, 23, 21, () => box(c, -ww / 2, -hh / 2, ww, hh, '#16121b'));
      cast(c, 5, 5, () => box(c, -ww / 2, -hh / 2, ww, hh, '#17111e'));
      cut(c, -ww / 2, -hh / 2, ww, hh, () => {
        front(c, b, ww, hh, true);
        const shine = c.createLinearGradient(0, 0, ww, 0);
        [
          [0, '#0006'],
          [0.003, '#fff4'],
          [0.009, '#fff1'],
          [0.018, '#0002'],
          [0.022, '#0001'],
          [0.034, '#fff1'],
          [0.074, '#fff0'],
          [0.993, '#0401180a'],
          [1, '#0004'],
        ].forEach((v) => shine.addColorStop(...v));
        box(c, 0, 0, ww, hh, shine);
      });
    });
    if (!record) {
      for (let i = 0; i < 2; i++) {
        transform(c, 204, i ? 112 : -103, i ? 4 : 9, () => {
          const width = 323,
            height = 157;
          const bg = b.v.paper === 'dark' ? b.ink : b.paper;
          cast(c, 13, 16, () => box(c, -width / 2, -height / 2, width, height + 10, '#291922'));
          for (let j = 10; j >= 1; j--)
            box(
              c,
              -width / 2 + j * 0.18,
              -height / 2 + j,
              width,
              height,
              mix(bg, b.ink, j % 2 ? 0.32 : 0.56)
            );
          cast(c, 3, 2, () => box(c, -width / 2, -height / 2, width, height, bg));
          cut(c, -width / 2, -height / 2, width, height, () => {
            if (i) ticket(c, b, width, height);
            else mark(c, b, 0.1 * width, 0, 0.8 * width, height, legible(bg, b.ink, b.paper));
            grain(c, width, height, 0.044);
          });
        });
      }
    }
    c.restore();
    const daylight = c.createLinearGradient(0, h * 0.9, w, h * 0.14);
    [
      [0, '#19142b30'],
      [0.09, '#19142b1c'],
      [0.183, '#19142b00'],
      [0.79, '#16122000'],
      [0.9, '#0f0a2125'],
      [0.96, '#22172c33'],
      [1, '#13112220'],
    ].forEach((v) => daylight.addColorStop(...v));
    box(c, 0, 0, w, h, daylight);
  }
  window.AuraObjects = { front, ticket, desk, cast };
})();
