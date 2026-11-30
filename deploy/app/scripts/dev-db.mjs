// Local Postgres for testing without Docker: PGlite (Postgres 17 in WASM) behind a wire-protocol socket.
// DATABASE_URL=postgres://postgres:postgres@127.0.0.1:5433/postgres
import { PGlite } from '@electric-sql/pglite';
import { pgcrypto } from '@electric-sql/pglite/contrib/pgcrypto';
import { PGLiteSocketServer } from '@electric-sql/pglite-socket';
import { mkdirSync } from 'node:fs';

const dir = process.env.LOCAL_PGDATA || '.local/pgdata';
mkdirSync(dir, { recursive: true });
const db = await PGlite.create({ dataDir: dir, extensions: { pgcrypto } });
const port = Number(process.env.LOCAL_PGPORT || 5433);
const server = new PGLiteSocketServer({ db, port, host: '127.0.0.1', maxConnections: 10 });
await server.start();
console.log(`pglite listening on 127.0.0.1:${port} (data ${dir})`);
const stop = async () => { await server.stop(); await db.close(); process.exit(0); };
process.on('SIGINT', stop);
process.on('SIGTERM', stop);
