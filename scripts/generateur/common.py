# -*- coding: utf-8 -*-
import html, json, random, datetime, math, re, sys, os
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from content_articles import ARTICLES
from content_cities import CITIES
from content_faq import FAQ as ART_FAQ
from extra1 import EXTRA1
from extra2 import EXTRA2
from extra3 import EXTRA3
from extra4 import EXTRA4
EXTRA = {**EXTRA1, **EXTRA2, **EXTRA3, **EXTRA4}
import contenu as CONTENU_COLLAB
from corrections_collab import corriger as corriger_collab
for _a in ARTICLES:
    _ex = EXTRA.get(_a["slug"])
    if _ex:
        _a["sections"] = list(_a["sections"]) + _ex["sections"]
        ART_FAQ[_a["slug"]] = list(ART_FAQ.get(_a["slug"], [])) + _ex["faq"]

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def _empreinte(rel):
    """Empreinte courte du contenu d'un fichier statique : change à chaque modification du fichier. Elle est ajoutée à l'adresse
    de la feuille de style et du script (?v=…) : le serveur les garde un mois en cache, sans elle un navigateur qui a déjà visité
    le site continue d'afficher l'ancienne mise en page avec les nouvelles pages (bug constaté le 2026-11-09 sur les fiches)."""
    import hashlib
    with open(os.path.join(ROOT, rel), "rb") as f:
        return hashlib.sha1(f.read()).hexdigest()[:10]
# ---- Versions compactées de la feuille de style et des scripts (les fichiers sources restent lisibles et sont les seuls à modifier) ----
def _css_min(t):
    t = re.sub(r"/\*.*?\*/", "", t, flags=re.S)                 # commentaires
    t = re.sub(r"\s+", " ", t)
    t = re.sub(r"\s*([{};,])\s*", r"\1", t)                    # autour de { } ; ,
    t = re.sub(r":\s+", ":", t)                                 # après « : » (jamais avant : « a :hover » a un sens)
    return t.replace(";}", "}").strip() + "\n"

def _js_min(t):
    """Compactage du JavaScript avec rjsmin (espaces et commentaires seulement, le code n'est pas réécrit).
    Sans rjsmin (pip install rjsmin), repli sur un compactage plus simple : le résultat reste correct, un peu plus lourd."""
    try:
        import rjsmin
        return rjsmin.jsmin(t).strip() + "\n"
    except ImportError:
        print("::warning::rjsmin absent : scripts compactés avec la méthode de repli (pip install rjsmin).")
    out, dans_bloc = [], False
    for l in t.split("\n"):
        x = l.strip()
        if dans_bloc:
            if x.endswith("*/"): dans_bloc = False
            continue
        if x.startswith("/*"):
            if not x.endswith("*/"): dans_bloc = True
            continue
        if not x or x.startswith("//"): continue
        out.append(x)
    return "\n".join(out) + "\n"

def _compacte(src, dst, fn):
    t = fn(open(os.path.join(ROOT, src), encoding="utf-8").read())
    p = os.path.join(ROOT, dst)
    if not os.path.exists(p) or open(p, encoding="utf-8").read() != t: open(p, "w", encoding="utf-8").write(t)
    return _empreinte(dst)

V_CSS = _compacte("css/styles.css", "css/styles.min.css", _css_min)
V_JS = _compacte("js/main.js", "js/main.min.js", _js_min)
V_INTRO_CSS = _compacte("css/intro.css", "css/intro.min.css", _css_min)
V_INTRO_JS = _compacte("js/intro.js", "js/intro.min.js", _js_min)
V_AGENTS_JS = _compacte("js/agents.js", "js/agents.min.js", _js_min)
V_GSAP = _empreinte("js/gsap.min.js")

def _vignettes():
    """Logo de l'en-tête à sa taille d'affichage (×2 pour les écrans denses) et vignettes d'annonce de 560 px pour les petits écrans."""
    try: from PIL import Image
    except ImportError: return
    src, dst = f"{ROOT}/assets/lotier-logo.png", f"{ROOT}/assets/lotier-logo-330.png"
    if os.path.exists(src) and not os.path.exists(dst):
        im = Image.open(src); im.thumbnail((330, 330)); im.save(dst, "PNG", optimize=True)
    # Photos plein écran de l'accueil : version recadrée en portrait pour les téléphones (même netteté, moitié moins d'octets).
    # Le recadrage suit le cadrage CSS de l'image (object-position) : 60 % pour la photo du bandeau, centré pour les autres.
    for nom, pos in (("bez-pont", 0.6), ("montpellier", 0.5), ("carcassonne", 0.5), ("nimes", 0.5)):
        src, dst = f"{ROOT}/assets/intro/{nom}.jpg", f"{ROOT}/assets/intro/{nom}-p.jpg"
        if os.path.exists(src) and (not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src)):
            im = Image.open(src).convert("RGB"); w, h = im.size; lw = min(w, round(h * 0.75)); x0 = round((w - lw) * pos)
            im = im.crop((x0, 0, x0 + lw, h))
            if im.height > 600: im = im.resize((round(im.width * 600 / im.height), 600), Image.LANCZOS)      # 450 × 600 : même netteté que l'image de 800 px servie aux téléphones par l'hébergeur, moitié moins de pixels
            im.save(dst, "JPEG", quality=74, optimize=True, progressive=True)
    # Photos d'illustration : variantes de 480 et 960 px de large (cartes, colonnes, écrans ordinaires)
    for f in sorted(os.listdir(f"{ROOT}/assets/photos")):
        if not f.endswith(".jpg"): continue
        src = f"{ROOT}/assets/photos/{f}"
        for larg in (480, 960):
            dst = f"{ROOT}/assets/photos/w{larg}/{f}"
            if os.path.exists(dst) and os.path.getmtime(dst) >= os.path.getmtime(src): continue
            im = Image.open(src).convert("RGB")
            if im.width <= larg: continue
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            im.resize((larg, round(im.height * larg / im.width)), Image.LANCZOS).save(dst, "JPEG", quality=76, optimize=True, progressive=True)
    # Jumeaux WebP (environ 25 % plus légers) des photos d'illustration et du bandeau d'accueil ; le JPEG reste en secours.
    _webp = [f"{ROOT}/assets/intro/bez-pont.jpg", f"{ROOT}/assets/intro/bez-pont-p.jpg"]
    for sous in ("assets/photos", "assets/photos/w480", "assets/photos/w960"):
        if os.path.isdir(f"{ROOT}/{sous}"): _webp += [f"{ROOT}/{sous}/{f}" for f in sorted(os.listdir(f"{ROOT}/{sous}")) if f.endswith(".jpg")]
    for src in _webp:
        dst = src[:-4] + ".webp"
        if os.path.exists(src) and (not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src)):
            Image.open(src).convert("RGB").save(dst, "WEBP", quality=74, method=6)
    d = f"{ROOT}/assets/annonces"
    if not os.path.isdir(d): return
    try: voulues = {os.path.basename(x["photo"]) for x in json.load(open(f"{ROOT}/data/annonces.json", encoding="utf-8")).get("annonces", []) if x.get("photo")}
    except (OSError, ValueError): voulues = set()
    for m, larg in ((f"{ROOT}/assets/annonces-mini", 560), (f"{ROOT}/assets/annonces-420", 420)):
        os.makedirs(m, exist_ok=True)
        for f in voulues:
            if os.path.exists(f"{d}/{f}") and (not os.path.exists(f"{m}/{f}") or os.path.getmtime(f"{m}/{f}") < os.path.getmtime(f"{d}/{f}")):
                im = Image.open(f"{d}/{f}").convert("RGB"); im.thumbnail((larg, larg)); im.save(f"{m}/{f}", "JPEG", quality=72, optimize=True, progressive=True)
        for f in os.listdir(m):
            if f not in voulues: os.remove(f"{m}/{f}")
_vignettes()

SITE = "https://lotier.immo"
# Adresses des réseaux sociaux : renseigner les URLs complètes (les liens n'apparaissent que si elles sont remplies)
# Adresse du portail client MyLotier (laisser vide tant qu'elle n'est pas connue : le bouton renvoie alors vers le contact)
MYLOTIER_URL = ""
# Réseaux sociaux : renseigner l'URL complète de chaque compte. Sans URL, l'entrée reste visible mais inactive
# (SOCIAL_SHOW_EMPTY = False pour la masquer tant que le lien n'est pas connu).
SOCIAL = {"Facebook": "https://www.facebook.com/lotierimmobilier", "X": "", "LinkedIn": "", "YouTube": "", "Instagram": "https://www.instagram.com/lotierimmobilier"}
SOCIAL_SHOW_EMPTY = True
# Assistant de chat : adresse d'un service qui répond en JSON {"reply": "..."} à un POST {"message": "...", "history": [...]}.
# Vide = l'assistant répond depuis les informations du site (mode local, sans serveur).
# Auguste, l'assistant de Collab (chatbot public : /session ouvre une conversation, /message répond). Vide = réponses locales seulement.
CHAT_ENDPOINT = "https://collab.lotier-immobilier.com/api/public/chatbot"
COLLAB_RAPPEL = "https://collab.lotier-immobilier.com/api/public/v1/demandes-rappel"   # « Être rappelé » : crée une tâche chez l'agent de l'annonce
COLLAB_ESTIMER = "https://collab.lotier-immobilier.com/estimer"   # estimation en ligne publique de Collab (ECM) ; reçoit ?adresse=&telephone=&mode=
COLLAB_LOGIN = "https://collab.lotier-immobilier.com/login"   # page de connexion (e-mail + mot de passe) de Collab, pour l'équipe
# Bureaux affichés dans la fenêtre « Nos agences » (adresse vide = « à compléter », comme sur la section Contact)
OFFICES = [
    {"city": "Béziers", "tag": "Siège", "addr": "40 rue Française, 1er étage", "zip": "34500"},
    {"city": "Montpellier", "tag": "Sur rendez-vous", "addr": "469 rue Favre de Saint-Castor", "zip": "34080", "place": "Montpellier"},
    {"city": "Nîmes", "tag": "Sur rendez-vous", "addr": "3 rue Bosquet", "zip": "30230", "place": "Rodilhan"},
]
PHONE_DISPLAY = "04 67 11 28 31"
PHONE_TEL = "+33467112831"
e = html.escape

MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]
def fr_date(d): return f"{d.day}{'er' if d.day == 1 else ''} {MOIS[d.month - 1]} {d.year}"

PIN = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 21s7-6.2 7-11.5A7 7 0 0 0 5 9.5C5 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.6"/></svg>'
USERS = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="9" cy="8" r="3.2"/><path d="M3 19c0-3.3 2.7-5.5 6-5.5s6 2.2 6 5.5"/><circle cx="17" cy="9" r="2.4"/><path d="M16.5 13.7c2.6.2 4.5 2 4.5 4.8"/></svg>'
BELL = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 16V11a6 6 0 1 1 12 0v5l1.5 2h-15z"/><path d="M10 21a2 2 0 0 0 4 0"/></svg>'
CLOSE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg>'

def svg(path): return f'<svg viewBox="0 0 24 24" aria-hidden="true">{path}</svg>'
PH = svg('<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z"/>')
ARROW = svg('<path d="M4 12h16M14 6l6 6-6 6"/>')
LEFT = svg('<path d="M20 12H4M10 6l-6 6 6 6"/>')
MENU = svg('<path d="M4 8h16M4 16h16"/>')

def srcset_photo(prefix, name, w, larg=600):
    """srcset d'une photo d'illustration : variantes de 480 et 960 px (créées par _vignettes) et original ; `larg` = largeur d'affichage sur grand écran."""
    v = [(x, f"{prefix}assets/photos/w{x}/{name}.jpg") for x in (480, 960) if x < w and os.path.exists(f"{ROOT}/assets/photos/w{x}/{name}.jpg")]
    if not v: return ""
    return f' srcset="{", ".join(f"{u} {x}w" for x, u in v)}, {prefix}assets/photos/{name}.jpg {w}w" sizes="(max-width: 700px) 100vw, {larg}px"'

def img(prefix, name, alt, cls="", lazy=True, larg=600):
    path = f"{ROOT}/assets/photos/{name}.jpg"
    w, h = Image.open(path).size
    extra = ' loading="lazy" decoding="async"' if lazy else ""
    c = f' class="{cls}"' if cls else ""
    ss = srcset_photo(prefix, name, w, larg)
    img_tag = f'<img src="{prefix}assets/photos/{name}.jpg"{ss} alt="{e(alt)}" width="{w}" height="{h}"{extra}{c}>'
    if os.path.exists(f"{ROOT}/assets/photos/{name}.webp"):
        sw = ss.replace(".jpg", ".webp") if ss else f' srcset="{prefix}assets/photos/{name}.webp"'
        return f'<picture><source type="image/webp"{sw}>{img_tag}</picture>'
    return img_tag


# Photos d'illustration : variété et textes alternatifs
ALT_PHOTO = {
 "immeuble": "Photo d'illustration : immeuble moderne avec balcons", "salon": "Photo d'illustration : salon lumineux avec canapé gris",
 "salon2": "Photo d'illustration : séjour moderne avec grande baie vitrée", "cuisine": "Photo d'illustration : cuisine blanche avec îlot en marbre",
 "cles": "Photo d'illustration : remise de clés d'un logement", "agent": "Photo d'illustration : un conseiller remet les clés à un couple",
 "villa": "Photo d'illustration : villa contemporaine avec piscine", "village": "Photo d'illustration : village de pierre aux toits de tuiles",
 "toits": "Photo d'illustration : toits de tuiles d'une vieille ville du Sud", "ruelle2": "Photo d'illustration : rue calme bordée de façades claires",
 "terrasse": "Photo d'illustration : terrasse avec piscine au crépuscule", "syndic": "Photo d'illustration : façade d'immeuble en noir et blanc",
 "gordes": "Photo d'illustration : village perché de Gordes",
}
PHOTO_BY_SLUG = {
 "diagnostics-immobiliers-obligatoires-vente": "immeuble", "home-staging-mieux-vendre": "salon", "mandat-exclusif-ou-simple": "agent",
 "fixer-le-bon-prix-estimation": "villa", "compromis-de-vente-points-de-vigilance": "cles", "frais-de-notaire-comprendre": "ruelle2",
 "premier-achat-erreurs-a-eviter": "village", "visiter-un-appartement-checklist": "immeuble", "meuble-ou-vide-choisir-location": "cuisine",
 "depot-de-garantie-location": "terrasse", "loyers-impayes-reflexes-proprietaire": "syndic", "dpe-classes-a-g-comprendre": "gordes",
 "dossier-de-location-solide": "salon2", "assemblee-generale-copropriete-preparer": "syndic", "charges-copropriete-appel-de-fonds": "immeuble",
 "travaux-en-copropriete-qui-decide": "toits",
}
for _a in ARTICLES:
    if _a["slug"] in PHOTO_BY_SLUG:
        _a["photo"] = PHOTO_BY_SLUG[_a["slug"]]
        _a["alt"] = ALT_PHOTO[_a["photo"]]

