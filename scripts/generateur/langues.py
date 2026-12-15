# -*- coding: utf-8 -*-
"""Pages essentielles en anglais (/en/) et en espagnol (/es/) : accueil, vente, location, syndic, honoraires, contact, annonces.

Les textes viennent des pages françaises correspondantes (mêmes faits, mêmes tarifs) ; rien n'est ajouté. Chaque page porte l'avis « traduit par IA,
la version française fait foi ». Les pages d'annonces traduites sont produites par annonces_i18n.py ; la liste des annonces traduites par
`page_annonces`, appelée à la fin de annonces_i18n.generer."""
import os, html as _h
from common import *

L = ("en", "es")
TEL, TELD = PHONE_TEL, PHONE_DISPLAY
MAIL = "contact@lotier-immobilier.com"
PHI = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z"/></svg>'

# Chemins de chaque page, par langue
SLUG = {"home": ("en/", "es/"), "sale": ("en/sale/", "es/venta/"), "rental": ("en/rental/", "es/alquiler/"),
        "condo": ("en/condo-management/", "es/administracion-de-fincas/"), "fees": ("en/fees/", "es/honorarios/"),
        "contact": ("en/contact/", "es/contacto/"), "listings": ("en/listings/", "es/anuncios/")}
FR = {"home": "", "sale": "vente/", "rental": "location/", "condo": "syndic/", "fees": "nos-honoraires/", "contact": "contact/", "listings": "nos-annonces/"}

T = {
 "en": dict(
  html="en", tag="Independent agency in Occitanie, France", nav=[("sale", "Sale"), ("rental", "Rental"), ("condo", "Condo management"), ("listings", "Listings"), ("fees", "Fees"), ("contact", "Contact")],
  home_aria="LOTIER Immobilier, home", menu="Open the menu", nav_aria="Main navigation", cta="Contact us", skip="Skip to content", crumb="Breadcrumb", home_l="Home",
  avis_t="Translated by AI", avis="This page was translated from our French page by artificial intelligence, for convenience. It may contain errors: the French version prevails. Fees and rules are those of French law.",
  voir_fr="Read the French page", f_brand="Independent real estate agency: the local expertise of an agency, the flexibility of a network of agents.",
  f_cities="Our cities", f_site="Our site", f_legal=[("mentions-legales/", "Legal notice (in French)"), ("lotier-rgpd/", "Data protection policy (in French)"), ("cookies/", "Cookies and trackers (in French)")],
  f_lines="SARL LOTIER, SIRET 452 117 294 00044. Professional card CPI3401 2016 000 014 824. Financial guarantee: SOCAF, no. 105 708 080.", f_copy="© 2026 LOTIER Immobilier.",
  call="Call", ask="Contact us", more="Learn more", top="Back to top",
 ),
 "es": dict(
  html="es", tag="Agencia independiente en Occitania, Francia", nav=[("sale", "Venta"), ("rental", "Alquiler"), ("condo", "Comunidades de propietarios"), ("listings", "Anuncios"), ("fees", "Honorarios"), ("contact", "Contacto")],
  home_aria="LOTIER Immobilier, inicio", menu="Abrir el menú", nav_aria="Navegación principal", cta="Contacto", skip="Ir al contenido", crumb="Ruta de navegación", home_l="Inicio",
  avis_t="Traducido por IA", avis="Esta página ha sido traducida por inteligencia artificial a partir de nuestra página en francés, a título informativo. Puede contener errores: prevalece la versión francesa. Los honorarios y las normas son los del derecho francés.",
  voir_fr="Ver la página en francés", f_brand="Agencia inmobiliaria independiente: la experiencia local de una agencia, la flexibilidad de una red de agentes.",
  f_cities="Nuestras ciudades", f_site="Nuestro sitio", f_legal=[("mentions-legales/", "Aviso legal (en francés)"), ("lotier-rgpd/", "Protección de datos (en francés)"), ("cookies/", "Cookies y rastreadores (en francés)")],
  f_lines="SARL LOTIER, SIRET 452 117 294 00044. Tarjeta profesional CPI3401 2016 000 014 824. Garantía financiera: SOCAF, n.º 105 708 080.", f_copy="© 2026 LOTIER Immobilier.",
  call="Llamar", ask="Contacto", more="Más información", top="Volver arriba",
 ),
}
VILLES = ("Béziers", "Montpellier", "Nîmes", "Carcassonne")


def _n(v, lang):   # montant : 3000 -> €3,000 / 3.000 €
    s = f"{v:,.0f}" if v == int(v) else f"{v:,.2f}"
    if lang == "es": s = s.replace(",", "X").replace(".", ",").replace("X", ".")
    return f"€{s}" if lang == "en" else f"{s} €"


def header_i18n(lang, path):
    t = T[lang]; pre = "../" * (len(path.strip("/").split("/")) if path else 0)
    i = 0 if lang == "en" else 1
    nav = "".join(f'<a href="{pre}{SLUG[k][i]}">{e(lbl)}</a>' for k, lbl in t["nav"])
    return f'''  <div class="topbar lg-page">
    <div class="container">
      <span class="tb-l"><span class="tb-txt">{e(t["tag"])}</span></span>
      <div class="tb-r">
        {selecteur_langues(pre, path, lang)}
        <a class="tb-btn tb-tel" href="tel:{TEL}">{PHI}{TELD}</a>
      </div>
    </div>
  </div>

  <header class="site-header">
    <div class="container">
      <a class="logo" href="{pre}{SLUG["home"][i]}" aria-label="{e(t["home_aria"])}">{LOGO_FN(pre)}</a>
      <button type="button" class="nav-toggle" aria-expanded="false" aria-controls="nav" aria-label="{e(t["menu"])}">{MENU}</button>
      <nav class="site-nav" id="nav" aria-label="{e(t["nav_aria"])}">
        {nav}
        <a class="btn btn-gold btn-header mag" href="{pre}{SLUG["contact"][i]}">{e(t["cta"])} {ARROW}</a>
      </nav>
    </div>
  </header>
'''


