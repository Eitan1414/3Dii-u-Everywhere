# 3Dii U Builder — paquet Linux expérimental

Port non officiel du dépôt J-Glitch2502/3dii-u, révision
`90ac09e6c717c5022d5aa40f74030854cca11776` (4 décembre 2026).
Le statut et les résultats de la version Windows ne constituent pas une
validation de ce port Linux.

## Installation sur Linux Mint 22.x, Intel/AMD 64 bits

Dans le dossier contenant le fichier téléchargé :

```sh
sudo apt install ./3dii-u-builder_2.0+git20261204.90ac09e+linux1_amd64.deb
```

Ouvrir **3Dii U Builder (Linux experimental)** dans le menu, ou lancer :

```sh
3dii-u-builder
```

Si la fenêtre reste noire, essayer l'action « Utiliser le rendu logiciel »
du raccourci, ou :

```sh
3dii-u-builder --safe-graphics
```

Le programme contient Python, Qt/PySide6, makerom, devkitPPC/wut,
le générateur de shaders et les compilateurs CafeGLSL Linux.
Wine, Proton et une installation Python séparée ne sont pas nécessaires.
Les bibliothèques d'affichage du système sont installées par apt.
Les fichiers propres aux consoles et aux jeux restent à fournir par
l'utilisateur, comme dans la version officielle.

Le paquet limite par défaut à deux compilations simultanées. Pour n'en
autoriser qu'une :

```sh
THREEDII_JOBS=1 3dii-u-builder
```

Construire des jeux reste une tâche intensive, même si ce paquet est déjà
compilé. Les fichiers de travail vont dans
`~/.local/share/3Dii U Builder`, et les réglages dans
`~/.config/3Dii U Builder` (ou les emplacements XDG personnalisés).
La désinstallation ne supprime pas ces données personnelles.

```sh
sudo apt remove 3dii-u-builder
```

La mise à jour automatique Windows est désactivée pour ce paquet.
Une future version Linux doit être installée sous forme d'un nouveau `.deb`.
Les sons d'ambiance de l'interface restent spécifiques à Windows ;
la préécoute d'un son ouvre le lecteur audio du bureau sous Linux.
Les outils de développement `trial`/Cemu dans `tools/win` restent spécifiques
à Windows ; ils ne sont pas utilisés par le parcours normal du Builder.
Le module Aroma personnalisé pour les petites mises à jour WUHB n'est pas
fourni : suivre la documentation amont si cette fonction est nécessaire.

## Vérification

Les résultats effectivement obtenus sont consignés dans `VALIDATION.txt`,
livré avec les sources. La validation couvre notamment la fenêtre QML, les
outils natifs et une recompilation d'un programme ARM synthétique écrit pour
le test. Elle ne constitue pas un essai d'un jeu commercial sur une Wii U,
ni un essai sur le portable de l'utilisateur.

## Sources et dépendances

Le code modifié de l'application est installé, lisible et modifiable, dans
`/opt/3dii-u-builder/engine`. Le correctif par rapport à la révision amont se
trouve dans `/usr/share/doc/3dii-u-builder/linux-port.patch`.
L'archive de sources associée contient également la source de CafeGLSL
v0.2.0 avec le correctif déterministe, ainsi que les objets des deux outils
hôtes liés statiquement, pour permettre leur réédition de liens.
Les bibliothèques partagées Python/Qt restent remplaçables séparément.

Entrées utilisées :

