#!/usr/bin/env python3
"""
Génère le rapport final ESEN (01_Rapport/Rapport_TunisPack_Final.docx)
STRICTEMENT EN THÈME CLAIR (#FFFFFF / #F8FAFC / #DBEAFE / #2563EB / #172B4D),
100 % en français, intégrant les 10 schémas/visualisations Light Theme et
les chiffres réconciliés de 04_Donnees/Resume_metriques_reconciliees.json.
Cible stricte : 15 à 20 pages de contenu principal (hors garde, sommaire, annexes).
"""

import csv
import json
import os
import sys

BASE = "/home/tbk/Projects/tunisPack/TunisPack_BI"
JSON_PATH = os.path.join(BASE, "04_Donnees", "Resume_metriques_reconciliees.json")
VIS_DIR = os.path.join(BASE, "05_Documentation", "Visuels_Light")
DASH_DIR = os.path.join(BASE, "03_Dashboard")
DIM_DIR = os.path.join(BASE, "04_Donnees", "CSV_Sources", "Dimensions")
OUT_DOCX = os.path.join(BASE, "01_Rapport", "Rapport_TunisPack_Final.docx")

sys.path.insert(0, os.path.join(BASE, "01_Rapport"))
from docx_helper_light import DocxLightBuilder

with open(JSON_PATH, "r", encoding="utf-8") as f:
    D = json.load(f)


