# -*- coding: utf-8 -*-
"""Corrections des articles importés de Collab (data/contenu.json est réécrit chaque nuit par l'import : on ne le modifie pas à la main).

Chaque correction remplace un texte exact. Quand l'équipe corrige l'article dans Collab, l'ancien texte n'y est plus : la correction
ne fait alors plus rien, et elle peut être retirée d'ici. Le nouveau texte d'une puce peut contenir « \\n » : il donne deux puces.
{prix:<ville>} est remplacé par les prix médians de data/prix-communes.json."""
import datetime, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LE = datetime.date(2026, 12, 30)      # date affichée « Mis à jour le », pour les articles dont l'information a changé

# Bouton de fin d'article : (ancien, nouveau)
BOUTONS = {"mandat-exclusif-ou-simple": ("contact", "estimation"), "vivre-a-beziers": ("estimation", "contact"), "vivre-a-nimes": ("estimation", "contact"),
           "vivre-a-carcassonne": ("estimation", "contact"), "vivre-a-montpellier": ("estimation", "contact")}

TEXTES = {
 "assemblee-generale-copropriete-preparer": [
  ("L'assemblée générale est le moment où les copropriétaires décident de la vie de l'immeuble : budget, travaux, contrats. Y participer, c'est peser sur des décisions qui touchent directement vos charges et votre cadre de vie.",
   "Pour préparer une assemblée générale de copropriété, lisez la convocation et ses documents, que le syndic envoie au moins vingt et un jours avant. Vous pouvez ensuite voter sur place, par correspondance ou en donnant pouvoir à une personne de votre choix. L'assemblée décide du budget, des travaux et des contrats : elle touche directement vos charges et votre cadre de vie."),
  ("Un mandataire ne peut généralement détenir qu'un nombre limité de pouvoirs, sauf exceptions prévues par la loi. Le syndic vous renseigne sur les règles applicables.",
   "Trois au plus. Une personne peut en recevoir davantage seulement si ses propres voix et celles des copropriétaires qu'elle représente ne dépassent pas 10 % des voix de la copropriété."),
  ("Oui, dans les conditions prévues par la loi et le règlement : visioconférence ou vote par correspondance. Le syndic précise les modalités dans la convocation.",
   "Oui, en visioconférence, si l'assemblée a déjà décidé des moyens techniques. Le vote par correspondance, lui, est toujours possible : le formulaire est joint à la convocation et doit parvenir au syndic au plus tard trois jours francs avant l'assemblée."),
 ],
 "charges-copropriete-appel-de-fonds": [
  ("Chaque trimestre, le syndic envoie un appel de fonds. Derrière un montant unique se cachent plusieurs postes. Les comprendre aide à anticiper son budget et à poser les bonnes questions.",
   "Un appel de fonds est la somme que le syndic demande à chaque copropriétaire, en général chaque trimestre. Il regroupe votre part du budget voté, les travaux décidés en assemblée et la cotisation au fonds de travaux, calculée selon vos tantièmes. Comprendre ces postes aide à anticiper son budget et à poser les bonnes questions."),
  ("multipliez votre quote-part mensuelle par douze pour estimer votre budget annuel de charges ;", "multipliez votre appel de fonds trimestriel par quatre pour estimer votre budget annuel de charges ;"),
 ],
 "compromis-de-vente-points-de-vigilance": [
  ("Le compromis de vente, ou promesse de vente, engage vendeur et acheteur. C'est le moment où tout se joue : une fois signé, les conditions sont fixées. Prenez le temps de le lire et de poser vos questions.",
   "Avant de signer un compromis de vente, vérifiez le prix, la description du bien, les conditions suspensives (surtout celle du prêt), les diagnostics et la date de l'acte. L'acheteur d'un logement a dix jours pour se rétracter ; ensuite, le compromis engage les deux parties. Prenez le temps de le lire et de poser vos questions."),
  ("qui court à compter du lendemain de la réception du compromis.", "qui court à compter du lendemain de la première présentation de la lettre recommandée notifiant le compromis."),
  ("Les banques émettent leur offre de prêt, que l'acquéreur doit respecter avant de signer.", "Les banques émettent leur offre de prêt, que l'acquéreur ne peut accepter qu'après dix jours de réflexion."),
 ],
 "depot-de-garantie-location": [
  ("Le dépôt de garantie est versé par le locataire à l'entrée dans les lieux. Il sert à couvrir d'éventuels impayés ou dégradations. Le sujet est une source fréquente de désaccords : mieux vaut en connaître les règles.",
   "Le dépôt de garantie est limité à un mois de loyer hors charges pour une location vide, à deux mois pour une location meublée. Il est rendu dans le mois qui suit la remise des clés si l'état des lieux de sortie est conforme à celui d'entrée, dans les deux mois sinon. Il sert à couvrir d'éventuels impayés ou dégradations."),
  ("En cas de retard, la loi prévoit une majoration à la charge du bailleur.", "En cas de retard, la somme due est majorée de 10 % du loyer mensuel hors charges par mois de retard commencé, sauf si le locataire n'a pas communiqué sa nouvelle adresse."),
 ],
 "diagnostics-immobiliers-obligatoires-vente": [
  ("DPE, amiante, plomb, électricité, risques : la liste des diagnostics à fournir quand on vend un bien, leur durée de validité et le bon moment pour les commander.",
   "DPE, amiante, plomb, électricité, risques : la liste des diagnostics à fournir pour vendre, leur durée de validité et le bon moment pour les commander."),
  ("Avant de signer une promesse de vente, le vendeur doit remettre à l'acheteur un dossier de diagnostics techniques. Son contenu dépend de l'âge du bien, de sa nature et de sa localisation. Voici les principaux diagnostics et comment s'y préparer.",
   "Pour vendre un logement, vous devez remettre à l'acheteur un dossier de diagnostics : le DPE et l'état des risques, puis, selon l'âge et la situation du bien, l'amiante, le plomb, l'électricité, le gaz, les termites et l'assainissement. Une maison classée E, F ou G au DPE doit aussi avoir un audit énergétique."),
  ("le diagnostic de performance énergétique (DPE), qui classe le logement de A à G ;",
   "le diagnostic de performance énergétique (DPE), qui classe le logement de A à G ;\nl'audit énergétique, pour une maison ou un immeuble en un seul lot classé E, F ou G ;"),
  ("dix ans pour le DPE, et parfois sans limite", "dix ans pour le DPE (sauf s'il date d'avant juillet 2021 : il n'est plus valable), et parfois sans limite"),
 ],
 "dossier-de-location-solide": [
  ("Dans les zones où la demande est forte, les dossiers de location sont examinés vite. Un dossier complet et soigné fait gagner du temps et inspire confiance.",
   "Un dossier de location solide comprend une pièce d'identité, un justificatif de domicile, un justificatif d'activité et des justificatifs de ressources, puis les mêmes pièces pour le garant s'il y en a un. Complet et lisible, il fait gagner du temps et inspire confiance, surtout là où la demande est forte."),
 ],
 "dpe-classes-a-g-comprendre": [
  ("Ce que mesure le diagnostic de performance énergétique, sa durée de validité, son impact sur la vente et la location, et comment améliorer la classe d'un logement.",
   "Ce que mesure le diagnostic de performance énergétique (DPE), sa durée de validité, son effet sur la vente et la location, et comment améliorer sa classe."),
  ("et reste valable dix ans, sauf évolution de la réglementation.", "et reste valable dix ans. Un DPE réalisé avant juillet 2021 n'est plus valable."),
  ("Pour la location, la loi interdit progressivement la mise en location des logements les plus énergivores, selon un calendrier fixé par les textes. Pour la vente, un audit énergétique peut être exigé pour certains logements très énergivores, et la classe influe sur le prix et l'attractivité.",
   "Pour la location, la loi interdit progressivement la mise en location des logements les plus énergivores : classe G depuis le 1er janvier 2025, classe F à partir du 1er janvier 2028, classe E à partir du 1er janvier 2034. Pour la vente d'une maison ou d'un immeuble en un seul lot classé E, F ou G, un audit énergétique est obligatoire, et la classe influe sur le prix et l'attractivité."),
  ("Le DPE classe un logement de A à G et reste valable dix ans.", "Le DPE classe un logement de A à G et reste valable dix ans, sauf s'il date d'avant juillet 2021."),
 ],
 "frais-de-notaire-comprendre": [
  ("Les « frais de notaire » ne vont pas tous au notaire. Ils se composent surtout de taxes reversées à l'État et aux collectivités. Bien les connaître permet de calculer un budget d'achat réaliste.",
   "Les frais de notaire représentent 7 à 8 % du prix dans l'ancien et 2 à 3 % dans le neuf : comptez environ 16 000 € pour un logement ancien à 200 000 €. Ils ne vont pas tous au notaire : l'essentiel est fait de taxes reversées à l'État et aux collectivités."),
  ("Ces frais ne peuvent généralement pas être inclus dans le prêt immobilier : ils sont à régler avec l'apport personnel.", "Les banques demandent le plus souvent que ces frais soient réglés avec l'apport personnel ; certaines acceptent de les financer, selon le dossier."),
  ("il faut prévoir un montant de l'ordre de 14 000 à 16 000 € de frais de notaire, selon le département et la nature du bien.",
   "il faut prévoir environ 16 000 € de frais de notaire dans l'Aude, le Gard ou l'Hérault, où le droit départemental a été porté à 5 % en 2025 (4,5 % pour une première propriété achetée comme résidence principale)."),
  ("mais les droits de mutation varient selon les départements. Le total dépend donc du lieu et du type de bien.",
   "mais les droits de mutation varient selon les départements : l'Aude, le Gard et l'Hérault ont porté leur part à 5 % en 2025, contre 4,5 % auparavant. Ce taux de 4,5 % reste appliqué à une première propriété achetée comme résidence principale."),
 ],
 "home-staging-mieux-vendre": [
  ("Un acheteur décide en quelques secondes, souvent dès la photo de l'annonce. Le home staging consiste à préparer un bien pour qu'on s'y projette facilement. Pas besoin de gros travaux : quelques gestes suffisent.",
   "Le home staging consiste à préparer un logement pour que l'acheteur s'y projette facilement : désencombrer, dépersonnaliser, nettoyer, réparer, éclairer. Pas besoin de gros travaux : huit gestes suffisent, à faire avant les photos, car un acheteur décide souvent dès la première image de l'annonce."),
 ],
 "loyers-impayes-reflexes-proprietaire": [
  ("Un loyer impayé n'est jamais agréable, mais il se traite mieux quand on agit vite et avec méthode. Voici les premiers réflexes, et pourquoi il vaut mieux s'y préparer avant même de louer.",
   "Face à un loyer impayé, contactez le locataire dès le premier retard, confirmez par écrit, puis prévenez la caution et l'assurance dans les délais du contrat. Si rien ne bouge, passez à la mise en demeure, puis au commandement de payer. Agir vite et avec méthode évite que la dette s'installe."),
 ],
 "mandat-exclusif-ou-simple": [
  ("Pour faire appel à une agence, il faut signer un mandat. Il en existe deux grandes formes : le mandat simple et le mandat exclusif. Le bon choix dépend de votre bien, de votre calendrier et du niveau d'accompagnement attendu.",
   "Le mandat simple vous laisse vendre vous-même ou par plusieurs agences ; le mandat exclusif confie la vente à une seule agence, qui concentre ses moyens sur votre bien. Le bon choix dépend de votre bien, de votre calendrier et du niveau d'accompagnement attendu."),
  ("Les conditions de résiliation figurent dans le mandat. Elles dépendent de sa durée et de sa forme : relisez-les avant de signer et demandez des précisions.",
   "Un mandat exclusif ne peut pas être dénoncé pendant ses trois premiers mois. Ensuite, chaque partie peut y mettre fin à tout moment, par lettre recommandée avec avis de réception, en prévenant quinze jours à l'avance. Pour un mandat simple, les conditions figurent dans le contrat : relisez-les avant de signer."),
  ("Cela dépend de ce qui est prévu au mandat : à la charge du vendeur ou de l'acquéreur. Le prix affiché doit préciser si les honoraires sont inclus.",
   "Chez LOTIER Immobilier, ils sont à la charge du vendeur et compris dans le prix affiché, selon un barème publié, de 5 à 10 % TTC (minimum 3 000 €). Ailleurs, cela dépend du mandat : vendeur ou acquéreur."),
 ],
 "meuble-ou-vide-choisir-location": [
  ("Meublé ou vide ? Le choix change la durée du bail, le public visé, le dépôt de garantie et la fiscalité. Il n'y a pas de bonne réponse unique : tout dépend de votre bien et de vos objectifs.",
   "Louée vide, une habitation l'est en général pour trois ans, avec un dépôt de garantie d'un mois de loyer ; meublée, pour un an (neuf mois pour un étudiant), avec un dépôt de deux mois au plus et une fiscalité différente. Le bon choix dépend de votre bien, du locataire visé et de vos objectifs."),
 ],
 "premier-achat-erreurs-a-eviter": [
  ("Acheter son premier logement est une étape importante, et chaque erreur coûte cher. Voici les six pièges les plus fréquents, et comment les éviter.",
   "Les six erreurs les plus fréquentes d'un premier achat : un budget sans marge, des charges oubliées, des travaux sous-estimés, une copropriété non vérifiée, une décision trop rapide ou trop tardive, un quartier mal observé. Voici comment éviter chacune."),
  ("le changement d'adresse et l'état des lieux de remise des clés.", "le changement d'adresse et la visite du logement le jour de la remise des clés."),
 ],
 "travaux-en-copropriete-qui-decide": [
  ("Parties communes et privatives, vote en assemblée, travaux urgents, financement, plan pluriannuel : comprendre comment se décident et se financent les travaux d'un immeuble.",
   "Parties communes ou privatives, vote en assemblée, travaux urgents, fonds de travaux, plan pluriannuel : qui décide des travaux d'un immeuble et qui les paie."),
  ("Ravalement, toiture, ascenseur, isolation : les travaux en copropriété sont souvent coûteux et se décident ensemble. Qui vote, comment s'organise le chantier, et comment se répartit la facture ?",
   "En copropriété, c'est l'assemblée générale qui décide des travaux sur les parties communes, et chaque copropriétaire paie selon ses tantièmes. Seule exception : en cas d'urgence, le syndic peut lancer sans vote les travaux nécessaires à la sauvegarde de l'immeuble. Ravalement, toiture, ascenseur, isolation : voici qui vote, comment s'organise le chantier et comment se répartit la facture."),
 ],
 "visiter-un-appartement-checklist": [
  ("Visiter un appartement : la check-list de l'acheteur", "Visiter un appartement : la liste de contrôle de l'acheteur"),
  ("Une check-list simple à imprimer.", "Une liste simple à imprimer."),
  ("Une visite dure souvent moins d'une demi-heure, et elle compte pour un achat qui engage des années. Voici une check-list pour ne rien oublier.",
   "Pendant la visite d'un appartement, regardez l'humidité, les fenêtres, l'électricité, le chauffage et les parties communes, puis demandez les charges, la taxe foncière, les travaux votés et le DPE. Comptez de 30 à 45 minutes : voici la liste de contrôle à garder sous la main."),
 ],
 "vivre-a-beziers": [
  ("Béziers se visite de loin : la cathédrale Saint-Nazaire domine l'Orb, et le Pont Vieux enjambe la rivière depuis des siècles. C'est aussi une ville où l'on vit bien, entre patrimoine, canal du Midi et proximité du littoral.",
   "Vivre à Béziers (34500), c'est profiter d'un centre ancien, du canal du Midi et d'un littoral tout proche{prix:beziers}. La cathédrale Saint-Nazaire domine l'Orb, et le Pont Vieux enjambe la rivière depuis des siècles."),
  ("Au 40 rue Française, 34500 Béziers.", "Au 40 rue Française, 1er étage, 34500 Béziers."),
 ],
 "vivre-a-carcassonne": [
  ("canal du Midi, Lac de la Cavayère :", "canal du Midi, lac de la Cavayère :"),
  ("Carcassonne, c'est d'abord sa Cité médiévale, inscrite au patrimoine mondial. C'est aussi une ville du quotidien, avec sa Bastide, son canal du Midi et un cadre de vie tourné vers l'Aude et le Minervois.",
   "Vivre à Carcassonne (11000), c'est choisir entre la Bastide Saint-Louis, la ville du quotidien, les abords de la Cité médiévale et les villages voisins{prix:carcassonne}. Le canal du Midi, le Minervois et le Cabardès sont tout proches."),
  ("L'agence LOTIER accompagne les projets dans l'Aude, sur le couloir de l'Aude : un conseiller peut vous présenter le marché.", "L'agence LOTIER accompagne les projets à Carcassonne et dans les communes voisines, comme Capendu, Trèbes ou Limoux : un conseiller peut vous présenter le marché."),
  ("Le lac de la Cavayère, au nord de la ville, est", "Le lac de la Cavayère, au sud-est de la ville, est"),
  ("Un accompagnement sur le couloir de l'Aude", "Un accompagnement à Carcassonne et dans les communes voisines"),
  ("LOTIER Immobilier accompagne les projets sur le couloir de l'Aude. Nos conseillers", "LOTIER Immobilier accompagne les projets à Carcassonne et dans les communes voisines, dont Capendu et Trèbes. Nos conseillers"),
  ("Oui, nos conseillers accompagnent les projets sur le couloir de l'Aude, dont Carcassonne.", "Oui. Nos conseillers accompagnent les projets de vente, d'achat, de location et de gestion à Carcassonne et dans les communes voisines, dont Capendu, Trèbes et Limoux."),
 ],
 "vivre-a-montpellier": [
  ("Montpellier est une ville vivante, étudiante et en pleine évolution. Son centre historique côtoie des quartiers contemporains et un réseau de tramway qui irrigue l'agglomération.",
   "Vivre à Montpellier (34000), c'est choisir entre un centre historique piéton et des quartiers récents reliés par le tramway{prix:montpellier}. La ville est vivante, étudiante et en pleine évolution."),
  ("LOTIER Immobilier dispose d'une agence à Montpellier.", "LOTIER Immobilier vous reçoit à Montpellier, sur rendez-vous, au 469 rue Favre de Saint-Castor (34080)."),
 ],
 "vivre-a-nimes": [
  ("Nîmes est une ville romaine par ses monuments, et méridionale par son art de vivre. Les Arènes, la Maison Carrée et les jardins de la Fontaine en font l'une des villes les plus riches en patrimoine du Languedoc.",
   "Vivre à Nîmes (30000), c'est habiter une ville romaine par ses monuments et méridionale par son art de vivre{prix:nimes}. Les Arènes, la Maison Carrée et les jardins de la Fontaine en font l'une des villes les plus riches en patrimoine du Languedoc."),
  ("LOTIER Immobilier dispose d'une agence à Nîmes. Nos équipes", "LOTIER Immobilier vous reçoit sur rendez-vous à Rodilhan (3 rue Bosquet, 30230), près de Nîmes. Nos équipes"),
  ("L'agence LOTIER dispose d'une agence à Nîmes.", "LOTIER Immobilier vous reçoit sur rendez-vous à Rodilhan, près de Nîmes."),
 ],
}


