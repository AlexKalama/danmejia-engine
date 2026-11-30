'use client';
import { useNav } from './nav';
import { useEffect, useRef, useState } from 'react';
import { m } from 'motion/react';
import { api } from './api';
import { IconChevron, IconSend } from './Icons';

type Msg = { role: 'user' | 'hermes'; text: string; err?: boolean };
const KEY = 'dan.hermes';
const SUGGEST = [
  'How are we growing this month?',
  'Which carousels got the most saves?',
  'Why did the last post fail?',
  'What should we post more of next week?',
];

/** Ask Hermes: a chat thread with lane C's Hermes agent (proxied server-side), like a DM screen. */
export function Assistant() {
  const nav = useNav();
  const [msgs, setMsgs] = useState<Msg[]>([]);
  const [text, setText] = useState('');
  const [busy, setBusy] = useState(false);
  const [ok, setOk] = useState<boolean | null>(null);
  const session = useRef('');
  const end = useRef<HTMLDivElement>(null);

  useEffect(() => {
    try {
      const saved = JSON.parse(localStorage.getItem(KEY) || 'null') as { session: string; msgs: Msg[] } | null;
      session.current = saved?.session || `app-${crypto.randomUUID().replace(/-/g, '').slice(0, 20)}`;
      if (saved?.msgs) setMsgs(saved.msgs.slice(-40));
    } catch {
      session.current = `app-${Date.now()}`;
    }
    api.get<{ ok: boolean }>('/api/hermes').then((r) => setOk(r.ok)).catch(() => setOk(false));
  }, []);
  useEffect(() => {
    end.current?.scrollIntoView({ behavior: 'smooth' });
    try { localStorage.setItem(KEY, JSON.stringify({ session: session.current, msgs: msgs.slice(-40) })); } catch {}
  }, [msgs]);

  const send = async (q: string) => {
    const message = q.trim();
    if (!message || busy) return;
    setText('');
    const first = msgs.length === 0;
    setMsgs((cur) => [...cur, { role: 'user', text: message }]);
    setBusy(true);
    try {
      const r = await api.send<{ reply: string }>('/api/hermes', 'POST', { message, session: session.current, first });
      setMsgs((cur) => [...cur, { role: 'hermes', text: r.reply }]);
    } catch (e) {
      setMsgs((cur) => [...cur, { role: 'hermes', text: (e as Error).message, err: true }]);
    } finally {
      setBusy(false);
    }
  };
  const reset = () => {
    session.current = `app-${crypto.randomUUID().replace(/-/g, '').slice(0, 20)}`;
    setMsgs([]);
  };

  return (
    <div className="page chat">
      <header className="appbar">
        <button className="appbar-btn" aria-label="Back" onClick={nav.pop}><IconChevron dir="left" /></button>
        <div className="appbar-title center">
          <b>Hermes</b>
          <span>{ok === null ? '…' : ok ? 'your autopilot agent' : 'not connected'}</span>
        </div>
        <button className="appbar-btn txt" onClick={reset}>New</button>
      </header>

      <div className="thread">
        {msgs.length === 0 && (
          <div className="chat-empty">
            <div className="chat-av">H</div>
            <p>Ask about what is scheduled, what is working and what to make next. Hermes reads the autopilot data; posting stays with your ♥.</p>
            <div className="chips">
              {SUGGEST.map((s) => <button key={s} className="chip-btn" disabled={!ok} onClick={() => send(s)}>{s}</button>)}
            </div>
            {ok === false && <p className="warn">Hermes isn&apos;t reachable from the app (HERMES_API_URL / HERMES_API_KEY on the server).</p>}
          </div>
        )}
        {msgs.map((mm, i) => (
          <m.div key={i} className={`bubble ${mm.role} ${mm.err ? 'err' : ''}`} initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.2 }}>
            {mm.text}
          </m.div>
        ))}
        {busy && <div className="bubble hermes typing"><i /><i /><i /></div>}
        <div ref={end} />
      </div>

      <form className="composer" onSubmit={(e) => { e.preventDefault(); void send(text); }}>
        <input value={text} onChange={(e) => setText(e.target.value)} placeholder={ok ? 'Message Hermes…' : 'Hermes is not connected'} disabled={!ok} enterKeyHint="send" />
        <button className="send" aria-label="Send" disabled={!ok || !text.trim() || busy}><IconSend size={22} /></button>
      </form>
    </div>
  );
}
