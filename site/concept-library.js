const controls = document.querySelector('.library-controls');
const cards = [...document.querySelectorAll('.question-preview')];
const query = document.querySelector('#query');
const stage = document.querySelector('#stage');
const ready = document.querySelector('#ready-only');
const summary = document.querySelector('#result-summary');
const pagination = document.querySelector('.pagination');
const previous = document.querySelector('#previous');
const next = document.querySelector('#next');
const pageLabel = document.querySelector('#page-label');
const pageSize = 24;
const params = new URLSearchParams(location.search);
let currentPage = 1;

query.value = params.get('q') || '';
stage.value = params.get('stage') || '';
ready.checked = params.get('illustrated') === '1';
controls.hidden = false;
summary.hidden = false;

function update() {
  const term = query.value.trim().normalize('NFKC').toLowerCase();
  const exactNumber = /^\d{1,3}$/.test(term) ? term.padStart(3, '0') : '';
  const matching = cards.filter(card => {
    const { number, stage: step, topic, ready: hasImage } = card.dataset;
    const text = `${topic} ${card.textContent}`.normalize('NFKC').toLowerCase();
    const matches = exactNumber ? number === exactNumber : text.includes(term);
    return matches && (!stage.value || stage.value === step) && (!ready.checked || hasImage === '1');
  });
  const pages = Math.max(1, Math.ceil(matching.length / pageSize));
  currentPage = Math.min(currentPage, pages);
  const start = (currentPage - 1) * pageSize;
  const visible = new Set(matching.slice(start, start + pageSize));
  cards.forEach(card => { card.hidden = !visible.has(card); });
  summary.textContent = matching.length ? `找到 ${matching.length} 题` : '没有找到符合条件的问题';
  pagination.hidden = matching.length <= pageSize;
  previous.disabled = currentPage === 1;
  next.disabled = currentPage === pages;
  pageLabel.textContent = `第 ${currentPage} / ${pages} 页`;

  const url = new URL(location.href);
  for (const [key, value] of [['q', term], ['stage', stage.value], ['illustrated', ready.checked ? '1' : '']]) {
    if (value) url.searchParams.set(key, value);
    else url.searchParams.delete(key);
  }
  if (url.href !== location.href) history.replaceState(null, '', url);
}

function reset() {
  currentPage = 1;
  update();
}

function turnPage(direction) {
  currentPage += direction;
  update();
  document.querySelector('#library').scrollIntoView({ block: 'start' });
}

query.addEventListener('input', reset);
stage.addEventListener('change', reset);
ready.addEventListener('change', reset);
previous.addEventListener('click', () => turnPage(-1));
next.addEventListener('click', () => turnPage(1));
update();
