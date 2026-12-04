// Without JavaScript the two links lead to consecutive, fully readable sections.
(() => {
  const links = [...document.querySelectorAll('.forecast-horizons a')];
  if (!links.length) return;
  const panels = links.map(link => document.getElementById(link.hash.slice(1)));

  function select(panel) {
    panels.forEach((element, i) => {
      element.hidden = element !== panel;
      if (element === panel) links[i].setAttribute('aria-current', 'true');
      else links[i].removeAttribute('aria-current');
    });
  }

  function followFragment() {
    const target = document.getElementById(location.hash.slice(1));
    if (!target) {
      select(panels[0]);
      return;
    }
    const panel = target.closest('.forecast-panel');
    if (panel) select(panel);
    for (let detail = target.closest('details'); detail; detail = detail.parentElement.closest('details')) {
      detail.open = true;
    }
    target.scrollIntoView({block: 'start'});
  }

  for (const [index, link] of links.entries()) {
    link.addEventListener('click', event => {
      if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      if (link.hash !== location.hash) {
        // Some file viewers permit fragment links but restrict the History API.
        try { history.pushState(null, '', link.hash); }
        catch { return; }
      }
      event.preventDefault();
      select(panels[index]);
    });
  }
  // An already-visited link can target a disclosure the reader has closed since.
  document.addEventListener('click', event => {
    const link = event.target.closest('a[href^="#"]');
    if (link && !event.defaultPrevented && link.hash === location.hash) followFragment();
  });
  select(panels[0]);
  window.addEventListener('hashchange', followFragment);
  followFragment();
})();
