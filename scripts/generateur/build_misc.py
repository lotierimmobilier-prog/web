# -*- coding: utf-8 -*-
# Pages techniques et légales : plan du site, 404, mentions légales, confidentialité, honoraires, CGV,
# plus .htaccess, site.webmanifest et security.txt.
import os, json
from common import *
from content_guides import GUIDES

NOINDEX = "noindex, follow"
PH_TXT = "[À COMPLÉTER]"

def hero(title, lead, crumb):
    return f'''    <section class="page-hero">
      <span class="orb o1" aria-hidden="true"></span><span class="orb o2" aria-hidden="true"></span>
      <div class="container">
        <nav class="breadcrumb" aria-label="Fil d'Ariane"><a href="index.html">Accueil</a><span aria-hidden="true">/</span><span aria-current="page">{e(crumb)}</span></nav>
        <h1 class="display page-title">{e(title)}</h1>
        <p class="lead">{e(lead)}</p>
      </div>
    </section>'''

def legal_page(folder, title, lead, crumb, blocks, desc, note="Page à valider par l'agence avant publication : les champs entre crochets sont à compléter. Ce texte ne remplace pas l'avis d'un professionnel du droit.", robots=None, extra_ld=()):
    """Page légale servie à l'adresse /<folder>/ (dossier avec index.html), comme sur l'ancien site."""
    prefix = "../"
    legal_note = f'<p class="legal-note glass">{e(note)}</p>' if note else ""
    body = f'''    <section class="page-hero">
      <span class="orb o1" aria-hidden="true"></span><span class="orb o2" aria-hidden="true"></span>
      <div class="container">
        <nav class="breadcrumb" aria-label="Fil d'Ariane"><a href="{prefix}index.html">Accueil</a><span aria-hidden="true">/</span><span aria-current="page">{e(crumb)}</span></nav>
        <h1 class="display page-title">{e(title)}</h1>
        <p class="lead">{e(lead)}</p>
      </div>
    </section>

    <article class="container article legal">
      {legal_note}
      <div class="prose">
{blocks}
      </div>
    </article>'''
    os.makedirs(f"{ROOT}/{folder}", exist_ok=True)
    open(f"{ROOT}/{folder}/index.html", "w", encoding="utf-8").write(
        shell(prefix, f"{title} | LOTIER Immobilier", desc, f"{folder}/", body,
              [breadcrumb_ld([("Accueil", SITE + "/"), (crumb, f"{SITE}/{folder}/")]), *extra_ld], "assets/og-lotier.jpg", robots=robots or NOINDEX))

# ---------- Mentions légales (informations reprises de l'ancien site) ----------
NOTE_REPRISE = ""
def fact(title, rows):
    items = "".join(f"<div><dt>{e(k)}</dt><dd>{v}</dd></div>" for k, v in rows)
    return f'<section class="glass fact"><h2>{e(title)}</h2><dl>{items}</dl></section>'

mentions_facts = "".join([
    fact("Éditeur du site", [
        ("Raison sociale", "SARL LOTIER, enseigne LOTIER Immobilier"),
        ("Forme et capital", "Société à responsabilité limitée au capital de 7 500 €"),
        ("Siège social", "40 rue Française, 1er étage, 34500 Béziers"),
        ("SIRET", "452 117 294 00044"),
        ("RCS", "Béziers, n° 452 117 294"),
        ("TVA intracommunautaire", "FR21 452 117 294"),
        ("Gérant", "Nicolas Popovitch"),
        ("Directeur de la publication", "Jérôme Bouba"),
        ("Adresse du site", "lotier.immo"),
        ("Contact", f'<a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a><br><a href="mailto:contact@lotier-immobilier.com">contact@lotier-immobilier.com</a>')]),
    fact("Carte professionnelle", [
        ("Numéro", 'CPI3401 2016 000 014 824<br><a href="https://www.cci.fr/agent-immobilier/documents/LOTIER/cartes/CPI34012016000014824" target="_blank" rel="noopener">Vérifier sur le registre des agents immobiliers (CCI)</a>'),
        ("Titulaire", "Nicolas Popovitch"),
        ("Délivrée par", "La CCI de l'Hérault"),
        ("Valable jusqu'au", "6 octobre 2028"),
        ("Activités", "Transaction sur immeubles et fonds de commerce (sans détention de fonds), gestion immobilière et syndic de copropriété")]),
    fact("Assurance et garanties financières", [
        ("Assurance responsabilité civile professionnelle", "SO.CA.F., Paris 15e"),
        ("Caisse de garantie", "SO.CA.F., garantie n° 105 708 080, 26 rue de Suffren, 75015 Paris"),
        ("Transaction sur immeubles et fonds de commerce", "110 000 €"),
        ("Gestion immobilière", "230 000 €"),
        ("Syndic de copropriété", "870 000 €")]),
    fact("Médiation de la consommation", [
        ("Médiateur", "Médiation Vivons Mieux Ensemble"),
        ("Adresse", "2 impasse de Beauregard, 54000 Nancy"),
        ("Site internet", '<a href="https://www.mediation-vivons-mieux-ensemble.fr" rel="noopener">www.mediation-vivons-mieux-ensemble.fr</a>'),
        ("Coût", "Procédure gratuite pour le consommateur"),
        ("Cadre", "Règlement amiable des litiges entre le professionnel et le consommateur, selon les articles L611-1 à L641-1 et R612-1 à R616-2 du Code de la consommation, sous conditions de recevabilité de la saisine. Le médiateur est neutre, indépendant et impartial ; la procédure de saisine est expliquée sur son site.")]),
    fact("Hébergement du site", [
        ("Hébergeur", "Hostinger International Ltd"),
        ("Adresse", "61 Lordou Vironos Street, 6023 Larnaca, Chypre"),
        ("Site internet", '<a href="https://www.hostinger.fr/" rel="noopener">www.hostinger.fr</a>')]),
])
legal_page("mentions-legales", "Mentions légales", "Qui édite ce site, quelles sont nos garanties et comment nous joindre.", "Mentions légales", f'''
        <div class="fact-grid">{mentions_facts}</div>
        <h2>Agents commerciaux</h2>
        <p>Les conseillers présentés sur la page <a class="text-link" href="../nos-agents/">Nos agents</a> sont des agents commerciaux indépendants, immatriculés au registre spécial des agents commerciaux (RSAC). Ils exercent pour le compte de la SARL LOTIER, sous sa carte professionnelle. Le numéro RSAC de chaque agent figure sur sa page et sur les annonces qu'il présente.</p>
        <h2>Honoraires</h2>
        <p>Le barème de nos honoraires de vente, de location, de gestion locative et de syndic est publié, en euros toutes taxes comprises, sur la page <a class="text-link" href="../nos-honoraires/">Nos honoraires</a>. Il est identique à celui affiché en agence.</p>
        <h2>Annonces</h2>
        <p>Les annonces sont publiées par l'agence et ses agents à partir de notre logiciel de transaction, et reprises chaque jour sur ce site. Les prix de vente s'entendent honoraires inclus, à la charge du vendeur, sauf mention contraire dans l'annonce. Les surfaces, les diagnostics et les descriptions sont donnés à titre indicatif et ne constituent pas un document contractuel. Un bien peut être vendu, loué ou retiré entre deux mises à jour.</p>
        <h2>Propriété intellectuelle et droits d'auteur</h2>
        <p>Les textes, la mise en page, les illustrations et le logo du site sont la propriété de la SARL LOTIER, sauf mention contraire. Les informations présentes sur ce site peuvent être téléchargées, reproduites ou imprimées à condition de les utiliser à des fins personnelles et non commerciales, de ne pas les modifier et de reproduire sur chaque copie la mention des droits d'auteur (contact@lotier-immobilier.com). Toute autre utilisation est interdite sans autorisation écrite préalable de LOTIER.</p>
        <h2>Photographies</h2>
        <p>Les photographies des annonces et les portraits des agents sont fournis par l'agence et ses agents ; ils ne peuvent pas être réutilisés sans autorisation. Les photographies d'illustration des villes et des articles proviennent de banques d'images sous licence libre, principalement Pexels.</p>
        <h2>Responsabilité</h2>
        <p>Les informations publiées sur ce site ont une valeur indicative et sont fournies en l'état. Les articles de blog donnent des repères généraux et ne remplacent pas un conseil personnalisé. Les annonces présentées peuvent évoluer ou être retirées sans préavis. LOTIER se réserve le droit de modifier ce site et les présentes mentions à tout moment. LOTIER Immobilier ne saurait être tenue responsable des dommages directs ou indirects résultant d'une information contenue sur ce site, ni du contenu des sites externes vers lesquels renvoient certains liens, qui ne sont pas sous son contrôle.</p>
        <h2>Données personnelles</h2>
        <p>La SARL LOTIER est responsable du traitement des données personnelles collectées sur ce site. Les finalités, les durées de conservation et vos droits (accès, rectification, effacement, opposition, limitation, portabilité) sont détaillés dans notre <a class="text-link" href="../lotier-rgpd/">politique de confidentialité (RGPD)</a>. Pour exercer vos droits, écrivez à <a href="mailto:contact@lotier-immobilier.com">contact@lotier-immobilier.com</a>. Vous pouvez aussi saisir la CNIL (<a href="https://www.cnil.fr" rel="noopener">www.cnil.fr</a>) si vous estimez que vos droits ne sont pas respectés.</p>
        <h2>Cookies</h2>
        <p>Ce site ne dépose aucun cookie sans votre accord. Sa fréquentation est mesurée avec Umami, un outil de statistiques sans cookie, hébergé dans l'Union européenne, que vous pouvez refuser. Avec votre accord seulement, il affiche de la publicité de Google (AdSense), qui dépose des cookies. Le détail de ce qui est enregistré dans votre navigateur et la façon de le gérer figurent sur la page <a class="text-link" href="../cookies/">Cookies et traceurs</a>.</p>
        <h2>Messagerie</h2>
        <p>Pour toute remarque sur le fonctionnement du site, écrivez à <a href="mailto:contact@lotier-immobilier.com">contact@lotier-immobilier.com</a>. Les messages transmis par internet peuvent être interceptés : leur confidentialité ne peut être garantie jusqu'à leur réception.</p>
        <h2>Assistant en ligne</h2>
        <p>Auguste, l'assistant du site, est un programme automatisé. Il répond aux premières questions sur nos services et vous met en relation avec un conseiller ; ses réponses sont indicatives et ne remplacent pas un conseil personnalisé.</p>
        <h2>Accessibilité</h2>
        <p>L'état d'accessibilité du site et les moyens de signaler une difficulté figurent dans notre <a class="text-link" href="../accessibilite/">déclaration d'accessibilité</a>.</p>
        <p>Dernière mise à jour : novembre 2026.</p>''',
  "Mentions légales de LOTIER Immobilier : éditeur, carte professionnelle, assurance, garantie financière, médiateur de la consommation et hébergement.", note=NOTE_REPRISE)

