# -*- coding: utf-8 -*-
"""Page « Boîte à outils » (/boite-a-outils/) : mensualité de crédit, frais de notaire, capacité d'emprunt, rentabilité locative.
Mêmes formules et mêmes paramètres par défaut (data/financement.json) que le simulateur. Calcul dans le navigateur (js/main.js) : aucune donnée envoyée."""
import os, json
from common import *
from fiche_ui import _fin, _fr, champ, duree_champ, neuf_champ, dep_champ, ligne, col, renta_panel

FOLDER = "boite-a-outils"
TITLE = "Boîte à outils : calculateurs immobiliers gratuits"
SEO_TITLE = "Calculateurs immobiliers gratuits | LOTIER"
DESC = "Calculateurs immobiliers gratuits : mensualité, notaire, capacité d'emprunt, endettement, apport, louer ou acheter, rentabilité, plus-value. Sans inscription."
LEAD = "Mensualité, frais de notaire, capacité d'emprunt, taux d'endettement, budget d'achat, apport, remboursement anticipé, louer ou acheter, rentabilité, plus-value, prix net vendeur et plus encore : quatorze outils pour préparer votre projet. Gratuits, sans inscription, calculés dans votre navigateur."

BAREME_VENTE = [{"max": 10000, "fixe": 3000}, {"max": 70000, "taux": 0.10, "min": 3000}, {"max": 100000, "taux": 0.08}, {"max": 150000, "taux": 0.07}, {"max": 200000, "taux": 0.06}, {"max": None, "taux": 0.05}]   # même barème que build_misc.py (page Nos honoraires)
f = _fin()
try: LC = json.load(open(f"{ROOT}/data/loyers-communes.json", encoding="utf-8"))
except (OSError, ValueError): LC = {"communes": []}
try: PV = json.load(open(f"{ROOT}/data/plus-value.json", encoding="utf-8"))
except (OSError, ValueError): PV = {}
duree = int(f.get("duree_ans", 20)); taux = _fr(f.get("taux_credit", 3.31)); assur = _fr(f.get("taux_assurance", 0.30))
maj = f.get("date_maj", "")

TABS = [("loyer", "Estimer un loyer"), ("mensualite", "Mensualité de crédit"), ("notaire", "Frais de notaire"), ("capacite", "Capacité d'emprunt"), ("endettement", "Taux d'endettement"), ("budget", "Budget d'achat"), ("apport", "Apport nécessaire"), ("anticipe", "Remboursement anticipé"), ("louer", "Louer ou acheter"), ("rentabilite", "Rentabilité locative"), ("amortissement", "Tableau d'amortissement"), ("plusvalue", "Plus-value immobilière"), ("netvendeur", "Prix net vendeur"), ("gli", "Éligibilité GLI")]

