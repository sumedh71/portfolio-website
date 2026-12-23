// The town/farm background. The page paints a still poster first (img#farm-poster, with a tiny blurred copy behind it
// for the very first paint). As soon as the page has loaded, the live SVG (assets/farm.svg) is downloaded; when the main
// thread is idle it is slipped in underneath the poster, and the poster crossfades away. The SVG has to be inline (not an <img>): the crumple animation
// measures points on the road with getScreenCTM, and the SVG's CSS animations are driven by the page stylesheet.
// Until it arrives, crumple's roadPt works the road point out from the poster's crop, so the button works from the start.
{
const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
const frames = n => new Promise(r => { const f = () => (--n ? requestAnimationFrame(f) : r()); requestAnimationFrame(f); });

const idle = () => new Promise(r => (window.requestIdleCallback ? requestIdleCallback(r, { timeout: 2000 }) : setTimeout(r, 1)));
async function goLive(){
  const poster = document.getElementById('farm-poster');
  let text;
  try { const res = await fetch('assets/farm.svg'); if (!res.ok) return; text = await res.text(); } catch(e){ return; }   // the poster simply stays
  await idle();   // download right after load; insert when the main thread is free
  if (poster) poster.insertAdjacentHTML('beforebegin', text); else document.body.insertAdjacentHTML('afterbegin', text);
  const farm = document.getElementById('farm');
  if (still) farm.pauseAnimations();   // traffic, tractor, people and lights hold still
  document.querySelectorAll('#farm .rnd').forEach(el => {   // each wanderer gets its own speed, direction and pauses
    const base = +el.dataset.dur, dur = base*(0.75 + Math.random()*0.6);
    el.style.animationDuration = dur + 's'; el.style.animationDelay = (-Math.random()*dur) + 's';
    if (Math.random() < .5){ el.style.animationDirection = 'reverse'; el.querySelector('.dir').setAttribute('transform', 'scale(-1 1)'); }
    if (!still && Math.random() < .22){
      const pause = () => { el.style.animationPlayState = 'paused'; el.classList.add('idle');
        setTimeout(() => { el.style.animationPlayState = ''; el.classList.remove('idle'); setTimeout(pause, 8000 + Math.random()*20000); }, 4000 + Math.random()*9000); };
      setTimeout(pause, Math.random()*15000);
    }
  });
  // the About me scene waits for this (see scene-loader.js), so its set-up work never stalls the crossfade
  const live = () => { if (!window.farmLive){ window.farmLive = true; document.dispatchEvent(new Event('farm-live')); } };
  if (!poster) return live();
  await frames(2);   // the SVG has painted underneath before the poster starts to go
  poster.classList.add('out');
  const done = () => { poster.remove(); live(); };
  poster.addEventListener('transitionend', done, { once: true });
  setTimeout(done, still ? 0 : 700);   // in case no transition runs (reduced motion, hidden tab)
}

if (document.readyState === 'complete') goLive(); else addEventListener('load', goLive, { once: true });
}