# ---------- Politique de confidentialité (RGPD) ----------
rgpd_toc = [("responsable", "Responsable du traitement"), ("referent", "Référent à la protection des données"), ("perimetre", "Périmètre"), ("donnees", "Données collectées"), ("finalites", "Finalités et bases légales"),
            ("destinataires", "Destinataires"), ("durees", "Durées de conservation"), ("droits", "Vos droits"), ("exercer", "Exercer vos droits"), ("securite", "Sécurité"), ("transferts", "Transferts hors Union européenne"), ("reclamation", "Réclamation auprès de la CNIL"), ("cookies", "Cookies")]
toc_html = '<nav class="glass toc" aria-label="Sommaire"><span class="label">Sommaire</span><ul>' + "".join(f'<li><a href="#{a}">{e(t)}</a></li>' for a, t in rgpd_toc) + "</ul></nav>"
bref = '<div class="fact-grid fact-grid-3">' + "".join(f'<section class="glass fact"><h2>{e(t)}</h2><p>{e(p)}</p></section>' for t, p in [
    ("Vos données ne sont pas vendues", "Elles servent à traiter votre demande et à exécuter nos contrats. Nous ne les vendons, ne les louons ni ne les cédons à des fins commerciales."),
    ("Vous gardez la main", "Accès, rectification, effacement, opposition, limitation, portabilité : écrivez-nous, nous répondons sous un mois."),
    ("Un référent dédié", "Jérôme Bouba, référent à la protection des données, répond à vos questions. En cas de violation, la CNIL est informée sous 72 heures.")]) + "</div>"
rgpd_ident = fact("Responsable du traitement", [
    ("Raison sociale", "SARL LOTIER (LOTIER Immobilier)"),
    ("Siège", "40 rue Française, 1er étage, 34500 Béziers"),
    ("SIRET", "452 117 294 00044"),
    ("RCS", "Béziers, n° 452 117 294"),
    ("Représentant légal", "Nicolas Popovitch, gérant"),
    ("Téléphone", PHONE_DISPLAY),
    ("E-mail", '<a href="mailto:contact@lotier-immobilier.com">contact@lotier-immobilier.com</a>'),
    ("Site", "lotier.immo")])
legal_page("lotier-rgpd", "Politique de confidentialité (RGPD)", "Comment LOTIER Immobilier protège vos données personnelles, et comment exercer vos droits.", "Données personnelles (RGPD)", f'''
        {bref}
        {toc_html}
        <p>En qualité de responsable du traitement, LOTIER Immobilier respecte le règlement (UE) 2016/679 du 27 avril 2016 (RGPD) et la loi n° 78-17 du 6 janvier 1978 modifiée relative à l'informatique, aux fichiers et aux libertés.</p>
        <h2 id="responsable">Responsable du traitement</h2>
        <p>Les données personnelles sont collectées et traitées par la SARL LOTIER, qui exerce ses activités de transaction, de gestion locative et de syndic de copropriété à Béziers, Montpellier, Nîmes et Carcassonne.</p>
        {rgpd_ident}
        <h2 id="referent">Référent à la protection des données</h2>
        <p>LOTIER Immobilier a désigné un référent chargé de veiller au respect de la réglementation, pour les traitements réalisés en agence comme sur le site.</p>
        <ul>
          <li><b>Référent :</b> Jérôme Bouba ;</li>
          <li><b>E-mail :</b> <a href="mailto:jerome.bouba@lotier-immobilier.com">jerome.bouba@lotier-immobilier.com</a> ;</li>
          <li><b>Courrier :</b> LOTIER Immobilier, Référent protection des données, 40 rue Française, 1er étage, 34500 Béziers.</li>
        </ul>
        <h2 id="perimetre">Périmètre</h2>
        <p>Cette politique couvre les données recueillies <b>en agence</b> (projets de vente, d'achat ou de location, mandats, baux, états des lieux, assemblées générales de copropriété) et celles issues <b>du site</b> lotier.immo (formulaires, messages, données de navigation).</p>
        <h2 id="donnees">Données collectées</h2>
        <h3>En agence</h3>
        <ul>
          <li><b>Identification :</b> nom, prénom, date et lieu de naissance, adresse postale, téléphone, e-mail, pièce d'identité ;</li>
          <li><b>Situation financière :</b> revenus, avis d'imposition, relevés bancaires, garanties locatives, dans le cadre de la gestion locative et du syndic ;</li>
          <li><b>Bien immobilier :</b> adresse, surface, diagnostics, état des lieux, règlement de copropriété ;</li>
          <li><b>Contrats :</b> mandats, baux, procès-verbaux d'assemblée générale, correspondances, quittances.</li>
        </ul>
        <h3>Sur le site</h3>
        <ul>
          <li><b>Contact :</b> nom, prénom, e-mail, téléphone saisis dans les formulaires ;</li>
          <li><b>Projet :</b> type de bien recherché, localisation, budget, informations saisies librement dans vos messages ;</li>
          <li><b>Demande sur une annonce :</b> la référence du bien concerné et l'agent qui le présente, joints à votre demande de rappel ;</li>
          <li><b>Assistant en ligne :</b> les messages que vous écrivez à Auguste, l'assistant du site ;</li>
          <li><b>Navigation :</b> données techniques de connexion (adresse IP, type de navigateur) traitées par l'hébergeur pour assurer le fonctionnement et la sécurité du site.</li>
        </ul>
        <p>Les champs signalés comme obligatoires sont nécessaires au traitement de votre demande : sans eux, nous ne pouvons pas y donner suite.</p>
        <p>Les formulaires de contact et de rappel, l'estimation en ligne et l'assistant Auguste transmettent vos informations à Collab, le logiciel de gestion de l'agence. Une demande de rappel faite depuis une annonce est adressée à l'agent qui présente ce bien. Le formulaire de candidature de la page « Rejoindre » prépare un e-mail : les informations partent depuis votre propre messagerie.</p>
        <h2 id="finalites">Finalités et bases légales</h2>
        <table class="legal-table">
          <thead><tr><th scope="col">Finalité</th><th scope="col">Base légale</th></tr></thead>
          <tbody>
            <tr><td>Gestion des projets de vente, d'achat ou de location</td><td>Exécution d'un contrat ou de mesures précontractuelles</td></tr>
            <tr><td>Gestion locative : baux, quittances, états des lieux, charges</td><td>Exécution du mandat de gestion</td></tr>
            <tr><td>Syndic : convocations, procès-verbaux, appels de fonds, sinistres</td><td>Exécution du contrat de syndic</td></tr>
            <tr><td>Comptabilité, obligations fiscales, lutte contre le blanchiment et le financement du terrorisme</td><td>Obligation légale</td></tr>
            <tr><td>Réponse à vos demandes de contact, de rappel et d'estimation, et aux questions posées à l'assistant en ligne</td><td>Mesures précontractuelles prises à votre demande</td></tr>
            <tr><td>Communications commerciales, newsletters, propositions de biens</td><td>Votre consentement, retirable à tout moment</td></tr>
            <tr><td>Présentation des agents et de l'équipe sur le site (photo, coordonnées professionnelles)</td><td>Consentement de la personne concernée</td></tr>
            <tr><td>Sécurité du site, amélioration du service, statistiques de fréquentation (sans cookie)</td><td>Intérêt légitime</td></tr>
            <tr><td>Gestion des litiges et recouvrement</td><td>Intérêt légitime (défense de nos droits)</td></tr>
          </tbody>
        </table>
        <h2 id="destinataires">Destinataires</h2>
        <p>Vos données sont traitées par les collaborateurs habilités de l'agence, dans le strict cadre de leurs missions. Elles peuvent être transmises, dans la limite du nécessaire, à :</p>
        <ul>
          <li>nos prestataires de logiciels de gestion immobilière (ICS, logiciel Spirit) et de comptabilité de syndic (CEGIMM) ;</li>
          <li>les notaires, diagnostiqueurs, géomètres et autres professionnels intervenant dans votre dossier ;</li>
          <li>les assureurs (garantie des loyers impayés, assurance de l'immeuble, sinistres) et les établissements bancaires concernés par votre dossier ;</li>
          <li>les agents commerciaux indépendants de l'agence, pour les demandes qui portent sur les biens qu'ils présentent ;</li>
          <li>Collab, notre logiciel de gestion interne, qui reçoit les demandes envoyées depuis le site et les échanges avec l'assistant en ligne ;</li>
          <li>notre hébergeur (Hostinger) et nos prestataires de maintenance informatique ;</li>
          <li>notre outil de mesure d'audience (Umami), qui reçoit des statistiques de fréquentation du site, hébergées dans l'Union européenne ;</li>
          <li>Google (AdSense), uniquement si vous acceptez la publicité : il reçoit des données de navigation pour afficher des annonces ;</li>
          <li>Trustindex, le service qui affiche les avis Google, uniquement si vous choisissez de les afficher ;</li>
          <li>un prestataire d'envoi d'e-mails, si vous avez consenti à recevoir nos communications commerciales ;</li>
          <li>les autorités administratives ou judiciaires, sur demande légale.</li>
        </ul>
        <p>Vos données ne sont ni vendues, ni louées, ni cédées à des tiers à leurs propres fins commerciales.</p>
        <h2 id="durees">Durées de conservation</h2>
        <table class="legal-table">
          <thead><tr><th scope="col">Type de données</th><th scope="col">Durée</th></tr></thead>
          <tbody>
            <tr><td>Contacts sans projet précis</td><td>3 mois</td></tr>
            <tr><td>Prospects (coordonnées et projet communiqués)</td><td>3 ans à compter du dernier contact</td></tr>
            <tr><td>Clients : locataires, propriétaires mandants, copropriétaires</td><td>Durée de la relation contractuelle, puis 5 ans</td></tr>
            <tr><td>Dossiers de lutte contre le blanchiment</td><td>5 ans après la fin de la relation d'affaires</td></tr>
            <tr><td>Documents comptables et pièces justificatives</td><td>10 ans</td></tr>
            <tr><td>Cookies et traceurs soumis à consentement</td><td>13 mois maximum</td></tr>
          </tbody>
        </table>
        <p>À l'issue de ces durées, les données sont supprimées ou anonymisées.</p>
        <h2 id="droits">Vos droits</h2>
        <ul>
          <li><b>Accès :</b> obtenir une copie de vos données et des informations sur leur traitement ;</li>
          <li><b>Rectification :</b> faire corriger des données inexactes ou incomplètes ;</li>
          <li><b>Effacement :</b> demander la suppression de vos données dans les cas prévus par la loi ;</li>
          <li><b>Limitation :</b> suspendre temporairement le traitement dans certains cas ;</li>
          <li><b>Portabilité :</b> recevoir vos données dans un format structuré et lisible par machine ;</li>
          <li><b>Opposition :</b> vous opposer à tout moment au traitement, notamment à la prospection commerciale, sans avoir à vous justifier ;</li>
          <li><b>Retrait du consentement :</b> à tout moment, sans effet sur les traitements antérieurs ;</li>
          <li><b>Directives après décès :</b> définir le sort de vos données après votre décès (loi n° 2016-1321 du 7 octobre 2016).</li>
        </ul>
        <p>Pour ne plus recevoir nos communications commerciales, écrivez-nous ou utilisez le lien de désinscription présent dans chaque e-mail.</p>
        <h2 id="exercer">Exercer vos droits</h2>
        <p>Adressez votre demande à notre référent : par e-mail à <a href="mailto:jerome.bouba@lotier-immobilier.com">jerome.bouba@lotier-immobilier.com</a>, par courrier au 40 rue Française, 1er étage, 34500 Béziers, ou par téléphone au {PHONE_DISPLAY}. Indiquez vos nom, prénom, adresse postale et e-mail. En cas de doute raisonnable, nous pouvons vous demander un justificatif d'identité.</p>
        <p>Nous répondons dans un délai d'un mois à compter de la réception de votre demande. Ce délai peut être prolongé de deux mois en raison de la complexité ou du nombre de demandes : vous en serez alors informé.</p>
        <h2 id="securite">Sécurité</h2>
        <p>Nous mettons en œuvre des mesures techniques et organisationnelles adaptées :</p>
        <ul>
          <li>accès limités aux collaborateurs concernés, selon leurs missions ;</li>
          <li>communications sécurisées (HTTPS) ;</li>
          <li>sauvegardes régulières ;</li>
          <li>sensibilisation des collaborateurs à la protection des données ;</li>
          <li>obligations de confidentialité et de protection des données imposées à nos prestataires.</li>
        </ul>
        <p>En cas de violation de données présentant un risque pour vos droits et libertés, nous la notifions à la CNIL dans les 72 heures et, si le risque est élevé, nous vous en informons dans les meilleurs délais.</p>
        <h2 id="transferts">Transferts hors Union européenne</h2>
        <p>Nous traitons vos données principalement dans l'Union européenne. Si un prestataire impliquait un transfert hors de l'Union (par exemple certains outils de messagerie ou d'envoi d'e-mails), ce transfert serait encadré par des garanties reconnues par la Commission européenne : décision d'adéquation, clauses contractuelles types ou règles d'entreprise contraignantes.</p>
        <h2 id="reclamation">Réclamation auprès de la CNIL</h2>
        <p>Nous vous invitons à nous contacter en premier lieu. En l'absence de réponse ou si elle ne vous satisfait pas, vous pouvez saisir la Commission nationale de l'informatique et des libertés (CNIL), autorité de contrôle française : 3 place de Fontenoy, TSA 80715, 75334 Paris Cedex 07, téléphone 01 53 73 22 22, <a class="text-link" href="https://www.cnil.fr/fr/plaintes" rel="noopener">cnil.fr/fr/plaintes</a>.</p>
        <h2 id="cookies">Cookies</h2>
        <p>Un cookie est un petit fichier enregistré sur votre appareil lors de la visite d'un site. Ce site ne dépose aucun cookie tant que vous n'avez pas donné votre accord : ni cookie de réseau social, ni cookie de mesure d'audience. La mesure d'audience (Umami) fonctionne sans cookie et vous pouvez la refuser. Si vous acceptez la publicité, Google (AdSense) dépose des cookies publicitaires sur votre appareil et utilise vos données (par exemple votre adresse IP et les pages consultées) pour choisir les annonces affichées ; sans votre accord, aucun script publicitaire n'est chargé. Les polices de caractères sont hébergées sur le site : aucune donnée n'est transmise à un service tiers pour les afficher.</p>
        <p>Votre consentement est demandé avant tout dépôt de cookie publicitaire, avec un refus aussi simple que l'acceptation. Votre choix est conservé sur votre appareil ; vous pouvez le modifier à tout moment depuis la page Cookies et traceurs. Vous pouvez aussi configurer votre navigateur pour refuser ou supprimer les cookies. Le détail figure sur la page <a class="text-link" href="../cookies/">Cookies et traceurs</a> ; voir aussi les conseils de la <a class="text-link" href="https://www.cnil.fr/fr/cookies-et-traceurs-comment-les-maitriser" rel="noopener">CNIL</a>.</p>
        <p>Dernière mise à jour : novembre 2026. Cette politique peut évoluer ; la version en ligne fait foi.</p>''',
  "Politique de confidentialité de LOTIER Immobilier : données traitées, finalités, durées de conservation, droits RGPD, cookies et réclamation.", note="")

