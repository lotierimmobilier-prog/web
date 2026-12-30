# -*- coding: utf-8 -*-
import os
from common import *
prefix = "../"
I_HOME2 = svg('<path d="M3 11l9-7 9 7"/><path d="M5 10v10h14V10"/>')
I_KEY2 = svg('<circle cx="8" cy="15" r="4"/><path d="M11 12l9-9M16 7l3 3"/>')
I_BLD2 = svg('<rect x="5" y="3" width="14" height="18" rx="1"/><path d="M9 7h2M13 7h2M9 11h2M13 11h2M9 15h2M13 15h2"/>')

def hero(crumb, h1, lead):
    return f'''    <section class="page-hero">
      <span class="orb o1" aria-hidden="true"></span><span class="orb o2" aria-hidden="true"></span>
      <div class="container">
        <nav class="breadcrumb" aria-label="Fil d'Ariane"><a href="{prefix}index.html">Accueil</a><span aria-hidden="true">/</span><span aria-current="page">{e(crumb)}</span></nav>
        <h1 class="display page-title">{h1}</h1>
        <p class="lead">{e(lead)}</p>
      </div>
    </section>'''

def cards(items, compact=True):
    return '<div class="trio compact" data-stagger>' + "".join(f'<article class="glass"><h3>{e(t)}</h3><p>{e(p)}</p></article>' for t, p in items) + "</div>"

def steps(items):
    return '<ol class="stepper">' + "".join(f'<li><h3>{e(t)}</h3><p>{e(p)}</p></li>' for t, p in items) + "</ol>"

def section(label, title, inner, tid):
    return f'''    <section class="section container" aria-labelledby="{tid}">
      <div class="section-head"><div class="stack-3"><span class="label">{e(label)}</span><h2 class="title" id="{tid}">{title}</h2></div></div>
      {inner}
    </section>'''

def closing(title, text, kind_label, href):
    return f'''    <section class="section container">
      <div class="glass cta-box">
        <div><h2>{e(title)}</h2><p>{e(text)}</p></div>
        <div class="acts"><a class="btn btn-gold btn-lg mag" href="{href}">{e(kind_label)} {ARROW}</a><a class="btn btn-ghost btn-lg mag" href="tel:{PHONE_TEL}">{PH}{PHONE_DISPLAY}</a></div>
      </div>
    </section>'''

def faq(folder, items):
    """Questions fréquentes d'une page de service (texte simple). Les mêmes questions alimentent le balisage FAQPage."""
    FAQS[folder] = items
    inner = '<div class="faq">' + "".join(f'<details><summary><span class="cat">Question</span><h3>{e(q)}</h3></summary><div class="answer"><p>{e(a)}</p></div></details>' for q, a in items) + "</div>"
    return section("Questions fréquentes", "Vos questions, nos réponses", inner, "t-faq")
FAQS = {}