FAQ = [
 ("Comment estimer le loyer de mon logement ?",
  "L'outil applique à votre surface le loyer d'annonce au mètre carré, charges comprises, de votre commune pour le type de logement choisi, d'après la carte des loyers de l'ANIL et du ministère du Logement, avec une fourchette à 95 %. C'est une première indication : l'état, l'étage, le quartier et les équipements font varier le loyer réel. Une estimation sur place reste plus précise."),
 ("Comment calcule-t-on la rentabilité locative ?",
  "La rentabilité brute est le loyer annuel divisé par le prix d'achat. La rentabilité nette tient compte des dépenses (charges non récupérables, taxe foncière, assurance, gestion, vacance locative) et se rapporte à l'investissement total : prix, frais de notaire et travaux. Les deux sont calculées avant impôts."),
 ("Quelle rentabilité locative peut-on viser ?",
  "Elle varie beaucoup selon la ville, le type de bien et son état. Plus le prix au mètre carré est élevé, plus la rentabilité brute a tendance à baisser. Comparez toujours rentabilité nette, risque de vacance et potentiel de revalorisation, et pas seulement le chiffre brut."),
 ("Qu'est-ce qu'un tableau d'amortissement ?",
  "C'est l'échéancier de votre crédit : pour chaque période, il détaille la part de capital remboursé, les intérêts payés et le capital restant dû. Avec des mensualités constantes, les intérêts pèsent surtout au début et la part de capital grandit avec le temps."),
 ("Qu'est-ce que la garantie loyers impayés (GLI) ?",
  "C'est une assurance facultative que souscrit le propriétaire pour être indemnisé si le locataire ne paie plus son loyer, selon les conditions du contrat. L'assureur étudie le dossier du locataire avant d'accepter : l'outil d'éligibilité donne une première indication, sans valeur de décision."),
 ("Quels critères pour être éligible à la GLI ?",
  "Les assureurs regardent surtout les revenus du locataire, souvent au moins trois fois le loyer charges comprises, et la stabilité de sa situation professionnelle. Les critères exacts varient d'un assureur à l'autre : seule l'étude du dossier fait foi."),
 ("Comment est calculée la plus-value immobilière ?",
  "C'est la différence entre le prix de vente (moins les frais de vente) et le prix d'achat majoré des frais d'achat et des travaux. Elle est imposée à 19 % pour l'impôt sur le revenu et à 17,2 % pour les prélèvements sociaux, après des abattements qui augmentent avec la durée de détention. Au-delà de 22 ans de détention, l'impôt sur le revenu disparaît ; au-delà de 30 ans, les prélèvements sociaux aussi."),
 ("Qui est exonéré de plus-value immobilière ?",
  "La vente de la résidence principale est exonérée, tout comme une vente dont le prix ne dépasse pas 15 000 €. D'autres exonérations existent sous conditions : première cession d'un autre logement avec remploi dans une résidence principale, âge et ressources du vendeur, notamment. Le calculateur ne les traite pas : demandez conseil à votre notaire."),
 ("Que veut dire cash-flow ?",
  "C'est la différence, chaque mois, entre les loyers encaissés après dépenses et la mensualité du crédit. Positif, le bien se finance seul ; négatif, vous complétez de votre poche. Le calcul est fait avant impôts : votre situation fiscale peut changer le résultat."),
 ("Comment sont calculés les frais de notaire ?",
  "Ils comprennent les émoluments du notaire (barème réglementé, TVA comprise), les droits et taxes reversés à l'État et aux collectivités, la contribution de sécurité immobilière et des débours. Dans l'ancien, comptez en général 7 à 8 % du prix ; dans le neuf, environ 2 à 3 %. Dans l'Aude, le Gard et l'Hérault, le droit départemental est de 5 %, ou de 4,5 % pour une première propriété achetée comme résidence principale."),
 ("Quelle capacité d'emprunt avec mes revenus ?",
  "Les banques retiennent en principe un taux d'endettement d'au plus 35 % des revenus, assurance comprise. L'outil applique ce taux à vos revenus, après déduction de vos crédits en cours, avec la durée et le taux que vous choisissez."),
  ("Quel taux d'endettement les banques acceptent-elles ?",
   "En principe, les banques n'accordent pas de crédit immobilier si les mensualités de tous vos crédits, assurance comprise, dépassent 35 % de vos revenus. Elles peuvent faire quelques exceptions selon le profil (apport, reste à vivre, évolution des revenus). L'outil calcule votre taux et la mensualité maximale à 35 %."),
  ("Peut-on rembourser son crédit immobilier par anticipation ?",
   "Oui, en totalité ou en partie. La banque peut demander une indemnité, plafonnée à six mois d'intérêts sur le capital remboursé ou à 3 % du capital restant dû (le plus bas des deux), et elle n'est pas due dans certains cas, par exemple une vente liée à un changement de lieu de travail. Vérifiez les clauses de votre offre de prêt."),
  ("Vaut-il mieux louer ou acheter ?",
   "Cela dépend de la durée pendant laquelle vous restez dans le logement, du prix, du taux de crédit et de l'évolution des loyers. Acheter coûte cher au départ (frais de notaire, apport) : il faut en général plusieurs années avant que l'achat devienne plus avantageux. L'outil compare les deux situations et indique à partir de quand l'achat l'emporte, selon vos hypothèses."),
 ("Ces outils remplacent-ils le conseil d'un professionnel ?",
  "Non. Ce sont des estimations indicatives et non contractuelles : elles ne constituent ni une offre de prêt, ni un conseil fiscal ou en investissement. Votre banque, votre notaire et votre conseiller restent les interlocuteurs pour un chiffrage personnalisé."),
 ("Mes données sont-elles enregistrées ?",
  "Non. Les calculs s'effectuent dans votre navigateur ; rien n'est envoyé ni conservé et aucune inscription n'est demandée."),
]

