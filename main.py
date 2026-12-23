import makeWASocket, { useMultiFileAuthState, Browsers, DisconnectReason } from '@whiskeysockets/baileys';
import pino from 'pino';
import readline from 'node:readline/promises';

const c = (n, t) => `\x1b[1;38;5;${n}m${t}\x1b[0m`;
const colors = [196, 208, 226, 46, 51, 63, 201];
const rainbow = (t, o = 0) => [...t].map((ch, i) => c(colors[(Math.floor(i / 3) + o) % colors.length], ch)).join('');
const sleep = ms => new Promise(r => setTimeout(r, ms));

const art = [
  '█▄ █  ▄▀▄  █▀▄  █▀▀  █▀▀  █▄ ▄█',
  '█ ▀█  █▀█  █▄▀  ██▄  ██▄  █ ▀ █',
];

async function banner() {
  process.stdout.write('\x1b[?25l');
  for (let f = 0; f < 18; f++) {
    console.clear();
    console.log('\n' + art.map((l, i) => '  ' + rainbow(l, f + i)).join('\n'));
    await sleep(80);
  }
  process.stdout.write('\x1b[?25h');
  const title = '  ⚡ WhatsApp Pairing Tool ⚡\n       Powered by NADEEM\n';
  for (const ch of title) { process.stdout.write(c(201, ch)); await sleep(20); }
}

let timer;
function stop(msg) {
  clearInterval(timer);
  process.stdout.write(`\r\x1b[2K${msg ? msg + '\n' : ''}\x1b[?25h`);
}
function loading(text) {
  stop();
  const spin = '⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏';
  let i = 0;
  process.stdout.write('\x1b[?25l');
  timer = setInterval(() => {
    const p = i % 16;
    const bar = '█'.repeat(p) + '░'.repeat(15 - p);
    process.stdout.write(`\r\x1b[2K${c(51, spin[i % spin.length])} ${c(226, text)} ${c(46, bar)}`);
    i++;
  }, 90);
}

async function connect(number) {
  const { state, saveCreds } = await useMultiFileAuthState('session');
  const sock = makeWASocket({
    auth: state,
    logger: pino({ level: 'silent' }),
    browser: Browsers.ubuntu('Chrome'),
  });
  sock.ev.on('creds.update', saveCreds);
  let asked = false;
  sock.ev.on('connection.update', async ({ connection, lastDisconnect, qr }) => {
    try {
      if (qr && !asked && !sock.authState.creds.registered) {
        asked = true;
        const code = await sock.requestPairingCode(number);
        stop(c(46, '✅ Pairing code ready!'));
        console.log(c(201, `\n   ➤  ${code.match(/.{1,4}/g).join('-')}  \n`));
        console.log(c(250, 'WhatsApp > Linked devices > Link a device > Link with phone number'));
        loading('Code enter hone ka wait');
      }
      if (connection === 'open') {
        stop(c(46, '🎉 WhatsApp connected!'));
        process.exitCode = 0;
        setTimeout(() => process.exit(), 3000);
      }
      if (connection === 'close') {
        const status = lastDisconnect?.error?.output?.statusCode;
        if (status === DisconnectReason.restartRequired) return connect(number);
        stop(c(196, `❌ Connection band (${status ?? 'unknown'}): ${lastDisconnect?.error?.message}`));
        process.exit(1);
      }
    } catch (e) {
      stop(c(196, '❌ Error: ' + e.message));
      process.exit(1);
    }
  });
}

process.on('SIGINT', () => { stop(); process.exit(); });
await banner();
const rl = readline.createInterface({ input: process.stdin, output: process.stdout });
console.log(c(51, '\n╭──────────────────────────────╮\n│ 📱 Apna WhatsApp number do   │\n│ Example: 919876543210        │\n╰──────────────────────────────╯'));
const number = (await rl.question(c(46, '➤ Number: '))).replace(/\D/g, '');
rl.close();
if (number.length < 10) { console.log(c(196, '❌ Country code ke saath sahi number daalo')); process.exit(1); }
loading('WhatsApp se connect ho raha hai');
await connect(number);
