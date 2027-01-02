// ---------------------------------------------------------------------------
// Les matières de la vue à 360° (js/vue360.js) : ce que la carte graphique
// calcule pour chaque point — le sol et l'eau, les modèles de l'atelier, les
// images dressées (troupes, décor), ce qui est posé à plat (ombres, anneaux,
// écume). Toutes partagent l'air : brouillard de guerre, brume du lointain,
// ombre des nuages.
//
// La lumière est déjà peinte dans les images : on les montre telles quelles.
// ---------------------------------------------------------------------------

import * as T from './vendor/trois-vue.min.js';

export const SOLEIL = new T.Vector3(-0.5, 1, -0.06).normalize();
const SANS_MELANGE = 0;   // NoBlending (three.js réduit, js/vendor, n'exporte pas son nom)

/** Ce que toutes les matières lisent ; la scène le tient à jour. */
export function communs(w, h, marge) {
  return {
    temps: { value: 0 }, cible: { value: new T.Vector3() }, portee: { value: 60 }, soleil: { value: SOLEIL },
    horizon: { value: new T.Color(0.79, 0.88, 0.93) }, zenith: { value: new T.Color(0.30, 0.58, 0.90) }, nue: { value: new T.Color(0.60, 0.70, 0.78) },
    carte: { value: new T.Vector3(w, h, marge) }, voile: { value: null }, bruit: { value: bruit() },
    dore: { value: 1 },   // la lumière dorée : 0, les images telles quelles ; 1, le soleil d'une fin d'après-midi
    midi: { value: 0 },   // le Zénith des Solariens (js/rendu-pouvoirs.js) : tout s'embrase
  };
}

const AIR = `
  uniform vec3 cible, horizon, zenith, nue, soleil, carte; uniform float temps, portee, dore, midi; uniform sampler2D voile, bruit;
  /* Le brouillard de guerre sous ce point du sol : 0 en vue, 0,55 exploré, 1 jamais vu — et hors de la carte. */
  float voileEn(vec2 q){
    float v = texture2D(voile, (q + carte.z) / (carte.xy + 2. * carte.z)).r; vec2 b = max(-q, q - carte.xy);
    return max(v, smoothstep(0., .6, max(b.x, b.y)));
  }
  vec3 mer(vec3 p){ float n = texture2D(bruit, p.xz * .021 + temps * vec2(.0011, .0006)).b; return mix(nue, horizon, .15 + .55 * n); }
  /* Le bord de la carte se perd dans les nuages, sans ligne droite : 0 au sol, 1 dans la brume. */
  float brume(vec2 q){ vec2 r = max(-q, q - carte.xy); float n = (texture2D(bruit, q * .017).b - .5) * 2.6 + (texture2D(bruit, q.yx * .041 + .37).b - .5) * 1.4; return smoothstep(-3.4, -.4, max(r.x, r.y) + clamp(n, -1.6, .4)); }
  /* L'air éclairé dans la direction d : blond du côté du soleil, bleuté à l'opposé. */
  vec3 lointain(vec3 d){ float s = dot(normalize(d.xz + 1e-4), normalize(soleil.xz)) * .5 + .5; vec3 h = mix(horizon, mix(horizon * vec3(.93, .97, 1.03), vec3(1., .87, .66), s * s), dore); return mix(h, vec3(1., .80, .46), midi * .6); }
  /* Ce que le soleil touche se dore, ce qui est à l'ombre bleuit — l'herbe garde son vert ; les couleurs gagnent en profondeur. */
  vec3 soleiller(vec3 c){
    float l = dot(c, vec3(.30, .59, .11)), vert = clamp((c.g - max(c.r, c.b)) * 7., 0., 1.);
    vec3 g = c * mix(vec3(.93, .97, 1.07), mix(vec3(1.11, 1.04, .91), vec3(1.02, 1.05, .93), vert), smoothstep(.12, .62, l));
    g = mix(vec3(dot(g, vec3(.30, .59, .11))), g, 1.07); g = clamp(mix(g, g * g * (3. - 2. * g), .20), 0., 1.);
    c = mix(c, g, dore); return mix(c, min(c * vec3(1.34, 1.10, .66) + vec3(.055, .030, .0), vec3(1.)), midi);
  }
  /* L'air entre l'œil et ce point : lumière, ombre des nuages, brouillard, brume au loin. */
  vec3 air(vec3 c, vec3 p, float v){
    c = soleiller(c);
    c *= 1. - .17 * smoothstep(.50, .72, texture2D(bruit, p.xz * .0135 + temps * vec2(.0028, .0011)).b) * (1. - smoothstep(.1, .5, v));
    c = mix(c, c * vec3(.47, .52, .60) + vec3(.035, .05, .07), smoothstep(.0, .5, v));
    c = mix(c, mer(p), smoothstep(.60, .97, v));
    float r = distance(p.xz, cible.xz) / portee; vec3 h = lointain(p - cameraPosition);
    c = mix(c, h, dore * .24 * smoothstep(.20, .80, r));
    return mix(c, h, smoothstep(.62, 1., r));
  }`;