def load_csv(path):
    with open(path, "r", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def fmt_int(v):
    return f"{int(round(v)):,}".replace(",", " ")


def fmt_dec(v, d=2):
    return f"{v:,.{d}f}".replace(",", " ").replace(".", ",")


def main():
    doc = DocxLightBuilder(
        header_text="TunisPack Industries (Cas fictif — données simulées 2025) | Groupe TunisPack",
        footer_text="ESEN Manouba · Information and Digital Systems Management · 2026–2027"
    )

    k = D["kpi"]
    k10 = k["KPI10_Taux_erreurs_donnees_avant_pct"]
    dt = k10["detail_types"]
    dim_prod = {r["ProduitID"]: r for r in load_csv(os.path.join(DIM_DIR, "DIM_PRODUIT.csv"))}
    dim_mach = load_csv(os.path.join(DIM_DIR, "DIM_MACHINE.csv"))

    # =========================================================================
    # PAGE DE GARDE (Thème Clair strict — Hors pagination de contenu)
    # =========================================================================
    doc.add_cover_block([
        ("RÉPUBLIQUE TUNISIENNE — MINISTÈRE DE L'ENSEIGNEMENT SUPÉRIEUR ET DE LA RECHERCHE SCIENTIFIQUE", 9.5, True, "64748B", 35),
        ("ÉCOLE SUPÉRIEURE D'ÉCONOMIE NUMÉRIQUE (ESEN MANOUBA)", 12.5, True, "172B4D", 140),
        ("Information and Digital Systems Management · Année universitaire 2026–2027", 12, True, "2563EB", 180),
        ("PROJET FINAL — RAPPORT D'ANALYSE ET DE PILOTAGE DÉCISIONNEL", 13, True, "D97706", 90),
        ("Système d'information pour le pilotage d'une entreprise industrielle : Cas TunisPack Industries", 20, True, "172B4D", 130),
        ("Audit des systèmes de production, qualité, maintenance, stocks et fournisseurs, diagnostic des dysfonctionnements et solution de reporting Power BI", 10.5, False, "64748B", 160),
    ])
    doc.add_image(os.path.join(VIS_DIR, "00_Illustration_Couverture.png"), "", width_inches=6.3)
    doc.add_cover_block([
        ("CAS FICTIF — DONNÉES SIMULÉES À DES FINS PÉDAGOGIQUES — EXERCICE 2025", 9.5, True, "DC2626", 150),
    ])
    doc.add_table(
        ["Information", "Détail"],
        [
            ["Organisation étudiée", "TunisPack Industries (entreprise fictive de plasturgie, Ben Arous)"],
            ["Nom du groupe", "Groupe TunisPack (3 membres)"],
            ["Membres du groupe", "Med Aziz Tabakh · Wissal Jaafer · Ikbel Matmati"],
            ["Enseignante encadrante", "Ibtihel Jlassi"],
            ["Chaîne technique", "CSV UTF-8 / Excel → Power Query (M) → Modèle en étoile & DAX → Power BI Desktop (kit + captures)"],
            ["Date de remise", "[À compléter selon calendrier communiqué en classe]"],
        ],
        col_widths_dxa=[2600, 6760],
        font_size_pt=9.2,
    )
    doc.add_page_break()

    # =========================================================================
    # SOMMAIRE (Hors pagination de contenu)
    # =========================================================================
    doc.add_heading("Table des matières", level=1)
    sommaire_rows = [
        ["Résumé exécutif", "Synthèse de la démarche, chiffres 2025 réconciliés et arbitrages prioritaires"],
        ["Introduction générale", "Contexte, formulation de la problématique, objectifs et périmètre technique"],
        ["Chapitre 1 — Présentation du contexte et problématique", "TunisPack Industries, organigramme, cartographie des processus et cinq services"],
        ["Chapitre 2 — Analyse du système d'information", "Acteurs, flux d'information, architecture BI, 4 familles de dysfonctionnements"],
        ["Chapitre 3 — Données et méthodologie", "Simulation reproductible, audit qualité (KPI 10), modèle en étoile et catalogue KPI"],
        ["Chapitre 4 — Résultats et reporting", "Restitution des 5 pages Power BI, analyse détaillée et lecture croisée"],
        ["Chapitre 5 — Recommandations", "Causes racines, matrice d'actions priorisées, ROI pédagogique et cycle PDCA"],
        ["Conclusion générale", "Réponse à la problématique, limites méthodologiques et perspectives"],
        ["Bibliographie", "Cahier des charges ESEN, supports de cours et documentation technique"],
        ["Annexes (hors volume)", "Détail stocks/fournisseurs, captures complémentaires du dashboard, contributions"],
    ]
    doc.add_table(["Rubrique", "Contenu principal"], sommaire_rows, [3400, 5960], font_size_pt=9.2)
    doc.add_callout(
        "Transparence méthodologique — Données simulées",
        "TunisPack Industries est une entreprise fictive et l'ensemble des données (01/01/2025 au 31/12/2025, montants en TND) a été généré de façon déterministe (graine 20250101). Tous les seuils cibles, coûts de maintenance et estimations financières constituent des hypothèses pédagogiques.",
        bg="F8FAFC", border_col="D97706"
    )
    doc.add_page_break()

    # =========================================================================
    # CONTENU PRINCIPAL (OBJECTIF STRICT : 15 À 20 PAGES)
    # =========================================================================
    doc.add_heading("Résumé exécutif", level=1)
    doc.add_paragraph(
        "Dans le cadre du cours Information and Digital Systems Management à l'ESEN Manouba (2026–2027), ce travail audite et modélise le système d'information de pilotage industriel d'une entreprise tunisienne fictive de plasturgie, TunisPack Industries (~80 salariés, 3 lignes, 8 machines, 6 produits finis, 15 articles en stock et 10 fournisseurs fictifs, exercice simulé 2025 en dinars tunisiens TND)."
    )
    doc.add_paragraph(
        "Le scénario initial décrit cinq services (Production, Qualité, Maintenance, Stocks et Achats) fonctionnant sur des tableurs bureautiques isolés. Ce cloisonnement engendre des fichiers parallèles (shadow IT), des ressaisies manuelles, des hétérogénéités de format et une absence de traçabilité transversale. Pour résoudre ce problème dans le périmètre académique fixé, une chaîne décisionnelle fondée sur Power Query (M), un modèle en étoile et des mesures DAX a été implémentée et réconciliée sur 4 195 enregistrements bruts."
    )
    doc.add_bullet("Fiabilisation des données : ", f"Power Query intercepte {k10['bloquantes']} erreurs bloquantes ({dt['doublons']} doublons exacts et {dt['invalides_bloquantes']} violations métier/orphelines) et corrige {k10['mineures']} anomalies mineures ({dt['manquantes']} champs vides et {dt['format_casse']} formats/casses), portant la qualité de {fmt_dec(k10['qualite_avant_pct'])} % à 100,00 % sur 4 167 enregistrements valides.")
    doc.add_bullet("Illusion des moyennes globales : ", f"Au niveau consolidé, le taux de réalisation atteint {fmt_dec(k['KPI01_Taux_atteinte_plan_pct']['valeur'])} % (cible >= 95 %), la productivité {fmt_dec(k['KPI01b_Productivite_pcs_h']['valeur'], 1)} pièces/h, la conformité qualité {fmt_dec(k['KPI03b_Taux_conformite_pct']['valeur'])} % (défauts {fmt_dec(k['KPI03_Taux_non_conformite_pct']['valeur'])} %) et la disponibilité des machines {fmt_dec(k['KPI04_Disponibilite_machines_pct']['valeur'])} %. Une lecture agrégée rassurerait à tort.")
    doc.add_bullet("Goulots identifiés par la désagrégation : ", f"La machine M04 (Souffleuse S1) cumule {fmt_dec(D['maintenance_par_machine']['M04']['HeuresArretNonPlan'])} h d'arrêt non planifié (50,2 % du total usine), chute à {fmt_dec(D['maintenance_par_machine']['M04']['DisponibilitePct'])} % de disponibilité et affiche un MTTR de {fmt_dec(D['maintenance_par_machine']['M04']['MTTRCorrectifHeures'])} h. Elle coïncide avec le décrochage estival de la ligne L2 ({fmt_dec(D['production_par_ligne']['L2']['atteinte_pct'])} % de réalisation, {fmt_dec(D['production_par_ligne']['L2']['rebut_pct'])} % de rebut). En aval, l'OTIF fournisseurs s'établit à {fmt_dec(k['KPI09_OTIF_fournisseurs_pct']['valeur'])} % sous l'effet de F04 ({fmt_dec(D['fournisseurs_perf']['F04']['TauxOTIFPct'])} %) et F07 ({fmt_dec(D['fournisseurs_perf']['F07']['TauxOTIFPct'])} %), entraînant deux ruptures de stock fin décembre sur A02 et A15.")
    doc.add_paragraph(
        "Cinq actions priorisées sont proposées : verrouillage des saisies Excel avec règles Power Query (Quick Win), sécurisation des références A02/A15 et réallocation fournisseurs, plan préventif mensuel sur M04, standardisation thermique sur L2 et gouvernance PDCA."
    )
    doc.add_page_break()

    # =========================================================================
    # INTRODUCTION GÉNÉRALE
    # =========================================================================
    doc.add_heading("Introduction générale", level=1)
    doc.add_paragraph(
        "La performance d'une entreprise industrielle dépend à la fois de la fiabilité de son outil de production et de la qualité de son système d'information (SI). Lorsque les services d'atelier consignent leurs opérations dans des feuilles bureautiques isolées, les décideurs reçoivent des bilans tardifs, parfois contradictoires, et peinent à relier les écarts de volume aux pannes machines ou aux retards fournisseurs."
    )
    doc.add_heading("Problématique et objectifs du projet", level=2)
    doc.add_paragraph(
        "La problématique étudiée s'énonce ainsi : « Comment un système de pilotage décisionnel fondé sur des données cohérentes peut-il aider TunisPack Industries à suivre sa production, la qualité, la disponibilité des machines, les stocks et la fiabilité des fournisseurs, à repérer les écarts opérationnels et à prioriser des actions d'amélioration ? »"
    )
    doc.add_bullet("Objectif général : ", "Concevoir et valider une démarche complète de Business Intelligence industrielle transformant des fichiers multi-services simulés en indicateurs normalisés et en un tableau de bord directement exploitable.")
    doc.add_bullet("Objectifs spécifiques : ", "Auditer le SI simulé et cartographier les flux ; évaluer et corriger la qualité des données sous Power Query ; modéliser un schéma en étoile sans ambiguïté ; définir et réconcilier les KPI avec des dénominateurs explicites ; concevoir un reporting à cinq pages en thème clair et formuler des recommandations chiffrées.")
    doc.add_heading("Périmètre technique, transparence et plan du rapport", level=2)
    doc.add_paragraph(
        "Le périmètre technique reste strictement conforme aux exigences académiques : fichiers sources CSV/Excel UTF-8, préparation Power Query (M), modèle dimensionnel en étoile et mesures DAX pour Power BI Desktop. Sous environnement Linux, l'ensemble complet du code M, des mesures DAX, des jeux de données nettoyés et des captures haute résolution des cinq pages est livré ; le fichier binaire compilé `.pbix` ne pouvant être généré hors Windows Power BI Desktop, cette limite est explicitement documentée dans le guide d'installation."
    )
    doc.add_paragraph(
        "Le rapport comprend cinq chapitres : le Chapitre 1 présente TunisPack Industries et ses processus ; le Chapitre 2 audite le SI, son architecture et ses dysfonctionnements ; le Chapitre 3 détaille la simulation, l'audit qualité et le catalogue des KPI ; le Chapitre 4 restitue et interprète les résultats du tableau de bord ; le Chapitre 5 formalise les recommandations priorisées, suivi de la conclusion générale et de la bibliographie."
    )
    doc.add_page_break()

    # =========================================================================
    # CHAPITRE 1 — CONTEXTE ET PROBLÉMATIQUE
    # =========================================================================
    doc.add_heading("Chapitre 1 — Présentation du contexte et problématique", level=1)
    doc.add_heading("1.1 Présentation fictive de TunisPack Industries et organigramme", level=2)
    doc.add_paragraph(
        "TunisPack Industries est une entreprise industrielle tunisienne fictive de taille moyenne (~80 salariés, implantée par hypothèse pédagogique à Ben Arous). Elle transforme des polymères (PET, HDPE, PP, PS, PEHD) en emballages alimentaires et flacons pour boissons. Les données de l'exercice 2025 (01/01/2025 – 31/12/2025, devise TND) sont entièrement synthétiques."
    )
    doc.add_image(os.path.join(VIS_DIR, "01_Organigramme_TunisPack.png"), "Figure 1 — Organigramme fonctionnel fictif de TunisPack Industries (~80 salariés).", width_inches=6.3)
    doc.add_table(
        ["Dimension simulée", "Paramétrage retenu (cas fictif)", "Règle de cohérence"],
        [
            ["Lignes & Machines", "3 lignes (L1, L2, L3) et 8 machines (M01 à M08)", "M04 (Souffleuse S1, 2016) modélise un équipement vieillissant"],
            ["Produits finis", "6 références (P01 à P06)", "Unité homogène « pièce » sur toute la production et la qualité"],
            ["Articles stockés", "15 références (A01 à A15) en 3 familles", "6 résines (kg), 4 additifs (kg/l), 5 consommables (roul./pcs/l)"],
            ["Fournisseurs", "10 partenaires fictifs (F01 à F10)", "Délais contractuels de 5 à 10 jours ; noms inventés"],
            ["Régime horaire", "2 postes × 8 h/jour ouvré (250 jours ouvrés)", "3 968 h d'ouverture planifiées/machine (arrêt annuel d'août inclus)"],
        ],
        [2000, 3600, 3760], font_size_pt=8.2
    )

    doc.add_heading("1.2 Cartographie des processus industriels et parc machines", level=2)
    doc.add_paragraph(
        "La chaîne opérationnelle s'articule autour de cinq processus reliés (Approvisionnement, Stockage MP, Fabrication sur L1/L2/L3, Contrôle Qualité, Expédition) soutenus par le processus Maintenance (Figure 2). Les tableaux ci-dessous recensent les six produits finis et les huit machines suivis sur l'exercice 2025."
    )
    doc.add_image(os.path.join(VIS_DIR, "02_Cartographie_Processus.png"), "Figure 2 — Cartographie des processus industriels de TunisPack Industries.", width_inches=6.0)

    prod_cat = [
        [pid, p["Référence"], p["LibelléProduit"], p["Catégorie"], p["LignePrincipale"], f"{float(p['SeuilQualitéCible'])*100:.1f} %"]
        for pid, p in dim_prod.items()
    ]
    doc.add_table(["ID", "Référence", "Produit fini", "Catégorie", "Ligne", "Seuil qualité cible"], prod_cat, [650, 1450, 3150, 1800, 850, 1460], font_size_pt=7.9)
    mach_cat = [
        [m["MachineID"], m["LibelléMachine"], m["LigneID"], m["TypeMachine"], m["DateMiseEnService"]]
        for m in dim_mach
    ]
    doc.add_table(["ID", "Machine", "Ligne", "Type de procédé", "Mise en service"], mach_cat, [800, 2900, 800, 2900, 1960], font_size_pt=7.9)

    doc.add_heading("1.3 Problématique opérationnelle et décisions attendues", level=2)
    doc.add_paragraph(
        "Chaque service gère ses enregistrements séparément : la Production suit les ordres de fabrication (OF), la Qualité contrôle environ 50 % des lots, la Maintenance enregistre interventions préventives et correctives, les Stocks suivent les mouvements signés et les Achats suivent les commandes fournisseurs. Faute de consolidation fiable, la direction ne peut ni mesurer les écarts réels, ni vérifier si une baisse de volume vient d'une panne, d'un défaut qualité ou d'une rupture matière. Le reporting BI doit soutenir six décisions concrètes :"
    )
    doc.add_bullet("Pilotage atelier & qualité : ", "rééquilibrer la charge inter-lignes, cibler la maintenance préventive sur les machines critiques et standardiser les réglages outillage sur les produits défectueux.")
    doc.add_bullet("Amont achats, stocks & gouvernance : ", "ajuster les seuils de réapprovisionnement, réallouer les volumes fournisseurs en fonction de l'OTIF et verrouiller les saisies à la source.")
    doc.add_page_break()

    # =========================================================================
    # CHAPITRE 2 — ANALYSE DU SYSTÈME D'INFORMATION
    # =========================================================================
    doc.add_heading("Chapitre 2 — Analyse du système d'information", level=1)
    doc.add_heading("2.1 Acteurs, sources de données et flux d'information", level=2)
    doc.add_paragraph(
        "En référence au Chapitre 1 du cours (technologie, personnes, processus, données), le SI existant simulé repose sur cinq fichiers bureautiques locaux consolidés manuellement chaque semaine. La Figure 3 modélise les six flux reliant les opérateurs terrain à la boucle décisionnelle."
    )
    doc.add_image(os.path.join(VIS_DIR, "03_Flux_Information.png"), "Figure 3 — Schéma des flux d'information et boucle de rétroaction décisionnelle.", width_inches=6.3)
    doc.add_table(
        ["Acteur", "Service", "Données saisies / consultées", "Source / Outil", "Décision soutenue"],
        [
            ["Chef de ligne", "Production", "OF, poste, quantités planifiées/fabriquées/rebuts, heures", "Production.csv", "Ajuster cadences et équipes"],
            ["Contrôleur qualité", "Qualité", "Lot inspecté, échantillon, défauts, cause, verdict", "Qualite.csv", "Libérer/bloquer lots, alerter régleurs"],
            ["Technicien maint.", "Maintenance", "Machine, type panne, durées arrêt/réparation, coût", "Maintenance.csv", "Planifier dépannages et préventif"],
            ["Magasinier", "Stocks", "Entrées, sorties atelier, ajustements, seuil", "Mouvements_Stock.csv", "Déclencher réapprovisionnements"],
            ["Acheteur", "Achats", "Commande, fournisseur, date promise, réception", "Commandes_Fournisseurs.csv", "Relancer retards, évaluer OTIF"],
            ["Analyste BI", "Pilotage", "Extraction 5 sources, règles Power Query, DAX", "Power Query / Power BI", "Garantir qualité KPI et actualiser"],
            ["Direction & Chefs", "Management", "Tableau de bord à 5 pages et alertes", "Power BI (5 pages)", "Arbitrer plans d'actions PDCA"],
        ],
        [1400, 1150, 2450, 2100, 2260], font_size_pt=7.9
    )
    doc.add_table(
        ["Flux", "Émetteur → Récepteur", "Fréquence", "Contenu & règle de contrôle"],
        [
            ["F1 · Saisie métier", "5 Services → Fichiers CSV locaux", "Quotidienne / Lot", "Enregistrement terrain (risque ressaisie, casse mixte, champs vides)"],
            ["F2 · Collecte", "Services → Dossier partagé 04_Donnees", "Hebdomadaire", "Dépôt des 5 CSV UTF-8 bruts consolidés"],
            ["F3 · Préparation ETL", "Dossier partagé → Power Query (M)", "À l'actualisation", "Déduplication, typage, normalisation et mise en quarantaine"],
            ["F4 · Modélisation", "Power Query → Modèle en étoile DAX", "Automatique", "Chargement des 6 faits valides (4 167 lignes) et 6 dimensions"],
            ["F5 · Restitution", "Modèle BI → Pages Direction & Services", "Hebdo / Mensuelle", "5 pages en thème clair avec segments synchronisés et alertes"],
            ["F6 · Rétroaction PDCA", "Direction → Responsables de service", "Mensuelle", "Plans d'actions correctives et correction des saisies à la source"],
        ],
        [1500, 2200, 1400, 4260], font_size_pt=7.8
    )

    doc.add_heading("2.2 Architecture du système décisionnel cible", level=2)
    doc.add_paragraph(
        "Pour supprimer les ressaisies sans déployer d'infrastructure lourde, l'architecture cible (Figure 4) sépare quatre couches : extraction des sources CSV UTF-8, nettoyage automatisé dans Power Query, modélisation dimensionnelle en étoile avec mesures DAX, puis restitution sur cinq pages thématiques."
    )
    doc.add_image(os.path.join(VIS_DIR, "04_Architecture_BI.png"), "Figure 4 — Architecture du système décisionnel Power BI retenue pour TunisPack Industries.", width_inches=6.2)

    doc.add_heading("2.3 Audit des dysfonctionnements (4 familles du cours) et conformité", level=2)
    dysf_rows = [
        ["SI contournés (Shadow IT)", "Tableurs locaux parallèles ; écarts sorties magasin vs conso", "Pas de formulaire unique", "Aucune règle de source de vérité", "Habitude Excel, rapidité locale"],
        ["Mauvaise intégration", "Aucun lien Achats → Stocks ; casses mixtes (`l2`, `p03`)", "Pas d'interface ni clé maître", "Référentiel non partagé", "Ressaisies manuelles répétées"],
        ["Complexité perçue", "Consolidation manuelle lente ; unités mixtes (kg, l, pcs)", "Formats de dates hétérogènes", "Procédure mensuelle non normée", "Surcharge en clôture de mois"],
        ["Défaut d'appropriation", "Champs vides (`Poste`, `CauseDéfaut`, `CausePanne`)", "Absence de contrôles saisie", "Pas de data owner désigné", "Utilité analytique non perçue"],
    ]
    doc.add_table(["Famille (Ch. 4)", "Symptôme observable", "Cause Technique", "Cause Organisationnelle", "Cause Humaine"], dysf_rows, [1500, 2300, 1750, 1950, 1860], font_size_pt=7.8)
    doc.add_paragraph(
        "Sur le plan éthique et réglementaire (loi organique tunisienne n° 2004-63 / INPDP, Chapitre 3), le tableau de bord agrège exclusivement les indicateurs par ligne, machine ou poste sans aucune notation individuelle d'opérateur ou de technicien."
    )
    doc.add_page_break()

    # =========================================================================
    # CHAPITRE 3 — DONNÉES ET MÉTHODOLOGIE
    # =========================================================================
    doc.add_heading("Chapitre 3 — Données et méthodologie", level=1)
    doc.add_heading("3.1 Génération simulée, modèle dimensionnel et schéma en étoile", level=2)
    doc.add_paragraph(
        "Les données ont été générées de façon déterministe (`seed = 20250101`, documenté dans `04_Donnees/Documentation_Generation_Donnees.txt` et `Dictionnaire_Donnees.xlsx`). Les six tables de faits possèdent des grains incompatibles (un OF journalier, un contrôle de lot, une intervention, une capacité mensuelle machine, un mouvement de stock, une ligne de commande) et ne sont jamais fusionnées en table plate. Elles forment un modèle dimensionnel en étoile (Figures 5 et 6) relié par des relations `1 : *` à filtre unique depuis les six dimensions partagées (`DIM_DATE` marquée comme table de dates)."
    )
    doc.add_image(os.path.join(VIS_DIR, "05_Modele_Dimensionnel.png"), "Figure 5 — Modèle dimensionnel détaillant grains, clés primaires/étrangères et attributs.", width_inches=6.3)
    doc.add_image(os.path.join(VIS_DIR, "06_Modele_Donnees.png"), "Figure 6 — Diagramme en étoile Power BI (6 dimensions partagées et 6 tables de faits).", width_inches=6.2)

    doc.add_heading("3.2 Audit de la qualité des données et traitements Power Query", level=2)
    doc.add_paragraph(
        "En application de la règle 1-10-100 du Chapitre 6, Power Query exécute dix étapes tracées (`03_Dashboard/Power_Query_Scripts.txt`) : normalisation trim/casse et dates, remplacement des valeurs manquantes optionnelles par « Non renseigné », déduplication exacte par clé primaire, jointures internes anti-orphelins et mise en quarantaine des violations métier (rebut > fabriqué, défauts > inspecté, durées négatives, clôture antérieure à ouverture, clés inconnues). La Figure 7 et le tableau ci-dessous résument l'audit (`04_Donnees/Audit_Qualite_Donnees.xlsx`)."
    )
    doc.add_image(os.path.join(VIS_DIR, "09_Analyse_Qualite_Donnees.png"), "Figure 7 — Audit de la qualité des données : répartition des 48 anomalies détectées (sur 4 195 lignes brutes).", width_inches=6.3)
    dq_rows = [
        [x["Table"], fmt_int(x["LignesBrutes"]), str(x["Doublons"]), str(x["ValeursManquantes"]), str(x["ValeursInvalides"]), str(x["NormalisationsFormat"]), fmt_int(x["LignesNettoyees"]), f"{fmt_dec(x['TauxQualiteAvantPct'])} %", "100,00 %"]
        for x in D["qualite_donnees_synthese"]
    ]
    dq_rows.append(["TOTAL FAITS", fmt_int(k10["brutes"]), str(dt["doublons"]), str(dt["manquantes"]), str(dt["invalides_bloquantes"]), str(dt["format_casse"]), fmt_int(k10["nettoyees"]), f"{fmt_dec(k10['qualite_avant_pct'])} %", "100,00 %"])
    doc.add_table(["Table", "Brutes", "Doubl.", "Manq.", "Inval.", "Format", "Nettoyées", "Qual. Avant", "Qual. Après"], dq_rows, [1900, 850, 750, 750, 750, 800, 1000, 1280, 1280], font_size_pt=7.8)

    doc.add_heading("3.3 Catalogue et règles de calcul des indicateurs (KPI)", level=2)
    doc.add_paragraph(
        "Tous les calculs DAX (`03_Dashboard/DAX_Measures.txt`) utilisent `DIVIDE(numérateur, dénominateur, BLANK())` pour éviter les divisions par zéro et garantir des unités homogènes (Figure 8)."
    )
    doc.add_image(os.path.join(VIS_DIR, "07_Catalogue_KPI.png"), "Figure 8 — Catalogue visuel des principaux taux en pourcentage (Réalisé 2025 vs cibles pédagogiques).", width_inches=6.2)
    kpi_cat = [
        ["Production", "KPI 1 · Taux de réalisation", "SUM(Fabriquée) / SUM(Planifiée) × 100", "95,98 % (>= 95 %)", "Plans > 0 ; unité homogène pièce"],
        ["Production", "KPI 1b · Productivité", "SUM(Fabriquée) / SUM(HeuresFonct.)", "3 029,6 pcs/h", "Heures > 0 ; comparaison inter-lignes"],
        ["Production", "KPI 2 · Taux de rebut ligne", "SUM(Rebutée) / SUM(Fabriquée) × 100", "2,62 % (<= 3,0 %)", "Suivi atelier distinct du contrôle lot"],
        ["Qualité", "KPI 3 · Taux de non-conformité", "SUM(Défectueuse) / SUM(Inspectée) × 100", "2,06 % (<= 2,5 %)", "Quantité inspectée > 0 sur 615 lots"],
        ["Qualité", "KPI 3b · Taux de conformité", "(Inspectée - Défectueuse) / Inspectée × 100", "97,94 % (>= 97,5 %)", "Complément strict à 100 % du KPI 3"],
        ["Maintenance", "KPI 4 · Disponibilité machines", "(OuverturePlan - Arrêt) / OuverturePlan", "96,71 % (>= 90 %)", "Base fiable Calendrier_Ouverture (31 744 h)"],
        ["Maintenance", "KPI 5 · MTTR correctif", "SUM(Réparation clôturée) / Nb clôturées", "3,96 h (<= 4,0 h)", "Exclut les 2 pannes « En cours » fin 2025"],
        ["Stocks", "KPI 6 · Rotation des stocks", "Conso annuelle TND / Stock moyen TND", "2,56 tours/an", "Valorisation TND (évite d'additionner kg/l/pcs)"],
        ["Stocks", "KPI 7 · Ruptures / Sous seuil", "COUNT(Clôture <= 0) et Clôture < Seuil", "2 / 15 (13,3 %)", "Photographie exacte au 31/12/2025"],
        ["Achats", "KPI 8 & 9 · Ponctualité & OTIF", "Complètes <= Promesse / Commandes échues", "79,90 % / 79,71 %", "Exclut 12 annulées et 3 janv. 2026"],
        ["Données", "KPI 10 · Qualité des données", "(Brutes - Bloquantes) / Brutes × 100", "99,33 % → 100,0 %", "28 bloquantes écartées sous Power Query"],
    ]
    doc.add_table(["Service", "KPI", "Formule DAX normalisée", "2025 (Cible)", "Règle de dénominateur & exclusions"], kpi_cat, [1050, 1950, 2350, 1350, 2660], font_size_pt=7.7)
    doc.add_paragraph(
        "Conformément au principe d'équilibre du Chapitre 3 (Partie 6), aucun indicateur de volume n'est interprété sans son pendant qualité : la Productivité est systématiquement rapprochée du Taux de non-conformité, et la rapidité de réparation (MTTR) de la Disponibilité réelle des machines.",
        space_after=50
    )
    doc.add_page_break()

    # =========================================================================
    # CHAPITRE 4 — RÉSULTATS ET REPORTING
    # =========================================================================
    doc.add_heading("Chapitre 4 — Résultats et reporting", level=1)
    doc.add_heading("4.1 Restitution du tableau de bord Power BI (Synthèse Direction)", level=2)
    doc.add_paragraph(
        "Le tableau de bord conçu en thème clair s'organise en cinq pages reliées par segments synchronisés (Exercice, Ligne, Produit, Machine, Fournisseur) : Synthèse Direction, Production & Qualité, Maintenance & Machines, Stocks & Approvisionnement, et Qualité des Données & Décisions. La Figure 9 présente la Page 1 (Synthèse Direction), qui confronte immédiatement les six KPI exécutifs à la courbe mensuelle et aux alertes prioritaires (les captures des Pages 2 à 5 figurent en Annexe B et dans `03_Dashboard/`)."
    )
    doc.add_image(os.path.join(DASH_DIR, "Dashboard_Page1_Synthese_Direction.png"), "Figure 9 — Tableau de bord Power BI (Thème Clair) : Page 1 — Synthèse Direction.", width_inches=6.4)

    doc.add_heading("4.2 Résultats Production et Qualité", level=2)
    doc.add_paragraph(
        "En 2025, 1 239 ordres valides produisent 27 700 444 pièces sur 28 859 400 planifiées (95,98 % de réalisation ; productivité moyenne 3 029,6 pièces/h). Toutefois, la Figure 10 met en lumière une fracture nette : L1 (97,54 %, 3 063 pcs/h) et L3 (97,40 %, 4 152 pcs/h) tiennent leurs cibles, tandis que L2 (Injection/Soufflage) tombe à 92,75 % de réalisation (2 396 pcs/h) et subit un creux estival sous 95 % de juin à septembre (94,20 % en septembre)."
    )
    doc.add_image(os.path.join(VIS_DIR, "08a_Perf_Production.png"), "Figure 10 — Performance Production : volumes mensuels et réalisation/productivité par ligne.", width_inches=6.3)

    prod_tbl = [
        [f"{pid} ({p['LignePrincipale']})", p["LibelléProduit"], fmt_int(D["production_par_produit"][pid]["plan"]), fmt_int(D["production_par_produit"][pid]["fab"]),
         f"{fmt_dec(D['production_par_produit'][pid]['atteinte_pct'])} %", f"{fmt_dec(D['production_par_produit'][pid]['productivite_pcs_h'], 0)}/h",
         f"{fmt_dec(D['production_par_produit'][pid]['rebut_pct'])} %", f"{fmt_dec(D['qualite_par_produit'][pid]['nc_pct'])} %"]
        for pid, p in dim_prod.items()
    ]
    doc.add_table(["Produit", "Libellé", "Planifié", "Fabriqué", "Réal.", "Product.", "Rebut", "Défauts"], prod_tbl, [950, 2250, 1150, 1150, 900, 960, 1000, 1000], font_size_pt=7.8)
    doc.add_paragraph(
        "Côté Qualité, 1 908 238 pièces ont été inspectées sur 615 contrôles de lots, révélant 39 249 défauts (taux de défauts = 2,06 % ; taux de conformité = 97,94 %). Parallèlement, le rebut déclaré en ligne atteint 726 040 pièces (2,62 %), dont 44,3 % proviennent de la ligne L2 (3,79 %). Les produits de L2 dépassent le seuil de non-conformité de 2,5 % : P03 Flacon HDPE (3,44 %) et P01 Bouteille PET 1,5 L (3,05 %). Le Pareto (Figure 11) montre que trois causes concentrent 78,9 % des défauts : bavure de moulage (37,4 %), épaisseur irrégulière (26,7 %) et déformation thermique (14,8 %)."
    )
    doc.add_image(os.path.join(VIS_DIR, "08b_Perf_Qualite.png"), "Figure 11 — Qualité : rebuts ligne vs défauts contrôle par produit et Pareto des causes.", width_inches=6.3)

    doc.add_heading("4.3 Résultats Maintenance et Machines", level=2)
    doc.add_paragraph(
        "Les 227 interventions nettoyées (196 pannes correctives, 31 révisions préventives) cumulent 1 042,89 h d'arrêt non planifié sur 31 744 h d'ouverture (disponibilité globale = 96,71 %), pour un MTTR de 3,96 h (194 pannes clôturées ; 2 interventions ouvertes fin décembre suivies séparément) et un coût hypothétique de 216 785,24 TND. La Figure 12 et le tableau ci-dessous prouvent que la machine M04 (Souffleuse S1) explique la moitié du problème : 61 pannes, 523,38 h d'arrêt (50,2 % du total), disponibilité de 86,81 % (< 90 %), MTTR de 6,21 h et 105 751 TND de coût simulé, avec un pic estival de 176,8 h (juillet) et 162,7 h (août)."
    )
    doc.add_image(os.path.join(VIS_DIR, "08c_Perf_Maintenance.png"), "Figure 12 — Maintenance : concentration des arrêts sur M04 et tendance mensuelle.", width_inches=6.3)
    mach_tbl = [
        [mid, m["LibelléMachine"], m["LigneID"], str(m["NbIncidentsCorrectifs"]), f"{fmt_dec(m['HeuresArretNonPlan'], 1)} h",
         f"{fmt_dec(m['DisponibilitePct'])} %", f"{fmt_dec(m['MTTRCorrectifHeures'])} h", f"{fmt_dec(m['CoutTotalTND'], 0)} TND"]
        for mid, m in sorted(D["maintenance_par_machine"].items(), key=lambda kv: kv[1]["HeuresArretNonPlan"], reverse=True)
    ]
    doc.add_table(["ID", "Machine", "Ligne", "Pannes", "Arrêts", "Dispo.", "MTTR", "Coût simulé"], mach_tbl, [650, 2400, 700, 800, 1050, 1100, 1000, 1660], font_size_pt=7.9)

    doc.add_heading("4.4 Résultats Stocks, Fournisseurs et lecture croisée", level=2)
    doc.add_paragraph(
        "Au 31/12/2025, la valeur totale du stock s'établit à 984 281,85 TND (stock moyen mensuel 629 810,64 TND ; consommation annuelle 1 612 321,45 TND, soit une rotation globale de 2,56 tours/an). Deux articles sur 15 (13,33 %) sont sous seuil et en rupture complète (stock = 0) : A02 (Résine HDPE, rotation 6,72) et A15 (Joint haute pression buse, rotation 9,12), tandis que A06 (rPET, 0,94 tour/an) et A04 (PS choc, 1,36 tour/an) présentent un surstockage."
    )
    doc.add_image(os.path.join(VIS_DIR, "08d_Perf_Stocks_Fournisseurs.png"), "Figure 13 — Stocks critiques au 31/12/2025 et service fournisseur OTIF sur 414 lignes échues.", width_inches=6.3)
    doc.add_paragraph(
        "Côté achats, sur 429 lignes nettoyées, 12 sont annulées et 3 ont une promesse en janvier 2026 (non échues). Sur les 414 lignes échues, 330 sont livrées complètes à temps : ponctualité sur réceptions = 79,90 % (330/413), OTIF global = 79,71 % (330/414, cible >= 90 %) et complétude des quantités = 98,45 %. Deux fournisseurs dégradent fortement la chaîne : F04 — Sfax Résines & Dérivés (fictif) à 44,68 % d'OTIF (approvisionne A02) et F07 — Méditerranée Additifs (fictif) à 53,33 % d'OTIF (impliqué sur A07 et A15). En croisant les résultats, la vétusté de M04, la chaleur estivale et les retards F04/F07 convergent sur la dérive de L2 ; conformément au cours (corrélation ≠ causalité), cette relation doit être confirmée par audit mécanique terrain."
    )
    doc.add_page_break()

    # =========================================================================
    # CHAPITRE 5 — RECOMMANDATIONS
    # =========================================================================
    doc.add_heading("Chapitre 5 — Recommandations", level=1)
    doc.add_heading("5.1 Analyse des causes racines et matrice de priorisation", level=2)
    doc.add_paragraph(
        "L'application de la méthode Ishikawa (6M) et des 5 Pourquoi (Chapitre 6) relie les constats observés à trois leviers : fiabilisation des saisies à la source, sécurisation des flux d'approvisionnement critiques et maintenance préventive ciblée sur l'actif M04. La Figure 14 positionne cinq actions selon leur rapport Effort / Impact."
    )
    doc.add_image(os.path.join(VIS_DIR, "10_Matrice_Priorisation.png"), "Figure 14 — Matrice de priorisation Effort / Impact des recommandations TunisPack.", width_inches=5.7)

    rec_tbl = [
        ["P1 · Quick Win", "KPI Qualité = 99,33 % (28 err. bloq., 20 min.)", "Listes contrôlées Excel, format ISO, champs obligatoires + Power Query R01–R08", "Analyste BI & Resp. Services", "0 err. bloquante, fin des écarts unités", "Qualité = 100 % dès M1"],
        ["P1 · Urgent", "Ruptures A02/A15 ; OTIF F04 (44,7 %) & F07 (53,3 %)", "Rehausser stock sécurité A02/A15 ; réallouer 40 % achats vers F01/F03/F06 ; revue hebdo retards", "Achats & Magasinier", "0 rupture ; OTIF >= 90 % à M2", "Ruptures = 0 ; OTIF >= 90 %"],
        ["P2 · Structurant", "M04 = 523,4 h arrêt (50,2 %), Dispo 86,81 %, MTTR 6,21 h", "Plan préventif mensuel M04 (hydraulique/refroidissement) + dotation dédiée joints A15", "Maintenance", "Dispo M04 >= 92 % ; reprise L2 >= 95 %", "Dispo M04 >= 92 % ; MTTR <= 4 h"],
        ["P2 · Qualité", "Rebut L2 = 3,79 % ; 78,9 % défauts sur 3 causes", "Standardiser T°/pression moules P01/P03 et contrôle 1ère pièce systématique", "Qualité & Chef L2", "Rebut L2 <= 2,8 % ; NC <= 2,5 %", "Taux défauts <= 2,5 %"],
        ["P3 · Gouvernance", "Surstockage A04/A06 ; moyennes globales trompeuses", "Réajuster plafonds A04/A06 ; nommer 1 data owner/service et revue mensuelle PDCA (loi 2004-63)", "Direction & Chefs", "Réduction BFR et pilotage pérenne", "Rotation 4–6 /an ; adoption >= 90 %"],
    ]
    doc.add_table(["Priorité", "Problème & résultat observé", "Action corrective proposée", "Resp.", "Bénéfice attendu", "KPI suivi"], rec_tbl, [1050, 1750, 2450, 1150, 1550, 1410], font_size_pt=7.5)

    doc.add_heading("5.2 Estimation financière indicative (Hypothèses pédagogiques) et PDCA", level=2)
    doc.add_table(
        ["Poste financier (Hypothèse pédagogique)", "Montant simulé", "Hypothèse retenue"],
        [
            ["Investissement initial (Année 0)", "38 500 TND", "Gabarits/formation (3 500) + révision M04 & kit A15 (28 000) + outillage L2 (7 000)"],
            ["Coût annuel récurrent", "6 000 TND / an", "Pièces et main-d'œuvre préventive mensuelle sur M04"],
            ["Gains bruts annuels estimés", "65 500 TND / an", "Baisse de 45 % des arrêts M04 (~47 500) + baisse rebuts L2 (~18 000)"],
            ["Gain net annuel / Payback / ROI 3 ans / VAN (10 %)", "59 500 TND / 0,65 an / 363,6 % / +109 471 TND", "Calcul illustratif à valider par pilote PDCA et audit comptable réel"],
        ],
        [2950, 1950, 4460], font_size_pt=8.0
    )
    doc.add_paragraph(
        "Pour éviter le contournement des outils et l'effet Goodhart (optimiser un indicateur au détriment de la qualité réelle), chaque indicateur de volume ou de rapidité reste apparié à un indicateur de qualité (Productivité avec Taux de défauts ; MTTR avec Disponibilité). Le déploiement suit une feuille de route PDCA en cinq jalons :"
    )
    doc.add_table(
        ["Étape (Chapitre 6)", "Horizon", "Action de conduite du changement", "Critère de succès / PDCA"],
        [
            ["1. Planifier & Sensibiliser", "Mois 1", "Restituer l'audit SI et démontrer les pertes cachées sur M04/L2/A02", "Validation Direction & chefs de service"],
            ["2. Standardiser (Quick Wins)", "Mois 1–2", "Verrouiller les modèles Excel et désigner 1 data owner par service", "0 erreur bloquante au chargement Power Query"],
            ["3. Former par la pratique", "Mois 2", "Ateliers de 45 min sur Power BI et lecture croisée des 5 pages", ">= 90 % des utilisateurs autonomes sur filtres"],
            ["4. Déployer (M04 & L2)", "Mois 2–4", "Exécuter le préventif mensuel M04 et réallouer 40 % F04/F07", "Dispo M04 >= 92 % ; OTIF >= 90 % ; 0 rupture"],
            ["5. Vérifier & Ajuster", "Mois 3–6", "Comité mensuel PDCA mesurant l'impact sans notation nominative", "Conformité loi 2004-63 et revue cibles 2026"],
        ],
        [1850, 1000, 3850, 2660], font_size_pt=7.8
    )
    doc.add_page_break()

    # =========================================================================
    # CONCLUSION GÉNÉRALE & BIBLIOGRAPHIE
    # =========================================================================
    doc.add_heading("Conclusion générale", level=1)
    doc.add_paragraph(
        "Ce projet démontre qu'un système de pilotage décisionnel structuré — combinant contrôles automatisés Power Query, modèle dimensionnel en étoile et mesures DAX rigoureuses — permet à TunisPack Industries de transformer des fichiers de services cloisonnés en un outil d'aide à la décision fiable. L'audit qualité écarte 28 erreurs bloquantes sur 4 195 enregistrements bruts (portant la fiabilité à 100,00 %) tout en préservant l'intégrité des dénominateurs et des unités."
    )
    doc.add_paragraph(
        "L'apport analytique majeur tient au dépassement des moyennes globales : alors que la réalisation consolidée (95,98 %), la conformité (97,94 %) et la disponibilité (96,71 %) paraissent conformes, la désagrégation sur les cinq pages du tableau de bord isole avec précision la souffleuse M04 (50,2 % des arrêts, disponibilité 86,81 %, MTTR 6,21 h), la sous-performance de la ligne L2 (92,75 % de réalisation, 3,79 % de rebut), les trois causes majoritaires de défauts qualité (78,9 %), l'insuffisance OTIF de F04 (44,68 %) et F07 (53,33 %) ainsi que les deux ruptures sur A02 et A15."
    )
    doc.add_paragraph(
        "Trois limites méthodologiques encadrent ces travaux : les données et coûts sont entièrement synthétiques (graine 20250101) ; la modélisation suppose une réception unique par ligne de commande ; enfin, le fichier binaire `.pbix` n'a pas pu être compilé nativement sous Linux (l'ensemble des scripts M, DAX et captures étant fourni pour assemblage immédiat sous Windows Power BI Desktop). En perspective, un pilote PDCA de trois mois sur la ligne L2 et la machine M04 permettrait de valider ces leviers en conditions réelles."
    )

    doc.add_heading("Bibliographie", level=1)
    doc.add_bullet("ESEN Manouba (2026) — ", "Cahier des charges Projets finaux, Information and Digital Systems Management, Année universitaire 2026–2027 (guide_projets_esen2026-1.pdf).")
    doc.add_bullet("Jlassi, I. (2026–2027) — ", "Supports de cours S5 Business Computing : Chapitres 1, 2, 3 (et Partie 6), 4 et 6, ESEN Manouba.")
    doc.add_bullet("République Tunisienne (2004) — ", "Loi organique n° 2004-63 du 27 juillet 2004 relative à la protection des données à caractère personnel (INPDP).")
    doc.add_bullet("Microsoft Learn (2025) — ", "Documentation officielle Power Query (langage M), modélisation en étoile dans Power BI et référence DAX (DIVIDE, CALCULATE, SUMX).")
    doc.add_bullet("Jeux de données TunisPack (2025) — ", "Sources synthétiques (04_Donnees/, graine 20250101), dictionnaire (Dictionnaire_Donnees.xlsx) et audit qualité (Audit_Qualite_Donnees.xlsx).")
    doc.add_page_break()

    # =========================================================================
    # ANNEXES (Hors volume principal des 15–20 pages)
    # =========================================================================
    doc.add_heading("Annexes (Hors volume principal)", level=1)
    doc.add_heading("Annexe A — Captures complémentaires du Tableau de Bord Power BI (Pages 2 à 5)", level=2)
    doc.add_image(os.path.join(DASH_DIR, "Dashboard_Page2_Production_Qualite.png"), "Annexe A1 — Page 2 : Production & Qualité (Thème Clair).", width_inches=5.8)
    doc.add_image(os.path.join(DASH_DIR, "Dashboard_Page3_Maintenance_Machines.png"), "Annexe A2 — Page 3 : Maintenance & Machines (Thème Clair).", width_inches=5.8)
    doc.add_image(os.path.join(DASH_DIR, "Dashboard_Page4_Stocks_Approvisionnement.png"), "Annexe A3 — Page 4 : Stocks & Approvisionnement (Thème Clair).", width_inches=5.8)
    doc.add_image(os.path.join(DASH_DIR, "Dashboard_Page5_Qualite_Decisions.png"), "Annexe A4 — Page 5 : Qualité des Données & Décisions (Thème Clair).", width_inches=5.8)

    doc.add_heading("Annexe B — État détaillé des 15 articles en stock au 31/12/2025", level=2)
    art_rows = [
        [aid, a["LibelléArticle"], a["UnitéStock"], fmt_dec(a["StockCloture"], 0), fmt_dec(a["SeuilRéappro"], 0), fmt_dec(a["RotationAnnuelle"], 2),
         "RUPTURE" if a["EnRupture"] else ("Sous seuil" if a["SousSeuil"] else ("Surstock" if a["Surstock"] else "OK"))]
        for aid, a in D["stock_par_article"].items()
    ]
    doc.add_table(["Code", "Article", "Unité", "Clôture", "Seuil", "Rot./an", "Statut"], art_rows, [750, 3200, 900, 1250, 1000, 1000, 1260], font_size_pt=8.0)

    doc.add_heading("Annexe C — Performance des 10 fournisseurs fictifs & Contributions des membres", level=2)
    f_rows = [
        [fid, f["NomFournisseurFictif"], f["CatégorieAchat"], str(f["LignesEchues"]), str(f["LignesOTIF"]), str(f["LignesPartielles"]), str(f["LignesEnRetard"]), f"{fmt_dec(f['TauxOTIFPct'])} %"]
        for fid, f in D["fournisseurs_perf"].items()
    ]
    doc.add_table(["ID", "Fournisseur fictif", "Catégorie", "Échues", "OTIF", "Part.", "Retard", "OTIF %"], f_rows, [650, 2850, 1750, 750, 700, 700, 800, 1160], font_size_pt=8.0)
    doc.add_table(
        ["Membre", "Rôle et livrables principaux", "Oral (15 min)"],
        [
            ["Med Aziz Tabakh", "Cadrage, analyse SI & flux (Ch. 1–2), scripts Power Query M, architecture BI et documentation technique.", "~5 min"],
            ["Wissal Jaafer", "Dictionnaire et audit qualité des données (Ch. 3), mesures DAX, réconciliation KPI et recommandations (Ch. 5).", "~5 min"],
            ["Ikbel Matmati", "Design Light-Theme du tableau de bord 5 pages, graphiques, rédaction/mise en forme rapport (Ch. 4) et slides.", "~5 min"],
        ],
        [1900, 5660, 1800], font_size_pt=8.2
    )

    doc.save(OUT_DOCX)


if __name__ == "__main__":
    main()
