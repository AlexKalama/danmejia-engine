// Usage: npm run hash-password   (prompts; nothing is echoed or logged)
// Prints the line to put in deploy/.env. Single quotes stop docker compose from reading the $ signs.
import bcrypt from 'bcryptjs';
import { createInterface } from 'node:readline';

const rl = createInterface({ input: process.stdin, output: process.stdout, terminal: true });
rl._writeToOutput = (s) => { if (s.includes('Password')) rl.output.write(s); };
rl.question('Password for the swipe app: ', (pw) => {
  rl.close();
  process.stdout.write('\n');
  if (!pw || pw.length < 10) {
    console.error('Use at least 10 characters.');
    process.exit(1);
  }
  console.log(`APP_PASSWORD_HASH='${bcrypt.hashSync(pw, 12)}'`);
});