| Composant | Version et source |
| --- | --- |
| Application | https://github.com/J-Glitch2502/3dii-u/tree/90ac09e6c717c5022d5aa40f74030854cca11776 |
| Python autonome | CPython 3.12.16, python-build-standalone 20261201, variante x86_64-unknown-linux-gnu install_only_stripped : https://github.com/astral-sh/python-build-standalone/releases/tag/20261201 |
| Qt/PySide6 | PySide6-Essentials et shiboken6 6.10.1 : https://code.qt.io/cgit/pyside/pyside-setup.git/ et https://download.qt.io/archive/qt/6.10/6.10.1/ |
| Dépendances Python | Versions exactes dans `python-requirements.lock.txt` ; sources des projets et licences dans les métadonnées `*.dist-info` du runtime |
| devkitPPC/wut | Image officielle devkitpro/devkitppc, manifeste amd64 `sha256:f97cca81c09ce3a24ebb34cc3e0eb515a9d0490ae3c8be6f1d8e7f4960f17170` ; paquets exacts dans `sdk-packages.txt` |
| Sources de la chaîne devkitPro | https://github.com/devkitPro/buildscripts (recettes, correctifs et références aux archives GNU/newlib), https://github.com/devkitPro/pacman-packages, https://github.com/devkitPro/wut/tree/v1.9.2 et https://github.com/devkitPro/wut-tools/tree/v1.3.5 |
| CafeGLSL hôte | v0.2.0, `e3e385c700e6e70dd2d9d6cd015162991084df6b`, https://github.com/Exzap/CafeGLSL/tree/e3e385c700e6e70dd2d9d6cd015162991084df6b, correctif `tools/win/cafeglsl_deterministic.patch` |
| CafeGLSL de secours | v1.0.0-rc1, Linux x86_64, vérifié par `tools/setup_fallback_compiler.py` |
| Bibliothèques Wii U CafeGLSL et AAC | Archive amont `3dii-u-deps-1.zip`, SHA-256 `9cad1a44cfd2322cbc1c269e6774adb136cf57c5b1eb2d0273a4fa1c0a9caa0e` : https://github.com/J-Glitch2502/3dii-u/releases/tag/deps-1 ; sources CafeGLSL v1.0.0-rc1 et FFmpeg 4.4, recette `tools/aac_build.sh` |
| makerom | v0.19.0, version ubuntu_x86_64 : https://github.com/3DSGuy/Project_CTR/releases/tag/makerom-v0.19.0 |

Les sources et licences de chaque bibliothèque restent celles de leurs
auteurs. Le port de l'application est sous EUPL-1.2. Les notices complètes
sont conservées dans `THIRD_PARTY_LICENSES.md` et les répertoires des
dépendances. Les licences du runtime Python autonome se trouvent dans
`python/lib/python3.12/LICENSE*` et les métadonnées de distribution.

## Reconstruction

Sur une machine de développement Linux disposant de GCC/G++, flex, bison,
m4, Meson, Ninja, zlib et expat avec leurs fichiers de développement :

1. Récupérer les entrées ci-dessus et installer les dépendances Python dans
   le runtime autonome avec son propre `bin/python3 -m pip install`.
2. Construire CafeGLSL v0.2.0 depuis sa source avec le correctif déterministe :

```sh
git apply /chemin/3dii-u/tools/win/cafeglsl_deterministic.patch
# Pour le binaire autonome, forcer la dépendance zlib statique dans meson.build :
# dep_zlib = dependency('zlib', version : '>= 1.2.3', static : true, ...)
meson setup build -Db_sanitize=none -Dtools=glsl -Dvulkan-drivers= \
  -Dgallium-drivers=r600 -Db_lundef=false -Dglx=disabled -Degl=disabled \
  -Dplatforms= -Dllvm=disabled -Dzstd=disabled --buildtype=release \
  -Dcpp_link_args=-static -Dc_link_args=-static
ninja -C build -j2 cafecompiler/glslcompiler.elf
```

3. Dans les sources de 3Dii U, construire le générateur hôte :

```sh
python3 - <<'PY'
import sys, types
sys.path.insert(0, 'tools/win')
import build3ds
print(build3ds.build_shadergen(types.SimpleNamespace(jobs=2, force=False)))
PY
```

4. Placer les bibliothèques Wii U de l'archive `deps-1` dans leurs
   répertoires d'origine, makerom Linux dans `builder/bin/makerom`, puis
   lancer `python3 tools/setup_fallback_compiler.py`.
5. Assembler le paquet sans privilèges administrateur :

```sh
python3 tools/linux/build_deb.py \
  --sdk /chemin/devkitpro \
  --python /chemin/python-autonome \
  --shadergen /chemin/build_win/shadergen/shadergen \
  --glslcompiler /chemin/CafeGLSL/build/cafecompiler/glslcompiler.elf \
  --output /chemin/sortie
```

Le paquet inclut sa chaîne de compilation Wii U et n'installe aucun fichier
dans une éventuelle installation devkitPro préexistante.
