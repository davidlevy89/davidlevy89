// Prototype only: added by build_prototype.py, not part of the site.
{
  const say = (m) => parent !== window && parent.postMessage({ ets: 1, ...m }, '*');
  const page = document.documentElement.dataset.page;
  document.addEventListener('click', (e) => {
    const a = e.target.closest('a');
    if (!a) return;
    if (a.dataset.go) { if (parent !== window) { e.preventDefault(); say({ go: a.dataset.go, at: a.dataset.at || '' }); } return; }
    if (a.dataset.missing) { e.preventDefault(); say({ toast: 'העמוד ' + a.dataset.missing + ' עוד לא עוצב' }); return; }
    const raw = a.getAttribute('href') || '';
    if (raw.startsWith('/')) { // drawn by the page's own script, so the build could not rewrite it
      e.preventDefault();
      const id = raw.slice(1).split(/[?#]/)[0] || 'home';
      say(document.querySelector('[data-go="' + id + '"]') ? { go: id, at: raw.split('#')[1] || '' } : { toast: 'העמוד /' + id + ' עוד לא עוצב' });
      return;
    }
    if (a.dataset.todo) { e.preventDefault(); say({ toast: 'חסר: ' + a.dataset.todo }); }
  });

  // Blanks on this page, with the question or heading they belong to
  const near = (el) => {
    const box = el.closest('details, li, .stat, article, .card, tr, section, figure, footer');
    const h = box && box.querySelector('summary, .nm, h3, dt, th, h2');
    return h ? h.textContent.trim().replace(/\s+/g, ' ') : '';
  };
  const blanks = Array.from(document.querySelectorAll('.tbd'));
  const list = blanks.map((el, i) => ({ i, text: el.textContent.trim().replace(/^\[|\]$/g, ''), where: near(el) }));
  const links = [...new Set(Array.from(document.querySelectorAll('[data-todo]'), (a) => a.dataset.todo))];
  say({ loaded: page, list, links });

  addEventListener('message', (e) => {
    if (e.source !== parent || !e.data || e.data.ets !== 1 || typeof e.data.show !== 'number') return;
    const el = blanks[e.data.show];
    if (!el) return;
    for (let d = el.closest('details'); d; d = d.parentElement.closest('details')) d.open = true;
    el.scrollIntoView({ block: 'center' });
    el.animate([{ boxShadow: '0 0 0 8px #D9A441' }, { boxShadow: '0 0 0 8px transparent' }], 1400);
  });
}
