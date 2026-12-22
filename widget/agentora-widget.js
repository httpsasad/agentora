/* Agentora embeddable chat widget. Usage:
<script src="https://your-domain.example/agentora-widget.js"
  data-agentora-slug="demo-hotel" data-agentora-api="http://localhost:8000"></script> */
(function () {
  var script = document.currentScript;
  var slug = script.getAttribute('data-agentora-slug') || 'demo-hotel';
  var api = (script.getAttribute('data-agentora-api') || 'http://localhost:8000').replace(/\/$/, '');
  var sessionId = null;
  var style = document.createElement('style');
  style.textContent = '.agentora-btn{position:fixed;right:20px;bottom:20px;z-index:9999;background:#0066ff;color:#fff;border:0;border-radius:999px;padding:14px 20px;font:700 15px Arial;cursor:pointer;box-shadow:0 10px 28px rgba(0,90,255,.35)}'
    + '.agentora-box{position:fixed;right:20px;bottom:78px;z-index:9999;width:340px;max-width:92vw;background:#fff;border-radius:18px;overflow:hidden;box-shadow:0 18px 50px rgba(0,40,120,.3);font-family:Arial}'
    + '.agentora-head{background:linear-gradient(90deg,#0055cc,#0099ff);color:#fff;padding:13px 16px;font-weight:700}'
    + '.agentora-msgs{height:300px;overflow:auto;padding:12px;background:#f7fbff}'
    + '.agentora-msg{margin:8px 0;padding:10px 12px;border-radius:14px;line-height:1.45;white-space:pre-wrap}'
    + '.agentora-bot{background:#e3f0ff}.agentora-user{background:#0066ff;color:#fff;margin-left:40px}'
    + '.agentora-form{display:flex;gap:6px;padding:10px}.agentora-form input{flex:1;padding:10px;border:1px solid #bcd6ff;border-radius:999px}'
    + '.agentora-form button{background:#0066ff;color:#fff;border:0;border-radius:999px;padding:10px 15px;font-weight:700}';
  document.head.appendChild(style);
  var btn = document.createElement('button'); btn.className = 'agentora-btn'; btn.textContent = '💬 Chat with us';
  var box = document.createElement('div'); box.className = 'agentora-box'; box.style.display = 'none';
  box.innerHTML = '<div class="agentora-head">🤖 Agentora Assistant</div><div class="agentora-msgs"></div>'
    + '<form class="agentora-form"><input placeholder="Type a message…" required><button>Send</button></form>';
  document.body.appendChild(btn); document.body.appendChild(box);
  var msgs = box.querySelector('.agentora-msgs');
  function add(text, cls) { var d = document.createElement('div'); d.className = 'agentora-msg ' + cls; d.textContent = text; msgs.appendChild(d); msgs.scrollTop = msgs.scrollHeight; }
  add('Assalam o Alaikum! How can I help you today?', 'agentora-bot');
  btn.onclick = function () { box.style.display = box.style.display === 'none' ? 'block' : 'none'; };
  box.querySelector('form').onsubmit = function (e) {
    e.preventDefault();
    var input = box.querySelector('input'); var text = input.value; input.value = '';
    add(text, 'agentora-user');
    fetch(api + '/api/public/' + slug + '/chat', { method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message: text, session_id: sessionId, visitor_id: 'widget', channel: 'widget' }) })
      .then(function (r) { return r.json(); })
      .then(function (r) { sessionId = r.session_id; add(r.answer, 'agentora-bot'); })
      .catch(function () { add('Sorry, the assistant is unavailable right now.', 'agentora-bot'); });
  };
})();