def write(folder, title, desc, body, kind, crumb=None, service=None):
    ld = [breadcrumb_ld([("Accueil", SITE + "/"), (crumb or title.split(" | ")[0], f"{SITE}/{folder}/")])]
    if FAQS.get(folder):
        ld.append({"@context": "https://schema.org", "@type": "FAQPage", "@id": f"{SITE}/{folder}/#faq", "inLanguage": "fr-FR",
                   "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQS[folder]]})
    if service:
        ld.append({"@context": "https://schema.org", "@type": "Service", "@id": f"{SITE}/{folder}/#service", "name": service, "serviceType": service,
                   "provider": {"@id": SITE + "/#agence"}, "areaServed": [{"@type": "City", "name": n} for n in (CITY_BY_KEY[k]["name"] for k in PRO_VILLES)],
                   "url": f"{SITE}/{folder}/", "inLanguage": "fr-FR"})
    os.makedirs(f"{ROOT}/{folder}", exist_ok=True)
    open(f"{ROOT}/{folder}/index.html", "w", encoding="utf-8").write(
        shell(prefix, title, desc, f"{folder}/", body, ld, "assets/og-lotier.jpg", kind=kind, banner=False))

CONTACT = f"{prefix}index.html#contact"

def _liens_villes(dossier, libelle, ville_syndic=False):
    """Liens vers les pages locales pour propriétaires (build_pro_villes.py), une par ville."""
    return " · ".join(f'<a class="text-link" href="{prefix}{dossier}/{k}/">{e(libelle)} {e(CITY_BY_KEY[k]["name"])}</a>' for k, syn in PRO_VILLES.items() if (syn or not ville_syndic))
ESTIM = f"{prefix}index.html#estimer"

# ---------- Notre service ----------
VALUES = [
    ("Le client d'abord", "Un interlocuteur identifié, qui connaît votre dossier et vous rappelle. Vous ne répétez pas votre histoire à chaque appel."),
    ("Transparence", "Nos honoraires sont publiés, en euros toutes taxes comprises, avant tout engagement. Pas de frais cachés, pas de surprise à la signature."),
    ("Professionnalisme", "Une agence immobilière titulaire de la carte professionnelle, avec garantie financière et assurance de responsabilité civile professionnelle."),
    ("Personnalisation", "Chaque projet est différent. Nous adaptons la méthode, le rythme et les outils à votre situation, que vous vendiez, louiez ou gériez une copropriété."),
    ("Un service moderne", "Estimation en ligne, suivi à distance, espace client MyLotier, signature électronique quand elle est possible : moins de papier, plus de temps."),
    ("Proche de vous", "Une agence à Béziers, un accueil sur rendez-vous à Montpellier et à Rodilhan, près de Nîmes, et des conseillers qui se déplacent, notamment à Carcassonne, Capendu et Trèbes."),
]
HOW = [
    ("Vous nous contactez", "Par téléphone, par formulaire, par e-mail ou avec l'assistant LOTIER, quand vous le souhaitez."),
    ("Un conseiller vous répond", "Il comprend votre projet, vous explique la marche à suivre et le coût, avant tout engagement."),
    ("Nous agissons, vous restez informé", "Estimation, visites, dossier de location, assemblée de copropriété : vous savez où en est votre dossier."),
    ("Nous restons disponibles", "Après la vente, la location ou l'assemblée, votre conseiller reste votre interlocuteur."),
]
body = hero("Notre service", 'Un service client <em class="gold-text">avant tout.</em>', "Transparence, professionnalisme, personnalisation : voici comment LOTIER Immobilier travaille avec vous, du premier appel jusqu'à la clé.")
body += section("Nos engagements", "Ce que vous pouvez attendre de nous", cards(VALUES), "t-val")
body += section("Au quotidien", 'Comment cela se passe', steps(HOW), "t-how")
body += f'''    <section class="section container" aria-labelledby="t-ia">
      <div class="glass cta-box">
        <div><h2 id="t-ia">L'assistant LOTIER, un coup de pouce à toute heure</h2>
        <p>L'assistant en ligne répond à vos premières questions (nos services, nos honoraires, les pièces à fournir) et vous met en relation avec un conseiller. Il aide, il ne remplace pas votre interlocuteur : pour un conseil sur votre dossier, un conseiller prend le relais.</p></div>
        <div class="acts"><a class="btn btn-gold btn-lg mag" href="{CONTACT}">Contacter l'agence {ARROW}</a></div>
      </div>
    </section>'''
body += section("Nos métiers", "Vente, location, syndic", f'''<div class="trio" data-stagger>
        <article class="glass"><span class="ico">{I_HOME2}</span><h3>Vente</h3><p>De l'estimation à la signature de l'acte.</p><a class="text-link" href="{prefix}vente/">Découvrir la vente</a></article>
        <article class="glass"><span class="ico">{I_KEY2}</span><h3>Location</h3><p>Mise en location et gestion locative.</p><a class="text-link" href="{prefix}location/">Découvrir la location</a></article>
        <article class="glass"><span class="ico">{I_BLD2}</span><h3>Syndic</h3><p>La gestion claire de votre copropriété.</p><a class="text-link" href="{prefix}syndic/">Découvrir le syndic</a></article>
      </div>''', "t-met")
write("notre-service", "Notre service client : transparence et accompagnement | LOTIER", "Le service client LOTIER Immobilier : honoraires publiés, accompagnement personnalisé et assistant en ligne, à Béziers, Montpellier, Nîmes et Carcassonne.", body, "agence", crumb="Notre service")

# ---------- Vente ----------
body = hero("Vente", 'Vendre votre bien <em class="gold-text">à Béziers, Montpellier, Nîmes et Carcassonne</em>', "Un conseiller vous accompagne de l'estimation, gratuite, à la signature de l'acte. Les honoraires, de 5 à 10 % TTC du prix (minimum 3 000 €), sont publiés et connus dès le premier échange.")
body += section("Les étapes", "Votre vente, pas à pas", steps([
    ("Estimation", "Nous estimons votre bien en nous appuyant sur les ventes récentes de votre quartier, et vous expliquons le raisonnement."),
    ("Mandat", "Nous convenons ensemble du prix, de la durée et de la façon de présenter votre bien. Les honoraires figurent au mandat."),
    ("Commercialisation et visites", "Diffusion de l'annonce, sélection des acquéreurs, organisation et compte rendu des visites."),
    ("Offre et compromis", "Nous vous aidons à analyser les offres, à vérifier le financement et à préparer le compromis."),
    ("Signature de l'acte", "Nous suivons le dossier avec le notaire jusqu'à la remise des clés."),
]), "t-etapes")
body += section("Transparence", "Nos honoraires, sans détour", f'''<p class="lead-sm">Nos honoraires de vente sont dégressifs, en euros toutes taxes comprises, à la charge du vendeur et inclus dans le prix affiché. Le barème complet est publié : <a class="text-link" href="{prefix}nos-honoraires/#vente">voir le barème de vente</a>.</p>''', "t-hon")
body += section("Votre projet", "Une vente sur mesure", cards([
    ("Un interlocuteur unique", "Le même conseiller du premier appel à la signature."),
    ("Un suivi régulier", "Compte rendu après les visites, point sur les offres, conseils pour ajuster le prix si nécessaire."),
    ("Des outils modernes", "Estimation en ligne, annonce diffusée sur les grands portails, échanges à distance quand vous le souhaitez."),
]), "t-sm")
body += faq("vente", [
    ("Combien coûtent les honoraires de vente chez LOTIER Immobilier ?", "Le barème est dégressif et publié : 5 % du prix à partir de 200 001 €, 6 % de 150 001 à 200 000 €, 7 % de 100 001 à 150 000 €, 8 % de 70 001 à 100 000 € et 10 % (minimum 3 000 €) jusqu'à 70 000 €. Ces honoraires sont toutes taxes comprises, à la charge du vendeur et inclus dans le prix affiché."),
    ("L'estimation de mon bien est-elle payante ?", "Non. L'estimation est gratuite et sans engagement : un conseiller s'appuie sur les ventes récentes de votre quartier et vous explique son raisonnement."),
    ("Combien de temps faut-il entre le compromis et l'acte de vente ?", "En général, de deux à trois mois. L'acquéreur d'un logement a d'abord dix jours pour se rétracter, puis le délai dépend de son prêt, des pièces à réunir et du notaire."),
    ("Dans quelles villes LOTIER Immobilier vend-il des biens ?", "À Béziers, Montpellier, Nîmes, Carcassonne, Narbonne et Agde, ainsi que dans les communes voisines de l'Hérault, du Gard et de l'Aude, comme Capendu et Trèbes. Un conseiller du secteur suit votre vente."),
    ("Quels documents préparer avant de mettre en vente ?", "Le titre de propriété, les diagnostics immobiliers obligatoires (dont le DPE), la taxe foncière et, en copropriété, le règlement, les procès-verbaux d'assemblée et le relevé de charges. Votre conseiller vérifie la liste avec vous selon votre bien."),
    ("Mandat simple ou mandat exclusif : lequel choisir ?", "Le mandat simple vous laisse confier la vente à plusieurs agences ; le mandat exclusif la confie à une seule, qui concentre ses moyens sur votre bien. La durée et les honoraires figurent dans tous les cas au mandat. Nous comparons les deux avec vous avant de signer."),
])
body += section("Près de chez vous", "Estimer son bien, ville par ville", f'<p class="lead-sm">Prix de vente constatés, méthode d\'estimation et demande d\'estimation : {_liens_villes("estimation-immobiliere", "Estimation à")}. Voir aussi <a class="text-link" href="{prefix}prix-immobilier/">les prix de l\'immobilier par commune</a>.</p>', "t-loc-est")
body += closing("Un projet de vente ?", "Un conseiller vous répond sans engagement.", "Estimer mon bien", ESTIM)
write("vente", "Vendre son bien à Béziers, Montpellier, Nîmes | LOTIER", "Vendre votre bien avec LOTIER Immobilier : estimation, mandat, visites, offre et signature, avec des honoraires de vente publiés et un conseiller dédié.", body, "vendre", crumb="Vente", service="Vente immobilière")

# ---------- Location ----------
body = hero("Location", 'Location et gestion locative <em class="gold-text">à Béziers, Montpellier, Nîmes et Carcassonne</em>', "Nous trouvons le locataire, rédigeons le bail et suivons votre bien : gestion complète à 8,40 % TTC du loyer charges comprises, ou gestion locative à 39,99 € TTC par mois.")
body += section("Votre projet", "Trouver une location ou faire gérer mon bien", f'''<div class="trio compact" data-stagger>
        <article class="glass"><h3>Trouver une location</h3><p>Vous cherchez un logement : consultez nos annonces de location et préparez votre dossier.</p><a class="text-link" href="{prefix}nos-annonces/?offre=location">Voir les logements à louer</a></article>
        <article class="glass"><h3>Faire gérer mon bien</h3><p>Vous êtes propriétaire bailleur : comparez nos formules de gestion, ville par ville.</p><p class="small">{_liens_villes("gestion-locative", "Gestion locative à")}</p></article>
      </div>''', "t-choix")
body += section("Propriétaires bailleurs", "De la mise en location à la gestion", steps([
    ("Mise en location", "Visite du bien, annonce, sélection des dossiers et édition du bail."),
    ("État des lieux", "État des lieux d'entrée et de sortie, avec comparatif."),
    ("Gestion locative", "Quittances, encaissement des loyers, révision du loyer, suivi administratif et financier."),
    ("Travaux et contentieux", "Avec la formule complète : suivi des travaux et traitement des impayés."),
]), "t-bail")
body += section("Transparence", "Deux formules de gestion, des tarifs publiés", f'''<p class="lead-sm">Gestion complète à 7 % HT (soit 8,40 % TTC) du loyer charges comprises, contentieux et suivi des travaux compris, ou gestion locative à 39,99 € TTC par mois. Une assurance loyers impayés est proposée en option. <a class="text-link" href="{prefix}nos-honoraires/#gestion">Voir tous les tarifs de gestion</a>.</p>''', "t-hon")
body += section("Locataires", "Vous cherchez un logement ?", cards([
    ("Un dossier clair", "Nous vous indiquons les pièces à fournir dès la première visite."),
    ("Des honoraires encadrés", "Les honoraires de mise en location et d'état des lieux sont plafonnés par la loi, publiés sur notre page tarifs."),
    ("Un interlocuteur", "Une question sur votre bail ou votre logement : vous savez qui appeler."),
]), "t-loc")
body += faq("location", [
    ("Combien coûte la gestion locative chez LOTIER Immobilier ?", "Deux formules, aux tarifs publiés : la gestion complète à 7 % HT (soit 8,40 % TTC) du loyer charges comprises, qui comprend le contentieux et le suivi des travaux, ou la gestion locative à 39,99 € TTC par mois, pour la gestion administrative, quotidienne et financière et la révision du loyer."),
    ("Quels sont les honoraires de mise en location ?", "Ils sont plafonnés par la loi et exprimés par mètre carré de surface habitable : 8,07 €, 10,09 € ou 12,10 € TTC par m² selon la zone (autre zone, zone tendue, zone très tendue), plus 3,03 € TTC par m² pour l'état des lieux. Le locataire et le propriétaire paient chacun ce montant. Ces montants valent pour les baux signés à partir du 1er janvier 2026."),
    ("Proposez-vous une assurance contre les loyers impayés ?", "Oui, en option : 4 % du loyer charges comprises avec les Assurances Chevalier, ou 3,5 % TTC du loyer charges comprises avec Mila / Zelok. Elle est facultative."),
    ("Quelle différence entre les deux formules de gestion ?", "La gestion complète ajoute à la gestion courante le traitement des impayés (contentieux) et le suivi des travaux. La formule à 39,99 € TTC par mois couvre les quittances, l'encaissement des loyers, la révision du loyer et le suivi administratif et financier."),
    ("Je cherche un logement à louer : comment préparer mon dossier ?", "Pièce d'identité, justificatif de domicile, justificatifs de situation professionnelle et de ressources : nous vous indiquons les pièces à fournir dès la première visite. Les biens à louer sont visibles sur la page Nos annonces."),
])
body += closing("Un bien à louer ou à gérer ?", "Parlons de votre projet, sans engagement.", "Confier mon bien", CONTACT)
write("location", "Gestion locative à Béziers, Montpellier, Nîmes | LOTIER", "Location et gestion locative avec LOTIER Immobilier : mise en location, état des lieux, gestion à 39,99 € TTC par mois ou à 8,40 % TTC du loyer. Tarifs publiés.", body, "bailleur", crumb="Location et gestion locative", service="Location et gestion locative")

# ---------- Syndic ----------
body = hero("Syndic", 'Syndic de copropriété <em class="gold-text">à Béziers, Montpellier, Nîmes et Carcassonne</em>', "Assemblées, charges, travaux : une gestion transparente et un interlocuteur qui répond, pour les copropriétaires comme pour le conseil syndical. Honoraires publiés, selon le nombre de lots.")
body += section("Notre mission", "Ce que fait votre syndic", cards([
    ("Assemblées générales", "Convocations, ordre du jour, procès-verbal : nous préparons et suivons chaque assemblée."),
    ("Budget et charges", "Budget prévisionnel, appels de fonds, comptes présentés clairement."),
    ("Travaux et sinistres", "Mise en concurrence, suivi des chantiers, déclaration et suivi des sinistres."),
]), "t-mis")
body += section("Au quotidien", "Un suivi que vous pouvez consulter", f'''<p class="lead-sm">Les copropriétaires retrouvent leurs documents dans l'espace client : <a class="text-link" href="{prefix}mylotier/">accéder à MyLotier</a>. Pour toute question, un gestionnaire identifié vous répond.</p>''', "t-suivi")
body += section("Transparence", "Des honoraires connus d'avance", f'''<p class="lead-sm">Nos honoraires de syndic sont annuels, toutes taxes comprises (TVA à 20 %), dégressifs selon le nombre de lots et répartis selon les millièmes. <a class="text-link" href="{prefix}nos-honoraires/#syndic">Voir le barème de syndic</a>.</p>''', "t-hon")
body += faq("syndic", [
    ("Combien coûte le syndic de copropriété chez LOTIER Immobilier ?", "Les honoraires sont annuels, toutes taxes comprises : 2 000 € pour une copropriété de 1 à 10 lots, 160 € par lot de 11 à 50 lots, 150 € par lot de 51 à 100 lots, 144 € par lot de 101 à 200 lots, et sur devis au-delà de 200 lots. Le tarif de la tranche vaut pour tous les lots : une copropriété de 20 lots paie 3 200 € par an."),
    ("Comment les honoraires de syndic sont-ils répartis entre copropriétaires ?", "Selon les millièmes de chacun. Le barème s'applique par lot principal (un appartement, par exemple) et non aux lots accessoires comme une cave ou un parking, sauf s'ils sont indépendants."),
    ("Comment changer de syndic pour LOTIER Immobilier ?", "Le changement de syndic se décide en assemblée générale : la désignation du nouveau syndic et son projet de contrat sont inscrits à l'ordre du jour, puis votés par les copropriétaires. Contactez-nous pour recevoir une proposition de contrat à présenter à votre conseil syndical."),
    ("Où consulter les documents de ma copropriété ?", "Dans l'espace client MyLotier : les copropriétaires y retrouvent leurs documents. Pour toute question, un gestionnaire identifié vous répond."),
    ("Quelles copropriétés gérez-vous ?", "Des copropriétés de toutes tailles, de quelques lots à plus de cent, à Béziers, Montpellier, Nîmes, Carcassonne, Narbonne, Agde et dans leurs environs."),
])
body += section("Près de chez vous", "Demander un devis, ville par ville", f'<p class="lead-sm">Devis selon le nombre de lots principaux, barème et documents utiles : {_liens_villes("syndic", "Syndic à", True)}.</p>', "t-loc-syn")
body += closing("Une question sur votre copropriété ?", "L'équipe syndic de LOTIER Immobilier vous répond.", "Contacter le syndic", CONTACT)
write("syndic", "Syndic de copropriété à Béziers, Montpellier, Nîmes | LOTIER", "Syndic de copropriété LOTIER Immobilier : assemblées, charges, travaux, espace client MyLotier et honoraires annuels publiés.", body, "syndic", crumb="Syndic de copropriété", service="Syndic de copropriété")
# ---------- Sites partenaires (data/partenaires.json) ----------
import json as _json
try: _PART = _json.load(open(f"{ROOT}/data/partenaires.json", encoding="utf-8"))
except (OSError, ValueError): _PART = {}
_SITES, _LIVRES = _PART.get("sites", []), _PART.get("livres", [])
if _SITES:
    def _carte(p):
        hote = p["url"].split("//")[-1].strip("/")
        pts = "".join(f"<li>{e(x)}</li>" for x in p.get("points", []))
        return (f'''<article class="glass part-card"><span class="label">{e(p.get("categorie", "Partenaire"))}</span><h2 class="title">{e(p["nom"])}</h2>'''
                f'''<p class="part-acc">{e(p.get("accroche", ""))}</p><p>{e(p["description"])}</p>{("<ul class=\"part-pts\">" + pts + "</ul>") if pts else ""}'''
                f'''<p><a class="btn btn-navy mag" href="{e(p["url"])}" target="_blank" rel="noopener">Visiter {e(hote)} {ARROW}</a></p></article>''')
    body = hero("Sites partenaires", 'Nos sites <em class="gold-text">partenaires.</em>', "Des services en ligne que nous recommandons à nos clients, propriétaires, bailleurs et locataires, pour compléter l'accompagnement de l'agence.")
    body += f'''    <section class="section container" aria-label="Sites partenaires"><div class="part-list">{"".join(_carte(p) for p in _SITES)}</div>
      <p class="muted small" style="margin-top:22px">Signabail et Constatio sont développés par Jérôme Bouba, cofondateur de LOTIER Immobilier. Chaque site reste sous la responsabilité de son éditeur. Vous proposez un service utile à nos clients ? <a class="text-link" href="{prefix}contact/">Écrivez-nous</a>.</p>
    </section>'''
    def _livre(l):
        pts = "".join(f"<li>{e(x)}</li>" for x in l.get("points", []))
        titre = l["titre"] + (", " + l["sous_titre"].rstrip(".") if l.get("sous_titre") else "")
        return (f'''<article class="glass part-card part-livre"><img src="{prefix}{e(l["couverture"])}" alt="Couverture du livre {e(l["titre"])}" width="240" height="360" loading="lazy" decoding="async">'''
                f'''<div><h3 class="title">{e(l["titre"])}</h3>{(f'<p class="part-acc">{e(l["sous_titre"])}</p>') if l.get("sous_titre") else ""}'''
                f'''<p class="muted small">{e(l["auteur"])}{(" · " + e(l["mention"])) if l.get("mention") else ""}</p><details class="part-plus"><summary>Présentation du livre</summary><p>{e(l["description"])}</p>{("<ul class=\"part-pts\">" + pts + "</ul>") if pts else ""}</details>'''
                f'''<p><a class="btn btn-ghost mag" href="{e(l["url"])}" target="_blank" rel="noopener" aria-label="{e(l.get("lien_libelle", "Voir le livre"))} : {e(titre)} (nouvelle fenêtre)">{e(l.get("lien_libelle", "Voir le livre"))} {ARROW}</a></p></div></article>''')
    _auteurs = list(dict.fromkeys(l["auteur"] for l in _LIVRES))
    if _LIVRES:
        body += f'''    <section class="section container" id="livres" aria-labelledby="t-livres"><span class="label">Livres</span><h2 class="title" id="t-livres">Les livres <em class="gold-text">de l'équipe.</em></h2>
      <p class="lead-sm">Des ouvrages sur l'immobilier, la gestion locative et le patrimoine, écrits par les associés de LOTIER Immobilier.</p>'''
        for au in _auteurs:
            body += f'''\n      <h3 class="part-auteur">{e(au)}</h3><div class="part-list">{"".join(_livre(l) for l in _LIVRES if l["auteur"] == au)}</div>'''
        body += '''\n      <p class="muted small" style="margin-top:22px">Les liens ouvrent le site du libraire en ligne, dans un nouvel onglet.</p>\n    </section>'''
    body += closing("Un projet immobilier ?", "Vente, location, gestion, syndic : un conseiller vous répond.", "Contacter l'agence", CONTACT)
    _ld_livres = [{"@context": "https://schema.org", "@type": "Book", "name": l["titre"], "author": {"@type": "Person", "name": l["auteur"]}, "inLanguage": "fr", "url": l["url"],
                   "image": f"{SITE}/{l['couverture']}", "description": l["description"]} for l in _LIVRES]
    _ld = {"@context": "https://schema.org", "@type": "ItemList", "@id": f"{SITE}/sites-partenaires/#liste", "name": "Sites partenaires de LOTIER Immobilier", "numberOfItems": len(_SITES),
           "itemListElement": [{"@type": "ListItem", "position": i + 1, "item": {"@type": "WebSite", "name": p["nom"], "url": p["url"], "description": p["description"]}} for i, p in enumerate(_SITES)]}
    os.makedirs(f"{ROOT}/sites-partenaires", exist_ok=True)
    open(f"{ROOT}/sites-partenaires/index.html", "w", encoding="utf-8").write(
        shell(prefix, "Sites partenaires de LOTIER Immobilier | LOTIER", "Les sites partenaires de LOTIER Immobilier : " + ", ".join(p["nom"] for p in _SITES) + ". Des services en ligne pour les propriétaires, bailleurs et locataires.",
              "sites-partenaires/", body, [breadcrumb_ld([("Accueil", SITE + "/"), ("Sites partenaires", f"{SITE}/sites-partenaires/")]), _ld] + _ld_livres, "assets/og-lotier.jpg", kind="agence", banner=False))
print("services générés")