def build():
    prefix = "../"
    p_mens = f'''<h2>Mensualité de crédit</h2>
        <p class="muted">Indiquez le montant à emprunter, la durée et le taux : vous obtenez la mensualité (assurance comprise) et le coût total du crédit.</p>
        <div class="sim-champs">{champ("Montant emprunté (€)", "montant", "200000")}{duree_champ()}{champ("Taux du crédit (% par an)", "taux", taux, "decimal")}{champ("Assurance emprunteur (% par an)", "assur", assur, "decimal")}</div>
        <div class="sim-res" aria-live="polite">
          <div class="sim-col"><span class="sim-tag">Votre mensualité</span><strong class="sim-big" data-o="mens">—</strong><span class="muted small">par mois, assurance comprise</span></div>
          <div class="sim-col"><span class="sim-tag">Coût du crédit</span><strong class="sim-big" data-o="cout">—</strong><span class="muted small">intérêts et assurance</span>
            <ul class="sim-liste">{ligne("Intérêts", "interets")}{ligne("Assurance", "assurance")}{ligne("Total remboursé", "rembourse")}</ul></div>
        </div>'''
    p_not = f'''<h2>Frais de notaire</h2>
        <p class="muted">Estimez les frais à prévoir en plus du prix, dans l'ancien ou dans le neuf.</p>
        <div class="sim-champs">{champ("Prix du bien (€)", "prix", "250000")}{neuf_champ()}{dep_champ()}</div>
        <div class="sim-res" aria-live="polite">
          {col("Frais de notaire estimés", "total", '<span data-o="pct"></span>', [ligne("Émoluments du notaire (TTC)", "em"), ligne("Droits et taxes (État, département, commune)", "droits"), ligne("Sécurité immobilière et débours", "autres")])}
          <div class="sim-col"><span class="sim-tag">Budget à prévoir</span><strong class="sim-big" data-o="budget">—</strong><span class="muted small">prix du bien et frais de notaire</span></div>
        </div>'''
    p_cap = f'''<h2>Capacité d'emprunt</h2>
        <p class="muted">Le calcul retient une mensualité d'au plus 35 % de vos revenus, assurance comprise, après vos crédits en cours.</p>
        <div class="sim-champs">{champ("Revenus mensuels nets du foyer (€)", "revenus", "3500")}{champ("Crédits en cours, par mois (€)", "credits", "0")}{champ("Apport personnel (€)", "apport", "30000")}{duree_champ()}{champ("Taux du crédit (% par an)", "taux", taux, "decimal")}{champ("Assurance emprunteur (% par an)", "assur", assur, "decimal")}{neuf_champ()}{dep_champ()}</div>
        <div class="sim-res" aria-live="polite">
          {col("Prix maximal du bien", "prix", "frais de notaire déduits", [ligne("Frais de notaire estimés", "frais"), ligne("Budget total (apport compris)", "budget")])}
          {col("Capacité d'emprunt", "emprunt", "montant du crédit", [ligne("Mensualité maximale (35 %)", "mens")])}
        </div>'''
    p_ren = renta_panel(prefix)
    p_amo = f'''<h2>Tableau d'amortissement du crédit</h2>
        <p class="muted">Voyez, année après année, ce que vous remboursez en capital, en intérêts et en assurance, et le capital qu'il vous reste à rembourser. Taux fixe, mensualités constantes.</p>
        <div class="sim-champs">{champ("Montant emprunté (€)", "montant", "200000")}{duree_champ()}{champ("Taux du crédit (% par an)", "taux", taux, "decimal")}{champ("Assurance emprunteur (% par an)", "assur", assur, "decimal")}</div>
        <div class="sim-res" aria-live="polite">
          <div class="sim-col"><span class="sim-tag">Votre mensualité</span><strong class="sim-big" data-o="mens">—</strong><span class="muted small">par mois, assurance comprise</span></div>
          <div class="sim-col"><span class="sim-tag">Coût total du crédit</span><strong class="sim-big" data-o="cout">—</strong><span class="muted small">intérêts et assurance</span>
            <ul class="sim-liste">{ligne("Intérêts du premier mois", "interets1")}<li><span>Part des intérêts au début</span><b data-o="part1">—</b></li></ul></div>
        </div>
        <div class="art-table" tabindex="0" role="region" aria-label="Tableau d'amortissement, année par année"><table data-o-table>
          <thead><tr><th scope="col">Année</th><th scope="col">Capital remboursé</th><th scope="col">Intérêts</th><th scope="col">Assurance</th><th scope="col">Capital restant dû</th></tr></thead><tbody></tbody></table></div>
        <p class="outils-note">Au début, la plus grande part de la mensualité sert à payer les intérêts ; la part de capital remboursé augmente ensuite. En cas de remboursement anticipé ou de renégociation, le tableau change : demandez le tableau d'amortissement officiel à votre banque.</p>'''
    communes = sorted(LC.get("communes", []), key=lambda c: c["nom"])
    opts = "".join(f'<option value="{c["insee"]}">{e(c["nom"])}</option>' for c in communes)
    donnees = json.dumps({c["insee"]: {k: c[k] for k in ("nom", "zone", "t12", "t3", "maison")} for c in communes}, ensure_ascii=False, separators=(",", ":"))
    p_loy = f'''<h2>Estimer un loyer</h2>
        <p class="muted">Propriétaire bailleur ? Estimez le loyer mensuel charges comprises que vous pouvez viser, selon la commune, le type de logement et la surface.</p>
        <div class="sim-champs"><label>Commune<select data-f="commune">{opts}</select></label><label>Type de logement<select data-f="segment"><option value="t12">Appartement T1 ou T2</option><option value="t3">Appartement T3 et plus</option><option value="maison">Maison</option></select></label>{champ("Surface habitable (m²)", "surface", "60")}{champ("Prix d'achat du bien (€, facultatif)", "prix", "")}</div>
        <div class="sim-res" aria-live="polite">
          <div class="sim-col"><span class="sim-tag">Loyer estimé</span><strong class="sim-big" data-o="loyer">—</strong><span class="muted small">par mois, charges comprises</span>
            <ul class="sim-liste">{ligne("Fourchette probable (95 %)", "fourchette")}{ligne("Loyer au mètre carré", "m2")}{ligne("Loyer sur un an", "annuel")}</ul></div>
          <div class="sim-col"><span class="sim-tag">Pour un propriétaire</span><strong class="sim-big" data-o="rendement">—</strong><span class="muted small" data-o="rendement-txt">Indiquez le prix d'achat pour obtenir le rendement brut.</span>
            <ul class="sim-liste">{ligne("Gestion complète LOTIER (8,4 % TTC)", "gestion")}{ligne("Tension locative de la commune", "zone")}</ul></div>
        </div>
        <script type="application/json" data-o-loyers>{donnees}</script>
        <p class="outils-note">Source : {e(LC.get("source", ""))}, consultée le {e(LC.get("consultee", ""))}. Il s'agit d'un loyer d'annonce charges comprises, modélisé pour la commune entière, pas d'un loyer constaté sur un bien : il ne tient pas compte de l'état, de l'étage, du quartier ni des équipements. Pour une estimation précise de votre bien, <a class="text-link" href="{prefix}contact/">contactez-nous</a> ; nous proposons aussi la <a class="text-link" href="{prefix}nos-honoraires/">gestion locative</a>.</p>'''
    p_pv = f'''<h2>Plus-value immobilière</h2>
        <p class="muted">Vous vendez un bien qui n'est pas votre résidence principale ? Estimez l'impôt sur la plus-value et ce qu'il vous reste après la vente, selon la durée de détention.</p>
        <div class="sim-champs">{champ("Prix de vente (€)", "pvvente", "250000")}{champ("Frais de vente déductibles (€) : agence, diagnostics", "pvcession", "0")}{champ("Prix d'achat (€)", "pvachat", "150000")}<label><span>Années de détention : <output data-o="ans-out">12</output> ans</span><input type="range" min="0" max="35" step="1" value="12" data-f="pvannees"></label>
          <label>Frais d'achat<select data-f="acqmode"><option value="forfait">Forfait de 7,5 % du prix</option><option value="reels">Frais réels (justificatifs)</option></select></label>{champ("Frais d'achat réels (€)", "acqreel", "0")}
          <label>Travaux<select data-f="travmode"><option value="forfait">Forfait de 15 % (plus de 5 ans)</option><option value="reels">Travaux réels (factures)</option><option value="aucun">Aucun travaux</option></select></label>{champ("Travaux réels (€)", "travreel", "0")}
          <label>Nature du bien<select data-f="nature"><option value="autre">Autre que la résidence principale</option><option value="rp">Résidence principale</option></select></label></div>
        <div class="sim-res" aria-live="polite">
          <div class="sim-col"><span class="sim-tag">Impôt sur la plus-value</span><strong class="sim-big" data-o="total">—</strong><span class="muted small" data-o="verdict"></span>
            <ul class="sim-liste">{ligne("Plus-value brute", "pvbrute")}{ligne("Impôt sur le revenu (" + _fr(PV.get("taux_ir", 0.19) * 100, 1) + " %)", "impir")}{ligne("Prélèvements sociaux (" + _fr(PV.get("taux_ps", 0.172) * 100, 1) + " %)", "impps")}{ligne("Surtaxe (plus-value nette au-delà de 50 000 €)", "surtaxe")}</ul></div>
          <div class="sim-col"><span class="sim-tag">Ce qu'il vous reste</span><strong class="sim-big" data-o="net">—</strong><span class="muted small">prix de vente moins frais de vente et impôt, avant remboursement d'un éventuel crédit</span>
            <ul class="sim-liste">{ligne("Abattement impôt sur le revenu", "abir")}{ligne("Abattement prélèvements sociaux", "abps")}{ligne("Plus-value imposable (impôt sur le revenu)", "pvir")}{ligne("Plus-value imposable (prélèvements sociaux)", "pvps")}</ul></div>
        </div>
        <p class="outils-note">Calcul d'après les règles de droit commun publiées sur impots.gouv.fr et service-public.gouv.fr (vérifiées le {e(PV.get("date_verification", ""))}). Ne sont pas pris en compte : le remploi dans une résidence principale, les exonérations liées à l'âge, aux ressources ou à la résidence à l'étranger, les abattements exceptionnels, les amortissements d'une location meublée et les terrains à bâtir. Un notaire calcule l'impôt exact au moment de la vente.</p>'''
    p_end = f'''<h2>Taux d'endettement</h2>
        <p class="muted">Rapportez vos mensualités de crédit à vos revenus : les banques retiennent en principe un taux d'endettement d'au plus 35 %, assurance comprise.</p>
        <div class="sim-champs">{champ("Revenus mensuels nets du foyer (€)", "revenus", "3500")}{champ("Crédits en cours, par mois (€)", "credits", "250")}{champ("Mensualité du futur crédit, assurance comprise (€)", "projet", "900")}{champ("Pensions versées et autres charges fixes (€ par mois)", "autres", "0")}</div>
        <div class="sim-res" aria-live="polite">
          <div class="sim-col"><span class="sim-tag">Votre taux d'endettement</span><strong class="sim-big" data-o="taux">—</strong><span class="muted small" data-o="verdict"></span>
            <ul class="sim-liste">{ligne("Total des charges mensuelles", "charges")}{ligne("Reste après ces charges", "reste")}</ul></div>
          <div class="sim-col"><span class="sim-tag">Marge à 35 %</span><strong class="sim-big" data-o="marge">—</strong><span class="muted small">mensualité supplémentaire possible, ou « — » si le seuil est dépassé</span>
            <ul class="sim-liste">{ligne("Mensualité maximale à 35 %", "mensmax")}</ul></div>
        </div>
        <p class="outils-note">Le calcul n'inclut pas le « reste à vivre », que beaucoup de banques examinent aussi. Les règles de crédit sont fixées par le Haut Conseil de stabilité financière et appliquées par chaque banque, avec une marge de décision : seule votre banque peut confirmer.</p>'''
    p_bud = f'''<h2>Budget d'achat</h2>
        <p class="muted">Partez de la mensualité que vous êtes prêt à payer : vous obtenez le prix maximal du bien à viser, frais de notaire compris dans le budget.</p>
        <div class="sim-champs">{champ("Mensualité maximale souhaitée, assurance comprise (€)", "mensmax", "1000")}{champ("Apport personnel (€)", "apport", "30000")}{duree_champ()}{champ("Taux du crédit (% par an)", "taux", taux, "decimal")}{champ("Assurance emprunteur (% par an)", "assur", assur, "decimal")}{neuf_champ()}{dep_champ()}</div>
        <div class="sim-res" aria-live="polite">
          {col("Prix maximal du bien", "prix", "frais de notaire déduits", [ligne("Montant empruntable", "emprunt"), ligne("Frais de notaire estimés", "frais"), ligne("Budget total (apport compris)", "budget"), ligne("Part de l'apport dans le budget", "partapport")])}
          <div class="sim-col"><span class="sim-tag">Et en vérifiant</span><strong class="sim-big" data-o="revenus">—</strong><span class="muted small">revenus mensuels nets nécessaires pour une mensualité à 35 % d'endettement</span></div>
        </div>'''
    p_app = f'''<h2>Apport nécessaire</h2>
        <p class="muted">Quel apport prévoir pour un bien donné ? Les banques demandent souvent que l'apport couvre au moins les frais de notaire et de garantie ; un apport plus élevé facilite l'accord.</p>
        <div class="sim-champs">{champ("Prix du bien (€)", "prix", "250000")}{neuf_champ()}{dep_champ()}{champ("Frais de garantie et de dossier (% du prix, estimation)", "garantie", "1,2", "decimal")}{duree_champ()}{champ("Taux du crédit (% par an)", "taux", taux, "decimal")}{champ("Assurance emprunteur (% par an)", "assur", assur, "decimal")}</div>
        <div class="sim-res" aria-live="polite">
          <div class="sim-col"><span class="sim-tag">Apport minimal usuel</span><strong class="sim-big" data-o="apmin">—</strong><span class="muted small">frais de notaire et de garantie</span>
            <ul class="sim-liste">{ligne("dont frais de notaire", "notaire")}{ligne("dont garantie et dossier", "garant")}{ligne("Montant à emprunter", "emp1")}{ligne("Mensualité estimée", "mens1")}</ul></div>
          <div class="sim-col"><span class="sim-tag">Apport conseillé</span><strong class="sim-big" data-o="apcons">—</strong><span class="muted small">10 % du prix, plus les frais</span>
            <ul class="sim-liste">{ligne("Montant à emprunter", "emp2")}{ligne("Mensualité estimée", "mens2")}{ligne("Économie de mensualité", "eco")}</ul></div>
        </div>
        <p class="outils-note">Estimation indicative : il n'existe pas de règle légale d'apport minimal, chaque banque décide selon votre profil. Les frais de garantie (caution ou hypothèque) varient selon l'organisme et le montant.</p>'''
    p_ant = f'''<h2>Remboursement anticipé</h2>
        <p class="muted">Vous voulez rembourser une partie de votre crédit par anticipation ? Voyez ce que vous gagnez en intérêts, en réduisant soit la durée, soit la mensualité.</p>
        <div class="sim-champs">{champ("Montant emprunté à l'origine (€)", "montant", "200000")}{champ("Taux du crédit (% par an, hors assurance)", "taux", taux, "decimal")}<label><span>Durée initiale : <output data-o="duree-out">20</output> ans</span><input type="range" min="5" max="30" step="1" value="20" data-f="duree"></label>{champ("Années déjà remboursées", "ecoule", "5")}{champ("Somme remboursée par anticipation (€)", "somme", "20000")}<label>Après le remboursement<select data-f="option"><option value="duree">Garder la mensualité, réduire la durée</option><option value="mens">Garder la durée, réduire la mensualité</option></select></label></div>
        <div class="sim-res" aria-live="polite">
          <div class="sim-col"><span class="sim-tag">Gain estimé</span><strong class="sim-big" data-o="gain">—</strong><span class="muted small" data-o="effet"></span>
            <ul class="sim-liste">{ligne("Intérêts économisés", "inter")}{ligne("Indemnité maximale estimée", "ira")}</ul></div>
          <div class="sim-col"><span class="sim-tag">Avant le remboursement</span><strong class="sim-big" data-o="crd">—</strong><span class="muted small">capital restant dû</span>
            <ul class="sim-liste">{ligne("Mensualité actuelle (hors assurance)", "mensav")}{ligne("Capital restant dû après", "crd2")}</ul></div>
        </div>
        <p class="outils-note">La loi plafonne l'indemnité de remboursement anticipé à six mois d'intérêts sur le capital remboursé ou à 3 % du capital restant dû, le plus bas des deux ; elle n'est pas due si le remboursement suit la vente du logement pour un changement de lieu de travail, une cessation forcée d'activité ou un décès (source : service-public.gouv.fr, vérifiée le 16 septembre 2026). Votre contrat peut aussi fixer un montant minimal pour un remboursement partiel : vérifiez votre offre de prêt. Le gain est calculé sans l'assurance ni les frais de dossier éventuels.</p>'''
    p_lou = f'''<h2>Louer ou acheter</h2>
        <p class="muted">À partir de quand acheter devient-il plus avantageux que louer ? Le calcul compare votre patrimoine dans les deux cas, en plaçant l'argent non dépensé si vous louez.</p>
        <div class="sim-champs">{champ("Prix du bien à acheter (€)", "prix", "250000")}{champ("Apport personnel (€)", "apport", "40000")}{duree_champ()}{champ("Taux du crédit (% par an)", "taux", taux, "decimal")}{champ("Assurance emprunteur (% par an)", "assur", assur, "decimal")}{neuf_champ()}{dep_champ()}
          {champ("Loyer mensuel d'un logement équivalent (€)", "loyer", "950")}{champ("Hausse annuelle des loyers (%)", "hausseloyer", "1,5", "decimal")}{champ("Évolution annuelle du prix du bien (%)", "hausseprix", "1", "decimal")}{champ("Taxe foncière et entretien (€ par an)", "taxes", "2500")}{champ("Frais de revente (% du prix)", "revente", "5", "decimal")}{champ("Rendement de l'argent placé (% par an)", "placement", "2", "decimal")}
          <label><span>Durée de comparaison : <output data-o="horizon-out">10</output> ans</span><input type="range" min="1" max="30" step="1" value="10" data-f="horizon"></label></div>
        <div class="sim-res" aria-live="polite">
          <div class="sim-col"><span class="sim-tag">Verdict</span><strong class="sim-big" data-o="verdict">—</strong><span class="muted small" data-o="detail"></span>
            <ul class="sim-liste">{ligne("Acheter devient gagnant au bout de", "seuil")}{ligne("Mensualité du crédit (assurance comprise)", "mens")}</ul></div>
          <div class="sim-col"><span class="sim-tag">Patrimoine après la durée choisie</span><strong class="sim-big" data-o="pa">—</strong><span class="muted small">si vous achetez (valeur du bien, moins le crédit restant et les frais de revente)</span>
            <ul class="sim-liste">{ligne("Si vous louez (capital placé)", "pl")}{ligne("Écart", "ecart")}</ul></div>
        </div>
        <p class="outils-note">Hypothèses simplifiées : les mêmes sorties d'argent chaque mois dans les deux cas (ce que vous ne payez pas en loyer ou en mensualité est placé), prix et loyers qui évoluent régulièrement, avant impôts. Le résultat dépend beaucoup de l'évolution du prix et du taux de placement : testez plusieurs valeurs. Il ne tient pas compte de ce que représente pour vous d'être propriétaire.</p>'''
    p_net = f'''<h2>Prix net vendeur</h2>
        <p class="muted">Vous vendez ? Voyez ce que vous encaissez réellement à partir du prix affiché : honoraires, crédit à rembourser, diagnostics et impôt éventuel.</p>
        <div class="sim-champs">{champ("Prix de vente affiché, honoraires compris (€)", "prix", "250000")}{champ("Capital restant dû sur votre crédit (€)", "crd", "0")}{champ("Indemnité de remboursement anticipé (€)", "ira", "0")}{champ("Diagnostics obligatoires (€)", "diag", "500")}{champ("Autres frais : mainlevée, travaux, déménagement… (€)", "autres", "0")}{champ("Impôt sur la plus-value (€, voir l'outil dédié)", "pv", "0")}</div>
        <script type="application/json" data-o-bareme>{json.dumps(BAREME_VENTE, separators=(",", ":"))}</script>
        <div class="sim-res" aria-live="polite">
          <div class="sim-col"><span class="sim-tag">Ce qu'il vous reste</span><strong class="sim-big" data-o="reste">—</strong><span class="muted small">après honoraires, crédit, frais et impôt</span>
            <ul class="sim-liste">{ligne("Honoraires LOTIER (TTC, à la charge du vendeur)", "hono")}{ligne("Prix net vendeur (prix moins honoraires)", "net")}{ligne("Total des déductions", "deduc")}</ul></div>
          <div class="sim-col"><span class="sim-tag">En proportion du prix</span><strong class="sim-big" data-o="part">—</strong><span class="muted small">du prix affiché vous reviennent</span>
            <ul class="sim-liste">{ligne("Taux d'honoraires appliqué", "taux")}</ul></div>
        </div>
        <p class="outils-note">Honoraires calculés avec notre <a class="text-link" href="{prefix}nos-honoraires/">barème de vente</a> (toutes taxes comprises, inclus dans le prix affiché). Le calcul est indicatif : le notaire établira le décompte exact le jour de la vente.</p>'''
    p_gli = f'''<h2>Éligibilité à la garantie loyers impayés (GLI)</h2>
        <p class="muted">Pour un propriétaire ou un locataire : testez si le dossier a de bonnes chances d'être accepté par un assureur de loyers impayés. Résultat indicatif : chaque assureur fixe ses propres critères et décide après étude du dossier.</p>
        <div class="sim-champs">{champ("Loyer mensuel hors charges (€)", "loyer", "700")}{champ("Charges mensuelles (€)", "charges", "50")}{champ("Revenus mensuels nets du locataire (€)", "revenus", "2300")}<label>Situation du locataire<select data-f="situation"><option value="cdi">CDI (période d'essai terminée)</option><option value="fonction">Fonctionnaire ou titulaire</option><option value="retraite">Retraité</option><option value="essai">CDI en période d'essai</option><option value="cdd">CDD ou intérim</option><option value="indep">Indépendant ou chef d'entreprise</option><option value="etudiant">Étudiant ou sans emploi</option></select></label></div>
        <div class="sim-res" aria-live="polite">
          <div class="sim-col"><span class="sim-tag">Résultat indicatif</span><strong class="sim-big" data-o="verdict">—</strong><span class="muted small" data-o="detail"></span>
            <ul class="sim-liste">{ligne("Loyer charges comprises", "cc")}{ligne("Revenus rapportés au loyer", "ratio")}{ligne("Part du loyer dans les revenus", "effort")}</ul></div>
          <div class="sim-col"><span class="sim-tag">Coût de la garantie</span><strong class="sim-big" data-o="prime1">—</strong><span class="muted small">Assurances Chevalier : 4 % du loyer charges comprises</span>
            <ul class="sim-liste">{ligne("Mila / Zelok (3,5 % TTC)", "prime2")}</ul></div>
        </div>
        <p class="outils-note">La garantie est facultative. LOTIER vous la propose avec la gestion locative : voir nos <a class="text-link" href="{prefix}nos-honoraires/">honoraires</a> ou <a class="text-link" href="{prefix}contact/">contactez-nous</a>.</p>'''
    panels = "".join(f'<div class="outils-panneau" data-o-panel="{k}" id="panneau-{k}" role="tabpanel" aria-labelledby="onglet-{k}"{"" if i == 0 else " hidden"}>{c}</div>'
                     for i, (k, c) in enumerate(zip([t[0] for t in TABS], [{"loyer": p_loy, "mensualite": p_mens, "notaire": p_not, "capacite": p_cap, "endettement": p_end, "budget": p_bud, "apport": p_app, "anticipe": p_ant, "louer": p_lou, "rentabilite": p_ren, "amortissement": p_amo, "plusvalue": p_pv, "netvendeur": p_net, "gli": p_gli}[t[0]] for t in TABS])))
    tabs = "".join(f'<button type="button" class="chip-link{" is-on" if i == 0 else ""}" role="tab" id="onglet-{k}" data-o-tab="{k}" aria-controls="panneau-{k}" aria-selected="{"true" if i == 0 else "false"}" tabindex="{0 if i == 0 else -1}">{e(t)}</button>' for i, (k, t) in enumerate(TABS))
    outils = f'''<section class="ann-card ann-sim" id="outils" aria-label="Calculateurs" data-outils data-debours="{int(f.get("debours", 1200))}" data-pv-ir="{PV.get("taux_ir", 0.19)}" data-pv-ps="{PV.get("taux_ps", 0.172)}">
        <div class="outils-onglets" role="tablist" aria-label="Choisir un calculateur">{tabs}</div>
        {panels}
        <p class="sim-mentions small muted">Estimations indicatives et non contractuelles, calculées avec des valeurs par défaut ({taux} % sur {duree} ans, valeurs du {e(maj)}) que vous pouvez modifier : elles ne constituent ni une offre de prêt, ni un conseil financier, fiscal ou en investissement. Les frais de notaire dépendent du dossier ; le notaire les confirmera. La rentabilité est calculée avant impôts et ne tient pas compte des gros travaux futurs ni de la revente. Un crédit immobilier vous engage et doit être remboursé : vérifiez vos capacités de remboursement avant de vous engager.</p>
      </section>'''
    faq = '<h2 id="questions">Questions fréquentes</h2><div class="faq faq-simple">' + "".join(
        f'<details><summary><h3>{e(q)}</h3></summary><div class="answer"><p>{e(a)}</p></div></details>' for q, a in FAQ) + "</div>"
    body = f'''    <section class="page-hero">
      <span class="orb o1" aria-hidden="true"></span><span class="orb o2" aria-hidden="true"></span>
      <div class="container">
        <nav class="breadcrumb" aria-label="Fil d'Ariane"><a href="{prefix}index.html">Accueil</a><span aria-hidden="true">/</span><span aria-current="page">Boîte à outils</span></nav>
        <h1 class="display page-title">{e(TITLE)}</h1>
        <p class="lead">{e(LEAD)}</p>
      </div>
    </section>

    <article class="container article">
      {outils}
      <noscript><p class="muted">Les calculateurs ont besoin de JavaScript pour fonctionner.</p></noscript>
      <div class="prose" style="margin-top:32px">
        <h2 id="aller-plus-loin">Aller plus loin</h2>
        <p>Chaque outil répond à une étape du projet : définir son budget, estimer les frais, calculer l'échéance, puis, pour un investisseur, vérifier que le loyer couvre le crédit et les charges.</p>
        <ul class="outils-cartes">
          <li><a href="{prefix}simulateur-pret-immobilier/"><strong>Simulateur de prêt complet</strong>Frais de notaire, mensualité et prix visé sur une seule page.</a></li>
          <li><a href="{prefix}guides/"><strong>Guides pratiques</strong>Vendre, acheter, louer, gérer : dix guides à lire ou à imprimer.</a></li>
          <li><a href="{prefix}prix-immobilier/"><strong>Prix de l'immobilier</strong>Les prix au mètre carré réellement pratiqués dans chaque commune.</a></li>
          <li><a href="{prefix}nos-annonces/"><strong>Nos annonces</strong>Biens à vendre et à louer près de chez vous.</a></li>
        </ul>
        <p><a class="btn btn-navy btn-lg" href="{prefix}contact/">Parler à un conseiller</a></p>
        {faq}
      </div>
    </article>'''
    ld = [breadcrumb_ld([("Accueil", SITE + "/"), ("Boîte à outils", f"{SITE}/{FOLDER}/")]),
          {"@context": "https://schema.org", "@type": "WebApplication", "@id": f"{SITE}/{FOLDER}/#outil", "name": TITLE, "url": f"{SITE}/{FOLDER}/",
           "applicationCategory": "FinanceApplication", "operatingSystem": "Tous", "inLanguage": "fr-FR", "browserRequirements": "Nécessite JavaScript",
           "featureList": [t for _, t in TABS], "description": DESC, "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"},
           "publisher": {"@id": SITE + "/#agence"}},
          {"@context": "https://schema.org", "@type": "FAQPage", "@id": f"{SITE}/{FOLDER}/#faq", "inLanguage": "fr-FR",
           "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}]
    os.makedirs(f"{ROOT}/{FOLDER}", exist_ok=True)
    open(f"{ROOT}/{FOLDER}/index.html", "w", encoding="utf-8").write(
        shell(prefix, SEO_TITLE, DESC, f"{FOLDER}/", body, ld, "assets/og-lotier.jpg"))

build()
print("outils OK")