# ---------- Articles : dates aléatoires de publication ----------
random.seed(20261105)
_start, _end = datetime.date(2025, 11, 12), datetime.date(2026, 11, 2)
_days = random.sample(range((_end - _start).days + 1), len(ARTICLES))
for a, off in zip(ARTICLES, _days):
    a["date"] = _start + datetime.timedelta(days=off)

# ---------- Articles venus de Collab (data/contenu.json) : si Collab gère le blog, il fait foi ----------
# Les textes écrits dans le code ci-dessus restent le REPLI tant que Collab ne gère pas le blog. Quand il le gère, un article
# absent de Collab n'est pas publié (article dépublié) : on remplace la liste, FAQ comprise. Date, photo et texte viennent de Collab.
_COLLAB_ARTICLES = CONTENU_COLLAB.articles(
    {os.path.splitext(f)[0] for f in os.listdir(os.path.join(ROOT, "assets", "photos")) if f.endswith(".jpg")},
    {c["key"] for c in CITIES},
    {f for f in (os.listdir(os.path.join(ROOT, "assets", "blog")) if os.path.isdir(os.path.join(ROOT, "assets", "blog")) else [])})
_COLLAB_ARTICLES = corriger_collab(_COLLAB_ARTICLES)      # corrections tenues dans le dépôt (corrections_collab.py)
if _COLLAB_ARTICLES is not None:
    ARTICLES[:] = [{k: v for k, v in a.items() if k != "faq"} for a in _COLLAB_ARTICLES]
    ART_FAQ.clear()
    ART_FAQ.update({a["slug"]: a["faq"] for a in _COLLAB_ARTICLES if a["faq"]})
# Articles tenus dans le dépôt (data/articles-site.json) : ajoutés à ceux de Collab ; à adresse égale, Collab l'emporte.
_deja = {a["slug"] for a in ARTICLES}
for _a in CONTENU_COLLAB.articles_du_depot(
        {os.path.splitext(f)[0] for f in os.listdir(os.path.join(ROOT, "assets", "photos")) if f.endswith(".jpg")}, {c["key"] for c in CITIES},
        {f for f in (os.listdir(os.path.join(ROOT, "assets", "blog")) if os.path.isdir(os.path.join(ROOT, "assets", "blog")) else [])}):
    if _a["slug"] in _deja: continue
    ARTICLES.append({k: v for k, v in _a.items() if k != "faq"})
    if _a["faq"]: ART_FAQ[_a["slug"]] = _a["faq"]

_LIEN_TEXTE = re.compile(r"\[\[([a-z0-9][a-z0-9/._-]*)\|([^\]|]+)\]\]")
def lier(prefix, t):
    """Texte d'article échappé, où [[adresse|libellé]] devient un lien vers une page du site (adresse depuis la racine, sans barre au début)."""
    return _LIEN_TEXTE.sub(lambda m: f'<a class="lien-texte" href="{prefix}{m.group(1)}">{m.group(2)}</a>', e(t))
def sans_liens(t):
    """Le même texte sans les adresses : pour les données structurées, les résumés et le compte des mots."""
    return _LIEN_TEXTE.sub(r"\2", t)

def texte_bloc(b):
    """Les textes d'un bloc d'article (pour compter les mots) : paragraphe, liste, tableau, chiffres clés, visuel, sources."""
    if isinstance(b, str): return [b]
    if isinstance(b, list): return list(b)
    t = b.get("type")
    if t == "tableau": return list(b["entetes"]) + [c for l in b["lignes"] for c in l] + ([b["legende"]] if b.get("legende") else [])
    if t == "chiffres": return [x["valeur"] + " " + x["libelle"] for x in b["items"]]
    if t == "image": return [b["legende"]] if b.get("legende") else []
    if t == "sources": return [x["titre"] for x in b["items"]]
    return []

def _text_of(a):
    parts = [a["intro"]]
    for h, blocks in a["sections"]:
        parts.append(h)
        for b in blocks:
            parts.extend(texte_bloc(b))
    parts.extend(a["retenir"])
    for q, ans in ART_FAQ.get(a["slug"], []): parts.extend([q, ans])
    return sans_liens(" ".join(parts))
for a in ARTICLES:
    a["words"] = len(_text_of(a).split())
    a["min"] = max(3, math.ceil(a["words"] / 200))
ARTICLES_BY_DATE = sorted(ARTICLES, key=lambda a: a["date"], reverse=True)
BY_SLUG = {a["slug"]: a for a in ARTICLES}
CITY_BY_KEY = {c["key"]: c for c in CITIES}
# Villes ayant des pages locales pour propriétaires (gestion locative, estimation) ; la valeur indique si une page syndic existe aussi.
PRO_VILLES = {"beziers": True, "montpellier": True, "nimes": True, "carcassonne": True, "narbonne": True, "agde": True}

def art_url(prefix, a): return f"{prefix}blog/{a['slug']}.html"
def city_url(prefix, c): return f"{prefix}{c['slug']}.html"
def blog_index(prefix): return f"{prefix}blog/"

# ---------- En-tête, pied de page, coque de page ----------
LOGO_FN = lambda prefix: f'<img src="{prefix}assets/lotier-logo{"-330" if os.path.exists(ROOT + "/assets/lotier-logo-330.png") else ""}.png" alt="LOTIER Immobilier" width="165" height="56">'

# ---------- Avis Google : note de la barre du haut + fenêtre « lire / laisser un avis » ----------
def _avis_cfg():
    try:
        d = json.load(open(f"{ROOT}/data/avis-google.json", encoding="utf-8"))
    except (OSError, ValueError):
        d = {}
    lien = d.get("lien") or ""
    # Lien direct « laisser un avis » s'il est fourni (Google Business Profile → « Demander des avis ») ; à défaut, la fiche Google
    # de l'agence, d'où l'on choisit « Rédiger un avis » (l'identifiant de fiche est lu dans l'adresse Maps ; rien n'est inventé).
    m = re.search(r"0x[0-9a-f]+:0x([0-9a-f]+)", lien)
    fiche = f"https://www.google.com/maps?cid={int(m.group(1), 16)}" if m else lien
    note = f'{d["note"]:g}'.replace(".", ",") if d.get("note") else "4,7"
    return {"lire": lien or fiche, "ecrire": d.get("lien_avis") or fiche, "direct": bool(d.get("lien_avis")), "note": note}

def _equipe():
    """Membres de l'équipe hors agents commerciaux (data/agents.json, issu de Collab). Liste vide = pas de page « L'équipe », pas de lien."""
    try: return json.load(open(f"{ROOT}/data/agents.json", encoding="utf-8")).get("equipe") or []
    except (OSError, ValueError): return []
EQUIPE = _equipe()

AVIS = _avis_cfg()
try:    # fiche Google de l'agence : reliée à l'entreprise dans les données structurées
    FICHE_GOOGLE = [u for u in [json.load(open(f"{ROOT}/data/avis-google.json", encoding="utf-8")).get("fiche_google")] if u]
except (OSError, ValueError):
    FICHE_GOOGLE = []

def avis_dialog():
    n = AVIS["note"]
    aide = "" if AVIS["direct"] else '<p class="small muted">Sur la fiche Google, choisissez « Rédiger un avis ».</p>'
    return (f'''  <dialog class="rappel" id="avis-dlg" aria-labelledby="avis-t">
    <div class="rappel-fait avis-pop">
      <button type="button" class="rappel-x" data-avis-close aria-label="Fermer">{CLOSE}</button>
      <span class="stars avis-pop-stars" role="img" aria-label="Note Google : {n} sur 5">★★★★★</span>
      <h2 id="avis-t">{n}/5 sur Google</h2>
      <p class="muted">Découvrez ce que nos clients disent de LOTIER Immobilier, ou partagez votre propre expérience : votre avis aide les prochains propriétaires, acquéreurs et locataires.</p>
      <div class="rappel-act">
        <a class="btn btn-gold btn-lg" href="{e(AVIS['ecrire'])}" target="_blank" rel="noopener noreferrer">Laisser un avis</a>
        <a class="btn btn-ghost btn-lg" href="{e(AVIS['lire'])}" target="_blank" rel="noopener noreferrer">Lire les avis</a>
      </div>
      {aide}
      <p class="small muted">Les liens s’ouvrent sur Google, dans un nouvel onglet.</p>
    </div>
  </dialog>
''')

CONTACT_CONSENTEMENT = ("J’accepte que LOTIER Immobilier utilise ces informations pour me recontacter au sujet de ma demande. "
                        "Elles sont conservées 3 ans au plus et réservées à nos conseillers (voir ")

def contact_dialog(prefix):
    """Fenêtre unique de contact (« Être rappelé » sur une fiche, « Écrire à l'agence » partout) : le JavaScript l'adapte au bouton qui l'ouvre.
    Sans JavaScript, chaque bouton reste un lien ordinaire vers la page Contact."""
    return (f'''  <dialog class="rappel" id="contact-dlg" aria-labelledby="rappel-t" data-endpoint="{e(COLLAB_RAPPEL)}" data-phone="{PHONE_TEL}" data-phone-label="{PHONE_DISPLAY}">
    <form class="rappel-form" novalidate>
      <button type="button" class="rappel-x" data-rappel-close aria-label="Fermer">{CLOSE}</button>
      <h2 id="rappel-t" data-rappel-titre>Être rappelé</h2>
      <p class="muted" data-rappel-intro></p>
      <div class="rappel-grid">
        <label>Prénom<input name="prenom" autocomplete="given-name" required maxlength="60"></label>
        <label>Nom<input name="nom" autocomplete="family-name" required maxlength="80"></label>
        <label><span>Téléphone <span class="muted" data-opt-tel></span></span><input name="telephone" type="tel" inputmode="tel" autocomplete="tel" maxlength="30" placeholder="06 12 34 56 78"></label>
        <label><span>E-mail <span class="muted" data-opt-mail>(facultatif)</span></span><input name="email" type="email" autocomplete="email" maxlength="160"></label>
      </div>
      <label class="rappel-msg"><span>Message <span class="muted" data-opt-msg>(facultatif)</span></span><textarea name="message" rows="4" maxlength="1500"></textarea></label>
      <div class="rappel-piege" aria-hidden="true"><label>Ne pas remplir<input name="site" tabindex="-1" autocomplete="off"></label></div>
      <label class="rappel-ok"><input type="checkbox" name="consentement"><span>{CONTACT_CONSENTEMENT}<a class="text-link" href="{prefix}lotier-rgpd/">notre politique de protection des données</a>).</span></label>
      <p class="rappel-err" role="alert" hidden></p>
      <div class="rappel-act"><button type="submit" class="btn btn-gold btn-lg" data-rappel-envoi>Envoyer</button>
        <a class="btn btn-ghost btn-lg" href="tel:{PHONE_TEL}" data-rappel-appel>{PHONE_DISPLAY}</a></div>
    </form>
    <div class="rappel-fait" hidden><h2>Merci, votre demande est bien reçue.</h2><p data-rappel-merci></p>
      <button type="button" class="btn btn-navy btn-lg" data-rappel-close>Fermer</button></div>
  </dialog>
''')

def chat_widget(prefix):
    # logo LOTIER sur le bouton du chat : image choisie dans Collab (copie locale), sinon le « L » du logo
    ico = f"{prefix}assets/auguste.jpg" if os.path.exists(f"{ROOT}/assets/auguste.jpg") else f"{prefix}assets/lotier-l.png"
    return f'''  <div class="chat" id="chat"{(' data-avatar="' + prefix + 'assets/auguste.jpg"') if os.path.exists(f"{ROOT}/assets/auguste.jpg") else ""} data-prefix="{prefix}" data-endpoint="{CHAT_ENDPOINT}" data-phone="{PHONE_TEL}" data-phone-label="{PHONE_DISPLAY}">
    <button type="button" class="chat-fab" data-chat-open aria-haspopup="dialog" aria-controls="chat-panel" aria-expanded="false">
      <span class="chat-fab-ico"><img src="{ico}" alt="LOTIER Immobilier" width="44" height="44" loading="lazy" decoding="async"><i class="chat-dot" aria-hidden="true"></i></span>
      <span class="chat-fab-txt"><strong>Auguste</strong><small>Assistant LOTIER, 7j/7</small></span>
    </button>
    <section class="chat-panel" id="chat-panel" role="dialog" aria-label="Auguste, assistant LOTIER" hidden>
      <header class="chat-head">
        <span class="chat-ava" data-chat-avatar aria-hidden="true"><img src="{prefix}assets/lotier-l.png" alt="LOTIER Immobilier" width="40" height="40" decoding="async"></span>
        <div><strong>Auguste</strong><span><i class="chat-dot" aria-hidden="true"></i>Assistant LOTIER, disponible 7j/7</span></div>
        <button type="button" class="chat-x" data-chat-close aria-label="Fermer le chat">{CLOSE}</button>
      </header>
      <div class="chat-log" id="chat-log" role="log" aria-live="polite"></div>
      <div class="chat-chips" id="chat-chips"></div>
      <form class="chat-form" id="chat-form" autocomplete="off">
        <label class="sr-only" for="chat-input">Votre message</label>
        <input id="chat-input" type="text" placeholder="Posez votre question" maxlength="400">
        <button type="submit" aria-label="Envoyer">{ARROW}</button>
      </form>
      <p class="chat-foot">Auguste est un assistant automatique ; vos messages sont transmis à LOTIER Immobilier pour vous répondre (<a href="{prefix}lotier-rgpd/">données personnelles</a>). Un conseil personnalisé : <a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a></p>
    </section>
  </div>
'''

# Partenaires affichés dans le bandeau défilant (texte seul : remplacer par les logos officiels fournis par chaque partenaire)
# Partenaires affichés dans le bandeau défilant (logos dans assets/partners/, gris au repos, en couleur au survol)
PARTNERS = [
    ("ANGC, Association nationale des gestionnaires de copropriété", "angc", 224, 96),
    ("ESPI, Former à l'immobilier de demain", "espi", 484, 96),
    ("Banque Dupuy, de Parseval", "banque-dupuy-de-parseval", 296, 96),
    ("La Boîte Immo, webmarketing immobilier", "la-boite-immo", 619, 96),
    ("Assurances Chevalier", "assurances-chevalier", 121, 96),
    ("Bien'ici", "bienici", 457, 96),
    ("Le Figaro", "le-figaro", 701, 96),
    ("Zelok", "zelok", 405, 96),
    ("Leboncoin", "leboncoin", 547, 96),
    ("Mila", "mila", 170, 96),
    ("Allianz", "allianz", 386, 96),
    ("Urbanis", "urbanis", 406, 96),
    ("FMA, Fermetures Menuiseries Audoises", "fma", 227, 96),
]

def partners_strip(prefix=""):
    def one(hidden=False):
        alt = "" if hidden else None
        return "".join(
            f'<li class="pt"><img src="{prefix}assets/partners/{f}.png" alt="{e(n)}" width="{w}" height="{h}" decoding="async"></li>'
            for n, f, w, h in PARTNERS)
    return f'''    <section class="partners" aria-labelledby="t-partners">
      <p class="partners-label" id="t-partners">Nos partenaires</p>
      <div class="marquee">
        <ul class="marquee-track">{one()}</ul>
        <ul class="marquee-track" aria-hidden="true">{one(True)}</ul>
      </div>
    </section>'''