# ---------- Honoraires ----------
def hon_table(head, rows, num=False, extra=""):
    """Tableau d'honoraires. num : colonnes de valeurs centrées. Une cellule (texte, n) s'étend sur n colonnes."""
    nc = ' class="num"' if num else ""
    th = "".join(f'<th scope="col"{nc if i else ""}>{e(h)}</th>' for i, h in enumerate(head))
    def cell(i, c):
        txt, span = c if isinstance(c, tuple) else (c, 1)
        attrs = (f' colspan="{span}"' if span > 1 else "") + (nc if i else "")
        return f"<td{attrs}>{txt}</td>"
    body = "".join("<tr>" + "".join(cell(i, c) for i, c in enumerate(r)) + "</tr>" for r in rows)
    return f'<div class="table-wrap"><table class="legal-table hon-table {extra}"><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div>'

hon_vente = hon_table(["Prix de vente", "Honoraires (TTC)"], num=True, rows=[
    ("De 0 à 10 000 €", "3 000 €"), ("De 10 001 à 70 000 €", "10 % (minimum 3 000 €)"), ("De 70 001 à 100 000 €", "8 %"),
    ("De 100 001 à 150 000 €", "7 %"), ("De 150 001 à 200 000 €", "6 %"), ("À partir de 200 001 €", "5 %")])
hon_loc = hon_table(["Prestation (€ TTC par m²)", "Autre zone", "Zone tendue", "Zone très tendue"], num=True, extra="hon-zones", rows=[
    ("Mise en location : visite, constitution du dossier, édition du bail", "8,07 €", "10,09 €", "12,10 €"),
    ("État des lieux d'entrée et de sortie", ("3,03 € quelle que soit la zone", 3))])
hon_gest = hon_table(["Formule", "Tarif"], [
    ("Gestion complète : gestion administrative, quotidienne et financière, révision du loyer, contentieux et suivi des travaux", "7 % HT du loyer charges comprises, soit 8,40 % TTC (TVA 20 %)"),
    ("Gestion locative : gestion administrative, quotidienne et financière, révision du loyer", "39,99 € TTC par mois")])
hon_gli = hon_table(["Assurance loyers impayés", "Tarif"], [("Assurances Chevalier", "4 % du loyer charges comprises"), ("Mila / Zelok", "3,5 % TTC du loyer charges comprises")])
hon_syn = hon_table(["Taille de la copropriété", "Honoraires annuels (TTC)"], num=True, rows=[
    ("De 1 à 10 lots", "2 000 €"), ("De 11 à 50 lots", "160 € par lot"), ("De 51 à 100 lots", "150 € par lot"),
    ("De 101 à 200 lots", "144 € par lot"), ("Plus de 200 lots", "Sur devis")])
