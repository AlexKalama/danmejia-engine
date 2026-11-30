import { Pool, type QueryResultRow } from 'pg';

// One pool per server process. DATABASE_URL comes from deploy/.env (see CONTRACTS.md).
const g = globalThis as unknown as { __danPool?: Pool };

export function pool(): Pool {
  if (!g.__danPool) {
    const url = process.env.DATABASE_URL;
    if (!url) throw new Error('DATABASE_URL is not set');
    g.__danPool = new Pool({
      connectionString: url,
      max: Number(process.env.PG_POOL_MAX || 8),
      idleTimeoutMillis: 30_000,
    });
    g.__danPool.on('error', (e) => console.error('[db] idle client error', e.message));
  }
  return g.__danPool;
}

export async function q<T extends QueryResultRow = QueryResultRow>(text: string, params: unknown[] = []): Promise<T[]> {
  const r = await pool().query<T>(text, params);
  return r.rows;
}

export async function tx<T>(fn: (query: <R extends QueryResultRow = QueryResultRow>(text: string, params?: unknown[]) => Promise<R[]>) => Promise<T>): Promise<T> {
  const client = await pool().connect();
  try {
    await client.query('BEGIN');
    const out = await fn(async (text, params = []) => (await client.query(text, params)).rows);
    await client.query('COMMIT');
    return out;
  } catch (e) {
    await client.query('ROLLBACK').catch(() => {});
    throw e;
  } finally {
    client.release();
  }
}
