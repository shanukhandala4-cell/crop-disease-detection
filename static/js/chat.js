(function () {
  if (window.__chatDone) return; window.__chatDone = true;
  const S = {
    en: {title: "AI Crop Assistant", ph: "Ask about your crop...", hello: "Hello! Ask me anything about crops, diseases, fertilizer or weather.",
         note: "AI can make mistakes. Confirm important decisions with your local agriculture officer.", typing: "Thinking...", err: "Could not get an answer. Please try again.",
         chips: ["Why are my tomato leaves turning yellow?", "How do I use neem oil spray?", "What is the best time to water crops?"], ask: "Ask AI", mic: "Speak"},
    hi: {title: "AI फसल सहायक", ph: "अपनी फसल के बारे में पूछें...", hello: "नमस्ते! फसल, रोग, खाद या मौसम के बारे में कुछ भी पूछें।",
         note: "AI से गलती हो सकती है। ज़रूरी फैसले अपने स्थानीय कृषि अधिकारी से पक्के करें।", typing: "सोच रहा हूँ...", err: "जवाब नहीं मिला। कृपया दोबारा कोशिश करें।",
         chips: ["मेरे टमाटर के पत्ते पीले क्यों हो रहे हैं?", "नीम तेल का छिड़काव कैसे करें?", "फसल में पानी देने का सही समय क्या है?"], ask: "AI से पूछें", mic: "बोलें"}};
  const lang = () => localStorage.getItem('lang') === 'hi' ? 'hi' : 'en';
  const s = k => S[lang()][k];
  let H = [];
  try { H = JSON.parse(sessionStorage.getItem('chatH') || '[]'); } catch (e) {}
  const save = () => { try { sessionStorage.setItem('chatH', JSON.stringify(H.slice(-20))); } catch (e) {} };

  const st = document.createElement('style');
  st.textContent = `
  #aiFab{position:fixed;right:20px;bottom:24px;z-index:70;height:60px;min-width:60px;border-radius:30px;border:0;cursor:pointer;color:#fff;display:flex;align-items:center;justify-content:center;gap:8px;padding:0 18px;
    background:linear-gradient(135deg,#7c3aed,#2563eb);box-shadow:0 10px 24px #2563eb66;font:600 15px Roboto,system-ui,sans-serif;transition:transform .2s}
  #aiFab:hover{transform:translateY(-3px) scale(1.04)}#aiFab:before{content:"";position:absolute;inset:0;border-radius:30px;box-shadow:0 0 0 0 #2563eb88;animation:aiPulse 2.4s infinite}
  @keyframes aiPulse{70%{box-shadow:0 0 0 16px #2563eb00}100%{box-shadow:0 0 0 0 #2563eb00}}
  #aiPanel{position:fixed;right:20px;bottom:96px;z-index:71;width:380px;max-width:calc(100vw - 16px);height:min(560px,72vh);background:#fff;border-radius:24px;box-shadow:0 20px 50px #0004;display:flex;flex-direction:column;overflow:hidden;
    transform:translateY(20px) scale(.96);opacity:0;pointer-events:none;transition:.22s;font-family:Roboto,system-ui,"Noto Sans Devanagari",sans-serif}
  #aiPanel.open{transform:none;opacity:1;pointer-events:auto}
  #aiPanel header{background:linear-gradient(135deg,#7c3aed,#2563eb);color:#fff;padding:14px 16px;display:flex;justify-content:space-between;align-items:center;font-weight:600}
  #aiPanel header button{background:rgba(255,255,255,.2);border:0;color:#fff;border-radius:50%;width:30px;height:30px;cursor:pointer;font-size:16px}
  #aiMsgs{flex:1;overflow:auto;padding:14px;display:flex;flex-direction:column;gap:10px;background:#f6f7fb}
  .aib{max-width:86%;padding:10px 14px;border-radius:18px;font-size:14.5px;line-height:1.5;white-space:pre-wrap;animation:aiIn .25s}.aib.u{align-self:flex-end;background:#2563eb;color:#fff;border-bottom-right-radius:6px}
  .aib.a{align-self:flex-start;background:#fff;border-bottom-left-radius:6px;box-shadow:0 1px 3px #0002}@keyframes aiIn{from{opacity:0;transform:translateY(6px)}}
  .aic{align-self:flex-start;background:#fff;border:1px solid #c7d2fe;color:#3730a3;border-radius:16px;padding:8px 12px;font-size:13.5px;cursor:pointer;text-align:left}
  #aiNote{font-size:11px;color:#6b7280;padding:6px 14px 0;text-align:center}
  #aiForm{display:flex;gap:6px;padding:10px 12px 12px;align-items:center}#aiForm input{flex:1;border:1px solid #d1d5db;border-radius:20px;padding:10px 14px;font:inherit;font-size:14.5px;min-width:0;outline:0}
  #aiForm input:focus{border-color:#2563eb}#aiForm button{border:0;border-radius:50%;width:40px;height:40px;cursor:pointer;background:#2563eb;color:#fff;font-size:17px}#aiForm #aiMic{background:#eef2ff;color:#3730a3}
  @media(max-width:700px){#aiPanel{right:8px;left:8px;width:auto;bottom:8px;height:78vh}body.ai-home #aiFab{bottom:100px;right:14px}#aiFab span.t{display:none}#aiFab{padding:0;width:56px;height:56px}}`;
  document.head.appendChild(st);
  if (document.getElementById('fab')) document.body.classList.add('ai-home');

  const fab = document.createElement('button');
  fab.id = 'aiFab'; fab.innerHTML = '<span style="font-size:22px">✨</span><span class="t"></span>';
  const panel = document.createElement('div');
  panel.id = 'aiPanel';
  panel.innerHTML = '<header><span id="aiT"></span><button id="aiX" aria-label="Close">✕</button></header><div id="aiMsgs"></div><div id="aiNote"></div><div id="aiForm"><input id="aiIn" maxlength="500"><button id="aiMic">🎤</button><button id="aiGo">➤</button></div>';
  document.body.appendChild(fab); document.body.appendChild(panel);
  const $ = id => panel.querySelector('#' + id);

  function bubble(role, text) { const d = document.createElement('div'); d.className = 'aib ' + (role === 'user' ? 'u' : 'a'); d.textContent = text; $('aiMsgs').appendChild(d); $('aiMsgs').scrollTop = 1e6; return d; }
  function render() {
    $('aiMsgs').innerHTML = '';
    bubble('ai', s('hello'));
    H.forEach(m => bubble(m.role, m.text));
    if (!H.length) s('chips').forEach(c => { const b = document.createElement('button'); b.className = 'aic'; b.textContent = c; b.onclick = () => send(c); $('aiMsgs').appendChild(b); });
    $('aiT').textContent = '✨ ' + s('title'); $('aiNote').textContent = s('note'); $('aiIn').placeholder = s('ph'); fab.querySelector('.t').textContent = s('ask');
  }
  async function send(text) {
    text = (text || '').trim(); if (!text) return;
    $('aiIn').value = ''; H.push({role: 'user', text}); save(); render();
    const t = bubble('ai', s('typing')); t.style.opacity = .6;
    try {
      const r = await fetch('/chat', {method: 'POST', headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({messages: H.slice(-8), lang: lang(), cls: window.chatContext ? window.chatContext() : ''})});
      const j = await r.json(); if (!j.text) throw 0;
      H.push({role: 'ai', text: j.text});
    } catch (e) { H.push({role: 'ai', text: s('err')}); }
    save(); render();
  }
  fab.onclick = () => { panel.classList.toggle('open'); if (panel.classList.contains('open')) { render(); setTimeout(() => $('aiIn').focus(), 250); } };
  $('aiX').onclick = () => panel.classList.remove('open');
  $('aiGo').onclick = () => send($('aiIn').value);
  $('aiIn').addEventListener('keydown', e => { if (e.key === 'Enter' && !e.isComposing) send($('aiIn').value); });
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SR) $('aiMic').style.display = 'none';
  else $('aiMic').onclick = () => { const r = new SR(); r.lang = lang() === 'hi' ? 'hi-IN' : 'en-IN'; r.onresult = e => send(e.results[0][0].transcript); r.onend = () => $('aiMic').textContent = '🎤'; $('aiMic').textContent = '🔴'; r.start(); };
  document.addEventListener('langchange', render);
  render();
})();