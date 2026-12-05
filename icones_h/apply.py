"""Applique l'expérimentation « Icônes H » sur le dépôt H_BIBLE (cwd = racine du dépôt)."""
import re, os, glob, shutil, sys
sys.path.insert(0, '/tmp')
from helper import rd, wr, add_entry

SRC = os.environ['ICONES_SRC']  # dossier icones_h du builder
rep = []

# 1) SVG + widget
os.makedirs('assets/h_icons', exist_ok=True)
for f in sorted(glob.glob(SRC + '/svg/*.svg')):
    shutil.copy(f, 'assets/h_icons/' + os.path.basename(f))
shutil.copy(SRC + '/h_icons.dart', 'lib/config/h_icons.dart')
rep.append('copié : assets/h_icons/*.svg (%d) + lib/config/h_icons.dart' % len(glob.glob('assets/h_icons/*.svg')))

# 2) pubspec : déclarer le dossier d'assets
s, crlf = rd('pubspec.yaml')
if 'assets/h_icons/' not in s:
    m = re.search(r'^(\s*)- assets/logo_light\.svg\s*$', s, flags=re.M)
    assert m, 'ancre pubspec introuvable'
    s = s[:m.end()] + '\n' + m.group(1) + '- assets/h_icons/' + s[m.end():]
    wr('pubspec.yaml', s, crlf)
    rep.append('pubspec.yaml : assets/h_icons/ déclaré')

# 3) AppSettings : réglage persistant
s, crlf = rd('lib/config/app_settings.dart')
if 'useHIcons' not in s:
    a = "  static final ValueNotifier<bool> lockRotation = ValueNotifier(false);\n"
    assert a in s
    s = s.replace(a, a + "\n  /// Expérimentation : afficher les icônes personnalisées de Hans (assets/h_icons) à la place des icônes Material.\n  static final ValueNotifier<bool> useHIcons = ValueNotifier(false);\n", 1)
    b = "    lockRotation.value = prefs.getBool('lock_rotation') ?? false;\n"
    assert b in s
    s = s.replace(b, b + "    useHIcons.value = prefs.getBool('use_h_icons') ?? false;\n", 1)
    c = "  static Future<void> setLockRotation(bool value) async {"
    assert c in s
    s = s.replace(c, "  static Future<void> setUseHIcons(bool value) async {\n    useHIcons.value = value;\n    final prefs = await SharedPreferences.getInstance();\n    await prefs.setBool('use_h_icons', value);\n  }\n\n" + c, 1)
    wr('lib/config/app_settings.dart', s, crlf)
    rep.append('app_settings.dart : useHIcons + setUseHIcons + chargement')

# 4) Réglage dans Paramètres > Apparence
p = 'lib/screens/settings_screen/settings_sections.dart'
s, crlf = rd(p)
if "id: 'h_icons'" not in s:
    anchor = "          ),\n        ],\n      ),\n      SearchSection(\n        id: 'coloration',"
    assert s.count(anchor) == 1, 'ancre settings_sections introuvable'
    item = (
        "          ),\n"
        "          SearchItem(\n"
        "            id: 'h_icons',\n"
        "            title: 'Icônes H (expérimental)',\n"
        "            subtitle: 'Utiliser les icônes personnalisées de H',\n"
        "            keywords: const ['icônes', 'icones', 'icons', 'personnalisées', 'H', 'design', 'nouvelles', 'expérimental', 'test'],\n"
        "            build: (t) => ValueListenableBuilder<bool>(\n"
        "              valueListenable: AppSettings.useHIcons,\n"
        "              builder: (context, on, _) => SettingRow(\n"
        "                icon: Icons.brush_rounded,\n"
        "                title: 'Icônes H (expérimental)',\n"
        "                subtitle: on ? 'Icônes personnalisées actives' : 'Icônes standard (par défaut)',\n"
        "                tokens: t,\n"
        "                onTap: () => AppSettings.setUseHIcons(!on),\n"
        "                trailing: _switch(on, (v) => AppSettings.setUseHIcons(v)),\n"
        "              ),\n"
        "            ),\n"
        "          ),\n"
        "        ],\n      ),\n      SearchSection(\n        id: 'coloration',"
    )
    s = s.replace(anchor, item, 1)
    wr(p, s, crlf)
    rep.append('settings_sections.dart : bouton « Icônes H (expérimental) » dans Apparence')

# 5) Remplacer Icon de Flutter par celui de H (hide Icon) dans les bibliothèques qui l'utilisent
ICON_CALL = re.compile(r'(?<![A-Za-z0-9_])Icon\(')
FL = re.compile(r"^import 'package:flutter/(material|widgets|cupertino)\.dart';[ \t]*$", re.M)
FL_ANY = re.compile(r"^import 'package:flutter/(material|widgets|cupertino)\.dart'(.*);\s*$", re.M)
roots = []
for f in sorted(glob.glob('lib/**/*.dart', recursive=True)):
    if f == 'lib/config/h_icons.dart':
        continue
    s, _ = rd(f)
    if re.search(r"^part of ", s, flags=re.M):
        continue
    roots.append((f, s))
patched = 0
for f, s in roots:
    uses = bool(ICON_CALL.search(s))
    for pm in re.finditer(r"^part '([^']+)';", s, flags=re.M):
        pp = os.path.normpath(os.path.join(os.path.dirname(f), pm.group(1)))
        if os.path.exists(pp):
            ps, _ = rd(pp)
            if ICON_CALL.search(ps):
                uses = True
    if not uses:
        continue
    s, crlf = rd(f)
    flutter_imports = FL_ANY.findall(s)
    odd = [x for x in flutter_imports if x[1].strip()]
    if odd:
        rep.append('ATTENTION import avec show/hide/as, non traité : ' + f)
        continue
    if not FL.search(s):
        rep.append('ATTENTION aucun import material/widgets/cupertino : ' + f)
        continue
    s = FL.sub(lambda m: "import 'package:flutter/%s.dart' hide Icon;" % m.group(1), s)
    # ajouter l'import h_icons après le dernier import
    imps = list(re.finditer(r"^import [^\n]+;[ \t]*$", s, flags=re.M))
    last = imps[-1]
    s = s[:last.end()] + "\nimport 'package:h_bible/config/h_icons.dart';" + s[last.end():]
    wr(f, s, crlf)
    patched += 1
    rep.append('Icon → H : ' + f)
rep.append('bibliothèques modifiées : %d' % patched)
open('/tmp/res/apply_report.txt', 'w', encoding='utf-8').write('\n'.join(rep) + '\n')
print('\n'.join(rep))
