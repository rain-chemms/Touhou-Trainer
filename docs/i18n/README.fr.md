# Touhou Trainer

Un modificateur de bureau Windows pour 13 jeux principaux de la série Touhou
Project. Il lit et modifie la mémoire du jeu en direct et propose, en option,
des multiplicateurs à l'exécution pour les dégâts, la vitesse de déplacement et
la cadence de tir (tir principal et options). Il ne modifie pas les fichiers du
jeu et ne contient aucune donnée du jeu.

![Interface screenshot](../images/screenshots/screenshot.fr.png)

## Jeux pris en charge

| ID | Titre anglais officiel |
|---|---|
| TH20 | Fossilized Wonders |
| TH18 | Unconnected Marketeers |
| TH17 | Wily Beast and Weakest Creature |
| TH16 | Hidden Star in Four Seasons |
| TH15 | Legacy of Lunatic Kingdom |
| TH14 | Double Dealing Character |
| TH13 | Ten Desires |
| TH12 | Undefined Fantastic Object |
| TH11 | Subterranean Animism |
| TH10 | Mountain of Faith |
| TH08 | Imperishable Night |
| TH07 | Perfect Cherry Blossom |
| TH06 | The Embodiment of Scarlet Devil |

## Fonctionnalités

- Lire, définir et verrouiller la Puissance, les Vies, les Cartes de sort (bombes)
  et, lorsque le jeu l'expose, le Score.
- Multiplicateur de dégâts à l'exécution (0.10–100.00×), multiplicateur de vitesse
  de déplacement du joueur (0.10–10.00×) et multiplicateur de cadence de tir qui
  s'applique au tir principal et aux options (0.10–10.00×).
- Les correctifs sont appliqués uniquement au processus en cours d'exécution et
  sont restaurés lorsque le multiplicateur est désactivé ou que le modificateur
  se ferme.
- Validation automatique de la version de l'exécutable du jeu sélectionné.
- 18 langues d'interface et une liste de langues défilante.
- Prise en charge du DPI système avec mise à l'échelle automatique des polices
  Tk.

## Langues de l'interface

简体中文, 繁體中文, 日本語, English, 한국어, العربية, Français, Deutsch, Español,
Русский, Italiano, Bahasa Indonesia, Tiếng Việt, Português (Brasil), ไทย, Polski,
Nederlands, Türkçe.

Voir l'[index des langues](README.md) pour les liens vers tous les fichiers README
localisés.

## Configuration requise

- Windows 10 ou 11, 64 bits.
- Python 3.10 ou ultérieur (Python 3.12 recommandé) avec `tkinter` de la
  bibliothèque standard.
- PyInstaller n'est nécessaire que pour compiler l'exécutable portable. Le script
  de compilation l'installe dans un environnement virtuel temporaire s'il est
  absent.
- Une instance de l'exécutable correspondant à la version de jeu prise en charge
  doit déjà être en cours d'exécution.

## Exécution depuis les sources

Exécutez depuis la racine du projet :

```powershell
cd th20_trainer
python th20_trainer.py
python th20_trainer.py --lang en --game th20
```

`--game` accepte les ID listés ci-dessus. `--lang` accepte les codes de langue
d'interface utilisés par les fichiers de locale (par exemple `en`, `de`, `pt-BR`,
`zh-Hans`). Le modificateur peut aussi être lancé avec `START.bat`.

## Compiler la version portable

Exécutez depuis la racine du projet :

```powershell
python th20_trainer\build_release.py
```

Le script valide tous les fichiers de locale, compile l'exécutable monofichier
avec PyInstaller, met à jour le SHA-256 dans `release/使用说明.txt` et crée
`release/TouhouTrainer-portable-win64.zip`. Les fichiers JSON localisés sont
intégrés à l'exécutable. `release/使用说明.txt` doit exister ; il est inclus dans
cet arbre de sources, tandis que l'exe et le zip générés ne sont volontairement
pas commités.

## Arborescence du projet

```text
Touhou Trainer/
├─ th20_trainer/
│  ├─ th20_trainer.py       # interface graphique, accès mémoire et correctifs à l'exécution
│  ├─ i18n.py               # chargement des langues, alias et repli
│  ├─ build_release.py      # script de compilation de la version
│  ├─ README.md             # manuel technique complet (chinois)
│  ├─ START.bat
│  ├─ assets/
│  └─ locales/              # 18 catalogues JSON
├─ release/使用说明.txt      # manuel utilisateur et fichier de hash (espace réservé/mise à jour)
├─ docs/
│  ├─ AI_HANDOFF.md         # notes de reprise détaillées pour les agents d'IA
│  ├─ images/
│  └─ i18n/                 # fichiers README localisés
├─ AGENTS.md                # règles d'entrée succinctes pour les agents d'IA
├─ README.md                # point d'entrée principal du projet
└─ .gitignore
```

## Documentation

- [Manuel technique complet (chinois)](../../th20_trainer/README.md)
- [Notes de reprise pour l'IA](../AI_HANDOFF.md)
- [Index des langues](README.md)
- [Point d'entrée principal du projet](../../README.md)

## Remarques et limitations

- N'utilisez le modificateur qu'avec des jeux que vous possédez légalement.
  Les exécutables, fichiers de données et ressources du jeu ne sont pas inclus
  dans ce dépôt.
- Le modificateur ne modifie que la mémoire du processus. Fermer le modificateur
  ou redémarrer le jeu restaure les valeurs et les octets de code d'origine.
- Certaines entrées partagent un mutex à instance unique (TH12, TH13 et TH14) ;
  n'en exécutez qu'une à la fois.
- Si la mise à l'échelle de l'affichage Windows est modifiée alors que le
  modificateur est déjà en cours d'exécution, la fenêtre peut paraître
  temporairement floue jusqu'à son redémarrage. Les changements de mise à
  l'échelle sur plusieurs écrans ne sont pas pris en charge par Per-Monitor V2
  dans cette version.
- Le texte arabe est entièrement traduit et rendu, mais la disposition générale
  de l'interface reste de gauche à droite.
