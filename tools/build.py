import json, re, html, os, io, shutil, urllib.request
from PIL import Image

ROOT = '/tmp/claude-0/s/900268322842/scratchpad/'
SITE = ROOT + 'site/'
OUT = ROOT + 'build/'
DOMAIN = 'https://www.land-access.com'
WA_NUM = '237693859935'
PHONE = '+237 693 85 99 35'
WA_DIRECT = 'https://wa.me/' + WA_NUM
CLUB_WA = 'https://chat.whatsapp.com/BOzUb3QVPUg8ugCw41cwzx'
SAFE_WA = 'https://wa.link/wju0xj'
FACEBOOK = 'https://www.facebook.com/nysybest'
esc = lambda s: html.escape(str(s), quote=True)
def wa(text): return WA_DIRECT + '?text=' + urllib.request.quote(text)
def fmt(n): return f'{n:,}'.replace(',', ' ')

ICONS = {
 'cal': '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
 'wa': '<path d="M21 12a9 9 0 0 1-13.5 7.8L3 21l1.3-4.4A9 9 0 1 1 21 12z"/><path d="M9 9.5c0 3 2.5 5.5 5.5 5.5l1-1.5-2-1-1 1c-1-.5-2-1.5-2.5-2.5l1-1-1-2L9 9.5z"/>',
 'arrow': '<path d="M5 12h14M13 6l6 6-6 6"/>',
 'shield': '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6l8-3z"/><path d="M8.5 12l2.5 2.5 4.5-5"/>',
 'doc': '<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4M9 12h6M9 16h6"/>',
 'pay': '<rect x="3" y="6" width="18" height="13" rx="2"/><path d="M3 10h18M7 15h4"/>',
 'pin': '<path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>',
 'user': '<circle cx="12" cy="8" r="4"/><path d="M4 21c1.5-4 4.5-6 8-6s6.5 2 8 6"/>',
 'map': '<path d="M3 6l6-2 6 2 6-2v14l-6 2-6-2-6 2z"/><path d="M9 4v14M15 6v14"/>',
 'users': '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c1-3.5 3.5-5.5 6.5-5.5s5.5 2 6.5 5.5"/><path d="M16 4.5a3.5 3.5 0 0 1 0 7M18 14.5c2 .7 3.2 2.5 3.8 5.5"/>',
 'book': '<path d="M4 4h6a3 3 0 0 1 3 3v13a2 2 0 0 0-2-2H4z"/><path d="M20 4h-6a3 3 0 0 0-3 3v13a2 2 0 0 1 2-2h7z"/>',
 'phone': '<path d="M5 3h4l2 5-2.5 1.5a11 11 0 0 0 6 6L16 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 5a2 2 0 0 1 2-2z"/>',
 'left': '<path d="M15 6l-6 6 6 6"/>', 'right': '<path d="M9 6l6 6-6 6"/>',
 'x': '<path d="M6 6l12 12M18 6L6 18"/>', 'menu': '<path d="M4 7h16M4 12h16M4 17h16"/>',
 'play': '<path d="M8 5l11 7-11 7z" fill="currentColor"/>',
 'road': '<path d="M8 3L4 21M16 3l4 18M12 4v3M12 11v3M12 18v2"/>',
 'fb': '<path d="M14 8h3V4h-3a4 4 0 0 0-4 4v3H7v4h3v6h4v-6h3l1-4h-4V8z"/>',
}
def ic(n, w=2): return f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[n]}</svg>'

# ---------- data ----------
S = json.load(open(SITE + 'S_catalogue.json'))
PRODUCTS = S['stores']['portfolioProductCollection']['data']['products']
DETAILS = json.load(open(SITE + 'details.json'))
MAN = json.load(open(ROOT + 'build_img_manifest.json'))

EXTRA = {
 'T39': dict(name='Akak', quartier='Akak (Soa)', place='Après Olembé · accès station Blessing', region='centre', sect='peri', price=11000, old=12000, promo=True, min=300, max=1000, surf='300 · 500 · 1 000 m²', road='≈ 2 km (10 min)', tr=True, use=['hab'], tags=['Titré et loti', 'Terrain plat', 'Paiement 3 ou 6 mois', 'Dossier technique offert']),
 'T30': dict(name='Bikok', quartier='Bikok (Nsimalen)', place='Périphérie de Nsimalen · près du Lycée technique', region='centre', sect='peri', price=3500, promo=True, min=250, max=2000, surf='À partir de 250 m²', road='150 m', tr=True, use=['inv', 'agri', 'hab'], tags=['Titré', 'Électricité', 'Paiement 3, 6 ou 12 mois']),
 'T34': dict(name='Okoa-Maria', quartier='Okoa-Maria (Mbankomo)', place='Mbankomo · à 1 km du péage', region='centre', sect='peri', price=3500, promo=True, min=1000, max=1000, surf='Lots de 1 000 m²', road='1 km', tr=False, use=['agri', 'inv'], tags=['Agricole', 'Élevage', 'Réserve foncière']),
 'T36': dict(name='Nyom – derrière l’IUSTY', quartier='Nyom (IUSTY)', place='Nyom · derrière l’IUSTY', region='centre', sect='yde', price=10000, promo=False, min=500, max=2000, surf="Jusqu'à 2 000 m²", road='600 m', tr=False, use=['hab', 'inv'], tags=['Titré', 'Loti']),
 'T37': dict(name='Nyom-Katanga', quartier='Nyom-Katanga', place='Entrée par la chefferie de Katanga', region='centre', sect='yde', price=10000, promo=False, min=500, max=5000, surf="Jusqu'à 5 000 m²", road='Accès chefferie', tr=False, use=['inv', 'hab'], tags=['Titré', 'Grande surface']),
 'T02': dict(name='Obak', quartier='Obak', place='Proche hôpital et voie de contournement', region='centre', sect='yde', price=6000, promo=False, min=300, max=2000, surf='300 à 2 000 m²', road='250 m', tr=True, use=['hab', 'inv'], tags=['Titre vérifié', 'Électricité', 'Paiement en tranches']),
 'T09': dict(name='Nkoabang – Terre Promise', quartier='Nkoabang (Terre Promise)', place='À 1,5 km de la Nationale N10', region='centre', sect='yde', price=17000, promo=False, min=500, max=500, surf='500 m²', road='1,5 km (N10)', tr=False, use=['hab'], tags=['Titre vérifié', 'Bornage récent', 'Zone habitée']),
 'T12': dict(name='Nkoabang – Nkolo III', quartier='Nkoabang (Nkolo III)', place='Entrée Fokou · Complexe scolaire Émergence', region='centre', sect='yde', price=23000, promo=False, min=780, max=780, surf='780 m²', road='Moins de 100 m', tr=False, use=['hab', 'inv'], tags=['TF individuel', 'Prix ferme', 'Locatif']),
 'T19': dict(name='Kribi – Rue de Framotel', quartier='Kribi (Framotel)', place='Kribi · en bordure de goudron', region='sud', sect='kribi', price=90000, promo=False, min=1075, max=1075, surf='1 075 m²', road='En bordure', tr=False, use=['inv'], tags=['Haut standing', 'Bord de route']),
 'T17': dict(name='Nlongkak – Tradex Régie', quartier='Nlongkak (centre-ville)', place='Centre-ville · 5 min de Bastos', region='centre', sect='yde', price=150000, promo=False, min=482, max=482, surf='482 m²', road='150 m', tr=False, use=['inv', 'hab'], tags=['Titré', 'Centre-ville', 'Premium']),
 'T35': dict(name='Kala', quartier='Kala (Ongot)', place='À 4 km du carrefour Ongot · 10 km de l’autoroute', region='centre', sect='peri', price=5000, promo=False, min=500, max=3000, surf='500 à 3 000 m²', road='4 km', tr=False, use=['agri', 'inv'], tags=['Agricole', 'Réserve foncière']),
 'T33': dict(name='Ozom', quartier='Ozom (Nkolbisson)', place='Par Nkolbisson · carrefour Famassi', region='centre', sect='yde', price=20000, promo=False, min=1000, max=1000, surf='1 000 m²', road='1,5 km', tr=False, use=['hab', 'inv'], tags=['Zone habitée', 'En développement']),
}
SECT = {'yde': 'Yaoundé ville', 'peri': 'Périphérie de Yaoundé', 'kribi': 'Kribi'}
REGION = {'centre': 'Centre', 'sud': 'Sud'}

def clean_desc(t):
    t = html.unescape(t)
    t = re.sub(r'\s*Cliquez sur\s*["“]?Aff?ich.*$', '', t, flags=re.S)
    return t.strip()

