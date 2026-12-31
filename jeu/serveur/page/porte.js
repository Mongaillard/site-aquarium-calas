// ---------------------------------------------------------------------------
// La porte de la page du jeu chez Cloudflare. Les fichiers se livrent tout
// seuls (wrangler.toml) ; n'arrivent ici que « / », qui est la page, et ce qui
// n'existe pas — un vrai 404 : le jeu sait quoi faire d'une image absente.
// ---------------------------------------------------------------------------

export default {
  async fetch(requete, env) {
    const url = new URL(requete.url);
    if (url.pathname !== '/') return new Response('Rien ici\n', { status: 404, headers: { 'content-type': 'text/plain; charset=utf-8', 'x-robots-tag': 'noindex' } });
    if (requete.method !== 'GET' && requete.method !== 'HEAD') return new Response(null, { status: 405 });
    return env.FICHIERS.fetch(new Request(new URL('/index.html', url), requete));
  },
};
