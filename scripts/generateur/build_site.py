import json, html, os, sys, re
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

INTRO_CSS = open(f"{C.ROOT}/css/intro.min.css", encoding="utf-8").read().replace("url(../", "url(").strip()   # chemins relatifs à la racine

def avis_google_section():
    """Carrousel des avis Google (data/avis-google.json). Aucun avis dans le fichier = aucune section : jamais de faux avis ni de texte à remplir."""
    d = json.load(open(f"{C.ROOT}/data/avis-google.json", encoding="utf-8"))
    avis = [x for x in d.get("avis", []) if x.get("texte") and x.get("auteur")]
    e = C.e
    w = d.get("widget") or {}
    if not avis:
        if w.get("type") in ("trustindex", "elfsight") and re.fullmatch(r"[A-Za-z0-9_-]{6,64}", str(w.get("id", ""))):
            # Widget d'un service tiers (mise à jour automatique) : rien n'est chargé avant le clic du visiteur.
            lien = d.get("lien") or "#avis"
            return f'''    <section class="section container" id="avis" aria-labelledby="t-avis">
      <div class="section-head" data-r><div class="stack-3"><span class="label">Avis clients</span><h2 class="title" id="t-avis">Ils nous ont fait confiance</h2></div></div>
      <div class="avis-widget glass" data-avis-widget data-type="{w["type"]}" data-id="{e(str(w["id"]))}">
        <p class="muted">Les avis Google de nos clients sont affichés par un service externe, qui peut déposer ses propres cookies. Ils ne se chargent qu'avec votre accord.</p>
        <button type="button" class="btn btn-navy btn-lg" data-avis-load>Afficher les avis Google</button>
        <a class="text-link" href="{e(lien)}" target="_blank" rel="noopener noreferrer">Voir la fiche Google de LOTIER</a>
      </div>
    </section>'''
        return ""
    cartes = ""
    for x in avis:
        n = max(1, min(5, int(x.get("note") or 5)))
        txt = x["texte"].strip()
        txt = txt if len(txt) <= 380 else txt[:379].rsplit(" ", 1)[0].rstrip(" ,;:.-") + "\u2026"
        cartes += (f'<figure class="glass quote avis-card"><span class="stars" role="img" aria-label="Note : {n} sur 5">{"★" * n}{"☆" * (5 - n)}</span>'
                   f'<blockquote>{e(txt)}</blockquote><figcaption class="small muted"><strong>{e(x["auteur"])}</strong>{(" · " + e(x["date"])) if x.get("date") else ""} · Avis Google</figcaption></figure>')
    note = f'{d["note"]:g}'.replace(".", ",") if d.get("note") else ""
    entete = f'<p class="avis-note muted">{note} sur 5 sur Google</p>' if note else ""
    lien = d.get("lien") or "#avis"
    return f'''    <section class="section container" id="avis" aria-labelledby="t-avis">
      <div data-carousel>
        <div class="section-head" data-r>
          <div class="stack-3"><span class="label">Avis clients</span><h2 class="title" id="t-avis">Ils nous ont fait confiance</h2>{entete}</div>
          <div class="carousel-btns">
            <button type="button" data-dir="-1" aria-label="Avis précédents">{C.LEFT}</button>
            <button type="button" data-dir="1" aria-label="Avis suivants">{C.ARROW}</button>
          </div>
        </div>
        <div class="track avis-track" tabindex="0" aria-label="Avis Google de nos clients">{cartes}</div>
      </div>
      <div class="section-cta"><a class="btn btn-ghost btn-lg mag" href="{e(lien)}" target="_blank" rel="noopener noreferrer">Voir tous les avis sur Google {C.ARROW}</a></div>
    </section>'''


ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SITE = "https://lotier.immo"
PHONE_DISPLAY = "04 67 11 28 31"
PHONE_TEL = "+33467112831"
e = html.escape

