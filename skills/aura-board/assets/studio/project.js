/* A portable board contains only its chosen inputs. Evidence and undo history stay in this tab. */
(() => {
  'use strict';
  const faces = {
    'Bricolage Grotesque': { family: 'Bricolage', weight: 700 },
    'DM Sans': { family: 'DM Sans', weight: 500 },
    Fraunces: { family: 'Fraunces', weight: 530 },
    'IBM Plex Mono': { family: 'IBM Plex Mono', weight: 400 },
  };
  const styles = {
    signal: {
      name: 'Signal',
      description: 'A line swells with the sound. The headline leads from the left.',
    },
    fold: {
      name: 'Fold',
      description: 'A pleated form catches the light. Type sits beneath it like a caption.',
    },
    block: { name: 'Cut', description: 'Heavy type and solid shapes share a tight, offset grid.' },
  };
  const fields = { name: 64, headline: 90, emphasis: 32, detail: 70, action: 34, address: 64 };
  const slots = {
    logo: 'Logo',
    visual: 'Hero artwork',
    print: 'Physical mockup',
    screen: 'Desktop capture',
    phone: 'Phone capture',
    display: 'Display font',
    text: 'Second font',
  };
  const format = 'aura-board/1';
  const routes = Object.keys(styles);
  const sample = AuraDemo.Soundcheck;
  const blank = {
    ...sample,
    name: '',
    headline: '',
    detail: '',
    action: '',
    address: '',
    mark: false,
    object: 'print',
    colors: [
      { name: 'Ink', hex: '#192A38' },
      { name: 'Paper', hex: '#F9F7F1' },
      { name: 'Accent', hex: '#216475' },
      { name: 'Tint', hex: '#C3DDDC' },
    ],
  };
  const copy = (value) => JSON.parse(JSON.stringify(value));
  const templates = (demo) => copy(demo ? sample : blank);
  const invalid = (bad, msg) => {
    if (bad) throw new Error(msg);
  };
  const enumValue = (v, list, what) => {
    invalid(!list.includes(v), 'Unknown ' + what + '. Choose ' + list.join(', ') + '.');
    return v;
  };
  const fileLimit = 10 * 1024 * 1024,
    projectLimit = 48 * 1024 * 1024;
  function string(v, max, field, lines = false) {
    invalid(
      typeof v !== 'string' ||
        v.length > max ||
        /[\u0000-\u0008\u000B-\u001F]/.test(v) ||
        (!lines && v.includes('\n')),
      'Check ' + field + ' (up to ' + max + ' characters).'
    );
    return v;
  }
  function cleanFile(slot, f) {
    invalid(
      !f || typeof f !== 'object' || typeof f.data !== 'string',
      'Missing data for ' + slot + '.'
    );
    const title = string(f.name, 160, 'file name');
    const font = ['display', 'text'].includes(slot);
    const sep = f.data.indexOf(',');
    const mime = f.data.slice(0, sep);
    const allowed = (
      font
        ? ['font/woff2', 'font/woff', 'font/otf', 'font/ttf']
        : ['image/png', 'image/jpeg', 'image/webp', 'image/svg+xml']
    ).map((v) => 'data:' + v + ';base64');
    invalid(
      sep < 0 || !allowed.includes(mime),
      'Choose ' +
        (font ? 'a WOFF2, WOFF, OTF or TTF font' : 'a PNG, JPG, WebP or SVG') +
        ' for ' +
        slots[slot] +
        '.'
    );
    invalid(f.data.length > Math.ceil(fileLimit / 3) * 4 + 80, 'Use files under 10 MiB each.');
    const payload = f.data.slice(sep + 1);
    invalid(
      payload.length === 0 || payload.length % 4 || /[^a-z0-9+/=]/i.test(payload),
      'Invalid file encoding for ' + slot + '.'
    );
    const out = { name: title, data: f.data };
    if (!font && f.alt) out.alt = string(f.alt, 320, 'image description').trim();
    if (font)
      out.family = string(
        f.family || title.replace(/\.(woff2?|ttf|otf)$/i, '') || 'Custom',
        72,
        'font label'
      );
    return out;
  }
  function validate(input) {
    invalid(
      !input || input.format !== format,
      'Open an Aura board project. Import observations or resolved tokens from the Palette tab.'
    );
    const obj = templates(false);
    for (const k of Object.keys(input))
      invalid(!Object.hasOwn(obj, k), 'Unknown project setting “' + k + '”.');
    for (const [key, n] of Object.entries(fields))
      obj[key] = string(input[key] ?? '', n, key, key === 'headline');
    obj.style = enumValue(input.style ?? obj.style, routes, 'direction');
    obj.object = enumValue(input.object ?? obj.object, ['print', 'record'], 'object');
    obj.artFit = enumValue(input.artFit ?? obj.artFit, ['cover', 'contain'], 'artwork fit');
    obj.paper = enumValue(input.paper ?? obj.paper, ['light', 'dark'], 'logo field');
    obj.seed = input.seed ?? obj.seed;
    invalid(
      !Number.isInteger(obj.seed) || obj.seed < 1 || obj.seed > 99,
      'Choose a variation from 1 to 99.'
    );
    obj.mark = input.mark ?? false;
    invalid(typeof obj.mark !== 'boolean', 'Choose true or false for mark.');
    for (const key of ['display', 'text'])
      obj[key] = enumValue(input[key] ?? obj[key], Object.keys(faces), 'typeface');
    if (input.colors !== undefined) {
      invalid(
        !Array.isArray(input.colors) || input.colors.length !== 4,
        'Choose four colors for this study.'
      );
      obj.colors = input.colors.map((t) => {
        invalid(
          typeof t?.hex !== 'string' || !/^#[0-9a-f]{6}$/i.test(t.hex),
          'Supply each color as #RRGGBB.'
        );
        return { name: string(t.name, 24, 'color label'), hex: t.hex.toUpperCase() };
      });
    }
    for (const [slot, pair] of Object.entries(input.focus || {})) {
      enumValue(slot, Object.keys(obj.focus), 'crop');
      invalid(
        !Array.isArray(pair) ||
          pair.length !== 2 ||
          pair.some((v) => !Number.isFinite(v) || v < 0 || v > 100),
        'Use a focus point from 0 to 100 on each axis.'
      );
      obj.focus[slot] = [...pair];
    }
    invalid(
      input.assets != null && (Array.isArray(input.assets) || typeof input.assets !== 'object'),
      'Supply an object of assets.'
    );
    let size = 0;
    for (const [slot, file] of Object.entries(input.assets || {})) {
      enumValue(slot, Object.keys(slots), 'placement');
      obj.assets[slot] = cleanFile(slot, file);
      size += file.data.length;
    }
    invalid(
      size > projectLimit - 32768,
      'Use a smaller combination of files (48 MiB per saved project).'
    );
    if (obj.name !== 'Overtone' || obj.assets.logo) obj.mark = false;
    return obj;
  }
  async function readFile(slot, file) {
    invalid(!file || file.size > fileLimit, 'Use a file under 10 MiB.');
    const ext = file.name.split('.').pop().toLowerCase();
    const type = ['woff2', 'woff', 'ttf', 'otf'].includes(ext) ? 'font/' + ext : file.type;
    const data = await new Promise((ok, fail) => {
      const reader = new FileReader();
      reader.onload = () => ok(reader.result);
      reader.onerror = () => fail(Error('Could not read ' + file.name + '.'));
      reader.readAsDataURL(new Blob([file], { type }));
    });
    return cleanFile(slot, { data, name: file.name });
  }
  async function json(file) {
    invalid(!file || file.size > projectLimit, 'Choose a JSON file under 48 MiB.');
    try {
      return JSON.parse(await file.text());
    } catch {
      throw Error('Could not read JSON from ' + file.name + '.');
    }
  }
  function svgBounds(data) {
    const xml = new DOMParser().parseFromString(
      new TextDecoder().decode(Uint8Array.from(atob(data.split(',')[1]), (x) => x.charCodeAt(0))),
      'image/svg+xml'
    );
    const root = xml.documentElement;
    invalid(
      root.localName !== 'svg' ||
        !!xml.querySelector(
          'parsererror,foreignObject,script,animate,animateTransform,animateMotion,set'
        ),
      'Use a static, self-contained SVG or PNG.'
    );
    const vb = (root.getAttribute('viewBox') || '')
      .trim()
      .split(/[\s,]+/)
      .map(Number);
    return vb.length === 4 && vb[2] > 0 && vb[3] > 0 ? vb[2] / vb[3] : null;
  }
  let serial = 0;
  async function loadAsset(slot, file) {
    if (slot === 'display' || slot === 'text') {
      const family = 'LocalFace' + ++serial;
      try {
        const bytes = Uint8Array.from(atob(file.data.split(',')[1]), (x) => x.charCodeAt(0));
        const face = await new FontFace(family, bytes.buffer).load();
        return { label: file.family, family, weight: 400, face };
      } catch {
        throw Error('Could not decode ' + file.name + '. Use a working static or variable font.');
      }
    }
    try {
      // Keep the artwork in the browser's image context. Never inject its markup.
      const svg = file.data.startsWith('data:image/svg+xml');
      const ratio = svg ? svgBounds(file.data) : null;
      const image = new Image();
      image.src = file.data;
      await image.decode();
      const w = image.naturalWidth,
        h = image.naturalHeight;
      invalid(!w || !h || w * h > 50e6, 'Use artwork up to 50 megapixels.');
      return { image, ratio: ratio || w / h, svg };
    } catch (e) {
      throw Error(
        'Could not place ' + file.name + '. Use a static, self-contained image up to 50 megapixels.'
      );
    }
  }
  async function prepare(raw, previous) {
    const value = validate(raw);
    const pairs = await Promise.all(
      Object.entries(value.assets).map(async ([slot, file]) => {
        if (previous?.value.assets[slot]?.data === file.data) {
          const loaded = { ...previous.assets[slot] };
          if (file.family) loaded.label = file.family;
          return [slot, loaded];
        }
        return [slot, await loadAsset(slot, file)];
      })
    );
    const assets = Object.fromEntries(pairs);
    await Promise.all(
      Object.values(faces).map((f) => document.fonts.load(f.weight + ' 34px "' + f.family + '"'))
    );
    return { value, assets };
  }
  function use(next, old) {
    for (const key of ['display', 'text']) {
      const face = next.assets[key]?.face,
        prior = old?.assets[key]?.face;
      if (face === prior) continue;
      if (prior) document.fonts.delete(prior);
      if (face) document.fonts.add(face);
    }
    return next;
  }
  function type(state, slot) {
    const label = state.value[slot];
    return state.assets[slot] || { ...faces[label], label };
  }
  const slug = (s) =>
    s
      .trim()
      .toLowerCase()
      .normalize('NFKD')
      .replace(/[\u0300-\u036f]/g, '')
      .replace(/[^a-z0-9]+/g, '-')
      .replace(/^-|-$/g, '')
      .slice(0, 50) || 'identity';
  window.AuraProject = {
    templates,
    validate,
    prepare,
    use,
    readFile,
    json,
    projectLimit,
    faces,
    type,
    slots,
    routes,
    styles,
    fields,
    slug,
  };
})();