/** Fabrique une matière qui partage les réglages communs. */
export function atelier(commun) {
  const matiere = ({ uniforms = {}, ...o }) => new T.ShaderMaterial({ ...o, uniforms: { ...commun, ...uniforms }, side: o.side ?? T.DoubleSide });
  const INSTANCE = `mat4 M = modelMatrix;
    #ifdef USE_INSTANCING
      M = M * instanceMatrix;
    #endif
    `;

  return {
    /** Un carré de sol : le tronçon peint par le jeu (`coin` : son angle nord-ouest, en cases). L'eau y ondule et brille. */
    sol: (texture, eau, coin, cote, bord) => matiere({
      uniforms: { sol: { value: texture }, eau: { value: eau }, coin: { value: coin }, cadre: { value: new T.Vector2(cote, bord) } },
      vertexShader: 'uniform vec2 coin, cadre; varying vec3 p; void main(){ p = vec3(coin.x + uv.x * cadre.x, 0., coin.y + uv.y * cadre.x); gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.); }',
      fragmentShader: `${AIR} uniform sampler2D sol, eau; uniform vec2 coin, cadre; varying vec3 p;
        void main(){
          float v = voileEn(p.xz), m = smoothstep(.55, .98, texture2D(eau, p.xz / carte.xy).r);
          vec2 a = texture2D(bruit, p.xz * .11 + vec2(temps * .013, temps * .009)).rg - .5, b = texture2D(bruit, p.xz * .23 + vec2(-temps * .021, temps * .015)).rg - .5, o = a + b * .6;
          vec3 c = texture2D(sol, (p.xz - coin + cadre.y + o * .42 * m) / (cadre.x + 2. * cadre.y)).rgb;
          if (m > 0.) {
            vec3 w = normalize(vec3(o.x * .55, 1., o.y * .55)), d = normalize(cameraPosition - p);
            float f = pow(1. - max(dot(w, d), 0.), 4.) * .62; vec3 ciel = mix(horizon, zenith, clamp(reflect(-d, w).y * 1.6, 0., 1.));
            float e = pow(max(dot(reflect(-soleil, w), d), 0.), 260.) * (1. - smoothstep(.05, .4, v));
            c = mix(c * (1. + (a.x + b.y) * .28 * m), ciel, f * m) + e * mix(vec3(.85), vec3(1.25, 1.02, .70), dore) * m;
          }
          gl_FragColor = vec4(mix(air(c, p, v), air(mer(p), p, 1.), brume(p.xz)), 1.);
        }`,
    }),

    /** Sous le sol peint et au-delà de la carte : la mer de nuages de ce qu'on n'a jamais vu. */
    fond: () => matiere({
      vertexShader: 'varying vec3 p; void main(){ p = position; gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.); }',
      fragmentShader: `${AIR} varying vec3 p; void main(){ gl_FragColor = vec4(air(nue, p, 1.), 1.); }`,
    }),

    ciel: () => matiere({
      side: T.BackSide, depthWrite: false, depthTest: false,
      vertexShader: 'varying vec3 d; void main(){ d = position; vec4 q = projectionMatrix * vec4(mat3(viewMatrix) * position, 1.); gl_Position = q.xyww; }',
      fragmentShader: `${AIR} varying vec3 d; void main(){
        vec3 q = normalize(d); vec3 c = mix(lointain(q), zenith, smoothstep(.02, .55, q.y));
        /* Le soleil dans son halo, et des nuages éclairés de son côté. */
        float s = max(dot(q, normalize(soleil * vec3(1., .42, 1.))), 0.); vec2 n = q.xz / max(q.y + .12, .05);
        float f = texture2D(bruit, n * .045 + temps * vec2(.0009, .0004)).b * .62 + texture2D(bruit, n * .13 + temps * vec2(.0014, .0002)).b * .38;
        c = mix(c, mix(vec3(.93, .95, .99), vec3(1., .94, .84), s), dore * .75 * smoothstep(.50, .72, f) * smoothstep(.03, .22, q.y));
        c += dore * (vec3(1., .80, .48) * pow(s, 12.) * .34 + vec3(1., .94, .80) * pow(s, 420.));
        gl_FragColor = vec4(c, 1.); }`,
    }),

    /**
     * Un modèle de l'atelier. `vent` : un arbre — il se balance, et s'efface en pointillé devant une troupe qu'il cache
     * (`instanceColor.x`, tenu par la vue) ou trop près de l'œil ;
     * `mobile` : il tourne (un navire), un peu de lumière en plus du côté du soleil. `adverse` : le bleu passe au rouge ;
     * `coupe` : rien au-dessus de cette hauteur (un port qui se bâtit) ; `spectre` : la place d'un bâtiment à poser.
     */
    modele: (f, { vent = 0, mobile = false } = {}) => matiere({
      uniforms: {
        bas: { value: new T.Vector3(...f.r.min) }, etendue: { value: new T.Vector3(...f.r.max).sub(new T.Vector3(...f.r.min)) }, vent: { value: vent },
        peinture: { value: f.image }, adverse: { value: 0 }, coupe: { value: 1e3 }, spectre: { value: 0 }, force: { value: 1 },
      },
      vertexShader: `uniform vec3 bas, etendue; uniform float vent, temps; varying vec2 t, pied; varying vec3 p; varying float s, efface;
        void main(){ vec3 a = bas + position.xyz * etendue; t = uv; ${INSTANCE}
          pied = M[3].xz;
          #ifdef USE_INSTANCING
            s = fract(sin(dot(instanceMatrix[3].xz, vec2(12.9, 78.2))) * 43758.5);
          #else
            s = .5;
          #endif
          #ifdef USE_INSTANCING_COLOR
            efface = instanceColor.x;
          #else
            efface = 0.;
          #endif
          vec4 w = M * vec4(a, 1.); w.x += vent * a.y * a.y * sin(temps * 1.3 + w.x * .7 + w.z * .5) * .010; p = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`,
      fragmentShader: `${AIR} uniform sampler2D peinture; uniform float adverse, coupe, spectre, force; varying vec2 t, pied; varying vec3 p; varying float s, efface;
        float trame(){ return fract(52.9829189 * fract(dot(floor(gl_FragCoord.xy), vec2(.06711056, .00583715)))); }
        void main(){
          vec4 q = texture2D(peinture, t); ${f.r.troue ? 'if (q.a < .5) discard;' : ''} vec3 c = q.rgb;
          if (p.y > coupe || force < trame()) discard;
          /* Le brouillard se lit au pied du modèle, pour lui tout entier : lu sous chaque feuille, il laissait des troncs nus dans une poussière pâle. */
          float v = voileEn(clamp(pied, vec2(.5), carte.xy - .5));
          if (spectre < .5 && smoothstep(.74, .84, v) > trame()) discard;   // à la lisière de l'inconnu, on s'efface d'un bloc
          ${vent ? `c = c * (.93 + .30 * s) + vec3(.060, .064, .034); if (max(1. - smoothstep(5., 6.5, distance(p, cameraPosition)), efface) > trame()) discard;` : `
          if (adverse > .5) { float h = max(c.r, max(c.g, c.b)), b = min(c.r, min(c.g, c.b)); if (c.b >= h && c.g < c.b - (h - b) * .16 && c.r < c.b - (h - b) * .25 && (h - b) > .32 * (1. - abs(h + b - 1.))) c = vec3(h, b, b); }`}
          ${mobile ? 'vec3 n = normalize(cross(dFdx(p), dFdy(p))); if (dot(n, cameraPosition - p) < 0.) n = -n; c *= .70 + .52 * max(dot(n, soleil), 0.);' : ''}
          if (spectre > 0.) { if (trame() > .62) discard; c = mix(c, spectre > 1.5 ? vec3(1., .35, .3) : vec3(.55, 1., .6), .35); v = 0.; }
          gl_FragColor = vec4(air(c, p, v), 1.);
        }`,
    }),

    /**
     * Des troupes et des bêtes en volume, pliées par leur squelette (js/troupes360.js). `poses` : une ligne par pose, trois points par
     * os — les trois lignes de sa matrice ; la carte moyenne d'elle-même deux lignes voisines. `figees` : les poses qu'on quitte,
     * d'où l'on glisse vers le geste suivant. Leur lumière d'ensemble est peinte ; le côté du soleil se calcule ici, à mesure
     * qu'elles tournent. L'étoffe du camp est écrite dans l'opacité de l'image : bleue telle quelle, rouge pour l'autre bord.
     * `lieu` : x, hauteur, z, cap ; `pose` : ligne, ligne figée, part du fondu, taille ; `etat` : force, camp, plafond.
     */
    corps: (f, poses, figees) => matiere({
      transparent: true, blending: SANS_MELANGE,   // (opaques ; dites « transparentes » pour passer après ce qui est posé au sol)
      uniforms: {
        bas: { value: new T.Vector3(...f.r.min) }, etendue: { value: new T.Vector3(...f.r.max).sub(new T.Vector3(...f.r.min)) },
        peinture: { value: f.image }, teinte: { value: f.teinte || f.image }, poses: { value: poses }, figees: { value: figees },
      },
      vertexShader: `uniform vec3 bas, etendue; uniform highp sampler2D poses, figees; attribute vec4 attaches, parts, lieu, pose, etat; attribute vec3 cotes; varying vec2 t; varying vec3 p, n, k; varying vec2 pied;
        void main(){ vec4 a = vec4(bas + position.xyz * etendue, 1.), x = vec4(0.), y = vec4(0.), z = vec4(0.); vec2 u = 1. / vec2(textureSize(poses, 0)); float l = (pose.x + .5) * u.y;
          for (int i = 0; i < 4; i++) { float part = parts[i]; if (part < .003) continue; float b = attaches[i] * 3. + .5;
            vec4 q = textureLod(poses, vec2(b * u.x, l), 0.), r = textureLod(poses, vec2((b + 1.) * u.x, l), 0.), s = textureLod(poses, vec2((b + 2.) * u.x, l), 0.);
            if (pose.z < 1.) { ivec2 o = ivec2(int(b), int(pose.y + .5)); q = mix(texelFetch(figees, o, 0), q, pose.z); r = mix(texelFetch(figees, o + ivec2(1, 0), 0), r, pose.z); s = mix(texelFetch(figees, o + ivec2(2, 0), 0), s, pose.z); }
            x += part * q; y += part * r; z += part * s; }
          float c = sin(lieu.w), d = cos(lieu.w); vec3 q = vec3(dot(x, a), dot(y, a), dot(z, a)) * pose.w, m = vec3(dot(x.xyz, cotes), dot(y.xyz, cotes), dot(z.xyz, cotes));   // (tournée de π/2 − cap)
          p = lieu.xyz + vec3(c * q.x + d * q.z, q.y, c * q.z - d * q.x); n = vec3(c * m.x + d * m.z, m.y, c * m.z - d * m.x); t = uv; k = etat.xyz; pied = lieu.xz;
          // (La doublure d'une robe, d'une cape, vue de dos : deux centimètres plus loin, pour ne pas percer l'étoffe qu'elle borde.)
          vec4 w = viewMatrix * vec4(p, 1.); gl_Position = projectionMatrix * w; w = projectionMatrix * vec4(w.xy, w.z - .022 * pose.w * clamp(-6. * dot(normalize(n), normalize(cameraPosition - p)), 0., 1.), 1.); gl_Position.z = w.z / w.w * gl_Position.w; }`,
      fragmentShader: `${AIR} uniform sampler2D peinture, teinte; varying vec2 t, pied; varying vec3 p, n, k;
        float trame(){ return fract(52.9829189 * fract(dot(floor(gl_FragCoord.xy), vec2(.06711056, .00583715)))); }
        void main(){ float v = voileEn(pied); if (v > .93 || p.y > k.z || k.x < trame()) discard; vec3 s = normalize(n); if (dot(s, cameraPosition - p) < 0. && !gl_FrontFacing) s = -s;
          vec4 q = texture2D(peinture, t); if (k.y > 1.5) q = texture2D(teinte, t); vec3 c = q.rgb;
          if (k.y > .5 && k.y < 1.5) c = mix(c, vec3(max(c.r, max(c.g, c.b)), vec2(min(c.r, min(c.g, c.b)))), clamp((1. - q.a) * 2.00787, 0., 1.));   // même clarté, même vivacité, au rouge
          c *= .66 + .54 * max(dot(s, soleil), 0.) + .06 * s.y; gl_FragColor = vec4(air(c, p, v), 1.); }`,
    }),

    /**
     * Les poissons d'un banc (js/poissons360.js), vus à travers l'eau : ils passent devant elle, teintés par elle, et ondulent
     * de la tête à la queue. Deux espèces, chacune ses trois couleurs : dos, ventre, nageoires.
     */
    poissons: () => matiere({
      transparent: true,
      vertexShader: `attribute vec2 partie; attribute vec4 lieu, nage; varying vec3 p, lisse; varying vec4 peau; varying float bas;
        void main(){ float t = clamp(partie.y, 0., 1.2), c = cos(lieu.z), s = sin(lieu.z); vec3 a = position; bool corps = partie.x < 1.5;
          peau = vec4(partie.y / .86, corps ? position.y / max(1e-4, length(position.yz)) : 9., position.z, nage.y);   // où l'on est sur le poisson : sa robe se peint là
          lisse = corps ? normalize(vec3((position.x - .15) * .22, position.yz)) : vec3(0., 1., 0.); lisse.xz = vec2(lisse.x * c - lisse.z * s, lisse.x * s + lisse.z * c); a.z += .13 * pow(t, 1.6) * sin(nage.x - 2.6 * t); a *= lieu.w;
          p = vec3(lieu.x + a.x * c - a.z * s, a.y - nage.z, lieu.y + a.x * s + a.z * c); bas = nage.z;
          vec4 v = viewMatrix * vec4(p, 1.); gl_Position = projectionMatrix * v; vec4 q = projectionMatrix * vec4(v.xy, min(v.z + .35, -.35), 1.); gl_Position.z = q.z / q.w * gl_Position.w; }`,
      fragmentShader: `${AIR} varying vec3 p, lisse; varying vec4 peau; varying float bas;
        // Le maquereau : le dos bleu-vert zébré de noir, le flanc d'argent. Le rouget : rose, un trait d'or, le ventre pâle.
        vec3 robe(float t, float h, float cote, float espece){
          float oeil = (1. - smoothstep(.016, .026, abs(t - .095))) * (1. - smoothstep(.10, .17, abs(h - .42)));
          if (espece < .5) { if (h > 2.) return vec3(.36, .46, .48); float raie = smoothstep(.05, .45, sin(t * 74. + 2.4 * sin(h * 7. + sign(cote) * .8) + 1.3 * sin(t * 23.))) * smoothstep(.22, .42, h) * smoothstep(.10, .17, t);
            vec3 c = mix(vec3(.90, .93, .93), vec3(.70, .79, .80), smoothstep(-.35, .1, h)); c = mix(c, vec3(.24, .50, .55), smoothstep(.12, .42, h)); c = mix(c, vec3(.05, .13, .18), raie * .92); c = mix(c, vec3(.16, .28, .32), (1. - smoothstep(.10, .19, t)) * smoothstep(.1, .4, h)); return mix(c, vec3(.03), oeil); }
          if (h > 2.) return vec3(.74, .42, .31); vec3 c = mix(vec3(.96, .86, .79), vec3(.84, .50, .40), smoothstep(-.4, .05, h)); c = mix(c, vec3(.62, .25, .19), smoothstep(.1, .6, h)); c = mix(c, vec3(.92, .74, .38), .5 * exp(-pow((h - .12) / .1, 2.)) * smoothstep(.18, .28, t));
          return mix(c * (1. + .1 * sin(t * 92.) * sin(h * 17.)), vec3(.03), oeil); }
        void main(){ float v = voileEn(p.xz); if (v > .93) discard; vec3 s = normalize(lisse);
          vec3 c = robe(peau.x, peau.y, peau.z, peau.w) * (.60 + .52 * max(dot(s, soleil), 0.)) + .22 * pow(max(dot(reflect(-soleil, s), normalize(cameraPosition - p)), 0.), 24.); c = mix(c, vec3(.10, .42, .50), clamp(.12 + bas * 1.5, 0., .6)); gl_FragColor = vec4(air(c, p, v), .94 - bas * 1.2); }`,
    }),

    /**
     * Les petits oiseaux (js/oiseaux360.js). L'aile a deux articulations : l'épaule mène, le poignet suit avec un temps de retard ;
     * posé, elle se replie contre le flanc. Trois espèces : moineau, hirondelle, mouette.
     * Le moineau est peint plus gris que nature : la lumière dorée du jeu rend orange un brun franc.
     */
    oiseaux: () => matiere({
      vertexShader: `attribute vec2 partie; attribute vec4 lieu, vol; varying vec3 p, n, teinte, lisse; varying vec2 plume;
        vec3 couleur(float quoi, float e){
          if (e < .5) return quoi < .5 ? vec3(.44, .38, .33) : quoi < 1.5 ? vec3(.84, .81, .77) : quoi < 2.5 ? vec3(.40, .37, .36) : quoi < 3.5 ? vec3(.20, .18, .17) : quoi < 4.5 ? vec3(.47, .37, .29) : quoi < 5.5 ? vec3(.24, .21, .19) : vec3(.28, .24, .22);
          if (e < 1.5) return quoi < .5 ? vec3(.13, .18, .30) : quoi < 1.5 ? vec3(.92, .87, .80) : quoi < 2.5 ? vec3(.15, .19, .31) : quoi < 3.5 ? vec3(.12) : quoi < 4.5 ? vec3(.15, .18, .27) : vec3(.12, .13, .18);
          return quoi < .5 ? vec3(.80, .83, .86) : quoi < 1.5 ? vec3(.97, .97, .96) : quoi < 2.5 ? vec3(.97, .97, .96) : quoi < 3.5 ? vec3(.93, .68, .20) : quoi < 4.5 ? vec3(.74, .78, .82) : quoi < 5.5 ? vec3(.24, .25, .27) : vec3(.97, .97, .96); }
        void main(){ float e = vol.y, l = partie.y, sens = sign(l), r = abs(l), pose = step(1.5, vol.w); vec3 a = position;
          float longueur = e < .5 ? .70 : e < 1.5 ? .56 : .46, gros = e < .5 ? 1.42 : e < 1.5 ? .80 : .72;
          bool aile = partie.x > 3.5 && partie.x < 5.5; lisse = partie.x > 2.5 ? vec3(0.) : normalize(vec3((position.x + .05) * .35, position.y, position.z));   // le corps est rond : sa lumière coule
          if (aile) {
            float bat = 1. - step(.5, vol.w), b = .44, k = .5 - .02, plie = bat * .30 * max(0., cos(vol.x - .35));
            float a1 = mix(.14, .16 + .80 * sin(vol.x), bat), a2 = mix(.02, .08 + 1.05 * sin(vol.x - .95), bat), d1 = min(r, b) * k * (1. - plie * .5), d2 = max(0., r - b) * k * (1. - plie);
            vec3 o = vec3(a.x * (e < .5 ? 1. : .72) - .5 * d2 * (e > .5 ? .9 : .35), a.y + d1 * sin(a1) + d2 * sin(a2), sens * (.02 + d1 * cos(a1) + d2 * cos(a2)));
            vec3 q = vec3(.16 - r * .52 + (a.x - .05) * .35, .030 + .055 * (a.x + .1) - .03 * r, sens * (.122 * gros * (1. - .75 * r * r)));
            a = mix(o, q, pose);
          } else { a.x *= longueur / 1.12; a.yz *= gros; if (partie.x > 5.5 && e > .5 && e < 1.5) a.x -= .16 * pow(abs(l) * .5, 2.) - .03; if (partie.x > 5.5 && pose > .5) a.z *= .45; }
          if (pose > .5) { float i = vol.w > 2.5 ? -.55 : .32, c = cos(i), s = sin(i); a.xy = vec2(a.x * c - a.y * s, a.x * s + a.y * c); lisse.xy = vec2(lisse.x * c - lisse.y * s, lisse.x * s + lisse.y * c); a.y += .15 * gros + (vol.w > 2.5 ? .05 : 0.); }
          else a.y -= .05 * sin(vol.x) * (1. - step(.5, vol.w));
          a *= vol.z; float c = cos(lieu.w), s = sin(lieu.w); p = vec3(lieu.x + a.x * c - a.z * s, lieu.y + a.y, lieu.z + a.x * s + a.z * c); n = p; lisse.xz = vec2(lisse.x * c - lisse.z * s, lisse.x * s + lisse.z * c); teinte = couleur(partie.x, e); plume = vec2(l, partie.x); gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.); }`,
      fragmentShader: `${AIR} varying vec3 p, n, teinte, lisse; varying vec2 plume;
        void main(){ float v = voileEn(p.xz); if (v > .93) discard; vec3 s = normalize(cross(dFdx(n), dFdy(n))); if (dot(s, cameraPosition - p) < 0.) s = -s; if (dot(lisse, lisse) > .3) s = normalize(lisse);
          float raie = abs(plume.x) > .02 ? .92 + .13 * smoothstep(.15, .5, abs(fract(abs(plume.x) * (plume.y > 5.5 ? 2.5 : 11.)) - .5)) : 1.;   // les plumes
          gl_FragColor = vec4(air(teinte * raie * (.62 + .50 * max(dot(s, soleil), 0.) + .06 * s.y), p, v), 1.); }`,
    }),

    /** L'ombre d'un modèle, cuite avec lui : un rectangle posé au sol. */
    ombre: (texture, force) => matiere({
      transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -4,
      uniforms: { o: { value: texture }, part: { value: 1 } },
      vertexShader: `varying vec2 t; varying vec3 p; void main(){ t = uv; ${INSTANCE} vec4 w = M * vec4(position, 1.); p = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`,
      fragmentShader: `${AIR} uniform sampler2D o; uniform float part; varying vec2 t; varying vec3 p;
        void main(){ float v = voileEn(p.xz), a = texture2D(o, t).a * ${force} * part * (1. - smoothstep(.55, .85, v)) * (1. - brume(p.xz)) * (1. - smoothstep(portee * .5, portee * .9, distance(p.xz, cible.xz))); if (a < .01) discard; gl_FragColor = vec4(.05, .07, .10, a); }`,
    }),

    /** Ce que les remparts posent au sol — leur terre battue et leur ombre d'un seul tenant : une image peinte par le jeu, à plat. */
    nappe: (texture) => matiere({
      transparent: true, depthWrite: false, premultipliedAlpha: true, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -4,
      uniforms: { o: { value: texture } },
      vertexShader: 'varying vec2 t; varying vec3 p; void main(){ t = uv; vec4 w = modelMatrix * vec4(position, 1.); p = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }',
      fragmentShader: `${AIR} uniform sampler2D o; varying vec2 t; varying vec3 p;
        void main(){ float v = voileEn(p.xz); vec4 q = texture2D(o, t); if (q.a < .01) discard; float a = q.a * (1. - smoothstep(.55, .85, v)) * (1. - brume(p.xz)); gl_FragColor = vec4(air(q.rgb / q.a, p, v) * a, a); }`,
    }),

    /**
     * Des images dressées face à l'œil, posées par leur pied. Seule leur PROFONDEUR est celle d'un corps debout : le bas,
     * peint sous le pied, n'est pas avalé par le sol, et la tête passe devant ce que le corps cache vraiment.
     * `dessus` : la nouvelle vue d'une troupe, posée sur l'ancienne. Elle en prend la profondeur, un cheveu devant : chaque image
     * a la sienne selon sa hauteur, et celle d'un bélier passait à moitié derrière l'ancienne. (`fond` : le haut et le bas de l'ancienne.)
     */
    panneaux: (texture, seuil, dessus = false) => matiere({
      transparent: true, uniforms: { planche: { value: texture }, pente: { value: 1 } },
      vertexShader: `attribute vec4 pied, cadre, pose${dessus ? ', fond' : ''}; uniform float pente; varying vec2 t; varying vec3 p; varying float force;
        float loin(float z, float y){ vec4 q = projectionMatrix * vec4(0., 0., min(z + ${dessus ? '.25' : '.22'} + (y < 0. ? -y / pente : min(y * pente, 1.4)), -.35), 1.); return q.z / q.w; }
        void main(){ vec2 c = vec2(uv.x, 1. - uv.y); t = cadre.xy + c * cadre.zw; p = pied.xyz; force = abs(pied.w);
          vec4 v = viewMatrix * vec4(p, 1.); float y = pose.y - c.y * pose.w; v.xy += vec2(pose.x + c.x * pose.z, y); gl_Position = projectionMatrix * v;
          gl_Position.z = ${dessus ? 'mix(loin(v.z, fond.y), loin(v.z, fond.x), (y - fond.y) / max(fond.x - fond.y, .01))' : 'loin(v.z, y)'} * gl_Position.w; }`,
      fragmentShader: `${AIR} uniform sampler2D planche; varying vec2 t; varying vec3 p; varying float force;
        void main(){ vec4 c = texture2D(planche, t); if (c.a < ${seuil} || force < .01) discard; float v = voileEn(p.xz); if (v > .93) discard; gl_FragColor = vec4(air(c.rgb / c.a, p, v), c.a * force); }`,
    }),

    /** Des images couchées au sol (poissons, carcasses) — ou des ombres, quand `ombre` : la planche n'a alors qu'une valeur par point. */
    couches: (texture, ombre) => matiere({
      transparent: true, depthWrite: false, uniforms: { planche: { value: texture } },
      vertexShader: `attribute vec4 pied, cadre, pose; varying vec2 t; varying vec3 p; varying float force;
        void main(){ t = cadre.xy + uv * cadre.zw; vec2 l = pose.xy + uv * pose.zw; float c = cos(pied.z), s = sin(pied.z); p = vec3(pied.x + l.x * c - l.y * s, .02, pied.y + l.x * s + l.y * c); force = pied.w;
          vec4 v = viewMatrix * vec4(p, 1.); gl_Position = projectionMatrix * v; vec4 q = projectionMatrix * vec4(v.xy, min(v.z + .18, -.35), 1.); gl_Position.z = q.z / q.w * gl_Position.w; }`,
      fragmentShader: `${AIR} uniform sampler2D planche; varying vec2 t; varying vec3 p; varying float force;
        void main(){ vec4 c = texture2D(planche, t); float v = voileEn(p.xz); ${ombre
          ? 'float a = c.r * force * (1. - smoothstep(.5, .8, v)) * (1. - brume(p.xz)); if (a < .01) discard; gl_FragColor = vec4(.03, .05, .03, a);'
          : 'if (c.a < .02 || v > .93) discard; gl_FragColor = vec4(air(c.rgb / c.a, p, v), c.a * force);'} }`,
    }),

    /** Les marques tracées au sol, sans image : 0 tache molle, 1 anneau de camp, 2 trait (ou arc), 3 écume, 4 disque ; 5 à 8, une empreinte (js/traces.js) : pied, sabot, ornière, patte ; 9, l'eau d'une marée (js/rendu-pouvoirs.js). */
    marques: () => matiere({
      transparent: true, depthWrite: false,
      vertexShader: `attribute vec4 lieu, forme, teinte; varying vec2 t; varying vec3 p; varying vec4 f, k; varying float g;
        void main(){ t = uv * 2. - 1.; f = forme; k = teinte; g = lieu.w; vec2 l = t * forme.xy; float c = cos(lieu.z), s = sin(lieu.z); p = vec3(lieu.x + l.x * c - l.y * s, .025, lieu.y + l.x * s + l.y * c);
          vec4 v = viewMatrix * vec4(p, 1.); gl_Position = projectionMatrix * v; vec4 q = projectionMatrix * vec4(v.xy, min(v.z + .20, -.35), 1.); gl_Position.z = q.z / q.w * gl_Position.w; }`,
      fragmentShader: `${AIR} varying vec2 t; varying vec3 p; varying vec4 f, k; varying float g;
        float el(vec2 q, vec2 c, vec2 r){ return (length((q - c) / r) - 1.) * min(r.x, r.y); }
        /* Le bord de l'empreinte au point q (de -1 à 1, l'avant vers +x) : négatif dedans. */
        float empreinte(vec2 q){ q *= 1.35;
          if (g < 5.5) return min(min(el(q, vec2(.36, 0.), vec2(.62, 1.)), el(q, vec2(-.62, 0.), vec2(.38, .8))), max(abs(q.y) - .62, abs(q.x + .12) - .5));
          if (g < 6.5) return max(el(q, vec2(0.), vec2(1.)), -el(q, vec2(-.75, 0.), vec2(.75, .34)));
          if (g < 7.5) return abs(q.y) - .62;
          return min(el(q, vec2(-.28, 0.), vec2(.62, .66)), min(el(q, vec2(.55, 0.), vec2(.34, .22)), min(el(q, vec2(.4, .5), vec2(.34, .22)), el(q, vec2(.4, -.5), vec2(.34, .22))))); }
        /* L'eau d'une marée : un bord qui ondule, le fond plus sombre au milieu, des reflets qui glissent, l'écume. */
        void eau(){
          float a = atan(t.y, t.x), v = voileEn(p.xz);
          vec3 b1 = texture2D(bruit, p.xz * .43 + temps * vec2(.030, .017)).rgb, b2 = texture2D(bruit, p.zx * .39 - temps * vec2(.021, .034)).rgb, b3 = texture2D(bruit, p.xz * 1.35 + temps * vec2(-.05, .04)).rgb, b4 = texture2D(bruit, p.xz * .12 + temps * .008).rgb;
          float d = length(t) * 1.08 / (1. + .030 * sin(3. * a + temps * .6) + .020 * sin(5. * a - temps * .9) + .013 * sin(9. * a + temps * 1.2) + .009 * sin(16. * a - temps * 1.7)) + (b3.b - .5) * .055 + (b1.b - .5) * .05;
          if (d > 1.02) discard;
          float filet = pow(1. - clamp(abs(b1.b - b2.b) * 3.4, 0., 1.), 7.) * smoothstep(.35, .62, b4.b + (b3.b - .5) * .5), lames = 0.;
          for (int i = 0; i < 3; i++) { float u = fract(temps * .2 + float(i) / 3.), q = .5 + .44 * u; lames += (1. - smoothstep(.0, .030, abs(d - q))) * smoothstep(.50, .66, b3.b * .55 + b1.b * .45) * sin(u * 3.1416) * .85; }
          vec3 c = mix(vec3(.05, .32, .50), vec3(.13, .52, .62), smoothstep(.1, .85, d + (b4.b - .5) * .5)); c = mix(c, vec3(.38, .72, .72), smoothstep(.80, .98, d));
          c += vec3(.55, .78, .78) * filet * .55;
          float ecume = max(lames, smoothstep(.930, .975, d + (b3.g - .5) * .06) * smoothstep(.30, .56, b3.b + smoothstep(.95, 1., d) * .35));
          c = mix(c, k.rgb, (1. - smoothstep(.0, .009, abs(d - .925))) * .55); c = mix(c, vec3(.97), clamp(ecume, 0., 1.));
          float o = mix(.84, .62, smoothstep(.55, .95, d)) + .4 * ecume; gl_FragColor = vec4(air(c, p, v), min(o, 1.) * k.a * (1. - smoothstep(.99, 1.02, d)) * (1. - smoothstep(.6, .9, v)));
        }
        void main(){
          if (g > 8.5) { eau(); return; }
          if (g > 4.5) {
            float d = empreinte(t), n = .04, c = cos(f.w), s = sin(f.w); vec2 r = vec2(empreinte(t + vec2(n, 0.)) - d, empreinte(t + vec2(0., n)) - d) / n / f.xy; r /= max(length(r), 1e-4);
            float jour = dot(vec2(r.x * c - r.y * s, r.x * s + r.y * c), normalize(soleil.xz)), creux = 1. - smoothstep(-.42, .10, d), paroi = exp(-pow((d + .14) / .24, 2.)), talus = exp(-pow((d - .24) / .16, 2.));
            float noir = creux * .46 + max(jour, 0.) * paroi * .50 + max(-jour, 0.) * talus * .30, clair = max(-jour, 0.) * paroi * .50 + max(jour, 0.) * talus * .42, a = min(max(noir, clair) * k.a, .95), v = voileEn(p.xz);
            if (g > 6.5 && g < 7.5) a *= 1. - smoothstep(.5, 1., abs(t.x));
            a *= (1. - smoothstep(.6, .9, v)) * (1. - brume(p.xz)); if (a < .01) discard; gl_FragColor = vec4(air(clair > noir ? mix(k.rgb, vec3(1.), .80) : k.rgb, p, v), a); return;
          }
          float d = length(t), e = fwidth(d) * .75, a; vec3 c = k.rgb; float bord = 1. - smoothstep(1. - e, 1. + .2 * e, d);
          if (g < .5) a = 1. - smoothstep(.25, 1., d);
          else if (g < 1.5) { float o = smoothstep(1. - f.z - e, 1. - f.z, d), n = smoothstep(1. - f.z * .30 - e, 1. - f.z * .30, d) + 1. - smoothstep(1. - f.z * .7 - e, 1. - f.z * .7, d); a = bord * mix(.18, 1., o); c = mix(c, vec3(.03, .05, .02), o * n * .55); }
          else if (g < 2.5) { a = bord * smoothstep(1. - f.z - e, 1. - f.z, d); if (f.w < .999 && fract(atan(t.x, -t.y) / 6.2831853) > f.w) a = 0.; }
          else if (g < 3.5) a = pow(max(1. - d, 0.), 1.4);
          else a = bord;
          float v = voileEn(p.xz); a *= k.a * (1. - smoothstep(.6, .9, v)); if (g < .5) a *= 1. - brume(p.xz); if (a < .01) discard; gl_FragColor = vec4(air(c, p, v), a); }`,
    }),
  };
}

