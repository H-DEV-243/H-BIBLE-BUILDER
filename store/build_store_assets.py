#!/usr/bin/env python3
"""H-BIBLE : compose les visuels Google Play a partir des captures brutes.

Entrees  : store/captures/*.png (captures brutes du telephone, mode clair)
           store/screenshots.json (textes, ordre, options)
Sorties  : fastlane/metadata/android/<langue>/images/phoneScreenshots/01.png ... (1080x1920)
           fastlane/metadata/android/<langue>/images/featureGraphic.png (1024x500)
Police   : Bricolage Grotesque (npm @fontsource-variable/bricolage-grotesque, installee dans store/node_modules)
"""
import asyncio, json, shutil, sys
from pathlib import Path

import numpy as np
from PIL import Image
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent
CONF = json.loads((ROOT / 'screenshots.json').read_text(encoding='utf-8'))
LOCALE = CONF['locale']
NOM = CONF.get('nom_app', 'H-BIBLE')
OUT = ROOT.parent / 'fastlane' / 'metadata' / 'android' / LOCALE / 'images'
WORK = ROOT / '.work'
FONT_FILE = ROOT / 'node_modules/@fontsource-variable/bricolage-grotesque/files/bricolage-grotesque-latin-opsz-normal.woff2'
LOGO = ROOT / 'assets' / 'logo_crop.svg'
CAPTURES = ROOT / 'captures'

INDIGO, INK, MUTED = '#150DA0', '#0B0B33', '#4A557A'
FONT_CSS = ("@font-face{font-family:'BG';src:url('file://" + str(FONT_FILE) + "') format('woff2');"
            "font-weight:200 800;font-stretch:75% 100%;}")


def erreur(msg):
    print('ERREUR : ' + msg)
    sys.exit(1)


def nettoyer_capture(src, dst, mode):
    """Retire la barre d'etat (heure, notifications, batterie) de la capture brute."""
    im = Image.open(src).convert('RGB')
    k = im.width / 720.0
    haut = int(round(84 * k))
    if mode == 'uni':
        a = np.array(im)
        ref = a[int(round(102 * k)):int(round(106 * k)), :, :].reshape(-1, 3)
        a[0:int(round(101 * k)), :, :] = np.median(ref, axis=0).astype(np.uint8)
        im = Image.fromarray(a)
    else:
        ligne = im.crop((0, haut, im.width, haut + 1)).resize((im.width, haut))
        im.paste(ligne, (0, 0))
    im.save(dst)


def html_scene(img, titre, sous_titre, badges):
    chips = ''.join("<span class='chip'>%s</span>" % b for b in badges)
    return f"""<!doctype html><html><head><meta charset='utf-8'><style>{FONT_CSS}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:1080px;height:1920px;overflow:hidden;font-family:'BG',sans-serif;font-optical-sizing:auto;
background:linear-gradient(180deg,#F7FAFF 0%,#E6EFFF 62%,#D9E7FF 100%);position:relative;color:{INK}}}
.blob{{position:absolute;border-radius:50%}}
.b1{{width:760px;height:760px;right:-260px;top:-240px;background:radial-gradient(circle at 40% 40%,rgba(21,13,160,.13),rgba(21,13,160,0) 70%)}}
.b2{{width:900px;height:900px;left:-380px;bottom:-200px;background:radial-gradient(circle at 60% 40%,rgba(56,182,255,.22),rgba(56,182,255,0) 70%)}}
.brand{{position:absolute;left:92px;top:92px;display:flex;align-items:center;gap:24px}}
.brand span{{font-weight:800;font-size:38px;letter-spacing:.14em;color:{INDIGO}}}
h1{{position:absolute;left:92px;right:92px;top:226px;font-weight:800;font-size:92px;line-height:1.0;letter-spacing:-.02em;font-stretch:90%}}
h1 em{{font-style:normal;color:{INDIGO}}}
.sub{{position:absolute;left:92px;right:140px;top:470px;font-weight:500;font-size:40px;line-height:1.3;color:{MUTED}}}
.chips{{position:absolute;left:92px;top:600px;display:flex;gap:16px}}
.chip{{background:{INDIGO};color:#fff;font-weight:700;font-size:30px;padding:12px 28px;border-radius:999px;letter-spacing:.02em}}
.phone{{position:absolute;left:150px;top:{'700' if badges else '640'}px;width:780px;padding:18px 18px 0 18px;background:#0C0C1E;border-radius:104px 104px 0 0;
box-shadow:0 50px 120px rgba(21,13,160,.30),0 0 0 3px #26264A inset}}
.screen{{border-radius:88px 88px 0 0;overflow:hidden;background:#fff}}
.screen img{{display:block;width:744px;height:auto}}
.cam{{position:absolute;left:50%;top:40px;width:26px;height:26px;margin-left:-13px;border-radius:50%;background:#0C0C1E;box-shadow:0 0 0 3px rgba(255,255,255,.18)}}
</style></head><body>
<div class='blob b1'></div><div class='blob b2'></div>
<div class='brand'><img src='file://{LOGO}' style='height:70px;width:auto'><span>{NOM}</span></div>
<h1>{titre}</h1>
<div class='sub'>{sous_titre}</div>
<div class='chips'>{chips}</div>
<div class='phone'><div class='screen'><img src='file://{img}'></div><div class='cam'></div></div>
</body></html>"""


