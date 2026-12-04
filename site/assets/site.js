const search = document.querySelector('[data-archive-search]');
if (search) {
  const groups = [...document.querySelectorAll('[data-month]')];
  const month = document.querySelector('[data-archive-month]');
  const counter = document.querySelector('[data-archive-count]');
  const empty = document.querySelector('[data-archive-empty]');
  const normalize = value => value.normalize('NFD').replace(/\p{Diacritic}/gu, '').toLowerCase();
  const items = groups.flatMap(group => [...group.querySelectorAll('[data-archive-item]')].map(item =>
    ({item, month: group.dataset.month, text: normalize(item.textContent + ' ' + item.dataset.searchText)})));
  function filter() {
    const words = normalize(search.value.trim()).split(/\s+/).filter(Boolean);
    let count = 0;
    for (const entry of items) {
      entry.item.hidden = Boolean(month.value && month.value !== entry.month) || !words.every(word => entry.text.includes(word));
      if (!entry.item.hidden) count++;
    }
    for (const group of groups) group.hidden = !group.querySelector('[data-archive-item]:not([hidden])');
    counter.textContent = words.length || month.value ? `${count} / ${items.length} zpráv` : `${items.length} zpráv`;
    empty.hidden = count !== 0;
  }
  search.addEventListener('input', filter);
  month.addEventListener('change', filter);
  document.querySelector('[data-archive-reset]').addEventListener('click', () => {
    search.value = month.value = '';
    filter();
    search.focus();
  });
  window.addEventListener('pageshow', filter);
  filter();
}
const freshness = document.querySelector('[data-assessment-time]');
if (freshness) {
  const age = (Date.now() - Date.parse(freshness.dataset.assessmentTime)) / 3600000;
  if (age > 48) {
    freshness.hidden = false;
    freshness.textContent = `Poslední vyhodnocení je starší než ${Math.floor(age / 24)} dny. Údaje níže platí k uvedené uzávěrce.`;
  }
}