def paras(t): return ''.join(f'<p>{esc(p.strip())}</p>' for p in re.split(r'\n\s*\n|\n', t) if p.strip())

def fetch_img(url, name):
    """download an inline detail image, return local path"""
    m = re.search(r'/(\d+/[\w.-]+)\.(?:jpe?g|png|webp|gif)', url)
    if not m: return None
    key = m.group(1)
    dst = OUT + f'img/{name}.webp'
    if not os.path.exists(dst):
        u = f'https://custom-images.strikinglycdn.com/res/hrscywv4p/image/upload/c_limit,w_1400,f_jpg,q_auto/{key}'
        data = urllib.request.urlopen(u, timeout=40).read()
        im = Image.open(io.BytesIO(data)).convert('RGB')
        im.save(dst, 'WEBP', quality=78, method=6)
    im = Image.open(dst)
    return f'/img/{name}.webp', im.size

def sanitize(h, ref):
    h = re.sub(r'<p[^>]*font-size:\s*1[3-9]\d%[^>]*>(.*?)</p>', lambda m: '<h3 class="h">' + re.sub(r'</?(strong|b|u)>', '', m.group(1)) + '</h3>', h, flags=re.S)
    h = re.sub(r'<h[12][^>]*>(.*?)</h[12]>', r'<h3 class="h">\1</h3>', h, flags=re.S)
    k = [0]
    def img(m):
        src = re.search(r'src="([^"]+)"', m.group(0))
        if not src: return ''
        k[0] += 1
        r = fetch_img(html.unescape(src.group(1)), f'{ref.lower()}-d{k[0]}')
        if not r: return ''
        p, (w, hh) = r
        return f'<img src="{p}" alt="" loading="lazy" width="{w}" height="{hh}" style="border-radius:12px;margin:1em 0">'
    h = re.sub(r'<img[^>]*>', img, h)
    def a(m):
        href = re.search(r'href="([^"]+)"', m.group(0))
        return f'<a href="{href.group(1)}" target="_blank" rel="noopener">' if href else '<a>'
    h = re.sub(r'<a\b[^>]*>', a, h)
    h = re.sub(r'<(p|li|ul|ol|strong|b|em|i|u|h3|div|span|br|hr)\b(?![^>]*class="h")[^>]*?(/?)>', lambda m: f'<{m.group(1)}{m.group(2)}>', h)
    h = re.sub(r'</?(div|span|u)>', '', h)
    h = re.sub(r'<p>\s*(<br/?>)?\s*</p>', '', h)
    h = re.sub(r'(<br>\s*){2,}', '<br>', h)
    return h

LOTS = []
for p in PRODUCTS:
    m = re.search(r'\[(T\d+)\]', p['name']); ref = m.group(1) if m else 'T34'
    e = dict(EXTRA[ref]); slug = p['slugPath'].split('/')[-1]
    title = re.sub(r'\s*\[T\d+\]\s*$', '', html.unescape(p['name'])).strip()
    if ref == 'T34': title = 'Parcelles de 1000 m² à OKOA-MARIA, à 1 km du péage de Mbankomo'
    pics = sorted([k for k in MAN if re.fullmatch(ref.lower() + r'-\d+', k)], key=lambda x: int(x.split('-')[1]))
    pics = [x for x in pics if x not in ('t30-2', 't34-2')]
    det = DETAILS.get('portfolio_items_' + {'akak': 'akak', 'bikok': 'bikok', 'obak2': 'obak2', 'nkoabang1': 'nkoabang1', 'nkoabang4': 'nkoabang4'}.get(slug, '___'), {'blocks': [], 'links': []})
    wlink = next((l[1] for l in det.get('links', []) if 'wa.link' in (l[1] or '')), None)
    cats = p['categories']
    e.update(ref=ref, slug=slug, title=title, desc=clean_desc(p['description']), pics=pics,
             url=f'/portfolio/items/{slug}/', hot=any('Opportunit' in c for c in cats),
             wa=wlink or wa(f'Bonjour LandAccess, je suis intéressé(e) par le terrain {e["name"]} [{ref}]. Pouvez-vous m’envoyer plus d’informations ?'),
             detail=''.join(b['html'] for b in det['blocks'] if b['type'] == 'html'))
    LOTS.append(e)
BY = {l['ref']: l for l in LOTS}

import hashlib
VER = hashlib.md5(open(ROOT + 'src/site.css', 'rb').read() + open(ROOT + 'src/site.js', 'rb').read()).hexdigest()[:8]
# ---------- layout ----------
NAV = [('Accueil', '/'), ('Club', '/club/'), ('SAFE', '/safe/'), ('À propos', '/a-propos/')]

def booking_dialog():
    opts = ''.join(f'<option value="{l["ref"]}">{esc(l["name"])} · {l["ref"]} · {fmt(l["price"])} F/m²</option>' for l in LOTS)
    return f'''<dialog id="booking" aria-labelledby="bk-title">
<div class="dlg">
<div class="dlg-head"><div><h2 id="bk-title">Réserver une visite</h2><p>Un conseiller LandAccess vous accompagne sur le terrain.</p></div>
<button type="button" class="x" data-close aria-label="Fermer">{ic('x', 2.5)}</button></div>
<form id="bk-form" class="dlg" style="padding:0" novalidate>
<div class="field"><label for="bk-lot">Terrain à visiter</label><select id="bk-lot"><option value="">Je ne sais pas encore, conseillez-moi</option>{opts}</select></div>
<div class="two"><div class="field"><label for="bk-name">Nom complet</label><input id="bk-name" autocomplete="name" required></div>
<div class="field"><label for="bk-phone">Téléphone / WhatsApp</label><input id="bk-phone" type="tel" autocomplete="tel" placeholder="6XX XX XX XX" required></div></div>
<div class="field"><label for="bk-date">Date souhaitée</label><input id="bk-date" type="date"></div>
<div class="field"><span style="font:600 14px var(--body);color:var(--muted)">Créneau</span><div class="slots"><button type="button" class="chip" aria-pressed="true">Matin (9h–12h)</button><button type="button" class="chip" aria-pressed="false">Midi (12h–14h)</button><button type="button" class="chip" aria-pressed="false">Après-midi (14h–17h)</button></div></div>
<div class="field"><label for="bk-msg">Message (facultatif)</label><textarea id="bk-msg" rows="2" placeholder="Budget, surface recherchée, questions…"></textarea></div>
<p id="bk-err" class="err" role="alert" hidden></p>
<button class="btn btn-primary btn-lg btn-block" type="submit">{ic('cal')}Confirmer ma demande de visite</button>
<p class="small">Votre demande est transmise sur WhatsApp au {PHONE}.</p>
</form>
<div id="bk-done" hidden class="dlg" style="padding:0">
<div class="note"><strong>Dernière étape :</strong> envoyez le message pré-rempli sur WhatsApp. Un conseiller vous confirme l’heure et le point de rendez-vous.<div id="bk-summary" style="white-space:pre-line;margin-top:10px;color:var(--ink)"></div></div>
<a id="bk-send" class="btn btn-primary btn-lg btn-block" href="{WA_DIRECT}" target="_blank" rel="noopener">{ic('wa')}Envoyer sur WhatsApp</a>
<button type="button" class="btn btn-ghost btn-block" data-close>Retour au site</button>
</div></div></dialog>'''

