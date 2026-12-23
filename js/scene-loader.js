// Loads the About me campsite (three.js + js/scene.js) only when its card scrolls into view. The card shows a still
// picture of the scene until the live one is ready. Other pages never download three.js.
const stage = document.getElementById('stage');
if (stage) {
  const io = new IntersectionObserver(entries => {
    if (!entries.some(e => e.isIntersecting)) return;   // a hidden page (display:none) never intersects
    io.disconnect();
    // the background goes first (it is the bigger download); the scene follows once it is live, or after 4 s at most
    const ready = window.farmLive ? Promise.resolve() : new Promise(r => { document.addEventListener('farm-live', r, { once: true }); setTimeout(r, 4000); });
    ready.then(() => import('./scene.js')).catch(() => { const l = document.getElementById('load'); if (l) l.textContent = 'The 3D scene could not load here.'; });
  }, { rootMargin: '200px 0px' });
  io.observe(stage);
}
