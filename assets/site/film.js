{
  // The film loads only when someone plays it or picks a chapter.
  for (const box of document.querySelectorAll('.film')) {
    const film = box.querySelector('video'), go = box.querySelector('.film-go'), no = box.querySelector('.film-no');
    const parts = [...box.querySelectorAll('.film-parts button')];
    // A film on YouTube. Nothing is asked of YouTube until someone plays it.
    const tube = box.querySelector('[data-youtube]');
    if (tube) {
      const start = (t) => {
        const f = document.createElement('iframe');
        f.src = `https://www.youtube-nocookie.com/embed/${encodeURIComponent(tube.dataset.youtube)}?autoplay=1&playsinline=1&rel=0&start=${Math.ceil(t)}`;
        f.title = go.getAttribute('aria-label'); f.allow = 'autoplay; encrypted-media; fullscreen; picture-in-picture'; f.allowFullscreen = true; f.referrerPolicy = 'strict-origin-when-cross-origin';
        tube.replaceChildren(f);
        const r = tube.getBoundingClientRect(); if (r.top < 60 || r.bottom > innerHeight) tube.scrollIntoView({ block: 'center', behavior: 'smooth' });
      };
      go.addEventListener('click', () => start(0));
      for (const b of parts) b.addEventListener('click', () => start(+b.dataset.t));
      continue;
    }
    const mark = () => {
      let on = null;
      if (!go.isConnected || go.hidden) for (const b of parts) if (film.currentTime >= b.dataset.t - 0.1) on = b;
      for (const b of parts) b === on ? b.setAttribute('aria-current', 'true') : b.removeAttribute('aria-current');
    };
    // Some servers can't send part of a file, which Safari and jumps need. Then the whole film is fetched first.
    let whole = null;
    const fetchAll = (t) => whole ??= (async () => {
      no.hidden = false; no.textContent = 'Loading the film.';
      try {
        const r = await fetch(film.getAttribute('src')); if (!r.ok) throw 0;
        const all = +r.headers.get('content-length'), got = []; let n = 0;
        for (const from = r.body.getReader(); ;) {
          const { done, value } = await from.read(); if (done) break;
          got.push(value); n += value.length;
          no.textContent = all >= n ? `Loading the film, ${Math.round(100 * n / all)}%.` : `Loading the film, ${Math.round(n / 1e6)} MB so far.`;
        }
        film.src = URL.createObjectURL(new Blob(got, { type: 'video/mp4' })); play(t);
      } catch {
        whole = null; film.controls = false; go.hidden = false; no.hidden = false; no.textContent = 'The film did not load. Check your connection and try again.'; mark();
      }
    })();
    const play = (t) => {
      go.hidden = true; no.hidden = true; film.controls = true;
      if (t !== undefined) {
        const jump = () => { if (t > 1 && !whole && !(film.seekable.length && film.seekable.end(0) > t)) fetchAll(t); else film.currentTime = t; };
        film.readyState ? jump() : film.addEventListener('loadedmetadata', jump, { once: true });
      }
      film.play().catch(() => {}); // refused, or stopped by a new jump: the controls stay
    };
    go.addEventListener('click', () => { play(); film.focus(); });
    for (const b of parts) b.addEventListener('click', () => {
      play(+b.dataset.t);
      const r = film.getBoundingClientRect();
      if (r.top < 60 || r.bottom > innerHeight) film.scrollIntoView({ block: 'center', behavior: 'smooth' });
    });
    film.addEventListener('timeupdate', mark); film.addEventListener('seeked', mark);
    film.addEventListener('error', () => { if (whole) return; fetchAll(film.currentTime || undefined); });
  }
}