def layout(path, title, desc, body, current=None, lots_json=False, og='/img/og.jpg', jsonld=None):
    navh = ''.join(f'<a href="{u}"{" aria-current=page" if current == n else ""}>{n}</a>' for n, u in NAV)
    full_title = title if 'LandAccess' in title else f'{title} | LandAccess'
    ld = json.dumps(jsonld or {
        '@context': 'https://schema.org', '@type': 'RealEstateAgent', 'name': 'LANDACCESS SARL', 'url': DOMAIN,
        'telephone': '+237693859935', 'image': DOMAIN + '/img/og.jpg', 'logo': DOMAIN + '/img/logo.webp',
        'address': {'@type': 'PostalAddress', 'streetAddress': 'Immeuble BrainBooster, en face de Select Etoa-Meki', 'addressLocality': 'Yaoundé', 'addressCountry': 'CM'},
        'areaServed': ['Yaoundé', 'Douala', 'Kribi'], 'sameAs': [FACEBOOK]}, ensure_ascii=False)
    data = f'<script>window.LOTS={json.dumps([{k: l[k] for k in ("ref","name","quartier","place","region","sect","price","old","promo","hot","min","max","surf","road","tr","use","tags","url","wa") if k in l} | {"img": f"/img/{l["pics"][0]}-sm.webp"} for l in LOTS], ensure_ascii=False)};</script>'
    return f'''<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full_title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{DOMAIN}{path}">
<meta property="og:type" content="website"><meta property="og:site_name" content="LandAccess">
<meta property="og:title" content="{esc(full_title)}"><meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{DOMAIN}{og}"><meta property="og:url" content="{DOMAIN}{path}"><meta property="og:locale" content="fr_FR">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#1d2023">
<link rel="icon" href="/img/icon-32.png" sizes="32x32"><link rel="apple-touch-icon" href="/img/icon-180.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=League+Spartan:wght@600;700&family=Montserrat:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/site.css?v={VER}">
<script type="application/ld+json">{ld}</script>
</head>
<body>
<a class="skip" href="#main">Aller au contenu</a>
<header class="top"><div class="wrap">
<a class="brand" href="/" aria-label="LandAccess, accueil"><img src="/img/logo.webp" alt="LandAccess SARL" width="94" height="80"></a>
<button class="burger" type="button" aria-expanded="false" aria-controls="nav" aria-label="Menu">{ic('menu')}</button>
<nav class="nav" id="nav" aria-label="Navigation principale">{navh}<a class="fb" href="{FACEBOOK}" target="_blank" rel="noopener" aria-label="LandAccess sur Facebook"><svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M13.5 21v-7.5h2.6l.4-3h-3V8.6c0-.9.3-1.5 1.5-1.5h1.6V4.4c-.3 0-1.2-.1-2.3-.1-2.3 0-3.9 1.4-3.9 4v2.2H7.8v3h2.6V21h3.1z"/></svg><span class="fb-l">Facebook</span></a>
<button type="button" class="btn btn-primary" data-book="">{ic('cal')}Réserver une visite</button></nav>
</div></header>
<main id="main">
{body}
</main>
<footer class="foot"><div class="wrap">
<div class="foot-grid">
<div><a class="logo" href="/"><img src="/img/logo.webp" alt="LandAccess SARL" width="117" height="100" loading="lazy"></a>
<p style="margin-top:14px">Accompagner des particuliers et des investisseurs dans leurs projets d’acquisition de terrains au Cameroun.</p></div>
<div><h4>À propos de nous</h4><a href="/a-propos/">Qui sommes-nous</a><a href="/a-propos/#mission">Notre mission</a><a href="/club/">Club privé LandAccess</a></div>
<div><h4>Ressources</h4><a href="/guide/">Guide gratuit</a><a href="/blog/">Conseils & articles</a><a href="/safe/">Programme S.A.F.E.</a></div>
<div><h4>Terrains</h4><a href="/#catalogue">Tout le catalogue</a><a href="/?sect=yde">Yaoundé ville</a><a href="/?sect=peri">Périphérie de Yaoundé</a><a href="/?region=sud">Kribi</a></div>
<div><h4>Contactez-nous</h4><a href="tel:+237693859935">{PHONE}</a><a href="{WA_DIRECT}" target="_blank" rel="noopener">WhatsApp</a><a href="{FACEBOOK}" target="_blank" rel="noopener">Facebook</a><span style="display:block;padding:4px 0">Immeuble BrainBooster, en face de Select Etoa-Meki, Yaoundé</span></div>
</div>
<div class="foot-bottom"><span>© 2026 LANDACCESS SARL. Tous droits réservés.</span><span>Yaoundé · Douala · Kribi</span></div>
</div></footer>
<a class="wa-float" href="{WA_DIRECT}" target="_blank" rel="noopener" aria-label="Nous écrire sur WhatsApp">{ic('wa')}</a>
<div class="cookie" role="region" aria-label="Cookies"><p>Nous utilisons des cookies pour assurer une navigation fluide.</p><button type="button" class="btn btn-dark">Accepter</button></div>
<div class="lb" id="lb" role="dialog" aria-label="Photo agrandie"><button type="button" class="x" aria-label="Fermer">{ic('x', 2.5)}</button><button type="button" class="g-nav g-prev" aria-label="Photo précédente">{ic('left')}</button><img src="data:," alt=""><button type="button" class="g-nav g-next" aria-label="Photo suivante">{ic('right')}</button></div>
{booking_dialog()}
{data}
<script src="/assets/site.js?v={VER}" defer></script>
</body>
</html>'''

def write(path, content):
    p = OUT + path.strip('/') + ('/index.html' if not path.endswith('.html') else '')
    if path == '/': p = OUT + 'index.html'
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w').write(content)

def img(name, alt, cls='', w=None, h=None, lazy=True, sm=False):
    n = f'{name}-sm' if sm else name
    size = MAN.get(name, [[1600, 1000]])[0]
    if sm:
        r = min(720 / size[0], 720 / size[1], 1); size = [round(size[0] * r), round(size[1] * r)]
    return f'<img src="/img/{n}.webp" alt="{esc(alt)}" width="{w or size[0]}" height="{h or size[1]}"{" loading=lazy" if lazy else ""}{f" class={cls}" if cls else ""}>'

def lot_card(l):
    badge = '<span class="tag tag-hot">Promotion</span>' if l['promo'] else ('<span class="tag tag-hot">Opportunité du moment</span>' if l['hot'] else '')
    return f'''<article class="card lot"><div class="lot-media">{img(l["pics"][0], "Terrain à " + l["name"], sm=True)}<span class="tag tag-ref">{l["ref"]}</span>{badge}<span class="tag tag-area">{SECT[l["sect"]]}</span></div>
<div class="card-body"><h3><a href="{l["url"]}">{esc(l["name"])}</a></h3><div class="place">{esc(l["place"])}</div>
<div class="price"><strong>{fmt(l["price"])}</strong><span>FCFA/m²</span>{f"<s>{fmt(l['old'])}</s>" if l.get('old') else ''}</div>
<div class="facts"><div class="fact"><small>Surface</small><b>{esc(l["surf"])}</b></div><div class="fact"><small>Goudron</small><b>{esc(l["road"])}</b></div></div>
<div class="pills">{''.join(f'<span class="pill">{esc(t)}</span>' for t in l["tags"])}</div>
<div class="lot-actions"><button type="button" class="btn btn-primary" data-book="{l["ref"]}">{ic('cal')}Réserver une visite</button><a class="btn btn-ghost btn-icon" href="{l["wa"]}" target="_blank" rel="noopener" aria-label="Écrire sur WhatsApp à propos de {esc(l["name"])}">{ic('wa')}</a></div></div></article>'''

def band(title, text, primary=None, secondary=None):
    primary = primary or f'<button type="button" class="btn btn-khaki btn-lg" data-book="">{ic("cal")}Réserver une visite</button>'
    secondary = secondary or f'<a class="btn btn-ghost btn-lg" href="{WA_DIRECT}" target="_blank" rel="noopener">{ic("wa")}Écrire sur WhatsApp</a>'
    return f'<section class="sec"><div class="wrap"><div class="band dark"><div style="flex:1 1 380px"><h2>{title}</h2><p>{text}</p></div><div class="btns">{primary}{secondary}</div></div></div></section>'

