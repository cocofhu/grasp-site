// With JavaScript disabled these same links lead to five ordinary, visible sections.
(() => {
  const nav = document.querySelector('.directory-links');
  const tabs = Array.from(nav.querySelectorAll('a'));
  const panels = tabs.map(tab => document.getElementById(tab.hash.slice(1)));
  const region = document.querySelector('.directory-groups');
  const languageLink = document.querySelector('.language-link');
  const narrow = window.matchMedia('(max-width: 49rem)');

  nav.setAttribute('role', 'tablist');
  function setOrientation() {
    nav.setAttribute('aria-orientation', narrow.matches ? 'horizontal' : 'vertical');
  }
  setOrientation();
  narrow.addEventListener('change', setOrientation);
  tabs.forEach((tab, index) => {
    tab.setAttribute('role', 'tab');
    tab.setAttribute('aria-controls', panels[index].id);
    panels[index].setAttribute('role', 'tabpanel');
    panels[index].setAttribute('aria-labelledby', tab.id);
    panels[index].tabIndex = 0;
  });
  region.dataset.tabbed = '';

  function readLocation() {
    const selected = tabs.find(tab => tab.hash === location.hash) || tabs[0];
    tabs.forEach((tab, index) => {
      const active = tab === selected;
      tab.tabIndex = active ? 0 : -1;
      tab.setAttribute('aria-selected', String(active));
      panels[index].hidden = !active;
    });
    const counterpart = new URL(languageLink.href);
    counterpart.hash = location.hash;
    languageLink.href = counterpart.href;
  }

  function select(tab) {
    if (location.hash !== tab.hash) history.pushState(null, '', tab.hash);
    readLocation();
  }

  nav.addEventListener('click', event => {
    const tab = event.target.closest('a');
    if (!tab || event.button !== 0 || event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
    event.preventDefault();
    select(tab);
  });

  nav.addEventListener('keydown', event => {
    const index = tabs.indexOf(event.target);
    if (index < 0 || event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
    const previous = narrow.matches ? 'ArrowLeft' : 'ArrowUp';
    const next = narrow.matches ? 'ArrowRight' : 'ArrowDown';
    let target;
    switch (event.key) {
      case previous: target = tabs[(index + tabs.length - 1) % tabs.length]; break;
      case next: target = tabs[(index + 1) % tabs.length]; break;
      case 'Home': target = tabs[0]; break;
      case 'End': target = tabs[tabs.length - 1]; break;
      case ' ': target = tabs[index]; break;
      default: return;
    }
    event.preventDefault();
    select(target);
    target.focus();
  });

  window.addEventListener('popstate', readLocation);
  window.addEventListener('hashchange', readLocation);
  readLocation();
})();
