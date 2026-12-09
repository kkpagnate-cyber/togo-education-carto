"""Génère le rapport PDF du projet."""
from pathlib import Path
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate,
                                Spacer, Table, TableStyle)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output"
F = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("DV", F + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DVB", F + "DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("DVI", F + "DejaVuSans-Oblique.ttf"))
from reportlab.pdfbase.pdfmetrics import registerFontFamily
registerFontFamily("DV", normal="DV", bold="DVB", italic="DVI", boldItalic="DVB")

INK, MUTED, ACC = colors.HexColor("#1F2933"), colors.HexColor("#5F6B7A"), colors.HexColor("#1CABE2")
S = {
    "title": ParagraphStyle("t", fontName="DVB", fontSize=20, leading=25, textColor=INK, spaceAfter=6),
    "sub": ParagraphStyle("s", fontName="DV", fontSize=11.5, leading=16, textColor=MUTED, spaceAfter=4),
    "h1": ParagraphStyle("h1", fontName="DVB", fontSize=14, leading=18, textColor=INK, spaceBefore=14, spaceAfter=6, keepWithNext=1),
    "h2": ParagraphStyle("h2", fontName="DVB", fontSize=11.5, leading=15, textColor=INK, spaceBefore=10, spaceAfter=4, keepWithNext=1),
    "body": ParagraphStyle("b", fontName="DV", fontSize=10.5, leading=15, textColor=INK, spaceAfter=6, alignment=TA_LEFT),
    "bullet": ParagraphStyle("bl", fontName="DV", fontSize=10.5, leading=15, textColor=INK, leftIndent=14,
                             bulletIndent=2, spaceAfter=3),
    "cap": ParagraphStyle("c", fontName="DVI", fontSize=8.8, leading=12, textColor=MUTED, spaceAfter=10),
    "cell": ParagraphStyle("cell", fontName="DV", fontSize=9, leading=11.5, textColor=INK),
    "cellb": ParagraphStyle("cellb", fontName="DVB", fontSize=9, leading=11.5, textColor=colors.white),
    "code": ParagraphStyle("code", fontName="Courier", fontSize=8.8, leading=11.5, textColor=INK,
                           backColor=colors.HexColor("#F2F4F7"), borderPadding=6, spaceAfter=8, leftIndent=4),
}
P = lambda t, s="body": Paragraph(t, S[s])
B = lambda t: Paragraph(t, S["bullet"], bulletText="•")
fr = lambda x, d=1: f"{x:,.{d}f}".replace(",", " ").replace(".", ",")

def fig(path, caption, w=16.5):
    from PIL import Image as PI
    iw, ih = PI.open(path).size
    return KeepTogether([Image(str(path), width=w * cm, height=w * cm * ih / iw), Spacer(1, 4), P(caption, "cap")])

def table(rows, widths, bold_last=False, small=False):
    cs = ParagraphStyle("cs", parent=S["cell"], fontSize=8, leading=10) if small else S["cell"]
    hs = ParagraphStyle("hs", parent=S["cellb"], fontSize=8, leading=10) if small else S["cellb"]
    data = [[Paragraph(str(c), hs) for c in rows[0]]] + \
           [[Paragraph(str(c), cs) for c in r] for r in rows[1:]]
    t = Table(data, colWidths=[w * cm for w in widths], repeatRows=1)
    st = [("BACKGROUND", (0, 0), (-1, 0), INK), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
          ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F5F7FA")]),
          ("LINEBELOW", (0, -1), (-1, -1), 0.6, INK), ("TOPPADDING", (0, 0), (-1, -1), 4),
          ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]
    if bold_last:
        st += [("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#E6EEF5"))]
    t.setStyle(TableStyle(st))
    return t