# ---------- pages ----------
def home():
    n_promo = sum(1 for l in LOTS if l['promo'])
    services = [
        ('Visites de terrain accompagnées', 'Choisissez un terrain et une date : un conseiller vous accompagne sur le site avant toute décision.', None, 'Réserver une visite', 't39-5'),
        ('Programme S.A.F.E.', 'Sécurisation de l’Achat Foncier Encadré : on t’accompagne de A à Z pour vérifier et sécuriser ton terrain.', '/safe/', 'Découvrir SAFE', 't19-3'),
        ('Club privé LandAccess', 'Les nouveaux terrains, les visites et les promotions avant tout le monde, gratuitement sur WhatsApp.', '/club/', 'Rejoindre le Club', 'terrain-de-yassem-1'),
    ]
    sv = ''.join(f'<article class="card">{img(i, t, sm=True, cls="cover")}<div class="card-body"><h3>{t}</h3><p>{d}</p>' + (f'<a class="btn btn-ghost" href="{u}" style="margin-top:auto;align-self:flex-start">{b}</a>' if u else f'<button type="button" class="btn btn-ghost" data-book="" style="margin-top:auto;align-self:flex-start">{b}</button>') + '</div></article>' for t, d, u, b, i in services)
    body = f'''<section class="cat-head">{img("t39-1", "Route en latérite menant à un terrain LandAccess", lazy=False, cls="bg")}<div class="wrap" style="display:flex;flex-wrap:wrap;gap:20px 48px;align-items:end;justify-content:space-between">
<div style="flex:1 1 560px"><span class="eyebrow">LANDACCESS SARL · Terrains titrés au Cameroun</span><h1>Trouvez votre terrain idéal à Yaoundé et ses environs</h1><p>Explorez le catalogue de terrains à vendre dès aujourd’hui ! Choisissez d’abord la région, puis affinez par quartier, budget et surface.</p></div>
<div class="stats"><div><b>{len(LOTS)}</b><span>terrains disponibles</span></div><div><b>{n_promo}</b><span>en promotion</span></div><div><b>{fmt(min(l["price"] for l in LOTS))}</b><span>FCFA/m², prix le plus bas</span></div></div>
</div></section>
<div class="wrap" id="catalogue">
<div class="filters" role="search" aria-label="Filtrer les terrains"><div class="fbar">
{''.join(f'<div class="dd"><button type="button" class="ddb" aria-expanded="false" aria-controls="p-{k}" id="b-{k}"><span class="ddl">{lab}</span><span class="ddv" id="v-{k}">{dv}</span><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg></button><div class="ddp" id="p-{k}" hidden role="group" aria-labelledby="b-{k}"><div class="ddo" id="f-{k}">{extra}</div></div></div>' for k, lab, dv, extra in [("region", "Région", "Toutes", ""), ("sect", "Secteur", "Tous", ""), ("quartier", "Quartier", "Tous", ""), ("budget", "Budget", "Tous", ""), ("surface", "Surface", "Toutes", ""), ("use", "Projet", "Tous", ""), ("toggles", "Options", "Aucune", '<button type="button" class="chip tog" data-t="hot" aria-pressed="false">Opportunités du moment</button><button type="button" class="chip tog" data-t="promo" aria-pressed="false">Promotions</button><button type="button" class="chip tog" data-t="tr" aria-pressed="false">Paiement en tranches</button>')])}
<div class="fsearch"><label for="f-q" class="sr">Rechercher</label><input id="f-q" type="search" placeholder="Rechercher : Obak, T12…"></div>
<div class="fsort"><label for="f-sort" class="sr">Trier</label><select id="f-sort"><option value="reco">Tri : recommandés</option><option value="asc">Prix au m² croissant</option><option value="desc">Prix au m² décroissant</option></select></div>
</div><div class="mob-tools"><input id="f-q2" type="search" placeholder="Rechercher…" aria-label="Rechercher"><select id="f-sort2" aria-label="Trier"><option value="reco">Recommandés</option><option value="asc">Prix croissant</option><option value="desc">Prix décroissant</option></select></div></div>
<div class="results-bar"><h2 id="count" aria-live="polite">{len(LOTS)} terrains disponibles</h2><span class="sum" id="summary">Toutes les régions</span><button type="button" class="linkbtn" id="reset" hidden>Effacer les filtres</button></div>
<div class="empty" id="empty" hidden><h3>Aucun terrain ne correspond à ces critères</h3><p>Élargissez le budget ou la surface, ou dites-nous ce que vous cherchez sur WhatsApp.</p><div class="btns" style="justify-content:center"><button type="button" class="btn btn-dark" id="reset2">Voir tous les terrains</button><a class="btn btn-primary" href="{wa("Bonjour LandAccess, je cherche un terrain. Voici mes critères : ")}" target="_blank" rel="noopener">{ic("wa")}Décrire ma recherche</a></div></div>
<div class="grid g3" id="results">{''.join(lot_card(l) for l in LOTS)}</div>
</div>
<section class="sec sand" style="margin-top:64px"><div class="wrap"><div class="center" style="margin-bottom:34px"><span class="eyebrow">Nos services</span><h2>Acheter votre terrain en toute sécurité</h2></div>
<div class="grid g3">{sv}</div></div></section>
<section class="sec"><div class="wrap split">
<div>{img("t19-3", "Géomètre LandAccess avec son matériel de bornage sur un terrain")}</div>
<div><span class="eyebrow">Pourquoi LandAccess ?</span><h2>Votre rêve de posséder un terrain commence ici</h2>
<p class="lead">LANDACCESS SARL est spécialisée dans l’aménagement, la sécurisation et la vente de terrains à Yaoundé, Douala et Kribi.</p>
<ul class="checks"><li>Une équipe dirigée par Sylvain NYETAM, géomètre agréé, plus de 13 ans d’expérience dans le foncier.</li><li>Des terrains vérifiés, avec titre foncier et dossier technique.</li><li>Des visites de terrain accompagnées avant toute décision.</li><li>Un paiement au comptant ou en tranches selon les sites.</li></ul>
<a class="btn btn-dark" href="/a-propos/">En savoir plus sur nous</a></div></div></section>
<section class="sec sand"><div class="wrap"><div style="margin-bottom:26px"><span class="eyebrow">Conseils</span><h2 style="margin:0">Bien acheter son terrain</h2></div>
<div class="grid g3">{''.join(f'<article class="card"><div class="card-body"><span class="icon-badge">{ic("book")}</span><h3>{esc(b["title"])}</h3><p>{esc(b["intro"][:150])}…</p><a href="/blog/{b["slug"]}/" style="font-weight:700;margin-top:auto">Lire l’article</a></div></article>' for b in BLOG)}</div></div></section>
{band("Envie de voir un terrain de vos propres yeux ?", "Réservez une visite accompagnée : choisissez le terrain, la date et le créneau. Un conseiller vous confirme le rendez-vous sur WhatsApp.")}'''
    write('/', layout('/', 'LandAccess – Terrains titrés à vendre à Yaoundé, Douala et Kribi', 'Catalogue de terrains titrés à vendre à Yaoundé, en périphérie et à Kribi : filtrez par région, quartier, budget au m² et surface, puis réservez une visite.', body, 'Accueil'))

def detail(l):
    pics = [f'/img/{p}.webp' for p in l['pics']]
    thumbs = ''.join(f'<button type="button" aria-current="{"true" if k == 0 else "false"}" aria-label="Photo {k+1}"><img src="/img/{p}-sm.webp" alt="" loading="lazy" width="92" height="70"></button>' for k, p in enumerate(l['pics']))
    nav = f'<button type="button" class="g-nav g-prev" aria-label="Photo précédente">{ic("left")}</button><button type="button" class="g-nav g-next" aria-label="Photo suivante">{ic("right")}</button><span class="g-count">1 / {len(pics)}</span>' if len(pics) > 1 else ''
    w, h = MAN[l['pics'][0]][0]
    more = sanitize(l['detail'], l['ref']) if l['detail'] else ''
    similar = [x for x in LOTS if x['ref'] != l['ref'] and x['sect'] == l['sect']][:3] or [x for x in LOTS if x['ref'] != l['ref']][:3]
    body = f'''<div class="wrap"><nav class="crumbs" aria-label="Fil d’Ariane"><a href="/">Accueil</a> › <a href="/#catalogue">Catalogue</a> › {esc(l["name"])}</nav>
<div class="detail">
<div>
<div class="gallery" tabindex="0" aria-label="Photos du terrain" data-imgs='{json.dumps(pics)}'>
<div class="g-main"><img src="{pics[0]}" alt="Terrain à {esc(l["name"])}" width="{w}" height="{h}" style="cursor:zoom-in">{nav}</div>
{f'<div class="thumbs">{thumbs}</div>' if len(pics) > 1 else ''}
</div>
<section style="margin-top:30px" class="prose"><h2 style="font-size:28px">Présentation</h2>{paras(l["desc"])}</section>
{f'<section class="prose" style="margin-top:10px"><h2 style="font-size:28px">Plus de détails</h2>{more}</section>' if more else ''}
</div>
<aside class="aside">
<div class="box">
<div class="pills" style="margin-bottom:10px"><span class="pill" style="background:var(--ink);color:#fff">{l["ref"]}</span>{'<span class="pill">Promotion</span>' if l["promo"] else ''}{'<span class="pill">Opportunité du moment</span>' if l["hot"] else ''}</div>
<h1>{esc(l["title"])}</h1>
<div class="price"><strong>{fmt(l["price"])}</strong><span>FCFA/m²</span>{f"<s>{fmt(l['old'])}</s>" if l.get('old') else ''}</div>
<dl class="kv"><div><dt>Région</dt><dd>{REGION[l["region"]]} · {SECT[l["sect"]]}</dd></div><div><dt>Localisation</dt><dd>{esc(l["place"])}</dd></div><div><dt>Surface</dt><dd>{esc(l["surf"])}</dd></div><div><dt>Distance du goudron</dt><dd>{esc(l["road"])}</dd></div><div><dt>Paiement en tranches</dt><dd>{"Oui" if l["tr"] else "Sur demande"}</dd></div></dl>
<div class="pills" style="margin-bottom:16px">{''.join(f'<span class="pill">{esc(t)}</span>' for t in l["tags"])}</div>
<div style="display:grid;gap:10px"><button type="button" class="btn btn-primary btn-lg btn-block" data-book="{l["ref"]}">{ic("cal")}Réserver une visite</button>
<a class="btn btn-ghost btn-block" href="{l["wa"]}" target="_blank" rel="noopener">{ic("wa")}Je suis intéressé(e)</a></div>
</div>
<div class="box" style="display:flex;gap:12px;align-items:center"><span class="icon-badge" style="flex:none">{ic("phone")}</span><div style="font-size:14px">Une question ? Appelez ou écrivez au<br><a href="tel:+237693859935" style="font-weight:700;font-size:16px">{PHONE}</a></div></div>
</aside></div></div>
<section class="sec sand" style="margin-top:56px"><div class="wrap"><h2>Terrains similaires</h2><div class="grid g3">{''.join(lot_card(x) for x in similar)}</div></div></section>'''
    ld = {'@context': 'https://schema.org', '@type': 'Product', 'name': l['title'], 'description': l['desc'][:300], 'image': [DOMAIN + p for p in pics[:3]], 'sku': l['ref'],
          'offers': {'@type': 'Offer', 'priceCurrency': 'XAF', 'price': l['price'], 'unitText': 'm²', 'availability': 'https://schema.org/InStock', 'seller': {'@type': 'Organization', 'name': 'LANDACCESS SARL'}}}
    write(l['url'], layout(l['url'], f'{l["title"]} [{l["ref"]}]', l['desc'][:155], body, 'Accueil', og=f'/img/{l["pics"][0]}.webp', jsonld=ld))

