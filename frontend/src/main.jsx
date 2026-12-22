import React, { useEffect, useState } from 'react'
import { createRoot } from 'react-dom/client'
import './styles.css'

const api = async (path, opts = {}) => {
  const token = localStorage.getItem('agentora_token')
  const res = await fetch(path, { ...opts, headers: { 'Content-Type': 'application/json',
    ...(token ? { Authorization: `Bearer ${token}` } : {}), ...(opts.headers || {}) } })
  const data = await res.json().catch(() => ({}))
  if (!res.ok) throw new Error(data.detail || 'Request failed')
  return data
}

function ChatWidget({ slug, title }) {
  const [open, setOpen] = useState(true)
  const [msgs, setMsgs] = useState([{ role: 'assistant', content: 'Assalam o Alaikum! How can I help you today? Room prices, timings, booking — kuch bhi poochain.' }])
  const [input, setInput] = useState(''); const [session, setSession] = useState(null); const [busy, setBusy] = useState(false)
  async function send(e) {
    e.preventDefault(); if (!input.trim()) return
    const text = input; setInput(''); setMsgs(m => [...m, { role: 'user', content: text }]); setBusy(true)
    try {
      const r = await api(`/api/public/${slug}/chat`, { method: 'POST',
        body: JSON.stringify({ message: text, session_id: session, visitor_id: 'web-demo' }) })
      setSession(r.session_id)
      setMsgs(m => [...m, { role: 'assistant', content: r.answer, citations: r.citations }])
    } catch (err) { setMsgs(m => [...m, { role: 'assistant', content: 'Error: ' + err.message }]) }
    setBusy(false)
  }
  if (!open) return <button className="chat-fab" onClick={() => setOpen(true)}>💬 Chat</button>
  return <div className="chat-box">
    <div className="chat-head"><span>🤖 {title || 'Agentora Assistant'}</span><button onClick={() => setOpen(false)}>×</button></div>
    <div className="chat-msgs">{msgs.map((m, i) => <div key={i} className={'msg ' + m.role}>
      {m.content}{m.citations?.length > 0 && <small>Source: {m.citations.map(c => c.document).join(', ')}</small>}</div>)}
      {busy && <div className="msg assistant">Typing…</div>}</div>
    <form className="chat-form" onSubmit={send}>
      <input value={input} onChange={e => setInput(e.target.value)} placeholder="Type a message…" />
      <button>Send</button></form>
  </div>
}

function Landing({ go }) {
  return <div className="landing">
    <nav className="nav"><div className="logo">A<span>gentora</span></div>
      <div><button className="ghost" onClick={() => go('login')}>Login</button>
      <button className="primary" onClick={() => go('register')}>Start free demo</button></div></nav>
    <section className="hero">
      <div><p className="eyebrow">AI AGENTS & CHATBOTS FOR LOCAL BUSINESSES</p>
        <h1>Smart Bots.<br/><span>Smarter Business.</span></h1>
        <p className="sub">Upload your website content or PDFs once. Agentora builds your own AI assistant that answers customers 24/7 in English and Roman Urdu, captures leads, and shows every chat in your dashboard.</p>
        <div className="cta"><button className="primary big" onClick={() => go('register')}>Build my assistant</button>
        <button className="ghost big" onClick={() => go('login')}>Try the DEMO hotel</button></div>
        <p className="note">Honest tech: answers come from your own knowledge base with citations. LLM generation activates only when an API key is configured.</p></div>
      <div className="hero-card"><h3>Try it live — DEMO Grand Hotel</h3>
        <p>Ask about room prices, breakfast, check-in or booking.</p>
        <ChatWidget slug="demo-hotel" title="DEMO Grand Hotel" /></div>
    </section>
    <section className="grid">
      {[['💬','Smart Chatbots','FAQs, support and sales answers from your own documents.'],
        ['🤖','AI Agents','Task-focused agents for bookings, enquiries and follow-ups.'],
        ['🎧','24/7 Support','Customers get instant answers, even at 2 AM.'],
        ['🎯','Lead Generation','Name, phone and email captured straight into your leads inbox.'],
        ['⚙️','Workflow Automation','Unanswered questions flagged for human handover.'],
        ['🔌','Easy Integration','One embed snippet for your website, WhatsApp-ready API.']]
        .map(([icon, t, d]) => <div className="card" key={t}><div className="icon">{icon}</div><h3>{t}</h3><p>{d}</p></div>)}
    </section>
    <section className="why"><h2>Why businesses choose Agentora</h2>
      <ul>{['Save time & resources','Improve customer engagement','Automate repetitive tasks',
      'Boost sales & conversions','Personalized experiences','Grow your business faster']
      .map(x => <li key={x}>✓ {x}</li>)}</ul></section>
    <footer>Agentora — Multi-Business AI Support & Sales Platform</footer>
  </div>
}