dre = pd.read_csv(ROOT / "data" / "rem_dre_2024_2025.csv")
tbs = pd.read_csv(ROOT / "data" / "tbs_dre_2024_2025.csv")
reg = pd.read_csv(OUT / "rem_par_region.csv")
bes = pd.read_csv(OUT / "besoins_enseignants.csv")
nat_rem = dre.eleves.sum() / dre.enseignants.sum()

def footer(c, doc):
    c.saveState(); c.setFont("DV", 8); c.setFillColor(MUTED)
    c.drawString(2 * cm, 1.2 * cm, "Disparités d'encadrement dans le primaire public au Togo — Kodjo KPAGNATE")
    c.drawRightString(19 * cm, 1.2 * cm, f"{doc.page}")
    c.setStrokeColor(ACC); c.setLineWidth(2); c.line(2 * cm, 28.2 * cm, 19 * cm, 28.2 * cm)
    c.restoreState()

st = []
st += [Spacer(1, 10), P("Disparités d'encadrement dans le primaire public au Togo", "title"),
       P("Analyse descriptive et cartographie par région et par direction régionale de l'éducation (DRE), "
         "année scolaire 2024-2025", "sub"),
       P("Kodjo KPAGNATE · Master 2 IA &amp; Big Data (EPL / UTBM) · github.com/kkpagnate-cyber/togo-education-carto · "
         "Lomé, décembre 2026", "sub"), Spacer(1, 10)]

st += [P("Résumé", "h1"),
       P(f"Le primaire public togolais compte en moyenne <b>{fr(nat_rem)} élèves par enseignant</b> en 2024-2025. "
         "Ce chiffre cache de fortes inégalités entre territoires. Les deux zones les plus en tension "
         "sont aux deux extrémités du pays : la capitale et l'extrême nord."),
       B("<b>Grand Lomé</b> a le ratio élèves-maître (REM) le plus élevé (67,5) et l'affectation des enseignants la "
         "moins liée aux effectifs (aléa de 61 %, contre 28 % au niveau national)."),
       B("<b>Les Savanes</b> suivent avec 61,0 élèves par enseignant et les écoles les plus peuplées (252 élèves par école)."),
       B("<b>Plateaux Ouest</b> est la DRE la mieux dotée (41,0 élèves par enseignant, 141 élèves par école)."),
       B("La scolarisation dépasse 100 % dans toutes les DRE et les filles sont à parité ou au-dessus des garçons, "
         "y compris dans les Savanes (indice de parité de 1,00)."),
       B("Ramener chaque DRE au REM national demanderait environ <b>990 postes supplémentaires</b> : 545 dans les "
         "Savanes et 447 à Grand Lomé. Plateaux Ouest, Centrale et Kara sont en surplus relatif."), PageBreak()]