/** De petites vagues, en carreau sans couture : la pente du flot (rouge, vert), et un moutonnement pour les nuages (bleu). */
function bruit(N = 128) {
  const h = new Float32Array(N * N), n = new Float32Array(N * N);
  let g = 7;
  const al = () => (g = (g * 16807) % 2147483647) / 2147483647;
  const ajouter = (sur, a, b, w) => {
    const f = al() * 6.283;
    for (let y = 0, i = 0; y < N; y++) for (let x = 0; x < N; x++, i++) sur[i] += w * Math.sin((2 * Math.PI * (a * x + b * y)) / N + f);
  };
  for (let i = 0; i < 46; i++) { const a = 1 + Math.floor(al() * 11), b = Math.floor(al() * 23) - 11; ajouter(h, a, b, 1 / (2 + Math.hypot(a, b))); }
  for (let i = 0; i < 26; i++) { const a = 1 + Math.floor(al() * 5), b = Math.floor(al() * 11) - 5; ajouter(n, a, b, 1 / (1 + Math.hypot(a, b))); }
  let bas = Infinity, haut = -Infinity;
  for (const v of n) { bas = Math.min(bas, v); haut = Math.max(haut, v); }
  const d = new Uint8Array(N * N * 4), octet = (v) => Math.max(0, Math.min(255, v));
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const i = y * N + x;
    d[4 * i] = octet(128 + (h[y * N + ((x + 1) % N)] - h[i]) * 190);
    d[4 * i + 1] = octet(128 + (h[((y + 1) % N) * N + x] - h[i]) * 190);
    d[4 * i + 2] = octet(255 * (n[i] - bas) / (haut - bas));
    d[4 * i + 3] = 255;
  }
  const t = new T.DataTexture(d, N, N);
  t.wrapS = t.wrapT = T.RepeatWrapping; t.magFilter = T.LinearFilter; t.minFilter = T.LinearMipmapLinearFilter; t.generateMipmaps = true; t.needsUpdate = true;
  return t;
}