HON_FAQ = [
    ("Qui paie les honoraires de vente ?", "Ils sont à la charge du vendeur, toutes taxes comprises, et inclus dans le prix affiché du bien."),
    ("Les honoraires de vente sont-ils dégressifs ?", "Oui. Le barème est de 10 % (minimum 3 000 €) jusqu'à 70 000 €, 8 % de 70 001 à 100 000 €, 7 % de 100 001 à 150 000 €, 6 % de 150 001 à 200 000 € et 5 % à partir de 200 001 €. Pour un bien à 10 000 € ou moins, les honoraires sont de 3 000 €."),
    ("Combien coûte la mise en location d'un logement ?", "Les honoraires de mise en location sont exprimés par mètre carré de surface habitable : 8,07 € TTC hors zone tendue, 10,09 € TTC en zone tendue et 12,10 € TTC en zone très tendue. L'état des lieux d'entrée et de sortie coûte 3,03 € TTC par mètre carré, quelle que soit la zone. Le locataire et le propriétaire paient chacun ce montant. Ces montants valent pour les baux signés à partir du 1er janvier 2026."),
    ("Combien coûte la gestion locative ?", "Deux formules : la gestion complète à 7 % HT (soit 8,40 % TTC) du loyer charges comprises, qui comprend le contentieux et le suivi des travaux, ou la gestion locative à 39,99 € TTC par mois, pour la gestion administrative, quotidienne et financière et la révision du loyer."),
    ("L'assurance loyers impayés est-elle obligatoire ?", "Non, elle est facultative : 4 % du loyer charges comprises avec les Assurances Chevalier, ou 3,5 % TTC du loyer charges comprises avec Mila / Zelok."),
    ("Comment sont calculés les honoraires de syndic ?", "Ils sont annuels, toutes taxes comprises : 2 000 € pour une copropriété de 1 à 10 lots, puis 160 € par lot de 11 à 50 lots, 150 € par lot de 51 à 100 lots et 144 € par lot de 101 à 200 lots ; au-delà de 200 lots, sur devis. Le tarif de la tranche vaut pour tous les lots : une copropriété de 20 lots paie 3 200 € par an. Ils sont répartis entre les copropriétaires selon leurs millièmes."),
]
hon_faq = '<h2 id="questions">Questions fréquentes</h2><div class="faq faq-simple">' + "".join(f'<details><summary><h3>{e(q)}</h3></summary><div class="answer"><p>{e(a)}</p></div></details>' for q, a in HON_FAQ) + '</div>'
hon_ld = {"@context": "https://schema.org", "@type": "FAQPage", "@id": SITE + "/nos-honoraires/#faq", "inLanguage": "fr-FR",
          "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in HON_FAQ]}
# ---- Simulateur d'honoraires : mêmes montants que les tableaux ci-dessus (à tenir à jour ensemble) ----
HON_BAREME = {
    "vente": [{"max": 10000, "fixe": 3000}, {"max": 70000, "taux": 0.10, "min": 3000}, {"max": 100000, "taux": 0.08},
              {"max": 150000, "taux": 0.07}, {"max": 200000, "taux": 0.06}, {"max": None, "taux": 0.05}],
    "location": {"autre": 8.07, "tendue": 10.09, "tres": 12.10, "edl": 3.03},
    "gestion": {"complete_ht": 0.07, "tva": 0.20, "simple": 39.99, "gli": {"Assurances Chevalier": 0.04, "Mila / Zelok": 0.035}},
    "syndic": [{"max": 10, "forfait": 2000}, {"max": 50, "lot": 160}, {"max": 100, "lot": 150}, {"max": 200, "lot": 144}, {"max": None, "devis": True}],
}
_data = json.dumps(HON_BAREME, ensure_ascii=False).replace("</", "<\\/")
hon_sim = f'''<form class="glass hon-sim" data-hon-sim hidden onsubmit="return false" aria-label="Simulateur d'honoraires">
          <script type="application/json" data-hon-data>{_data}</script>
          <h2 class="hs-t" id="calcul-honoraires">Calculez vos honoraires</h2>
          <div class="chip-links" role="group" aria-label="Type d'honoraires">
            <button type="button" class="chip-link is-on" data-hs-tab="vente" aria-pressed="true">Vente</button>
            <button type="button" class="chip-link" data-hs-tab="location" aria-pressed="false">Mise en location</button>
            <button type="button" class="chip-link" data-hs-tab="gestion" aria-pressed="false">Gestion locative</button>
            <button type="button" class="chip-link" data-hs-tab="syndic" aria-pressed="false">Syndic</button>
          </div>
          <div class="hs-panel" data-hs-panel="vente">
            <div class="sim-champs hs-champs"><label>Prix de vente (€)<input type="text" inputmode="numeric" autocomplete="off" data-hs-prix value="250 000"></label></div>
            <div class="sim-res" data-hs-out="vente" aria-live="polite"></div>
          </div>
          <div class="hs-panel" data-hs-panel="location" hidden>
            <div class="sim-champs hs-champs"><label>Surface habitable (m²)<input type="text" inputmode="decimal" autocomplete="off" data-hs-surf value="50"></label>
              <label>Zone du logement<select data-hs-zone><option value="autre">Autre zone</option><option value="tendue">Zone tendue</option><option value="tres">Zone très tendue</option></select></label></div>
            <div class="sim-res" data-hs-out="location" aria-live="polite"></div>
          </div>
          <div class="hs-panel" data-hs-panel="gestion" hidden>
            <div class="sim-champs hs-champs"><label>Loyer mensuel, charges comprises (€)<input type="text" inputmode="numeric" autocomplete="off" data-hs-loyer value="700"></label></div>
            <div class="sim-res" data-hs-out="gestion" aria-live="polite"></div>
          </div>
          <div class="hs-panel" data-hs-panel="syndic" hidden>
            <div class="sim-champs hs-champs"><label>Nombre de lots principaux<input type="text" inputmode="numeric" autocomplete="off" data-hs-lots value="20"></label></div>
            <div class="sim-res" data-hs-out="syndic" aria-live="polite"></div>
          </div>
          <p class="muted small hs-note">Calcul indicatif, établi à partir du barème ci-dessous : il ne remplace pas le mandat ou le contrat, qui fait foi. Pour la vente, le taux de la tranche s'applique au prix de vente.</p>
        </form>'''

legal_page("nos-honoraires", "Nos honoraires", "Le barème des honoraires de l'agence, tel qu'il est affiché en agence.", "Nos honoraires", f'''
        <p>Ni forfait au rabais, ni tarifs excessifs qui compliquent parfois l'obtention d'un prêt : nous avons établi un barème lisible, applicable à tous.</p>
        {hon_sim}
        <h2 id="vente">Vente</h2>
        <p>Honoraires de négociation, toutes taxes comprises, à la charge du vendeur et inclus dans le prix affiché.</p>
        {hon_vente}
        {liens_metiers("../", ["estimation"], list(PRO_VILLES))}
        <h2 id="location">Location</h2>
        <p>Honoraires de mise en location et d'état des lieux, selon la zone où se situe le logement. Les montants, en euros TTC, sont exprimés par mètre carré de surface habitable et valables pour les baux signés à partir du 1er janvier 2026. Le locataire et le propriétaire paient chacun ce montant.</p>
        {hon_loc}
        <h2 id="gestion">Gestion locative</h2>
        {hon_gest}
        <h3>Assurance loyers impayés (facultative)</h3>
        {hon_gli}
        {liens_metiers("../", ["gestion"], list(PRO_VILLES))}
        <h2 id="syndic">Syndic de copropriété</h2>
        <p>Honoraires annuels, toutes taxes comprises (TVA à 20 %). Le tarif de la tranche vaut pour tous les lots de la copropriété : 20 lots, soit 3 200 € par an.</p>
        {hon_syn}
        {liens_metiers("../", ["syndic"], list(PRO_VILLES))}
        <p>Ces honoraires sont répartis entre les copropriétaires selon leurs millièmes. Ils s'appliquent par lot principal (un appartement, par exemple) et non aux lots accessoires (garage, parking, cave…), sauf si ces lots sont indépendants, par exemple lorsque leur propriétaire ne possède pas d'appartement.</p>
        <p>Pour toute précision sur ce barème : <a href="mailto:contact@lotier-immobilier.com">contact@lotier-immobilier.com</a> ou {PHONE_DISPLAY}.</p>
        {hon_faq}''',
  "Barème des honoraires de LOTIER Immobilier : vente, location, gestion locative, assurance loyers impayés et syndic.", note="",
  robots="index, follow, max-image-preview:large, max-snippet:-1", extra_ld=[hon_ld])

# ---------- Cookies et traceurs ----------
legal_page("cookies", "Cookies et traceurs", "Ce que ce site enregistre sur votre appareil, les services qu'il appelle, et comment gérer vos choix.", "Cookies et traceurs", f'''
        <h2>En bref</h2>
        <p>Ce site ne dépose lui-même <b>aucun cookie sans votre accord</b>. Seule la carte Google Maps de la page Contact, fournie par un tiers, peut en déposer quand elle s'affiche. Le site enregistre seulement quelques réglages dans votre navigateur et mesure sa fréquentation sans cookie. <b>Avec votre accord seulement</b>, il affiche de la publicité de Google (AdSense) : Google dépose alors ses propres cookies et utilise vos données pour choisir les annonces. Sans votre accord, aucun script publicitaire n'est chargé. Nous ne revendons aucune donnée.</p>
        <h2>Ce que le site enregistre dans votre navigateur</h2>
        <p>Ces informations restent sur votre appareil (stockage local du navigateur). Elles ne sont pas envoyées à LOTIER Immobilier.</p>
        <div class="table-wrap"><table class="legal-table">
          <thead><tr><th scope="col">Nom</th><th scope="col">À quoi il sert</th><th scope="col">Durée</th></tr></thead>
          <tbody>
            <tr><td><code>lotier-cookies-v1</code></td><td>Retient votre choix dans le bandeau cookies (mesure d'audience et publicité, acceptées ou refusées) et sa date.</td><td>Jusqu'à ce que vous le modifiiez ou l'effaciez</td></tr>
            <tr><td><code>umami.disabled</code></td><td>Présent seulement si vous avez refusé la mesure d'audience : il la désactive.</td><td>Jusqu'à ce que vous changiez d'avis</td></tr>
            <tr><td><code>lotier-news-seen</code></td><td>Retient les nouveautés déjà consultées (cloche « Nouveautés »).</td><td>Jusqu'à effacement</td></tr>
            <tr><td><code>lotier-intro</code></td><td>Évite de rejouer l'animation d'ouverture de la page d'accueil pendant la même visite.</td><td>Jusqu'à la fermeture de l'onglet</td></tr>
          </tbody>
        </table></div>
        <h2>Mesure d'audience</h2>
        <p>Nous mesurons la fréquentation du site (pages consultées, provenance, type d'appareil, pays) avec <b>Umami</b>, un service de statistiques qui fonctionne sans cookie et ne suit pas les visiteurs d'un site à l'autre. Ces statistiques sont anonymes et servent uniquement à améliorer le site ; elles ne sont pas utilisées à des fins publicitaires. Elles sont hébergées dans l'Union européenne.</p>
        <p>Cette mesure compte aussi, de façon anonyme, quelques actions : un clic sur un numéro de téléphone, l'ouverture et l'envoi du formulaire de contact, l'utilisation du comparateur de gestion locative. Seuls le service concerné (gestion, estimation, syndic ou autre) et la ville sont enregistrés ; ni votre nom, ni votre adresse e-mail, ni votre numéro de téléphone, ni le contenu de votre message ne sont transmis à Umami.</p>
        <p>La mesure est active par défaut. Vous pouvez la refuser à tout moment : cliquez sur « Refuser » dans le bandeau, ou sur le bouton « Modifier mon choix » ci-dessous. Le script de mesure n'est alors plus chargé.</p>
        <h2>Publicité (Google AdSense)</h2>
        <p>La publicité est <b>refusée par défaut</b>. Si vous l'acceptez dans le bandeau (« Tout accepter », ou la case « Publicité » après « Je choisis »), le site charge le service de publicité de Google. Google peut alors déposer des cookies sur votre appareil et utiliser vos données de navigation (adresse IP, pages consultées, identifiants publicitaires) pour choisir et mesurer les annonces ; ces données peuvent être traitées hors de l'Union européenne par Google. Tant que vous n'avez pas accepté, aucun script ni cookie de Google n'est chargé par ce site.</p>
        <p>Vous pouvez changer d'avis à tout moment avec le bouton « Modifier mon choix » ci-dessous. Après un refus, les cookies déjà déposés par Google peuvent être supprimés depuis les réglages de votre navigateur. Pour en savoir plus sur l'usage de vos données par Google : <a class="text-link" href="https://policies.google.com/technologies/ads?hl=fr" rel="noopener">policies.google.com/technologies/ads</a>.</p>
        <h2>Services appelés par le site</h2>
        <ul>
          <li><b>Auguste, l'assistant en ligne, et les formulaires</b> (contact, rappel, estimation) : ils sont fournis par Collab, le logiciel de gestion de LOTIER Immobilier. Ce que vous écrivez y est transmis pour vous répondre ; rien n'est envoyé tant que vous n'utilisez pas l'assistant ou un formulaire, à l'exception de l'image de l'assistant, chargée à l'ouverture de la page.</li>
          <li><b>Avis Google</b> : les avis sont affichés par le service Trustindex. Il n'est chargé que si vous cliquez sur le bouton d'affichage des avis sur la page d'accueil ; il peut alors déposer ses propres traceurs.</li>
          <li><b>Carte du quartier</b> (page Contact) : elle est fournie par Google Maps. Elle se charge lorsque vous arrivez à la rubrique « Autour de l'agence » de cette page ; Google reçoit alors votre adresse IP et peut déposer ses propres traceurs.</li>
          <li><b>Liens externes</b> (Google Maps pour un itinéraire, fiche Google, réseaux sociaux) : ce sont de simples liens. Aucune donnée n'est transmise tant que vous ne cliquez pas.</li>
        </ul>
        <p>Les polices de caractères, les images et les animations sont hébergées sur le site : leur affichage ne fait appel à aucun service tiers.</p>
        <h2>Gérer vos choix</h2>
        <p>Votre choix est mémorisé sur votre appareil. <button type="button" class="btn btn-ghost" data-cookie-open>Modifier mon choix</button></p>
        <p>Vous pouvez aussi supprimer à tout moment les données enregistrées par ce site depuis les réglages de votre navigateur (rubrique « Confidentialité » ou « Cookies et données de sites »).</p>
        <h2>En savoir plus</h2>
        <p>Le traitement de vos données personnelles est décrit dans notre <a class="text-link" href="../lotier-rgpd/">politique de confidentialité</a>. Pour toute question : <a href="mailto:contact@lotier-immobilier.com">contact@lotier-immobilier.com</a>.</p>
        <p>Dernière mise à jour : décembre 2026.</p>''',
  "Cookies et traceurs sur lotier.immo : mesure d'audience sans cookie, publicité seulement avec votre accord, réglages enregistrés dans le navigateur et gestion de vos choix.", note="")

# ---------- Déclaration d'accessibilité ----------
legal_page("accessibilite", "Déclaration d'accessibilité", "Notre engagement pour un site utilisable par tous.", "Accessibilité", f'''
        <h2>Notre engagement</h2>
        <p>LOTIER Immobilier veut un site utilisable par le plus grand nombre, quels que soient l'appareil, la façon de naviguer ou le handicap. Cette déclaration concerne le site <b>lotier.immo</b>.</p>
        <h2>État de conformité</h2>
        <p>Le site n'a pas encore fait l'objet d'un audit de conformité au référentiel général d'amélioration de l'accessibilité (RGAA). Aucun niveau de conformité n'est donc déclaré à ce jour.</p>
        <p>En attendant cet audit, les pages sont contrôlées à chaque évolution avec un outil de tests automatisés. Ces contrôles ne détectent qu'une partie des défauts possibles et ne remplacent pas un audit.</p>
        <h2>Ce qui est prévu pour faciliter la navigation</h2>
        <ul>
          <li>Navigation possible au clavier, avec un lien « Aller au contenu » en début de page et un repère visible sur l'élément actif ;</li>
          <li>Titres et rubriques structurés, pour les lecteurs d'écran ;</li>
          <li>Textes alternatifs sur les images qui portent une information ;</li>
          <li>Contrastes de couleurs renforcés entre le texte et le fond ;</li>
          <li>Respect du réglage « réduire les animations » de votre appareil : l'animation d'ouverture de l'accueil et les effets de mouvement sont alors désactivés ;</li>
          <li>Mise en page qui s'adapte à la taille de l'écran et au grossissement du texte ;</li>
          <li>Page « Nos agents » : la liste des agents est aussi proposée sous forme de liste simple, sous les portraits animés.</li>
        </ul>
        <h2>Contenus qui peuvent poser difficulté</h2>
        <ul>
          <li>Les avis Google, affichés par un service extérieur (Trustindex), dont nous ne maîtrisons pas l'accessibilité ;</li>
          <li>L'estimation en ligne et l'espace client MyLotier, fournis par notre logiciel de gestion, qui n'ont pas été évalués ;</li>
          <li>Les photos des annonces, dont le texte alternatif reprend le titre de l'annonce sans décrire chaque image ;</li>
          <li>Les descriptions des annonces, saisies par nos agents, dont la rédaction peut varier.</li>
        </ul>
        <h2>Signaler un défaut d'accessibilité</h2>
        <p>Si vous ne parvenez pas à accéder à un contenu ou à un service, écrivez-nous à <a href="mailto:contact@lotier-immobilier.com">contact@lotier-immobilier.com</a> ou appelez le <a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a>. Nous vous fournirons l'information sous une autre forme et corrigerons le défaut signalé.</p>
        <h2>Échanger par écrit</h2>
        <p>Le téléphone n'est jamais obligatoire. Toute demande peut se faire par écrit, par e-mail à <a href="mailto:contact@lotier-immobilier.com">contact@lotier-immobilier.com</a> ou depuis la <a href="../contact/">page de contact</a>, et nous vous répondons par écrit si vous le souhaitez. Cela convient notamment aux personnes sourdes ou malentendantes.</p>
        <h2>Voies de recours</h2>
        <p>Si vous avez signalé un défaut d'accessibilité qui vous empêche d'accéder à un contenu ou à un service et que vous n'avez pas obtenu de réponse satisfaisante, vous pouvez :</p>
        <ul>
          <li>écrire un message au <a class="text-link" href="https://formulaire.defenseurdesdroits.fr/" rel="noopener">Défenseur des droits</a> ;</li>
          <li>contacter le <a class="text-link" href="https://www.defenseurdesdroits.fr/saisir/delegues" rel="noopener">délégué du Défenseur des droits dans votre région</a> ;</li>
          <li>envoyer un courrier par la poste (gratuit, sans timbre) : Défenseur des droits, Libre réponse 71120, 75342 Paris CEDEX 07.</li>
        </ul>
        <p>Déclaration établie en novembre 2026.</p>''',
  "Déclaration d'accessibilité du site lotier.immo de LOTIER Immobilier : état de conformité, contenus qui peuvent poser difficulté et moyens de nous contacter.", note="")

# ---------- Plan du site (HTML) ----------
def plan_page():
    cats = []
    for a in ARTICLES_BY_DATE:
        if a["cat"] not in cats: cats.append(a["cat"])
    def li(href, label): return f'<li><a href="{href}">{e(label)}</a></li>'
    villes = "".join(li(f"{c['slug']}.html", f"Agence immobilière à {c['name']}") for c in CITIES)
    pro = ""
    for _k, _syn in PRO_VILLES.items():
        _n = CITY_BY_KEY[_k]["name"]
        pro += li(f"gestion-locative/{_k}/", f"Gestion locative à {_n}") + li(f"estimation-immobiliere/{_k}/", f"Estimation immobilière à {_n}") + (li(f"syndic/{_k}/", f"Syndic de copropriété à {_n}") if _syn else "")
    if annonces_pro(): pro += li(f"nos-annonces/{PAGE_PRO}/", "Locaux commerciaux, bureaux et fonds de commerce")
    listes = "".join(f"<li>{x}</li>" for x in liens_annonces("", cls=""))      # pages d'annonces par type de bien et par ville
    try: prix = "".join(li(f"prix-immobilier/{c['slug']}/", f"Prix de l'immobilier {a_ville(c['nom'])}") for c in sorted(json.load(open(f"{ROOT}/data/prix-communes.json", encoding="utf-8"))["communes"], key=lambda c: c["nom"]))
    except (OSError, ValueError, KeyError): prix = ""
    guides = "".join(li(f"guides/{g['slug']}/", g["titre"]) for g in GUIDES)
    try: agents = "".join(li(f"nos-agents/{a['slug']}/", f"{a['prenom']} {a['nom']}") for a in json.load(open(f"{ROOT}/data/agents.json", encoding="utf-8"))["agents"])
    except (OSError, ValueError, KeyError): agents = ""
    trad = "".join(li(h, t) for h, t in (("en/", "Home"), ("en/listings/", "Listings"), ("en/sale/", "Sale"), ("en/rental/", "Rental"), ("en/condo-management/", "Condo management"), ("en/fees/", "Fees"), ("en/contact/", "Contact")) if os.path.exists(f"{ROOT}/{h}index.html"))
    trad_es = "".join(li(h, t) for h, t in (("es/", "Inicio"), ("es/anuncios/", "Anuncios"), ("es/venta/", "Venta"), ("es/alquiler/", "Alquiler"), ("es/administracion-de-fincas/", "Comunidades de propietarios"), ("es/honorarios/", "Honorarios"), ("es/contacto/", "Contacto")) if os.path.exists(f"{ROOT}/{h}index.html"))
    blog = ""
    for cat in cats:
        items = "".join(li(f"blog/{a['slug']}.html", a["title"]) for a in ARTICLES_BY_DATE if a["cat"] == cat)
        blog += f'<div><h3>{e(cat)}</h3><ul>{items}</ul></div>'
    body = hero("Plan du site", "Toutes les pages du site de LOTIER Immobilier, par thème.", "Plan du site") + f'''

    <section class="section container" aria-label="Plan du site">
      <div class="plan-grid" data-stagger>
        <div class="glass plan-box"><h2>Accueil</h2><ul>
          {li("index.html", "Page d'accueil")}
          {li("index.html#metiers", "Vente, location, syndic")}
          {li("index.html#conseils", "Conseils immo (questions fréquentes)")}
          {li("a-propos/", "À propos")}
          {li("contact/", "Contact")}
          {li("notre-service/", "Notre service")}
          {li("vente/", "Vendre avec LOTIER")}
          {li("location/", "Location et gestion locative")}
          {li("syndic/", "Syndic de copropriété")}
          {li("nos-agents/", "Nos agents par secteur")}{(chr(10) + "          " + li("equipe/", "L’équipe de l’agence")) if EQUIPE else ""}
          {li("index.html#estimer", "Estimer mon bien")}
          {li("index.html#contact", "Contact et agences")}
          {li("mylotier/", "MyLotier, espace client")}
          {li("rejoindre/", "Devenir agent immobilier indépendant")}
          {li("rejoindre/comparatif/", "Comparatif : réseaux, agence classique, LOTIER")}
        </ul></div>
        <div class="glass plan-box"><h2>Annonces par type et par ville</h2><ul>{li("nos-annonces/", "Toutes nos annonces")}{listes}</ul></div>
        <div class="glass plan-box"><h2>Nos villes</h2><ul>{villes}</ul></div>
        <div class="glass plan-box"><h2>Propriétaires : pages locales</h2><ul>{pro}</ul></div>
        <div class="glass plan-box"><h2>Prix de l'immobilier</h2><ul>{li("prix-immobilier/", "Prix de l'immobilier par commune")}{prix}</ul></div>
        <div class="glass plan-box"><h2>Guides et outils</h2><ul>{li("boite-a-outils/", "Boîte à outils : calculs de loyer, de budget et de frais")}{li("simulateur-pret-immobilier/", "Simulateur de prêt immobilier")}{li("guides/", "Tous les guides pratiques")}{guides}</ul></div>
        <div class="glass plan-box"><h2>Nos agents</h2><ul>{li("nos-agents/", "Tous nos agents, par secteur")}{agents}</ul></div>
        <div class="glass plan-box" lang="en"><h2>English</h2><ul>{trad}</ul></div>
        <div class="glass plan-box" lang="es"><h2>Español</h2><ul>{trad_es}</ul></div>
        <div class="glass plan-box"><h2>Informations</h2><ul>
          {li("nos-honoraires/", "Nos honoraires")}{(chr(10) + "          " + li("sites-partenaires/", "Sites partenaires")) if os.path.exists(f"{ROOT}/data/partenaires.json") else ""}
          {li("cookies/", "Cookies et traceurs")}
          {li("accessibilite/", "Déclaration d'accessibilité")}
          {li("mentions-legales/", "Mentions légales")}
          {li("lotier-rgpd/", "Données personnelles (RGPD)")}
        </ul></div>
        <div class="glass plan-box"><h2>Pour les robots</h2><ul>
          {li("sitemap.xml", "sitemap.xml (plan du site pour les moteurs de recherche)")}
          {li("robots.txt", "robots.txt")}
          {li("llms.txt", "llms.txt (résumé pour les assistants IA)")}
        </ul></div>
      </div>
    </section>

    <section class="section container" aria-labelledby="t-blog-plan">
      <div class="section-head" data-r><div class="stack-3"><span class="label">Blog</span><h2 class="title" id="t-blog-plan">Les {len(ARTICLES)} articles par thème</h2></div><a class="text-link" href="blog/">Voir l'index du blog</a></div>
      <div class="plan-grid plan-blog" data-stagger>{blog}</div>
    </section>'''
    ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "@id": SITE + "/plan-du-site.html", "name": "Plan du site LOTIER Immobilier", "url": SITE + "/plan-du-site.html", "inLanguage": "fr-FR", "isPartOf": {"@id": SITE + "/#website"}},
          breadcrumb_ld([("Accueil", SITE + "/"), ("Plan du site", SITE + "/plan-du-site.html")])]
    open(f"{ROOT}/plan-du-site.html", "w", encoding="utf-8").write(
        shell("", "Plan du site | LOTIER Immobilier", "Plan du site de LOTIER Immobilier : pages de villes, articles de blog, informations légales et fichiers pour les moteurs de recherche.", "plan-du-site.html", body, ld, "assets/og-lotier.jpg"))
