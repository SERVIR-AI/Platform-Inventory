// Marks the section being read in the contents list of a methods page.
(() => {
  const nav = document.querySelector('.mf-toc');
  if (!nav || !('IntersectionObserver' in window)) return;
  const links = new Map([...nav.querySelectorAll('a')].map(a => [a.hash.slice(1), a]));
  const seen = new Set();
  let now = null;
  const mark = id => {
    if (!id || id === now) return;
    if (now) links.get(now).removeAttribute('aria-current');
    now = id;
    const a = links.get(id);
    a.setAttribute('aria-current', 'true');
    if (nav.scrollWidth > nav.clientWidth) nav.scrollLeft = a.offsetLeft - nav.offsetLeft - 20;
  };
  const watch = new IntersectionObserver(entries => {
    for (const e of entries) e.isIntersecting ? seen.add(e.target.id) : seen.delete(e.target.id);
    mark([...links.keys()].find(id => seen.has(id)));
  }, { rootMargin: '-90px 0px -55% 0px' });
  for (const id of links.keys()) watch.observe(document.getElementById(id));
})();