def footer_i18n(lang, path):
    t = T[lang]; pre = "../" * (len(path.strip("/").split("/")) if path else 0); i = 0 if lang == "en" else 1
    villes = "".join(f'<a href="{pre}agence-immobiliere-{v.lower().replace("î", "i").replace("é", "e")}.html">{v}</a>' for v in VILLES)
    site = "".join(f'<a href="{pre}{SLUG[k][i]}">{e(lbl)}</a>' for k, lbl in t["nav"])
    legal = "".join(f'<a href="{pre}{u}">{e(lbl)}</a>' for u, lbl in t["f_legal"])
    return f'''  <footer class="footer">
    <div class="container">
      <div class="footer-grid">
        <div class="f-brand">
          <a class="logo" href="{pre}{SLUG["home"][i]}" aria-label="{e(t["home_aria"])}">{LOGO_FN(pre)}</a>
          <p>{e(t["f_brand"])}</p>
          <address>40 rue Française, 1er étage<br>34500 Béziers<br><a href="tel:{TEL}">{TELD}</a></address>
        </div>
        <nav aria-label="{e(t["f_cities"])}"><h2>{e(t["f_cities"])}</h2>{villes}</nav>
        <nav aria-label="{e(t["f_site"])}"><h2>{e(t["f_site"])}</h2>{site}{legal}</nav>
      </div>
      <div class="footer-bottom">
        <p class="footer-line">{e(t["f_lines"])}</p>
        <p class="footer-line">{e(t["f_copy"])} <a class="to-top" href="#top" aria-label="{e(t["top"])}"><svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 19V5M5 12l7-7 7 7"/></svg></a></p>
      </div>
    </div>
  </footer>

  <div class="mbar">
    <a class="a1" href="tel:{TEL}">{PHI}{e(t["call"])}</a>
    <a class="a2" href="{pre}{SLUG["contact"][i]}">{e(t["ask"])}</a>
  </div>
'''


# ---------- briques de mise en page ----------
def hero(lang, path, titre, lead, crumb=None):
    t = T[lang]; pre = "../" * len(path.strip("/").split("/")) if path else ""
    i = 0 if lang == "en" else 1
    bc = f'<nav class="breadcrumb" aria-label="{e(t["crumb"])}"><a href="{pre}{SLUG["home"][i]}">{e(t["home_l"])}</a><span aria-hidden="true">/</span><span aria-current="page">{e(crumb or titre)}</span></nav>' if path else ""
    return f'''    <section class="page-hero">
      <span class="orb o1" aria-hidden="true"></span><span class="orb o2" aria-hidden="true"></span>
      <div class="container">
        {bc}
        <h1 class="display page-title">{titre}</h1>
        <p class="lead">{e(lead)}</p>
      </div>
    </section>
'''

def sec(label, titre, inner, sid):
    return f'''    <section class="section container" aria-labelledby="{sid}">
      <div class="section-head"><div class="stack-3"><span class="label">{e(label)}</span><h2 class="title" id="{sid}">{e(titre)}</h2></div></div>
      {inner}
    </section>
'''

def stepper(items): return '<ol class="stepper">' + "".join(f"<li><h3>{e(a)}</h3><p>{e(b)}</p></li>" for a, b in items) + "</ol>"
def trio(items, cls="trio compact"): return f'<div class="{cls}" data-stagger>' + "".join(f"<article class=\"glass\"><h3>{e(a)}</h3><p>{b}</p></article>" for a, b in items) + "</div>"
def faq(items, cat):
    return '<div class="faq">' + "".join(f'<details><summary><span class="cat">{e(cat)}</span><h3>{e(q)}</h3></summary><div class="answer"><p>{a}</p></div></details>' for q, a in items) + "</div>"
def cta(titre, texte, bouton, href, tel=True):
    return f'''    <section class="section container">
      <div class="glass cta-box">
        <div><h2>{e(titre)}</h2><p>{e(texte)}</p></div>
        <div class="acts"><a class="btn btn-gold btn-lg mag" href="{href}">{e(bouton)} {ARROW}</a><a class="btn btn-ghost btn-lg mag" href="tel:{TEL}">{PHI}{TELD}</a></div>
      </div>
    </section>
'''
def table(head, rows, cls=""):
    th = "".join(f'<th scope="col"{" class=\"num\"" if k else ""}>{e(h)}</th>' for k, h in enumerate(head))
    tr = "".join("<tr>" + "".join(f'<td{" class=\"num\"" if k else ""}>{c}</td>' for k, c in enumerate(r)) + "</tr>" for r in rows)
    return f'<div class="table-wrap"><table class="legal-table hon-table {cls}"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'


def avis_bloc(lang, path):
    t = T[lang]; fr = "../" * len(path.strip("/").split("/")) + FR_PATH[path]
    return f'<section class="section container"><p class="lg-note"><strong>{e(t["avis_t"])}.</strong> {e(t["avis"])} <a class="text-link" href="{fr}">{e(t["voir_fr"])}</a></p></section>\n'


def _page(lang, key, titre_seo, desc, hero_html, body, og="assets/og-lotier.jpg", jsonld=None):
    i = 0 if lang == "en" else 1
    path = SLUG[key][i]; other = SLUG[key][1 - i]; other_lang = "es" if lang == "en" else "en"
    alt = [("fr", f"{SITE}/{FR[key]}"), ("en", f"{SITE}/{SLUG[key][0]}"), ("es", f"{SITE}/{SLUG[key][1]}"), ("x-default", f"{SITE}/{FR[key]}")]
    FR_PATH[path] = FR[key]
    ld = jsonld or [breadcrumb_ld([(T[lang]["home_l"], f"{SITE}/{SLUG['home'][i]}"), (titre_seo.split(" | ")[0], f"{SITE}/{path}")])] if key != "home" else [
        {"@context": "https://schema.org", "@type": "WebSite", "name": "LOTIER Immobilier", "url": f"{SITE}/{path}", "inLanguage": lang}]
    html = shell("../" * len(path.strip("/").split("/")), titre_seo, desc, path, hero_html + body + avis_bloc(lang, path), ld, og, lang=lang, alternates=alt,
                 header_html=header_i18n(lang, path), footer_html=footer_i18n(lang, path), widgets=False)
    os.makedirs(f"{ROOT}/{path}", exist_ok=True)
    open(f"{ROOT}/{path}index.html", "w", encoding="utf-8").write(html)
    return path

FR_PATH = {}


# ---------- contenus ----------
def contenu(lang):
    en = lang == "en"
    n = lambda v: _n(v, lang)
    pct = (lambda x: f"{x} %") if not en else (lambda x: f"{x}%")
    return en, n, pct


