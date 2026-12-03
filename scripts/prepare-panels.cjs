const fs = require('node:fs/promises');
const path = require('node:path');
const assert = require('node:assert/strict');
const sharp = require(process.env.GRASP_SHARP_MODULE || 'sharp');

const [workspace, originals, output, ...requested] = process.argv.slice(2);

function whiteGutter(pixels, info, vertical) {
  const length = vertical ? info.width : info.height;
  const cross = vertical ? info.height : info.width;
  const scanStart = Math.floor(length * 0.42);
  const scanEnd = Math.ceil(length * 0.58);
  const candidates = [];
  for (let axis = scanStart; axis < scanEnd; axis++) {
    let white = 0;
    for (let point = 0; point < cross; point++) {
      const index = (vertical ? point * info.width + axis : axis * info.width + point) * 3;
      const sample = pixels.subarray(index, index + 3);
      if (Math.min(...sample) >= 237 && Math.max(...sample) - Math.min(...sample) <= 14) white++;
    }
    if (white / cross < 0.86) continue;
    const last = candidates.at(-1);
    if (last && last[1] === axis) last[1]++;
    else candidates.push([axis, axis + 1]);
  }
  return candidates.sort((a, b) => (b[1] - b[0]) - (a[1] - a[0]))[0];
}

async function regionsFor(source, size, number) {
  const { data, info } = await sharp(source).resize({ width: 360 }).removeAlpha().toColourspace('srgb')
    .raw().toBuffer({ resolveWithObject: true });
  const xGutter = whiteGutter(data, info, true);
  const yGutter = whiteGutter(data, info, false);
  assert.ok(xGutter && yGutter, `${number} needs reviewed panel bounds`);
  const x = xGutter.map(pixel => Math.round(pixel * size.width / info.width));
  const y = yGutter.map(pixel => Math.round(pixel * size.height / info.height));
  const columns = [[0, x[0]], [x[1], size.width]];
  const rows = [[0, y[0]], [y[1], size.height]];
  return rows.flatMap(([top, bottom]) => columns.map(([left, right]) => ({
    left, top, width: right - left, height: bottom - top,
  })));
}

async function writePanels(source, slug, regions, width, height) {
  const destination = path.join(output, slug);
  await fs.mkdir(destination, { recursive: true });
  for (const [index, region] of regions.entries()) {
    await sharp(source).extract(region).resize(width, height, { fit: 'cover' })
      .webp({ quality: 91 }).toFile(path.join(destination, `${index + 1}.webp`));
  }
  console.log(`${slug}: ${regions.length} panels`);
}

async function main() {
  assert.ok(workspace && originals && output, 'Provide the image workspace, source strips and output directory');
  const opening = JSON.parse(await fs.readFile(path.join(workspace, '.build', 'q-comic-crops.json'), 'utf8'));
  const overrides = JSON.parse(await fs.readFile(path.join(originals, 'crops.json'), 'utf8').catch(error => {
    if (error.code === 'ENOENT') return '{}';
    throw error;
  }));
  const slugs = requested.length ? requested : [...Object.keys(opening), ...((await fs.readdir(originals))
    .flatMap(name => /^(\d{3})\.png$/.exec(name)?.[1] || []))];
  for (const slug of slugs) {
    if (slug in opening) {
      await writePanels(path.join(workspace, 'artwork', `${slug}.png`), slug, opening[slug], 900, 900);
      continue;
    }
    assert.match(slug, /^\d{3}$/);
    const source = path.join(originals, `${slug}.png`);
    const regions = overrides[slug] || await regionsFor(source, await sharp(source).metadata(), slug);
    assert.equal(regions.length, 4, slug);
    await writePanels(source, slug, regions, 900, 600);
  }
}

main().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