FAQ = [
    ("Vendeur", "Quels documents préparer avant de vendre mon bien ?",
     "Rassemblez votre titre de propriété, votre dernière taxe foncière et les diagnostics techniques obligatoires, dont le DPE. Pour un appartement, ajoutez le règlement de copropriété, les derniers procès-verbaux d'assemblée générale et le relevé de charges. Un conseiller LOTIER vous remet la liste exacte selon votre bien."),
    ("Vendeur", "Comment est estimé le prix de mon bien ?",
     "Un conseiller compare votre bien aux ventes récentes de votre quartier, puis tient compte de la surface, de l'état, de l'étage, des extérieurs et des charges. La visite permet d'affiner : elle donne un prix réaliste, ni trop haut, ni trop bas."),
    ("Acquéreur", "Comment préparer mon achat avant les visites ?",
     "Faites chiffrer votre budget avec votre banque ou un courtier (apport, mensualité, frais de notaire), puis listez les critères indispensables et ceux qui peuvent attendre. Vous visiterez moins, mais mieux, et vous pourrez faire une offre rapidement."),
    ("Bailleur", "Que comprend la gestion locative ?",
     "Recherche et sélection du locataire, rédaction du bail, état des lieux, encaissement des loyers, quittances et suivi du logement au quotidien. Chez LOTIER Immobilier, la gestion locative est à 39,99 € TTC par mois, ou complète à 8,40 % TTC du loyer charges comprises."),
    ("Bailleur", "Le DPE a-t-il un impact sur la location de mon bien ?",
     "Oui. Le diagnostic de performance énergétique est obligatoire pour louer. Un logement classé G ne peut plus faire l'objet d'un nouveau bail depuis le 1er janvier 2025 ; la classe F suivra au 1er janvier 2028, la classe E au 1er janvier 2034. Un conseiller vérifie la situation de votre bien."),
    ("Locataire", "Comment réussir mon état des lieux d'entrée ?",
     "Notez par écrit tout ce que vous constatez (murs, sols, équipements, compteurs), prenez des photos datées et gardez un exemplaire signé. Cela évite les litiges à la sortie."),
    ("Copropriétaire", "À quoi sert le syndic de copropriété ?",
     "Le syndic applique les décisions de l'assemblée générale, gère le budget et les charges, fait entretenir l'immeuble et suit les contrats et les travaux. Il convoque aussi l'assemblée générale chaque année."),
    ("Vendeur", "Quels diagnostics sont obligatoires pour vendre un logement ?",
     "Le diagnostic de performance énergétique (DPE) et l'état des risques sont toujours demandés. Selon l'âge et la situation du bien, s'ajoutent l'amiante, le plomb, les installations d'électricité et de gaz de plus de 15 ans, les termites dans les zones concernées et l'assainissement non collectif. Une maison classée E, F ou G doit aussi avoir un audit énergétique. Le vendeur les paie et les annexe à la promesse de vente."),
    ("Vendeur", "Combien de temps faut-il entre le compromis et la vente définitive ?",
     "En général, de deux à trois mois. Le délai dépend du notaire, de l'obtention du prêt de l'acquéreur et des pièces à réunir (copropriété, diagnostics). L'acquéreur d'un logement a d'abord 10 jours pour se rétracter, à compter du lendemain de la première présentation de la lettre qui lui notifie le compromis."),
    ("Acquéreur", "Quels frais prévoir en plus du prix d'achat ?",
     "Les frais de notaire, d'environ 7 à 8 % du prix dans l'ancien, auxquels s'ajoutent les frais de dossier et de garantie du prêt, et l'assurance emprunteur. Prévoyez aussi un budget pour d'éventuels travaux, le déménagement et l'équipement du logement."),
    ("Acquéreur", "De combien de temps dispose-t-on pour se rétracter après avoir signé ?",
     "Un acquéreur particulier dispose de 10 jours pour se rétracter, à compter du lendemain de la première présentation de la lettre de notification de l'acte. Passé ce délai, il reste protégé par les conditions suspensives du compromis, notamment l'obtention du prêt."),
    ("Bailleur", "Comment réviser le loyer d'un logement loué ?",
     "Si le bail le prévoit, le loyer peut être révisé une fois par an, en suivant l'indice de référence des loyers (IRL) publié chaque trimestre par l'Insee. Le trimestre de référence figure dans le bail. La révision n'est pas automatique : elle doit être demandée au locataire."),
    ("Bailleur", "Que faire en cas de loyer impayé ?",
     "Relancez rapidement le locataire par écrit, puis envoyez une mise en demeure. Si la dette demeure, un commissaire de justice délivre un commandement de payer, premier acte de la procédure. Une assurance garantie des loyers impayés, souscrite avant le litige, protège le bailleur."),
    ("Locataire", "Quel préavis donner pour quitter son logement ?",
     "Trois mois pour un logement vide, un mois pour un logement meublé. Le préavis est réduit à un mois dans les communes classées en zone tendue et dans certains cas (mutation, perte d'emploi, raison de santé, par exemple). Envoyez le congé par lettre recommandée ou remettez-le en main propre contre récépissé."),
    ("Locataire", "Sous quel délai le dépôt de garantie est-il rendu ?",
     "Le propriétaire dispose d'un mois si l'état des lieux de sortie est conforme à celui d'entrée, et de deux mois dans le cas contraire. Il ne peut retenir que des sommes justifiées : loyers ou charges impayés, réparations locatives, avec les pièces à l'appui."),
    ("Copropriétaire", "Comment contester une décision d'assemblée générale ?",
     "Un copropriétaire opposant ou absent peut contester une décision devant le tribunal dans un délai de deux mois à compter de la notification du procès-verbal. Passé ce délai, la décision ne peut plus être remise en cause. Prenez conseil rapidement."),
    ("Copropriétaire", "À quoi sert le fonds de travaux de la copropriété ?",
     "C'est une épargne collective alimentée chaque année par les copropriétaires, à hauteur d'au moins 5 % du budget prévisionnel en principe. Elle finance les gros travaux futurs de l'immeuble. Les sommes versées restent attachées au lot : elles ne sont pas remboursées en cas de vente."),
]
from content_faq_accueil import FAQ_PLUS
FAQ += FAQ_PLUS
FAQ.insert(0, ("Vendeur", "Où se trouve l'agence LOTIER Immobilier ?",
     "Le siège est au 40 rue Française, 1er étage, 34500 Béziers. L'agence reçoit aussi sur rendez-vous au 469 rue Favre de Saint-Castor à Montpellier (34080) et au 3 rue Bosquet à Rodilhan (30230), près de Nîmes. À Carcassonne, Capendu, Trèbes, Narbonne et Agde, nos conseillers se déplacent. Téléphone : 04 67 11 28 31."))
