// The MCP page, and its band on the Overview page: a copy button on every example, and tabs for the ways to connect. Without this script everything is still on the page.
{
  const copy = (text, label) => {
    const b = document.createElement('button'); b.type = 'button'; b.className = 'mp-copy'; b.textContent = 'Copy'; b.setAttribute('aria-label', label);
    b.addEventListener('click', async () => {
      try { await navigator.clipboard.writeText(text); b.textContent = 'Copied'; } catch { b.textContent = 'Select and copy'; }
      setTimeout(() => { b.textContent = 'Copy'; }, 2000);
    });
    return b;
  };
  // The Earth turns only while it is on screen, and never by itself for anyone who asks for less motion or less data.
  const earth = document.querySelector('.mp-earth');
  if (earth) {
    const calm = matchMedia('(prefers-reduced-motion: reduce)'), button = document.createElement('button'); button.type = 'button';
    let on = !calm.matches && !navigator.connection?.saveData, seen = true;
    const say = () => { button.textContent = on ? 'Pause the globe' : 'Turn the globe'; };
    const run = () => { if (on && seen) earth.play().catch((e) => { if (e.name === 'NotAllowedError') { on = false; say(); } }); else earth.pause(); say(); };
    button.addEventListener('click', () => { on = !on; run(); });
    calm.addEventListener('change', () => { on = !calm.matches; run(); });
    new IntersectionObserver(([e]) => { seen = e.isIntersecting; run(); }).observe(earth);
    document.querySelector('.mp-credit').append(button); say();
  }
  for (const pre of document.querySelectorAll('pre.mp-code')) {
    const box = document.createElement('div'); box.className = 'mp-codebox'; pre.before(box); box.append(pre, copy(pre.textContent, 'Copy this example')); pre.tabIndex = 0;
  }
  for (const address of document.querySelectorAll('#mcp-addr, #ov-addr')) address.after(copy(address.textContent, 'Copy the address'));
  for (const set of document.querySelectorAll('.mp-tabs')) {
    const panes = [...set.children], bar = document.createElement('div'); bar.className = 'mp-bar'; bar.setAttribute('role', 'tablist'); bar.setAttribute('aria-label', 'Ways to connect');
    const pick = (n, focus) => panes.forEach((p, i) => { p.hidden = i !== n; const t = bar.children[i]; t.setAttribute('aria-selected', String(i === n)); t.tabIndex = i === n ? 0 : -1; if (i === n && focus) t.focus(); });
    panes.forEach((p, i) => {
      const t = document.createElement('button'), h = p.querySelector('h3'); t.type = 'button'; t.id = p.id + '-tab'; t.textContent = h.textContent; t.setAttribute('role', 'tab'); t.setAttribute('aria-controls', p.id);
      p.setAttribute('role', 'tabpanel'); p.setAttribute('aria-labelledby', t.id); h.hidden = true;
      t.addEventListener('click', () => pick(i));
      t.addEventListener('keydown', (e) => { const n = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: panes.length - 1 }[e.key]; if (n !== undefined) { e.preventDefault(); pick((n + panes.length) % panes.length, true); } });
      bar.append(t);
    });
    set.prepend(bar); const at = panes.findIndex((p) => '#' + p.id === location.hash); pick(at < 0 ? 0 : at);
  }
}