def recruit_banner(prefix):
    return f'''    <section class="rband" aria-labelledby="t-rband">
      <div class="container">
        <div class="rband-box">
          <div class="rband-photo">
            <img src="{prefix}assets/photos/agent.jpg" alt="Photo d'illustration : un agent immobilier remet les clés à un couple" width="1100" height="733" loading="lazy">
            <span class="rband-sticker" aria-hidden="true"><b>75&nbsp;%</b><i>de vos commissions</i></span>
          </div>
          <div class="rband-copy">
            <p class="rband-kicker">Recrutement</p>
            <h2 id="t-rband">Votre patron actuel ne lit pas ce site. <em>Profitez-en.</em></h2>
            <p class="rband-sub">Devenez agent LOTIER et gardez 75&nbsp;% de vos commissions HT. Lui, il garde la machine à café.</p>
            <div class="rband-act">
              <a class="btn btn-white" href="{prefix}rejoindre/">Je change de vie {ARROW}</a>
              <a class="rband-link" href="{prefix}rejoindre/comparatif/">Comparer avant de sauter</a>
            </div>
          </div>
        </div>
      </div>
    </section>'''

def news_items(prefix):
    latest = sorted(ARTICLES, key=lambda x: x["date"], reverse=True)[:3]
    items = [("mylotier", f"{prefix}mylotier/", "Nouveau", "MyLotier, votre espace client", "")]
    items += [(a["slug"], f"{prefix}blog/{a['slug']}.html", a["cat"], a["title"], fr_date(a["date"])) for a in latest]
    return "".join(f'<li><a href="{u}" data-news-id="{i}"><span class="news-tag">{e(t)}</span><span class="news-title">{e(ti)}</span>' + (f'<span class="news-date">{d}</span>' if d else "") + "</a></li>" for i, u, t, ti, d in items)

def agences_dialog():
    cards = ""
    for o in OFFICES:
        place = o.get("place", o["city"])
        addr = f'{e(o["addr"])}, {o["zip"]} {e(place)}' if o["addr"] else f'[ADRESSE À COMPLÉTER], {o["zip"]} {e(place)}'
        tag = f'<span class="of-tag">{e(o["tag"])}</span>' if o["tag"] else ""
        route = ""
        if o["addr"]:
            q = (o["addr"] + " " + o["zip"] + " " + place).replace(" ", "+")
            route = f'<a class="of-link" href="https://www.google.com/maps/search/?api=1&amp;query={q}" target="_blank" rel="noopener">Itinéraire</a>'
        cards += f'<li class="office"><div><strong>{e(o["city"])}</strong>{tag}</div><address>LOTIER Immobilier<br>{addr}</address><div class="of-acts"><a class="of-link" href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a>{route}</div></li>'
    return f'''  <dialog class="agences" id="agences-dialog" aria-labelledby="agences-title">
    <div class="agences-box">
      <button type="button" class="dlg-close" data-close-agences aria-label="Fermer">{CLOSE}</button>
      <h2 id="agences-title">Nos agences</h2>
      <p class="muted">Trois espaces géographiques, des équipes réactives en Languedoc.</p>
      <ul class="offices">{cards}</ul>
    </div>
  </dialog>'''

# Boutons d'action adaptés à la page : (libellé, ancre de l'accueil, titre du bandeau du pied de page)
CTA_KINDS = {
    "vendre": ("Estimer mon bien", "#estimer", "Un projet de vente&nbsp;?"),
    "acheter": ("Recevoir des offres", "#contact", "Un projet d'achat&nbsp;?"),
    "bailleur": ("Confier mon bien", "#contact", "Un bien à louer&nbsp;?"),
    "locataire": ("Trouver un logement", "#contact", "Vous cherchez un logement&nbsp;?"),
    "syndic": ("Contacter le syndic", "#contact", "Une question sur votre copropriété&nbsp;?"),
    "agence": ("Contacter l'agence", "#contact", "Une question&nbsp;? Parlons-en."),
}

def cta_for(prefix, kind, city=None):
    """Bouton principal (en-tête, bas de page, barre mobile) selon le thème de la page."""
    if kind == "ville":
        return ("Contacter l'agence", f"{prefix}index.html#contact", f"Un projet à {city}&nbsp;?")
    label, frag, title = CTA_KINDS[kind]
    return (label, f"{prefix}index.html{frag}", title)

# Bandeau du concours de Noël (page /jeu/), affiché sur tout le site jusqu'à la fin des votes. Dates officielles du concours.
CONCOURS_FIN_DEPOTS, CONCOURS_FIN_VOTES = datetime.date(2026, 12, 14), datetime.date(2027, 1, 6)
def bandeau_concours(prefix):
    jour = datetime.date.today()
    if jour > CONCOURS_FIN_VOTES: return ""
    if jour <= CONCOURS_FIN_DEPOTS: texte, bouton = "dessine la maison du Père Noël et tente de gagner un bon cadeau", "Participer"
    else: texte, bouton = "votez pour votre dessin préféré jusqu’au 6 janvier", "Voter"
    return f'''  <a class="bandeau-jeu" href="{prefix}jeu/"><span><b>Concours de Noël</b><span class="bj-txt"> : {texte}</span></span><span class="bj-btn">{bouton} {ARROW}</span></a>\n'''

def concours_actif(): return datetime.date.today() <= CONCOURS_FIN_VOTES

_OG_TAILLES = {}
def og_taille(chemin):
    """Largeur et hauteur de l'image de partage : les réseaux sociaux affichent l'aperçu sans attendre le téléchargement."""
    if chemin not in _OG_TAILLES:
        try:
            with Image.open(f"{ROOT}/{chemin}") as im: _OG_TAILLES[chemin] = (im.width, im.height)
        except Exception: _OG_TAILLES[chemin] = None
    t = _OG_TAILLES[chemin]
    return f'  <meta property="og:image:width" content="{t[0]}">\n  <meta property="og:image:height" content="{t[1]}">\n' if t else ""

def header(prefix, home=False, cta=None):
    def a(frag): return frag if home else f"{prefix}index.html{frag}"
    cta_label, cta_href = cta[:2] if cta else ("Estimer mon bien", a("#estimer"))
    return bandeau_concours(prefix) + f'''  <div class="topbar">
    <div class="container">
      <span class="tb-l"><span class="tb-txt">Agence indépendante en Occitanie</span><a class="tb-rate" href="{e(AVIS['lire'])}" target="_blank" rel="noopener noreferrer" data-avis-open aria-haspopup="dialog" aria-controls="avis-dlg" aria-label="{AVIS['note']}/5 sur Google : voir les avis ou laisser un avis"><span class="stars" aria-hidden="true">★★★★★</span> <b>{AVIS['note']}/5</b> <span class="tb-g">sur Google</span></a></span>
      <div class="tb-r">
        <a class="tb-btn tb-agents" href="{prefix}nos-agents/">{USERS}Nos agents</a>
        <button type="button" class="tb-btn" data-open-agences aria-haspopup="dialog" aria-controls="agences-dialog">{PIN}Nos agences</button>
        <a class="tb-my" href="{prefix}mylotier/">Espace client MyLotier</a>
      </div>
    </div>
  </div>

  <header class="site-header">
    <div class="container">
      <a class="logo" href="{a("#top") if home else prefix + "index.html"}" aria-label="LOTIER Immobilier, accueil">{LOGO_FN(prefix)}</a>
      <button type="button" class="nav-toggle" aria-expanded="false" aria-controls="nav" aria-label="Ouvrir le menu">{MENU}</button>
      <nav class="site-nav" id="nav" aria-label="Navigation principale">
        <a href="{prefix}vente/">Vente</a>
        <a href="{prefix}location/">Location</a>
        <a href="{prefix}syndic/">Syndic</a>
        <a href="{prefix}nos-annonces/">Annonces</a>
        <a href="{a("#villes")}">Villes</a>
        <div class="nav-group">
          <a class="nav-parent" href="{a("#conseils")}" aria-haspopup="true">Conseils <svg viewBox="0 0 12 12" width="10" height="10" aria-hidden="true"><path d="M2 4.2 6 8l4-3.8" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg></a>
          <div class="nav-sub">
            <a href="{blog_index(prefix)}">Blog</a>
            <a href="{prefix}guides/">Guides</a>
            <a href="{prefix}boite-a-outils/">Outils</a>
          </div>
        </div>
        <a class="nav-my" href="{prefix}mylotier/">Espace client MyLotier</a>
        <div class="bell-wrap">
          <button type="button" class="bell" data-bell aria-haspopup="true" aria-expanded="false" aria-controls="news-panel" aria-label="Nouveautés"><span class="bell-ico">{BELL}</span><span class="bell-badge" data-bell-badge hidden></span><span class="bell-txt">Nouveautés</span></button>
          <div class="news-panel" id="news-panel" role="region" aria-label="Nouveautés" hidden>
            <p class="news-head">Nouveautés</p>
            <ul>{news_items(prefix)}</ul>
            <a class="news-all" href="{blog_index(prefix)}">Tous les articles du blog</a>
          </div>
        </div>
        <a class="btn btn-gold btn-header mag" href="{cta_href}">{cta_label} {ARROW}</a>
      </nav>
    </div>
  </header>
{agences_dialog()}
'''

def footer(prefix, home=False, cta=None):
    def a(frag): return frag if home else f"{prefix}index.html{frag}"
    cta_label, cta_href = cta[:2] if cta else ("Estimer mon bien", a("#estimer"))
    cities = "".join(f'<a href="{city_url(prefix, c)}">Immobilier à {c["name"]}</a>' for c in CITIES)
    ico = {"Facebook": '<path d="M14 8h3V4h-3a4 4 0 0 0-4 4v2H7v4h3v7h4v-7h3l1-4h-4V8z"/>', "Instagram": '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r=".6"/>'}
    SOC_ICONS = {
        "Facebook": '<svg viewBox="0 0 24 24" aria-hidden="true"><rect width="24" height="24" rx="5" fill="#1877F2"/><path fill="#fff" d="M16.6 24v-8.8h2.9l.5-3.5h-3.4V9.5c0-1 .3-1.7 1.7-1.7H20V4.7c-.3 0-1.4-.2-2.6-.2-2.6 0-4.3 1.6-4.3 4.4v2.8h-3v3.5h3V24z"/></svg>',
        "X": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M18.2 2.5h3.3l-7.2 8.2 8.5 11.3h-6.7l-5.2-6.8-6 6.8H1.6l7.7-8.8L1.2 2.5H8l4.7 6.2zm-1.2 17.5h1.8L7 4.4H5.1z"/></svg>',
        "LinkedIn": '<svg viewBox="0 0 24 24" aria-hidden="true"><rect width="24" height="24" rx="4" fill="#0A66C2"/><path fill="#fff" d="M4.6 9.3h3v9.6h-3zM6.1 4.6a1.7 1.7 0 1 1 0 3.4 1.7 1.7 0 0 1 0-3.4M9.6 9.3h2.9v1.3c.4-.8 1.4-1.5 2.9-1.5 3 0 3.6 2 3.6 4.5v5.3h-3V14c0-1.1 0-2.5-1.5-2.5s-1.8 1.2-1.8 2.4v5h-3z"/></svg>',
        "YouTube": '<svg viewBox="0 0 24 24" aria-hidden="true"><rect y="3.5" width="24" height="17" rx="5" fill="#FF0000"/><path fill="#fff" d="M9.8 8.6v6.8l5.9-3.4z"/></svg>',
        "Instagram": '<svg viewBox="0 0 24 24" aria-hidden="true"><defs><linearGradient id="ig-g" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="#FEDA75"/><stop offset=".35" stop-color="#FA7E1E"/><stop offset=".6" stop-color="#D62976"/><stop offset=".85" stop-color="#962FBF"/><stop offset="1" stop-color="#4F5BD5"/></linearGradient></defs><rect x="2.5" y="2.5" width="19" height="19" rx="5.5" fill="none" stroke="url(#ig-g)" stroke-width="2.2"/><circle cx="12" cy="12" r="4.2" fill="none" stroke="url(#ig-g)" stroke-width="2.2"/><circle cx="17.3" cy="6.7" r="1.3" fill="#D62976"/></svg>',
    }
    soc_items = ""
    for n, u in SOCIAL.items():
        if u:
            soc_items += f'<a class="soc-link" href="{u}" target="_blank" rel="noopener me">{SOC_ICONS[n]}<span>{n}</span></a>'
        elif SOCIAL_SHOW_EMPTY:
            soc_items += f'<span class="soc-link soc-off" title="Lien bientôt disponible">{SOC_ICONS[n]}<span>{n}</span></span>'
    soc_nav = f'<nav aria-label="Réseaux sociaux"><h2>Nous suivre</h2>{soc_items}</nav>' if soc_items else ""
    cta_title = cta[2] if cta and len(cta) > 2 else ("Prêt à nous rejoindre&nbsp;?" if cta else "Un projet immobilier&nbsp;?")
    home_href = a("#top") if home else prefix + "index.html"
    concours_lien = f'          <a href="{prefix}jeu/">Concours de Noël</a>\n' if concours_actif() else ""
    return f'''  <footer class="footer">
    <div class="container">
      <div class="glass footer-cta">
        <div><strong>{cta_title}</strong><span>Un conseiller vous répond sous 24&nbsp;h, sans engagement.</span></div>
        <div class="footer-cta-btns"><a class="btn btn-primary" href="{cta_href}">{cta_label}</a><a class="btn btn-ghost" href="tel:{PHONE_TEL}">{PH}{PHONE_DISPLAY}</a></div>
      </div>
      <div class="footer-grid">
        <div class="f-brand">
          <a class="logo" href="{home_href}" aria-label="LOTIER Immobilier, accueil">{LOGO_FN(prefix)}</a>
          <p>Agence immobilière hybride : l'expertise locale d'une agence, la souplesse d'un réseau d'agents.</p>
          <address>40 rue Française, 1er étage<br>34500 Béziers<br><a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a></address>
        </div>
        <nav aria-label="Nos villes"><h2>Nos villes</h2>{cities}</nav>
        <nav aria-label="Notre site"><h2>Notre site</h2>
          <a href="{prefix}a-propos/">À propos</a>
{concours_lien}          <a href="{prefix}notre-service/">Notre service</a>
          <a href="{prefix}plan-du-site.html">Plan du site</a>
          <a href="{prefix}mentions-legales/">Mentions légales</a>
          <a href="{prefix}lotier-rgpd/">Politique de protection des données</a>
          <a href="{prefix}cookies/">Cookies et traceurs</a>
          <a href="{prefix}nos-honoraires/">Nos honoraires</a>
          <a href="{prefix}accessibilite/">Déclaration d'accessibilité</a>
        </nav>
        <nav aria-label="Infos utiles"><h2>Infos utiles</h2>
          <a href="{prefix}contact/">Nous contacter</a>
          <a href="{prefix}prix-immobilier/">Prix de l'immobilier</a>
          <a href="{prefix}guides/">Guides pratiques</a>
          <a href="{prefix}boite-a-outils/">Boîte à outils</a>
          <a href="{prefix}simulateur-pret-immobilier/">Simulateur de prêt</a>
          <a href="{prefix}nos-agents/">Nos agents</a>{(chr(10) + '          <a href="' + prefix + 'sites-partenaires/">Sites partenaires</a>') if os.path.exists(f"{ROOT}/data/partenaires.json") else ""}{(chr(10) + '          <a href="' + prefix + 'equipe/">L’équipe</a>') if EQUIPE else ""}
          <button type="button" class="foot-link" data-open-agences aria-haspopup="dialog" aria-controls="agences-dialog">Trouver une agence</button>
          <a href="{a("#estimer")}">Estimer mon bien</a>
          <a href="{prefix}nos-annonces/">Nos annonces</a>
          <a href="{blog_index(prefix)}">Actualités et conseils</a>
          <a href="{a("#conseils")}">Questions fréquentes</a>
          <a href="{prefix}rejoindre/">Devenir agent</a>
          <a href="{prefix}rejoindre/comparatif/">Réseau, agence ou LOTIER&nbsp;?</a>
          <a href="{prefix}mylotier/">Espace client MyLotier</a>
        </nav>
        {soc_nav}
      </div>
      <div class="footer-bottom">
        <p class="footer-line">SARL LOTIER, SIRET 452 117 294 00044. Carte professionnelle CPI3401 2016 000 014 824. Garantie financière : SOCAF, n° 105 708 080.</p>
        <p class="footer-line">© 2026 LOTIER Immobilier. Photos d'illustration : <a href="https://www.pexels.com/">Pexels</a>.
        <a class="f-lock" href="{COLLAB_LOGIN}" target="_blank" rel="noopener noreferrer nofollow" title="Accès équipe LOTIER" aria-label="Accès équipe LOTIER : connexion à Collab avec e-mail et mot de passe (nouvel onglet)"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/></svg></a>
        <a class="to-top" href="#top" aria-label="Retour en haut"><svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 19V5M5 12l7-7 7 7"/></svg></a></p>
      </div>
    </div>
  </footer>

  <div class="mbar">
    <a class="a1" href="tel:{PHONE_TEL}">{PH}Appeler</a>
    <a class="a2" href="{cta_href}">{cta_label}</a>
  </div>
'''


