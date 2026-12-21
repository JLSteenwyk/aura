/* Board drawing units are local to each placement. Measure live glyphs before arranging a line. */
(() => {
  'use strict';
  const { type } = AuraProject;
  const { sin, cos, PI } = Math;
  const turn = 2 * PI;
  function rgb(hex) {
    return [1, 3, 5].map((k) => parseInt(hex.slice(k, k + 2), 16));
  }
  function light(c) {
    return rgb(c).reduce((s, v, i) => {
      v /= 255;
      return (
        s + [0.2126, 0.7152, 0.0722][i] * (v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4)
      );
    }, 0);
  }
  function contrast(a, b) {
    const [x, y] = [light(a), light(b)];
    return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05);
  }
  function mix(a, b, t) {
    const end = rgb(b);
    return (
      '#' +
      rgb(a)
        .map((v, i) =>
          Math.round(v * (1 - t) + end[i] * t)
            .toString(16)
            .padStart(2, '0')
        )
        .join('')
    );
  }
  function legible(bg, ...inks) {
    for (const c of inks) if (contrast(bg, c) >= 4.5) return c;
    return contrast(bg, '#FFFFFF') >= 4.5 ? '#FFFFFF' : '#000000';
  }
  function seed(value) {
    let s = value;
    return () => ((s = (Math.imul(s, 1664525) + 1013904223) >>> 0) >>> 0) / 4294967296;
  }
  function canvas(w, h) {
    const el = document.createElement('canvas');
    el.width = Math.round(w);
    el.height = Math.round(h);
    return el;
  }
  let tile;
  function grain(c, w, h, alpha = 0.055) {
    if (!tile) {
      tile = canvas(251, 251);
      const ctx = tile.getContext('2d'),
        r = seed(511),
        pixels = ctx.createImageData(tile.width, tile.height);
      for (let i = 0; i < pixels.data.length; i += 4) {
        const k = Math.floor(r() * 3) * 127.5;
        pixels.data[i] = pixels.data[i + 1] = pixels.data[i + 2] = k;
        pixels.data[i + 3] = 255;
      }
      ctx.putImageData(pixels, 0, 0);
    }
    c.save();
    c.globalAlpha = alpha;
    c.fillStyle = c.createPattern(tile, 'repeat');
    c.fillRect(0, 0, w, h);
    c.restore();
  }
  function box(c, x, y, w, h, fill, r = 0) {
    c.fillStyle = fill;
    if (!r) c.fillRect(x, y, w, h);
    else {
      c.beginPath();
      c.roundRect(x, y, w, h, r);
      c.fill();
    }
  }
  function stroke(c, x, y, X, Y, color, width = 1) {
    c.beginPath();
    c.moveTo(x, y);
    c.lineTo(X, Y);
    c.strokeStyle = color;
    c.lineWidth = width;
    c.stroke();
  }
  function dot(c, x, y, r, fill) {
    c.beginPath();
    c.arc(x, y, r, 0, turn);
    c.fillStyle = fill;
    c.fill();
  }
  function cut(c, x, y, w, h, fn, r = 0) {
    c.save();
    c.beginPath();
    c.roundRect(x, y, w, h, r);
    c.clip();
    c.translate(x, y);
    fn();
    c.restore();
  }
  function transform(c, x, y, angle, fn) {
    c.save();
    c.translate(x, y);
    c.rotate((angle * PI) / 180);
    fn();
    c.restore();
  }
  function gradient(c, w, h, a, b) {
    const g = c.createLinearGradient(0, 0, w, h);
    g.addColorStop(0, a);
    g.addColorStop(1, b);
    return g;
  }
  function put(c, asset, x, y, w, h, focus, report, role) {
    const ratio = asset.ratio,
      cover = !!focus;
    const wide = cover ? ratio > w / h : ratio < w / h;
    const dw = wide ? h * ratio : w,
      dh = wide ? h : w / ratio;
    const dx = ((w - dw) * (focus?.[0] ?? 50)) / 100,
      dy = ((h - dh) * (focus?.[1] ?? 50)) / 100;
    cut(c, x, y, w, h, () => {
      c.imageSmoothingEnabled = true;
      c.imageSmoothingQuality = 'high';
      c.drawImage(asset.image, dx, dy, dw, dh);
    });
    if (report && role) {
      const tr = c.getTransform();
      const output = Math.ceil(Math.hypot(tr.a, tr.b) * dw);
      if (!asset.svg && output > asset.image.naturalWidth * 1.35)
        report.issues.add(
          role +
            ' is enlarged from ' +
            asset.image.naturalWidth +
            ' to ' +
            output +
            ' px. Inspect its edges.'
        );
      if (cover && (w * h) / (dw * dh) < 0.64)
        report.issues.add(role + ' uses less than 64% of the source. Check the crop.');
    }
  }
  function setup(c, f, size, weight, track) {
    c.font = (weight || f.weight) + ' ' + size + 'px "' + f.family + '",sans-serif';
    c.textAlign = 'left';
    c.textBaseline = 'alphabetic';
    c.letterSpacing = size * track + 'px';
    c.fontKerning = 'normal';
  }
  // Keep the accent on a word boundary, including when the same copy is set in caps.
  function pieces(line, word) {
    if (!word) return [{ value: line }];
    const parts = [];
    let cursor = 0;
    for (const hit of line.matchAll(/[\p{L}\p{M}\p{N}]+(?:[-'’][\p{L}\p{M}\p{N}]+)*/gu)) {
      if (hit[0].toUpperCase() !== word.toUpperCase()) continue;
      if (hit.index > cursor) parts.push({ value: line.slice(cursor, hit.index) });
      parts.push({ value: hit[0], accent: true });
      cursor = hit.index + hit[0].length;
    }
    if (cursor < line.length) parts.push({ value: line.slice(cursor) });
    return parts;
  }
  function shapeLine(c, line, f, size, opt, track) {
    const runs = pieces(line, opt.emphasis?.word);
    let width = 0,
      left = Infinity,
      right = -Infinity,
      top = 0,
      bottom = 0;
    for (const run of runs) {
      run.x = width;
      run.setup = () =>
        setup(
          c,
          run.accent ? opt.emphasis.face : f,
          size,
          run.accent ? 0 : opt.weight,
          run.accent ? 0 : track
        );
      run.setup();
      const m = c.measureText(run.value);
      left = Math.min(left, width - m.actualBoundingBoxLeft);
      right = Math.max(right, width + m.actualBoundingBoxRight);
      top = Math.max(top, m.actualBoundingBoxAscent);
      bottom = Math.max(bottom, m.actualBoundingBoxDescent);
      width += m.width;
    }
    return { runs, width, left, right, top, bottom };
  }
  function label(c, text, f, x, y, w, h, color, opt = {}) {
    const raw = String(text ?? '').trim();
    if (!raw || w <= 0 || h <= 0) return;
    const lines = raw
      .split(/\n/)
      .map((s) => s.trim())
      .filter(Boolean);
    const lh = opt.leading || 1.04,
      track = opt.spacing ?? -0.018;
    let size = Math.min(opt.size || h, h / (0.69 + (lines.length - 1) * lh));
    c.save();
    let data, total;
    for (let i = 0; i <= 5; i++) {
      data = lines.map((t) => shapeLine(c, t, f, size, opt, track));
      const max = Math.max(...data.map((m) => Math.max(m.width, m.right - m.left)), 0.01);
      total = data[0].top + (lines.length - 1) * lh * size + data.at(-1).bottom;
      if ((max <= w + 0.001 && total <= h + 0.1) || i === 5) break;
      size *= Math.min((0.997 * w) / max, (0.984 * h) / total);
    }
    const start = y + data[0].top + (h - total) * (opt.vertical ?? 0.5);
    c.fillStyle = color;
    data.forEach((m, i) => {
      const left = x - m.left + (w - (m.right - m.left)) * (opt.align ?? 0);
      for (const run of m.runs) {
        run.setup();
        c.fillText(run.value, left + run.x, start + i * size * lh);
      }
    });
    if (opt.key && opt.report) {
      const t = c.getTransform(),
        px = size * Math.hypot(t.a, t.b);
      const report = opt.report;
      const phone = (px * 360) / report.width;
      const pair = opt.bg ? contrast(color, opt.bg) : null;
      const accent = data.some((m) => m.runs.some((r) => r.accent)) ? opt.emphasis.face.label : null;
      report.text.push({
        label: opt.key,
        value: raw,
        face: f.label,
        accent,
        px: +px.toFixed(2),
        at360: +phone.toFixed(2),
        foreground: color,
        background: opt.bg || null,
        contrast: pair,
      });
      if (phone < (opt.minimum || 8))
        report.issues.add(
          opt.key + ' reads at ' + phone.toFixed(1) + ' px on a 360 px preview. Shorten or enlarge it.'
        );
      if (pair !== null && pair < 4.5) report.issues.add(opt.key + ' needs a stronger color pairing.');
    }
    c.restore();
    return size;
  }
  function balance(c, text, face, rows = 2) {
    if (text.includes('\n') || rows === 1) return text;
    const words = text.trim().split(/\s+/);
    if (words.length < 2) return text;
    c.save();
    setup(c, face, 100, 0, -0.035);
    let lines = text,
      best = Infinity;
    const width = (s) => c.measureText(s).width;
    const breaks = [0];
    let full = 0;
    const widths = words.map((w) => {
      full += width(w);
      return full;
    });
    const space = width(' ');
    function split(start) {
      if (breaks.length < Math.min(rows, words.length)) {
        for (let i = start + 1; i <= words.length - (rows - breaks.length); i++) {
          breaks.push(i);
          split(i);
          breaks.pop();
        }
        return;
      }
      const lengths = breaks.map((j, k) => {
        const end = breaks[k + 1] || words.length;
        return widths[end - 1] - (widths[j - 1] || 0) + (end - j - 1) * space;
      });
      const score = Math.max(...lengths) * 2 - Math.min(...lengths);
      if (score < best) {
        best = score;
        lines = breaks.map((j, k) => words.slice(j, breaks[k + 1]).join(' ')).join('\n');
      }
    }
    split(0);
    c.restore();
    return lines;
  }
  function design(state, style, report) {
    const [ink, paper, accent, tint] = state.value.colors.map((x) => x.hex);
    const title = type(state, 'display'),
      secondary = type(state, 'text');
    const word = state.value.emphasis.trim();
    const emphasis =
      word && pieces(state.value.headline, word).some((p) => p.accent)
        ? { word, face: secondary }
        : null;
    const visualFocus = state.value.artFit === 'contain' ? null : state.value.focus.visual;
    return {
      v: state.value,
      assets: state.assets,
      ink,
      paper,
      accent,
      tint,
      style,
      report,
      visualFocus,
      title,
      secondary,
      emphasis,
      body: emphasis ? title : secondary,
      mono: { label: 'IBM Plex Mono', family: 'IBM Plex Mono', weight: 400 },
    };
  }
  window.AuraDraw = {
    rgb,
    light,
    contrast,
    mix,
    legible,
    seed,
    canvas,
    grain,
    box,
    stroke,
    dot,
    cut,
    transform,
    gradient,
    put,
    label,
    balance,
    design,
  };
})();