function Auth({ mode, go, onLogin }) {
  const [form, setForm] = useState({ name: '', email: '', password: '', business_name: '', category: 'Hotel' })
  const [err, setErr] = useState('')
  const set = k => e => setForm({ ...form, [k]: e.target.value })
  async function submit(e) {
    e.preventDefault(); setErr('')
    try {
      const r = await api(mode === 'login' ? '/api/auth/login' : '/api/auth/register',
        { method: 'POST', body: JSON.stringify(form) })
      localStorage.setItem('agentora_token', r.token); onLogin(r)
    } catch (e2) { setErr(e2.message) }
  }
  return <div className="auth-wrap"><button className="ghost" onClick={() => go('landing')}>← Agentora</button>
    <form className="auth card" onSubmit={submit}>
      <h2>{mode === 'login' ? 'Welcome back' : 'Create your business assistant'}</h2>
      {err && <p className="error">{err}</p>}
      {mode === 'register' && <><label>Your name<input required value={form.name} onChange={set('name')} /></label>
        <label>Business name<input required value={form.business_name} onChange={set('business_name')} placeholder="e.g. Sunrise Cafe" /></label>
        <label>Category<select value={form.category} onChange={set('category')}>
          {['Hotel','Cafe','Clinic','Property Dealer','Restaurant','Shop','Other'].map(c => <option key={c}>{c}</option>)}</select></label></>}
      <label>Email<input required type="email" value={form.email} onChange={set('email')} /></label>
      <label>Password<input required type="password" value={form.password} onChange={set('password')} /></label>
      <button className="primary big">{mode === 'login' ? 'Login' : 'Register & create assistant'}</button>
      {mode === 'login' && <div className="demo-box"><strong>DEMO login</strong><br/>
        demo@agentora.example / Demo1234!<br/>
        <button type="button" className="ghost" onClick={() => setForm({ ...form, email: 'demo@agentora.example', password: 'Demo1234!' })}>Fill demo login</button></div>}
      <p>{mode === 'login' ? <>New here? <a href="#" onClick={e => { e.preventDefault(); go('register') }}>Register</a></>
        : <>Already have an account? <a href="#" onClick={e => { e.preventDefault(); go('login') }}>Login</a></>}</p>
    </form></div>
}

