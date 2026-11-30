// Starts the Postiz publisher loop once per server process (Node runtime only).
// The import must sit inside the NEXT_RUNTIME check so the edge bundle drops it (pg needs Node's fs/net).
export async function register() {
  if (process.env.NEXT_RUNTIME === 'nodejs') {
    const { startPublisher } = await import('./lib/publisher');
    startPublisher();
  }
}