def _biens_du_moment():
    """« Quels biens LOTIER Immobilier vend-il en ce moment ? » : réponse calculée d'après les annonces en ligne (rien si elles manquent)."""
    lst = [a for a in C.load_annonces() if a.get("description_html") is not None and a["type"] == "vente"]
    if len(lst) < 5: return []
    eur = lambda x: f"{x:,.0f}".replace(",", "\u202f") + "\u00a0€"
    ph = []
    for g in C.pages_type_annonces():
        p = [x["prix"] for x in g["annonces"] if x.get("prix")]
        if len(p) >= 3: ph.append(f"{C.TYPES_PAGES[g['cat']][1]} {C.a_ville(g['ville'])} (de {eur(min(p))} à {eur(max(p))})")
    villes = len({a["ville"] for a in lst})
    return [("Acquéreur", "Quels biens LOTIER Immobilier propose-t-il à la vente en ce moment ?",
             f"{len(lst)} biens dans {villes} communes de l'Aude, du Gard et de l'Hérault" + (", par exemple des " + ", des ".join(ph[:4]) if ph else "") + ". La liste complète, avec prix, surfaces et téléphone de l'agent, est sur la page « Nos annonces », mise à jour chaque jour.")]
FAQ += _biens_du_moment()
FAQ.sort(key=lambda t: ["Vendeur", "Acquéreur", "Bailleur", "Locataire", "Copropriétaire"].index(t[0]))
CATS = ["Vendeur", "Acquéreur", "Bailleur", "Locataire", "Copropriétaire"]
CITIES = ["Béziers", "Montpellier", "Nîmes", "Narbonne", "Carcassonne", "Agde"]

def img(name, alt, cls="", lazy=True, larg=560):
    path = f"{ROOT}/assets/photos/{name}.jpg"
    w, h = Image.open(path).size
    ss = C.srcset_photo("", name, w, larg)
    tag = f'<img src="assets/photos/{name}.jpg"{ss} alt="{e(alt)}" width="{w}" height="{h}"{" loading=\"lazy\" decoding=\"async\"" if lazy else ""}{" class=\"" + cls + "\"" if cls else ""}>'
    if os.path.exists(f"{ROOT}/assets/photos/{name}.webp"):
        sw = ss.replace(".jpg", ".webp") if ss else f' srcset="assets/photos/{name}.webp"'
        return f'<picture><source type="image/webp"{sw}>{tag}</picture>'
    return tag

def svg(path):
    return f'<svg viewBox="0 0 24 24" aria-hidden="true">{path}</svg>'

NEWS_ARTS = C.ARTICLES_BY_DATE[:4]
def _side(a):
    return f'''<article class="news-item"><div><span class="label">{e(a["cat"])} · {C.fr_date(a["date"])}</span><h3><a href="blog/{a["slug"]}.html">{e(a["title"])}</a></h3><a class="text-link" href="blog/{a["slug"]}.html">Lire l'article</a></div><div class="ph">{img(a["photo"], a["alt"])}</div></article>'''