st += [P("1. Contexte et objectif", "h1"),
       P("Le Togo a quasiment atteint la scolarisation universelle au primaire. La question est désormais celle de la "
         "qualité et de l'équité : un enfant n'apprend pas dans les mêmes conditions dans une classe de 40 élèves et "
         "dans une classe de 70. Le nombre d'élèves par enseignant est l'un des indicateurs les plus directs de ces "
         "conditions, et il sert à orienter le recrutement et l'affectation des enseignants."),
       P("Ce projet a trois objectifs : (1) organiser les données publiées sur l'encadrement et la scolarisation par "
         "DRE ; (2) les représenter sur une carte et des graphiques lisibles par des décideurs ; (3) en tirer une "
         "estimation simple des besoins de redéploiement des enseignants."),
       P("2. Données et méthode", "h1"), P("2.1 Sources", "h2"),
       table([["Donnée", "Source", "Niveau"],
              ["Écoles, élèves, enseignants, REM, aléa, élèves par école (écoles publiques)",
               "Annuaire statistique de l'éducation 2024-2025, repris dans le document de programme GPE « Togo – "
               "Programme d'appui à la transformation du système éducatif » (déc. 2025), tableau 13", "7 DRE"],
              ["Taux brut de scolarisation (TBS) par sexe et indice de parité",
               "Même document, tableau 5", "7 DRE"],
              ["Limites des régions administratives", "Natural Earth, admin-1, échelle 1:10 m (domaine public)",
               "5 régions"]], [5.2, 9.0, 2.3]),
       Spacer(1, 6), P("2.2 Indicateurs", "h2"),
       B("<b>REM</b> (ratio élèves-maître) = élèves inscrits ÷ enseignants en poste, dans les écoles publiques."),
       B("<b>Aléa d'affectation</b> : part de la répartition des enseignants entre écoles qui n'est pas expliquée par "
         "le nombre d'élèves (1 − R² de la relation enseignants / élèves). Plus il est élevé, moins l'affectation "
         "suit les besoins."),
       B("<b>TBS</b> = élèves inscrits au primaire, quel que soit leur âge ÷ population d'âge officiel. Il peut "
         "dépasser 100 % en cas de redoublements ou d'entrées tardives. <b>IPS</b> = TBS filles ÷ TBS garçons."),
       P("2.3 Traitements", "h2"),
       B("Saisie des données par DRE dans des fichiers CSV versionnés (dossier <i>data/</i>)."),
       B("Agrégation des 7 DRE vers les 5 régions administratives pour la carte : Grand Lomé est rattaché à "
         "Maritime, Plateaux Est et Ouest sont regroupés. Le REM régional est recalculé à partir des effectifs "
         "(somme des élèves ÷ somme des enseignants), et non comme une moyenne des ratios, qui serait biaisée."),
       B("Jointure attributaire avec les limites régionales et carte choroplèthe (GeoPandas, Matplotlib), échelle "
         "de couleur séquentielle de 40 à 68 élèves par enseignant."),
       B("Besoins en enseignants : élèves ÷ REM national − enseignants actuels, par DRE (positif = déficit).")]