def html_presentation(titre, legende):
    return f"""<!doctype html><html><head><meta charset='utf-8'><style>{FONT_CSS}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:1024px;height:500px;overflow:hidden;font-family:'BG',sans-serif;font-optical-sizing:auto;
background:linear-gradient(120deg,#F7FAFF 0%,#E3EDFF 55%,#CADCFF 100%);position:relative;color:{INK}}}
.b1{{position:absolute;width:640px;height:640px;border-radius:50%;right:-120px;top:-80px;background:radial-gradient(circle,rgba(21,13,160,.14),rgba(21,13,160,0) 68%)}}
.eyebrow{{position:absolute;left:60px;top:70px;font-weight:800;font-size:30px;letter-spacing:.16em;color:{INDIGO}}}
.h{{position:absolute;left:60px;top:122px;width:440px;font-weight:800;font-size:54px;line-height:1.04;letter-spacing:-.015em;font-stretch:90%}}
.h em{{font-style:normal;color:{INDIGO}}}
.cap{{position:absolute;left:62px;top:410px;font-weight:700;font-size:19px;letter-spacing:.16em;color:{MUTED}}}
.logo{{position:absolute;right:46px;top:112px;filter:drop-shadow(0 18px 30px rgba(21,13,160,.22))}}
</style></head><body><div class='b1'></div>
<div class='eyebrow'>{NOM}</div>
<div class='h'>{titre}</div>
<div class='cap'>{legende}</div>
<div class='logo'><img src='file://{LOGO}' style='width:470px;height:auto;display:block'></div>
</body></html>"""


async def rendre(page, html_path, largeur, hauteur, sortie):
    await page.set_viewport_size({'width': largeur, 'height': hauteur})
    await page.goto('file://' + str(html_path))
    await page.evaluate('document.fonts.ready')
    await page.wait_for_timeout(400)
    await page.screenshot(path=str(sortie))


async def main():
    scenes = CONF['scenes']
    if not 2 <= len(scenes) <= 8:
        erreur('Google Play accepte de 2 a 8 captures par type d appareil (%d dans screenshots.json).' % len(scenes))
    manquants = [s['fichier'] for s in scenes if not (CAPTURES / s['fichier']).is_file()]
    if manquants:
        erreur('captures manquantes dans store/captures/ : ' + ', '.join(manquants))
    if not FONT_FILE.is_file():
        erreur('police introuvable (npm install --prefix store @fontsource-variable/bricolage-grotesque)')
    if not LOGO.is_file():
        erreur('logo introuvable : store/assets/logo_crop.svg')

    if WORK.exists():
        shutil.rmtree(WORK)
    WORK.mkdir(parents=True)
    dossier_scenes = OUT / 'phoneScreenshots'
    if dossier_scenes.exists():
        shutil.rmtree(dossier_scenes)
    dossier_scenes.mkdir(parents=True)

    async with async_playwright() as p:
        nav = await p.chromium.launch(args=['--allow-file-access-from-files'])
        page = await nav.new_page()
        for i, s in enumerate(scenes, 1):
            propre = WORK / ('capture_%02d.png' % i)
            nettoyer_capture(CAPTURES / s['fichier'], propre, s.get('barre_etat', 'ligne'))
            h = WORK / ('scene_%02d.html' % i)
            h.write_text(html_scene(propre, s['titre'], s.get('sous_titre', ''), s.get('badges', [])), encoding='utf-8')
            brut = WORK / ('scene_%02d.png' % i)
            await rendre(page, h, 1080, 1920, brut)
            Image.open(brut).convert('RGB').save(dossier_scenes / ('%02d.png' % i), optimize=True)
            print('scene %02d : %s' % (i, s['fichier']))
        pres = CONF['presentation']
        h = WORK / 'presentation.html'
        h.write_text(html_presentation(pres['titre'], pres['legende']), encoding='utf-8')
        brut = WORK / 'presentation.png'
        await rendre(page, h, 1024, 500, brut)
        Image.open(brut).convert('RGB').save(OUT / 'featureGraphic.png', optimize=True)
        await nav.close()

    for f in list(dossier_scenes.glob('*.png')) + [OUT / 'featureGraphic.png']:
        taille = f.stat().st_size
        if taille > 8 * 1024 * 1024:
            erreur('%s depasse 8 Mo' % f.name)
    shutil.rmtree(WORK)
    print('OK : %d captures + image de presentation dans %s' % (len(scenes), OUT))


asyncio.run(main())