plan_page()

# ---------- Page 404 ----------
cities_links = "".join(f'<a class="chip-link" href="{c["slug"]}.html">Immobilier à {e(c["name"])}</a>' for c in CITIES)
body404 = f'''    <section class="page-hero">
      <span class="orb o1" aria-hidden="true"></span><span class="orb o2" aria-hidden="true"></span>
      <div class="container">
        <span class="label">Erreur 404</span>
        <h1 class="display page-title">Cette page est introuvable.</h1>
        <p class="lead">Le lien est peut-être ancien ou mal saisi. Si vous cherchiez une annonce, le bien a sans doute été vendu ou loué : voici ceux qui sont disponibles.</p>
        <div class="acts"><a class="btn btn-gold btn-lg mag" href="/nos-annonces/">Voir toutes les annonces {ARROW}</a><a class="btn btn-ghost btn-lg mag" href="tel:{PHONE_TEL}">{PH}{PHONE_DISPLAY}</a></div>
      </div>
    </section>
    <section class="section container" aria-label="Pages utiles">
      <div class="glass near">
        <div><span class="label">Nos annonces</span><div class="chip-links">{"".join(liens_annonces("/"))}</div></div>
        <div><span class="label">Nos villes</span><div class="chip-links">{cities_links}</div></div>
        <div><span class="label">À lire</span><div class="chip-links"><a class="chip-link" href="/">Accueil</a><a class="chip-link" href="/blog/">Le blog</a><a class="chip-link" href="/plan-du-site.html">Plan du site</a><a class="chip-link" href="/index.html#estimer">Estimer mon bien</a></div></div>
      </div>
    </section>'''
