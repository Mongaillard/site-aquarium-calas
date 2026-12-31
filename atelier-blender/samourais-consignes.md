# Les Samouraïs (septième peuple) : idée et images de référence

Après les Sans-Repos. Même méthode : images de référence faites dans ChatGPT par l'auteur (31 décembre, treize images), puis sculptées dans Blender.
Dossier des bâtiments : `samourais` ; préfixe des troupes : `sam-` ; identifiant : `samourai`. Nom proposé à l'auteur : les **Kazéens** (de *kaze*, le vent), « Armée de samouraïs ».

## Allure
Laque noire et rouge sombre, or, lamelles lacées, bois et cordages ; étoffes et cordons du camp (bleu roi), soie brodée de vagues et de fleurs de cerisier ; cerisiers roses, lanternes de pierre, pont rouge.

## Images de référence reçues
Hors du dépôt, sous `/root/.claude/uploads/60b45b6c-2e27-5613-ba48-476454990b78/` (copies nommées dans `<atelier>/sam/`) :
`b8fe236d` tête du samouraï (chignon, dessus du crâne rasé, cicatrice à la joue gauche), `fbdac8da` tête de l'archère (queue haute, mèches libres, trait rouge sous chaque œil),
`e317f3ce` tête du vieux maître (cheveux, sourcils, longue moustache et barbiche blancs), `e2983dba` les cinq tenues : fantassin au chapeau conique laqué et à la lance, samouraï en grande armure
à cornes dorées, archère au grand arc, colosse au masque de démon rouge et à la massue cloutée, prêtresse en blanc au bâton à anneaux,
`1c220ddd` dragon oriental (écailles bleu nuit, crinière et panache nacrés, bois dorés, perle), `ed155477` cheval noir au masque de dragon laqué, `8733ffed` quatre bâtiments : château à cinq étages, maison au toit de
chaume, pagode de guet à la cloche, forge ouverte, `8419feba` renard blanc à neuf queues, `4fa3249a` paysanne à la houe, arquebusier, porteur de pavois à la tête de lion, bélier-dragon sous son toit de tuiles, catapulte de bambou.
Le même jour, quatre visages pour les Astréens : `727041f0` le garde blond, `8b256c99` l'arcaniste roux (étoile bleue à la tempe), `55d75597` la messagère aux tresses plaquées, `961f37cb` l'alchimiste à la grosse moustache.

## Les troupes
| Place dans le jeu | Fichier | Qui | D'après |
|---|---|---|---|
| villager | paysanne | Paysanne à la houe | ouvrière ; visage de l'archère sans peinture |
| militia | samourai | Samouraï au sabre, chignon découvert, armure légère | tête du samouraï |
| spearman | lancier | Fantassin au chapeau laqué, longue lance | cinq tenues |
| archer | archere | Archère au grand arc | tête de l'archère, cinq tenues |
| crossbowman | arquebusier | Arquebusier | planche des ouvriers et engins |
| horseArcher | archere-montee | Archère sur cheval noir | archère, cheval |
| scout | renard | Esprit renard à neuf queues : rapide, il éclaire la carte | renard |
| knight | cavalier | Samouraï sur le cheval au masque de dragon | cheval |
| champion | general | Vieux maître en grande armure à cornes dorées | tête du vieux maître, cinq tenues |
| priest | pretresse | Prêtresse au bâton à anneaux | cinq tenues |
| ram, catapult | belier, catapulte | Bélier-dragon, catapulte de bambou | engins |
| pavoisier | pavois | Porteur du grand pavois | planche des ouvriers et engins |
| frondeur | ninja | Ninja aux étoiles de métal | à dessiner dans la même famille |
| sapeur | colosse | Colosse au masque de démon, massue cloutée : il rase les bâtiments | cinq tenues |
| hydra | dragon | Dragon oriental à la perle | dragon |
| bateauPeche, trireme, grandNavire | barque, jonque, chateau-flottant | trois navires | à dessiner |

## Ce qui les rend différents (à régler au banc d'essai d'équilibre)
- **Le premier coup** : un samouraï, un cavalier ou un général qui n'a pas combattu depuis quelques secondes frappe bien plus fort son premier coup, sabre tiré du fourreau.
- **Pouvoir, le Vent des pétales** : un tourbillon de pétales couvre l'endroit touché ; les tirs de l'ennemi s'y perdent en partie, vos troupes y avancent plus vite.
- **Dragon** : long, rapide, il ondule ; son souffle frappe en ligne.
- Technologie propre : lames pliées.

## Ordre de travail
Têtes, puis troupes à pied, bâtiments, montures et renard, dragon, engins, navires, remparts ; ensuite seulement `branche_samourais.py` (sur le modèle de `branche_morts.py`).
