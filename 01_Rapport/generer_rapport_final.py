#!/usr/bin/env python3
"""
Génère le rapport final ESEN refondu (01_Rapport/Rapport_TunisPack_Final.docx & .pdf)
en Thème Clair Exécutif (Navy #17365D, Blue #2878B5, Teal #168A83, Orange #D97706),
100 % en français, synchronisé avec 04_Donnees/Resume_metriques_reconciliees.json.
Cible ESEN stricte : 15 à 20 pages de corps principal (hors garde, sommaire, annexes).
"""

import csv
import json
import os
import subprocess
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JSON_PATH = os.path.join(BASE, "04_Donnees", "Resume_metriques_reconciliees.json")
VIS_DIR = os.path.join(BASE, "05_Documentation", "Visuels_Light")
DASH_DIR = os.path.join(BASE, "03_Dashboard")
DIM_DIR = os.path.join(BASE, "04_Donnees", "CSV_Sources", "Dimensions")
OUT_DIR = os.path.join(BASE, "01_Rapport")
OUT_DOCX = os.path.join(OUT_DIR, "Rapport_TunisPack_Final.docx")
OUT_PDF = os.path.join(OUT_DIR, "Rapport_TunisPack_Final.pdf")

sys.path.insert(0, OUT_DIR)
from docx_helper_light import PALETTE as P, DocxLightBuilder

with open(JSON_PATH, "r", encoding="utf-8") as f:
    D = json.load(f)