# La page 404 est servie depuis n'importe quelle adresse : tous les liens sont absolus (depuis la racine).
html404 = shell("/", "Page introuvable | LOTIER Immobilier", "Cette page est introuvable. Retrouvez nos pages de villes, notre blog et notre plan du site.", "404.html", body404, [], "assets/og-lotier.jpg", robots="noindex, nofollow")
html404 = html404.replace('href="/index.html#estimer"', 'href="/index.html#estimer"')
open(f"{ROOT}/404.html", "w", encoding="utf-8").write(html404)

# ---------- Fichiers techniques ----------
open(f"{ROOT}/.htaccess", "w", encoding="utf-8").write('''# LOTIER Immobilier : configuration Apache (hébergement Hostinger).
# Chaque bloc est protégé : s'il n'est pas disponible sur l'offre d'hébergement, il est ignoré.

ErrorDocument 404 /404.html
Options -Indexes
DirectoryIndex index.html index.php

<IfModule mod_rewrite.c>
  RewriteEngine On
  # Toujours en HTTPS
  RewriteCond %{HTTPS} !=on
  RewriteCond %{HTTP:X-Forwarded-Proto} !https
  RewriteRule ^ https://%{HTTP_HOST}%{REQUEST_URI} [L,R=301]
  # Ancien site de recrutement : le sous-domaine renvoie vers la page /rejoindre/ (si le sous-domaine pointe vers ce dossier)
  RewriteCond %{HTTP_HOST} ^rejoindre\\.lotier-immobilier\\.com$ [NC]
  RewriteRule ^ https://lotier.immo/rejoindre/ [L,R=301]
  # Adresse sans « www » (à adapter si le domaine canonique est avec www)
  RewriteCond %{HTTP_HOST} ^www\\.(.+)$ [NC]
  RewriteRule ^ https://%1%{REQUEST_URI} [L,R=301]
  # /index.html -> /
  RewriteCond %{THE_REQUEST} \\s/index\\.html[\\s?] [NC]
  RewriteRule ^index\\.html$ / [L,R=301]
  # /dossier/index.html -> /dossier/ (une seule adresse par page)
  RewriteCond %{THE_REQUEST} \\s/(.+/)index\\.html[\\s?] [NC]
  RewriteRule ^ /%1 [L,R=301]

  # Dossiers et fichiers de travail du dépôt : jamais servis au public (le site est déployé depuis GitHub)
  RewriteRule ^(v2|audit-lotier|mise-en-ligne|scripts|\\.claude|\\.git|node_modules)(/|$) - [R=404,L]
  RewriteRule ^(README\\.md|CLAUDE\\.md|\\.gitignore)$ - [R=404,L]

  # Négociation de contenu : un agent qui demande « Accept: text/markdown » reçoit la version Markdown de la page
  RewriteCond %{HTTP:Accept} text/markdown [NC]
  RewriteCond %{REQUEST_URI} ^(.*/)$
  RewriteCond %{DOCUMENT_ROOT}%1index.md -f
  RewriteRule ^(.*/)?$ $1index.md [L,T=text/markdown]
  RewriteCond %{HTTP:Accept} text/markdown [NC]
  RewriteCond %{REQUEST_URI} ^(.+)\\.html$
  RewriteCond %{DOCUMENT_ROOT}%1.md -f
  RewriteRule ^(.+)\\.html$ $1.md [L,T=text/markdown]

  # Anciennes adresses du site WordPress : redirections permanentes vers les nouvelles pages
  # (liste établie à partir du plan du site de l'ancien site ; à tester après la mise en ligne)
  RewriteRule ^gestion-2/?$ /nos-honoraires/ [NE,L,R=301]
  RewriteRule ^(gestion|gestion-locative|gestion-locative-lotier)/?$ /location/ [NE,L,R=301]
  # Avignon : ville qui n'est plus desservie (décembre 2026)
  RewriteRule ^agence-immobiliere-avignon\\.html$ / [NE,L,R=301]
  RewriteRule ^gestion-locative/avignon/?$ /location/ [NE,L,R=301]
  RewriteRule ^estimation-immobiliere/avignon/?$ /vente/ [NE,L,R=301]
  RewriteRule ^prix-immobilier/avignon/?$ /prix-immobilier/ [NE,L,R=301]
  RewriteRule ^estimation-immobiliere/?$ /vente/ [NE,L,R=301]
  # Dossiers sans page d'accueil (erreur 403 sinon) : liste des annonces dans la langue
  RewriteRule ^annonces/?$ /nos-annonces/ [NE,L,R=301]
  RewriteRule ^en/annonces/?$ /en/listings/ [NE,L,R=301]
  RewriteRule ^es/annonces/?$ /es/anuncios/ [NE,L,R=301]
  RewriteRule ^syndic-de-copropriete/?$ /syndic/ [NE,L,R=301]
  RewriteRule ^mentions-legales-2/?$ /mentions-legales/ [NE,L,R=301]
  RewriteRule ^faq/?$ /#conseils [NE,L,R=301]
  RewriteRule ^avis/?$ /#avis [NE,L,R=301]
  RewriteRule ^nos-biens/?$ /nos-annonces/ [NE,L,R=301]
  RewriteRule ^(mandataire|transaction-mandataire|faq-mandataire|gestion-mandataire)/?$ /rejoindre/ [NE,L,R=301]
  RewriteRule ^(jerome-bouba-entrepreneur-immobilier-et-fondateur-de-lotier-immobilier|nicolas-popovitch-parcours-et-experience-dans-limmobilier)/?$ /notre-service/ [NE,L,R=301]
  RewriteRule ^(espace-proprietaire|espace-membre|connections|login|logout|user|members|account|password-reset|lotier-immobilier-accueil/page-de-connexion-ics-lotier)/?$ /mylotier/ [NE,L,R=301]
  RewriteRule ^limportance-dune-gestion-de-copropriete-efficace/?$ /blog/charges-copropriete-appel-de-fonds.html [NE,L,R=301]
  RewriteRule ^vendre-votre-bien-immobilier-pourquoi-lentretien-fait-toute-la-difference/?$ /blog/home-staging-mieux-vendre.html [NE,L,R=301]
  RewriteRule ^(il-achete-letage-entier|2-immeubles-tres-rentable|pourquoi-recevez-vous-cet-email-en-tant-que-locataire|category/blog|category/non-classe)/?$ /blog/ [NE,L,R=301]
  # Anciennes fiches de biens et filtres de recherche : retour vers la section Annonces
  RewriteCond %{DOCUMENT_ROOT}/annonces/$1/index.html -f
  RewriteRule ^(?:propriete|annonce)/([a-z0-9-]+)/?$ /annonces/$1/ [NE,L,R=301]
  # Ancienne page des biens d'une ville : les biens à vendre dans cette ville, si la page existe
  RewriteCond %{DOCUMENT_ROOT}/nos-annonces/vente-$1/index.html -f
  RewriteRule ^iwp_localisation/(?:[a-z0-9-]+/)*([a-z0-9-]+)/?$ /nos-annonces/vente-$1/ [NE,L,R=301]
  # Ancienne fiche retirée dont l'adresse finit par la ville (« …-a-capendu ») : les biens à vendre dans cette ville
  RewriteCond %{DOCUMENT_ROOT}/nos-annonces/vente-$1/index.html -f
  RewriteRule ^(?:propriete|annonce)/(?:[a-z0-9-]+-)?([a-z]+)/?$ /nos-annonces/vente-$1/ [NE,L,R=301]
  RewriteRule ^(propriete|annonce|iwp_[a-z_]+)(/|$) /nos-annonces/ [NE,L,R=301]
  # Page d'annonces par ville ou par type qui n'a plus de bien : la liste générale, provisoirement
  RewriteCond %{REQUEST_FILENAME} !-d
  RewriteRule ^nos-annonces/[a-z0-9-]+/?$ /nos-annonces/ [NE,L,R=302]
  # Anciens comptes auteurs, brouillons : retour vers l'accueil
  RewriteRule ^(author/.*|brouillon-auto(-2)?/?)$ / [L,R=301]
</IfModule>

<IfModule mod_deflate.c>
  AddOutputFilterByType DEFLATE text/html text/css application/javascript application/json application/ld+json text/plain text/xml application/xml image/svg+xml
</IfModule>

<IfModule mod_expires.c>
  ExpiresActive On
  ExpiresByType image/jpeg "access plus 1 year"
  ExpiresByType image/png "access plus 1 year"
  ExpiresByType image/webp "access plus 1 year"
  ExpiresByType image/svg+xml "access plus 1 year"
  ExpiresByType font/woff2 "access plus 1 year"
  ExpiresByType text/css "access plus 1 year"
  ExpiresByType application/javascript "access plus 1 year"
  ExpiresByType application/x-javascript "access plus 1 year"
  ExpiresByType text/javascript "access plus 1 year"
  ExpiresByType text/html "access plus 0 seconds"
</IfModule>

<IfModule mod_headers.c>
  Header always set Strict-Transport-Security "max-age=31536000"
  Header set X-Content-Type-Options "nosniff"
  Header set Referrer-Policy "strict-origin-when-cross-origin"
  Header set X-Frame-Options "SAMEORIGIN"
  Header set Permissions-Policy "camera=(), microphone=(), geolocation=()"
  # Ressources annoncées aux agents (RFC 8288)
  Header always set Link '</llms.txt>; rel="describedby"; type="text/plain", </sitemap.xml>; rel="sitemap"; type="application/xml", </.well-known/mcp/server-card.json>; rel="mcp-server-card"; type="application/json", </.well-known/api-catalog>; rel="api-catalog"; type="application/linkset+json"' "expr=%{REQUEST_URI} == '/' || %{REQUEST_URI} == '/index.html'"
  # Les versions Markdown ne doivent pas concurrencer les pages HTML dans les moteurs
  <FilesMatch "\\.md$">
    Header set X-Robots-Tag "noindex"
    Header set Content-Type "text/markdown; charset=utf-8"
  </FilesMatch>
  Header merge Vary Accept "expr=%{CONTENT_TYPE} =~ m#^text/(html|markdown)#"
  <Files "api-catalog">
    ForceType application/linkset+json
    Header set Access-Control-Allow-Origin "*"
  </Files>
  <FilesMatch "(server-card|ai-catalog|openapi-annonces|catalogue)\\.json$">
    Header set Access-Control-Allow-Origin "*"
  </FilesMatch>
</IfModule>

AddDefaultCharset UTF-8
AddType application/manifest+json .webmanifest
AddType font/woff2 .woff2
AddType text/markdown .md
''')
open(f"{ROOT}/site.webmanifest", "w", encoding="utf-8").write(json.dumps({
    "name": "LOTIER Immobilier", "short_name": "LOTIER", "lang": "fr-FR", "start_url": "/", "display": "browser",
    "background_color": "#eef3f9", "theme_color": "#eef3f9",
    "icons": [{"src": "/assets/favicon.png", "sizes": "192x192", "type": "image/png"}]}, ensure_ascii=False, indent=2) + "\n")
