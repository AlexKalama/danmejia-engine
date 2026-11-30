import { createWriteStream } from 'node:fs';
import { mkdtemp, rm, stat } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { pipeline } from 'node:stream/promises';
import type { Readable } from 'node:stream';

// Storage per CONTRACTS.md: Cloudflare R2 (S3 API), keys like pieces/<id>/video.mp4.
// STORAGE_MODE=local serves the same keys from LOCAL_STORAGE_DIR (local testing only).

export const storageMode = (): 'r2' | 'local' => (process.env.STORAGE_MODE === 'local' ? 'local' : 'r2');

type S3Mod = typeof import('@aws-sdk/client-s3');
const g = globalThis as unknown as { __danS3?: import('@aws-sdk/client-s3').S3Client };

async function s3(): Promise<{ client: import('@aws-sdk/client-s3').S3Client; mod: S3Mod }> {
  const mod = await import('@aws-sdk/client-s3');
  if (!g.__danS3) {
    const { R2_ACCOUNT_ID, R2_ACCESS_KEY_ID, R2_SECRET_ACCESS_KEY } = process.env;
    if (!R2_ACCOUNT_ID || !R2_ACCESS_KEY_ID || !R2_SECRET_ACCESS_KEY) throw new Error('R2_* env is not set');
    g.__danS3 = new mod.S3Client({
      region: 'auto',
      endpoint: `https://${R2_ACCOUNT_ID}.r2.cloudflarestorage.com`,
      credentials: { accessKeyId: R2_ACCESS_KEY_ID, secretAccessKey: R2_SECRET_ACCESS_KEY },
    });
  }
  return { client: g.__danS3, mod };
}

const bucket = () => process.env.R2_BUCKET || 'dan-content';

export function localPath(key: string): string {
  const root = path.resolve(process.env.LOCAL_STORAGE_DIR || '.local/storage');
  const p = path.resolve(root, key);
  if (!p.startsWith(root + path.sep)) throw new Error('bad key');
  return p;
}

/** A URL the phone can stream: presigned GET (1 h) on R2, or the local media route. */
export async function mediaUrl(key: string | null | undefined): Promise<string | null> {
  if (!key) return null;
  if (storageMode() === 'local') return '/api/media/' + key.split('/').map(encodeURIComponent).join('/');
  const { client, mod } = await s3();
  const { getSignedUrl } = await import('@aws-sdk/s3-request-presigner');
  return getSignedUrl(client, new mod.GetObjectCommand({ Bucket: bucket(), Key: key }), { expiresIn: 3600 });
}

/** Absolute local file for a key. On R2 the object is downloaded to a temp dir; call cleanup() after. */
export async function fetchToFile(key: string): Promise<{ file: string; size: number; cleanup: () => Promise<void> }> {
  if (storageMode() === 'local') {
    const file = localPath(key);
    const s = await stat(file);
    return { file, size: s.size, cleanup: async () => {} };
  }
  const { client, mod } = await s3();
  const dir = await mkdtemp(path.join(tmpdir(), 'dan-pub-'));
  const file = path.join(dir, path.basename(key));
  const obj = await client.send(new mod.GetObjectCommand({ Bucket: bucket(), Key: key }));
  await pipeline(obj.Body as Readable, createWriteStream(file));
  const s = await stat(file);
  return { file, size: s.size, cleanup: () => rm(dir, { recursive: true, force: true }) };
}

/** Write an object (rendered slides, licensed images). */
export async function putObject(key: string, body: Buffer, contentType: string): Promise<void> {
  if (storageMode() === 'local') {
    const { mkdir, writeFile } = await import('node:fs/promises');
    const file = localPath(key);
    await mkdir(path.dirname(file), { recursive: true });
    await writeFile(file, body);
    return;
  }
  const { client, mod } = await s3();
  await client.send(new mod.PutObjectCommand({ Bucket: bucket(), Key: key, Body: body, ContentType: contentType }));
}

/** Read a small object fully (images for the slide renderer). */
export async function getObject(key: string): Promise<Buffer> {
  if (storageMode() === 'local') {
    const { readFile } = await import('node:fs/promises');
    return readFile(localPath(key));
  }
  const { client, mod } = await s3();
  const obj = await client.send(new mod.GetObjectCommand({ Bucket: bucket(), Key: key }));
  return Buffer.from(await obj.Body!.transformToByteArray());
}
