const $ = id => document.getElementById(id);
let token = '', speak = false;
try { token = sessionStorage.getItem('jarvis-token') || ''; } catch {}

async function api(path, body) {
  const headers = {'Content-Type': 'application/json'};
  if (token) headers.Authorization = 'Bearer ' + token;
  const res = await fetch(path, body === undefined ? {headers} : {method: 'POST', headers, body: JSON.stringify(body)});
  if (res.status === 401) {
    token = prompt('Jarvis access token') || '';
    try { sessionStorage.setItem('jarvis-token', token); } catch {}
    throw new Error('Token needed. Try again.');
  }
  const data = await res.json();
  if (!res.ok) throw new Error(data.error);
  return data;
}

function el(tag, text, cls) {
  const e = document.createElement(tag);
  e.textContent = text;
  if (cls) e.className = cls;
  return e;
}
function show(role, text) {
  $('log').append(el('p', text, role));
  $('log').scrollTop = $('log').scrollHeight;
}
function say(text) {
  if (!speak || !window.speechSynthesis) return;
  speechSynthesis.cancel();
  speechSynthesis.speak(new SpeechSynthesisUtterance(text));
}
const status = text => $('status').textContent = text;

let last = '';
async function refresh() {
  try {
    const state = await api('/api/state');
    const key = JSON.stringify(state);
    if (key === last) return;
    last = key;
    $('items').replaceChildren(...state.items.map(item => {
      const li = document.createElement('li');
      const b = el('button', `${item.kind}: ${item.text}${item.due ? ' (' + item.due + ')' : ''}`);
      b.onclick = () => api('/api/delete', {id: item.id}).then(refresh);
      li.append(b);
      return li;
    }));
    $('files').replaceChildren(...state.files.map(name => el('li', name)));
    $('approvals').replaceChildren(...state.pending.map(p => {
      const box = el('div', `Allow ${p.name} ${JSON.stringify(p.args)}? `, 'approval');
      for (const [label, ok] of [['Allow', true], ['Decline', false]]) {
        const b = el('button', label);
        b.onclick = () => api('/api/approve', {id: p.id, ok}).then(refresh);
        box.append(b);
      }
      return box;
    }));
  } catch (e) { status(e.message); }
}

let busy = false;
async function send(text) {
  if (busy || !text) return false;
  busy = true;
  show('user', text);
  status('thinking');
  try {
    const {reply} = await api('/api/chat', {text});
    show('assistant', reply);
    say(reply);
    status('ready');
  } catch (e) { status(e.message); }
  busy = false;
  refresh();
  return true;
}

$('form').onsubmit = e => {
  e.preventDefault();
  const text = $('text').value.trim();
  if (busy || !text) return;
  $('text').value = '';
  send(text);
};
$('voice').onclick = () => {
  speak = !speak;
  $('voice').setAttribute('aria-pressed', speak);
  if (!speak) window.speechSynthesis?.cancel();
};
$('clear').onclick = () => api('/api/clear', {}).then(() => $('log').replaceChildren());
$('file').onchange = async e => {
  for (const f of e.target.files) {
    try { await api('/api/files', {name: f.name, text: await f.text()}); }
    catch (err) { status(err.message); }
  }
  e.target.value = '';
  refresh();
};

const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
if (Recognition) {
  const rec = new Recognition();
  rec.continuous = true;
  let on = false;
  const set = value => { on = value; $('mic').setAttribute('aria-pressed', on); };
  $('mic').hidden = false;
  $('mic').onclick = () => {
    if (on) { set(false); rec.stop(); return; }
    set(true);
    rec.start();
    status('say "Jarvis" and your request');
  };
  rec.onresult = e => {
    const said = e.results[e.results.length - 1][0].transcript;
    const match = said.match(/\bjarvis\b[\s,.!?:]*(.+)/i);
    if (match && !window.speechSynthesis?.speaking) send(match[1]);
  };
  rec.onerror = e => { if (e.error !== 'no-speech') { set(false); status('mic: ' + e.error); } };
  rec.onend = () => { if (on) rec.start(); };
}

setInterval(refresh, 1500);
setInterval(async () => {
  try {
    for (const text of (await api('/api/due', {})).due) { show('assistant', 'Reminder: ' + text); say('Reminder. ' + text); }
  } catch {}
}, 5000);
refresh();