# ---------- Langues : drapeaux discrets dans la barre du haut ----------
PAGES_LANGUES = [  # (français, anglais, espagnol) : chemins depuis la racine du site
    ("", "en/", "es/"), ("vente/", "en/sale/", "es/venta/"), ("location/", "en/rental/", "es/alquiler/"),
    ("syndic/", "en/condo-management/", "es/administracion-de-fincas/"), ("nos-honoraires/", "en/fees/", "es/honorarios/"),
    ("contact/", "en/contact/", "es/contacto/"), ("nos-annonces/", "en/listings/", "es/anuncios/")]
_FLAGS = {
    "fr": '<svg viewBox="0 0 3 2" width="20" height="14" aria-hidden="true" focusable="false"><path fill="#ED2939" d="M0 0h3v2H0z"/><path fill="#fff" d="M0 0h2v2H0z"/><path fill="#002395" d="M0 0h1v2H0z"/></svg>',
    "en": '<svg viewBox="0 0 60 40" width="20" height="14" aria-hidden="true" focusable="false"><path fill="#012169" d="M0 0h60v40H0z"/><path stroke="#fff" stroke-width="8" d="M0 0l60 40M60 0L0 40"/><path stroke="#C8102E" stroke-width="4" d="M0 0l60 40M60 0L0 40"/><path stroke="#fff" stroke-width="13" d="M30 0v40M0 20h60"/><path stroke="#C8102E" stroke-width="8" d="M30 0v40M0 20h60"/></svg>',
    "es": '<svg viewBox="0 0 3 2" width="20" height="14" aria-hidden="true" focusable="false"><path fill="#AA151B" d="M0 0h3v2H0z"/><path fill="#F1BF00" d="M0 .5h3v1H0z"/></svg>',
}
_LANG_NOMS = {"fr": "Français", "en": "English", "es": "Español"}

def alternates_langues(path):
    """Balises hreflang des pages françaises traduites : réciproques de celles des pages anglaises et espagnoles (sinon Google les ignore)."""
    for fr, en, es in PAGES_LANGUES:
        if path == fr: return [("fr", f"{SITE}/{fr}"), ("en", f"{SITE}/{en}"), ("es", f"{SITE}/{es}"), ("x-default", f"{SITE}/{fr}")]
    return None

def liens_directs(page):
    """« …/index.html » répond par une redirection : les liens internes visent directement l'adresse du dossier."""
    return re.sub(r'href="((?:\.\./)*(?:[a-z0-9-]+/)*)index\.html(?=["#?])', lambda m: f'href="{m.group(1) or "./"}', page)

def cibles_langues(path, lang="fr", alternates=None):
    """Page équivalente dans chaque langue : {code: chemin depuis la racine}. À défaut de traduction, l'accueil de la langue."""
    for row in PAGES_LANGUES:
        if path in row: return dict(zip(("fr", "en", "es"), row))
    alt = {h: u[len(SITE) + 1:] for h, u in (alternates or []) if u.startswith(SITE + "/") and h in ("fr", "en", "es")}
    m = re.match(r"^(?:(?:en|es)/)?annonces/([^/]+)/$", path)
    if m:
        out = {"fr": f"annonces/{m.group(1)}/", "en": "en/listings/", "es": "es/anuncios/"}
        out.update({k: v for k, v in alt.items() if k in out})
        return out
    out = {"fr": "", "en": "en/", "es": "es/"}
    out[lang] = path
    if lang != "fr": out["fr"] = ""
    else: out["fr"] = path
    return out

def selecteur_langues(prefix, path, lang="fr", alternates=None):
    cibles = cibles_langues(path, lang, alternates)
    items = ""
    for code in ("fr", "en", "es"):
        cur = ' aria-current="true"' if code == lang else ""
        items += f'<a class="lg-flag" lang="{code}" hreflang="{code}" href="{prefix}{cibles[code]}" title="{_LANG_NOMS[code]}"{cur}>{_FLAGS[code]}<span class="sr-only">{_LANG_NOMS[code]}</span></a>'
    return f'<nav class="lg-switch" aria-label="Langue / Language / Idioma">{items}</nav>'

def shell(prefix, title, desc, path, body, jsonld, og_image, og_type="website", home=False, robots="index, follow, max-image-preview:large, max-snippet:-1", cta=None, banner=False, kind=None, city=None, lang="fr", alternates=None, header_html=None, footer_html=None, widgets=True):
    if cta is None and not home:
        cta = cta_for(prefix, kind or "agence", city)
    canonical = f"{SITE}/{path}" if path else f"{SITE}/"
    md_alt = ""
    if "noindex" not in robots and not path.startswith(("mylotier", "404")):
        md_path = "index.md" if not path else (path + "index.md" if path.endswith("/") else (path[:-5] + ".md" if path.endswith(".html") else ""))
        if md_path:
            md_alt = f'  <link rel="alternate" type="text/markdown" href="{SITE}/{md_path}">\n'
    if alternates is None and lang == "fr" and "noindex" not in robots: alternates_liens = alternates_langues(path)
    else: alternates_liens = alternates
    alt_links = "".join(f'  <link rel="alternate" hreflang="{h}" href="{u}">\n' for h, u in (alternates_liens or []))
    ld = "".join(f'  <script type="application/ld+json">\n{json.dumps(j, ensure_ascii=False, indent=2)}\n  </script>\n' for j in jsonld)
    page = f'''<!doctype html>
<html lang="{lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(title)}</title>
  <meta name="description" content="{e(desc)}">
  <meta name="theme-color" content="#ffffff">
  <meta name="robots" content="{robots}">
  <link rel="canonical" href="{canonical}">
{alt_links}{md_alt}  <meta property="og:type" content="{og_type}">
  <meta property="og:locale" content="{ {"fr": "fr_FR", "en": "en_GB", "es": "es_ES"}[lang] }">
  <meta property="og:site_name" content="LOTIER Immobilier">
  <meta property="og:title" content="{e(title)}">
  <meta property="og:description" content="{e(desc)}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="{SITE}/{og_image}">
{og_taille(og_image)}  <meta name="twitter:card" content="summary_large_image">
  <link rel="icon" type="image/png" href="{prefix}assets/favicon.png">
  <link rel="manifest" href="{prefix}site.webmanifest">
  <link rel="ai-catalog" href="/.well-known/ai-catalog.json">
  <link rel="apple-touch-icon" href="{prefix}assets/favicon.png">
  <link rel="preload" href="{prefix}assets/fonts/dm-sans-latin.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="{prefix}css/styles.min.css?v={V_CSS}">
  <meta name="google-adsense-account" content="ca-pub-7116195042010490">
{ld}</head>
<body id="top">
  <a class="skip-link" href="#contenu">Aller au contenu</a>

{header_html if header_html is not None else header(prefix, home, cta).replace('<div class="tb-r">', '<div class="tb-r">' + selecteur_langues(prefix, path, lang, alternates), 1)}
  <main id="contenu">
{body}
{recruit_banner(prefix) if banner else ''}
  </main>

{footer_html if footer_html is not None else footer(prefix, home, cta)}
{(chat_widget(prefix) + chr(10) + contact_dialog(prefix) + avis_dialog()) if widgets else ""}  <script src="{prefix}js/main.min.js?v={V_JS}"></script>
</body>
</html>
'''
    page = page.replace("Nîmes, Avignon, Narbonne", "Nîmes, Narbonne")      # présentation type de l'agence recopiée dans d'anciennes annonces : Avignon n'est plus desservie
    head, sep, rest = page.partition("</head>")
    rest = rest.replace(" ?", "&nbsp;?")
    return head + sep + liens_directs(rest)

AGENCE_LD = {
    "@type": ["RealEstateAgent", "LocalBusiness"], "sameAs": [u for u in SOCIAL.values() if u] + FICHE_GOOGLE, "@id": SITE + "/#agence", "name": "LOTIER Immobilier", "legalName": "SARL LOTIER",
    "alternateName": "LOTIER", "url": SITE + "/", "logo": SITE + "/assets/lotier-logo.png", "image": SITE + "/assets/og-lotier.jpg",
    "telephone": PHONE_TEL, "email": "contact@lotier-immobilier.com", "foundingDate": "2018", "slogan": "Votre bien, notre métier.",
    "vatID": "FR21452117294",
    "identifier": [{"@type": "PropertyValue", "propertyID": "SIRET", "value": "45211729400044"}, {"@type": "PropertyValue", "propertyID": "RCS", "value": "Béziers 452 117 294"}],
    "address": {"@type": "PostalAddress", "streetAddress": "40 rue Française, 1er étage", "postalCode": "34500", "addressLocality": "Béziers", "addressRegion": "Occitanie", "addressCountry": "FR"},
    "contactPoint": [{"@type": "ContactPoint", "contactType": "customer service", "telephone": PHONE_TEL, "email": "contact@lotier-immobilier.com", "availableLanguage": ["fr"], "areaServed": "FR"}],
    "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Services de LOTIER Immobilier", "itemListElement": [
        {"@type": "Offer", "itemOffered": {"@type": "Service", "name": "Vente immobilière", "url": SITE + "/vente/"}},
        {"@type": "Offer", "itemOffered": {"@type": "Service", "name": "Location et gestion locative", "url": SITE + "/location/"}},
        {"@type": "Offer", "itemOffered": {"@type": "Service", "name": "Syndic de copropriété", "url": SITE + "/syndic/"}}]},
}


def office_nodes():
    """Une fiche par agence (Béziers, Montpellier, Nîmes), rattachée à l'agence principale."""
    out = []
    for o in OFFICES:
        slug = o["city"].lower().replace("î", "i").replace("é", "e")
        node = {"@type": "RealEstateAgent", "@id": f"{SITE}/#agence-{slug}", "name": f"LOTIER Immobilier {o['city']}",
                "parentOrganization": {"@id": SITE + "/#agence"}, "url": SITE + "/", "telephone": PHONE_TEL,
                "address": {"@type": "PostalAddress", "streetAddress": o["addr"], "postalCode": o["zip"], "addressLocality": o.get("place", o["city"]), "addressCountry": "FR"}}
        if o["tag"] != "Siège": node["description"] = f"Agence de {o['city']}, ouverte sur rendez-vous."
        out.append(node)
    return out

def breadcrumb_ld(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(items)]}

def card_article(prefix, a, cls="blog-card"):
    return f'''<article class="{cls}" data-cat="{e(a["cat"])}">
            <a class="ph" href="{art_url(prefix, a)}" tabindex="-1" aria-hidden="true">{img(prefix, a["photo"], a["alt"], larg=400)}</a>
            <div class="blog-card-body">
              <div class="pm"><b>{e(a["cat"])}</b><time datetime="{a["date"].isoformat()}">{fr_date(a["date"])}</time><span>{a["min"]} min</span></div>
              <h3><a href="{art_url(prefix, a)}">{e(a["title"])}</a></h3>
              <p>{e(a["desc"])}</p>
            </div>
          </article>'''


# ---------- Annonces (lues dans l'export Hektor par scripts/sync_annonces_export.py) ----------
_ANNONCES = None
def load_annonces():
    global _ANNONCES
    p = f"{ROOT}/data/annonces.json"
    if not os.path.exists(p): return []
    if _ANNONCES is None: _ANNONCES = [remettre_au_propre(corriger_transaction(a)) for a in json.load(open(p, encoding="utf-8")).get("annonces", [])]
    return list(_ANNONCES)

_LOGEMENTS = ("appartement", "maison/villa", "maison", "villa", "immeuble")
_FAUTES_SECTEUR = (("accés", "accès"), ("Accés", "Accès"), ("autroutes", "autoroutes"), ("Coeur", "Cœur"), ("coeur", "cœur"), ("Allée Paul Riquet", "allées Paul Riquet"), ("Jardin des poètes", "Plateau des Poètes"),
                   ("Champs de mars", "Champ de Mars"), ("et Mairie", "et mairie"), ("centre ville", "centre-ville"), ("Centre ville", "Centre-ville"))
def _secteur_propre(v):
    """Champ « Secteur » saisi par l'agent : fautes courantes corrigées, capitales adoucies ; \"\" si la valeur ne dit rien (« oui », « ville », « bus »)."""
    v = re.sub(r"\s+", " ", v or "").strip().rstrip(".").strip()
    if v.lower() in ("", "oui", "non", "ville", "localité", "centre", "bus", "tram", "tram et bus", "bus et tram"): return ""
    if v.isupper(): v = ", ".join(v.lower().replace("ecoles", "écoles").split(" ")) if set(v.lower().split(" ")) <= {"ecoles", "commerces", "bus", "tram", "gare"} else v.capitalize()
    for a, b in _FAUTES_SECTEUR: v = v.replace(a, b)
    return v