os.makedirs(f"{ROOT}/.well-known", exist_ok=True)
open(f"{ROOT}/.well-known/security.txt", "w", encoding="utf-8").write(f'''Contact: mailto:contact@lotier-immobilier.com
Expires: 2027-11-05T00:00:00.000Z
Preferred-Languages: fr
Canonical: {SITE}/.well-known/security.txt
''')
print("pages techniques générées")

# ---------- Découverte par les agents IA : catalogue d'API (RFC 9727) et compétence « Agent Skills » ----------
# Ne décrit que ce qui existe réellement : le serveur MCP en lecture seule (/mcp/), le fichier des annonces et les versions Markdown.
import hashlib
_wk = f"{ROOT}/.well-known"
os.makedirs(f"{_wk}/agent-skills/lotier-immobilier", exist_ok=True)
_catalogue = {"linkset": [
    {"anchor": f"{SITE}/mcp/",
     "service-desc": [{"href": f"{SITE}/.well-known/mcp/server-card.json", "type": "application/json"}],
     "service-doc": [{"href": f"{SITE}/llms.txt", "type": "text/plain"}]},
    {"anchor": f"{SITE}/annonces/catalogue.json",
     "service-desc": [{"href": f"{SITE}/.well-known/openapi-annonces.json", "type": "application/vnd.oai.openapi+json"}],
     "service-doc": [{"href": f"{SITE}/.well-known/agent-skills/lotier-immobilier/SKILL.md", "type": "text/markdown"}],
     "status": [{"href": f"{SITE}/annonces/catalogue.json", "type": "application/json"}]},
]}
_num = {"type": ["number", "null"]}
_txt = {"type": ["string", "null"]}
_ent = {"type": ["integer", "null"]}
_openapi = {"openapi": "3.1.0",
  "info": {"title": "Annonces LOTIER Immobilier", "version": "2.0.0", "description": "Catalogue public, en lecture seule, des biens à vendre et à louer de LOTIER Immobilier (Aude, Gard, Hérault). Fichier régénéré chaque jour ; aucune authentification. Le filtrage se fait côté client ; le serveur MCP du site (/mcp/) propose une recherche par critères.",
           "contact": {"email": "contact@lotier-immobilier.com", "url": f"{SITE}/contact/"}},
  "servers": [{"url": SITE}],
  "paths": {"/annonces/catalogue.json": {"get": {"operationId": "listerAnnonces", "summary": "Toutes les annonces en ligne, avec leurs faits et leur texte",
      "responses": {"200": {"description": "Date de mise à jour et liste des annonces", "content": {"application/json": {"schema": {"type": "object", "properties": {
          "maj": {"type": "string", "description": "Date de la dernière relecture des annonces (AAAA-MM-JJ)"}, "nombre": {"type": "integer"},
          "annonces": {"type": "array", "items": {"$ref": "#/components/schemas/Annonce"}}}}}}}}}}},
  "components": {"schemas": {"Annonce": {"type": "object", "properties": {
      "id": {"type": "string"}, "url": {"type": "string", "description": "Adresse de la fiche sur lotier.immo : c'est elle qu'il faut citer"},
      "titre": {"type": "string", "description": "Titre factuel : type de bien, pièces, surface, commune"}, "titre_agent": {"type": "string", "description": "Titre saisi par l'agent"},
      "resume": {"type": "string", "description": "Résumé en quelques phrases, construit avec les seuls faits de la fiche"},
      "transaction": {"type": "string", "enum": ["vente", "location"]}, "type_bien": {**_txt, "description": "Appartement, Studio, Maison, Immeuble, Terrain, Local commercial, Bureaux, Fonds de commerce, Parking, Garage"},
      "ville": {"type": "string"}, "code_postal": _txt, "departement": {**_txt, "description": "Code du département (11, 30, 34)"}, "departement_nom": _txt, "secteur": _txt,
      "prix": {**_num, "description": "En euros ; par mois pour une location. null : prix sur demande"}, "prix_unite": {"type": "string"}, "mentions_prix": {"type": "array", "items": {"type": "string"}},
      "surface_m2": _num, "pieces": _ent, "chambres": _ent, "salles_eau": _ent, "terrain": _txt, "etage": _txt, "annee_construction": _txt, "chauffage": _txt, "exposition": _txt,
      "equipements": {"type": "array", "items": {"type": "string"}},
      "occupation": {**_txt, "description": "Renseigné quand le bien est vendu avec un locataire en place"}, "loyer_en_place": {**_num, "description": "Loyer mensuel perçu, en euros, quand le bien est vendu loué"}, "neuf": {"type": ["boolean", "null"], "description": "Logement neuf"},
      "mention_energie": {**_txt, "description": "Mention obligatoire des logements classés F ou G"}, "dpe": {**_txt, "description": "Classe énergie, de A à G"}, "dpe_kwh_m2_an": _num, "ges": {**_txt, "description": "Classe climat, de A à G"},
      "reference": _txt, "agent": _txt, "telephone_agent": _txt, "photo": _txt, "nombre_photos": {"type": "integer"},
      "description": {"type": "string", "description": "Texte de l'annonce, sans balises"}, "caracteristiques": {"type": "object", "additionalProperties": {"type": "string"}},
      "date_publication": {**_txt, "description": "AAAA-MM-JJ ; null si l'annonce est antérieure au suivi des dates"}, "date_mise_a_jour": _txt}}}}}