_m = NEWS_ARTS[0]
NEWS = f'''<section class="section container" id="actualites" aria-labelledby="t-actu">
      <div class="section-head" data-r>
        <div class="stack-3"><span class="label">Actualités</span><h2 class="title" id="t-actu">L'actu immo de la semaine</h2></div>
        <a class="text-link" href="blog/">Tous les articles ({len(C.ARTICLES)})</a>
      </div>
      <div class="news">
        <article class="news-main" data-r>
          {img(_m["photo"], _m["alt"])}
          <div class="body">
            <span class="label">{e(_m["cat"])} · {C.fr_date(_m["date"])}</span>
            <h3><a href="blog/{_m["slug"]}.html" style="text-decoration:none">{e(_m["title"])}</a></h3>
            <p>{e(_m["desc"])}</p>
            <a class="text-link" href="blog/{_m["slug"]}.html">Lire l'article</a>
          </div>
        </article>
        <div class="news-side" data-stagger>
          {"".join(_side(a) for a in NEWS_ARTS[1:])}
        </div>
      </div>
    </section>'''
_VT = {"beziers": ("bez-pont", "Siège de l'agence, rue Française. Cathédrale, canal du Midi et proximité de la mer."),
       "montpellier": ("montpellier", "Écusson, Antigone, Port Marianne : une ville jeune, universitaire et en mouvement."),
       "nimes": ("nimes", "Arènes, Maison Carrée, jardins de la Fontaine. Accueil sur rendez-vous à Rodilhan, tout près."),
       "carcassonne": ("carcassonne", "Cité médiévale, Bastide Saint-Louis et canal du Midi. Des conseillers à Carcassonne, Capendu et Trèbes."),
       "narbonne": ("narbonne", "Cathédrale, canal de la Robine, halles et littoral à quelques minutes."),
       "agde": ("agde", "La Perle noire de la Méditerranée : port, Grau d'Agde et Cap d'Agde.")}
def _vcard(c):
    ph, tx = _VT[c["key"]]
    return f'''<a class="glass city-card" href="{c["slug"]}.html"><div class="ph">{img(ph, "Photo d'illustration : " + c["name"], larg=400)}</div><div class="city-card-body"><h3>Immobilier à {e(c["name"])}</h3><p>{e(tx)}</p><span class="text-link">Voir la page {e(c["name"])}</span></div></a>'''
VILLES = f'''<section class="section container" id="villes" aria-labelledby="t-villes">
      <div class="section-head" data-r>
        <div class="stack-3"><span class="label">Nos villes</span><h2 class="title" id="t-villes">Une agence <em class="gold-text">de Nîmes à Carcassonne.</em></h2></div>
      </div>
      <div class="city-cards" data-stagger>
        {"".join(_vcard(c) for c in C.CITIES)}
      </div>
      <div class="stack-3" style="margin-top:26px">
        <h3>Propriétaires : nos services dans votre ville</h3>
        {C.liens_metiers("", ["gestion"], list(C.PRO_VILLES))}
        {C.liens_metiers("", ["estimation"], list(C.PRO_VILLES))}
        {C.liens_metiers("", ["syndic"], list(C.PRO_VILLES))}
      </div>
    </section>'''
HEADER = C.header("", True).replace('<div class="tb-r">', '<div class="tb-r">' + C.selecteur_langues("", "", "fr"), 1)
FOOTER = C.footer("", True) + "\n" + C.chat_widget("") + C.contact_dialog("") + C.avis_dialog()

PH = svg('<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z"/>')
ARROW = svg('<path d="M4 12h16M14 6l6 6-6 6"/>')
LEFT = svg('<path d="M20 12H4M10 6l-6 6 6 6"/>')
MENU = svg('<path d="M4 8h16M4 16h16"/>')
I_HOME = svg('<path d="M3 11l9-8 9 8M5 10v10h14V10M10 20v-6h4v6"/>')
I_KEY = svg('<circle cx="8" cy="12" r="4"/><path d="M12 12h9M18 12v3M21 12v2"/>')
I_BLD = svg('<path d="M5 21V4h9v17M14 9h5v12M8 8h3M8 12h3M8 16h3M3 21h18"/>')

faq_html = "".join(f'''
        <details data-cat="{e(c)}">
          <summary><span class="cat">{e(c)}</span><h3>{e(q)}</h3></summary>
          <div class="answer"><p>{e(a)}</p><a class="text-link" href="#contact">En parler à un conseiller</a></div>
        </details>''' for c, q, a in FAQ)
chips_html = '<button type="button" data-filter="all" aria-pressed="true">Tous les conseils</button>' + "".join(
    f'<button type="button" data-filter="{c}" aria-pressed="false">{c}</button>' for c in CATS)

def card(photo, alt, loc):
    badge = '<span class="badge loc">LOCATION</span>' if loc else '<span class="badge">VENTE</span>'
    price = "[LOYER] € par mois" if loc else "[PRIX] €"
    return f'''
          <article class="card" data-tilt>
            <div class="ph">{img(photo, alt, larg=400)}{badge}</div>
            <div class="card-body">
              <span class="price">{price}</span>
              <h3 class="heading">[TYPE DE BIEN] · [VILLE]</h3>
              <span class="muted small">[SURFACE] m² · [PIÈCES] pièces</span>
            </div>
            <div class="card-actions"><a class="btn btn-navy btn-sm" href="#contact">Voir le bien</a><a class="text-link" href="#contact">Être rappelé</a></div>
          </article>'''