def p_home(lang):
    en, n, pct = contenu(lang); i = 0 if en else 1; pre = "../"
    if en:
        h = hero(lang, "", 'Your property, <em class="gold-text">our profession.</em>', "Sale, rental and condominium management, from Nîmes to Carcassonne via Montpellier and Béziers.")
        trio_items = [("Sale", f'Valuation, mandate, viewings, signing: an adviser supports you right up to the deed. <a class="text-link" href="../{SLUG["sale"][0]}">Sell my property</a>'),
                      ("Rental", f'We find the tenant, draw up the lease and look after your property. From €39.99 per month. <a class="text-link" href="../{SLUG["rental"][0]}">Let my property</a>'),
                      ("Condo management", f'General meetings, charges, works: clear and transparent management for your building. <a class="text-link" href="../{SLUG["condo"][0]}">Entrust my building</a>')]
        s1 = sec("Sale · Rental · Condo management", "One contact, three professions.", trio(trio_items, "trio"), "t-metiers")
        facts = [("2018", "Agency founded by three partners"), ("40+", "Condominiums under management"), ("900+", "Units managed"), ("10", "Team members, from sales to condo management")]
        s2 = sec("Our agency", "Independent, local, transparent", '<div class="trio compact" data-stagger>' + "".join(f"<article class=\"glass\"><h3>{a}</h3><p>{b}</p></article>" for a, b in facts) + "</div>", "t-chiffres")
        s3 = sec("Our listings", "Properties for sale and to rent", f'<p class="lead-sm">Browse our current listings, with a translated page for most of them. <a class="text-link" href="../{SLUG["listings"][0]}">See all listings</a>.</p>', "t-annonces")
        c = cta("A property project?", "An adviser will answer you without obligation. Most of our team speaks French; write to us in English and we will reply.", "Contact us", "../" + SLUG["contact"][0])
        title, desc = "Real estate agency in Béziers, Montpellier, Nîmes and Carcassonne | LOTIER", "Independent real estate agency in Béziers, Montpellier, Nîmes and Carcassonne (France): sale, rental, property management and condominium management."
    else:
        h = hero(lang, "", 'Su inmueble, <em class="gold-text">nuestro oficio.</em>', "Venta, alquiler y administración de comunidades de propietarios, de Nîmes a Carcasona pasando por Montpellier y Béziers.")
        trio_items = [("Venta", f'Valoración, mandato, visitas, firma: un asesor le acompaña hasta la escritura. <a class="text-link" href="../{SLUG["sale"][1]}">Vender mi inmueble</a>'),
                      ("Alquiler", f'Buscamos al inquilino, redactamos el contrato y cuidamos de su inmueble. Desde 39,99 € al mes. <a class="text-link" href="../{SLUG["rental"][1]}">Poner en alquiler</a>'),
                      ("Comunidades de propietarios", f'Juntas generales, gastos, obras: una gestión clara y transparente para su edificio. <a class="text-link" href="../{SLUG["condo"][1]}">Confiar mi edificio</a>')]
        s1 = sec("Venta · Alquiler · Administración de fincas", "Un solo interlocutor, tres oficios.", trio(trio_items, "trio"), "t-metiers")
        facts = [("2018", "Agencia fundada por tres socios"), ("40+", "Comunidades de propietarios administradas"), ("900+", "Viviendas y locales gestionados"), ("10", "Colaboradores, de la venta a la administración de fincas")]
        s2 = sec("Nuestra agencia", "Independiente, local, transparente", '<div class="trio compact" data-stagger>' + "".join(f"<article class=\"glass\"><h3>{a}</h3><p>{b}</p></article>" for a, b in facts) + "</div>", "t-chiffres")
        s3 = sec("Nuestros anuncios", "Inmuebles en venta y en alquiler", f'<p class="lead-sm">Consulte nuestros anuncios actuales; la mayoría tiene una página traducida. <a class="text-link" href="../{SLUG["listings"][1]}">Ver todos los anuncios</a>.</p>', "t-annonces")
        c = cta("¿Un proyecto inmobiliario?", "Un asesor le responderá sin compromiso. Gran parte del equipo habla francés; escríbanos en español y le responderemos.", "Contacto", "../" + SLUG["contact"][1])
        title, desc = "Agencia inmobiliaria en Béziers, Montpellier, Nîmes y Carcasona | LOTIER", "Agencia inmobiliaria independiente en Béziers, Montpellier, Nîmes y Carcasona (Francia): venta, alquiler, gestión de alquileres y administración de comunidades de propietarios."
    return _page(lang, "home", title, desc, h, s1 + s2 + s3 + c)