st += [P("3. Résultats", "h1"), P("3.1 Le ratio élèves-maître", "h2"),
       P("La carte et le graphique montrent un gradient qui n'est pas simplement nord-sud. Les deux zones les plus "
         "chargées sont Grand Lomé (67,5) et les Savanes (61,0). Au niveau des cinq régions, Maritime apparaît à "
         "56,7 parce qu'elle inclut Grand Lomé : la DRE Maritime seule est à 52,4, proche de la moyenne."),
       fig(OUT / "carte_rem_togo_2024_2025.png",
           "Figure 1. Ratio élèves-maître dans les écoles primaires publiques, par région (carte) et par DRE "
           "(barres), 2024-2025. Écart entre la DRE la plus chargée et la moins chargée : 26,5 élèves par enseignant."),
       table([["Région", "Écoles", "Élèves", "Enseignants", "REM"]] +
             [[r.region, fr(r.ecoles, 0), fr(r.eleves, 0), fr(r.enseignants, 0), fr(r.rem)]
              for r in reg.sort_values("rem", ascending=False).itertuples()] +
             [["Togo", fr(dre.ecoles.sum(), 0), fr(dre.eleves.sum(), 0), fr(dre.enseignants.sum(), 0), fr(nat_rem)]],
             [4, 2.6, 3.4, 3.2, 2.2], bold_last=True),
       P("Tableau 1. REM recalculé par région administrative (Maritime inclut Grand Lomé ; Plateaux regroupe Est et "
         "Ouest).", "cap"),
       P("3.2 Taille des écoles et cohérence de l'affectation", "h2"),
       P("Le REM ne dit pas tout. Dans les Savanes, la tension vient surtout du nombre d'élèves : les écoles y "
         "accueillent en moyenne 252 élèves, le chiffre le plus élevé du pays. À Grand Lomé, le problème est aussi "
         "la répartition : avec un aléa de 61 %, plus de la moitié de la variation du nombre d'enseignants entre "
         "écoles n'a rien à voir avec leurs effectifs. Certaines écoles de la capitale sont donc probablement bien "
         "dotées pendant que d'autres sont très surchargées. La Centrale a l'affectation la plus cohérente (15 %)."),
       fig(OUT / "fig2_eleves_ecole_alea.png",
           "Figure 2. Élèves par école (gauche) et aléa d'affectation des enseignants (droite), écoles primaires "
           "publiques, 2024-2025."),
       P("3.3 Scolarisation et parité filles-garçons", "h2"),
       P("L'accès n'est plus le principal problème. Le TBS dépasse 100 % dans toutes les DRE, de 106,3 % dans les "
         "Savanes à 133,2 % dans la DRE Maritime. Les filles sont scolarisées autant ou plus que les garçons partout, "
         "avec un indice de parité compris entre 0,99 (Grand Lomé) et 1,05 (Kara). Les Savanes ont le TBS le plus "
         "bas : l'offre scolaire y est déjà la plus saturée et une hausse de la scolarisation y accentuerait la "
         "pression sur les classes."),
       fig(OUT / "fig3_tbs_genre.png",
           "Figure 3. Taux brut de scolarisation au primaire par sexe et indice de parité, par DRE, 2024-2025."),
       P("3.4 Besoins de redéploiement des enseignants", "h2"),
       P("Si chaque DRE avait le REM national de 52,9, il faudrait environ 545 enseignants de plus dans les Savanes "
         "et 447 à Grand Lomé, soit près de 1 000 postes. À l'inverse, Plateaux Ouest (−485), Centrale (−207) et "
         "Kara (−181) ont plus d'enseignants que ce que leur donnerait la moyenne nationale. Ces chiffres donnent un "
         "ordre de grandeur, pas un plan d'affectation : ils supposent que les enseignants sont mobiles entre DRE."),
       fig(OUT / "fig4_besoins_enseignants.png",
           "Figure 4. Écart entre les enseignants nécessaires pour atteindre le REM national et les enseignants en "
           "poste, par DRE, 2024-2025."),
       KeepTogether([table([["DRE", "Enseignants en poste", "Écart au REM national", "Écart à un REM de 40"]] +
             [[r.dre, fr(r.enseignants, 0), f"{r.ecart_nat:+.0f}", f"+{r.ecart_40:.0f}"]
              for r in bes.sort_values("ecart_nat", ascending=False).itertuples()] +
             [["Togo", fr(bes.enseignants.sum(), 0), "≈ 0 (redéploiement)", f"+{fr(bes.ecart_40.sum(), 0)}"]],
             [4.2, 3.8, 4.2, 4.2], bold_last=True),
       P("Tableau 2. Besoins en enseignants. La colonne « REM de 40 » utilise un seuil de référence souvent retenu "
         "pour le primaire (40 élèves par enseignant) ; elle mesure un besoin de recrutement, et non de "
         "redéploiement.", "cap")])]