def remettre_au_propre(a):
    """Caractéristiques d'une annonce prêtes à être affichées : valeurs impossibles ou vides de sens écartées, libellés exacts, nombre de salles d'eau et de bain.
    Le fichier source n'est pas modifié ; les valeurs d'origine restent dans a["_source"] (elles servent à dater les vrais changements)."""
    v = {}
    for b in a.get("blocs") or []:
        for k, val in b["lignes"]: v.setdefault(k, val)
    source, typ = a.get("blocs") or [], (v.get("Type de bien") or "").strip()
    titre = (a.get("titre") or "").lower()
    if not typ: typ = "Parking/box" if re.match(r"\W*box\b", titre) else "Local" if "murs commerciaux" in titre else ""      # type oublié dans la fiche, écrit dans le titre
    elif typ == "Appartement" and re.search(r"(?i)actuellement exploité et aménagé en (?:restaurant|commerce|bureaux)", a.get("description_html") or ""): typ = "Local"
    if typ and not v.get("Type de bien") and source:
        i = next((n for n, b in enumerate(source) if b["titre"] == "Caractéristiques"), 0)
        source = [dict(b, lignes=[["Type de bien", typ]] + b["lignes"]) if n == i else b for n, b in enumerate(source)]
    brut = typ.lower()
    blocs = []
    for b in source:
        lignes = []
        for k, val in b["lignes"]:
            if k == "Type de bien": val = typ
            if k == "Surface habitable" and brut not in _LOGEMENTS: k = "Surface du terrain" if brut == "terrain" else "Surface"
            elif k in ("Étage", "Nombre d'étages") and brut in ("maison/villa", "maison", "villa", "immeuble", "terrain"): continue      # un immeuble n'est pas « au 3e étage »
            elif k == "Année de construction" and not 1500 <= int(re.sub(r"\D", "", val) or 0) <= 2035: continue
            elif k == "Secteur":
                val = _secteur_propre(val)
                if not val: continue
            elif k == "Exposition" and len(val.split()) == 2 and set(val.split()) in ({"Nord", "Sud"}, {"Est", "Ouest"}): val = val.split()[0] + " et " + val.split()[1].lower()
            elif k == "Exposition": val = val.replace(" ", "-") if len(val.split()) == 2 else val
            elif k == "Meublé" and a.get("type") == "vente": continue      # cuisine équipée ou mobilier témoin : la vente porte sur le logement nu, sauf si le texte le dit
            lignes.append([k, val])
        if lignes: blocs.append(dict(b, lignes=lignes))
    n = lambda k: int(re.sub(r"\D", "", v.get(k) or "") or 0)
    eau, bain = n("Salles d'eau"), n("Salles de bain")
    if eau == 1 and bain == 1:      # une seule pièce est souvent saisie dans les deux champs : le texte doit citer les deux
        t = html.unescape(re.sub(r"<[^>]+>", " ", a.get("description_html") or "")).lower().replace("’", "'")
        sdb = 2 if re.search(r"salles? d'eau", t) and re.search(r"salles? de bains?", t) else 1
    else: sdb = eau + bain or a.get("sdb")
    en = dict(a.get("energie") or {})
    m = re.search(r"(\d{4})", str(en.get("prix_energies") or ""))
    if m and int(m.group(1)) < 2015: en.pop("prix_energies")      # « indexés au 01/01/2000 » : date de remplissage du logiciel, pas du diagnostic
    ag = a.get("agent") or {}
    if (ag.get("email") or "").strip().lower() in _noms_agents(): ag = dict(ag, nom=_noms_agents()[ag["email"].strip().lower()])      # « Elodie » saisi sans accent
    return dict(a, blocs=blocs, sdb=sdb or None, energie=en or None, agent=ag or a.get("agent"), _source={"sdb": a.get("sdb"), "blocs": a.get("blocs"), "energie": a.get("energie")})

_NOMS_AGENTS = None
def _noms_agents():
    """{courriel: « Élodie Chardot »} d'après data/agents.json."""
    global _NOMS_AGENTS
    if _NOMS_AGENTS is None:
        try: _NOMS_AGENTS = {x["email"].strip().lower(): f'{x["prenom"]} {x["nom"]}' for x in json.load(open(f"{ROOT}/data/agents.json", encoding="utf-8"))["agents"] if x.get("email")}
        except (OSError, ValueError, KeyError): _NOMS_AGENTS = {}
    return _NOMS_AGENTS

def corriger_transaction(a):
    """Location saisie « vente » dans le logiciel de l'agence : la référence (…LCO, …LAP : « L » = location) et un prix de vente impossible
    (moins de 1 000 €) concordent. L'annonce est présentée en location ; le montant, non confirmé comme loyer, n'est pas publié. Le fichier source n'est pas modifié."""
    if a.get("type") == "vente" and 0 < (a.get("prix") or 0) < 1000 and re.search(r"^\d+_[A-Z]{2}L[A-Z]{2}\d", a.get("reference") or ""):
        a = dict(a, type="location", prix=None, blocs=[b for b in a.get("blocs") or [] if b.get("titre") != "Informations financières"])
    return a

VILLES_SIEGE = ["beziers", "montpellier", "nimes", "carcassonne"]      # villes mises en avant dans les liens vers les services
PAGE_PRO = "locaux-commerciaux"      # /nos-annonces/locaux-commerciaux/ (build_villes_annonces.py)
def annonces_pro(seuil=3):
    """Locaux commerciaux, bureaux et fonds de commerce en cours ; liste vide sous le seuil (la page n'est alors pas créée)."""
    lst = [x for x in load_annonces() if x.get("description_html") is not None and x.get("ville") and categorie_bien(x) == "commerce"]
    return lst if len(lst) >= seuil else []

def liens_metiers(prefix, themes, villes=(), sombre=False):
    """Paragraphe de liens vers les pages de service (themes : « gestion », « estimation », « syndic », « prix »), par ville si elle est connue, sinon vers la page générale."""
    out = []
    for t in themes:
        vs = [v for v in villes if v in PRO_VILLES and (t != "syndic" or PRO_VILLES[v])]
        for v in vs:
            nom = CITY_BY_KEY[v]["name"]
            ch, tx = {"gestion": (f"gestion-locative/{v}/", f"Gestion locative à {nom} : tarifs"), "estimation": (f"estimation-immobiliere/{v}/", f"Faire estimer mon bien à {nom}"),
                      "syndic": (f"syndic/{v}/", f"Devis de syndic à {nom}"), "prix": (f"prix-immobilier/{v}/", f"Prix de l'immobilier à {nom}")}[t]
            out.append((ch, tx))
        if not vs:
            out.append({"gestion": ("location/#t-hon", "Nos formules de gestion locative"), "estimation": ("vente/", "Faire estimer et vendre mon bien"),
                        "syndic": ("syndic/", "Notre service de syndic de copropriété"), "prix": ("prix-immobilier/", "Prix de l'immobilier par commune")}[t])
    st = ' style="color:#0f2744"' if sombre else ""      # sur fond doré : liens bleu nuit, lisibles
    return '<p class="city-link">' + " · ".join(f'<a class="text-link"{st} href="{prefix}{c}">{e(x)}</a>' for c, x in out) + "</p>" if out else ""

def cle_ville(v):
    """« Villeneuve-lès-Béziers » -> « villeneuve-les-beziers »."""
    import unicodedata
    return re.sub(r"[^a-z0-9]+", "-", "".join(c for c in unicodedata.normalize("NFD", (v or "").lower()) if unicodedata.category(c) != "Mn")).strip("-")

try: GEO = json.load(open(f"{ROOT}/data/communes-geo.json", encoding="utf-8"))["communes"]
except (OSError, ValueError): GEO = {}
def geo(ville, dep=""):
    """[nom, codes postaux, latitude, longitude] d'une commune de l'Aude, du Gard ou de l'Hérault, avec son département en dernier ; None si elle est inconnue
    ou si plusieurs départements ont une commune de ce nom et que le département n'est pas donné."""
    k = cle_ville(ville)
    trouve = [(d, GEO[f"{d}-{k}"]) for d in ((dep,) if dep else ("11", "30", "34")) if f"{d}-{k}" in GEO]
    return trouve[0][1] + [trouve[0][0]] if len(trouve) == 1 else None