def p_sale(lang):
    en, n, pct = contenu(lang); i = 0 if en else 1
    if en:
        h = hero(lang, SLUG["sale"][0], 'Selling your property, <em class="gold-text">with peace of mind.</em>', "An adviser supports you from the valuation to the signing of the deed, with a fee scale you know from the first conversation.", "Sale")
        steps = stepper([("Valuation", "We value your property using recent sales in your neighbourhood, and explain our reasoning."),
                         ("Mandate", "We agree together on the price, the duration and how to present your property. The fees are stated in the mandate."),
                         ("Marketing and viewings", "Publication of the listing, selection of buyers, organisation of viewings and a report after each one."),
                         ("Offer and preliminary contract", "We help you analyse the offers, check the financing and prepare the preliminary sales contract (compromis de vente)."),
                         ("Signing of the deed", "We follow the file with the notary until the keys are handed over.")])
        s1 = sec("The steps", "Your sale, step by step", steps, "t-etapes")
        s2 = sec("Transparency", "Our fees, plainly", f'<p class="lead-sm">Our sale fees are on a sliding scale, in euros including tax, paid by the seller and included in the advertised price. The full scale is published: <a class="text-link" href="../{SLUG["fees"][0].split("/",1)[1]}#vente">see the sale fee scale</a>.</p>', "t-hon")
        s3 = sec("Your project", "A sale tailored to you", trio([("A single contact", "The same adviser from the first call to the signing."), ("Regular follow-up", "A report after each viewing, a review of offers, advice on adjusting the price if needed."), ("Modern tools", "Online valuation, listing published on the main portals, remote exchanges whenever you wish.")]), "t-sm")
        fq = faq([("How much are the sale fees at LOTIER Immobilier?", "The scale is sliding and published: 5% of the price from €200,001, 6% from €150,001 to €200,000, 7% from €100,001 to €150,000, 8% from €70,001 to €100,000 and 10% (minimum €3,000) up to €70,000. These fees include tax, are paid by the seller and are included in the advertised price."),
                  ("Is the valuation of my property chargeable?", "No. The valuation is free and without obligation: an adviser relies on recent sales in your neighbourhood and explains the reasoning."),
                  ("In which cities does LOTIER Immobilier sell properties?", "In Béziers, Montpellier, Nîmes and Carcassonne, as well as in the surrounding towns of the Hérault, Gard and Aude départements. An adviser from your area follows your sale."),
                  ("Which documents should I prepare before putting my property on sale?", "The title deed, the mandatory property diagnostics (including the energy performance certificate, DPE), the property tax notice and, for a flat in a condominium, the rules, the minutes of general meetings and the statement of charges. Your adviser goes through the list with you."),
                  ("Sole agency or exclusive mandate: which should I choose?", "A simple mandate lets you entrust the sale to several agencies; an exclusive mandate gives it to a single agency, which concentrates its resources on your property. The duration and fees are in the mandate in every case. We compare both with you before you sign.")], "Question")
        s4 = sec("Frequently asked questions", "Your questions, our answers", fq, "t-faq")
        c = cta("A sale project?", "An adviser will answer you without obligation.", "Contact us", f"../{SLUG['contact'][0].split('/',1)[1]}")
        title, desc = "Sell your property | LOTIER Immobilier", "Selling your property with LOTIER Immobilier in Béziers, Montpellier, Nîmes or Carcassonne: valuation, mandate, viewings, offer and signing, with published fees."
    else:
        h = hero(lang, SLUG["sale"][1], 'Vender su inmueble, <em class="gold-text">con tranquilidad.</em>', "Un asesor le acompaña desde la valoración hasta la firma de la escritura, con una tarifa de honorarios que conoce desde la primera conversación.", "Venta")
        steps = stepper([("Valoración", "Valoramos su inmueble a partir de las ventas recientes de su barrio y le explicamos el razonamiento."),
                         ("Mandato", "Acordamos juntos el precio, la duración y la forma de presentar su inmueble. Los honorarios figuran en el mandato."),
                         ("Comercialización y visitas", "Publicación del anuncio, selección de compradores, organización de las visitas e informe de cada una."),
                         ("Oferta y contrato de arras", "Le ayudamos a analizar las ofertas, a comprobar la financiación y a preparar el contrato previo de venta (compromis de vente)."),
                         ("Firma de la escritura", "Seguimos el expediente con el notario hasta la entrega de llaves.")])
        s1 = sec("Las etapas", "Su venta, paso a paso", steps, "t-etapes")
        s2 = sec("Transparencia", "Nuestros honorarios, sin rodeos", f'<p class="lead-sm">Nuestros honorarios de venta son decrecientes, en euros con impuestos incluidos, corren a cargo del vendedor y están incluidos en el precio anunciado. La tarifa completa es pública: <a class="text-link" href="../{SLUG["fees"][1].split("/",1)[1]}#vente">ver la tarifa de venta</a>.</p>', "t-hon")
        s3 = sec("Su proyecto", "Una venta a su medida", trio([("Un único interlocutor", "El mismo asesor desde la primera llamada hasta la firma."), ("Un seguimiento regular", "Informe tras las visitas, repaso de las ofertas, consejos para ajustar el precio si es necesario."), ("Herramientas modernas", "Valoración en línea, anuncio publicado en los principales portales, gestiones a distancia cuando usted quiera.")]), "t-sm")
        fq = faq([("¿Cuánto cuestan los honorarios de venta en LOTIER Immobilier?", "La tarifa es decreciente y pública: 5 % del precio a partir de 200 001 €, 6 % de 150 001 a 200 000 €, 7 % de 100 001 a 150 000 €, 8 % de 70 001 a 100 000 € y 10 % (mínimo 3 000 €) hasta 70 000 €. Estos honorarios incluyen impuestos, corren a cargo del vendedor y están incluidos en el precio anunciado."),
                  ("¿Es de pago la valoración de mi inmueble?", "No. La valoración es gratuita y sin compromiso: un asesor se basa en las ventas recientes de su barrio y le explica su razonamiento."),
                  ("¿En qué ciudades vende LOTIER Immobilier?", "En Béziers, Montpellier, Nîmes y Carcasona, así como en los municipios cercanos de los departamentos de Hérault, Gard y Aude. Un asesor de su zona sigue su venta."),
                  ("¿Qué documentos debo preparar antes de poner a la venta?", "El título de propiedad, los diagnósticos obligatorios (incluido el certificado de eficiencia energética, DPE), el recibo del impuesto sobre bienes inmuebles y, en una comunidad de propietarios, los estatutos, las actas de las juntas y el estado de gastos. Su asesor revisa la lista con usted."),
                  ("¿Mandato simple o en exclusiva: cuál elegir?", "El mandato simple permite confiar la venta a varias agencias; el mandato en exclusiva la confía a una sola, que concentra sus medios en su inmueble. La duración y los honorarios figuran siempre en el mandato. Comparamos ambos con usted antes de firmar.")], "Pregunta")
        s4 = sec("Preguntas frecuentes", "Sus preguntas, nuestras respuestas", fq, "t-faq")
        c = cta("¿Un proyecto de venta?", "Un asesor le responderá sin compromiso.", "Contacto", f"../{SLUG['contact'][1].split('/',1)[1]}")
        title, desc = "Vender su inmueble | LOTIER Immobilier", "Venda su inmueble con LOTIER Immobilier en Béziers, Montpellier, Nîmes o Carcasona: valoración, mandato, visitas, oferta y firma, con honorarios públicos."
    return _page(lang, "sale", title, desc, h, s1 + s2 + s3 + s4 + c)


