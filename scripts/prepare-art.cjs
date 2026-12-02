const fs = require('node:fs/promises');
const path = require('node:path');
const sharp = require(process.env.GRASP_SHARP_MODULE || 'sharp');

async function thumbnail(source, dest, width, height) {
  await sharp(source).resize(width, height, { fit: 'cover' }).webp({ quality: 83 }).toFile(dest);
}

async function main() {
  const workspace = process.argv[2];
  if (!workspace) throw new Error('Provide the Grasp image workspace path');
  const artwork = path.join(workspace, 'artwork');
  const output = path.join(workspace, '.build', 'site-assets');
  const thumbs = path.join(output, 'thumbs');
  await fs.mkdir(thumbs, { recursive: true });
  const crops = JSON.parse(await fs.readFile(path.join(workspace, '.build', 'q-comic-crops.json'), 'utf8'));
  const stories = [['q-why-sandbox', 1], ['q-e2b-sandbox', 2]];
  for (const [name, frame] of stories) {
    const source = path.join(artwork, `${name}.png`);
    await sharp(source).extract(crops[name][frame])
      .resize(544, 448, {fit: 'contain', background: '#f6f0fa'}).webp({quality: 87})
      .toFile(path.join(output, `${name}-preview.webp`));
    await thumbnail(source, path.join(output, `${name}-panels.webp`), 1110, 370);
  }
  const numbers = (await fs.readdir(path.join(workspace, 'images')))
    .flatMap(name => /^grasp-(\d{3})\.webp$/.exec(name)?.[1] || []);
  for (const number of numbers) {
    const thumb = path.join(thumbs, `${number}.webp`);
    const previous = await fs.stat(thumb).catch(() => null);
    const source = path.join(artwork, `${number}.png`);
    const original = await fs.stat(source);
    if (!previous || original.mtimeMs > previous.mtimeMs) await thumbnail(source, thumb, 280, 170);
  }
  console.log(`${numbers.length} question thumbnails`);
}

main().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