function Dashboard({ me, logout }) {
  const [page, setPage] = useState('overview')
  const [stats, setStats] = useState(null); const [docs, setDocs] = useState([])
  const [chats, setChats] = useState([]); const [leads, setLeads] = useState([])
  const [docForm, setDocForm] = useState({ title: '', content: '' }); const [msg, setMsg] = useState('')
  const biz = me.business
  async function load() {
    setStats(await api('/api/analytics')); setDocs(await api('/api/documents'))
    setChats(await api('/api/chats')); setLeads(await api('/api/leads'))
  }
  useEffect(() => { load().catch(e => setMsg(e.message)) }, [])
  async function addDoc(e) {
    e.preventDefault()
    await api('/api/documents', { method: 'POST', body: JSON.stringify(docForm) })
    setDocForm({ title: '', content: '' }); setMsg('Knowledge added. Your assistant can answer from it now.'); load()
  }
  async function uploadPdf(e) {
    const file = e.target.files[0]; if (!file) return
    const fd = new FormData(); fd.append('file', file)
    const token = localStorage.getItem('agentora_token')
    const r = await fetch('/api/documents/upload-pdf', { method: 'POST', body: fd,
      headers: { Authorization: `Bearer ${token}` } })
    const d = await r.json(); setMsg(r.ok ? `PDF added: ${d.title} (${d.chunks} chunks)` : (d.detail || 'Upload failed')); load()
  }
  const embed = `<script src="https://your-domain.example/agentora-widget.js"\n  data-agentora-slug="${biz.slug}"\n  data-agentora-api="https://your-api.example"></script>`
  return <div className="dash">
    <aside><div className="logo light">A<span>gentora</span></div>
      <p className="biz-name">{biz.name}<br/><small>/{biz.slug} · {biz.category}</small></p>
      {[['overview','📊 Overview'],['knowledge','📚 Knowledge Base'],['chats','💬 Chats Inbox'],
        ['leads','🎯 Leads'],['widget','🔌 Widget & Demo']].map(([k, label]) =>
        <button key={k} className={page === k ? 'side active' : 'side'} onClick={() => setPage(k)}>{label}</button>)}
      <button className="side" onClick={logout}>Logout</button></aside>
    <main>
      {msg && <p className="notice">{msg}</p>}
      {page === 'overview' && stats && <><h2>Overview</h2><div className="stats">
        {[['Total chats', stats.total_chats],['Messages', stats.total_messages],['Leads captured', stats.total_leads],
          ['Unanswered', stats.unanswered],['Needs human', stats.needs_human],['Knowledge docs', stats.documents]]
          .map(([k, v]) => <div className="card stat" key={k}><span>{v}</span><p>{k}</p></div>)}</div>
        <div className="card"><h3>Top questions</h3>
          {stats.top_questions.length ? stats.top_questions.map((q, i) =>
            <p key={i}>{q.count}× {q.question}</p>) : <p>No customer questions yet. Try the demo chat in Widget & Demo.</p>}</div></>}
      {page === 'knowledge' && <><h2>Knowledge Base</h2>
        <form className="card" onSubmit={addDoc}><h3>Add knowledge (paste text)</h3>
          <label>Title<input required value={docForm.title} onChange={e => setDocForm({ ...docForm, title: e.target.value })} placeholder="e.g. Prices and timings" /></label>
          <label>Content<textarea required rows="6" value={docForm.content}
            onChange={e => setDocForm({ ...docForm, content: e.target.value })}
            placeholder="Write prices, timings, services, policies… The assistant answers only from this knowledge." /></label>
          <button className="primary">Add to knowledge base</button>
          <p>Or upload a PDF: <input type="file" accept="application/pdf" onChange={uploadPdf} /></p></form>
        {docs.map(d => <div className="card" key={d.id}><strong>{d.title}</strong>
          <small> {d.source_type} · {d.chunks} chunks</small><p>{d.preview}…</p>
          <button className="ghost danger" onClick={async () => { await api(`/api/documents/${d.id}`, { method: 'DELETE' }); load() }}>Delete</button></div>)}</>}
      {page === 'chats' && <><h2>Chats Inbox</h2>
        {chats.length ? chats.map(c => <div className="card" key={c.id}>
          <strong>Chat #{c.id}</strong> <small>{c.channel} · {c.visitor_id}</small>
          {c.needs_human && <span className="badge">Needs human</span>}
          {c.messages.map((m, i) => <p key={i}><b>{m.role}:</b> {m.content}
            {m.is_unanswered && <span className="badge">Unanswered</span>}</p>)}</div>)
          : <p>No chats yet.</p>}</>}
      {page === 'leads' && <><h2>Leads</h2>
        {leads.length ? <table className="table"><thead><tr><th>Name</th><th>Email</th><th>Phone</th><th>Message</th><th>Source</th></tr></thead>
          <tbody>{leads.map(l => <tr key={l.id}><td>{l.name || '—'}</td><td>{l.email || '—'}</td>
            <td>{l.phone || '—'}</td><td>{l.message}</td><td>{l.source}</td></tr>)}</tbody></table>
          : <p>No leads yet. Leads appear here when a customer shares contact details in chat.</p>}</>}
      {page === 'widget' && <><h2>Widget & Live Demo</h2>
        <div className="card"><h3>Embed on your website</h3><pre>{embed}</pre>
          <p>Replace the two example domains with where you host the widget JS and the API.</p></div>
        <div className="card"><h3>Live demo for {biz.name}</h3>
          <ChatWidget slug={biz.slug} title={biz.name} /></div></>}
    </main></div>
}

function App() {
  const [view, setView] = useState('landing'); const [me, setMe] = useState(null)
  useEffect(() => {
    if (localStorage.getItem('agentora_token'))
      api('/api/me').then(r => { setMe(r); setView('dashboard') }).catch(() => localStorage.removeItem('agentora_token'))
  }, [])
  if (view === 'dashboard' && me)
    return <Dashboard me={me} logout={() => { localStorage.removeItem('agentora_token'); setMe(null); setView('landing') }} />
  if (view === 'login' || view === 'register')
    return <Auth mode={view} go={setView} onLogin={r => { setMe(r); setView('dashboard') }} />
  return <Landing go={setView} />
}
createRoot(document.getElementById('root')).render(<App />)