def p_rental(lang):
    en, n, pct = contenu(lang)
    if en:
        h = hero(lang, SLUG["rental"][0], 'Letting and managing, <em class="gold-text">with peace of mind.</em>', "We find the tenant, draw up the lease and look after your property. You know what it costs before entrusting us with anything.", "Rental")
        steps = stepper([("Letting", "Viewing of the property, listing, selection of applications and drawing up of the lease."), ("Inventory", "Move-in and move-out inventory, with a comparison."),
                         ("Rental management", "Rent receipts, rent collection, rent review, administrative and financial follow-up."), ("Works and disputes", "With the full formula: follow-up of works and handling of unpaid rent.")])
        s1 = sec("Landlords", "From letting to management", steps, "t-etapes")
        s2 = sec("Transparency", "Two management formulas, published prices", f'<p class="lead-sm">Full management at 7% excl. VAT per month (8.40% incl. VAT), disputes and works included, or rental management at €39.99 incl. VAT per month. Unpaid-rent insurance is available as an option. <a class="text-link" href="../{SLUG["fees"][0].split("/",1)[1]}#gestion">See all management fees</a>.</p>', "t-hon")
        s3 = sec("Tenants", "Looking for a home?", trio([("A clear file", "We tell you which documents to provide from the first viewing."), ("Capped fees", "Letting and inventory fees are capped by law and published on our fees page."), ("A contact person", "A question about your lease or your home: you know who to call.")]), "t-loc")
        fq = faq([("How much does rental management cost at LOTIER Immobilier?", "Two formulas, with published prices: full management at 7% excl. VAT per month (8.40% incl. VAT), which includes disputes and the follow-up of works, or rental management at €39.99 incl. VAT per month, for administrative, day-to-day and financial management and the rent review."),
                  ("What are the letting fees?", "They are capped by law and expressed per square metre of living area: €8.07, €10.09 or €12.10 incl. VAT per m² depending on the area (other area, high-demand area, very high-demand area), plus €3.03 incl. VAT per m² for the inventory. These amounts apply to leases signed from 1 January 2026."),
                  ("Do you offer insurance against unpaid rent?", "Yes, as an option: 4% of the rent including charges with Assurances Chevalier, or 3.5% incl. VAT of the rent including charges with Mila / Zelok. It is optional."),
                  ("What is the difference between the two management formulas?", "Full management adds the handling of unpaid rent (disputes) and the follow-up of works to day-to-day management. The €39.99 incl. VAT per month formula covers rent receipts, rent collection, rent review and administrative and financial follow-up."),
                  ("I am looking for a home to rent: how do I prepare my file?", "Identity document, proof of address, proof of employment status and income: we tell you which documents to provide from the first viewing. The properties to let are on the Listings page.")], "Question")
        s4 = sec("Frequently asked questions", "Your questions, our answers", fq, "t-faq")
        c = cta("A property to let or manage?", "Let's talk about your project, without obligation.", "Contact us", f"../{SLUG['contact'][0].split('/',1)[1]}")
        title, desc = "Rental and property management | LOTIER Immobilier", "Letting and rental management with LOTIER Immobilier: letting, inventory, management from €39.99 incl. VAT per month, published fees."
    else:
        h = hero(lang, SLUG["rental"][1], 'Alquilar y gestionar, <em class="gold-text">con la mente tranquila.</em>', "Buscamos al inquilino, redactamos el contrato y cuidamos de su inmueble. Sabe lo que cuesta antes de confiarnos nada.", "Alquiler")
        steps = stepper([("Puesta en alquiler", "Visita del inmueble, anuncio, selección de candidatos y redacción del contrato."), ("Inventario", "Inventario de entrada y de salida, con comparación."),
                         ("Gestión del alquiler", "Recibos, cobro de las rentas, actualización de la renta, seguimiento administrativo y financiero."), ("Obras e impagos", "Con la fórmula completa: seguimiento de obras y tratamiento de impagos.")])
        s1 = sec("Propietarios", "De la puesta en alquiler a la gestión", steps, "t-etapes")
        s2 = sec("Transparencia", "Dos fórmulas de gestión, tarifas públicas", f'<p class="lead-sm">Gestión completa al 7 % sin IVA al mes (8,40 % con IVA), con impagos y obras incluidos, o gestión de alquileres a 39,99 € con IVA al mes. Se ofrece, como opción, un seguro de impago de rentas. <a class="text-link" href="../{SLUG["fees"][1].split("/",1)[1]}#gestion">Ver todas las tarifas de gestión</a>.</p>', "t-hon")
        s3 = sec("Inquilinos", "¿Busca vivienda?", trio([("Un expediente claro", "Le indicamos los documentos que debe aportar desde la primera visita."), ("Honorarios limitados", "Los honorarios de puesta en alquiler y de inventario están limitados por la ley y publicados en nuestra página de tarifas."), ("Un interlocutor", "Una duda sobre su contrato o su vivienda: sabe a quién llamar.")]), "t-loc")
        fq = faq([("¿Cuánto cuesta la gestión de alquileres en LOTIER Immobilier?", "Dos fórmulas, con tarifas públicas: la gestión completa al 7 % sin IVA al mes (8,40 % con IVA), que incluye impagos y seguimiento de obras, o la gestión de alquileres a 39,99 € con IVA al mes, para la gestión administrativa, diaria y financiera y la actualización de la renta."),
                  ("¿Cuáles son los honorarios de puesta en alquiler?", "Están limitados por la ley y se expresan por metro cuadrado de superficie habitable: 8,07 €, 10,09 € o 12,10 € con IVA por m² según la zona (otra zona, zona tensionada, zona muy tensionada), más 3,03 € con IVA por m² por el inventario. Estos importes valen para los contratos firmados a partir del 1 de enero de 2026."),
                  ("¿Ofrecen un seguro contra el impago de rentas?", "Sí, como opción: 4 % de la renta con gastos incluidos con Assurances Chevalier, o 3,5 % con IVA de la renta con gastos incluidos con Mila / Zelok. Es facultativo."),
                  ("¿Qué diferencia hay entre las dos fórmulas de gestión?", "La gestión completa añade a la gestión corriente el tratamiento de impagos (contencioso) y el seguimiento de obras. La fórmula de 39,99 € con IVA al mes cubre recibos, cobro de rentas, actualización de la renta y seguimiento administrativo y financiero."),
                  ("Busco una vivienda en alquiler: ¿cómo preparo mi expediente?", "Documento de identidad, justificante de domicilio, justificantes de situación laboral y de ingresos: le indicamos los documentos desde la primera visita. Los inmuebles en alquiler están en la página de anuncios.")], "Pregunta")
        s4 = sec("Preguntas frecuentes", "Sus preguntas, nuestras respuestas", fq, "t-faq")
        c = cta("¿Un inmueble para alquilar o gestionar?", "Hablemos de su proyecto, sin compromiso.", "Contacto", f"../{SLUG['contact'][1].split('/',1)[1]}")
        title, desc = "Alquiler y gestión de alquileres | LOTIER Immobilier", "Puesta en alquiler y gestión con LOTIER Immobilier: alquiler, inventario, gestión desde 39,99 € con IVA al mes, tarifas públicas."
    return _page(lang, "rental", title, desc, h, s1 + s2 + s3 + s4 + c)