def distance_km(g1, g2):
    """Distance à vol d'oiseau, en kilomètres, entre deux communes rendues par geo()."""
    import math
    la1, lo1, la2, lo2 = (math.radians(x) for x in (g1[2], g1[3], g2[2], g2[3]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 12742 * math.asin(math.sqrt(h))

def _page_annonces_existe(slug): return os.path.exists(f"{ROOT}/nos-annonces/{slug}/index.html")

import functools as _ft
@_ft.lru_cache(maxsize=None)
def pages_ville_annonces(seuil=3):
    """Pages « biens à vendre / à louer à <ville> » : une par ville et par type de transaction qui compte au moins `seuil` annonces.
    Une page déjà publiée est gardée tant qu'il reste une annonce : son adresse ne disparaît pas à chaque vente.
    Rend une liste de dicts {slug, ville, type, annonces}, de la plus fournie à la moins fournie."""
    import collections
    groupes = collections.defaultdict(list)
    for x in load_annonces():
        if x.get("description_html") is not None and x.get("ville"): groupes[(x["ville"], x["type"])].append(x)
    out = []
    for (ville, typ), lst in groupes.items():
        slug = ("vente-" if typ == "vente" else "location-") + cle_ville(ville)
        if len(lst) >= seuil or _page_annonces_existe(slug): out.append({"slug": slug, "ville": ville, "type": typ, "annonces": lst})
    return sorted(out, key=lambda g: (-len(g["annonces"]), g["slug"]))

# Types de bien qui ont leur page par ville : clé de categorie_bien -> (singulier, pluriel, genre)
TYPES_PAGES = {"maison": ("maison", "maisons", "f"), "appartement": ("appartement", "appartements", "m"), "immeuble": ("immeuble", "immeubles", "m"), "terrain": ("terrain", "terrains", "m")}
RAYON_VOISINS = 22      # km à vol d'oiseau : communes voisines présentées avec celles de la ville
@_ft.lru_cache(maxsize=None)
def pages_type_annonces(seuil=3):
    """Pages « maisons à vendre à Capendu », « appartements à vendre à Nîmes », « maisons à vendre près de Carcassonne »… : /nos-annonces/<type>-a-vendre-<ville>/.
    Une page est créée quand la ville compte au moins `seuil` biens du type, ou, pour les villes de l'agence (content_cities), quand la ville et les communes
    à moins de RAYON_VOISINS km en comptent autant. Elle est gardée tant qu'il reste un bien. Rien n'est créé quand la page de la ville ne contient déjà que ce type.
    Rend une liste de dicts {slug, ville, cat, type: "vente", annonces (dans la ville), voisines [(km, annonce)]}."""
    ventes = [x for x in load_annonces() if x.get("description_html") is not None and x.get("ville") and x["type"] == "vente"]
    par_ville = {g["ville"]: g for g in pages_ville_annonces() if g["type"] == "vente"}
    villes = {x["ville"] for x in ventes} | {c["name"] for c in CITY_BY_KEY.values()}
    out = []
    for cat in TYPES_PAGES:
        lst = [x for x in ventes if categorie_bien(x) == cat]
        for ville in villes:
            g0 = geo(ville, departement({"ville": ville}))
            ici = [x for x in lst if x["ville"] == ville]
            pres = []
            for x in lst:
                if x["ville"] == ville or not g0: continue
                g1 = geo(x["ville"], departement(x))
                if g1 and distance_km(g0, g1) <= RAYON_VOISINS: pres.append((max(1, round(distance_km(g0, g1))), x))
            pres.sort(key=lambda t: (t[0], t[1]["ville"], t[1].get("prix") or 0))
            slug = f"{cat}-a-vendre-{cle_ville(ville)}"
            siege = any(c["name"] == ville for c in CITY_BY_KEY.values())
            autour = siege and len(ici) + len(pres) >= seuil and len({x["ville"] for _, x in pres}) >= 3      # « près de » : plusieurs communes, pas une seule autre ville
            assez = len(ici) >= seuil or autour
            if not assez and not (_page_annonces_existe(slug) and (ici or (siege and pres))): continue
            if ici and ville in par_ville and len(par_ville[ville]["annonces"]) == len(ici): continue      # la page de la ville ne contient que ce type : elle suffit
            out.append({"slug": slug, "ville": ville, "cat": cat, "type": "vente", "annonces": ici, "voisines": pres})
    return sorted(out, key=lambda g: (-nombre_page_type(g), g["slug"]))

def a_ville(v): return ("au " + v[3:]) if v.startswith("Le ") else ("aux " + v[4:]) if v.startswith("Les ") else "à " + v
def de_ville(v): return ("du " + v[3:]) if v.startswith("Le ") else ("des " + v[4:]) if v.startswith("Les ") else ("d'" if v[:1] in "AEIOUYHÉÈÊÎ" else "de ") + v
def nom_page_type(g, seuil=3):
    """« Maisons à vendre à Capendu », « Maisons à vendre à Nîmes et alentours » (un ou deux biens dans la ville), « Maisons à vendre près de Carcassonne » (aucun)."""
    ou = (a_ville(g["ville"]) + ("" if len(g["annonces"]) >= seuil or not g["voisines"] else " et alentours")) if g["annonces"] else "près " + de_ville(g["ville"])
    return f"{TYPES_PAGES[g['cat']][1].capitalize()} à vendre {ou}"
def nom_page_ville(g):
    """« Biens à vendre à Capendu », « Locations à Béziers », ou « Appartements à vendre à Caveirac » quand la page ne contient qu'un type de bien."""
    cats = {categorie_bien(x) for x in g["annonces"]}
    if g["type"] != "vente": return "Locations " + a_ville(g["ville"])
    return (TYPES_PAGES[next(iter(cats))][1].capitalize() if len(cats) == 1 and cats <= set(TYPES_PAGES) else "Biens") + " à vendre " + a_ville(g["ville"])
def nombre_page_type(g, seuil=3): return len(g["annonces"]) if len(g["annonces"]) >= seuil else len(g["annonces"]) + len(g["voisines"])

# Communes écrites en court dans Collab (secteur d'un agent) : nom complet affiché sur le site.
COMMUNES_COMPLETES = {"Lézignan": "Lézignan-Corbières", "Valras": "Valras-Plage"}
@_ft.lru_cache(maxsize=None)
def agents_publies():
    """Conseillers publiés sur /nos-agents/ (data/agents.json) : [{prenom, nom, slug, telephone, email, communes, annonces}]."""
    try: lst = json.load(open(f"{ROOT}/data/agents.json", encoding="utf-8")).get("agents", [])
    except (OSError, ValueError): return []
    out = []
    for a in lst:
        if not a.get("rsac") or not a.get("telephone"): continue
        siennes = [x for x in load_annonces() if x.get("description_html") is not None and ((x.get("agent") or {}).get("email") or "").lower() == (a.get("email") or "-").lower()]
        out.append({**a, "communes": [COMMUNES_COMPLETES.get(c, c) for c in a.get("communes") or []], "annonces": siennes})
    return out

def conseillers_de(ville):
    """Conseillers pour une commune : ceux qui y ont des annonces (les plus nombreuses d'abord), puis ceux qui la couvrent. Rend [(agent, nombre d'annonces dans la commune)]."""
    lst = [(a, sum(1 for x in a["annonces"] if x["ville"] == ville)) for a in agents_publies()]
    return sorted((t for t in lst if t[1] or ville in t[0]["communes"]), key=lambda t: (-t[1], ville not in t[0]["communes"], t[0]["nom"]))

def lien_tel(t):
    n = re.sub(r"[^0-9+]", "", t or ""); return "+33" + n[1:] if n.startswith("0") else n

def page_liste_de(a):
    """(adresse sous /nos-annonces/, libellé) de la page d'annonces la plus précise pour ce bien : son type dans sa ville, sa ville, ou son type autour de la ville voisine. None s'il n'y en a pas."""
    if a["type"] == "vente":
        cat = categorie_bien(a); types = [g for g in pages_type_annonces() if g["cat"] == cat]
        for g in types:
            if g["ville"] == a["ville"]: return g["slug"], nom_page_type(g)
    for g in pages_ville_annonces():
        if g["ville"] == a["ville"] and g["type"] == a["type"]: return g["slug"], nom_page_ville(g)
    if a["type"] == "vente":
        pres = sorted(((k, g["slug"], nom_page_type(g)) for g in types if nombre_page_type(g) > len(g["annonces"]) for k, x in g["voisines"] if x["id"] == a["id"]))
        if pres: return pres[0][1:]
    return None

def liens_annonces(prefix, ville="", limite=0, cls="chip-link"):
    """Liens vers les pages d'annonces par type et par ville (toutes, ou celles d'une seule ville), avec le nombre de biens."""
    t = [g for g in pages_type_annonces() if not ville or g["ville"] == ville]
    v = [g for g in pages_ville_annonces() if not ville or g["ville"] == ville]
    out = [(nombre_page_type(g), f"nos-annonces/{g['slug']}/", nom_page_type(g)) for g in t]
    out += [(len(g["annonces"]), f"nos-annonces/{g['slug']}/", nom_page_ville(g)) for g in v]
    if limite: out = out[:limite]
    classe = f' class="{cls}"' if cls else ""
    return [f'<a{classe} href="{prefix}{h}">{e(n)} ({k})</a>' for k, h, n in out]

# ---- Titre saisi par l'agent : remis au propre pour l'affichage (le fichier source n'est jamais modifié) ----
_ACCENTS = {"pieces": "pièces", "piece": "pièce", "etage": "étage", "etages": "étages", "cathedrale": "cathédrale", "renove": "rénové", "renovee": "rénovée", "independant": "indépendant", "independante": "indépendante",
            "proximite": "proximité", "residence": "résidence", "exterieur": "extérieur", "reduits": "réduits", "reduit": "réduit", "viabilise": "viabilisé", "amenages": "aménagés", "amenageables": "aménageables", "entree": "entrée",
            "marechal": "maréchal", "bezier": "Béziers", "coeur": "cœur"}
_PENDANTS = {"a", "au", "aux", "avec", "d", "dans", "de", "des", "du", "en", "et", "la", "le", "les", "l", "ou", "par", "pour", "sans", "son", "sa", "ses", "sur", "un", "une", "type", "environ", "d'environ", "fort", "forte",
             "belle", "beau", "grand", "grande", "magnifique", "superbe", "cle", "ideal", "ideale", "proche", "possibilite", "tres", "situe", "situee", "compose", "composee", "coeur", "sous", "plus"}      # sans accents : comparaison faite sans accents
def _sans_accent(t):
    import unicodedata
    return "".join(c for c in unicodedata.normalize("NFD", t) if unicodedata.category(c) != "Mn")

def clarifier_occupation(t):
    """« vendue louée » se lit comme « déjà vendue » hors du métier : le bien est à vendre, avec un locataire en place."""
    t = re.sub(r"\bvendu(e?)(s?)\s+lou[ée]\1\2\s+et\s+meubl[ée]\1\2(?!\w)", r"meublé\1\2, à vendre avec locataire en place", t, flags=re.I)
    return re.sub(r"\bvendu(e?)(s?)\s+(?:lou[ée]|occup[ée])\1\2(?!\w)", "à vendre avec locataire en place", t, flags=re.I)

def _noms_communes():
    return sorted({*_DEPS["communes"], *(c["name"] for c in CITY_BY_KEY.values()), "Montpellier", "Limoux", "Alès", "Vaunage"}, key=len, reverse=True)

def _sans_coupure(t, a):
    """Le logiciel de l'agence coupe les titres à 60 octets : le dernier mot, s'il est tronqué, est complété d'après le texte de l'annonce ou retiré,
    puis les mots de liaison restés seuls en fin de titre (« avec », « et de »…) sont retirés."""
    import collections
    mots = t.split()
    texte = html.unescape(re.sub(r"<[^>]+>", " ", a.get("description_html") or "")).replace("’", "'")
    if len(a["titre"].strip().encode()) >= 55 and len(mots) > 2 and not re.fullmatch(r"(?i)t\d|m²|\(\d+\)", mots[-1]):
        voc = collections.Counter(re.findall(r"[^\W\d_]+", texte))
        nus = collections.Counter()
        for m, k in voc.items(): nus[_sans_accent(m.lower())] += k
        communes = {_sans_accent(x.lower()) for x in _noms_communes()}
        bouts = re.findall(r"[^\W_]+", _sans_accent(mots[-1].lower()))
        der = bouts[-1] if bouts else ""
        if der.isdigit(): mots = mots[:-1]                       # « … et parking 4 » : le nombre a perdu son nom
        elif der == "ch" and mots[-2].isdigit(): mots[-1] = "chambres"
        elif der and not (all(x in nus or x.isdigit() for x in bouts) or _sans_accent(mots[-1].lower()) in communes):
            suites = [m for m in nus if m.startswith(der)] if len(der) >= 3 else []
            racine = min(suites, key=len) if suites else ""
            if racine and racine not in _PENDANTS and all(m.startswith(racine) and len(m) - len(racine) <= 2 for m in suites):     # une seule suite possible, au pluriel près
                pluriel = re.fullmatch(r"(?i)deux|trois|quatre|cinq|six|\d+", mots[-2]) and racine + "s" in suites
                cible = racine + "s" if pluriel else max((m for m in suites if len(m) <= len(racine) + 1), key=lambda m: (nus[m], -len(m)))
                mots[-1] = max((m for m in voc if _sans_accent(m.lower()) == cible), key=lambda m: voc[m])
                if mots[-1].isupper(): mots[-1] = mots[-1].lower()
            else:
                mots = mots[:-1]
                if mots and mots[-1].isdigit(): mots = mots[:-1]
    if len(mots) > 2 and mots[-1] in _noms_communes() and mots[-1] != t.split()[-1]: mots[-2] = mots[-2].rstrip(",") + ","      # « … et piscine, Villedubert »
    nu = lambda m: _sans_accent(m.strip(" ,;:.–-+/(").lower().replace("’", "'").replace("œ", "oe"))
    while len(mots) > 2 and (not nu(mots[-1]) or nu(mots[-1]) in _PENDANTS or nu(mots[-1]).startswith("d'") and nu(mots[-1])[2:] in _PENDANTS): mots = mots[:-1]
    t = " ".join(mots).rstrip(" ,;:–-+/(")
    if len(a["titre"].strip().encode()) >= 55: t = re.sub(r"(\d) m$", r"\1 m²", t)
    if re.search(r"(?i)frais de notaire$", t) and re.search(r"(?i)frais de notaire réduits?", texte): t += " réduits"
    return t

_SIGLES = {"VEFA", "PMR", "EHPAD", "SNCF", "LOTIER", "BBC", "PINEL"}
def _nice_title(a):
    t = re.sub(r"\s+", " ", a["titre"]).strip()
    letters = [c for c in t if c.isalpha()]
    noms_agent = {w for w in re.split(r"[\s-]+", (a.get("agent") or {}).get("nom") or "") if w}
    if letters and sum(c.isupper() for c in letters) / len(letters) > 0.6:  # titres en capitales : on adoucit
        t = t.lower()
        t = re.sub(r"\b(boulevard|rue|avenue|place|chemin|route|impasse|all\u00e9e|quai|cours|faubourg|quartier de la|quartier du|quartier des)( (?:de la |de l['’]|du |des |de |d['’])?)([a-z\u00e0-\u00ff])", lambda m: m.group(1) + m.group(2) + m.group(3).upper(), t)
        t = re.sub(r"(\bde |\bdu |\bd['’])(gen\u00e8ve|libert\u00e9)", lambda m: m.group(1) + m.group(2).capitalize(), t)
        t = re.sub(r"\bsaint([- ])([a-zà-ÿ])", lambda m: "Saint" + m.group(1) + m.group(2).upper(), t)
        t = re.sub(r"\bt(\d)\b", lambda m: "T" + m.group(1), t)
        t = re.sub(r"\s+[–-]\s+", ", ", t)
        t = t[:1].upper() + t[1:]
    else:                                                                   # quelques mots en capitales dans un titre ordinaire
        noms = {w.upper(): w.capitalize() for w in noms_agent}
        mot = lambda w, debut: noms.get(w) or (w if w in _SIGLES else (w.capitalize() if debut else w.lower()))
        t = re.sub(r"(?:[A-ZÀ-Ý]{2,} )*[A-ZÀ-Ý]{4,}(?: [A-ZÀ-Ý]{2,}\b)*", lambda m: " ".join(mot(w, m.start() == 0 and i == 0) for i, w in enumerate(m.group(0).split(" "))), t)
    t = re.sub(r"[a-zà-ÿ]+", lambda m: _ACCENTS.get(m.group(0), m.group(0)), t)
    t = re.sub(r"(?<=\w) -(?=\w)", ", ", t)
    t = re.sub(r"(?i)\bfonds? de commerce\b", lambda m: ("F" if m.group(0)[0] == "F" else "f") + "onds de commerce", t)
    t = re.sub(r"(?i)(?<![\w'’])a (vendre|louer|r[ée]nover|fort|proximit[ée])\b", lambda m: ("À " if m.start() == 0 else "à ") + m.group(1), t)
    t = re.sub(r"(?i)(\d)\s*m(?:2|²)(?!\w)", "\\1 m²", t)
    for w in [a["ville"]] + _noms_communes() if a.get("ville") else _noms_communes():      # noms de communes : majuscule et accents officiels, quelle que soit la saisie
        if not w: continue
        motif = "".join(f"[{c}{_sans_accent(c)}]" if _sans_accent(c) != c else re.escape(c) if c not in "- " else "[- ]" for c in w.lower())
        t = re.sub(r"(?<![\w-])" + motif + r"(?![\w-])", w, t, flags=re.I)
    if a.get("ville") and " " not in a["ville"] and a["ville"].lower() not in t.lower():      # faute de frappe sur la commune (« Villemoutaussou »)
        import difflib
        t = " ".join(a["ville"] if len(m) >= 6 and difflib.SequenceMatcher(None, _sans_accent(m.lower()), _sans_accent(a["ville"].lower())).ratio() >= 0.88 else m for m in t.split(" "))
    t = _sans_coupure(t, a)
    t = clarifier_occupation(t)
    t = re.sub(r"(?<![,:–-]) à vendre avec locataire en place", ", à vendre avec locataire en place", t)
    t = re.sub(r"(en place)\s+([A-ZÀ-Ý])", lambda m: m.group(1) + ", " + m.group(2).lower(), t)
    return re.sub(r"\s+,", ",", t).strip()

# ---- Faits d'une annonce, tirés des seules données de la fiche (titre factuel, paragraphe « En bref », données structurées, catalogue) ----
_TYPES_BIEN = {"Appartement": ("Appartement", "Apartment"), "Maison/villa": ("Maison", "House"), "Immeuble": ("Immeuble", "Residence"),
               "Terrain": ("Terrain", "Place"), "Local": ("Local commercial", "Place"), "Boutique": ("Local commercial", "Place"),
               "Bureaux": ("Bureaux", "Place"), "Parking/box": ("Parking", "Place")}
_EQUIP = ("Terrasse", "Balcon", "Piscine", "Garage", "Boxe", "Parking", "Cave", "Climatisation", "Ascenseur", "Gardien")
def _entier(v):
    m = re.search(r"\d+", str(v or "")); return int(m.group(0)) if m else None

_LOUE = re.compile(r"\bvendu(?:e?s?)\s+(?:lou[ée]e?s?|occup[ée]e?s?)(?!\w)|(?:^|[.!?:]\s+)(?:le|ce|la|cette|l['’]|cet)\s*(?:bien|logement|garage|local|maison|appartement|studio)\s+est\s+actuellement\s+(?:lou|occup)[ée]e?(?!\w)"
                   r"|(?:^|[.!?:]\s+)actuellement\s+lou[ée]e?\b[^.!?]{0,80}\bce\s+bien", re.I)
def locataire_en_place(a):
    """Vrai si l'annonce de vente dit que tout le bien est loué ou occupé (« vendue louée », « le bien est actuellement loué »). Un immeuble loué en partie n'est pas concerné."""
    if a.get("type") != "vente": return False
    texte = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", (a.get("description_html") or "").replace("</p>", ". ").replace("<br", ". <br"))))
    return bool(_LOUE.search(a.get("titre") or "") or _LOUE.search(texte) or re.match(r"(?i)\W*(?:appartement|maison|studio|local|garage)\s+lou[ée]e?(?!\w)", a.get("titre") or ""))

def a_renover(a):
    """Vrai si le titre de l'annonce dit « à rénover », ou si le texte dit que tout le bien l'est."""
    texte = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", a.get("description_html") or "")))
    return bool(re.search(r"(?i)\bà (?:rénover|réhabiliter|restaurer)\b", a.get("titre") or "") or re.search(r"(?i)\best entièrement à (?:rénover|réhabiliter|restaurer)\b", texte))
def nature_terrain(a):
    """« constructible », « agricole », « de loisir » ou « viabilisé », comme l'écrit l'annonce (titre d'abord, texte ensuite) ; None si elle n'en dit rien."""
    texte = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", a.get("description_html") or "")))
    for t in (a.get("titre") or "", texte):
        for motif, nom in ((r"terrain\s+agricole", "agricole"), (r"terrain\s+de\s+loisirs?", "de loisir"), (r"terrain\s+(?:à bâtir|constructible)", "constructible"), (r"terrain\b.{0,30}\bviabilisé", "viabilisé")):
            if re.search(r"(?i)\b" + motif + r"\b", t): return nom
    return None
_NOMBRES = {"un": 1, "deux": 2, "trois": 3, "quatre": 4, "cinq": 5, "six": 6, "sept": 7, "huit": 8, "neuf": 9, "dix": 10}
def composition_immeuble(a):
    """(nombre, « appartements » ou « lots ») d'un immeuble, comme l'écrit l'annonce ; None si elle n'en dit rien ou si elle cite aussi un local à côté des appartements."""
    t = (a.get("titre") or "") + ". " + re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", a.get("description_html") or "")))
    nb = lambda x: int(x) if x.isdigit() else _NOMBRES[x.lower()]
    mot = r"(\d{1,2}|" + "|".join(_NOMBRES) + ")"
    m = re.search(r"(?i)\b" + mot + r"\s+lots\b", t)
    if m: return nb(m.group(1)), "lots"
    m = re.search(r"(?i)\b(?:composé|comprend|comprenant|constitué)e?\s*(?:de|d')?\s*" + mot + r"\s+(appartements|logements)\b(?![^.]{0,60}\blocal)", t)
    return (nb(m.group(1)), "appartements") if m and not re.search(r"(?i)local commercial", a.get("titre") or "") else None
def bien_neuf(a):
    """Vrai si l'annonce de vente parle de frais de notaire réduits ou de vente en l'état futur d'achèvement : le bien est neuf au sens des frais d'acquisition."""
    t = (a.get("titre") or "") + " " + re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", a.get("description_html") or "")))
    return a.get("type") == "vente" and bool(re.search(r"(?i)frais de notaires?\s+réduits?|\bVEFA\b|état futur d['’]achèvement", t))
_ACTIVITES = ("restaurant", "bar", "boulangerie", "pizzeria", "épicerie", "salon de coiffure", "tabac", "institut de beauté")

try: _LOYERS_CONNUS = json.load(open(f"{ROOT}/data/loyers-annonces.json", encoding="utf-8")).get("annonces", {})
except (OSError, ValueError): _LOYERS_CONNUS = {}
def loyer_en_place(a):
    """Phrase sur le loyer du bail en cours, d'après data/loyers-annonces.json (nature « en place ») ; \"\" s'il n'est pas connu."""
    d = _LOYERS_CONNUS.get(a.get("id")) or {}
    if a.get("type") != "vente" or d.get("nature") != "en place" or not d.get("loyer_mensuel"): return ""
    if d.get("resume"): return d["resume"]
    x = float(d["loyer_mensuel"]); n = (f"{x:,.0f}" if x.is_integer() else f"{x:,.2f}").replace(",", " ").replace(".", ",")
    note = d.get("note") or ""
    return f"loyer de {n} € par mois" + (", charges comprises" if "charges comprises" in note else ", hors charges" if "hors charges" in note else "")

def classe_energie(f):
    """« DPE C », ou « énergie C, climat D » quand l'étiquette climat est moins bonne : la classe du logement est alors la moins bonne des deux."""
    if not f.get("dpe"): return ""
    return f"DPE {f['dpe']}" if not f.get("ges") or f["ges"] <= f["dpe"] else f"énergie {f['dpe']}, climat {f['ges']}"
def mention_energivore(f):
    """Mention obligatoire dans toute annonce d'un logement classé F ou G (vente et location) ; \"\" pour les autres biens."""
    pire = max(f.get("dpe") or "", f.get("ges") or "")
    return f"Logement à consommation énergétique excessive : classe {pire}." if pire in ("F", "G") and (f.get("type_brut") or "").strip().lower() in _LOGEMENTS else ""

def de_prenom(p):
    """« d'Élodie », « de Barbara »."""
    return ("d'" if _sans_accent(p or "")[:1].upper() in "AEIOUYH" and not (p or "").lower().startswith("h") else "de ") + (p or "")

def _milliers(t):
    """« 30000 m² » -> « 30 000 m² » (espace insécable)."""
    return re.sub(r"(?<![\d.,])\d{4,7}(?=\s*m²)", lambda m: f"{int(m.group(0)):,}".replace(",", "\u00a0"), t) if t else t

def faits_annonce(a):
    """Dictionnaire des faits connus d'une annonce. Rien n'est inventé : une information absente de la fiche est absente ici."""
    v = {}
    for b in a.get("blocs") or []:
        for k, val in b["lignes"]: v.setdefault(k, val)
    loc = a["type"] == "location"
    brut = v.get("Type de bien") or ""
    nom, sch = _TYPES_BIEN.get(brut, (None, "Place"))
    titre_min = (a.get("titre") or "").lower()
    if "Vente-fonds-de-commerce" in (a.get("badges") or []): nom = "Fonds de commerce"
    elif brut == "Parking/box" and "garage" in titre_min: nom = "Garage"
    elif brut == "Parking/box" and "grange" in titre_min: nom = "Grange"
    elif brut == "Terrain" and re.match(r"\W*jardin\b", titre_min): nom = "Jardin"
    elif brut == "Appartement" and "local commercial" in titre_min: nom, sch = "Local commercial et appartement", "Place"      # deux lots vendus ensemble
    elif brut == "Parking/box" and re.match(r"\W*box\b", titre_min): nom = "Box de rangement"
    elif brut == "Local" and "murs commerciaux" in titre_min: nom = "Murs commerciaux" + (" et studio" if "studio" in titre_min else "")
    pieces = _entier(v.get("Pièces"))
    if nom == "Appartement" and pieces == 1: nom_aff = "Studio"
    else: nom_aff = nom
    dep = departement(a)
    prix_ok = bool(a.get("prix")) and not (not loc and a["prix"] < 1000)       # un prix de vente inférieur à 1 000 € est une erreur de saisie : « prix sur demande »
    sdb = a.get("sdb")
    immeuble = composition_immeuble(a) if nom == "Immeuble" else None
    activite = next((x for x in _ACTIVITES if re.search(r"\b" + x + r"\b", titre_min)), "") if nom == "Fonds de commerce" else ""
    en = a.get("energie") or {}
    ag = (a.get("agent") or {}).get("nom") or ""
    if nom == "Maison" and not v.get("Terrain"):      # terrain absent des champs mais écrit dans le titre : « sur une parcelle de 2110m2 »
        m = re.search(r"(?i)\b(?:parcelle|terrain) de (\d[\d ]*\d)\s*m(?:2|²)", a.get("titre") or "")
        if m: v["Terrain"] = f"{m.group(1)} m²"
    m = re.search(r"(?i)\b(\d{1,4}) à (\d{1,4})\s*m(?:2|²)", a.get("titre") or "")
    plage = f"{m.group(1)} à {m.group(2)}" if m and a.get("surface") and int(m.group(1)) <= a["surface"] <= int(m.group(2)) else ""      # « 16 à 22 m² » : plusieurs lots de tailles différentes
    loyers = loyer_en_place(a)
    f = {"type_bien": nom_aff, "type_brut": brut, "schema": sch, "transaction": "location" if loc else "vente", "pieces": pieces,
         "chambres": a.get("chambres") or None, "salles_eau": sdb or None, "surface": a.get("surface") or None,
         "terrain": _milliers(v.get("Terrain")) if brut != "Terrain" else None, "ville": a.get("ville") or "", "cp": a.get("cp") or commune(a).get("cp") or "", "departement": dep, "departement_nom": DEPARTEMENTS.get(dep, ""),
         "secteur": v.get("Secteur") or None, "prix": a["prix"] if prix_ok else None, "etage": (v.get("Étage") or None) if nom in ("Appartement", "Bureaux", "Local commercial") else None,
         "annee": v.get("Année de construction") or None,
         "chauffage": v.get("Chauffage") or None, "exposition": v.get("Exposition") or None, "meuble": (v.get("Caractère meublé") or ("Meublé" if v.get("Meublé") == "Oui" else None)) if loc else None,
         "equipements": [k for k in _EQUIP if (v.get(k) or "").lower() == "oui" and not (k == "Boxe" and (v.get("Garage") or "").lower() == "oui") and not (k == "Garage" and nom == "Garage")
                         and not (k == "Ascenseur" and nom not in ("Appartement", "Bureaux", "Immeuble", "Local commercial"))],
         "honoraires_charge": v.get("Charge honoraires") or None, "depot_garantie": v.get("Dépôt de garantie") if (_entier(v.get("Dépôt de garantie")) or 0) > 0 else None,
         "copropriete": (v.get("Copropriété") or "").lower() == "oui" or None, "lots": v.get("Nombre de lots") or None, "charges_copro": v.get("Charges annuelles") or None,
         "dpe": (en.get("dpe") or {}).get("classe"), "dpe_valeur": (en.get("dpe") or {}).get("valeur"), "ges": (en.get("ges") or {}).get("classe"), "ges_valeur": (en.get("ges") or {}).get("valeur"),
         "reference": a.get("reference") or None, "agent": " ".join(w.capitalize() for w in ag.split()) or None, "mentions_prix": a.get("mentions_prix") or [],
         "locataire": locataire_en_place(a) or bool(loyers) or None, "plusieurs_locataires": bool(loyers) and (nom == "Immeuble" or " et " in (nom or "")), "plage": plage, "a_renover": a_renover(a) or None, "nature": nature_terrain(a) if nom == "Terrain" else None,
         "loyer_en_place": loyers or None, "neuf": bien_neuf(a) or None, "composition": immeuble}
    surf = f"{plage} m²" if plage else (_milliers(f"{round(a['surface'])} m²") if a.get("surface") else "")
    if nom_aff:
        tete = (nom_aff + (f" {f['nature']}" if f["nature"] else "") + (f" de {activite}" if activite else "") + (f" de {immeuble[0]} {immeuble[1]}" if immeuble else "")
                + (" à rénover" if f["a_renover"] and nom in ("Appartement", "Maison", "Immeuble") else "") + (f" {pieces} pièces" if pieces and pieces > 1 and nom in ("Appartement", "Maison") else ""))
        f["titre"] = " ".join(x for x in (tete, surf, "à louer" if loc else "à vendre", f"à {a['ville']}" if a.get("ville") else "") if x)
    else:
        f["titre"] = None
    f["plus"] = _atouts_titre(a, f, v) if nom in ("Appartement", "Maison") else []
    f["h1"] = None if not f["titre"] else (f["titre"] + (f" ({f['cp']})" if f["cp"] and a.get("ville") else "")
              + ((", avec locataires en place" if f["plusieurs_locataires"] else ", avec locataire en place") if f["locataire"] else ", avec " + _liste_fr(f["plus"]) if f["plus"] else ""))
    return f

def _atouts_titre(a, f, v):
    """Un ou deux atouts qui distinguent le bien, pour le titre de la fiche : piscine, jardin, patio, cour, garage, terrasse, balcon (champs de la fiche, ou titre de l'agent)."""
    t = _sans_accent(a.get("titre") or "").lower(); oui = lambda k: (v.get(k) or "").lower() == "oui"; out = []
    if oui("Piscine"): out.append("piscine")
    m = re.search(r"\b(\d{2,4})\s*m(?:2|²) de jardin\b", t)
    if m: out.append(f"jardin de {m.group(1)}\u00a0m²")
    elif re.search(r"\bjardin\b(?! des)", t): out.append("jardin")
    for mot in ("patio", "cour"):
        if re.search(r"\b" + mot + r"\b", t): out.append(mot)
    if oui("Garage"): out.append("garage")
    for k in ("Terrasse", "Balcon"):
        if oui(k) or re.search(r"\b" + k.lower() + r"\b", t): out.append(k.lower())
    return out[:2]

_DATES = None
def dates_annonces():
    """{id: {"publie": date ou None, "maj": date}} tenu dans data/annonces-dates.json : la date de mise à jour d'une annonce ne change
    que si son contenu change (prix, texte, caractéristiques, nombre de photos). « publie » n'est connu que pour les annonces apparues
    après la création de ce fichier."""
    global _DATES
    if _DATES is not None: return _DATES
    import hashlib
    p = f"{ROOT}/data/annonces-dates.json"
    try: etat = json.load(open(p, encoding="utf-8")); neuf = False
    except (OSError, ValueError): etat = {}; neuf = True
    try: ref = json.load(open(f"{ROOT}/data/annonces.json", encoding="utf-8")).get("maj") or ""
    except (OSError, ValueError): ref = ""
    avant = json.dumps(etat, sort_keys=True)
    ids = set()
    for a in load_annonces():
        ids.add(a["id"])
        s = dict(a, **(a.get("_source") or {}))
        h = hashlib.sha1(json.dumps([s.get(k) for k in ("titre", "ville", "type", "prix", "surface", "chambres", "sdb", "description_html", "blocs", "energie", "mentions_prix", "reference")]
                                    + [len(a.get("photos") or [])], sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:12]
        x = etat.get(a["id"])
        if x is None: etat[a["id"]] = {"h": h, "publie": None if neuf else ref, "maj": ref}
        elif x["h"] != h: x["h"] = h; x["maj"] = ref or x["maj"]
    for k in [k for k in etat if k not in ids]: del etat[k]
    if json.dumps(etat, sort_keys=True) != avant and ids:
        open(p, "w", encoding="utf-8").write(json.dumps(etat, ensure_ascii=False, indent=0, sort_keys=True) + "\n")
    _DATES = etat
    return etat

def entree_catalogue(a):
    """Annonce telle que publiée dans /annonces/catalogue.json (lecture par les agents IA) : faits, texte et adresse de la fiche."""
    f = faits_annonce(a)
    d = dates_annonces().get(a["id"], {})
    texte = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", a.get("description_html") or ""))).strip()
    carac = {}
    for b in a.get("blocs") or []:
        for k, val in b["lignes"]: carac.setdefault(k, val)
    out = {"id": a["id"], "url": f"{SITE}/annonces/{a['id']}/", "titre": f["titre"] or _nice_title(a), "titre_agent": _nice_title(a), "resume": en_bref(a, f),
           "transaction": f["transaction"], "type_bien": f["type_bien"], "ville": f["ville"], "code_postal": f["cp"] or None, "departement": f["departement"] or None, "departement_nom": f["departement_nom"] or None,
           "secteur": f["secteur"], "prix": f["prix"], "prix_unite": "EUR par mois" if f["transaction"] == "location" else "EUR", "mentions_prix": f["mentions_prix"],
           "surface_m2": f["surface"], "pieces": f["pieces"], "chambres": f["chambres"], "salles_eau": f["salles_eau"], "terrain": f["terrain"], "etage": f["etage"],
           "annee_construction": f["annee"], "chauffage": f["chauffage"], "exposition": f["exposition"], "equipements": [("Box" if x == "Boxe" else x) for x in f["equipements"]],
           "occupation": ("à vendre avec des locataires en place" if f["plusieurs_locataires"] else "à vendre avec un locataire en place") if f["locataire"] else None, "loyer_en_place": f["loyer_en_place"], "neuf": f["neuf"], "mention_energie": mention_energivore(f) or None, "dpe": f["dpe"], "dpe_kwh_m2_an": f["dpe_valeur"], "ges": f["ges"], "reference": f["reference"], "agent": f["agent"],
           "telephone_agent": (a.get("agent") or {}).get("telephone") or None, "photo": f"{SITE}/{a['photo']}" if a.get("photo") else None,
           "nombre_photos": len(a.get("photos") or []), "description": texte, "caracteristiques": carac, "date_publication": d.get("publie"), "date_mise_a_jour": d.get("maj")}
    return {k: v.replace("\u00a0", " ").replace("\u202f", " ") if isinstance(v, str) else v for k, v in out.items()}      # espaces ordinaires : le fichier est lu par des programmes

def _liste_fr(xs):
    xs = list(xs); return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " et " + xs[-1]

_AVERTIS_SURFACE = set()
def surface_ecart(a):
    """Annonce dont le texte annonce une « surface cumulée » différente de la surface de la fiche (ex. immeuble : logements d'un côté, local de l'autre).
    Rend (surface de la fiche, surface annoncée dans le texte) ou None. Ne modifie aucune donnée : sert à signaler l'écart et à émettre un avertissement éditorial."""
    txt = re.sub(r"<[^>]+>", " ", (a.get("description_html") or "")) + " " + (a.get("titre") or "")
    m = re.search(r"surface\s+cumul[ée]e\s+(?:de|d['’]environ)\s*(\d+(?:[.,]\d+)?)\s*m", txt, re.I)
    if not m or not a.get("surface"): return None
    annoncee = float(m.group(1).replace(",", "."))
    if abs(annoncee - float(a["surface"])) < 0.5: return None
    ref = a.get("reference") or a.get("id")
    if ref not in _AVERTIS_SURFACE:
        _AVERTIS_SURFACE.add(ref)
        print(f"AVERTISSEMENT éditorial : annonce {ref} : surface de la fiche {a['surface']:g} m², surface cumulée annoncée dans le texte {annoncee:g} m² (rien n'est modifié).")
    return float(a["surface"]), annoncee

def en_bref(a, f=None):
    """Deux à quatre phrases autonomes qui résument l'annonce avec ses seuls faits (type, pièces, surface, commune, prix, équipements, énergie, référence)."""
    f = f or faits_annonce(a)
    loc = f["transaction"] == "location"
    lieu = f["ville"] + (f" ({f['cp']}, {f['departement_nom']})" if f["cp"] and f["departement_nom"] else f" ({f['departement_nom']}, {f['departement']})" if f["departement"] else "")
    sect = f["secteur"] if f["secteur"] and f["secteur"].lower() not in f["ville"].lower() else ""
    if sect and "," not in sect: lieu += f", {sect}" if sect.lower().startswith(("centre", "cœur")) else f", secteur {sect}"
    surf = f"{f['plage']} m²" if f["plage"] else _milliers(f"{a['surface']:g}".replace(".", ",") + " m²") if a.get("surface") else ""
    sujet = f["type_bien"] or "Bien"
    det = []
    if f["pieces"] and f["pieces"] > 1 and f["type_bien"] in ("Appartement", "Maison", "Immeuble"): det.append(f"{f['pieces']} pièces")
    if f["chambres"]: det.append(f"{f['chambres']} chambre" + ("s" if f["chambres"] > 1 else ""))
    if f["salles_eau"] and (f["type_brut"].strip().lower() in _LOGEMENTS and f["type_bien"] != "Fonds de commerce"): det.append(f"{f['salles_eau']} salle" + ("s" if f["salles_eau"] > 1 else "") + " d'eau ou de bain")
    p1 = sujet + (f" {f['nature']}" if f["nature"] else "") + (f" de {f['composition'][0]} {f['composition'][1]}" if f["composition"] else "") + (" à rénover" if f["a_renover"] else "") + ((f", {surf}," if f["composition"] else f" de {surf}") if surf else "") + (" à louer" if loc else " à vendre") + f" à {lieu}"
    if det: p1 += " : " + _liste_fr(det)
    p1 += "."
    out = [p1]
    ec = surface_ecart(a)
    if ec:
        fr = lambda x: f"{x:g}".replace(".", ",")
        out.append(f"La fiche indique {fr(ec[0])} m² ; le descriptif annonce une surface cumulée de {fr(ec[1])} m², soit {fr(round(ec[1] - ec[0], 2))} m² de plus (le détail figure dans le descriptif).")
    if sect and "," in sect: out.append(f"À proximité : {sect[0].lower() + sect[1:] if re.match(r'(?:Cœur|Centre|Commerces?|Gare|Écoles?|Tous|Accès)', sect) else sect}.")
    if f["prix"]:
        n = f"{f['prix']:,.0f}".replace(",", " ") + " €"
        if loc:
            p = f"Loyer : {n} par mois" + (", charges comprises" if any("harges comprises" in m for m in f["mentions_prix"]) else "") + (f" ({f['meuble'].lower()})" if f["meuble"] and sujet in ("Appartement", "Studio", "Maison") else "")
            if f["depot_garantie"]: p += f" ; dépôt de garantie : {f['depot_garantie']}"
        else:
            p = f"Prix : {n}" + ({"vendeur": ", honoraires à la charge du vendeur", "acquéreur": ", honoraires à la charge de l’acquéreur"}.get(f["honoraires_charge"].lower(), ", " + f["honoraires_charge"][0].lower() + f["honoraires_charge"][1:]) if f["honoraires_charge"] else "")
        out.append(p + ".")
    if f["locataire"]: out.append(f"Le bien est loué : il est à vendre avec {'ses locataires' if f['plusieurs_locataires'] else 'son locataire'} en place" + ("" if not f["loyer_en_place"] else ", pour des " + f["loyer_en_place"].replace("loyer de", "loyers de", 1).replace(" par mois", " par mois au total", 1) if f["plusieurs_locataires"] else f", pour un {f['loyer_en_place']}") + ".")
    if f["neuf"]: out.append("Bien neuf" + (", frais de notaire réduits" if re.search(r"(?i)frais de notaires?\s+réduits?", (a.get("titre") or "") + " " + re.sub(r"<[^>]+>|\s+", " ", html.unescape(a.get("description_html") or ""))) else "") + ".")
    plus = []
    if f["terrain"]: plus.append(f"terrain de {f['terrain']}")
    plus += [("box" if x == "Boxe" else x.lower()) for x in f["equipements"]]
    if plus: out.append("Le bien comprend : " + _liste_fr(plus) + ".")
    tech = []
    if f["etage"]:
        et = [x.strip() for x in f["etage"].split("/")]
        tech.append(("rez-de-chaussée" if et[0] == "0" else f"étage {et[0]}") + (f" sur {et[1]}" if len(et) > 1 else ""))
    if f["annee"]: tech.append(f"construction de {f['annee']}")
    if f["chauffage"]: tech.append(f"chauffage {f['chauffage'].lower()}")
    if f["exposition"]: tech.append(f"exposition {f['exposition'].lower()}")
    if f["dpe"]: tech.append(f"classe énergie {f['dpe']}" + (f" ({f['dpe_valeur']} kWh/m²/an)" if f["dpe_valeur"] else "") + (f", classe climat {f['ges']}" if f["ges"] else ""))
    if tech: out.append((tech[0][0].upper() + tech[0][1:] + ("" if len(tech) == 1 else ", " + ", ".join(tech[1:]))) + ".")
    if mention_energivore(f): out.append(mention_energivore(f))
    agence = re.match(r"(?i)lotier immobilier\s*-\s*(.+)", f["agent"] or "")
    fin = (f"Référence {f['reference']}" if f["reference"] else "Annonce") + (f", suivie par l'agence LOTIER Immobilier {de_ville(agence.group(1))}." if agence else (f", suivie par {f['agent']}" if f["agent"] else "") + " (LOTIER Immobilier).")
    out.append(fin)
    return re.sub(r"(?<=\d) (?=\d|€|m²)", "\u00a0", " ".join(out))

def _price(a):
    if a.get("prix") is None or (a["type"] == "vente" and a["prix"] < 1000): return "Loyer sur demande" if a["type"] == "location" else "Prix sur demande"  # prix de vente invraisemblable : on n'affiche pas
    n = f"{a['prix']:,.0f}".replace(",", "\u202f")
    return f"{n}\u00a0\u20ac" + ("\u00a0par mois" if a["type"] == "location" else "")

# ---- Filtres de « Nos annonces » : catégorie de bien et département ----
_DEPS = json.load(open(f"{ROOT}/data/departements.json", encoding="utf-8"))
DEPARTEMENTS = _DEPS["departements"]
try: COMMUNES = json.load(open(f"{ROOT}/data/communes.json", encoding="utf-8"))
except OSError: COMMUNES = {}
def commune(a):
    """Fiche de la commune de l'annonce dans data/communes.json (code postal, population, marché), ou {}."""
    return COMMUNES.get(a.get("ville") or "", {})

def departement(a):
    """Code du département (« 34 ») de la commune de l'annonce, lu dans data/departements.json puis dans la liste officielle (data/communes-geo.json) ; \"\" si elle est inconnue."""
    d = _DEPS["communes"].get(a.get("ville") or "", "")
    return d or (geo(a.get("ville")) or [""])[-1]
_BIENS = (("appartement", "Appartement"), ("maison", "Maison"), ("terrain", "Terrain"), ("immeuble", "Immeuble"), ("commerce", "Local, bureaux, commerce"), ("parking", "Parking, box"), ("autre", "Autre"))
BIENS_LIBELLES = dict(_BIENS)
_CATEGORIE_DU_TYPE = {"appartement": "appartement", "maison/villa": "maison", "maison": "maison", "villa": "maison", "immeuble": "immeuble", "terrain": "terrain",
                      "local": "commerce", "boutique": "commerce", "bureaux": "commerce", "parking/box": "parking"}
def categorie_bien(a):
    """Catégorie de bien (clé de _BIENS), lue dans le seul champ « Type de bien » de la fiche source. Jamais dans le titre ni la description :
    « appartement dans un immeuble bourgeois » n'est pas un immeuble, « maison avec garage » n'est pas un parking. Type absent ou inconnu : « autre »."""
    brut = next((l[1] for b in a.get("blocs", []) for l in b["lignes"] if l[0] == "Type de bien"), "") or ""
    return _CATEGORIE_DU_TYPE.get(brut.strip().lower(), "autre")

def tel_agent(t):
    """« 0651450663 » -> (« 06 51 45 06 63 », « +33651450663 »), ou None (numéro de l'agent d'une annonce)."""
    d = re.sub(r"\D", "", t or "")
    if d.startswith("33") and len(d) == 11: d = "0" + d[2:]
    if len(d) != 10 or not d.startswith("0"): return None
    return " ".join(d[i:i + 2] for i in range(0, 10, 2)), "+33" + d[1:]

def attr_tel_agent(ag):
    t = tel_agent((ag or {}).get("telephone"))
    return f' data-agent-tel="{t[0]}" data-agent-tel-href="{t[1]}"' if t else ""

def titre_clair(a):
    """« Maison 5 pièces 122 m² à vendre à Capendu » : le titre de la fiche, composé avec ses données ; à défaut, le titre de l'agent."""
    return faits_annonce(a)["titre"] or _nice_title(a)

def annonce_card(a, prefix, sizes="(max-width: 700px) 320px, 380px"):
    loc = a["type"] == "location"
    badge = '<span class="badge loc">LOCATION</span>' if loc else '<span class="badge">VENTE</span>'
    f = faits_annonce(a)
    title, accroche = titre_clair(a), _nice_title(a)
    _mots = lambda t: set(re.findall(r"[a-z0-9]+", _sans_accent(t).lower().replace("²", "2"))) - _PENDANTS
    if _mots(accroche) <= _mots(title) | _mots(a["ville"]): accroche = ""      # elle ne dit rien de plus que le titre
    bits = []
    if f["chambres"]: bits.append(f"{f['chambres']} chambre" + ("s" if f["chambres"] > 1 else ""))
    if f["terrain"]: bits.append(f"terrain {f['terrain']}".replace(" m²", "\u00a0m²"))
    if f["locataire"]: bits.append("loué")
    if f["dpe"]: bits.append(classe_energie(f).replace("DPE ", "DPE\u00a0") + (" · logement à consommation énergétique excessive" if mention_energivore(f) else ""))
    lieu = a["ville"] + (f" ({f['cp']})" if f["cp"] else "")
    _mini = "assets/annonces-mini/" + os.path.basename(a["photo"]) if a.get("photo") else ""
    _p420 = _mini.replace("annonces-mini/", "annonces-420/")
    _srcset = (f' srcset="{(prefix + _p420 + " 420w, ") if os.path.exists(f"{ROOT}/{_p420}") else ""}{prefix}{_mini} 560w, {prefix}{a["photo"]} 720w" sizes="{sizes}"' if _mini and os.path.exists(f"{ROOT}/{_mini}") else "")
    photo = (f'<img src="{prefix}{a["photo"]}"{_srcset} alt="{e(title)}" width="720" height="540" loading="lazy" decoding="async">' if a.get("photo") else "")
    lien = (prefix + 'annonces/' + a['id'] + '/') if a.get('description_html') is not None else prefix + 'contact/'
    ag = a.get("agent") or {}
    prenom = " ".join("-".join(w.capitalize() for w in part.split("-")) for part in (ag.get("nom") or "").strip().split()).split(" ")[0]
    rappel = (f'data-contact-open="rappel" data-ref="{e(a.get("reference") or "")}" data-titre="{e(title)}" '
              f'data-url="{SITE}/annonces/{a["id"]}/" data-agent="{e(ag.get("email") or "")}" data-agent-prenom="{e(prenom)}"{attr_tel_agent(ag)}')
    texte_lien = "Voir l'annonce" if a.get('description_html') is not None else "Nous contacter"
    return f'''
          <article class="card" data-tilt data-ann-type="{a['type']}" data-ann-ville="{e(a['ville'])}" data-ann-dep="{departement(a)}" data-ann-bien="{categorie_bien(a)}" data-ann-prix="{int(a['prix']) if a.get('prix') else ''}" data-ann-surf="{int(a['surface']) if a.get('surface') else ''}">
            <div class="ph"><a class="ph-link" href="{lien}" tabindex="-1" aria-hidden="true">{photo}{badge}</a></div>
            <div class="card-body">
              <span class="price">{_price(a)}</span>
              <h3 class="heading"><a href="{lien}">{e(title)}</a></h3>
              <span class="muted small">{e(lieu)}{(' · ' + ' · '.join(e(x) for x in bits)) if bits else ''}</span>{f"""
              <span class="muted small card-accroche">{e(accroche)}</span>""" if accroche else ""}
            </div>
            <div class="card-actions"><a class="btn btn-navy btn-sm" href="{lien}">{texte_lien}</a><a class="text-link" href="{prefix}contact/" {rappel}>Être rappelé</a></div>
          </article>'''


# Encart publicitaire AdSense « dans l'article » : caché tant que le visiteur n'a pas accepté la publicité (voir js/main.js).
PUB_ARTICLE = ('<div class="ann-pub art-pub" data-ann-pub hidden><p class="ann-pub-label">Publicité</p>'
               '<ins class="adsbygoogle" style="display:block; text-align:center;" data-ad-layout="in-article" data-ad-format="fluid" '
               'data-ad-client="ca-pub-7116195042010490" data-ad-slot="5465718008"></ins></div>')