def _prix():
    """« , avec un prix médian de … » par ville, d'après data/prix-communes.json (rien si le fichier manque)."""
    try:
        d = json.load(open(os.path.join(ROOT, "data", "prix-communes.json"), encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    n = lambda x: f"{round(x):,}".replace(",", "\u202f")
    out = {}
    for c in d.get("communes") or []:
        a, m = c.get("appartement"), c.get("maison")
        if a and m:
            out[c["slug"]] = f", avec un prix médian de {n(a['m2'])}\u00a0€ le m² pour un appartement et de {n(m['m2'])}\u00a0€ pour une maison (ventes de {d['periode']}, source DGFiP)"
    return out


def corriger(liste):
    """Applique les corrections aux articles de Collab (format du générateur) et renvoie la même liste."""
    if not liste: return liste
    prix = _prix()
    for a in liste:
        couples, faits = TEXTES.get(a["slug"], []), 0
        def t(x):
            nonlocal faits
            for ancien, nouveau in couples:
                if ancien in x:
                    for v, p in prix.items(): nouveau = nouveau.replace("{prix:" + v + "}", p)
                    if "{prix:" in nouveau: nouveau = nouveau.split("{prix:")[0] + nouveau.split("}", 1)[1]
                    x = x.replace(ancien, nouveau); faits += 1
            return x
        def bloc(b):
            if isinstance(b, str): return t(b)
            if isinstance(b, list): return [y for x in b for y in t(x).split("\n")]
            return b
        for cle in ("title", "desc", "intro", "seo_title", "alt"):
            if a.get(cle): a[cle] = t(a[cle])
        a["sections"] = [(t(h), [bloc(b) for b in blocs]) for h, blocs in a["sections"]]
        a["retenir"] = [t(x) for x in a["retenir"]]
        a["faq"] = [(t(q), t(r)) for q, r in a["faq"]]
        if a["slug"] in BOUTONS and a["cta"] == BOUTONS[a["slug"]][0]: a["cta"] = BOUTONS[a["slug"]][1]
        if faits and (a.get("maj") or a["date"]) < LE: a["maj"] = LE
        if faits < len(couples) and os.path.basename(sys.argv[0]) == "build_pages.py":
            print(f"  corrections_collab : {a['slug']} : {len(couples) - faits} correction(s) sans objet (texte changé dans Collab ?)")
    return liste