def p_condo(lang):
    en, n, pct = contenu(lang)
    if en:
        h = hero(lang, SLUG["condo"][0], 'Your condominium, <em class="gold-text">in full clarity.</em>', "General meetings, charges, works: transparent management and a contact who answers, for owners and for the owners' council alike.", "Condo management")
        s1 = sec("Our mission", "What your syndic does", trio([("General meetings", "Notices, agenda, minutes: we prepare and follow every meeting."), ("Budget and charges", "Forecast budget, calls for funds, accounts presented clearly."), ("Works and claims", "Competitive tendering, site follow-up, declaration and follow-up of insurance claims.")]), "t-mission")
        s2 = sec("Day to day", "Follow-up you can consult", '<p class="lead-sm">Owners find their documents in the client area (MyLotier, in French). For any question, a named manager answers you.</p>', "t-suivi")
        s3 = sec("Transparency", "Fees known in advance", f'<p class="lead-sm">Our syndic fees are annual, including tax (VAT at 20%), on a sliding scale according to the number of units and shared according to each owner’s share (millièmes). <a class="text-link" href="../{SLUG["fees"][0].split("/",1)[1]}#syndic">See the syndic fee scale</a>.</p>', "t-hon")
        fq = faq([("How much does condominium management cost at LOTIER Immobilier?", "Fees are annual, including tax: €2,000 for a condominium of 1 to 10 units, €160 per unit from 11 to 50 units, €150 per unit from 51 to 100 units, €144 per unit from 101 to 200 units, and on quotation above 200 units."),
                  ("How are syndic fees shared between owners?", "According to each owner’s share (millièmes). The scale applies per main unit (a flat, for example) and not to ancillary units such as a cellar or a parking space, unless they are independent."),
                  ("How do I switch to LOTIER Immobilier as syndic?", "The change of syndic is decided at a general meeting: the appointment of the new syndic and its draft contract are put on the agenda, then voted on by the owners. Contact us to receive a draft contract to present to your owners' council."),
                  ("Where can I consult my condominium's documents?", "In the MyLotier client area: owners find their documents there. For any question, a named manager answers you."),
                  ("Which condominiums do you manage?", "Condominiums of all sizes, from a few units to more than a hundred, in Béziers, Montpellier, Nîmes and the surrounding areas.")], "Question")
        s4 = sec("Frequently asked questions", "Your questions, our answers", fq, "t-faq")
        c = cta("A question about your condominium?", "The LOTIER Immobilier syndic team will answer you.", "Contact the syndic team", f"../{SLUG['contact'][0].split('/',1)[1]}")
        title, desc = "Condominium management (syndic) | LOTIER Immobilier", "Condominium management by LOTIER Immobilier in Béziers, Montpellier and Nîmes: general meetings, charges, works, client area and published annual fees."
    else:
        h = hero(lang, SLUG["condo"][1], 'Su comunidad de propietarios, <em class="gold-text">con total claridad.</em>', "Juntas, gastos, obras: una gestión transparente y un interlocutor que responde, tanto para los propietarios como para la junta de la comunidad.", "Administración de fincas")
        s1 = sec("Nuestra misión", "Lo que hace su administrador (syndic)", trio([("Juntas generales", "Convocatorias, orden del día, acta: preparamos y seguimos cada junta."), ("Presupuesto y gastos", "Presupuesto previsto, solicitudes de fondos, cuentas presentadas con claridad."), ("Obras y siniestros", "Comparación de ofertas, seguimiento de obras, declaración y seguimiento de siniestros.")]), "t-mission")
        s2 = sec("Día a día", "Un seguimiento que puede consultar", '<p class="lead-sm">Los propietarios encuentran sus documentos en el área de cliente (MyLotier, en francés). Para cualquier duda, un gestor identificado le responde.</p>', "t-suivi")
        s3 = sec("Transparencia", "Honorarios conocidos de antemano", f'<p class="lead-sm">Nuestros honorarios de administración (syndic) son anuales, con impuestos incluidos (IVA del 20 %), decrecientes según el número de lotes y repartidos según las cuotas de participación (millièmes). <a class="text-link" href="../{SLUG["fees"][1].split("/",1)[1]}#syndic">Ver la tarifa de administración</a>.</p>', "t-hon")
        fq = faq([("¿Cuánto cuesta la administración de una comunidad en LOTIER Immobilier?", "Los honorarios son anuales, con impuestos incluidos: 2 000 € para una comunidad de 1 a 10 lotes, 160 € por lote de 11 a 50 lotes, 150 € por lote de 51 a 100 lotes, 144 € por lote de 101 a 200 lotes, y con presupuesto a partir de 200 lotes."),
                  ("¿Cómo se reparten los honorarios entre los propietarios?", "Según la cuota de participación de cada uno (millièmes). La tarifa se aplica por lote principal (un piso, por ejemplo) y no a los lotes accesorios como un trastero o una plaza de aparcamiento, salvo que sean independientes."),
                  ("¿Cómo cambiar de administrador a LOTIER Immobilier?", "El cambio de administrador se decide en junta general: el nombramiento del nuevo administrador y su proyecto de contrato se incluyen en el orden del día y los propietarios los votan. Contáctenos para recibir una propuesta de contrato que presentar a su junta."),
                  ("¿Dónde consultar los documentos de mi comunidad?", "En el área de cliente MyLotier: los propietarios encuentran allí sus documentos. Para cualquier duda, un gestor identificado le responde."),
                  ("¿Qué comunidades administran?", "Comunidades de todos los tamaños, de unos pocos lotes a más de cien, en Béziers, Montpellier, Nîmes y alrededores.")], "Pregunta")
        s4 = sec("Preguntas frecuentes", "Sus preguntas, nuestras respuestas", fq, "t-faq")
        c = cta("¿Una duda sobre su comunidad?", "El equipo de administración de LOTIER Immobilier le responde.", "Contactar con el equipo", f"../{SLUG['contact'][1].split('/',1)[1]}")
        title, desc = "Administración de comunidades de propietarios (syndic) | LOTIER Immobilier", "Administración de comunidades de propietarios con LOTIER Immobilier en Béziers, Montpellier y Nîmes: juntas, gastos, obras, área de cliente y honorarios anuales públicos."
    return _page(lang, "condo", title, desc, h, s1 + s2 + s3 + s4 + c)