def landing(slug, name, yt, wa_link, sections, tiers, photos, feat=None):
    tier_h = ''.join(f'<div class="tier{" feat" if k == feat else ""}"><span class="num">Offre {k+1}</span><span class="amt">{a}</span><span class="nm">{nm}</span><small>{sub}</small></div>' for k, (a, nm, sub) in enumerate(tiers))
    ph = ''.join(f'<button type="button" data-full="/img/{p}.webp" aria-label="Agrandir la photo {k+1}"><img src="/img/{p}-sm.webp" alt="Photo du site de {name}" loading="lazy" width="360" height="360"></button>' for k, p in enumerate(photos))
    secs = ''.join(f'<div class="card"><div class="card-body"><span class="icon-badge">{ic(i)}</span><h3>{t}</h3>{c}</div></div>' for t, i, c in sections)
    body = f'''<section class="hero short">{img(photos[0], "Site de " + name, lazy=False)}<div class="wrap">
<span class="eyebrow">Terrain disponible</span><h1>Terrain disponible à {name}</h1>
<p>Visionnez la vidéo ci-dessous pour découvrir un aperçu du site.</p>
<div class="btns"><a class="btn btn-khaki btn-lg" href="{wa_link}" target="_blank" rel="noopener">{ic("wa")}Contacter sur WhatsApp</a><button type="button" class="btn btn-ghost btn-lg" data-book="">{ic("cal")}Réserver une visite</button></div></div></section>
<section class="sec"><div class="narrow"><div class="video"><button type="button" data-yt="{yt}" aria-label="Lire la vidéo de présentation de {name}"><img src="https://i.ytimg.com/vi/{yt}/hqdefault.jpg" alt="" loading="lazy" width="480" height="360"><span>{ic("play")}</span></button></div></div></section>
<section class="sec sand" style="padding-top:56px"><div class="wrap"><div class="grid g3">{secs}</div></div></section>
<section class="sec"><div class="wrap"><div class="center" style="margin-bottom:30px"><span class="eyebrow">Tarifs</span><h2>Tarifs des parcelles de terrain</h2></div><div class="tiers">{tier_h}</div>
<div class="btns" style="justify-content:center;margin-top:30px"><a class="btn btn-primary btn-lg" href="{wa_link}" target="_blank" rel="noopener">{ic("wa")}Contacter sur WhatsApp</a><button type="button" class="btn btn-ghost btn-lg" data-book="">{ic("cal")}Réserver une visite</button></div></div></section>
<section class="sec sand"><div class="wrap"><div style="margin-bottom:24px"><span class="eyebrow">Les photos</span><h2 style="margin:0">Quelques photos prises sur le site</h2></div><div class="photos">{ph}</div></div></section>
{band(f"Venez visiter le site de {name}", "Choisissez votre date : un conseiller LandAccess vous accompagne sur place.")}'''
    return body

def obak():
    sections = [
        ('Localisation', 'pin', '<ul class="checks"><li>OBAK, à 100 m du goudron</li><li>Superficie minimale : à partir de 300 m²</li><li>Situation foncière : titre foncier disponible, lotissement effectué</li><li>Viabilisé : électricité sur le site</li></ul>'),
        ('Situation juridique', 'doc', '<p>Le titre foncier et le plan de lotissement validé sont disponibles. Le site est desservi par une route principale de 8 mètres et des voies secondaires de 7 mètres. Chaque acquéreur obtient son dossier technique complet dans un délai de 21 jours.</p>'),
        ('Atouts', 'map', '<p>Quartier en pleine mutation, proche du projet routier aménagé récemment jusqu’à Nkolbisson. Carrefour stratégique menant à Nyom, avec possibilité de ressortir par le marché Messassi. Terrain plat, idéal pour une école, un hôpital, une habitation ou un commerce à moyen terme.</p>'),
    ]
    tiers = [('1 800 000 FCFA', 'Kimi', 'Lot pour construction · 300 m²'), ('2 300 000 FCFA', 'Standard', 'Pour les petits investisseurs · 400 m²'), ('2 800 000 FCFA', 'Bronze', 'Pour les investisseurs moyens · 500 m²'), ('5 500 000 FCFA', 'Premium', 'Pour les grands investisseurs · 1 000 m²'), ('10 500 000 FCFA', 'Krystal', 'Pour les gigas investisseurs · 2 000 m²')]
    photos = [f'terrain-obak-{i}' for i in range(1, 9)]
    write('/terrain-obak/', layout('/terrain-obak/', 'Terrain à OBAK', 'Terrain titré et loti à OBAK (Yaoundé), à 100 m du goudron, électricité sur le site. Lots de 300 à 2 000 m² à partir de 1 800 000 FCFA.', landing('terrain-obak', 'OBAK', 'ZyG6CrDHTkM', WA_DIRECT, sections, tiers, photos, feat=2)))

def yassem():
    sections = [
        ('Localisation', 'pin', '<p>Le site de YASSEM couvre une superficie de 324 hectares, stratégiquement situé entre Douala et les principaux axes logistiques à venir. YASSEM est situé directement en face de Lendi (Gombè), de l’autre côté du Wouri, à seulement 45 minutes de Bonabéri (8 km du carrefour Dibombari). Il est également proche du futur troisième pont qui reliera Akwa Nord à YASSEM, facilitant l’accès à Limbé, à l’Ouest et au Sud-Ouest.</p>'),
        ('Situation juridique', 'doc', '<p>Toutes les formalités administratives relatives au domaine ont été régularisées. Les titres fonciers ainsi que les plans de lotissement (en phase de validation) sont accessibles. L’implantation des parcelles et l’aménagement du site se poursuivent, avec des voies d’accès principales de 15 mètres. Chaque acquéreur peut obtenir, dans un délai raisonnable, son dossier technique complet.</p>'),
        ('Atouts', 'map', '<ul class="checks"><li>Ligne électrique triphasée à proximité immédiate du site.</li><li>Diversité de reliefs (zones sèches et humides, planes ou inclinées), idéale pour des projets agricoles, industriels ou résidentiels.</li><li>Paiement échelonné (moratoire) possible et accompagnement personnalisé du dossier technique jusqu’au titre foncier.</li></ul>'),
    ]
    tiers = [('3 000 FCFA/m²', 'Standard', 'Pour les petits investisseurs · 500 à 4 999 m²'), ('2 500 FCFA/m²', 'Bronze', 'Pour les investisseurs moyens · 5 000 à 9 999 m²'), ('2 250 FCFA/m²', 'Premium', 'Pour les grands investisseurs · 1 à 4,9 hectares'), ('2 000 FCFA/m²', 'Krystal', 'Pour les gigas investisseurs · plus de 5 hectares')]
    photos = [f'terrain-de-yassem-{i}' for i in range(1, 6)]
    write('/terrain-de-yassem/', layout('/terrain-de-yassem/', 'Terrain de YASSEM', 'Site de 324 hectares à YASSEM, en face de Lendi, à 45 minutes de Bonabéri (Douala). Parcelles à partir de 2 000 FCFA/m² avec paiement échelonné.', landing('terrain-de-yassem', 'YASSEM', 'LkHQ0XDfeJ4', 'https://wa.link/0v2kkb', sections, tiers, photos, feat=0)))