open(f"{_wk}/openapi-annonces.json", "w", encoding="utf-8").write(json.dumps(_openapi, ensure_ascii=False, indent=2) + "\n")
open(f"{_wk}/api-catalog", "w", encoding="utf-8").write(json.dumps(_catalogue, ensure_ascii=False, indent=2) + "\n")
_skill = f'''---
name: lotier-immobilier
description: Répondre à une question sur LOTIER Immobilier (agence immobilière à Béziers, Montpellier, Nîmes et Carcassonne) : trouver une annonce à vendre ou à louer, connaître les honoraires, identifier l'agent à contacter. À utiliser quand l'utilisateur cherche un bien, un tarif ou un contact de cette agence.
---

# LOTIER Immobilier : annonces, honoraires, contacts

Toutes les ressources ci-dessous sont publiques, en lecture seule et sans authentification.

## Trouver une annonce

- Catalogue complet en JSON : `{SITE}/annonces/catalogue.json` (clé `annonces`). Champs utiles : `titre`, `url` (adresse de la fiche, à citer), `transaction` (`vente` ou `location`), `type_bien`, `ville`, `code_postal`, `departement`, `prix` (euros ; par mois pour une location), `surface_m2`, `pieces`, `chambres`, `equipements`, `dpe`, `occupation` (bien vendu avec un locataire en place), `reference`, `agent`, `telephone_agent`, `resume`, `description`, `date_mise_a_jour`. Le serveur MCP du site (`{SITE}/mcp/`) propose la recherche par critères (`search_listings`) et la lecture d'une annonce (`get_listing`).
- Par type de bien et par ville : `{SITE}/nos-annonces/<type>-a-vendre-<ville>/` (type : maison, appartement, immeuble ou terrain ; la page présente aussi les biens des communes voisines).
- Par ville : `{SITE}/nos-annonces/vente-<ville>/` et `{SITE}/nos-annonces/location-<ville>/`. Toutes ces pages sont listées dans `{SITE}/llms.txt`.
- Les annonces sont reprises chaque jour du logiciel de l'agence : citer le prix et la disponibilité « selon le site, à la date de consultation ».

## Lire une page

- Chaque page existe en Markdown : même adresse avec l'en-tête `Accept: text/markdown`, ou adresse terminée par `index.md` (ou `.md` pour les pages `.html`).
- Sommaire du site : `{SITE}/llms.txt`.
- Serveur MCP (lecture seule) : `{SITE}/mcp/`, outils `search_site`, `list_pages`, `get_page`, `get_agency_info`. Carte : `{SITE}/.well-known/mcp/server-card.json`.

## Honoraires

Barème publié et simulateur : `{SITE}/nos-honoraires/`. Le barème chiffré figure aussi dans `{SITE}/llms.txt`. Ne pas estimer un tarif autrement qu'avec ce barème.

## Contacter

- Agence : {PHONE_DISPLAY}, contact@lotier-immobilier.com, 40 rue Française, 1er étage, 34500 Béziers. Sur rendez-vous : 469 rue Favre de Saint-Castor, 34080 Montpellier, et 3 rue Bosquet, 30230 Rodilhan, près de Nîmes.
- Pour un bien précis : l'agent indiqué sur l'annonce (champs `agent` et `telephone_agent`). Agents par secteur : `{SITE}/nos-agents/`.
- Ne pas envoyer de demande à la place de l'utilisateur : lui donner le contact ou le lien de la page.
'''
open(f"{_wk}/agent-skills/lotier-immobilier/SKILL.md", "w", encoding="utf-8").write(_skill)
_index = {"$schema": "https://schemas.agentskills.io/discovery/0.2.0/schema.json", "skills": [{
    "name": "lotier-immobilier", "type": "skill-md",
    "description": "Répondre à une question sur LOTIER Immobilier : trouver une annonce à vendre ou à louer, connaître les honoraires, identifier l'agent à contacter.",
    "url": "/.well-known/agent-skills/lotier-immobilier/SKILL.md",
    "digest": "sha256:" + hashlib.sha256(_skill.encode("utf-8")).hexdigest()}]}
open(f"{_wk}/agent-skills/index.json", "w", encoding="utf-8").write(json.dumps(_index, ensure_ascii=False, indent=2) + "\n")
# Manifeste ARD (ai-catalog.json, brouillon v0.9) : les mêmes ressources réelles, avec des exemples de questions
_ard = {"specVersion": "1.0", "host": {"displayName": "LOTIER Immobilier", "identifier": "did:web:lotier.immo"}, "entries": [
    {"identifier": "urn:air:lotier.immo:server:site", "displayName": "Serveur MCP du site LOTIER Immobilier (lecture seule)",
     "type": "application/mcp-server-card+json", "url": f"{SITE}/.well-known/mcp/server-card.json",
     "representativeQueries": ["quelles sont les coordonnées de LOTIER Immobilier", "chercher une page du site lotier.immo sur le syndic de copropriété", "lire la page des honoraires de LOTIER Immobilier"]},
    {"identifier": "urn:air:lotier.immo:api:annonces", "displayName": "Annonces immobilières LOTIER (vente et location)",
     "type": "application/vnd.oai.openapi+json", "url": f"{SITE}/.well-known/openapi-annonces.json",
     "representativeQueries": ["appartement à vendre à Béziers", "maison à vendre à Capendu", "biens à vendre à Nîmes avec leur prix", "qui contacter pour visiter une annonce LOTIER"]},
    {"identifier": "urn:air:lotier.immo:skill:lotier-immobilier", "displayName": "Compétence : annonces, honoraires et contacts LOTIER Immobilier",
     "type": "text/markdown", "url": f"{SITE}/.well-known/agent-skills/lotier-immobilier/SKILL.md",
     "representativeQueries": ["combien coûtent les honoraires de vente de LOTIER Immobilier", "trouver l'agent LOTIER du secteur de Carcassonne", "quel est le tarif de gestion locative chez LOTIER"]},
]}
open(f"{_wk}/ai-catalog.json", "w", encoding="utf-8").write(json.dumps(_ard, ensure_ascii=False, indent=2) + "\n")
# Personal Agent Protocol (brouillon 0.1) : déclaration « site web seulement », sans session ni connexion (le site n'en propose pas)
open(f"{_wk}/poppy.json", "w", encoding="utf-8").write(json.dumps(
    {"protocol_version": "0.1", "organization": {"name": "LOTIER Immobilier", "domain": "lotier.immo"}, "web": {}}, ensure_ascii=False, indent=2) + "\n")
print("catalogue d'API, manifeste ARD et compétence d'agent générés")