def p_fees(lang):
    en, n, pct = contenu(lang)
    if en:
        h = hero(lang, SLUG["fees"][0], "Our fees", "The agency’s fee scale, as displayed in the agency.", "Fees")
        intro = "<p>Neither bargain-basement flat fees nor excessive rates that sometimes complicate getting a loan: we have set a readable scale, applicable to everyone.</p>"
        vente = [("From €0 to €10,000", n(3000)), ("From €10,001 to €70,000", "10% (minimum €3,000)"), ("From €70,001 to €100,000", "8%"), ("From €100,001 to €150,000", "7%"), ("From €150,001 to €200,000", "6%"), ("From €200,001", "5%")]
        loc = [("Letting: viewing, application file, drawing up the lease", "€8.07", "€10.09", "€12.10"), ("Move-in and move-out inventory", "€3.03 whatever the area", "", "")]
        body = f'''{intro}
        <h2 id="vente">Sale</h2>
        <p>Negotiation fees, including all taxes, paid by the seller and included in the advertised price.</p>
        {table(["Sale price", "Fees (incl. tax)"], vente)}
        <h2 id="location">Rental</h2>
        <p>Letting and inventory fees, depending on the area where the property is located. The amounts, in euros including tax, are expressed per square metre of living area and apply to leases signed from 1 January 2026. “Other area”, “high-demand area” (zone tendue) and “very high-demand area” (zone très tendue) are the zones defined by French rental legislation.</p>
        {table(["Service (€ incl. tax per m²)", "Other area", "High-demand area", "Very high-demand area"], loc, "hon-zones")}
        <h2 id="gestion">Rental management</h2>
        {table(["Formula", "Price"], [("Full management: administrative, day-to-day and financial management, rent review, disputes and works", "7% excl. VAT per month, i.e. 8.40% incl. VAT (VAT 20%)"), ("Rental management: administrative, day-to-day and financial management, rent review", "€39.99 incl. VAT per month")])}
        <h3>Unpaid-rent insurance (optional)</h3>
        {table(["Unpaid-rent insurance", "Price"], [("Assurances Chevalier", "4% of the rent including charges"), ("Mila / Zelok", "3.5% incl. VAT of the rent including charges")])}
        <h2 id="syndic">Condominium management (syndic)</h2>
        <p>Annual fees, including all taxes (VAT at 20%).</p>
        {table(["Size of the condominium", "Annual fees (incl. tax)"], [("1 to 10 units", n(2000)), ("11 to 50 units", f"{n(160)} per unit"), ("51 to 100 units", f"{n(150)} per unit"), ("101 to 200 units", f"{n(144)} per unit"), ("More than 200 units", "On quotation")])}
        <p>These fees are shared between the owners according to their share (millièmes). They apply per main unit (a flat, for example) and not to ancillary units (garage, parking space, cellar…), unless these units are independent, for example when their owner does not own a flat.</p>
        <p>For any clarification on this scale: <a href="mailto:{MAIL}">{MAIL}</a> or {TELD}.</p>'''
        title, desc = "Our fees | LOTIER Immobilier", "LOTIER Immobilier fee scale: sale, rental, rental management, unpaid-rent insurance and condominium management (syndic)."
    else:
        h = hero(lang, SLUG["fees"][1], "Nuestros honorarios", "La tarifa de honorarios de la agencia, tal como se muestra en la agencia.", "Honorarios")
        intro = "<p>Ni tarifas planas a la baja ni precios excesivos que a veces complican la obtención de un préstamo: hemos establecido una tarifa legible, aplicable a todos.</p>"
        vente = [("De 0 a 10 000 €", n(3000)), ("De 10 001 a 70 000 €", "10 % (mínimo 3 000 €)"), ("De 70 001 a 100 000 €", "8 %"), ("De 100 001 a 150 000 €", "7 %"), ("De 150 001 a 200 000 €", "6 %"), ("A partir de 200 001 €", "5 %")]
        loc = [("Puesta en alquiler: visita, expediente, redacción del contrato", "8,07 €", "10,09 €", "12,10 €"), ("Inventario de entrada y de salida", "3,03 € sea cual sea la zona", "", "")]
        body = f'''{intro}
        <h2 id="vente">Venta</h2>
        <p>Honorarios de negociación, impuestos incluidos, a cargo del vendedor e incluidos en el precio anunciado.</p>
        {table(["Precio de venta", "Honorarios (con impuestos)"], vente)}
        <h2 id="location">Alquiler</h2>
        <p>Honorarios de puesta en alquiler y de inventario, según la zona donde se sitúa la vivienda. Los importes, en euros con impuestos incluidos, se expresan por metro cuadrado de superficie habitable y valen para los contratos firmados a partir del 1 de enero de 2026. «Zona tensionada» (zone tendue) y «zona muy tensionada» (zone très tendue) son las zonas definidas por la legislación francesa sobre alquileres.</p>
        {table(["Servicio (€ con impuestos por m²)", "Otra zona", "Zona tensionada", "Zona muy tensionada"], loc, "hon-zones")}
        <h2 id="gestion">Gestión de alquileres</h2>
        {table(["Fórmula", "Tarifa"], [("Gestión completa: gestión administrativa, diaria y financiera, actualización de la renta, impagos y obras", "7 % sin IVA al mes, es decir 8,40 % con IVA (IVA 20 %)"), ("Gestión de alquileres: gestión administrativa, diaria y financiera, actualización de la renta", "39,99 € con IVA al mes")])}
        <h3>Seguro de impago de rentas (facultativo)</h3>
        {table(["Seguro de impago de rentas", "Tarifa"], [("Assurances Chevalier", "4 % de la renta con gastos incluidos"), ("Mila / Zelok", "3,5 % con IVA de la renta con gastos incluidos")])}
        <h2 id="syndic">Administración de comunidades de propietarios (syndic)</h2>
        <p>Honorarios anuales, impuestos incluidos (IVA del 20 %).</p>
        {table(["Tamaño de la comunidad", "Honorarios anuales (con impuestos)"], [("De 1 a 10 lotes", n(2000)), ("De 11 a 50 lotes", f"{n(160)} por lote"), ("De 51 a 100 lotes", f"{n(150)} por lote"), ("De 101 a 200 lotes", f"{n(144)} por lote"), ("Más de 200 lotes", "Con presupuesto")])}
        <p>Estos honorarios se reparten entre los propietarios según sus cuotas de participación (millièmes). Se aplican por lote principal (un piso, por ejemplo) y no a los lotes accesorios (garaje, plaza de aparcamiento, trastero…), salvo que sean independientes, por ejemplo cuando su propietario no posee un piso.</p>
        <p>Para cualquier aclaración sobre esta tarifa: <a href="mailto:{MAIL}">{MAIL}</a> o {TELD}.</p>'''
        title, desc = "Nuestros honorarios | LOTIER Immobilier", "Tarifa de honorarios de LOTIER Immobilier: venta, alquiler, gestión de alquileres, seguro de impago y administración de comunidades de propietarios (syndic)."
    art = f'    <article class="container article legal">\n      <div class="prose">\n        {body}\n      </div>\n    </article>\n'
    return _page(lang, "fees", title, desc, h, art)