def load_csv(path):
    with open(path, "r", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def fmt_int(v):
    return f"{int(round(v)):,}".replace(",", "\u00a0")


def fmt_dec(v, d=2):
    return f"{v:,.{d}f}".replace(",", "\u00a0").replace(".", ",")


def badge_cell(label, status):
    styles = {
        "ok": (P["teal"], P["light_teal"], True),
        "warn": (P["amber_ink"], P["light_orange"], True),
        "bad": (P["red"], P["light_red"], True),
        "info": (P["navy"], P["light_blue"], True),
    }
    fg, bg, b = styles[status]
    return (label, fg, bg, b)


def compile_pdf():
    subprocess.run(
        [
            "libreoffice",
            "-env:UserInstallation=file:///tmp/lo_profile",
            "--headless",
            "--convert-to",
            "pdf",
            "--outdir",
            OUT_DIR,
            OUT_DOCX,
        ],
        check=True,
    )
    print(f"PDF Thème Clair Exécutif généré -> {OUT_PDF}")


def main():
    doc = DocxLightBuilder(
        header_text="TunisPack Industries (Cas fictif · Données simulées 2025) | Groupe TunisPack",
        footer_text="ESEN Manouba · Information and Digital Systems Management · 2026–2027",
    )

    k = D["kpi"]
    k10 = k["KPI10_Taux_erreurs_donnees_avant_pct"]
    dt = k10["detail_types"]
    mt = D["maintenance_totaux"]
    m04 = D["maintenance_par_machine"]["M04"]
    l1 = D["production_par_ligne"]["L1"]
    l2 = D["production_par_ligne"]["L2"]
    l3 = D["production_par_ligne"]["L3"]
    f04 = D["fournisseurs_perf"]["F04"]
    f07 = D["fournisseurs_perf"]["F07"]

    dim_prod = {r["ProduitID"]: r for r in load_csv(os.path.join(DIM_DIR, "DIM_PRODUIT.csv"))}
    dim_mach = load_csv(os.path.join(DIM_DIR, "DIM_MACHINE.csv"))

    # =========================================================================
    # PAGE DE GARDE (Hors corps principal)
    # =========================================================================
    doc.add_cover_hero(
        institution="RÉPUBLIQUE TUNISIENNE · ÉCOLE SUPÉRIEURE D'ÉCONOMIE NUMÉRIQUE (ESEN MANOUBA)",
        course="Information and Digital Systems Management · Année universitaire 2026–2027",
        tag="PROJET FINAL — RAPPORT D'ANALYSE ET DE PILOTAGE DÉCISIONNEL",
        title="Système d'information pour le pilotage d'une entreprise industrielle",
        subtitle="Cas TunisPack Industries : Audit SI, Qualité des Données et Reporting Power BI",
    )
    doc.add_image(os.path.join(VIS_DIR, "00_Illustration_Couverture.png"), "", width_inches=6.2)
    doc.add_box(
        "attention",
        "Sujet attribué & Transparence (Cas fictif — Données simulées 2025)",
        [
            "« Auditer les systèmes de production, qualité, maintenance, stocks et fournisseurs. Identifier les dysfonctionnements et proposer une solution de reporting avec des KPI de production, qualité, maintenance et performance. »",
            "Entreprise fictive (TunisPack Industries) et jeu synthétique déterministe (01/01/2025–31/12/2025, graine 20250101, devise TND).",
        ],
    )
    doc.add_table(
        ["Information", "Détail"],
        [
            ["Organisation étudiée", "TunisPack Industries (entreprise fictive de plasturgie, site fictif de Ben Arous, ~80 salariés)"],
            ["Groupe TunisPack (3 membres)", "Med Aziz Tabakh · Wissal Jaafer · Ikbel Matmati"],
            ["Enseignante encadrante", "Ibtihel Jlassi (ESEN Manouba)"],
            ["Chaîne technique", "CSV UTF-8 → Power Query (M) → Modèle en étoile & DAX → Power BI Desktop (5 pages)"],
            ["Date de remise", "Année universitaire 2026–2027 (selon calendrier communiqué par l'enseignante)"],
        ],
        col_widths_dxa=[2550, 6810],
        font_size_pt=8.8,
    )
    doc.add_page_break()

    # =========================================================================
    # SOMMAIRE (Hors corps principal)
    # =========================================================================
    doc.add_chapter_banner(
        "SOMMAIRE EXÉCUTIF",
        "Table des matières et périmètre méthodologique",
        "Structure conforme au cahier des charges ESEN 2026–2027 (corps principal : 15 à 20 pages)",
    )
    doc.add_table(
        ["Rubrique", "Contenu principal", "Périmètre"],
        [
            ["Résumé exécutif", "Synthèse de la démarche, chiffres 2025 réconciliés et arbitrages prioritaires", "Corps (p. 1)"],
            ["Introduction générale", "Contexte, formulation de la problématique, objectifs et périmètre technique", "Corps (p. 2)"],
            ["Chapitre 1 — Contexte & problème", "TunisPack Industries, organigramme, processus, catalogue produits/machines", "Corps"],
            ["Chapitre 2 — Analyse du SI", "Acteurs, flux F1–F6, architecture BI 4 couches, 4 familles de dysfonctionnements", "Corps"],
            ["Chapitre 3 — Données & méthodologie", "Simulation reproductible, règle 1-10-100, Power Query M, étoile et DAX", "Corps"],
            ["Chapitre 4 — Résultats & reporting", "Page 1 Synthèse Direction, Production/Qualité, Maintenance, Stocks/OTIF", "Corps"],
            ["Chapitre 5 — Recommandations", "Causes racines 6M, matrice Effort/Impact, ROI pédagogique et feuille de route PDCA", "Corps"],
            ["Conclusion & Bibliographie", "Réponse à la problématique, limites assumées, perspectives et références", "Corps"],
            ["Annexes A, B & C", "Captures Pages 2–5 du dashboard, détail des 15 articles, 10 fournisseurs et équipe", "Hors corps"],
        ],
        [2400, 5460, 1500],
        font_size_pt=8.7,
    )
    doc.add_box(
        "definition",
        "Note méthodologique sur l'assemblage Power BI (.pbix)",
        "Tous les composants sources (13 CSV sources, 6 tables nettoyées, scripts Power Query M complets, mesures DAX réconciliées, maquette interactive HTML et captures HD des 5 pages) sont livrés dans 03_Dashboard/ et 04_Donnees/. Microsoft Power BI Desktop n'étant pas disponible sous Linux, la procédure d'assemblage sous Windows (< 15 min) est détaillée dans 05_Documentation/Guide_Installation.pdf.",
    )
    doc.add_page_break()

    # =========================================================================
    # RÉSUMÉ EXÉCUTIF
    # =========================================================================
    doc.add_chapter_banner(
        "SYNTHÈSE DÉCISIONNELLE",
        "Résumé exécutif",
        "Audit des 5 services opérationnels et pilotage Power BI sur l'exercice simulé 2025",
    )
    doc.add_kpi_strip([
        ("Réalisation Plan", f"{fmt_dec(k['KPI01_Taux_atteinte_plan_pct']['valeur'])}\u00a0%", f"{fmt_int(k['KPI01_Taux_atteinte_plan_pct']['num'])} pcs · L2 92,75 %", P["blue"]),
        ("Conformité Lots", f"{fmt_dec(k['KPI03b_Taux_conformite_pct']['valeur'])}\u00a0%", f"Défauts {fmt_dec(k['KPI03_Taux_non_conformite_pct']['valeur'])}\u00a0% · P03 3,44 %", P["teal"]),
        ("Disponibilité Parc", f"{fmt_dec(k['KPI04_Disponibilite_machines_pct']['valeur'])}\u00a0%", f"M04 : {fmt_dec(m04['DisponibilitePct'])}\u00a0% (523,4\u00a0h)", P["orange"]),
        ("Service OTIF Achats", f"{fmt_dec(k['KPI09_OTIF_fournisseurs_pct']['valeur'])}\u00a0%", "2 ruptures · F04 : 44,7\u00a0%", P["red"]),
    ])
    doc.add_paragraph(
        "Dans le cadre du module Information and Digital Systems Management à l'ESEN Manouba (2026–2027), ce travail audite le système d'information (SI) d'une entreprise tunisienne fictive de plasturgie, TunisPack Industries (~80 salariés, 3 lignes de production, 8 machines, 6 produits finis, 15 articles en stock et 10 fournisseurs fictifs, exercice simulé 2025 en dinars tunisiens TND)."
    )
    doc.add_paragraph(
        "Dans le scénario initial, cinq services opérationnels (Production, Qualité, Maintenance, Stocks et Achats) consignent leurs activités dans des tableurs isolés. Ce cloisonnement engendre des fichiers parallèles (shadow IT), des ressaisies manuelles, des casses mixtes et une incapacité à relier les pannes machines aux rebuts et aux ruptures de stock. Pour y remédier dans le périmètre académique fixé, une chaîne décisionnelle fondée sur Power Query (M), un modèle dimensionnel en étoile et des mesures DAX normalisées a été implémentée et réconciliée sur 4\u00a0195 enregistrements bruts."
    )
    doc.add_box(
        "idee",
        "Constat central : les moyennes consolidées rassurent à tort",
        "Au niveau usine, la réalisation atteint 95,98\u00a0%, la conformité 97,94\u00a0% et la disponibilité 96,71\u00a0%, laissant croire que les cibles sont tenues. La désagrégation sur les 5 pages du tableau de bord isole pourtant trois goulots critiques : la souffleuse M04 (50,2\u00a0% des arrêts usine), la ligne L2 (92,75\u00a0% de réalisation, 3,79\u00a0% de rebut) et les fournisseurs F04/F07 responsables de deux ruptures fin décembre (A02 et A15).",
    )
    doc.add_bullet("Fiabilisation des données (KPI 10) : ", f"Power Query intercepte {k10['bloquantes']} erreurs bloquantes ({dt['doublons']} doublons exacts et {dt['invalides_bloquantes']} violations métier ou clés orphelines) et normalise {k10['mineures']} anomalies mineures ({dt['manquantes']} champs vides et {dt['format_casse']} formats/casses), portant la qualité de {fmt_dec(k10['qualite_avant_pct'])}\u00a0% à 100,00\u00a0% sur {fmt_int(k10['nettoyees'])} enregistrements valides.")
    doc.add_bullet("Performance atelier & maintenance : ", f"La productivité moyenne s'établit à {fmt_dec(k['KPI01b_Productivite_pcs_h']['valeur'], 1)} pièces/h ({fmt_int(k['KPI01_Taux_atteinte_plan_pct']['num'])} pièces), mais la machine M04 cumule {fmt_dec(m04['HeuresArretNonPlan'])}\u00a0h d'arrêt non planifié (disponibilité {fmt_dec(m04['DisponibilitePct'])}\u00a0%, MTTR {fmt_dec(m04['MTTRCorrectifHeures'])}\u00a0h), coïncidant avec la dérive estivale de L2.")
    doc.add_bullet("Chaîne amont stocks & achats : ", f"L'OTIF fournisseurs plafonne à {fmt_dec(k['KPI09_OTIF_fournisseurs_pct']['valeur'])}\u00a0% (cible >= 90\u00a0%) sous l'effet de F04 ({fmt_dec(f04['TauxOTIFPct'])}\u00a0%) et F07 ({fmt_dec(f07['TauxOTIFPct'])}\u00a0%), provoquant deux ruptures critiques au 31/12/2025 (A02 résine HDPE et A15 joints buse), tandis que A04/A06 immobilisent le BFR (rotation globale {fmt_dec(k['KPI07_Rotation_stock_valeur']['valeur'])} tours/an).")
    doc.add_bullet("Plan d'action hiérarchisé : ", "Cinq actions ordonnées selon Effort/Impact : verrouillage Excel + règles Power Query (M1), sécurisation A02/A15 + réallocation fournisseurs (M1–M2), préventif mensuel M04 (M3), standardisation moules L2 (M2–M4) et comité mensuel PDCA.")
    doc.add_page_break()

    # =========================================================================
    # INTRODUCTION GÉNÉRALE
    # =========================================================================
    doc.add_chapter_banner(
        "CADRAGE GÉNÉRAL",
        "Introduction générale",
        "Problématique, objectifs académiques, périmètre technique et organisation du rapport",
    )
    doc.add_paragraph(
        "La compétitivité d'une PME manufacturière dépend autant de la fiabilité de son parc machines que de la cohérence de son système d'information. Lorsque chaque service enregistre ses opérations dans des feuilles bureautiques autonomes, les responsables consacrent un temps considérable à réconcilier des chiffres divergents plutôt qu'à piloter les écarts. La direction peine alors à déterminer si un retard de livraison résulte d'une panne équipement, d'une hausse des rebuts ou d'une rupture de matière première."
    )
    doc.add_heading("Problématique et objectifs du projet", level=2)
    doc.add_box(
        "definition",
        "Problématique centrale retenue",
        "« Comment un système de pilotage décisionnel fondé sur des données cohérentes peut-il aider TunisPack Industries à suivre sa production, la qualité, la disponibilité des machines, les stocks et la fiabilité des fournisseurs, à repérer les écarts opérationnels et à prioriser des actions d'amélioration ? »",
    )
    doc.add_box(
        "objectif",
        "Objectif général & objectifs spécifiques",
        [
            "Objectif général : Concevoir et démontrer une démarche académique complète de Business Intelligence industrielle transformant des journaux multi-services simulés en indicateurs normalisés et en un tableau de bord exploitable.",
            "1. Modéliser le contexte fictif, les processus, les 6 flux SI et les 4 familles de dysfonctionnements (référentiel du cours).",
            "2. Construire un jeu de données reproductible (graine 20250101), définir un dictionnaire complet et automatiser le contrôle qualité sous Power Query.",
            "3. Concevoir un schéma dimensionnel en étoile préservant les grains distincts et implémenter 10+ KPI DAX avec dénominateurs explicites.",
            "4. Restituer les résultats sur 5 pages en thème clair, dépasser le biais des moyennes globales et prioriser un plan d'action PDCA mesurable.",
        ],
    )
    doc.add_heading("Périmètre technique et organisation du rapport", level=2)
    doc.add_paragraph(
        "Conformément aux consignes ESEN 2026–2027, l'architecture reste volontairement légère et centrée sur l'écosystème Microsoft Power BI : sources CSV UTF-8 et classeurs Excel, couche ETL Power Query (M), modèle en étoile et mesures DAX. Aucun serveur SQL externe, framework web applicatif ou modèle prédictif hors périmètre n'est introduit. Les données, seuils cibles et estimations financières sont explicitement déclarés synthétiques et pédagogiques."
    )
    doc.add_paragraph(
        "Le corps du rapport s'articule en cinq chapitres : le Chapitre 1 décrit TunisPack Industries, son parc et les décisions à soutenir ; le Chapitre 2 audite le SI existant, ses flux et ses dysfonctionnements ; le Chapitre 3 détaille la simulation, le contrôle qualité sous Power Query, le modèle en étoile et les formules DAX ; le Chapitre 4 restitue et interprète les résultats des cinq pages du tableau de bord ; le Chapitre 5 formalise les recommandations priorisées, le ROI indicatif et la conduite du changement PDCA, avant la conclusion générale et les références."
    )
    doc.add_page_break()

    # =========================================================================
    # CHAPITRE 1 — CONTEXTE ET PROBLÉMATIQUE
    # =========================================================================
    doc.add_chapter_banner(
        "CHAPITRE 1",
        "Présentation du contexte et problématique",
        "Étape 1 ESEN : organisation fictive, processus industriels, catalogue parc/produits et besoins de pilotage",
    )
    doc.add_heading("1.1 Présentation fictive de TunisPack Industries et hypothèses de cadrage", level=2)
    doc.add_paragraph(
        "TunisPack Industries est une entreprise industrielle tunisienne fictive de taille moyenne (~80 salariés), implantée par hypothèse pédagogique dans la zone industrielle de Ben Arous. Elle transforme des résines polymères (PET, HDPE, PP, PS, PEHD) en emballages alimentaires rigides et flacons pour boissons. L'exercice simulé couvre l'année civile 2025 (01/01/2025 au 31/12/2025) avec une valorisation en dinars tunisiens (TND)."
    )
    doc.add_image(os.path.join(VIS_DIR, "01_Organigramme_TunisPack.png"), "Figure 1 — Organigramme fonctionnel fictif de TunisPack Industries (~80 salariés, 5 services et cellule BI).", width_inches=6.2)
    doc.add_table(
        ["Dimension simulée", "Paramétrage retenu (cas fictif)", "Règle de cohérence appliquée"],
        [
            ["Lignes & Machines", "3 lignes (L1, L2, L3) et 8 machines (M01–M08)", "M04 (Souffleuse S1, 2016) modélise un équipement vieillissant"],
            ["Produits finis", "6 références (P01 à P06)", "Unité homogène « pièce » sur toute la production et la qualité"],
            ["Articles stockés", "15 références (A01 à A15) en 3 familles", "6 résines (kg), 4 additifs (kg/l), 5 consommables (roul./pcs/l)"],
            ["Fournisseurs", "10 partenaires fictifs (F01 à F10)", "Délais contractuels de 5 à 10 jours ; raisons sociales fictives"],
            ["Régime horaire", "2 postes × 8 h/jour ouvré (250 jours ouvrés)", "3\u00a0968 h d'ouverture planifiées/machine (31\u00a0744 h usine, arrêt août inclus)"],
        ],
        [1950, 3550, 3860],
        font_size_pt=8.0,
    )

    doc.add_heading("1.2 Cartographie des processus et référentiel produits / machines", level=2)
    doc.add_paragraph(
        "La chaîne de valeur opérationnelle relie cinq processus séquentiels (Achats, Stockage MP, Fabrication sur L1/L2/L3, Contrôle Qualité par échantillonnage sur ~50 % des lots, et Expédition) soutenus par le processus transverse Maintenance (Figure 2)."
    )
    doc.add_image(os.path.join(VIS_DIR, "02_Cartographie_Processus.png"), "Figure 2 — Cartographie des processus industriels et flux physiques/documentaires.", width_inches=6.0)

    prod_cat = [
        [pid, p["Référence"], p["LibelléProduit"], p["Catégorie"], p["LignePrincipale"], f"{float(p['SeuilQualitéCible'])*100:.1f}\u00a0%"]
        for pid, p in dim_prod.items()
    ]
    doc.add_table(["ID", "Référence", "Produit fini", "Catégorie", "Ligne", "Seuil qualité cible"], prod_cat, [650, 1450, 3150, 1800, 850, 1460], font_size_pt=7.8)
    mach_cat = [
        [m["MachineID"], m["LibelléMachine"], m["LigneID"], m["TypeMachine"], m["DateMiseEnService"]]
        for m in dim_mach
    ]
    doc.add_table(["ID", "Machine", "Ligne", "Type de procédé", "Mise en service"], mach_cat, [800, 2900, 800, 2900, 1960], font_size_pt=7.8)

    doc.add_heading("1.3 Problématique opérationnelle et six décisions managériales à soutenir", level=2)
    doc.add_paragraph(
        "Dans l'organisation initiale, les cinq services exploitent des classeurs séparés sans clé maître partagée ni fréquence de rapprochement. L'absence de vue transversale empêche de relier les écarts de rendement d'une ligne aux arrêts machines ou aux ruptures d'approvisionnement. La solution BI cible doit éclairer six décisions concrètes :"
    )
    doc.add_bullet("Atelier & Maintenance : ", "1) rééquilibrer la charge entre L1, L2 et L3 ; 2) cibler le préventif sur les équipements critiques (arrêts et MTTR) ; 3) standardiser les réglages moules sur les produits dépassant le seuil de rebut/défauts.")
    doc.add_bullet("Amont & Gouvernance : ", "4) recalibrer les seuils de stock et limiter les surstocks BFR ; 5) réallouer les commandes selon l'OTIF réel des fournisseurs ; 6) verrouiller les saisies Excel à la source.")
    doc.add_page_break()

    # =========================================================================
    # CHAPITRE 2 — ANALYSE DU SYSTÈME D'INFORMATION
    # =========================================================================
    doc.add_chapter_banner(
        "CHAPITRE 2",
        "Analyse du système d'information",
        "Étape 2 ESEN : acteurs, cartographie des 6 flux, architecture BI cible et audit des dysfonctionnements",
    )
    doc.add_heading("2.1 Acteurs, sources de données et cartographie des six flux", level=2)
    doc.add_paragraph(
        "En référence au Chapitre 1 du cours (quatre piliers du SI : technologie, personnes, processus, données), les données naissent dans cinq fichiers métier locaux avant d'être consolidées chaque semaine. La Figure 3 et les deux tableaux ci-dessous formalisent chaque acteur et les six flux incluant la boucle de rétroaction décisionnelle."
    )
    doc.add_image(os.path.join(VIS_DIR, "03_Flux_Information.png"), "Figure 3 — Cartographie des six flux d'information et boucle de rétroaction PDCA.", width_inches=6.2)
    doc.add_table(
        ["Acteur", "Service", "Données saisies / consultées", "Support / Outil", "Décision soutenue"],
        [
            ["Chef de ligne", "Production", "OF, poste, quantités planifiées/fabriquées/rebuts, heures", "Production.csv", "Ajuster cadences et postes"],
            ["Contrôleur qualité", "Qualité", "Lot inspecté, échantillon, défauts, cause, verdict", "Qualite.csv", "Libérer/bloquer lots, alerter régleurs"],
            ["Technicien maint.", "Maintenance", "Machine, type panne, durées arrêt/réparation, coût", "Maintenance.csv", "Planifier dépannages et préventif"],
            ["Magasinier", "Stocks", "Entrées, sorties atelier, ajustements, seuil", "Mouvements_Stock.csv", "Déclencher réapprovisionnements"],
            ["Acheteur", "Achats", "Commande, fournisseur, date promise, réception", "Commandes_Fournisseurs.csv", "Relancer retards, évaluer OTIF"],
            ["Analyste BI", "Pilotage", "Extraction 5 sources, règles Power Query, DAX", "Power Query / Power BI", "Garantir qualité KPI et actualiser"],
            ["Direction & Chefs", "Management", "Tableau de bord à 5 pages et alertes", "Power BI (5 pages)", "Arbitrer plans d'actions PDCA"],
        ],
        [1400, 1150, 2450, 2100, 2260],
        font_size_pt=7.8,
    )
    doc.add_table(
        ["Flux", "Émetteur → Récepteur", "Fréquence", "Contenu, contrôle et risque principal"],
        [
            ["F1 · Saisie terrain", "5 Services → Fichiers CSV locaux", "Quotidienne / Lot", "Saisie opérationnelle (risque : doublons, casse mixte, champs vides)"],
            ["F2 · Collecte", "Services → Dossier partagé 04_Donnees", "Hebdomadaire", "Dépôt des 5 CSV UTF-8 bruts consolidés pour traitement"],
            ["F3 · Préparation ETL", "Dossier partagé → Power Query (M)", "À l'actualisation", "Typage, trim, déduplication, jointures anti-orphelins et quarantaine"],
            ["F4 · Modélisation", "Power Query → Modèle en étoile DAX", "Automatique", "Chargement des 6 faits valides (4\u00a0167 lignes) reliés aux 6 dimensions"],
            ["F5 · Restitution", "Modèle BI → Pages Direction & Services", "Hebdo / Mensuelle", "5 pages en thème clair avec segments synchronisés et alertes"],
            ["F6 · Rétroaction PDCA", "Direction → Responsables de service", "Mensuelle", "Arbitrage des actions et correction des erreurs à la source"],
        ],
        [1500, 2200, 1400, 4260],
        font_size_pt=7.7,
    )

    doc.add_heading("2.2 Architecture du système décisionnel cible (4 couches)", level=2)
    doc.add_paragraph(
        "Pour supprimer les ressaisies sans déployer d'infrastructure lourde, l'architecture cible (Figure 4) isole la couche sources brutes de la couche préparation Power Query (staging avec chargement désactivé), puis charge un modèle en étoile alimentant cinq pages de restitution."
    )
    doc.add_image(os.path.join(VIS_DIR, "04_Architecture_BI.png"), "Figure 4 — Architecture décisionnelle en 4 couches retenue pour TunisPack Industries.", width_inches=6.1)

    doc.add_heading("2.3 Audit des dysfonctionnements (4 familles du cours) et conformité éthique", level=2)
    dysf_rows = [
        [badge_cell("1. SI contournés (Shadow IT)", "warn"), "Tableurs locaux parallèles ; écarts sorties magasin vs conso", "Pas de formulaire unique", "Aucune source de vérité", "Habitude Excel, rapidité locale"],
        [badge_cell("2. Mauvaise intégration", "bad"), "Aucun lien Achats → Stocks ; casses mixtes (l2, p03)", "Pas d'interface ni clé maître", "Référentiel non partagé", "Ressaisies manuelles répétées"],
        [badge_cell("3. Complexité perçue", "info"), "Consolidation manuelle lente ; unités mixtes (kg, l, pcs)", "Formats de dates locaux", "Procédure mensuelle floue", "Surcharge en clôture de mois"],
        [badge_cell("4. Défaut d'appropriation", "info"), "Champs vides (Poste, CauseDéfaut, CausePanne)", "Absence de contrôles saisie", "Pas de data owner désigné", "Utilité analytique non perçue"],
    ]
    doc.add_table(["Famille (Chapitre 4)", "Symptôme observable", "Cause Technique", "Cause Organisationnelle", "Cause Humaine"], dysf_rows, [1600, 2200, 1750, 1950, 1860], font_size_pt=7.7)
    doc.add_box(
        "idee",
        "Conformité éthique et réglementaire — Loi organique tunisienne n° 2004-63 (INPDP)",
        "En référence au Chapitre 3 du cours, aucune donnée nominative d'opérateur, de contrôleur ou de technicien n'est collectée ni notée. Tous les indicateurs restent strictement agrégés par ligne (L1–L3), machine (M01–M08) ou poste (Matin/Après-midi).",
    )
    doc.add_page_break()

    # =========================================================================
    # CHAPITRE 3 — DONNÉES ET MÉTHODOLOGIE
    # =========================================================================
    doc.add_chapter_banner(
        "CHAPITRE 3",
        "Données et méthodologie",
        "Étape 3 & 4 ESEN : simulation reproductible, modèle en étoile, contrôles Power Query (M) et spécification DAX",
    )
    doc.add_heading("3.1 Simulation reproductible, grains et modèle dimensionnel en étoile", level=2)
    doc.add_paragraph(
        "Le jeu de données synthétique est généré de manière déterministe (graine 20250101, documentée dans 04_Donnees/Documentation_Generation_Donnees.txt et Dictionnaire_Donnees.xlsx). Les six tables de faits possèdent des grains distincts (OF journalier, contrôle de lot, intervention maintenance, capacité mensuelle machine, mouvement de stock, ligne de commande fournisseur) : elles ne sont jamais fusionnées en table plate afin d'éviter toute duplication de sommes. Elles s'articulent autour de six dimensions partagées (Figures 5 et 6) avec relations 1 : * à filtre unidirectionnel (DIM_DATE marquée table de dates)."
    )
    doc.add_image(os.path.join(VIS_DIR, "05_Modele_Dimensionnel.png"), "Figure 5 — Modèle dimensionnel détaillant grains, clés primaires/étrangères et attributs.", width_inches=6.2)
    doc.add_image(os.path.join(VIS_DIR, "06_Modele_Donnees.png"), "Figure 6 — Schéma en étoile Power BI (6 dimensions partagées et 6 tables de faits).", width_inches=6.1)

    doc.add_heading("3.2 Audit de la qualité des données et préparation Power Query (Règle 1-10-100)", level=2)
    doc.add_paragraph(
        "En application de la règle 1-10-100 du Chapitre 6 (corriger à la source coûte 1, en ETL 10, en erreur décisionnelle 100), les requêtes Power Query (03_Dashboard/Power_Query_Scripts.txt) exécutent dix contrôles tracés sans jamais modifier silencieusement une valeur métier substantielle. Sur 4\u00a0195 lignes brutes, 28 erreurs bloquantes sont écartées en quarantaine (9 doublons exacts, 19 violations métier/orphelines) et 20 anomalies mineures sont normalisées (5 champs vides vers « Non renseigné », 15 casses/formats de dates)."
    )
    doc.add_code_block(
        "Extrait vérifié — Power Query (M) : nettoyage et quarantaine de FAIT_PRODUCTION (03_Dashboard/Power_Query_Scripts.txt)",
        [
            'NettoyageTextes = Table.TransformColumns(Types, {{"ProductionID", each Text.Upper(Text.Trim(_))},',
            '    {"ProduitID", each Text.Upper(Text.Trim(_))}, {"LigneID", each Text.Upper(Text.Trim(_))}}),',
            'SansDoublons    = Table.Distinct(NettoyageTextes, {"ProductionID"}),',
            'ReglesMetier    = Table.SelectRows(SansDoublons, each [QuantitéPlanifiée] > 0',
            '    and [QuantitéFabriquée] >= 0 and [QuantitéRebut] >= 0',
            '    and [QuantitéRebut] <= [QuantitéFabriquée] and [HeuresFonctionnement] >= 0)',
        ],
        accent=P["blue"],
    )
    doc.add_image(os.path.join(VIS_DIR, "09_Analyse_Qualite_Donnees.png"), "Figure 7 — Audit qualité : taux d'erreurs bloquantes par table et typologie des 48 anomalies.", width_inches=6.2)
    dq_rows = [
        [x["Table"], fmt_int(x["LignesBrutes"]), str(x["Doublons"]), str(x["ValeursManquantes"]), str(x["ValeursInvalides"]), str(x["NormalisationsFormat"]), fmt_int(x["LignesNettoyees"]), f"{fmt_dec(x['TauxQualiteAvantPct'])}\u00a0%", badge_cell("100,00\u00a0%", "ok")]
        for x in D["qualite_donnees_synthese"]
    ]
    dq_rows.append([
        badge_cell("TOTAL FAITS", "info"),
        badge_cell(fmt_int(k10["brutes"]), "info"),
        badge_cell(str(dt["doublons"]), "info"),
        badge_cell(str(dt["manquantes"]), "info"),
        badge_cell(str(dt["invalides_bloquantes"]), "info"),
        badge_cell(str(dt["format_casse"]), "info"),
        badge_cell(fmt_int(k10["nettoyees"]), "info"),
        badge_cell(f"{fmt_dec(k10['qualite_avant_pct'])}\u00a0%", "warn"),
        badge_cell("100,00\u00a0%", "ok"),
    ])
    doc.add_table(["Table", "Brutes", "Dbl.", "Manq.", "Inval.", "Fmt.", "Nettoyées", "Qual. Avant", "Qual. Après"], dq_rows, [2380, 760, 620, 680, 660, 660, 1120, 1240, 1240], font_size_pt=7.4)

    doc.add_heading("3.3 Catalogue des KPI, formules DAX et principe d'équilibre", level=2)
    doc.add_paragraph(
        "Chaque mesure DAX (03_Dashboard/DAX_Measures.txt) encapsule le ratio dans DIVIDE(numérateur, dénominateur, BLANK()) afin de renvoyer vide (et jamais 0\u00a0% trompeur) lorsque le dénominateur est nul. La Figure 8 et le tableau ci-dessous récapitulent les définitions, cibles pédagogiques et exclusions."
    )
    doc.add_code_block(
        "Extrait vérifié — Mesures DAX : gestion des exclusions et valorisation (03_Dashboard/DAX_Measures.txt)",
        [
            'Taux de réalisation = DIVIDE([Quantité fabriquée], [Quantité planifiée], BLANK())',
            'MTTR (heures) = DIVIDE(CALCULATE(SUM(FAIT_MAINTENANCE[HeuresRéparation]),',
            '    FAIT_MAINTENANCE[TypeIntervention]="Corrective", FAIT_MAINTENANCE[Statut]="Clôturée",',
            '    FAIT_MAINTENANCE[HeuresRéparation] > 0), [Nb pannes clôturées], BLANK())',
        ],
        accent=P["teal"],
    )
    doc.add_image(os.path.join(VIS_DIR, "07_Catalogue_KPI.png"), "Figure 8 — Synthèse visuelle des KPI en pourcentage : réalisé 2025 vs cibles pédagogiques.", width_inches=6.1)
    kpi_cat = [
        ["Production", "KPI 1 · Taux de réalisation", "SUM(Fabriquée) / SUM(Planifiée) × 100", badge_cell("95,98 % (>= 95 %)", "ok"), "Plans > 0 ; unité homogène pièce"],
        ["Production", "KPI 1b · Productivité", "SUM(Fabriquée) / SUM(HeuresFonct.)", badge_cell("3 029,6 pcs/h", "warn"), "Heures > 0 ; comparaison L1/L2/L3"],
        ["Production", "KPI 2 · Taux de rebut ligne", "SUM(Rebutée) / SUM(Fabriquée) × 100", badge_cell("2,62 % (<= 3,0 %)", "ok"), "Suivi atelier distinct du contrôle lot"],
        ["Qualité", "KPI 3 · Non-conformité", "SUM(Défectueuse) / SUM(Inspectée) × 100", badge_cell("2,06 % (<= 2,5 %)", "ok"), "Quantité inspectée > 0 sur 615 lots"],
        ["Qualité", "KPI 3b · Conformité", "(Inspectée - Défectueuse) / Inspectée", badge_cell("97,94 % (>= 97,5 %)", "ok"), "Complément strict à 100 % du KPI 3"],
        ["Maintenance", "KPI 4 · Disponibilité", "(OuverturePlan - Arrêt) / OuverturePlan", badge_cell("96,71 % (>= 90 %)", "ok"), "Base fiable Calendrier (31\u00a0744 h)"],
        ["Maintenance", "KPI 5 · MTTR correctif", "SUM(Réparation clôturée) / Nb clôturées", badge_cell("3,96 h (<= 4,0 h)", "ok"), "Exclut les 2 pannes « En cours » fin 2025"],
        ["Stocks", "KPI 6 · Rotation stocks", "Conso annuelle TND / Stock moyen TND", badge_cell("2,56 tours/an", "warn"), "Valorisation TND (évite d'additionner kg/l/pcs)"],
        ["Stocks", "KPI 7 · Sous seuil / Ruptures", "COUNT(Clôture <= 0) et Clôture < Seuil", badge_cell("2 / 15 (13,3 %)", "bad"), "Photographie exacte au 31/12/2025"],
        ["Achats", "KPI 8 & 9 · Ponctualité / OTIF", "Complètes <= Promesse / Échues", badge_cell("79,90 % / 79,71 %", "bad"), "Exclut 12 annulées et 3 non échues (janv. 26)"],
        ["Données", "KPI 10 · Qualité données", "(Brutes - Bloquantes) / Brutes × 100", badge_cell("99,33 % → 100 %", "ok"), "28 bloquantes écartées sous Power Query"],
    ]
    doc.add_table(["Service", "KPI", "Formule DAX normalisée", "2025 (Cible)", "Règle de dénominateur & exclusions"], kpi_cat, [1050, 1900, 2300, 1500, 2610], font_size_pt=7.6)
    doc.add_box(
        "idee",
        "Principe de mesure équilibrée (Chapitre 3, Partie 6)",
        "Afin d'éviter l'effet Goodhart (optimiser la cadence au détriment de la qualité), chaque indicateur de volume ou de rapidité est apparié à un indicateur de maîtrise : Productivité <-> Taux de défauts ; MTTR <-> Disponibilité ; Rotation stock <-> Ruptures.",
    )
    doc.add_page_break()

    # =========================================================================
    # CHAPITRE 4 — RÉSULTATS ET REPORTING
    # =========================================================================
    doc.add_chapter_banner(
        "CHAPITRE 4",
        "Résultats et reporting",
        "Étape 5 & 6 ESEN : restitution des 5 pages Power BI, désagrégation des écarts et lecture croisée",
    )
    doc.add_heading("4.1 Tableau de bord Power BI : Synthèse Direction (Page 1)", level=2)
    doc.add_paragraph(
        "Le tableau de bord en thème clair comporte cinq pages interconnectées par des segments synchronisés (Exercice, Ligne, Produit, Machine, Fournisseur) : Synthèse Direction, Production & Qualité, Maintenance & Machines, Stocks & Approvisionnement, et Qualité des Données & Décisions. La Page 1 (Figure 9) confronte immédiatement les six KPI exécutifs à la courbe mensuelle et aux alertes locales (les Pages 2 à 5 figurent en Annexe A)."
    )
    doc.add_image(os.path.join(DASH_DIR, "Dashboard_Page1_Synthese_Direction.png"), "Figure 9 — Tableau de bord Power BI (Thème Clair) : Page 1 — Synthèse Direction.", width_inches=6.3)

    doc.add_heading("4.2 Résultats Production et Qualité", level=2)
    doc.add_paragraph(
        f"Sur les 1\u00a0239 ordres valides de 2025, TunisPack produit {fmt_int(k['KPI01_Taux_atteinte_plan_pct']['num'])} pièces pour {fmt_int(k['KPI01_Taux_atteinte_plan_pct']['den'])} planifiées (95,98\u00a0% ; productivité 3\u00a0029,6 pcs/h). La Figure 10 révèle cependant une fracture entre lignes : L1 ({fmt_dec(l1['atteinte_pct'])}\u00a0%, {fmt_dec(l1['productivite_pcs_h'], 0)} pcs/h) et L3 ({fmt_dec(l3['atteinte_pct'])}\u00a0%, {fmt_dec(l3['productivite_pcs_h'], 0)} pcs/h) dépassent la cible, alors que L2 (Injection/Soufflage) décroche à {fmt_dec(l2['atteinte_pct'])}\u00a0% ({fmt_dec(l2['productivite_pcs_h'], 0)} pcs/h) avec quatre mois consécutifs sous 95\u00a0% de juin à septembre (creux de 94,20\u00a0% en septembre)."
    )
    doc.add_image(os.path.join(VIS_DIR, "08a_Perf_Production.png"), "Figure 10 — Performance Production : volumes mensuels et réalisation/productivité par ligne.", width_inches=6.2)

    prod_tbl = []
    for pid, p in dim_prod.items():
        pr = D["production_par_produit"][pid]
        qu = D["qualite_par_produit"][pid]
        real_cell = badge_cell(f"{fmt_dec(pr['atteinte_pct'])}\u00a0%", "bad" if pr["atteinte_pct"] < 95 else "ok")
        nc_cell = badge_cell(f"{fmt_dec(qu['nc_pct'])}\u00a0%", "bad" if qu["nc_pct"] > 2.5 else "ok")
        prod_tbl.append([
            f"{pid} ({p['LignePrincipale']})", p["LibelléProduit"], fmt_int(pr["plan"]), fmt_int(pr["fab"]),
            real_cell, f"{fmt_dec(pr['productivite_pcs_h'], 0)}/h", f"{fmt_dec(pr['rebut_pct'])}\u00a0%", nc_cell,
        ])
    doc.add_table(["Produit", "Libellé", "Planifié", "Fabriqué", "Réal.", "Product.", "Rebut", "Défauts"], prod_tbl, [950, 2250, 1150, 1150, 900, 960, 1000, 1000], font_size_pt=7.7)

    doc.add_paragraph(
        f"En Qualité, 1\u00a0908\u00a0238 pièces ont été inspectées sur 615 lots, recensant 39\u00a0249 défauts (2,06\u00a0% de non-conformité ; 97,94\u00a0% de conformité). Le rebut déclaré en ligne s'élève à 726\u00a0040 pièces (2,62\u00a0%), concentré à 44,3\u00a0% sur L2 ({fmt_dec(l2['rebut_pct'])}\u00a0%). Les produits de L2 franchissent le seuil critique de 2,5\u00a0% : P03 Flacon HDPE (3,44\u00a0%) et P01 Bouteille PET 1,5 L (3,05\u00a0%). Le diagramme de Pareto (Figure 11) établit que trois causes expliquent 78,9\u00a0% des défauts : bavure de moulage (37,4\u00a0%), épaisseur irrégulière (26,7\u00a0%) et déformation thermique (14,8\u00a0%)."
    )
    doc.add_image(os.path.join(VIS_DIR, "08b_Perf_Qualite.png"), "Figure 11 — Qualité : rebuts ligne vs défauts au contrôle par produit et Pareto des causes.", width_inches=6.2)

    doc.add_heading("4.3 Résultats Maintenance et Machines", level=2)
    doc.add_paragraph(
        f"Les {mt['nb_total_nettoye']} interventions valides ({mt['nb_correctives']} correctives, {mt['nb_preventives']} préventives) totalisent 1\u00a0042,89\u00a0h d'arrêt non planifié sur 31\u00a0744\u00a0h d'ouverture (disponibilité usine 96,71\u00a0%), un MTTR de 3,96\u00a0h ({k['KPI05_MTTR_correctif_heures']['nb_cloturees_corr']} pannes clôturées ; 2 en cours fin décembre) et un coût simulé de {fmt_dec(mt['cout_total_tnd'])}\u00a0TND. La Figure 12 et le tableau ci-dessous isolent un hyper-goulot sur la souffleuse M04 : 61 pannes, 523,38\u00a0h d'arrêt (50,2\u00a0% du parc), disponibilité de 86,81\u00a0%, MTTR de 6,21\u00a0h et 105\u00a0751\u00a0TND, culminant en juillet (176,8\u00a0h) et août (162,7\u00a0h)."
    )
    doc.add_image(os.path.join(VIS_DIR, "08c_Perf_Maintenance.png"), "Figure 12 — Maintenance : concentration des arrêts sur M04 et pic saisonnier estival.", width_inches=6.2)
    mach_tbl = []
    for mid, m in sorted(D["maintenance_par_machine"].items(), key=lambda kv: kv[1]["HeuresArretNonPlan"], reverse=True):
        disp_cell = badge_cell(f"{fmt_dec(m['DisponibilitePct'])}\u00a0%", "bad" if m["DisponibilitePct"] < 90 else "ok")
        mttr_cell = badge_cell(f"{fmt_dec(m['MTTRCorrectifHeures'])}\u00a0h", "bad" if m["MTTRCorrectifHeures"] > 4.0 else "ok")
        mach_tbl.append([
            mid, m["LibelléMachine"], m["LigneID"], str(m["NbIncidentsCorrectifs"]),
            f"{fmt_dec(m['HeuresArretNonPlan'], 1)}\u00a0h", disp_cell, mttr_cell, f"{fmt_dec(m['CoutTotalTND'], 0)}\u00a0TND",
        ])
    doc.add_table(["ID", "Machine", "Ligne", "Pannes", "Arrêts", "Dispo.", "MTTR", "Coût simulé"], mach_tbl, [650, 2400, 700, 800, 1050, 1100, 1000, 1660], font_size_pt=7.7)

    doc.add_heading("4.4 Résultats Stocks, Fournisseurs et lecture croisée", level=2)
    doc.add_paragraph(
        f"Au 31/12/2025, la valeur de clôture s'élève à {fmt_dec(k['KPI06_Couverture_sous_seuil_pct']['val_stock_cloture_tnd'])}\u00a0TND (stock moyen {fmt_dec(k['KPI07_Rotation_stock_valeur']['stock_moy_tnd'])}\u00a0TND, rotation {fmt_dec(k['KPI07_Rotation_stock_valeur']['valeur'])} tours/an). Deux articles sur 15 (13,33\u00a0%) sont en rupture totale (stock = 0) : A02 Résine HDPE (rotation 6,72) et A15 Joint haute pression buse (rotation 9,12), alors que A06 rPET (0,94 tour/an) et A04 PS choc (1,36 tour/an) immobilisent la trésorerie."
    )
    doc.add_image(os.path.join(VIS_DIR, "08d_Perf_Stocks_Fournisseurs.png"), "Figure 13 — Couverture stock au 31/12/2025 et service fournisseur OTIF sur 414 lignes échues.", width_inches=6.2)
    doc.add_paragraph(
        f"Côté achats, sur 429 lignes nettoyées (12 annulées, 3 promesses janvier 2026), 330 des 414 lignes échues sont reçues complètes à temps : ponctualité {fmt_dec(k['KPI08_Ponctualite_commandes_pct']['valeur'])}\u00a0% (330/413), OTIF global {fmt_dec(k['KPI09_OTIF_fournisseurs_pct']['valeur'])}\u00a0% (cible >= 90\u00a0%), complétude 98,45\u00a0%. Deux fournisseurs déstabilisent l'amont : F04 Sfax Résines & Dérivés ({fmt_dec(f04['TauxOTIFPct'])}\u00a0% OTIF, fournisseur de A02) et F07 Méditerranée Additifs ({fmt_dec(f07['TauxOTIFPct'])}\u00a0% OTIF, fournisseur de A07 et A15)."
    )
    doc.add_box(
        "attention",
        "Prudence analytique : corrélation n'est pas causalité démontrée",
        "La concomitance estivale entre la chaleur ambiante, les pannes de M04 (2016) et les défauts thermiques de L2 constitue une corrélation forte, non une preuve causale définitive. Un audit mécanique et métrologique terrain devra valider ces hypothèses avant tout investissement réel.",
    )
    doc.add_page_break()

    # =========================================================================
    # CHAPITRE 5 — RECOMMANDATIONS
    # =========================================================================
    doc.add_chapter_banner(
        "CHAPITRE 5",
        "Recommandations et plan d'action",
        "Étape 7 ESEN : causes racines 6M, matrice Effort/Impact, estimation financière pédagogique et feuille de route PDCA",
    )
    doc.add_heading("5.1 Analyse des causes racines et matrice de priorisation", level=2)
    doc.add_paragraph(
        "En mobilisant le diagramme d'Ishikawa (6M) et les 5 Pourquoi (Chapitre 6), les dérives mesurées s'expliquent par trois facteurs actionnables : permissivité des fichiers de saisie, vulnérabilité mono-fournisseur sur A02/A15 et sous-maintenance préventive sur M04. La Figure 14 et le tableau suivant ordonnent cinq actions concrètes."
    )
    doc.add_image(os.path.join(VIS_DIR, "10_Matrice_Priorisation.png"), "Figure 14 — Matrice de priorisation Effort / Impact des cinq recommandations TunisPack.", width_inches=5.7)

    rec_tbl = [
        [badge_cell("P1 · Quick Win", "ok"), "Qualité brute 99,33 % (28 bloq., 20 min.)", "Listes contrôlées Excel, dates ISO, champs obligatoires + règles Power Query R01–R08", "Analyste BI & Services (M1)", "0 err. bloquante ; fiabilité KPI", "Qualité = 100 %"],
        [badge_cell("P1 · Urgent", "bad"), "Ruptures A02/A15 ; OTIF F04 (44,7 %) & F07 (53,3 %)", "Rehausser stock sécurité A02/A15 ; réallouer 40 % achats vers F01/F03/F06 ; revue hebdo", "Achats & Magasinier (M1–M2)", "0 rupture ; OTIF >= 90 %", "Ruptures = 0 ; OTIF >= 90 %"],
        [badge_cell("P2 · Structurant", "warn"), "M04 = 523,4 h arrêt (50,2 %), Dispo 86,81 %, MTTR 6,21 h", "Préventif mensuel M04 (hydraulique/refroidissement) + dotation dédiée joints A15", "Maintenance (M3)", "Dispo M04 >= 92 % ; reprise L2", "Dispo >= 92 % ; MTTR <= 4 h"],
        [badge_cell("P2 · Qualité", "warn"), "Rebut L2 = 3,79 % ; 78,9 % défauts sur 3 causes", "Standardiser T°/pression moules P01/P03 et contrôle 1ère pièce systématique", "Qualité & Chef L2 (M2–M4)", "Rebut L2 <= 2,8 % ; NC <= 2,5 %", "Défauts <= 2,5 %"],
        [badge_cell("P3 · Pilotage", "info"), "Surstockage A04/A06 ; biais des moyennes globales", "Réajuster plafonds A04/A06 ; nommer 1 data owner/service et comité PDCA (loi 2004-63)", "Direction & Chefs (M3–M6)", "Libération BFR ; adoption BI", "Rot. 4–6 /an ; adopt. >= 90 %"],
    ]
    doc.add_table(["Priorité", "Constat mesuré", "Action, ressources & risque", "Resp. / Délai", "Bénéfice attendu", "KPI cible"], rec_tbl, [1180, 1620, 2380, 1240, 1460, 1480], font_size_pt=7.4)

    doc.add_heading("5.2 Estimation financière indicative et conduite du changement PDCA", level=2)
    doc.add_table(
        ["Poste financier (Hypothèse pédagogique)", "Montant simulé", "Hypothèse retenue & risque associé"],
        [
            ["Investissement initial (Année 0)", "38\u00a0500 TND", "Gabarits/formation (3\u00a0500) + révision M04 & kit A15 (28\u00a0000) + outillage L2 (7\u00a0000)"],
            ["Coût annuel récurrent", "6\u00a0000 TND / an", "Pièces d'usure et main-d'œuvre préventive mensuelle M04"],
            ["Gains bruts annuels estimés", "65\u00a0500 TND / an", "Baisse simulée de 45 % des arrêts M04 (~47\u00a0500) + réduction rebuts L2 (~18\u00a0000)"],
            [badge_cell("Gain net / Payback / ROI 3 ans / VAN 10 %", "ok"), badge_cell("59\u00a0500 TND / 0,65 an / 363,6 %", "ok"), "VAN +109\u00a0471 TND — chiffrage illustratif à valider par pilote réel"],
        ],
        [2950, 2000, 4410],
        font_size_pt=7.9,
    )
    doc.add_paragraph(
        "Pour prévenir la résistance au changement et le contournement des saisies, la feuille de route suit les quatre temps du cycle PDCA (Planifier, Déployer, Contrôler, Ajuster) sur six mois :"
    )
    doc.add_table(
        ["Étape PDCA (Chapitre 6)", "Horizon", "Action de conduite du changement", "Critère de validation"],
        [
            ["1. Planifier & Sensibiliser", "Mois 1", "Restituer l'audit SI et démontrer les pertes cachées M04/L2/A02", "Validation Direction & chefs de service"],
            ["2. Standardiser (Quick Wins)", "Mois 1–2", "Verrouiller les modèles Excel et désigner 1 data owner par service", "0 erreur bloquante Power Query"],
            ["3. Former par l'usage", "Mois 2", "Ateliers pratiques de 45 min sur Power BI et lecture des 5 pages", ">= 90 % d'utilisateurs autonomes"],
            ["4. Déployer & Vérifier", "Mois 2–4", "Préventif mensuel M04, réglages L2 et réallocation 40 % F04/F07", "Dispo M04 >= 92 % ; OTIF >= 90 % ; 0 rupture"],
            ["5. Ajuster & Pérenniser", "Mois 3–6", "Comité mensuel PDCA sans notation individuelle (loi 2004-63)", "Revue des cibles 2026"],
        ],
        [1850, 1000, 3850, 2660],
        font_size_pt=7.7,
    )
    doc.add_box(
        "idee",
        "Risques d'exécution, contraintes et garde-fous de pilotage",
        [
            "• Effet Goodhart et qualité : toute hausse de cadence sur L2 reste arbitrée face au taux de défauts (<= 2,5 %) ; aucun indicateur de volume n'est suivi isolément.",
            "• Risque mono-fournisseur : durant la réallocation 40 % depuis F04/F07 vers F01/F03/F06, maintenir un suivi hebdomadaire des commandes échues pour éviter une tension transitoire sur A02 et A15.",
            "• Contrainte humaine : désigner formellement un data owner par service avant la mise en production des gabarits Excel afin d'éviter le retour aux tableurs parallèles (shadow IT).",
        ],
    )
    doc.add_page_break()

    # =========================================================================
    # CONCLUSION GÉNÉRALE & BIBLIOGRAPHIE
    # =========================================================================
    doc.add_chapter_banner(
        "CLÔTURE",
        "Conclusion générale et références",
        "Réponse à la problématique, limites méthodologiques assumées et perspectives",
    )
    doc.add_heading("Conclusion générale", level=2)
    doc.add_paragraph(
        "Ce projet démontre qu'une chaîne décisionnelle rigoureuse — associant préparation automatisée Power Query, modèle en étoile à grains séparés et mesures DAX sécurisées — permet de transformer cinq journaux de service cloisonnés en un pilotage industriel fiable. L'audit qualité écarte 28 erreurs bloquantes sur 4\u00a0195 lignes brutes (portant la qualité des données à 100,00\u00a0%) tout en préservant l'homogénéité des dénominateurs et des unités."
    )
    doc.add_paragraph(
        "Sur le plan décisionnel, le principal enseignement est le dépassement des moyennes agrégées : derrière une réalisation globale de 95,98\u00a0% et une disponibilité de 96,71\u00a0%, le reporting à cinq pages isole la dérive de la souffleuse M04 (523,38\u00a0h d'arrêt, 86,81\u00a0% de disponibilité), le décrochage de la ligne L2 (92,75\u00a0% de réalisation, 3,79\u00a0% de rebut), trois causes concentrant 78,9\u00a0% des défauts qualité, ainsi que la fragilité OTIF de F04 (44,68\u00a0%) et F07 (53,33\u00a0%) à l'origine de deux ruptures fin décembre (A02 et A15)."
    )
    doc.add_box(
        "attention",
        "Limites méthodologiques et perspectives",
        [
            "1. Données synthétiques : les volumes, pannes, tarifs fournisseurs et estimations de ROI reposent sur une simulation déterministe (graine 20250101) et des cibles pédagogiques.",
            "2. Granularité simplifiée des réceptions : chaque ligne de commande fournisseur modélise une réception finale unique (sans table d'événements de livraisons partielles multiples).",
            "3. Environnement technique : le kit complet (scripts M, DAX, données, maquette HTML et captures HD) a été validé sous Linux ; l'assemblage final en fichier binaire .pbix s'exécute sous Windows Power BI Desktop via 05_Documentation/Guide_Installation.pdf.",
            "Perspective : déployer un pilote PDCA de trois mois sur L2/M04 pour confronter ces leviers aux mesures terrain réelles.",
        ],
    )

    doc.add_heading("Références bibliographiques", level=2)
    doc.add_bullet("ESEN Manouba (2026) — ", "Cahier des charges Projets finaux, Information and Digital Systems Management, Année universitaire 2026–2027.")
    doc.add_bullet("Jlassi, I. (2026–2027) — ", "Supports de cours : Chapitres 1 (SI), 2 (Qualité des données), 3 & Partie 6 (Mesure équilibrée), 4 (Dysfonctionnements) et 6 (Amélioration/PDCA), ESEN Manouba.")
    doc.add_bullet("République Tunisienne (2004) — ", "Loi organique n° 2004-63 du 27 juillet 2004 relative à la protection des données à caractère personnel (INPDP).")
    doc.add_bullet("Microsoft Learn (2025) — ", "Documentation Power Query (langage M), modélisation en étoile dans Power BI et référence DAX (DIVIDE, CALCULATE, SUMX).")
    doc.add_bullet("Dépôt TunisPack (2025) — ", "Jeux synthétiques (04_Donnees/, graine 20250101), dictionnaire (Dictionnaire_Donnees.xlsx) et audit qualité (Audit_Qualite_Donnees.xlsx).")
    doc.add_page_break()

    # =========================================================================
    # ANNEXES (Hors volume principal)
    # =========================================================================
    doc.add_chapter_banner(
        "ANNEXES (HORS CORPS PRINCIPAL)",
        "Captures complémentaires, état des stocks, fournisseurs et contributions",
        "Documents de vérification et traçabilité exhaustive de l'exercice simulé 2025",
    )
    doc.add_heading("Annexe A — Captures du Tableau de Bord Power BI (Pages 2 à 5)", level=2)
    doc.add_image(os.path.join(DASH_DIR, "Dashboard_Page2_Production_Qualite.png"), "Annexe A1 — Page 2 : Production & Qualité (Thème Clair).", width_inches=5.35)
    doc.add_image(os.path.join(DASH_DIR, "Dashboard_Page3_Maintenance_Machines.png"), "Annexe A2 — Page 3 : Maintenance & Machines (Thème Clair).", width_inches=5.35)
    doc.add_image(os.path.join(DASH_DIR, "Dashboard_Page4_Stocks_Approvisionnement.png"), "Annexe A3 — Page 4 : Stocks & Approvisionnement (Thème Clair).", width_inches=5.35)
    doc.add_image(os.path.join(DASH_DIR, "Dashboard_Page5_Qualite_Decisions.png"), "Annexe A4 — Page 5 : Qualité des Données & Décisions (Thème Clair).", width_inches=5.35)

    doc.add_heading("Annexe B — État détaillé des 15 articles en stock au 31/12/2025", level=2)
    art_rows = []
    for aid, a in D["stock_par_article"].items():
        if a["EnRupture"]:
            st = badge_cell("RUPTURE", "bad")
        elif a["SousSeuil"]:
            st = badge_cell("Sous seuil", "warn")
        elif a["Surstock"]:
            st = badge_cell("Surstock", "info")
        else:
            st = badge_cell("Conforme", "ok")
        art_rows.append([aid, a["LibelléArticle"], a["UnitéStock"], fmt_dec(a["StockCloture"], 0), fmt_dec(a["SeuilRéappro"], 0), fmt_dec(a["RotationAnnuelle"], 2), st])
    doc.add_table(["Code", "Article", "Unité", "Clôture", "Seuil", "Rot./an", "Statut"], art_rows, [750, 3200, 900, 1250, 1000, 1000, 1260], font_size_pt=7.7)

    doc.add_heading("Annexe C — Performance des 10 fournisseurs fictifs & Contributions du groupe", level=2)
    f_rows = []
    for fid, f in D["fournisseurs_perf"].items():
        otif_st = "bad" if f["TauxOTIFPct"] < 80 else ("warn" if f["TauxOTIFPct"] < 90 else "ok")
        f_rows.append([fid, f["NomFournisseurFictif"], f["CatégorieAchat"], str(f["LignesEchues"]), str(f["LignesOTIF"]), str(f["LignesPartielles"]), str(f["LignesEnRetard"]), badge_cell(f"{fmt_dec(f['TauxOTIFPct'])}\u00a0%", otif_st)])
    doc.add_table(["ID", "Fournisseur fictif", "Catégorie", "Échues", "OTIF", "Part.", "Retard", "OTIF %"], f_rows, [620, 2700, 1730, 880, 700, 700, 840, 1190], font_size_pt=7.7)
    doc.add_table(
        ["Membre du groupe", "Rôle et livrables vérifiés", "Oral (15 min)"],
        [
            ["Med Aziz Tabakh", "Cadrage, contexte, analyse SI & flux (Ch. 1–2), scripts Power Query M, architecture BI et documentation.", "5 min (Diapos 1–5)"],
            ["Wissal Jaafer", "Dictionnaire, audit qualité (KPI 10, Ch. 3), modèle en étoile, mesures DAX et réconciliation KPI.", "5 min (Diapos 6–10)"],
            ["Ikbel Matmati", "Design Thème Clair du dashboard 5 pages, analyse résultats (Ch. 4), recommandations (Ch. 5) et slides.", "5 min (Diapos 11–15)"],
        ],
        [1850, 5510, 2000],
        font_size_pt=7.9,
    )

    doc.save(OUT_DOCX)
    compile_pdf()


if __name__ == "__main__":
    main()