def safe():
    bonus = [('safe-3', 'Séminaires', 'Participation gratuite à 1 séminaire / formation par an'),
             ('safe-4', 'Guide PDF', 'Investissement immobilier – La méthode pour gagner 7 millions de FCFA par an, grâce aux terrains, avec un capital de 2 millions'),
             ('safe-5', 'Formation vidéo', 'Démarchage immobilier : la méthode simple pour faire 500 000 FCFA par mois'),
             ('safe-6', 'Guide PDF', 'Guide pour apprendre à acquérir un terrain en toute sécurité'),
             ('safe-7', 'Guide PDF', 'Acheter un terrain en moins de 14 jours sans se faire arnaquer'),
             ('safe-8', 'Guide PDF', '13 façons d’investir dans l’immobilier au Cameroun')]
    faq = [('Est-ce que vous travaillez partout ?', '<p>Principalement à :</p><ul><li>Yaoundé</li><li>Douala</li><li>Et parfois Kribi</li></ul><p>Mais selon les opportunités, on peut aussi étudier d’autres zones.</p>'),
           ('Est-ce que vous garantissez que je ne serai jamais arnaqué ?', '<p>Aucun acteur sérieux ne peut garantir 0 % de risque.</p><p>Par contre, nous réduisons au maximum les risques grâce à :</p><ul><li>des vérifications approfondies</li><li>une expérience terrain</li><li>un processus structuré</li></ul>'),
           ('Est-ce que vous m’accompagnez jusqu’au titre foncier ?', '<p>Oui. L’objectif n’est pas juste d’acheter un terrain… mais de sécuriser ton acquisition jusqu’au bout.</p>'),
           ('Comment démarrer ?', '<p>C’est simple :</p><ul><li>Clique sur le bouton « Je rejoins le Programme S.A.F.E. maintenant »</li><li>Écris-nous sur WhatsApp</li><li>Et on regarde ensemble si ton projet est éligible à l’accompagnement</li></ul>')]
    cta = f'<a class="btn btn-primary btn-lg" href="{SAFE_WA}" target="_blank" rel="noopener">{ic("wa")}Je veux être accompagné</a>'
    body = f'''<section class="hero">{img("t19-3", "Géomètre LandAccess vérifiant un terrain", lazy=False)}<div class="wrap">
<span class="eyebrow">Programme S.A.F.E.</span><h1>Acheter un terrain au Cameroun sans se faire arnaquer</h1>
<p>Le programme SAFE t’accompagne de A à Z pour vérifier et sécuriser un terrain en toute tranquillité.</p>
<div class="btns">{cta.replace("btn-primary", "btn-khaki")}<a class="btn btn-ghost btn-lg" href="#comment">Comment ça marche</a></div></div></section>
<section class="sec"><div class="wrap split"><div>
<span class="eyebrow">Le problème</span><h2>Pourquoi acheter un terrain peut te faire perdre des millions ?</h2>
<p class="lead">Aujourd’hui, acheter un terrain… ce n’est pas simple. Beaucoup de personnes se lancent… et regrettent après.</p>
<ul class="checks crosses"><li>Double vente</li><li>Faux documents</li><li>Terrain mal placé</li><li>Problèmes après achat</li></ul>
<p><strong>Et le pire… tu peux faire une erreur sans même t’en rendre compte.</strong></p></div>
<div>{img("t12-6", "Titre foncier vérifié par LandAccess")}</div></div></section>
<section class="sec dark"><div class="wrap split"><div>
<h2>Une seule erreur peut te coûter des années d’économies</h2>
<p class="lead">Acheter un terrain sans accompagnement… c’est comme avancer les yeux fermés.</p></div>
<div><p style="color:#fff;font-weight:700">Une mauvaise décision peut te faire perdre :</p>
<div class="loss">{''.join(f'<div style="background:#2b2f33;border-radius:14px;padding:18px;text-align:center"><b style="font:700 clamp(20px,3vw,30px) var(--head);color:var(--khaki)">{x}</b></div>' for x in ("1 million", "5 millions", "Toute ton épargne"))}</div></div></div></section>
<section class="sec sand" id="comment"><div class="wrap">
<div class="center" style="margin-bottom:34px"><span class="eyebrow">La solution</span><h2>Voici comment le Programme SAFE te protège</h2>
<p class="lead">SAFE, ce n’est pas une formation. C’est un accompagnement concret basé sur plus de 10 ans d’expérience terrain. Tu n’es plus seul : tu es guidé du début jusqu’à la fin.</p></div>
<div class="steps">
<div class="step"><div class="n">1</div><h3>Nous t’ajoutons au groupe privé d’accompagnement</h3><p>Tu es ajouté dans un espace privé réservé aux bénéficiaires du Programme S.A.F.E. Tu n’es plus seul face à ton projet : tu entres dans un cadre sérieux, avec un accompagnement réel.</p></div>
<div class="step"><div class="n">2</div><h3>Nous analysons ton projet</h3><p>Chaque projet est différent. Nous prenons le temps de comprendre ta situation :</p><ul class="checks"><li>Ton budget</li><li>Ton objectif (habiter, investir, revendre…)</li><li>Ta zone préférée (Yaoundé, Douala…)</li></ul><p>Le but : éviter que tu partes dans la mauvaise direction.</p></div>
<div class="step"><div class="n">3</div><h3>Nous t’accompagnons jusqu’à la sécurisation</h3><ul class="checks"><li>Comprendre les documents</li><li>Vérifier les informations importantes</li><li>Poser les bonnes questions avant de payer</li><li>Avancer étape par étape sans erreur</li></ul><p>Tu es guidé jusqu’à ce que ton achat soit sécurisé.</p></div>
</div></div></section>
<section class="sec"><div class="wrap split"><div><span class="eyebrow">S.A.F.E. = Sécurisation de l’Achat Foncier Encadré</span><h2>Avec le Programme S.A.F.E., tu avances avec méthode</h2>
<ul class="checks"><li>Tu évites les arnaques</li><li>Tu sais exactement quoi faire</li><li>Tu gagnes du temps</li><li>Tu avances avec confiance</li></ul><p><strong>Même si c’est ta première fois.</strong></p></div>
<div class="box" style="background:var(--sand);border:0"><h3>Qui va t’accompagner ?</h3><p>Notre équipe est dirigée par le géomètre agréé <strong>Sylvain NYETAM</strong>, avec plus de 13 ans d’expérience dans le foncier.</p><p>Nous avons déjà accompagné plusieurs centaines de personnes à acheter leur terrain en toute sécurité à Yaoundé et Douala.</p><p style="margin:0">Notre objectif est simple : t’éviter les erreurs qui coûtent cher.</p></div></div></section>
<section class="sec sand"><div class="wrap"><div class="center" style="margin-bottom:30px"><span class="eyebrow">Comparatif</span><h2>S.A.F.E. : quels avantages ?</h2></div>
<div class="compare">
<div class="cmp"><h3>Sans accompagnement</h3><div class="cost">Gratuit <small style="font:500 15px var(--body);color:var(--red)">(risqué)</small></div>
<ul class="checks crosses"><li>Tu te fies à ton intuition ou aux paroles du vendeur</li><li>Tu ne sais pas exactement quels documents vérifier</li><li>Tu prends le risque de tomber sur une double vente ou un terrain litigieux</li><li>Tu avances seul, avec des doutes</li><li>Tu peux passer à côté des bonnes affaires</li><li>Tu ne sais pas négocier ou structurer ton achat</li><li>Tu peux faire une erreur qui te coûte des millions</li></ul></div>
<div class="cmp good"><span class="pill" style="background:var(--teal);color:#fff">Recommandé</span><h3 style="margin-top:10px">Avec le Programme SAFE</h3><div class="cost">À partir de 100 000 FCFA</div>
<ul class="checks"><li>Tu prends des décisions basées sur une analyse professionnelle</li><li>On t’aide à contrôler le titre foncier et sécuriser l’achat</li><li>Tu évites les erreurs grâce à un processus sécurisé étape par étape</li><li>Tu es accompagné du début jusqu’à la sécurisation complète</li><li>On t’aide à mieux structurer ton acquisition</li><li>Tu sécurises ton investissement dès le départ</li></ul>{cta.replace("btn-lg", "btn-lg btn-block")}</div>
</div></div></section>
<section class="sec"><div class="wrap"><div class="center" style="margin-bottom:30px"><span class="eyebrow">Bonus inclus</span><h2>Tu reçois en bonus des ressources utiles</h2><p class="lead">Pour devenir plus intelligent dans tes décisions immobilières.</p></div>
<div class="grid g3">{''.join(f'<article class="card"><div class="card-body"><span class="icon-badge">{ic({"Séminaires": "users", "Formation vidéo": "play"}.get(t, "book"))}</span><span class="eyebrow" style="margin:0">{t}</span><h3 style="font-size:18px">{d}</h3></div></article>' for i, t, d in bonus)}</div></div></section>
<section class="sec" style="padding-top:0"><div class="narrow"><div class="alert"><h3>Le nombre de places au Programme SAFE est limité</h3><p>Pour garantir un accompagnement de qualité, nous limitons le nombre d’accompagnements personnalisés à <strong>seulement 3 places ouvertes par mois</strong>.</p><a class="btn btn-primary" href="{SAFE_WA}" target="_blank" rel="noopener">{ic("wa")}Je rejoins le Programme S.A.F.E. maintenant</a></div></div></section>
<section class="sec sand"><div class="narrow"><div class="center" style="margin-bottom:26px"><span class="eyebrow">FAQ</span><h2>Questions fréquemment posées</h2></div>
<div class="faq">{''.join(f'<details><summary>{q}</summary><div>{a}</div></details>' for q, a in faq)}</div></div></section>
{band("Prêt à sécuriser ton premier terrain ?", "Ne reste plus dans le doute. Passe à l’action avec un accompagnement sérieux.", cta.replace("btn-primary", "btn-khaki"), "")}'''
    write('/safe/', layout('/safe/', 'Programme S.A.F.E. – Acheter un terrain sans se faire arnaquer', 'Le Programme S.A.F.E. (Sécurisation de l’Achat Foncier Encadré) t’accompagne de A à Z pour vérifier et sécuriser l’achat de ton terrain au Cameroun.', body, 'SAFE'))

