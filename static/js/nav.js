(function () {
  if (window.__navDone) return; window.__navDone = true;
  document.documentElement.dataset.theme = localStorage.getItem('theme') || 'fresh';
  const L = () => localStorage.getItem('lang') === 'hi' ? 'hi' : 'en';
  const P = location.pathname;
  document.body.dataset.page = P === '/' ? 'home' : P.startsWith('/crop') ? 'crops' : P.split('/')[1] || 'home';
  const N = [
    {h: '/', i: '🏠', en: 'Home', hi: 'होम', on: p => p === '/' || p.startsWith('/crop')},
    {h: '/weather', i: '⛅', en: 'Weather', hi: 'मौसम', on: p => p === '/weather'},
    {h: '/community', i: '💬', en: 'Community', hi: 'समुदाय', on: p => p.startsWith('/community')},
    {h: '/calculator', i: '🧮', en: 'Calculator', hi: 'कैलकुलेटर', on: p => p === '/calculator'}];
  const hdr = document.querySelector('header');
  const top = document.createElement('nav'); top.id = 'topNav';
  const bot = document.createElement('nav'); bot.id = 'botNav';
  const brand = {en: 'Crop Disease Detection', hi: 'फसल रोग पहचान'};
  function build() {
    const l = L();
    top.innerHTML = N.map(n => `<a href="${n.h}" class="${n.on(P) ? 'on' : ''}">${n.i} ${n[l]}</a>`).join('');
    const pick = ['/', '/weather'].map(h => N.find(n => n.h === h)), pick2 = ['/community', '/calculator'].map(h => N.find(n => n.h === h));
    const a = n => `<a href="${n.h}" class="${n.on(P) ? 'on' : ''}"><span class="ic">${n.i}</span>${n[l]}</a>`;
    bot.innerHTML = pick.map(a).join('') + `<button id="navScan" aria-label="Scan">📷</button>` + pick2.map(a).join('');
    bot.querySelector('#navScan').onclick = () => { const b = document.getElementById('scanBtn'); if (b) b.click(); else location.href = '/?scan=1'; };
    const h1 = hdr && hdr.querySelector('h1');
    if (h1 && !h1.querySelector('[data-t="title"]')) h1.innerHTML = `<a href="/">🌱 ${brand[l]}</a>`;
  }
  if (hdr) { const hr = hdr.querySelector('#hr'); hdr.insertBefore(top, hr || null); }
  document.body.appendChild(bot);
  build();
  document.addEventListener('langchange', build);
  document.addEventListener('click', e => {      // ripple on buttons
    const b = e.target.closest('.btn,.tile,#navScan,.aic'); if (!b) return;
    const r = b.getBoundingClientRect(), s = Math.max(r.width, r.height), d = document.createElement('span');
    d.className = 'rp'; d.style.cssText = `width:${s}px;height:${s}px;left:${e.clientX - r.left - s / 2}px;top:${e.clientY - r.top - s / 2}px`;
    if (getComputedStyle(b).position === 'static') b.style.position = 'relative';
    b.appendChild(d); setTimeout(() => d.remove(), 650);
  });
})();