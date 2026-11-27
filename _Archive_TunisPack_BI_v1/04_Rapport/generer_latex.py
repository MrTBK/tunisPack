#!/usr/bin/env python3
"""
Génère la source LaTeX complète (04_Rapport/Rapport_TunisPack_BI.tex) prête pour
compilation pdflatex / xelatex / Overleaf, synchronisée à 100 % avec
02_Preparation/Resume_metriques_reconciliees.json.
CAS FICTIF — DONNÉES ENTIÈREMENT SIMULÉES (TunisPack Industries, 2025).
"""

import csv
import json
import os

BASE = "/home/tbk/Projects/tunisPack/TunisPack_BI"
JSON_PATH = os.path.join(BASE, "02_Preparation", "Resume_metriques_reconciliees.json")
DIM_DIR = os.path.join(BASE, "01_Donnees_sources", "Dimensions")
OUT_TEX = os.path.join(BASE, "04_Rapport", "Rapport_TunisPack_BI.tex")

with open(JSON_PATH, "r", encoding="utf-8") as f:
    D = json.load(f)


def load_csv(path):
    with open(path, "r", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def tex_esc(s):
    s = str(s)
    repl = [
        ("\\", "\\textbackslash{}"),
        ("&", "\\&"),
        ("%", "\\%"),
        ("$", "\\$"),
        ("#", "\\#"),
        ("_", "\\_"),
        ("{", "\\{"),
        ("}", "\\}"),
        ("~", "\\textasciitilde{}"),
        ("^", "\\textasciicircum{}"),
    ]
    for a, b in repl:
        s = s.replace(a, b)
    return s


def fmt_int(v):
    return f"{int(round(v)):,}".replace(",", "\\,")


def fmt_dec(v, d=2):
    return f"{v:,.{d}f}".replace(",", "\\,").replace(".", ",")


def main():
    k = D["kpi"]
    dim_prod = {r["ProduitID"]: r for r in load_csv(os.path.join(DIM_DIR, "DIM_PRODUIT.csv"))}
    dim_mach = load_csv(os.path.join(DIM_DIR, "DIM_MACHINE.csv"))

    # Tables dynamiques
    prod_rows_tex = "\n".join(
        f"  {tex_esc(pid)} ({tex_esc(p['LignePrincipale'])}) & {tex_esc(p['LibelléProduit'])} & "
        f"{fmt_int(D['production_par_produit'][pid]['plan'])} & {fmt_int(D['production_par_produit'][pid]['fab'])} & "
        f"{fmt_dec(D['production_par_produit'][pid]['atteinte_pct'])} \\% & "
        f"{fmt_dec(D['production_par_produit'][pid]['rebut_pct'])} \\% & "
        f"{fmt_dec(D['qualite_par_produit'][pid]['nc_pct'])} \\% \\\\"
        for pid, p in dim_prod.items()
    )

    mach_rows_tex = "\n".join(
        f"  {tex_esc(mid)} & {tex_esc(m['LibelléMachine'])} & {tex_esc(m['LigneID'])} & "
        f"{m['NbIncidentsCorrectifs']} & {fmt_dec(m['HeuresArretNonPlan'], 1)} h & "
        f"{fmt_dec(m['DisponibilitePct'])} \\% & {fmt_dec(m['MTTRCorrectifHeures'])} h & "
        f"{fmt_dec(m['CoutTotalTND'], 0)} TND \\\\"
        for mid, m in D["maintenance_par_machine"].items()
    )

    dq_rows_tex = "\n".join(
        f"  {tex_esc(x['Table'])} & {fmt_int(x['LignesBrutes'])} & {x['LignesBloquantes']} & "
        f"{x['LignesAnomaliesMineures']} & {fmt_int(x['LignesNettoyees'])} & "
        f"{fmt_dec(x['TauxErreurBloquantePct'])} \\% & 0,00 \\% \\\\"
        for x in D["qualite_donnees_synthese"]
    )
    k10 = k["KPI10_Taux_erreurs_donnees_avant_pct"]
    dq_rows_tex += (
        f"\n  \\midrule\n  \\textbf{{TOTAL FAITS}} & \\textbf{{{fmt_int(k10['brutes'])}}} & "
        f"\\textbf{{{k10['bloquantes']}}} & \\textbf{{{k10['mineures']}}} & "
        f"\\textbf{{{fmt_int(k10['nettoyees'])}}} & \\textbf{{{fmt_dec(k10['valeur'])} \\%}} & \\textbf{{0,00 \\%}} \\\\"
    )

    art_rows_tex = "\n".join(
        f"  {tex_esc(aid)} & {tex_esc(a['LibelléArticle'])} & {tex_esc(a['UnitéStock'])} & "
        f"{fmt_dec(a['StockCloture'], 0)} & {fmt_dec(a['SeuilRéappro'], 0)} & "
        f"{fmt_dec(a['RotationAnnuelle'], 2)} & "
        f"{'RUPTURE' if a['EnRupture'] else ('Sous seuil' if a['SousSeuil'] else 'OK')} \\\\"
        for aid, a in D["stock_par_article"].items()
    )

    f_rows_tex = "\n".join(
        f"  {tex_esc(fid)} & {tex_esc(f['NomFournisseurFictif'])} & {tex_esc(f['CatégorieAchat'])} & "
        f"{f['LignesEchues']} & {f['LignesOTIF']} & {f['LignesPartielles']} & {f['LignesEnRetard']} & "
        f"{fmt_dec(f['TauxOTIFPct'])} \\% \\\\"
        for fid, f in D["fournisseurs_perf"].items()
    )

    tex = rf"""\documentclass[11pt,a4paper]{{report}}
\usepackage[utf8]{{inputenc}}
\usepackage[T1]{{fontenc}}
\usepackage[french]{{babel}}
\usepackage[margin=2cm,headheight=14pt]{{geometry}}
\usepackage{{graphicx}}
\usepackage{{booktabs}}
\usepackage{{tabularx}}
\usepackage{{longtable}}
\usepackage{{xcolor}}
\usepackage{{tcolorbox}}
\usepackage{{fancyhdr}}
\usepackage{{hyperref}}
\usepackage{{titlesec}}

\definecolor{{NavyESEN}}{{HTML}}{{1E3A5F}}
\definecolor{{BlueESEN}}{{HTML}}{{2563EB}}
\definecolor{{AmberESEN}}{{HTML}}{{D97706}}
\definecolor{{RedESEN}}{{HTML}}{{DC2626}}
\definecolor{{SlateText}}{{HTML}}{{1E293B}}

\hypersetup{{
  colorlinks=true,
  linkcolor=NavyESEN,
  urlcolor=BlueESEN,
  pdftitle={{TunisPack Industries — Pilotage Décisionnel Industriel}},
  pdfauthor={{Groupe TunisPack (ESEN Manouba)}}
}}

\titleformat{{\chapter}}[hang]{{\Large\bfseries\color{{NavyESEN}}}}{{\thechapter\ —\ }}{{0pt}}{{}}[\titlerule]
\titlespacing*{{\chapter}}{{0pt}}{{-10pt}}{{12pt}}

\pagestyle{{fancy}}
\fancyhf{{}}
\fancyhead[R]{{\footnotesize\color{{gray}}TunisPack Industries (Cas fictif --- données simulées 2025) | Groupe TunisPack}}
\fancyfoot[L]{{\footnotesize\color{{gray}}ESEN Manouba $\cdot$ Information and Digital Systems Management $\cdot$ 2026--2027}}
\fancyfoot[R]{{\footnotesize\color{{gray}}Page \thepage}}

\begin{{document}}

% ============================================================================
% PAGE DE GARDE (Hors pagination de contenu)
% ============================================================================
\begin{{titlepage}}
\centering
{{\small\bfseries\color{{gray}} RÉPUBLIQUE TUNISIENNE --- MINISTÈRE DE L'ENSEIGNEMENT SUPÉRIEUR ET DE LA RECHERCHE SCIENTIFIQUE\par}}
\vspace{{0.3cm}}
{{\large\bfseries\color{{NavyESEN}} ÉCOLE SUPÉRIEURE D'ÉCONOMIE NUMÉRIQUE (ESEN MANOUBA)\par}}
\vspace{{0.6cm}}
{{\large\bfseries\color{{BlueESEN}} Information and Digital Systems Management\par}}
{{\normalsize Année universitaire 2026--2027\par}}

\vspace{{1.8cm}}
{{\large\bfseries\color{{AmberESEN}} PROJET FINAL --- RAPPORT D'ANALYSE ET DE PILOTAGE\par}}
\vspace{{0.5cm}}
{{\LARGE\bfseries\color{{NavyESEN}} Conception d'un Système de Pilotage Décisionnel pour TunisPack Industries\par}}

\vspace{{1.0cm}}
\begin{{tcolorbox}}[colback=BlueESEN!5,colframe=NavyESEN,title=Sujet attribué]
\small
« Système d'information pour le pilotage d'une entreprise industrielle --- Auditer les systèmes de production, qualité, maintenance, stocks et fournisseurs. Identifier les dysfonctionnements et proposer une solution de reporting avec des KPI de production, qualité, maintenance et performance. »
\end{{tcolorbox}}

\vspace{{0.6cm}}
{{\bfseries\color{{RedESEN}} CAS FICTIF --- DONNÉES ENTIÈREMENT SIMULÉES À VISÉE PÉDAGOGIQUE (PÉRIODE 2025)\par}}

\vspace{{1.0cm}}
\begin{{tabularx}}{{\textwidth}}{{lX}}
\toprule
\textbf{{Information}} & \textbf{{Détail}} \\
\midrule
Nom du groupe & Groupe TunisPack \\
Membres du groupe (3) & Med Aziz Tabakh $\cdot$ Wissal Jaafer $\cdot$ Ikbel Matmati \\
Enseignante encadrante & Ibtihel Jlassi \\
Chaîne technique retenue & CSV UTF-8 $\rightarrow$ Power Query (M) $\rightarrow$ Modèle en étoile \& DAX $\rightarrow$ Power BI Desktop (kit + maquette 5 pages) \\
Date de remise & [À compléter selon calendrier communiqué en classe] \\
\bottomrule
\end{{tabularx}}
\vfill
\end{{titlepage}}

% ============================================================================
% SOMMAIRE (Hors pagination de contenu)
% ============================================================================
\pagenumbering{{roman}}
\tableofcontents
\vspace{{0.8cm}}
\begin{{tcolorbox}}[colback=AmberESEN!10,colframe=AmberESEN,title=Avertissement méthodologique (Transparence)]
TunisPack Industries est une entreprise fictive et l'ensemble des données (01/01/2025 au 31/12/2025, montants en TND) a été généré de façon déterministe (graine \texttt{{20250101}}). Tous les seuils cibles, coûts de maintenance et estimations de ROI constituent des hypothèses pédagogiques.
\end{{tcolorbox}}
\clearpage

% ============================================================================
% CONTENU PRINCIPAL (Pagination arabe : cible stricte 15 à 20 pages)
% ============================================================================
\pagenumbering{{arabic}}

\chapter*{{Résumé exécutif}}
\addcontentsline{{toc}}{{chapter}}{{Résumé exécutif}}

Dans le cadre du module \textit{{Information and Digital Systems Management}} à l'ESEN Manouba (2026--2027), ce projet conçoit et documente un système de pilotage décisionnel industriel pour une entreprise tunisienne fictive du secteur des emballages plastiques, nommée \textbf{{TunisPack Industries}}. L'organisation simulée compte environ 80 salariés, trois lignes de production, huit machines, six produits finis, quinze références d'articles stockés et dix fournisseurs fictifs. L'exercice d'observation couvre l'année civile 2025, avec des montants exprimés en dinars tunisiens (TND).

Avant l'intervention décisionnelle, le scénario décrit cinq services opérationnels (Production, Qualité, Maintenance, Stocks et Achats) saisissant leurs opérations dans des feuilles bureautiques séparées. Cette fragmentation provoque des doubles saisies, des fichiers parallèles (\textit{{shadow IT}}), des hétérogénéités de format et une absence de visibilité transversale pour la direction. Pour y remédier dans le périmètre académique convenu, une chaîne complète reposant sur des fichiers CSV UTF-8, Power Query (M), un modèle en étoile et des mesures DAX a été implémentée et vérifiée sur 4\,195 enregistrements bruts.

\begin{{itemize}}
  \item \textbf{{Qualité des données (KPI 10) :}} Les règles automatisées Power Query ont écarté {k10['bloquantes']} lignes comportant des erreurs bloquantes ({fmt_dec(k10['valeur'])}\,\% des lignes brutes) et corrigé {k10['mineures']} anomalies mineures de formatage ou de valeurs manquantes, portant le jeu chargé (4\,167 lignes de faits) à 0,00\,\% d'erreur résiduelle.
  \item \textbf{{Le piège des moyennes globales :}} À l'échelle consolidée de l'usine, le taux d'atteinte du plan atteint {fmt_dec(k['KPI01_Taux_atteinte_plan_pct']['valeur'])}\,\% (cible $\geq 95$\,\%), le taux de rebut {fmt_dec(k['KPI02_Taux_rebut_pct']['valeur'])}\,\% ($\leq 3$\,\%), la non-conformité au contrôle {fmt_dec(k['KPI03_Taux_non_conformite_pct']['valeur'])}\,\% ($\leq 2,5$\,\%) et la disponibilité des machines {fmt_dec(k['KPI04_Disponibilite_machines_pct']['valeur'])}\,\% ($\geq 90$\,\%). Un tableau de bord limité à ces chiffres rassurerait à tort.
  \item \textbf{{Écarts critiques révélés par la désagrégation :}} La machine M04 (Souffleuse S1) cumule {fmt_dec(D['maintenance_par_machine']['M04']['HeuresArretNonPlan'])}\,h d'arrêt non planifié (50,2\,\% du total usine), tombe à {fmt_dec(D['maintenance_par_machine']['M04']['DisponibilitePct'])}\,\% de disponibilité et affiche un MTTR de {fmt_dec(D['maintenance_par_machine']['M04']['MTTRCorrectifHeures'])}\,h. Elle coïncide avec le décrochage estival de la ligne L2 ({fmt_dec(D['production_par_ligne']['L2']['atteinte_pct'])}\,\% d'atteinte, {fmt_dec(D['production_par_ligne']['L2']['rebut_pct'])}\,\% de rebut). Côté approvisionnements, l'OTIF global plafonne à {fmt_dec(k['KPI09_OTIF_fournisseurs_pct']['valeur'])}\,\% (cible $\geq 90$\,\%) à cause de F04 ({fmt_dec(D['fournisseurs_perf']['F04']['TauxOTIFPct'])}\,\%) et F07 ({fmt_dec(D['fournisseurs_perf']['F07']['TauxOTIFPct'])}\,\%), entraînant deux ruptures fin décembre sur A02 et A15.
\end{{itemize}}

Le plan d'actions hiérarchise cinq mesures concrètes : verrouillage des saisies à la source (\textit{{Quick Win}}), sécurisation des références A02 et A15 avec rééquilibrage fournisseurs, plan préventif ciblé sur M04, standardisation des paramètres thermiques sur L2 et gouvernance mensuelle par propriétaires de données.

\chapter*{{Introduction}}
\addcontentsline{{toc}}{{chapter}}{{Introduction}}

Dans le secteur manufacturier, la performance opérationnelle repose autant sur la maîtrise des équipements que sur la capacité du système d'information (SI) à fournir des indicateurs fiables en temps utile. Lorsqu'une entreprise collecte ses événements d'atelier dans des fichiers isolés et hétérogènes, les équipes consacrent davantage de temps à réconcilier des chiffres divergents qu'à analyser les causes de dérive.

\section*{{Problématique et objectifs du projet}}
La problématique retenue pour TunisPack Industries est formulée ainsi : \textit{{« Comment un système de pilotage décisionnel fondé sur des données cohérentes peut-il aider TunisPack Industries à suivre sa production, la qualité, la disponibilité des machines, les stocks et la fiabilité des fournisseurs, à repérer les écarts opérationnels et à prioriser des actions d'amélioration ? »}}

\begin{{itemize}}
  \item \textbf{{Objectif général :}} Concevoir et démontrer une démarche académique complète de Business Intelligence industrielle qui transforme des enregistrements multi-services simulés en indicateurs normalisés et en visualisations directement utiles à la décision.
  \item \textbf{{Objectifs spécifiques :}} Décrire le contexte fictif et les processus ; cartographier les acteurs, flux et dysfonctionnements du SI ; construire des jeux de données simulés documentés ; préparer et auditer les tables sous Power Query ; modéliser les faits et dimensions en étoile ; calculer dix KPI à dénominateurs explicites ; concevoir un tableau de bord à cinq pages et formuler des recommandations chiffrées et réalistes.
\end{{itemize}}

\section*{{Périmètre technique et organisation du rapport}}
La chaîne d'outils reste strictement fidèle aux consignes du projet : fichiers sources CSV UTF-8, préparation et journalisation sous Power Query (M), modélisation relationnelle en étoile et mesures DAX pour Power BI Desktop. L'environnement d'exécution étant Linux, le projet fournit l'ensemble des requêtes M, les mesures DAX, un guide pas-à-pas d'assemblage \texttt{{.pbix}}, les graphiques analytiques et une maquette HTML interactive reproduisant les cinq pages et leurs segments. Toutes les valeurs présentées ont été calculées par un script de réconciliation avant rédaction.

\chapter{{Présentation du contexte et du problème}}

\section{{Présentation fictive de TunisPack Industries et hypothèses}}
TunisPack Industries est une entreprise industrielle tunisienne fictive de taille moyenne (environ 80 employés, implantée par hypothèse pédagogique dans la zone industrielle de Ben Arous). Elle fabrique des emballages plastiques rigides destinés à des clients tunisiens de l'agroalimentaire et des boissons. Toutes les données, raisons sociales de fournisseurs, coûts et cibles utilisés dans ce rapport sont entièrement simulés à des fins pédagogiques.

\begin{{tabularx}}{{\textwidth}}{{lXX}}
\toprule
\textbf{{Dimension}} & \textbf{{Hypothèse de cadrage retenue}} & \textbf{{Précision et règle de cohérence}} \\
\midrule
Lignes de production & 3 lignes (L1 Extrusion, L2 Inj./Souffl., L3 Finition) & Cadences théoriques : 4\,200, 3\,600 et 5\,500 pièces/h \\
Parc machines & 8 équipements (M01 à M08) rattachés aux 3 lignes & M04 (Souffleuse S1, 2016) incarne l'équipement critique \\
Produits finis & 6 références (P01 à P06) & Unité homogène « pièce » en production et qualité \\
Matières \& conso. & 15 articles (A01 à A15) en 3 familles & 6 résines (kg), 4 additifs (kg/l), 5 consommables \\
Fournisseurs & 10 fournisseurs fictifs (F01 à F10) & Délais contractuels de 5 à 10 jours ; noms inventés \\
Régime \& période & 01/01/2025 -- 31/12/2025 | 2 postes $\times$ 8\,h/j ouvré & 250 jours ouvrés ; 3\,968\,h d'ouverture/machine \\
\bottomrule
\end{{tabularx}}

\section{{Portefeuille produits, parc machines et cinq services}}
Le portefeuille couvre six produits (P01 Bouteille PET 1,5\,L, P02 Bouteille PET 0,5\,L, P03 Flacon HDPE 1\,L, P04 Barquette PP 500\,g, P05 Pot Yaourt PS 125\,g et P06 Bouchon PEHD 28\,mm) fabriqués sur huit machines : Extrudeuse E1 (M01), Thermoformeuses T1/T2 (M02, M03) sur L1 ; Souffleuses S1/S2 (M04, M05) et Presse I1 (M06) sur L2 ; Presse Bouchons B1 (M07) et Empileuse C1 (M08) sur L3.

Les cinq services étudiés sont : (1) \textbf{{Production}} (ordres de fabrication par poste, quantités planifiées, fabriquées et rebuts) ; (2) \textbf{{Qualité}} (contrôles statistiques sur $\approx 50$\,\% des lots) ; (3) \textbf{{Maintenance}} (révisions préventives trimestrielles et pannes correctives) ; (4) \textbf{{Stocks}} (mouvements signés sur 15 références depuis un solde initial au 01/01/2025) ; (5) \textbf{{Achats}} (commandes fournisseurs, dates promises et réceptions).

\section{{Problème étudié et décisions à soutenir}}
En l'absence d'un système décisionnel unifié, chaque service produit ses propres bilans sans lien transversal. Le tableau de bord doit soutenir six décisions concrètes : rééquilibrage de charge entre lignes, ciblage des réglages qualité, déclenchement de plans préventifs ciblés, révision des seuils de stock de sécurité, renégociation avec les fournisseurs retardataires et mise sous contrôle de la saisie à la source.

\chapter{{Analyse du système d'information}}

\section{{Acteurs, sources et outils dans le scénario simulé}}
Conformément au Chapitre 1 du cours, un SI combine technologie, personnes, processus et données. Dans le scénario TunisPack avant BI, sept rôles interagissent sur des fichiers bureautiques locaux : Chef de ligne (\texttt{{Production.csv}}), Contrôleur qualité (\texttt{{Qualite.csv}}), Technicien maintenance (\texttt{{Maintenance.csv}}), Magasinier (\texttt{{Mouvements\_Stock.csv}}), Acheteur (\texttt{{Commandes\_Fournisseurs.csv}}), Analyste BI (Power Query \& Power BI) et Direction / Responsables de service.

\section{{Cartographie des flux d'information et boucle de rétroaction}}
La Figure~\ref{{fig:flux}} schématise les six flux principaux reliant la saisie terrain aux décisions managériales et au retour d'action corrective.

\begin{{figure}}[htbp]
  \centering
  \includegraphics[width=\textwidth]{{../06_Livrables_annexes/Schema_flux_SI.png}}
  \caption{{Cartographie des flux d'information et boucle de rétroaction (scénario simulé TunisPack).}}
  \label{{fig:flux}}
\end{{figure}}

\section{{Diagnostic des dysfonctionnements et besoins décisionnels}}
L'audit du SI simulé met en évidence les quatre familles de dysfonctionnements du Chapitre 4 :
\begin{{enumerate}}
  \item \textbf{{SI contournés (Shadow IT) :}} Fichiers Excel locaux parallèles créant des écarts entre sorties magasin et consommations réelles d'atelier.
  \item \textbf{{Mauvaise intégration :}} Aucun lien automatique Achats $\rightarrow$ Stocks ; casses mixtes (\texttt{{l2}}, \texttt{{p03}}) et doubles saisies.
  \item \textbf{{Complexité perçue :}} Consolidation manuelle multi-onglets lente, formats de dates hétérogènes et unités incompatibles (kg, litre, pièce, rouleau).
  \item \textbf{{Défaut d'appropriation :}} Absence de \textit{{data owner}} et de validation à la saisie (champs \texttt{{Poste}}, \texttt{{CauseDéfaut}}, \texttt{{CausePanne}} laissés vides).
\end{{enumerate}}
Conformément au Chapitre 3 et à la loi organique tunisienne n°\,2004-63 (INPDP), la restitution couvre les niveaux stratégique, tactique et opérationnel tout en agrégeant strictement les indicateurs par ligne, machine ou poste (aucune évaluation nominative individuelle).

\chapter{{Données et méthodologie}}

\section{{Simulation reproductible et dictionnaire de données}}
Toutes les sources ont été générées par \texttt{{02\_Preparation/generer\_donnees.py}} avec la graine fixe \texttt{{seed = 20250101}} (documentée dans \texttt{{LISEZ\_MOI\_DONNEES.txt}}). Le dictionnaire exhaustif des 13 tables est livré dans \texttt{{02\_Preparation/Dictionnaire\_donnees.xlsx}}. Le jeu comprend 6 dimensions (\texttt{{DIM\_DATE}} 457\,j, \texttt{{DIM\_PRODUIT}} 6, \texttt{{DIM\_LIGNE}} 3, \texttt{{DIM\_MACHINE}} 8, \texttt{{DIM\_ARTICLE}} 15, \texttt{{DIM\_FOURNISSEUR}} 10), \texttt{{Calendrier\_Ouverture\_Machines.csv}} (96 lignes = 31\,744\,h), \texttt{{Cibles\_KPI.csv}} (10 lignes) et 5 tables de faits brutes totalisant 4\,195 lignes.

\section{{Préparation Power Query et contrôle qualité (KPI 10)}}
Conformément à la règle 1-10-100 du Chapitre 6, la couche Power Query (\texttt{{03\_PowerBI/Requetes\_PowerQuery.m}}) exécute dix étapes : import UTF-8 paramétré, typage explicite, nettoyage trim/casse et dates, remplacement des champs optionnels vides par « Non renseigné », déduplication exacte, jointures internes anti-orphelins, quarantaine des violations de règles métier et synthèse dynamique \texttt{{SYNTHÈSE\_QUALITÉ\_DONNÉES}}.

\begin{{figure}}[htbp]
  \centering
  \includegraphics[width=0.92\textwidth]{{../03_PowerBI/Captures/chart5_qualite_donnees.png}}
  \caption{{Taux d'erreurs bloquantes interceptées avant Power Query (KPI 10 = 0,67\,\%) vs état nettoyé (0,00\,\%).}}
  \label{{fig:dq}}
\end{{figure}}

\begin{{tabularx}}{{\textwidth}}{{lrrrrrr}}
\toprule
\textbf{{Table évaluée}} & \textbf{{Brutes}} & \textbf{{Bloquantes}} & \textbf{{Mineures}} & \textbf{{Nettoyées}} & \textbf{{KPI 10 Avant}} & \textbf{{Après PQ}} \\
\midrule
{dq_rows_tex}
\bottomrule
\end{{tabularx}}

\section{{Modèle en étoile et définitions des dix KPI}}
Les six tables de faits ayant des grains distincts, elles restent séparées dans un modèle en étoile (Figure~\ref{{fig:star}}) relié par des relations \texttt{{1:*}} à filtre unique depuis les six dimensions partagées. Toutes les mesures DAX (\texttt{{03\_PowerBI/Mesures\_DAX.dax}}) utilisent \texttt{{DIVIDE(..., ..., BLANK())}} : KPI 1 Atteinte plan ($\geq 95$\,\%), KPI 2 Rebut ($\leq 3$\,\%), KPI 3 Non-conformité contrôle ($\leq 2,5$\,\%), KPI 4 Disponibilité sur \texttt{{Calendrier\_Ouverture}} ($\geq 90$\,\%), KPI 5 MTTR correctif clôturé ($\leq 4$\,h), KPI 6 Sous seuil ($\leq 10$\,\%, 0\,\% rupture), KPI 7 Rotation valorisée en TND, KPI 8 Ponctualité ($\geq 95$\,\%), KPI 9 OTIF ($\geq 90$\,\%) et KPI 10 Erreurs données (0\,\%).

\begin{{figure}}[htbp]
  \centering
  \includegraphics[width=\textwidth]{{../06_Livrables_annexes/Schema_modele_etoile.png}}
  \caption{{Architecture du modèle en étoile Power BI (6 dimensions partagées et 6 tables de faits).}}
  \label{{fig:star}}
\end{{figure}}

\chapter{{Résultats et reporting}}

\section{{Synthèse des 10 KPI calculés sur 2025}}
Le tableau de bord interactif (\texttt{{03\_PowerBI/Maquette\_Tableau\_de\_Bord.html}}) décline cinq pages (Synthèse Direction, Production \& Qualité, Maintenance \& Machines, Stocks \& Approvisionnement, Qualité des Données \& Décisions). Sur l'exercice 2025 : KPI 1 = \textbf{{{fmt_dec(k['KPI01_Taux_atteinte_plan_pct']['valeur'])}\,\%}}, KPI 2 = \textbf{{{fmt_dec(k['KPI02_Taux_rebut_pct']['valeur'])}\,\%}}, KPI 3 = \textbf{{{fmt_dec(k['KPI03_Taux_non_conformite_pct']['valeur'])}\,\%}}, KPI 4 = \textbf{{{fmt_dec(k['KPI04_Disponibilite_machines_pct']['valeur'])}\,\%}}, KPI 5 = \textbf{{{fmt_dec(k['KPI05_MTTR_correctif_heures']['valeur'])}\,h}}, KPI 6 = \textbf{{{fmt_dec(k['KPI06_Couverture_sous_seuil_pct']['valeur'])}\,\%}} (2 ruptures), KPI 7 = \textbf{{{fmt_dec(k['KPI07_Rotation_stock_valeur']['valeur'])}\,tours/an}}, KPI 8 = \textbf{{{fmt_dec(k['KPI08_Ponctualite_commandes_pct']['valeur'])}\,\%}}, KPI 9 = \textbf{{{fmt_dec(k['KPI09_OTIF_fournisseurs_pct']['valeur'])}\,\%}} et KPI 10 = \textbf{{{fmt_dec(k10['valeur'])}\,\%}} avant Power Query (0,00\,\% après).

\section{{Analyse Production et Qualité (Pages 1 \& 2)}}
La production réalisée totalise 27\,700\,444 pièces pour 28\,859\,400 planifiées. L'évolution mensuelle (Figure~\ref{{fig:prod}}) révèle un décrochage de juin à septembre (atteinte sous 95\,\%, creux à 94,20\,\% en septembre ; rebut à 2,99\,\% en août--septembre). La ligne L2 explique cet écart : 92,75\,\% d'atteinte et 3,79\,\% de rebut (321\,433 pièces), contre plus de 97,4\,\% sur L1 et L3. Au contrôle qualité (1\,908\,238 pièces inspectées), trois causes expliquent 78,9\,\% des 39\,249 défauts (Figure~\ref{{fig:qual}}) : bavure de moulage (37,4\,\%), épaisseur irrégulière (26,7\,\%) et déformation thermique (14,8\,\%).

\begin{{figure}}[htbp]
  \centering
  \includegraphics[width=\textwidth]{{../03_PowerBI/Captures/chart1_prod_mensuel.png}}
  \caption{{Volumes mensuels Planifié vs Fabriqué et décrochage estival (juin--septembre 2025).}}
  \label{{fig:prod}}
\end{{figure}}

\begin{{tabularx}}{{\textwidth}}{{llrrrrr}}
\toprule
\textbf{{Produit}} & \textbf{{Libellé}} & \textbf{{Planifié}} & \textbf{{Fabriqué}} & \textbf{{Atteinte}} & \textbf{{Rebut ligne}} & \textbf{{NC contrôle}} \\
\midrule
{prod_rows_tex}
\bottomrule
\end{{tabularx}}

\begin{{figure}}[htbp]
  \centering
  \includegraphics[width=\textwidth]{{../03_PowerBI/Captures/chart2_lignes_qualite.png}}
  \caption{{Performance par ligne et diagramme de Pareto des causes de non-conformité.}}
  \label{{fig:qual}}
\end{{figure}}

\section{{Analyse Maintenance, Stocks et Fournisseurs (Pages 3 \& 4)}}
Sur 227 interventions valides (196 correctives, 31 préventives ; 216\,785,24 TND simulés), la machine M04 (Souffleuse S1) concentre 61 pannes, 523,38\,h d'arrêt (50,2\,\% du total usine), 86,81\,\% de disponibilité, 6,21\,h de MTTR et 105\,751\,TND de coût (Figure~\ref{{fig:maint}}). Deux interventions ouvertes fin décembre restent « En cours » hors MTTR. Côté stocks et achats (Figure~\ref{{fig:stk}}), 2 articles sur 15 sont en rupture au 31/12/2025 (A02 Résine HDPE et A15 Joint buse), directement exposés par les retards et livraisons partielles de F04 (44,68\,\% OTIF) et F07 (53,33\,\% OTIF) sur les 414 lignes échues.

\begin{{tabularx}}{{\textwidth}}{{llrrrrrr}}
\toprule
\textbf{{ID}} & \textbf{{Machine}} & \textbf{{Ligne}} & \textbf{{Pannes}} & \textbf{{Arrêts}} & \textbf{{Dispo.}} & \textbf{{MTTR}} & \textbf{{Coût simulé}} \\
\midrule
{mach_rows_tex}
\bottomrule
\end{{tabularx}}

\begin{{figure}}[htbp]
  \centering
  \includegraphics[width=\textwidth]{{../03_PowerBI/Captures/chart3_maintenance_machines.png}}
  \caption{{Arrêts par machine (M04 = 50,2\,\% du total) et pic estival juin--août 2025.}}
  \label{{fig:maint}}
\end{{figure}}

\begin{{figure}}[htbp]
  \centering
  \includegraphics[width=\textwidth]{{../03_PowerBI/Captures/chart4_stocks_fournisseurs.png}}
  \caption{{Articles les plus tendus au 31/12/2025 et performance OTIF des 10 fournisseurs.}}
  \label{{fig:stk}}
\end{{figure}}

\chapter{{Recommandations}}

\section{{Causes racines et matrice d'actions priorisées}}
L'analyse Ishikawa (6M) et les 5 Pourquoi relient la dérive estivale de L2 à la vétusté de M04 (hydraulique/refroidissement), à l'absence de standards thermiques sur P01/P03 et à la dépendance envers F04 et F07 sur A02 et A15. Cinq actions sont hiérarchisées selon la matrice Valeur / Effort :
\begin{{enumerate}}
  \item \textbf{{P1 --- Quick Win (1 mois) :}} Verrouiller les gabarits Excel (listes déroulantes, format ISO) + contrôles Power Query R01--R10 (Analyste BI \& Services ; cible KPI 10 = 0\,\% bloquant).
  \item \textbf{{P1 --- Urgent (1--2 mois) :}} Rehausser le stock de sécurité A02/A15, réallouer 40\,\% des achats F04/F07 vers F01/F03/F06 et suivre les retards chaque semaine (Achats \& Magasinier ; cible 0 rupture, OTIF $\geq 90$\,\%).
  \item \textbf{{P2 --- Structurant (3 mois) :}} Plan préventif mensuel M04 + dotation dédiée en joints A15 (Maintenance ; cible Dispo M04 $\geq 92$\,\%, MTTR $\leq 4$\,h).
  \item \textbf{{P2 --- Qualité (2--4 mois) :}} Standardiser température/pression des moules sur L2 et contrôle 1ère pièce (Qualité \& Chef L2 ; cible Rebut L2 $\leq 2,8$\,\%).
  \item \textbf{{P3 --- Gouvernance (3--6 mois) :}} Nommer un \textit{{data owner}} par service, revue mensuelle PDCA et maintien de la conformité loi 2004-63 (Direction).
\end{{enumerate}}

\section{{Estimation financière indicative et conduite du changement (Hypothèses)}}
Sous l'hypothèse pédagogique d'un investissement initial de 38\,500 TND et de 6\,000 TND/an de maintenance préventive générant 65\,500 TND/an de gains bruts (baisse de 45\,\% des arrêts M04 et réduction des rebuts L2), le gain net annuel s'établit à 59\,500 TND, soit un délai de récupération d'environ 0,65 an ($\approx 8$ mois), un ROI sur 3 ans de 363,6\,\% et une VAN à 10\,\% de +109\,471 TND. Le déploiement suit le cycle PDCA et cinq étapes d'accompagnement (sensibiliser, impliquer, former 45\,min sur cas réels, accompagner par référents, ancrer) tout en appariant les KPI contre l'effet Goodhart.

\chapter*{{Conclusion générale}}
\addcontentsline{{toc}}{{chapter}}{{Conclusion générale}}

Ce projet démontre qu'un système de pilotage décisionnel fondé sur Power Query, un modèle en étoile et dix KPI rigoureux permet à TunisPack Industries de dépasser l'illusion des moyennes globales. Alors que les indicateurs consolidés paraissent satisfaisants, la désagrégation isole avec précision la souffleuse M04 (50,2\,\% des arrêts), la ligne L2 (3,79\,\% de rebut), les trois causes majoritaires de défauts (78,9\,\%), les fournisseurs F04/F07 (OTIF $< 55$\,\%) et les ruptures sur A02/A15. Les limites résident dans le caractère synthétique des données (graine 20250101), l'hypothèse d'une réception unique par ligne de commande et l'absence de mesure d'adoption terrain avant déploiement réel.

\chapter*{{Références bibliographiques}}
\addcontentsline{{toc}}{{chapter}}{{Références bibliographiques}}
\begin{{itemize}}
  \item ESEN Manouba (2026) --- \textit{{Cahier des charges Projets finaux}}, Information and Digital Systems Management, 2026--2027.
  \item Jlassi, I. (2026--2027) --- \textit{{Supports de cours S5 Business Computing (Chapitres 1, 2, 3, 4 et 6)}}, ESEN Manouba.
  \item République Tunisienne (2004) --- \textit{{Loi organique n° 2004-63 du 27 juillet 2004}} (INPDP).
  \item Microsoft Learn (2025) --- Documentation officielle Power Query (M) et DAX (\texttt{{DIVIDE}}, \texttt{{CALCULATE}}).
\end{{itemize}}

\appendix
\chapter{{État détaillé des 15 articles en stock au 31/12/2025}}
\begin{{tabularx}}{{\textwidth}}{{llrrrrl}}
\toprule
\textbf{{Code}} & \textbf{{Article}} & \textbf{{Unité}} & \textbf{{Clôture}} & \textbf{{Seuil}} & \textbf{{Rot./an}} & \textbf{{Statut}} \\
\midrule
{art_rows_tex}
\bottomrule
\end{{tabularx}}

\chapter{{Performance détaillée des 10 fournisseurs fictifs (2025)}}
\begin{{tabularx}}{{\textwidth}}{{lllrrrrr}}
\toprule
\textbf{{ID}} & \textbf{{Fournisseur fictif}} & \textbf{{Catégorie}} & \textbf{{Échues}} & \textbf{{OTIF}} & \textbf{{Part.}} & \textbf{{Retard}} & \textbf{{Taux OTIF}} \\
\midrule
{f_rows_tex}
\bottomrule
\end{{tabularx}}

\chapter{{Répartition des rôles et contributions (Groupe TunisPack)}}
\begin{{tabularx}}{{\textwidth}}{{lXl}}
\toprule
\textbf{{Membre}} & \textbf{{Pôles principaux pris en charge}} & \textbf{{Oral (15 min)}} \\
\midrule
Med Aziz Tabakh & Cadrage, analyse SI \& flux, générateur Python, Power Query M, modèle étoile et guide PBIX. & $\approx$ 4 min 30 s + démo \\
Wissal Jaafer & Dictionnaire (13 tables), qualité données (KPI 10), DAX, réconciliation et recommandations. & $\approx$ 4 min 30 s \\
Ikbel Matmati & Dashboard 5 pages (HTML/captures), mise en page rapport et diapositives soutenance. & $\approx$ 4 min 30 s + démo \\
\bottomrule
\end{{tabularx}}

\end{{document}}
"""
    with open(OUT_TEX, "w", encoding="utf-8") as f:
        f.write(tex)
    print(f"Source LaTeX générée -> {OUT_TEX}")


if __name__ == "__main__":
    main()
