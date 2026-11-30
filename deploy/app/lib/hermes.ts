// Hermes (lane C's agent on the VPS) over its OpenAI-compatible API: POST /v1/chat/completions
// {"model":"hermes-agent","messages":[...]} with Authorization: Bearer HERMES_API_KEY.
// X-Hermes-Session-Id keeps one conversation going. Internal network only; the key never reaches a browser.

export type HermesMsg = { role: 'system' | 'user' | 'assistant'; content: string };

export const hermesConfigured = () => !!(process.env.HERMES_API_URL && process.env.HERMES_API_KEY);

export async function hermesChat(messages: HermesMsg[], sessionId?: string, timeoutMs = 120_000): Promise<string> {
  if (!hermesConfigured()) throw new Error('Hermes is not configured (HERMES_API_URL / HERMES_API_KEY)');
  const res = await fetch(`${process.env.HERMES_API_URL!.replace(/\/+$/, '')}/v1/chat/completions`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      Authorization: `Bearer ${process.env.HERMES_API_KEY}`,
      ...(sessionId ? { 'X-Hermes-Session-Id': sessionId } : {}),
    },
    body: JSON.stringify({ model: 'hermes-agent', messages }),
    signal: AbortSignal.timeout(timeoutMs),
  });
  const text = await res.text();
  if (!res.ok) throw new Error(`Hermes ${res.status}: ${text.slice(0, 300)}`);
  const j = JSON.parse(text) as { choices?: { message?: { content?: string } }[] };
  return j.choices?.[0]?.message?.content?.trim() || '';
}
