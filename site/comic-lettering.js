/* Comic lettering uses the faces and action areas marked in the original panel.
   Positions are measured again after fonts load or the reading column changes width. */
(() => {
  'use strict';
  const clamp = (n, min, max) => Math.max(min, Math.min(n, max));
  const box = (x, y, w, h) => ({ x, y, w, h });
  const area = b => b.w * b.h;

  function overlap(a, b) {
    const w = Math.max(0, Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x));
    const h = Math.max(0, Math.min(a.y + a.h, b.y + b.h) - Math.max(a.y, b.y));
    return w * h;
  }

  function marks(value, width, height) {
    if (!value) return [];
    return value.split(';').map(mark => {
      const [l, t, r, b] = mark.split(',').map(Number);
      return box(l * width / 100, t * height / 100, (r - l) * width / 100, (b - t) * height / 100);
    });
  }

  function markedArt(scene, width, height) {
    const faces = marks(scene.dataset.faces, width, height);
    const protectedAreas = faces.map(f => ({
      rect: box(f.x - f.w * .09, f.y - f.h * .13, f.w * 1.18, f.h * 1.20), weight: 160
    }));
    for (const rect of marks(scene.dataset.keep, width, height)) protectedAreas.push({ rect, weight: 72 });
    const detail = [...scene.dataset.detail].map((n, i) => ({
      rect: box(i % 6 * width / 6, Math.floor(i / 6) * height / 4, width / 6, height / 4),
      weight: Number(n) / 9,
    }));
    return { width, height, faces, protectedAreas, detail };
  }

  function obstruction(b, art) {
    let cost = 0;
    for (const {rect, weight} of art.protectedAreas) {
      cost += weight * overlap(b, rect) / Math.min(area(b), area(rect));
    }
    for (const {rect, weight} of art.detail) cost += 1.6 * weight * overlap(b, rect) / area(b);
    return cost;
  }

  function lineWidths(node, available, columnWidth) {
    node.style.width = 'max-content';
    const natural = Math.ceil(node.getBoundingClientRect().width);
    const choices = [.40, .49, .57, .66, .77, .89, .96].map(part => Math.round(Math.min(natural, available, Math.max(118, columnWidth * part))));
    return [...new Set(choices)];
  }

  function findPlace(node, art, slot, speaker, band = {}) {
    const {width, height} = art;
    const pad = Math.max(6, width * .017);
    const portrait = node.querySelector('.concept-panel__portrait');
    const inset = portrait ? portrait.getBoundingClientRect().width : 0;
    const gap = inset ? Math.max(10, inset * .27) : 0;
    const available = slot.right - slot.left - (inset + gap) - 2 * pad;
    const sizes = lineWidths(node, available, width);
    const spot = node.dataset.spot?.split(',').map(Number);
    let best;
    for (const w of sizes) {
      node.style.width = w + 'px';
      const h = node.getBoundingClientRect().height;
      if (w < sizes.at(-1) && (h > w * .87 || h > height * .72)) continue;
      // A balloon can break either ink border in a tight close-up. Reserve that
      // space inside the figure so it never crowds the evidence or the next panel.
      const inside = Math.min(h * .30, height * .49);
      const maxY = clamp(Math.min(band.maxTop ?? Infinity, (band.bottom ?? Infinity) - h), -h + inside, height - inside);
      const minY = clamp(band.top ?? -Infinity, -h + inside, maxY);
      const mouth = speaker ? {x: speaker.x + speaker.w * .5, y: speaker.y + speaker.h * .67} : null;
      const left = slot.left + pad, right = slot.right - pad - w;
      const offsets = [...new Set([left, left + (right - left) * .25, (left + right) / 2, left + (right - left) * .75, right,
        ...(speaker ? [mouth.x - w * .5, speaker.x - w - pad, speaker.x + speaker.w + pad] : [])].map(x => clamp(x, left, right)))];
      const levels = [pad, height * .12, height * .28, height * .48, height-h-pad,
        height-h*.78, height-h*.53, maxY, -h*.22, -h*.46, -h*.61, minY];
      if (spot) {
        offsets.push(clamp(width * spot[0] / 100 - w / 2, left, right));
        levels.push(height * spot[1] / 100 - h / 2);
      }
      if (speaker) levels.push(speaker.y - speaker.h * .14 - h - pad, mouth.y - h * .55, speaker.y + speaker.h + pad);
      for (const x of offsets) for (const level of levels) {
        const y = clamp(level, minY, maxY);
        const b = box(x, y, w, h);
        let score = obstruction(b, art);
        // Prefer an early reading position, a quiet background, and a short pointer.
        const below = Math.max(0, y + h - height) / h;
        score += 9 * (Math.max(0, -y) / h) ** 2 + 12 * below ** 2 + 1.6 * Math.max(0, y) / height;
        score += 1.45 * area(b) / (width * height) + .45 * Math.abs(w / h - 2.65);
        score += 12 * Math.max(0, h / w - .66) + 12 * Math.max(0, h / height - .5);
        if (spot) score += 10 * Math.hypot((x + w / 2) / width - spot[0] / 100, (y + h / 2) / height - spot[1] / 100);
        let target = mouth, cameo = null;
        if (mouth) {
          const nearX = clamp(mouth.x, x, x + w), nearY = clamp(mouth.y, y, y + h);
          const dx = nearX - mouth.x, dy = nearY - mouth.y, distance = Math.hypot(dx, dy) || 1;
          const radius = 1 / Math.hypot(dx / distance / (speaker.w * .54), dy / distance / (speaker.h * .63));
          const reach = Math.min(radius + 3, Math.max(0, distance - 8));
          target = {x: mouth.x + dx / distance * reach, y: mouth.y + dy / distance * reach};
          score += 12 * Math.max(0, distance - reach) / width;
          if (b.y > mouth.y) score += .68;
        } else {
          // Over an insert shot, show the speaking face at the edge of its balloon.
          const onLeft = x + w / 2 >= width / 2;
          const ax = onLeft ? x - gap - inset : x + w + gap;
          if (ax < pad - .5 || ax + inset > width - pad + .5) continue;
          const center = clamp(y + h * .53, inset * .42, height - inset * .42);
          cameo = box(ax, clamp(center, y + 6, y + h - 6) - inset / 2, inset, inset);
          score += obstruction(cameo, art) + 2 * Math.max(0, -cameo.y) / h;
          target = {x: onLeft ? ax + inset - 1 : ax + 1, y: cameo.y + inset * .55};
        }
        if (!best || score < best.score) best = {b, score, target, cameo};
      }
    }
    return best;
  }

  // Draw the perimeter and the tapered pointer as one continuous ink line.
  function outline(b, target, space) {
    const {x, w, h} = b, y = b.y + space;
    const tip = {x: target.x, y: target.y + space};
    const rx = Math.min(w * .24, h * .48, 38), ry = Math.min(h * .44, 29);
    const edges = [
      [[x + rx, y], [x + w - rx, y], [x + w, y], [0,-1]],
      [[x + w, y + ry], [x + w, y + h - ry], [x + w, y + h], [1,0]],
      [[x + w - rx, y + h], [x + rx, y + h], [x, y + h], [0,1]],
      [[x, y + h - ry], [x, y + ry], [x, y], [-1,0]],
    ];
    let choice, best = Infinity;
    edges.forEach(([a, z, , normal], i) => {
      const dx = z[0] - a[0], dy = z[1] - a[1], len = Math.hypot(dx, dy);
      const vx = dx / len, vy = dy / len, half = Math.min(9.5, len * .30);
      const projected = (tip.x - a[0]) * vx + (tip.y - a[1]) * vy;
      const loc = clamp(projected + clamp((len / 2 - projected) * .36, -21, 21), half, len - half);
      const cx = a[0] + vx * loc, cy = a[1] + vy * loc;
      const depth = (tip.x - cx) * normal[0] + (tip.y - cy) * normal[1];
      const rank = Math.hypot(tip.x - cx, tip.y - cy) + (depth < 1 ? 10000 : 0);
      if (rank < best) {best = rank; choice = {i, cx, cy, vx, vy, half, depth};}
    });
    const pair = (a,b) => a.toFixed(1) + ' ' + b.toFixed(1);
    let d = 'M' + pair(...edges[0][0]);
    edges.forEach(([a,z,corner,normal], i) => {
      if (i === choice.i && choice.depth > 1) {
        const {cx,cy,vx,vy,half,depth} = choice;
        const bend = Math.min(depth * .6, 23);
        d += ' L' + pair(cx-vx*half,cy-vy*half);
        const distance = Math.hypot(tip.x-cx, tip.y-cy);
        const reach = Math.min(1, Math.max(30, Math.min(w*.25, 58)) / distance);
        const end = pair(cx + (tip.x-cx)*reach, cy + (tip.y-cy)*reach);
        d += ' Q'+pair(cx-vx*half*.5+normal[0]*bend,cy-vy*half*.5+normal[1]*bend)+' '+end;
        d += ' Q'+pair(cx+vx*half*.2+normal[0]*bend*.8,cy+vy*half*.2+normal[1]*bend*.8)+' '+pair(cx+vx*half,cy+vy*half);
      }
      d += ' L'+pair(...z)+' Q'+pair(...corner)+' '+pair(...edges[(i+1)%4][0]);
    });
    return d + ' Z';
  }

  function compose(scene) {
    const img = scene.querySelector('img');
    const width = scene.clientWidth;
    if (!width) return;
    const height = width * Number(img.getAttribute('height')) / Number(img.getAttribute('width'));
    const art = markedArt(scene, width, height);
    const balloons = [...scene.querySelectorAll('.concept-panel__balloon')];
    scene.dataset.lettered = '';
    const faces = balloons.map(node => art.faces[Number(node.dataset.face)]);
    let slots = balloons.map(() => ({left: 0, right: width}));
    let bands = [];
    const stacked = balloons.length === 2 && width < 16 * parseFloat(getComputedStyle(balloons[0]).fontSize);
    if (stacked) {
      // With enlarged type the exchange reads top to bottom across the full page.
      bands = [{bottom: height * .5 - 4}, {top: height * .5 + 4}];
    } else if (balloons.length === 2) {
      const firstLeft = !faces[0] || !faces[1] || faces[0].x < faces[1].x;
      const split = width * (firstLeft ? .44 : .56);
      slots = [{left: 0, right: split}, {left: split, right: width}];
      if (!firstLeft) slots.reverse();
    }
    const positions = balloons.map((node,i) => findPlace(node, art, slots[i], faces[i], bands[i]));
    if (!stacked && positions.length === 2 && positions[0].b.y > positions[1].b.y + 12) {
      positions[0] = findPlace(balloons[0], art, slots[0], faces[0], {maxTop: positions[1].b.y + 12});
    }
    const headroom = Math.ceil(Math.max(0, ...positions.map(({b,cameo}) => -Math.min(b.y, cameo?.y ?? b.y) + 2)));
    const footroom = Math.ceil(Math.max(0, ...positions.map(({b,cameo}) => Math.max(b.y+b.h, cameo ? cameo.y+cameo.h : 0) - height + 2)));
    return {scene, width, height, balloons, positions, headroom, footroom};
  }

  function paint({scene, width, height, balloons, positions}, space, foot) {
    scene.style.setProperty('--lettering-space', space+'px');
    scene.style.setProperty('--lettering-foot', foot+'px');
    const svg = scene.querySelector('.concept-panel__ink');
    svg.setAttribute('viewBox', '0 0 '+width+' '+(height+space+foot));
    svg.replaceChildren();
    positions.forEach(({b,target,cameo}, i) => {
      const node = balloons[i];
      node.style.width = b.w+'px';
      node.style.setProperty('--balloon-x', b.x+'px');
      node.style.setProperty('--balloon-y', (b.y+space)+'px');
      if (cameo) {
        node.style.setProperty('--inset-x', (cameo.x-b.x-node.clientLeft)+'px');
        node.style.setProperty('--inset-y', (cameo.y-b.y-node.clientTop)+'px');
      }
      const path = document.createElementNS('http://www.w3.org/2000/svg','path');
      path.setAttribute('d', outline(b,target,space));
      svg.append(path);
    });
  }

  function letter(strip) {
    const panels = [...strip.querySelectorAll('.concept-panel__scene')].map(compose);
    if (panels.some(panel => !panel)) return;
    const columns = getComputedStyle(strip).gridTemplateColumns.split(' ').length;
    for (let i = 0; i < panels.length; i += columns) {
      const row = panels.slice(i, i + columns);
      const space = Math.max(...row.map(panel => panel.headroom));
      const foot = Math.max(...row.map(panel => panel.footroom));
      for (const panel of row) paint(panel, space, foot);
    }
  }

  const strips = [...document.querySelectorAll('.concept-panels')];
  const measurements = new WeakMap();
  function sizeKey(strip) {
    const font = getComputedStyle(strip.querySelector('.concept-panel__balloon'));
    return [strip.clientWidth, font.fontSize, font.lineHeight, font.letterSpacing].join('/');
  }
  const observer = new ResizeObserver(entries => {
    for (const {target} of entries) {
      const strip = target.closest('.concept-panels');
      const size = sizeKey(strip);
      if (measurements.get(strip) !== size) {
        measurements.set(strip, size);
        letter(strip);
      }
    }
  });
  for (const strip of strips) {
    letter(strip);
    measurements.set(strip, sizeKey(strip));
    observer.observe(strip);
    observer.observe(strip.querySelector('.concept-panel__balloon p'));
  }
  const reletter = () => strips.forEach(letter);
  document.fonts.ready.then(reletter);
  document.fonts.addEventListener('loadingdone', reletter);
  window.addEventListener('beforeprint', reletter);
})();
