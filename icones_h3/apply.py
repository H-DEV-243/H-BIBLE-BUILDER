"""Bibliothèque d'icônes H, lot 3 : ajoute partager, image, copier (cwd = racine du dépôt H_BIBLE)."""
import re, os, glob, shutil, sys, json, hashlib
sys.path.insert(0, '/tmp')
from helper import rd, wr

SRC = os.environ['ICONES_SRC']  # dossier icones_h3 du builder
rep = []

# 0) empreintes des SVG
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

# 1) SVG
for f in sorted(glob.glob(SRC + '/svg/*.svg')):
    shutil.copy(f, 'assets/h_icons/' + os.path.basename(f))
rep.append('ajoute : ' + ', '.join(sorted(man)))

# 2) registre + correspondances Material dans lib/config/h_icons.dart
p = 'lib/config/h_icons.dart'
s, crlf = rd(p)
if "HIconSpec('share'" not in s:
    a = "    HIconSpec('more', 'Plus'),\n  ];"
    assert a in s, 'ancre du registre introuvable'
    s = s.replace(a, "    HIconSpec('more', 'Plus'),\n    HIconSpec('share', 'Partager'),\n    HIconSpec('image', 'Image'),\n    HIconSpec('copy', 'Copier'),\n  ];", 1)
    b = "    a(m.Icons.keyboard_arrow_down_rounded, 'more', 2);\n    return r;\n"
    assert b in s, 'ancre des correspondances introuvable'
    add = (
        "    // SHARE (partager)\n"
        "    a(m.Icons.share, 'share');\n"
        "    a(m.Icons.share_rounded, 'share');\n"
        "    a(m.Icons.share_outlined, 'share');\n"
        "    a(m.Icons.ios_share, 'share');\n"
        "    a(m.Icons.ios_share_rounded, 'share');\n"
        "    a(m.Icons.ios_share_outlined, 'share');\n"
        "    // IMAGE\n"
        "    a(m.Icons.image, 'image');\n"
        "    a(m.Icons.image_rounded, 'image');\n"
        "    a(m.Icons.image_outlined, 'image');\n"
        "    // COPY (copier)\n"
        "    a(m.Icons.content_copy, 'copy');\n"
        "    a(m.Icons.content_copy_rounded, 'copy');\n"
        "    a(m.Icons.content_copy_outlined, 'copy');\n"
    )
    s = s.replace(b, b.replace('    return r;\n', '') + add + '    return r;\n', 1)
    wr(p, s, crlf)
    rep.append('h_icons.dart : 3 icônes dans le registre + 12 correspondances Material')

open('/tmp/res/apply_report.txt', 'w', encoding='utf-8').write('\n'.join(rep) + '\n')
print('\n'.join(rep))
