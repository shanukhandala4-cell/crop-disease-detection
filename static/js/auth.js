(function () {
  if (window.__authDone) return; window.__authDone = true;
  const S = {
    en: {signin: "Sign in", title: "Sign in with Google", desc: "Sign in to save your scan history and reply in the community. Everything else works without signing in.",
         lang: "Language", theme: "Theme", t1: "Fresh Green", t2: "Earthy", t3: "Dark", hist: "My scans", comm: "Community", calc: "Calculator", wx: "Weather", admin: "Admin panel", welcome: "Welcome!", welcomeD: "Sign in to save your scans and post in the community.", out: "Sign out", close: "Close", noClient: "Google sign-in is not set up yet (GOOGLE_CLIENT_ID is missing in .env).",
         load: "Could not load Google sign-in. Check your internet connection.", fail: "Sign-in failed. Please try again."},
    hi: {signin: "साइन इन", title: "Google से साइन इन करें", desc: "स्कैन हिस्ट्री सहेजने और समुदाय में जवाब देने के लिए साइन इन करें। बाकी सब कुछ बिना साइन इन के भी चलता है।",
         lang: "भाषा", theme: "थीम", t1: "ताज़ा हरा", t2: "मिट्टी जैसा", t3: "गहरा", hist: "मेरी स्कैन", comm: "समुदाय", calc: "कैलकुलेटर", wx: "मौसम", admin: "एडमिन पैनल", welcome: "स्वागत है!", welcomeD: "स्कैन सहेजने और समुदाय में पोस्ट करने के लिए साइन इन करें।", out: "साइन आउट", close: "बंद करें", noClient: "Google साइन-इन अभी सेट नहीं है (.env में GOOGLE_CLIENT_ID नहीं है)।",
         load: "Google साइन-इन लोड नहीं हुआ। इंटरनेट कनेक्शन जाँचें।", fail: "साइन-इन नहीं हुआ। कृपया दोबारा कोशिश करें।"}};
  const lang = () => localStorage.getItem('lang') === 'hi' ? 'hi' : 'en';
  const s = k => S[lang()][k];
  const esc = x => String(x).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
  const A = window.Auth = {user: null, s, open, refresh: me};
  let cid = '', gisReady = false;

  const st = document.createElement('style');
  st.textContent = '.hr{display:flex;gap:10px;align-items:center;position:relative}#pBtn{background:#fff;border:1px solid #c2c9bd;border-radius:20px;padding:4px 14px 4px 4px;display:flex;align-items:center;gap:6px;font-weight:600;cursor:pointer;font-size:14px}' +
    '#pBtn img{width:28px;height:28px;border-radius:50%}#pBtn .av{width:28px;height:28px;border-radius:50%;background:#b7f1c1;display:flex;align-items:center;justify-content:center}' +
    '#pMenu{display:none;position:absolute;right:0;top:calc(100% + 8px);background:#fff;border-radius:16px;box-shadow:0 8px 24px #0003;padding:12px;min-width:270px;z-index:80}#pMenu a,#pMenu button{display:block;width:100%;text-align:left;padding:8px;border:0;background:none;font:inherit;cursor:pointer;color:inherit;text-decoration:none;border-radius:8px}#pMenu a:hover,#pMenu button:hover{background:#eef2e8}' +
    '#pMenu hr{border:0;border-top:1px solid #e3e9dc;margin:6px 0}#pMenu select{border:1px solid #c2c9bd;border-radius:10px;padding:6px 8px;font:inherit;background:#fff}#pMenu .mh{display:flex;gap:10px;align-items:center;padding:6px 8px}#pMenu .mh img,#pMenu .mh .av{width:42px;height:42px;border-radius:50%;flex:none}#pMenu .mrow{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:6px 8px;font-size:14px}' + '#authDlg{border:0;border-radius:28px;padding:22px;max-width:420px;width:92%}#authDlg::backdrop{background:#0008}';
  document.head.appendChild(st);
  const dlg = document.createElement('dialog');
  dlg.id = 'authDlg';
  dlg.innerHTML = '<h3 style="margin:0 0 8px" id="aT"></h3><p style="color:#424940;font-size:14px;line-height:1.5" id="aD"></p><div id="gBtn" style="min-height:44px;margin:14px 0"></div><p id="aM" style="color:#ba1a1a;font-size:14px"></p><div style="text-align:right"><button id="aX" style="background:#fff;border:1px solid #c2c9bd;border-radius:20px;padding:8px 18px;cursor:pointer;font:inherit"></button></div>';
  document.body.appendChild(dlg);
  dlg.querySelector('#aX').onclick = () => dlg.close();

  function draw() {
    const hr = document.getElementById('hr');
    if (!hr) return;
    let b = document.getElementById('pWrap');
    if (!b) { b = document.createElement('div'); b.id = 'pWrap'; b.style.position = 'relative'; hr.insertBefore(b, hr.firstChild); }
    const u = A.user, l = lang(), av = u && u.picture ? `<img src="${esc(u.picture)}" referrerpolicy="no-referrer">` : '<span class="av">👤</span>';
    b.innerHTML = `<button id="pBtn">${av}<span>${u ? esc((u.name || '').split(' ')[0]) : s('signin')}</span></button>
      <div id="pMenu"><div class="mh">${av}<div>${u ? `<b>${esc(u.name)}</b><br><span style="font-size:12px;color:#424940">${esc(u.email)}</span>` : `<b>${s('welcome')}</b><br><span style="font-size:12px;color:#424940">${s('welcomeD')}</span>`}</div></div><hr>
      ${u ? `<a href="/history">📋 ${s('hist')}</a>` : ''}<a href="/community">💬 ${s('comm')}</a><a href="/calculator">🧮 ${s('calc')}</a><a href="/weather">⛅ ${s('wx')}</a>
      ${u && u.is_admin ? `<a href="http://${location.hostname}:5002" target="_blank">🛠 ${s('admin')}</a>` : ''}<hr>
      <div class="mrow"><span>🎨 ${s('theme')}</span><select id="themeSel">${['fresh', 'earthy', 'dark'].map((v, i) => `<option value="${v}" ${(localStorage.getItem('theme') || 'fresh') === v ? 'selected' : ''}>${s('t' + (i + 1))}</option>`).join('')}</select></div>
      <div class="mrow"><span>🌐 ${s('lang')}</span><select id="langSel"><option value="en" ${l === 'en' ? 'selected' : ''}>English</option><option value="hi" ${l === 'hi' ? 'selected' : ''}>हिन्दी</option></select></div><hr>
      ${u ? `<button id="pOut">↪ ${s('out')}</button>` : `<button id="pIn">🔑 ${s('signin')}</button>`}</div>`;
    document.getElementById('pBtn').onclick = e => { e.stopPropagation(); const m = document.getElementById('pMenu'); m.style.display = m.style.display === 'block' ? 'none' : 'block'; };
    const ts = document.getElementById('themeSel');
    ts.onclick = e => e.stopPropagation();
    ts.onchange = () => { localStorage.setItem('theme', ts.value); document.documentElement.dataset.theme = ts.value; };
    const ls = document.getElementById('langSel');
    ls.onclick = e => e.stopPropagation();
    ls.onchange = () => { localStorage.setItem('lang', ls.value); draw(); document.dispatchEvent(new Event('langchange')); };
    const o = document.getElementById('pOut');
    if (o) o.onclick = async () => { await fetch('/auth/logout', {method: 'POST'}); A.user = null; draw(); document.dispatchEvent(new Event('authchange')); };
    const si = document.getElementById('pIn');
    if (si) si.onclick = () => { document.getElementById('pMenu').style.display = 'none'; open(); };
    dlg.querySelector('#aT').textContent = s('title'); dlg.querySelector('#aD').textContent = s('desc'); dlg.querySelector('#aX').textContent = s('close');
  }
  document.addEventListener('click', () => { const m = document.getElementById('pMenu'); if (m) m.style.display = 'none'; });

  async function me() {
    try { const j = await (await fetch('/api/me')).json(); cid = j.client_id || ''; A.user = j.logged_in ? j : null; } catch (e) { A.user = null; }
    draw();
  }
  async function onCred(r) {
    try {
      const j = await (await fetch('/auth/google', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({credential: r.credential})})).json();
      if (!j.ok) throw 0;
      await me(); dlg.close(); document.dispatchEvent(new Event('authchange'));
    } catch (e) { dlg.querySelector('#aM').textContent = s('fail'); }
  }
  function initGis() {
    gisReady = true;
    google.accounts.id.initialize({client_id: cid, callback: onCred});
    const g = dlg.querySelector('#gBtn'); g.innerHTML = '';
    google.accounts.id.renderButton(g, {theme: 'outline', size: 'large', text: 'signin_with', locale: lang()});
  }
  function open() {
    draw(); dlg.querySelector('#aM').textContent = ''; dlg.showModal();
    if (!cid) { dlg.querySelector('#aM').textContent = s('noClient'); return; }
    if (window.google && google.accounts) return initGis();
    const sc = document.createElement('script');
    sc.src = 'https://accounts.google.com/gsi/client'; sc.async = true; sc.onload = initGis;
    sc.onerror = () => { dlg.querySelector('#aM').textContent = s('load'); };
    document.head.appendChild(sc);
  }
  window.authLang = draw;
  me();
})();