st += [P("4. Discussion et pistes d'action", "h1"),
       B("<b>Cibler les deux pôles de tension.</b> Grand Lomé et les Savanes concentrent l'essentiel du déficit "
         "relatif. Les recrutements et les nouvelles affectations pourraient leur être prioritairement destinés."),
       B("<b>Traiter l'affectation à Grand Lomé école par école.</b> L'aléa de 61 % suggère qu'une meilleure "
         "répartition à l'intérieur de la DRE réduirait la surcharge sans recrutement supplémentaire. Une analyse "
         "au niveau des écoles (données du SIGE) permettrait d'identifier les écoles en surplus et en déficit."),
       B("<b>Construire des salles de classe dans les Savanes.</b> Avec 252 élèves par école et le TBS le plus "
         "bas, la région a besoin à la fois d'enseignants et de capacités d'accueil."),
       B("<b>Passer de l'accès à l'apprentissage.</b> Avec un TBS au-dessus de 100 % partout, les prochains "
         "indicateurs à suivre sont l'achèvement, le redoublement et les acquis des élèves."),
       P("5. Limites", "h1"),
       B("Seules les écoles publiques sont couvertes. Les écoles privées, confessionnelles et d'initiative locale "
         "ne sont pas incluses, alors qu'elles accueillent une part importante des élèves, surtout à Lomé."),
       B("Les données proviennent d'un document secondaire (GPE) qui reprend l'annuaire statistique ; elles n'ont "
         "pas pu être recoupées avec l'annuaire original."),
       B("Le nombre moyen d'élèves par école recalculé à partir des totaux (216) diffère de la valeur nationale "
         "publiée dans la source (207). Les valeurs par DRE sont reprises telles que publiées."),
       B("Le fond de carte Natural Earth ne distingue ni Grand Lomé ni les deux DRE des Plateaux. La carte est "
         "donc à l'échelle des 5 régions, et les graphiques à celle des 7 DRE."),
       B("Les moyennes par DRE masquent les écarts entre préfectures, entre milieu urbain et rural, et entre écoles."),
       KeepTogether([P("6. Reproductibilité", "h1"),
       P("Tout le projet est public et peut être reproduit en trois commandes :"),
       Paragraph("pip install geopandas matplotlib pandas reportlab<br/>python src/carte_rem.py<br/>"
                 "python src/figures_rapport.py &amp;&amp; python src/rapport_pdf.py", S["code"])]),
       P("Structure du dépôt : <i>data/</i> (données sources en CSV, limites régionales en GeoJSON), <i>src/</i> "
         "(scripts), <i>output/</i> (carte, figures, tableaux dérivés et ce rapport)."),
       P("Sources", "h1"),
       B("Partenariat mondial pour l'éducation (GPE), <i>Togo – Programme d'appui à la transformation du système "
         "éducatif</i>, document de programme, décembre 2025, tableaux 5 et 13 (d'après l'Annuaire statistique de "
         "l'éducation 2024-2025). globalpartnership.org"),
       B("Natural Earth, <i>Admin 1 – States, Provinces</i>, 1:10m, version GitHub nvkelso/natural-earth-vector. "
         "naturalearthdata.com"), PageBreak()]

st += [P("Annexe. Données complètes par DRE, 2024-2025", "h1"),
       table([["DRE", "Écoles", "Élèves", "Enseig.", "REM", "Aléa", "Él./ école", "TBS G", "TBS F",
               "TBS total", "IPS"]] +
             [[r.dre, fr(r.ecoles, 0), fr(r.eleves, 0), fr(r.enseignants, 0), fr(r.rem), f"{r.alea_pct} %",
               r.eleves_par_ecole, fr(t.tbs_garcons), fr(t.tbs_filles), fr(t.tbs_total), fr(t.ips, 2)]
              for r, t in zip(dre.itertuples(), tbs.itertuples())] +
             [["Togo", "5 375", "1 158 594", "21 910", "52,9", "28 %", "207", "115,5", "117,0", "116,3", "1,01"]],
             [2.6, 1.3, 1.9, 1.6, 1.2, 1.2, 1.4, 1.5, 1.5, 1.7, 1.1], bold_last=True, small=True),
       P("Écoles publiques pour les effectifs, le REM, l'aléa et les élèves par école ; ensemble du primaire pour le "
         "TBS. Ligne Togo : valeurs nationales publiées dans la source.", "cap")]

doc = SimpleDocTemplate(str(OUT / "rapport_disparites_encadrement_togo_2024_2025.pdf"), pagesize=A4,
                        leftMargin=2 * cm, rightMargin=2 * cm, topMargin=2.1 * cm, bottomMargin=2 * cm,
                        title="Disparités d'encadrement dans le primaire public au Togo (2024-2025)",
                        author="Kodjo KPAGNATE")
doc.build(st, onFirstPage=footer, onLaterPages=footer)
print("ok")