_ann = C.load_annonces()
_VILLES_RECH = sorted({a["ville"] for a in _ann if a.get("ville") and a.get("description_html") is not None}, key=C.cle_ville) or CITIES      # communes où l'agence a un bien : les mêmes que dans « Nos annonces »
_vente = [a for a in _ann if a["type"] == "vente"][:5]; _loc = [a for a in _ann if a["type"] == "location"][:3]
_la = C.liens_annonces("")
_liens_ann = ('<nav class="ann-pages" aria-labelledby="t-ann-pages"><h3 class="heading" id="t-ann-pages">Nos biens par type et par ville</h3><div class="chip-links">' + "".join(_la) + "</div></nav>") if _la else ""
cards = "".join(C.annonce_card(a, "", "(max-width: 900px) 240px, 380px") for a in (_vente + _loc)) if _ann else (card("immeuble", "Photo d'illustration : immeuble moderne avec balcons", False)
         + card("salon2", "Photo d'illustration : séjour lumineux", True))

jsonld = {
    "@context": "https://schema.org",
    "@graph": [
        {"@type": "WebSite", "@id": SITE + "/#website", "url": SITE + "/", "name": "LOTIER Immobilier", "inLanguage": "fr-FR", "publisher": {"@id": SITE + "/#agence"}},
                {**C.AGENCE_LD,
            "description": "Agence immobilière indépendante : vente, location, gestion locative et syndic de copropriété à Béziers, Montpellier, Nîmes, Carcassonne, Narbonne et Agde.",
            "areaServed": [{"@type": "City", "name": c} for c in CITIES],
            "knowsAbout": ["Vente immobilière", "Location", "Gestion locative", "Syndic de copropriété", "Estimation immobilière"],
        },
        *C.office_nodes(),
        {"@type": "FAQPage", "@id": SITE + "/#faq", "inLanguage": "fr-FR",
         "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for _, q, a in FAQ]},
    ],
}
jsonld_s = json.dumps(jsonld, ensure_ascii=False, indent=2)

TITLE = "Agence immobilière Béziers, Montpellier, Nîmes | LOTIER"
DESC = "Agence immobilière indépendante à Béziers, Montpellier, Nîmes et Carcassonne : vente, location, gestion locative et syndic de copropriété. Estimez votre bien."
LOGO = '<img src="assets/lotier-logo.png" alt="LOTIER Immobilier" width="165" height="56">'

TRUST = "".join(f"<li>{t}</li>" for t in ["Depuis 2018", "900+ lots gérés", "40+ copropriétés"])

page = f'''<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(TITLE)}</title>
  <meta name="description" content="{e(DESC)}">
  <meta name="theme-color" content="#eef3f9">
  <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
  <link rel="canonical" href="{SITE}/">
{"".join(f'  <link rel="alternate" hreflang="{h}" href="{u}">' + chr(10) for h, u in C.alternates_langues(""))}  <link rel="alternate" type="text/markdown" href="{SITE}/index.md">
  <meta property="og:type" content="website">
  <meta property="og:locale" content="fr_FR">
  <meta property="og:site_name" content="LOTIER Immobilier">
  <meta property="og:title" content="{e(TITLE)}">
  <meta property="og:description" content="{e(DESC)}">
  <meta property="og:url" content="{SITE}/">
  <meta property="og:image" content="{SITE}/assets/og-lotier.jpg">
{C.og_taille("assets/og-lotier.jpg")}  <meta name="twitter:card" content="summary_large_image">
  <link rel="icon" type="image/png" href="assets/favicon.png">
  <link rel="manifest" href="site.webmanifest">
  <link rel="ai-catalog" href="/.well-known/ai-catalog.json">
  <link rel="apple-touch-icon" href="assets/favicon.png">
  <link rel="preload" href="assets/fonts/dm-sans-latin.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="css/styles.min.css?v={C.V_CSS}">
  <meta name="google-adsense-account" content="ca-pub-7116195042010490">
  <script>(function(){{try{{var d=document.documentElement;if(!sessionStorage.getItem('lotier-intro')&&!location.hash&&!(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches)){{d.classList.add('has-intro');setTimeout(function(){{if(!window.__lotierIntro)d.classList.remove('has-intro')}},4000)}}}}catch(e){{}}}})()</script>
  <style>{INTRO_CSS}</style>
  <script type="application/ld+json">
{jsonld_s}
  </script>
</head>
<body id="top">
  <a class="skip-link" href="#contenu">Aller au contenu</a>

{HEADER}

  <main id="contenu">

    <section class="home-hero" id="accueil-hero" aria-labelledby="titre-accueil">
      <div class="hh-photo"><picture><source media="(max-width: 700px) and (max-aspect-ratio: 2/3)" type="image/webp" srcset="assets/intro/bez-pont-p.webp" width="450" height="600"><source media="(max-width: 700px) and (max-aspect-ratio: 2/3)" srcset="assets/intro/bez-pont-p.jpg" width="450" height="600"><source type="image/webp" srcset="assets/intro/bez-pont.webp"><img src="assets/intro/bez-pont.jpg" width="1400" height="933" alt="La cathédrale Saint-Nazaire et le Pont-Vieux à Béziers" fetchpriority="high"></picture></div>
      <div class="hh-shade" aria-hidden="true"></div>
      <div class="container hh-inner">
        <div class="hh-copy">
          <h1 class="display" id="titre-accueil"><span class="label" style="display:block;line-height:1.5;margin-bottom:12px">Agence immobilière à Béziers, Montpellier, Nîmes et Carcassonne</span> Votre bien, <em class="gold-text">notre métier.</em></h1>
          <p class="lead">Vente, location, gestion locative et syndic de copropriété à Béziers, Montpellier, Nîmes, Carcassonne, Narbonne et Agde.</p>
          <div class="acts">
            <a class="btn btn-gold btn-lg mag" href="#estimer">Estimer mon bien {ARROW}</a>
            <a class="btn btn-ghost btn-lg mag" href="nos-annonces/">Voir nos annonces</a>
          </div>
          <p class="hero-call">Une question ? Appelez-nous <a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a></p>
          <button type="button" class="hh-replay" data-replay-intro hidden>&#9654;&#xFE0E; Rejouer l'animation</button>
        </div>
      </div>
    </section>

    <div class="container">
      <form class="glass search" id="recherche" aria-label="Rechercher un bien" action="nos-annonces/" method="get">
        <input type="hidden" name="offre" id="offre" value="vente">
        <div class="search-tabs">
          <button type="button" data-mode="vente" aria-pressed="true">Acheter</button>
          <button type="button" data-mode="location" aria-pressed="false">Louer</button>
        </div>
        <div class="search-fields">
          <div class="field">
            <label for="ville">Ville</label>
            <select id="ville" name="ville"><option value="">Toutes les villes</option>{"".join(f"<option>{e(c)}</option>" for c in _VILLES_RECH)}</select>
          </div>
          <div class="field">
            <label for="type">Type de bien</label>
            <select id="type" name="bien"><option value="">Tous les biens</option><option value="appartement">Appartement</option><option value="maison">Maison</option><option value="immeuble">Immeuble</option><option value="terrain">Terrain</option><option value="commerce">Local, bureaux, commerce</option><option value="parking">Parking, box</option></select>
          </div>
          <div class="field">
            <label for="budget">Budget maximum</label>
            <input id="budget" name="max" type="text" inputmode="numeric" autocomplete="off" placeholder="Ex. 250 000 €">
          </div>
          <button type="submit" class="btn btn-navy" id="search-submit">Rechercher</button>
        </div>
      </form>
    </div>

    <section class="section container" aria-label="Chiffres clés">
      <div class="stats" data-stagger>
        <div class="glass stat"><strong data-count="2018" data-from="1990">2018</strong><span>Création de l'agence par trois associés</span></div>
        <div class="glass stat"><strong data-count="40" data-suf="+">40+</strong><span>Copropriétés en syndic</span></div>
        <div class="glass stat"><strong data-count="900" data-suf="+">900+</strong><span>Lots gérés</span></div>
        <div class="glass stat"><strong data-count="10">10</strong><span>Collaborateurs, de la vente au syndic</span></div>
      </div>
    </section>

    <section class="section container" id="metiers" aria-labelledby="t-metiers">
      <div class="section-head" data-r>
        <div class="stack-3"><span class="label">Vente · Location · Syndic</span><h2 class="title" id="t-metiers">Un seul interlocuteur, <em class="gold-text">trois métiers.</em></h2></div>
        <a class="text-link" href="notre-service/">Notre façon de travailler</a>
      </div>
      <div class="trio" data-stagger>
        <article class="glass"><span class="ico">{I_HOME}</span><h3>Vente</h3><p>Estimation, mandat, visites, signature : un conseiller vous accompagne jusqu'à l'acte.</p><a class="text-link" href="vente/">Vendre mon bien</a></article>
        <article class="glass"><span class="ico">{I_KEY}</span><h3>Location</h3><p>Nous trouvons le locataire, rédigeons le bail et suivons votre bien. Gestion locative à 39,99 € TTC par mois.</p><a class="text-link" href="location/">Mettre en location</a></article>
        <article class="glass"><span class="ico">{I_BLD}</span><h3>Syndic</h3><p>Assemblées, charges, travaux : une gestion claire et transparente pour votre copropriété.</p><a class="text-link" href="syndic/">Confier mon immeuble</a></article>
      </div>
    </section>

    <section class="section container" id="annonces" aria-labelledby="t-annonces">
      <div data-carousel>
        <div class="section-head" data-r>
          <div class="stack-3"><span class="label">Nos annonces</span><h2 class="title" id="t-annonces">Les biens du moment</h2></div>
          <div class="carousel-btns">
            <button type="button" data-dir="-1" aria-label="Annonces précédentes">{LEFT}</button>
            <button type="button" data-dir="1" aria-label="Annonces suivantes">{ARROW}</button>
          </div>
        </div>
        <div class="track" tabindex="0" aria-label="Liste des annonces">{cards}
        </div>
      </div>
      {_liens_ann}
      <div class="section-cta"><a class="btn btn-navy btn-lg mag" href="nos-annonces/">Voir toutes les annonces {ARROW}</a></div>
    </section>

    <section class="estim" aria-labelledby="t-estim">
      <div class="container">
        <div data-r>
          <h2 id="t-estim">Combien vaut votre bien ?</h2>
          <p>Un conseiller compare votre bien aux ventes récentes de votre quartier et vous explique le prix du marché.</p>
          <p class="alt-call">Ou appelez-nous : <a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a></p>
        </div>
        <form class="estim-card" id="estimer" data-r aria-labelledby="est-t" action="{C.COLLAB_ESTIMER}" method="get" toolname="demander_estimation" tooldescription="Demander une estimation gratuite de son bien à LOTIER Immobilier : un conseiller rappelle pour affiner avec une visite.">
          <div class="ph">{img("cles", "Photo d'illustration : remise de clés d'un logement")}</div>
          <h3 id="est-t">Demandez votre estimation</h3>
          <input type="hidden" name="mode" value="vente">
          <div class="field"><label for="est-adresse">Adresse du bien</label><input id="est-adresse" name="adresse" toolparamdescription="Adresse du bien à estimer" type="text" autocomplete="street-address" placeholder="Ex. 12 rue Française, Béziers"></div>
          <div class="field"><label for="est-tel">Votre téléphone</label><input id="est-tel" name="telephone" toolparamdescription="Téléphone pour être rappelé" type="tel" autocomplete="tel" placeholder="06 00 00 00 00"></div>
          <button type="submit" class="btn btn-navy btn-lg btn-block">Demander mon estimation</button>
        </form>
      </div>
    </section>

    <section class="section container" id="conseils" aria-labelledby="t-conseils">
      <div class="section-head" data-r>
        <div class="stack-3">
          <span class="label">Conseils immo</span>
          <h2 class="title" id="t-conseils">Nos réponses à <em class="gold-text">vos questions.</em></h2>
          <p class="muted">Acheter, vendre, louer ou gérer une copropriété : des réponses courtes, écrites par les conseillers de l'agence.</p>
        </div>
      </div>
      <div class="chips" role="group" aria-label="Filtrer par profil">{chips_html}</div>
      <div class="faq" data-r>{faq_html}
      </div>
      <div class="glass faq-cta">
        <p>Votre situation est particulière ? Un conseiller vous répond.</p>
        <a class="btn btn-navy btn-lg mag" href="#contact">Poser ma question</a>
      </div>
      <div class="home-outils" data-r>
        <a class="home-outil" href="guides/"><span class="guide-cat">Guides pratiques</span><strong>Vendre, acheter, louer, gérer : dix guides à lire ou à imprimer</strong><span class="text-link">Lire les guides</span></a>
        <a class="home-outil" href="boite-a-outils/"><span class="guide-cat">Outils gratuits</span><strong>Rentabilité locative, notaire, emprunt, loyer, mensualité, plus-value, GLI</strong><span class="text-link">Ouvrir la boîte à outils</span></a>
        <a class="home-outil" href="simulateur-pret-immobilier/"><span class="guide-cat">Outil gratuit</span><strong>Simulateur de prêt et de frais de notaire</strong><span class="text-link">Faire ma simulation</span></a>
      </div>
    </section>

    <section class="section container" aria-labelledby="t-agences">
      <div class="agencies">
        <div class="photo" data-r>{img("bez-pont", "Photo d'illustration : le Pont Vieux et la cathédrale Saint-Nazaire de Béziers")}<span class="glass">Béziers · siège de l'agence</span></div>
        <div data-r>
          <span class="label">Nos agences</span>
          <h2 class="title" id="t-agences" style="margin-top:14px">Une agence locale, de <em class="gold-text">Nîmes à Carcassonne.</em></h2>
          <p class="muted" style="margin-top:14px;max-width:46ch">Trois espaces géographiques, des équipes réactives en Languedoc.</p>
          <ul class="agency-list">
            <li><span class="city">Béziers</span><span class="small muted">40 rue Française, 1er étage, 34500</span></li>
            <li><span class="city">Montpellier</span><span class="small muted">469 rue Favre de Saint-Castor, 34080 · sur rendez-vous</span></li>
            <li><span class="city">Nîmes</span><span class="small muted">3 rue Bosquet, 30230 Rodilhan · sur rendez-vous</span></li>
          </ul>
          <div class="acts" style="margin-top:24px"><a class="btn btn-navy mag" href="#contact">Contacter l'agence</a></div>
        </div>
      </div>
    </section>

    {VILLES}

    {avis_google_section()}

    {C.partners_strip("")}

    {C.recruit_banner('')}

    {NEWS}

    <section class="section container" id="agents" aria-label="Devenir agent">
      <div class="glass recruit" data-r>
        <div class="photo">{img("agent", "Photo d'illustration : un conseiller remet les clés à un couple")}</div>
        <div class="recruit-text">
          <span class="label">Devenir agent</span>
          <h2 class="title">Devenez agent immobilier indépendant</h2>
          <p class="muted">Une offre clé en main pour exercer à votre compte, avec les outils, la formation et le réseau d'une agence indépendante.</p>
          <a class="btn btn-navy btn-lg mag" href="rejoindre/">Découvrir l'offre {ARROW}</a>
        </div>
      </div>
    </section>

    <section class="contact" id="contact" aria-labelledby="t-contact">
      <div class="container">
        <div class="contact-intro" data-r>
          <h2 id="t-contact">Parlons de <em class="gold-text">votre projet.</em></h2>
          <p class="lead">Vente, location ou syndic : appelez-nous ou écrivez-nous, un conseiller vous répond.</p>
          <a class="big-phone gold-text" href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a>
          <div class="acts">
            <a class="btn btn-gold btn-lg mag" href="mailto:contact@lotier-immobilier.com" data-contact-open="contact" data-url="https://lotier.immo/">Écrire à l'agence</a>
            <a class="btn btn-ghost btn-lg mag" href="#estimer">Estimer mon bien</a>
          </div>
        </div>
        <dl class="contact-details" data-stagger>
          <div class="glass"><dt>BÉZIERS · SIÈGE</dt><dd>LOTIER Immobilier<br>40 rue Française, 1er étage<br>34500 Béziers</dd></div>
          <div class="glass"><dt>MONTPELLIER · SUR RENDEZ-VOUS</dt><dd>LOTIER Immobilier<br>469 rue Favre de Saint-Castor<br>34080 Montpellier</dd></div>
          <div class="glass"><dt>NÎMES · SUR RENDEZ-VOUS</dt><dd>LOTIER Immobilier<br>3 rue Bosquet<br>30230 Rodilhan</dd></div>
          <div class="glass"><dt>CONTACT</dt><dd><a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a><br><a href="mailto:contact@lotier-immobilier.com">contact@lotier-immobilier.com</a></dd></div>
        </dl>
      </div>
    </section>

  </main>

{FOOTER}
  <script src="js/main.min.js?v={C.V_JS}"></script>
  <script src="js/gsap.min.js?v={C.V_GSAP}" defer></script>
  <script src="js/intro.min.js?v={C.V_INTRO_JS}" defer></script>
</body>
</html>
'''
head, sep, rest = page.partition('</script>')
rest = rest.replace(' ?', '&nbsp;?')
page = head + sep + rest
# L'accueil charge une feuille réduite à ce qu'il peut utiliser (css/accueil.min.css) ; les autres pages gardent la feuille complète.
from css_page import css_pour_page
import hashlib as _hl
_lien = f'href="css/styles.min.css?v={C.V_CSS}"'
assert page.count(_lien) == 1
_js = "".join(open(f"{ROOT}/js/{f}", encoding="utf-8").read() for f in ("main.js", "intro.js"))
_css = css_pour_page(open(f"{ROOT}/css/styles.min.css", encoding="utf-8").read().strip(), page, _js)
if not os.path.exists(f"{ROOT}/css/accueil.min.css") or open(f"{ROOT}/css/accueil.min.css", encoding="utf-8").read() != _css:
    open(f"{ROOT}/css/accueil.min.css", "w", encoding="utf-8").write(_css)
page = page.replace(_lien, f'href="css/accueil.min.css?v={_hl.sha1(_css.encode()).hexdigest()[:10]}"')
open(f'{ROOT}/index.html', 'w', encoding='utf-8').write(page)
print(len(page))