DISCLAIMER = '<p class="disclaimer">Ce site n’est pas une partie du site Facebook™ ni de Meta Platforms, Inc. Il n’est en aucun cas approuvé, administré, sponsorisé ou associé à Facebook™ ou à Meta Platforms, Inc. Facebook™ est une marque déposée de Meta Platforms, Inc.</p>'

def club():
    cta = f'<a class="btn btn-primary btn-lg" href="{CLUB_WA}" target="_blank" rel="noopener">{ic("wa")}Obtenir mon accès gratuit</a>'
    body = f'''<section class="sec sand" style="padding-top:48px"><div class="wrap split">
<div><span class="eyebrow">Club privé LandAccess</span><h1>Découvre avant tout le monde les meilleurs terrains</h1>
<p class="lead">Les promotions, les visites et les conseils immobiliers, directement sur WhatsApp.</p>
<div class="btns">{cta}</div><p style="margin-top:14px;font-weight:600;color:var(--muted)">Gratuit · WhatsApp · Déjà plus de 1 200 membres</p></div>
<div>{img("terrain-de-yassem-1", "Visite de terrain avec les membres du Club LandAccess", lazy=False)}</div></div></section>
<section class="sec"><div class="wrap"><div class="center" style="margin-bottom:30px"><span class="eyebrow">Pourquoi rejoindre le Club ?</span><h2>Parce que les bons terrains ne restent pas longtemps disponibles</h2><p class="lead">Dans le Club privé LANDACCESS, tu reçois des informations exclusives avant la masse.</p></div>
<div class="grid g3">{''.join(f'<div class="card"><div class="card-body"><span class="icon-badge">{ic(i)}</span><h3 style="font-size:19px">{t}</h3></div></div>' for i, t in [("map", "Les nouveaux terrains que nous découvrons à Yaoundé, Douala et Kribi"), ("cal", "Les prochaines visites de terrain"), ("pay", "Les promotions et offres spéciales"), ("shield", "Des conseils simples pour éviter les erreurs"), ("road", "Les coulisses : visites, implantations, routes, signatures"), ("book", "Les réponses aux questions fréquentes")])}</div>
<div class="btns" style="justify-content:center;margin-top:30px">{cta}</div><p class="small" style="margin-top:10px">Gratuit · Aucune obligation · Tu peux quitter quand tu veux</p></div></section>
<section class="sec sand"><div class="wrap split"><div><h2>Ce Club est pour toi si…</h2>
<ul class="checks"><li>Tu veux acheter ton premier terrain</li><li>Tu cherches un terrain pour construire</li><li>Tu veux investir dans l’immobilier</li><li>Tu vis au Cameroun ou dans la diaspora</li><li>Tu veux comprendre avant d’acheter</li></ul></div>
<div class="box"><div style="display:flex;gap:18px;align-items:center;margin-bottom:14px"><span class="icon-badge" style="width:72px;height:72px;flex:none">{ic("user")}</span><div><h3 style="margin:0">Qui suis-je ?</h3><p style="margin:0;color:var(--muted)">L. Sylvain NYETAM · Fondateur de LANDACCESS</p></div></div>
<ul class="checks"><li>Géomètre agréé</li><li>Plus de 13 ans d’expérience dans le foncier</li></ul>
<p>Depuis plusieurs années, j’accompagne des particuliers et des investisseurs dans leurs projets d’acquisition de terrains au Cameroun. Aujourd’hui, j’ai décidé de réunir cette communauté afin de partager davantage de conseils et d’opportunités avec ceux qui souhaitent préparer leur avenir.</p>
<p style="margin:0"><em>À très bientôt dans le Club ! On avance ensemble,<br>L. Sylvain NYETAM</em></p></div></div></section>
{band("Rejoins le Club privé LANDACCESS", "Le bouton redirige automatiquement vers le groupe WhatsApp actuellement ouvert aux nouvelles inscriptions.", cta.replace("btn-primary", "btn-khaki"), "")}
<div class="wrap" style="padding-bottom:30px">{DISCLAIMER.replace("disclaimer", "disclaimer").replace("color:#a9aeb2", "")}</div>'''
    write('/club/', layout('/club/', 'Club privé LandAccess', 'Rejoins gratuitement le Club privé LandAccess sur WhatsApp : nouveaux terrains, visites, promotions et conseils immobiliers avant tout le monde.', body, 'Club'))

def guide():
    body = f'''<section class="sec sand"><div class="wrap split">
<div>{img("t34-1", "Visite d’un terrain avec un conseiller LandAccess", lazy=False)}</div>
<div><span class="eyebrow">Guide gratuit</span><h1>Ton guide gratuit est prêt !</h1>
<p class="lead">Tu veux acheter un terrain au Cameroun sans tomber dans les pièges ? Récupère gratuitement le guide « Acheter un terrain en moins de 14 jours sans se faire arnaquer ».</p>
<p>Pour le récupérer, clique simplement sur le bouton : tu seras redirigé vers le Club LANDACCESS sur WhatsApp, où ton guide est disponible.</p>
<a class="btn btn-primary btn-lg" href="{CLUB_WA}" target="_blank" rel="noopener">{ic("book")}Récupérer mon guide gratuit</a>
<p class="small" style="text-align:left;margin-top:12px">Accès gratuit · Tu peux quitter le groupe quand tu veux</p></div></div></section>
<div class="wrap" style="padding:30px 20px">{DISCLAIMER}</div>'''
    write('/guide/', layout('/guide/', 'Guide gratuit – Acheter un terrain sans se faire arnaquer', 'Récupère gratuitement le guide LandAccess pour acheter un terrain au Cameroun en moins de 14 jours sans se faire arnaquer.', body))

