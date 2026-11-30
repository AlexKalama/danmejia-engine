// WhatsApp alerts through lane C's wa-bridge (Evolution API): POST {text} with X-Bridge-Token.
// Posts into the WhatsApp groups Dan picked (WA_ALERT_JIDS on the bridge). Server-side only.
// Never throws, never logs the token. No token configured = silently off.

const recent = new Map<string, number>();

export async function notify(text: string, opts: { dedupeKey?: string; dedupeMin?: number } = {}): Promise<boolean> {
  const token = process.env.WA_BRIDGE_TOKEN;
  if (!token || process.env.NOTIFY_ENABLED === 'false') return false;
  const key = opts.dedupeKey || text;
  const last = recent.get(key);
  if (last && Date.now() - last < (opts.dedupeMin ?? 30) * 60_000) return false;
  recent.set(key, Date.now());
  if (recent.size > 500) recent.delete(recent.keys().next().value!);
  try {
    const res = await fetch(process.env.WA_NOTIFY_URL || 'http://wa-bridge:8090/notify', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-Bridge-Token': token },
      body: JSON.stringify({ text: `🟡 Autopilot: ${text}`.slice(0, 3500) }),
      signal: AbortSignal.timeout(10_000),
    });
    if (!res.ok) console.log('[notify] bridge answered', res.status);
    return res.ok;
  } catch (e) {
    console.log('[notify] bridge unreachable:', (e as Error).message);
    return false;
  }
}
