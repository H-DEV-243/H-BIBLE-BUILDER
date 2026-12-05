"""Bibliothèque d'icônes H, version 2 : remplace les 18 SVG, ajoute le registre, la galerie
et l'activation à distance (cwd = racine du dépôt H_BIBLE)."""
import re, os, glob, shutil, sys, json, hashlib
sys.path.insert(0, '/tmp')
from helper import rd, wr

SRC = os.environ['ICONES_SRC']  # dossier icones_h2 du builder
rep = []

# 0) Les SVG poussés doivent être identiques à ceux qui ont été vectorisés (empreintes)
man = json.load(open(SRC + '/manifest.json', encoding='utf-8'))
bad = []
for name, h in sorted(man.items()):
    p = SRC + '/svg/' + name
    if not os.path.exists(p):
        bad.append(name + ' : absent')
        continue
    got = hashlib.sha256(open(p, 'rb').read().rstrip()).hexdigest()[:16]
    if got != h:
        bad.append('%s : empreinte %s, attendue %s' % (name, got, h))
extra = sorted(set(os.path.basename(f) for f in glob.glob(SRC + '/svg/*.svg')) - set(man))
if extra:
    bad.append('SVG hors manifeste : ' + ', '.join(extra))
if bad:
    print('SVG INVALIDES :')
    print('\n'.join(bad))
    open('/tmp/res/apply_report.txt', 'w', encoding='utf-8').write('SVG INVALIDES\n' + '\n'.join(bad) + '\n')
    sys.exit(2)
rep.append('SVG verifies (empreintes) : %d' % len(man))

# 1) SVG (remplacement des 18 fichiers), code, galerie, script de vectorisation
os.makedirs('assets/h_icons', exist_ok=True)
for f in sorted(glob.glob(SRC + '/svg/*.svg')):
    shutil.copy(f, 'assets/h_icons/' + os.path.basename(f))
rep.append('remplace : %d SVG dans assets/h_icons/' % len(man))
shutil.copy(SRC + '/h_icons.dart', 'lib/config/h_icons.dart')
shutil.copy(SRC + '/h_icons_gallery_screen.dart', 'lib/screens/h_icons_gallery_screen.dart')
os.makedirs('scripts', exist_ok=True)
shutil.copy(SRC + '/vectoriser_icone.py', 'scripts/vectoriser_icone.py')
rep.append('copie : lib/config/h_icons.dart, lib/screens/h_icons_gallery_screen.dart, scripts/vectoriser_icone.py')

# 2) pubspec : le dossier d'assets doit déjà être déclaré
s, _ = rd('pubspec.yaml')
assert 'assets/h_icons/' in s, 'assets/h_icons/ non declare dans pubspec.yaml'

# 3) AppSettings : activation à distance
s, crlf = rd('lib/config/app_settings.dart')
if 'featureHIcons' not in s:
    a = "  static final ValueNotifier<bool> featureLogo = ValueNotifier(true);\n"
    assert a in s, 'ancre featureLogo introuvable (app_settings.dart)'
    s = s.replace(a, a + "  /// Activation à distance (Firestore config/branding, features.h_icons) du réglage Icônes H. Coupé = icônes standard partout.\n  static final ValueNotifier<bool> featureHIcons = ValueNotifier(true);\n", 1)
    wr('lib/config/app_settings.dart', s, crlf)
    rep.append('app_settings.dart : featureHIcons')

# 4) main.dart : lecture du drapeau dans features (comme les autres)
s, crlf = rd('lib/main.dart')
if 'featureHIcons' not in s:
    a = "            AppSettings.featureLogo.value = features['logo'] ?? true;\n"
    assert a in s, 'ancre featureLogo introuvable (main.dart)'
    s = s.replace(a, a + "            AppSettings.featureHIcons.value = features['h_icons'] ?? true;\n", 1)
    wr('lib/main.dart', s, crlf)
    rep.append("main.dart : features['h_icons'] (défaut true)")

# 5) settings_screen.dart : import de la galerie
p = 'lib/screens/settings_screen.dart'
s, crlf = rd(p)
imp = "import 'package:h_bible/config/h_icons.dart';"
gimp = "import 'package:h_bible/screens/h_icons_gallery_screen.dart';"
gallery_ok = imp in s
if gallery_ok and gimp not in s:
    s = s.replace(imp, imp + '\n' + gimp, 1)
    wr(p, s, crlf)
    rep.append('settings_screen.dart : import de la galerie')
if not gallery_ok:
    rep.append('ATTENTION import h_icons absent de settings_screen.dart : galerie non branchee')

# 6) Paramètres : interrupteur + galerie, visibles seulement si features.h_icons n'est pas coupé
p = 'lib/screens/settings_screen/settings_sections.dart'
s, crlf = rd(p)
if 'featureHIcons' not in s:
    start_marker = "          SearchItem(\n            id: 'h_icons',"
    tail = "                trailing: _switch(on, (v) => AppSettings.setUseHIcons(v)),\n              ),\n            ),\n          ),\n"
    i = s.index(start_marker)
    j = s.index(tail, i) + len(tail)
    block = s[i:j]
    gallery = (
        "          SearchItem(\n"
        "            id: 'h_icons_gallery',\n"
        "            title: 'Bibliothèque d’icônes H',\n"
        "            subtitle: 'Voir toutes les icônes dessinées à la main',\n"
        "            keywords: const ['icônes', 'icones', 'icons', 'bibliothèque', 'galerie', 'design', 'H'],\n"
        "            build: (t) => SettingRow(\n"
        "              icon: Icons.grid_view_rounded,\n"
        "              title: 'Bibliothèque d’icônes H',\n"
        "              subtitle: 'Voir toutes les icônes dessinées à la main',\n"
        "              tokens: t,\n"
        "              chevron: true,\n"
        "              onTap: () => Navigator.of(context).push(\n"
        "                MaterialPageRoute<void>(builder: (_) => const HIconsGalleryScreen()),\n"
        "              ),\n"
        "            ),\n"
        "          ),\n"
    )

    def ind(x):
        return ''.join(('  ' + l if l.strip() else l) for l in x.splitlines(True))

    new = "          if (AppSettings.featureHIcons.value) ...[\n" + ind(block) + (ind(gallery) if gallery_ok else '') + "          ],\n"
    s = s[:i] + new + s[j:]
    wr(p, s, crlf)
    rep.append('settings_sections.dart : interrupteur (et galerie) conditionnes par featureHIcons')

open('/tmp/res/apply_report.txt', 'w', encoding='utf-8').write('\n'.join(rep) + '\n')
print('\n'.join(rep))