def apropos():
    body = f'''<section class="hero short">{img("t34-3", "L’équipe LandAccess en route vers un terrain", lazy=False)}<div class="wrap"><span class="eyebrow">À propos</span>
<h1>Votre rêve de posséder un terrain à Yaoundé, Douala ou Kribi commence ici.</h1></div></section>
<section class="sec" id="mission"><div class="wrap split"><div><span class="eyebrow">Qui sommes-nous</span><h2>Qu’est-ce que LANDACCESS SARL ?</h2>
<p class="lead">LANDACCESS SARL est une entreprise spécialisée dans l’aménagement, la sécurisation et la vente de terrains dans les villes dynamiques de Yaoundé, Douala et Kribi.</p>
<p>Nous nous engageons à vous fournir une plateforme transparente et efficace pour acquérir des terrains en toute sécurité.</p>
<div class="box" style="display:flex;gap:14px;align-items:center;background:var(--sand);border:0"><span class="icon-badge" style="flex:none">{ic("pin")}</span><div><strong>Notre siège</strong><br>En face de Select Etoa-Meki, Immeuble BrainBooster, Yaoundé</div></div></div>
<div>{img("t30-1", "Visite d’un terrain par l’équipe LandAccess")}</div></div></section>
<section class="sec sand"><div class="wrap"><div class="center" style="margin-bottom:30px"><h2>Pourquoi choisir LANDACCESS SARL ?</h2><p class="lead">Notre équipe d’experts connaît parfaitement le marché des terrains au Cameroun et vous guide à chaque étape de votre recherche. Nous mettons en avant les terrains qui répondent à vos besoins spécifiques, qu’il s’agisse d’investissement ou de construction.</p></div>
<div class="grid g3">{''.join(f'<div class="card"><div class="card-body"><span class="icon-badge">{ic(i)}</span><h3>{t}</h3><p>{d}</p></div></div>' for i, t, d in [("user", "Un géomètre agréé à la tête de l’équipe", "Sylvain NYETAM, fondateur, plus de 13 ans d’expérience dans le foncier."), ("doc", "Des terrains vérifiés", "Titres fonciers contrôlés, lotissements validés et dossiers techniques suivis."), ("users", "Un accompagnement humain", "Visites sur site, conseils personnalisés et suivi jusqu’à la sécurisation de votre achat.")])}</div>
<div class="btns" style="justify-content:center;margin-top:30px"><a class="btn btn-dark btn-lg" href="/#catalogue">Découvrez nos offres</a><a class="btn btn-ghost btn-lg" href="/safe/">Le Programme S.A.F.E.</a></div></div></section>
{band("Parlons de votre projet", "Construction, investissement ou réserve foncière : dites-nous ce que vous cherchez.")}'''
    write('/a-propos/', layout('/a-propos/', 'À propos de LANDACCESS SARL', 'LANDACCESS SARL : aménagement, sécurisation et vente de terrains à Yaoundé, Douala et Kribi. Siège en face de Select Etoa-Meki, Immeuble BrainBooster.', body, 'À propos'))

BLOG = []
for f, slug in [('blog_5_astuces_pour_choisir_le_terrain_ideal_a_yaounde_ou_douala', '5-astuces-pour-choisir-le-terrain-ideal-a-yaounde-ou-douala'), ('blog_pourquoi_investir_dans_l_immobilier_a_douala', 'pourquoi-investir-dans-l-immobilier-a-douala'), ('blog_les_erreurs_courantes_a_eviter_lors_de_l_achat_d_un_terrain', 'les-erreurs-courantes-a-eviter-lors-de-l-achat-d-un-terrain')]:
    t = open(SITE + 'pages/' + f + '.txt').read().split('\n', 1)[1]
    t = t.split('Billet ')[0].strip()
    title, rest = t.split('\n', 1)
    lines = [x.strip() for x in rest.strip().split('\n') if x.strip()]
    BLOG.append(dict(slug=slug, title=title.strip(), intro=lines[0], lines=lines[1:]))

def md(s): return re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', esc(s))

def blog():
    for i, b in enumerate(BLOG):
        items = ''.join(f'<li>{md(re.sub(r"^(-|\d+\.)\s*", "", x))}</li>' for x in b['lines'])
        tag = 'ol' if re.match(r'\d+\.', b['lines'][0]) else 'ul'
        others = [x for x in BLOG if x is not b]
        body = f'''<div class="narrow"><nav class="crumbs"><a href="/">Accueil</a> › <a href="/blog/">Conseils</a></nav>
<article class="prose" style="padding-bottom:40px"><span class="eyebrow">Conseils LandAccess</span><h1 style="font-size:clamp(30px,4vw,44px)">{esc(b["title"])}</h1>
<p class="lead">{md(b["intro"])}</p><{tag}>{items}</{tag}>
<div class="note" style="margin-top:28px">Besoin d’aide pour vérifier un terrain ? Le <a href="/safe/">Programme S.A.F.E.</a> vous accompagne jusqu’à la sécurisation de votre achat.</div></article>
<h2 style="font-size:24px">À lire aussi</h2><div class="grid g2" style="margin-bottom:20px">{''.join(f'<a class="card" href="/blog/{o["slug"]}/" style="text-decoration:none;color:inherit"><div class="card-body"><h3 style="font-size:19px">{esc(o["title"])}</h3></div></a>' for o in others)}</div></div>
{band("Prêt à passer à l’action ?", "Consultez nos terrains titrés et réservez une visite accompagnée.", f'<a class="btn btn-khaki btn-lg" href="/#catalogue">Voir le catalogue</a>')}'''
        write(f'/blog/{b["slug"]}/', layout(f'/blog/{b["slug"]}/', b['title'], b['intro'][:155], body))
    body = f'''<section class="sec sand"><div class="wrap"><span class="eyebrow">Conseils</span><h1>Bien acheter son terrain au Cameroun</h1><p class="lead">Nos conseils pour choisir, vérifier et investir sereinement.</p>
<div class="grid g3" style="margin-top:30px">{''.join(f'<a class="card" href="/blog/{b["slug"]}/" style="text-decoration:none;color:inherit"><div class="card-body"><span class="icon-badge">{ic("book")}</span><h3>{esc(b["title"])}</h3><p>{esc(b["intro"])}</p><span style="color:var(--teal);font-weight:700;margin-top:auto">Lire l’article</span></div></a>' for b in BLOG)}</div></div></section>'''
    write('/blog/', layout('/blog/', 'Conseils pour acheter un terrain', 'Conseils LandAccess pour choisir, vérifier et investir dans un terrain à Yaoundé, Douala ou Kribi.', body))

def notfound():
    body = f'<section class="sec"><div class="narrow center"><h1>Page introuvable</h1><p class="lead">Cette page n’existe pas ou a été déplacée.</p><div class="btns" style="justify-content:center"><a class="btn btn-dark btn-lg" href="/#catalogue">Voir les terrains</a><a class="btn btn-ghost btn-lg" href="/">Accueil</a></div></div></section>'
    open(OUT + '404.html', 'w').write(layout('/404.html', 'Page introuvable', 'Page introuvable', body))

def extras():
    os.makedirs(OUT + 'assets', exist_ok=True)
    shutil.copy(ROOT + 'src/site.css', OUT + 'assets/site.css')
    shutil.copy(ROOT + 'src/site.js', OUT + 'assets/site.js')
    o = Image.open(OUT + 'img/t39-1.webp').convert('RGB'); o = o.resize((1200, round(1200 * o.height / o.width))); o.crop((0, 0, 1200, 630)).save(OUT + 'img/og.jpg', quality=82)
    if os.path.exists(OUT + 'img/logo.png'): Image.open(OUT + 'img/logo.png').save(OUT + 'img/logo.webp', 'WEBP', quality=90, method=6)
    redirects = ['/accueil / 301', '/portfolio/categories/* / 301', '/portfolio/categories / 301', '/catalogue / 301', '/catalogue/ / 301', '/pages/* / 301']
    redirects += [f'/portfolio/items/{l["slug"]} /portfolio/items/{l["slug"]}/ 301' for l in LOTS]
    open(OUT + '_redirects', 'w').write('\n'.join(redirects) + '\n')
    open(OUT + '_headers', 'w').write('/img/*\n  Cache-Control: public, max-age=31536000, immutable\n/assets/*\n  Cache-Control: public, max-age=0, must-revalidate\n/*.html\n  Cache-Control: public, max-age=0, must-revalidate\n/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n')
    urls = ['/', '/safe/', '/club/', '/guide/', '/a-propos/', '/terrain-obak/', '/terrain-de-yassem/', '/blog/'] + [f'/blog/{b["slug"]}/' for b in BLOG] + [l['url'] for l in LOTS]
    open(OUT + 'sitemap.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{DOMAIN}{u}</loc></url>\n' for u in urls) + '</urlset>\n')
    open(OUT + 'robots.txt', 'w').write(f'User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n')

extras(); home()
for l in LOTS: detail(l)
obak(); yassem(); safe(); club(); guide(); apropos(); blog(); notfound()
print('ok', len(LOTS))