def p_contact(lang):
    en, n, pct = contenu(lang)
    offices = [("Béziers", "40 rue Française, 1er étage", "34500 Béziers"), ("Montpellier", "469 rue Favre de Saint-Castor", "34080 Montpellier"), ("Nîmes", "3 rue Bosquet", "30230 Rodilhan")]
    if en:
        h = hero(lang, SLUG["contact"][0], 'Contact <em class="gold-text">us.</em>', "In writing, by phone or at the agency: an adviser will answer you.", "Contact")
        s1 = sec("Reach us", "Phone and e-mail", f'''<div class="trio" data-stagger>
        <article class="glass"><h3>Phone</h3><p class="muted">An adviser answers you (in French; English may be limited).</p><a class="text-link" href="tel:{TEL}">{TELD}</a></article>
        <article class="glass"><h3>E-mail</h3><p class="muted">For any question or request, without having to call. We reply in writing, in English if you write to us in English.</p><a class="text-link" href="mailto:{MAIL}">{MAIL}</a></article>
      </div>''', "t-joindre")
        tag = ["Head office", "Welcome by appointment", "Welcome by appointment"]
        s2 = sec("Our offices", "Where to find us", '<div class="trio" data-stagger>' + "".join(f'<article class="glass office-card"><h3>{v}</h3><p class="small muted">{tag[k]}</p><address>LOTIER Immobilier<br>{a}<br>{z}</address><p><a href="tel:{TEL}">{PHI}{TELD}</a></p></article>' for k, (v, a, z) in enumerate(offices)) + "</div>", "t-agences")
        title, desc = "Contact us | LOTIER Immobilier", "Contact LOTIER Immobilier: phone, e-mail and addresses of the Béziers, Montpellier and Nîmes offices."
    else:
        h = hero(lang, SLUG["contact"][1], 'Póngase en <em class="gold-text">contacto.</em>', "Por escrito, por teléfono o en la agencia: un asesor le responderá.", "Contacto")
        s1 = sec("Contáctenos", "Teléfono y correo electrónico", f'''<div class="trio" data-stagger>
        <article class="glass"><h3>Teléfono</h3><p class="muted">Un asesor le atiende (en francés; el español puede ser limitado).</p><a class="text-link" href="tel:{TEL}">{TELD}</a></article>
        <article class="glass"><h3>Correo electrónico</h3><p class="muted">Para cualquier consulta o solicitud, sin necesidad de llamar. Respondemos por escrito, en español si nos escribe en español.</p><a class="text-link" href="mailto:{MAIL}">{MAIL}</a></article>
      </div>''', "t-joindre")
        tag = ["Sede de la agencia", "Atención con cita previa", "Atención con cita previa"]
        s2 = sec("Nuestras agencias", "Dónde encontrarnos", '<div class="trio" data-stagger>' + "".join(f'<article class="glass office-card"><h3>{v}</h3><p class="small muted">{tag[k]}</p><address>LOTIER Immobilier<br>{a}<br>{z}</address><p><a href="tel:{TEL}">{PHI}{TELD}</a></p></article>' for k, (v, a, z) in enumerate(offices)) + "</div>", "t-agences")
        title, desc = "Contacto | LOTIER Immobilier", "Contacte con LOTIER Immobilier: teléfono, correo electrónico y direcciones de las agencias de Béziers, Montpellier y Nîmes."
    return _page(lang, "contact", title, desc, h, s1 + s2)


def page_annonces(g, dispo):
    """Page « annonces » en anglais et en espagnol : les biens dont la fiche est traduite."""
    import annonces_i18n as I
    ann = [a for a in g["ann"] if a["id"] in dispo]
    for lang in L:
        en = lang == "en"; i = 0 if en else 1; P = I._P[lang]
        cards = ""
        for a in ann:
            if lang not in dispo[a["id"]]: continue
            fa = g["faits_annonce"](a); titre = I.titre(fa, lang); pr = I.prix(a, g["_price"](a), lang)
            photo = f'<img src="../../{a["photo"]}" alt="{e(titre)}" width="720" height="540" loading="lazy" decoding="async">' if a.get("photo") else ""
            loc = a["type"] == "location"
            badge = f'<span class="badge{" loc" if loc else ""}">{(("RENT" if en else "ALQUILER") if loc else ("SALE" if en else "VENTA"))}</span>'
            bits = []
            if a.get("surface"): bits.append((f"{a['surface']:g}" if en else f"{a['surface']:g}".replace(".", ",")) + " m²")
            if a.get("chambres"): bits.append(f"{a['chambres']} " + P["ch"][1 if a["chambres"] > 1 else 0])
            cards += f'''
          <article class="card">
            <div class="ph"><a class="ph-link" href="../../{lang}/annonces/{a["id"]}/" tabindex="-1" aria-hidden="true">{photo}{badge}</a></div>
            <div class="card-body">
              <span class="price">{pr}</span>
              <h3 class="heading"><a href="../../{lang}/annonces/{a["id"]}/">{e(titre)}</a></h3>
              <span class="muted small">{e(a["ville"])}{(" · " + " · ".join(bits)) if bits else ""}</span>
            </div>
          </article>'''
        path = SLUG["listings"][i]
        if en:
            h = hero(lang, path, 'Our <em class="gold-text">listings.</em>', "Properties for sale and to rent with a page translated into English. The complete, up-to-date list is on our French listings page.", "Listings")
            more = f'<p class="lead-sm"><a class="text-link" href="../../nos-annonces/">See all listings (in French)</a></p>'
            title, desc = "Listings: properties for sale and to rent | LOTIER Immobilier", "Properties for sale and to rent in Béziers, Montpellier, Nîmes, Carcassonne and the surrounding area, with pages translated into English."
            lab, tt = "Our listings", "Properties for sale and to rent"
        else:
            h = hero(lang, path, 'Nuestros <em class="gold-text">anuncios.</em>', "Inmuebles en venta y en alquiler con página traducida al español. La lista completa y actualizada está en nuestra página de anuncios en francés.", "Anuncios")
            more = f'<p class="lead-sm"><a class="text-link" href="../../nos-annonces/">Ver todos los anuncios (en francés)</a></p>'
            title, desc = "Anuncios: inmuebles en venta y en alquiler | LOTIER Immobilier", "Inmuebles en venta y en alquiler en Béziers, Montpellier, Nîmes, Carcasona y alrededores, con páginas traducidas al español."
            lab, tt = "Nuestros anuncios", "Inmuebles en venta y en alquiler"
        grid = f'<div class="cards">{cards}</div>' if cards else ""
        body = f'''    <section class="section container" aria-labelledby="t-liste">
      <div class="section-head"><div class="stack-3"><span class="label">{e(lab)}</span><h2 class="title" id="t-liste">{e(tt)}</h2></div></div>
      {grid}
      {more}
    </section>
'''
        _page(lang, "listings", title, desc, h, body)


def generer():
    pages = {}
    for lang in L:
        for fn in (p_home, p_sale, p_rental, p_condo, p_fees, p_contact):
            fn(lang)
    return True


def sitemap():
    sm = f"{ROOT}/sitemap.xml"
    if not os.path.exists(sm): return
    import re
    s = open(sm, encoding="utf-8").read()
    for lang_i, pref in ((0, "en/"), (1, "es/")):
        pass
    s = re.sub(r"  <url>\s*<loc>https://lotier\.immo/(?:en|es)/(?!annonces/)[^<]*</loc>.*?</url>\n", "", s, flags=re.S)
    add = ""
    for k in SLUG:
        for i in (0, 1):
            add += f"  <url>\n    <loc>{SITE}/{SLUG[k][i]}</loc>\n    <changefreq>monthly</changefreq>\n    <priority>0.5</priority>\n  </url>\n"
    s = s.replace("</urlset>", add + "</urlset>")
    open(sm, "w", encoding="utf-8").write(s)


if __name__ == "__main__":
    generer(); sitemap()
