// ---------------------------------------------------------------------------
// Des WebSockets pour Node, côté serveur, sans rien installer (RFC 6455).
// Juste ce qu'il faut au relais d'essai : des messages de texte, les pings, la
// fermeture. Chez Cloudflare, c'est la plateforme qui s'en charge.
// ---------------------------------------------------------------------------

import { createHash } from 'node:crypto';

const MAGIE = '258EAFA5-E914-47DA-95CA-C5AB0DC85B11';
const TEXTE = 1, FERMER = 8, PING = 9, PONG = 10;

/** Accepte la poignée de main, et rend la connexion. `tailleMax` : au-delà, elle est fermée. */
export function accepter(requete, socket, tete, { tailleMax = 65536 } = {}) {
  const cle = requete.headers['sec-websocket-key'];
  if (!cle || !/websocket/i.test(requete.headers.upgrade || '')) { socket.end('HTTP/1.1 400 Bad Request\r\n\r\n'); return null; }
  socket.write(`HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: ${createHash('sha1').update(cle + MAGIE).digest('base64')}\r\n\r\n`);
  socket.setNoDelay(true);
  return new Prise(socket, tete, tailleMax);
}

class Prise {
  constructor(socket, tete, tailleMax) {
    this.socket = socket; this.tailleMax = tailleMax;
    this.recu = tete && tete.length ? tete : Buffer.alloc(0);
    this.morceaux = []; this.poids = 0;
    this.fermee = false;
    this.surMessage = () => {}; this.surFermeture = () => {};
    socket.on('data', (d) => { this.recu = this.recu.length ? Buffer.concat([this.recu, d]) : d; try { this.lire(); } catch { this.fermer(1002); } });
    socket.on('close', () => this.finir());
    socket.on('error', () => this.finir());
  }

  lire() {
    while (!this.fermee) {
      const r = this.recu;
      if (r.length < 2) return;
      const fin = !!(r[0] & 0x80), code = r[0] & 0x0f;
      let taille = r[1] & 0x7f, i = 2;
      if (!(r[1] & 0x80)) { this.fermer(1002); return; }   // (un client masque toujours ce qu'il envoie)
      if (taille === 126) { if (r.length < 4) return; taille = r.readUInt16BE(2); i = 4; }
      else if (taille === 127) { if (r.length < 10) return; const g = r.readBigUInt64BE(2); taille = g > 1n << 31n ? Infinity : Number(g); i = 10; }
      if (taille + this.poids > this.tailleMax) { this.fermer(1009); return; }
      if (r.length < i + 4 + taille) return;
      const masque = r.subarray(i, i + 4), corps = Buffer.from(r.subarray(i + 4, i + 4 + taille));
      for (let k = 0; k < taille; k++) corps[k] ^= masque[k & 3];
      this.recu = r.subarray(i + 4 + taille);
      if (code === FERMER) { this.fermer(corps.length >= 2 ? corps.readUInt16BE(0) : 1000); return; }
      if (code === PING) { this.trame(PONG, corps); continue; }
      if (code === PONG) continue;
      this.morceaux.push(corps); this.poids += taille;
      if (!fin) continue;
      const texte = Buffer.concat(this.morceaux).toString('utf8');
      this.morceaux = []; this.poids = 0;
      this.surMessage(texte);
    }
  }

  trame(code, corps) {
    if (this.fermee || this.socket.destroyed) return;
    const n = corps.length, tete = n < 126 ? Buffer.from([0x80 | code, n]) : n < 65536 ? Buffer.from([0x80 | code, 126, n >> 8, n & 255]) : Buffer.alloc(10);
    if (n >= 65536) { tete[0] = 0x80 | code; tete[1] = 127; tete.writeBigUInt64BE(BigInt(n), 2); }
    this.socket.write(Buffer.concat([tete, corps]));
  }

  envoyer(texte) { this.trame(TEXTE, Buffer.from(texte, 'utf8')); }

  fermer(code = 1000, raison = '') {
    if (this.fermee) return;
    const corps = Buffer.alloc(2 + Buffer.byteLength(raison));
    corps.writeUInt16BE(code === 1005 || code === 1006 ? 1000 : code, 0); corps.write(raison, 2);
    this.trame(FERMER, corps);
    this.socket.end();
    this.finir();
  }

  finir() { if (this.fermee) return; this.fermee = true; this.surFermeture(); }
}
