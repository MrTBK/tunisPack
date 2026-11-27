#!/usr/bin/env python3
"""
Génère le rapport final ESEN (strictement 15 à 20 pages de contenu hors garde, sommaire et annexes)
au format DOCX (04_Rapport/Rapport_TunisPack_BI.docx) à partir des métriques réconciliées.
CAS FICTIF — DONNÉES ENTIÈREMENT SIMULÉES (TunisPack Industries, 2025).
"""

import csv
import json
import os
import sys

sys.path.insert(0, "/home/tbk/Projects/tunisPack/TunisPack_BI/04_Rapport")
from docx_helper import DocxBuilder

BASE = "/home/tbk/Projects/tunisPack/TunisPack_BI"
JSON_PATH = os.path.join(BASE, "02_Preparation", "Resume_metriques_reconciliees.json")
CAP_DIR = os.path.join(BASE, "03_PowerBI", "Captures")
ANNEX_DIR = os.path.join(BASE, "06_Livrables_annexes")
DIM_DIR = os.path.join(BASE, "01_Donnees_sources", "Dimensions")
OUT_DOCX = os.path.join(BASE, "04_Rapport", "Rapport_TunisPack_BI.docx")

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
    doc = DocxBuilder(
        header_text="TunisPack Industries (Cas fictif — données simulées 2025) | Groupe TunisPack",
        footer_text="ESEN Manouba · Information and Digital Systems Management · 2026–2027"
    )

    k = D["kpi"]
    dim_prod = {r["ProduitID"]: r for r in load_csv(os.path.join(DIM_DIR, "DIM_PRODUIT.csv"))}
    dim_mach = load_csv(os.path.join(DIM_DIR, "DIM_MACHINE.csv"))

    # =========================================================================
    # PAGE DE GARDE (Hors pagination de contenu)
    # =========================================================================
    doc.add_cover_block([
        ("RÉPUBLIQUE TUNISIENNE — MINISTÈRE DE L'ENSEIGNEMENT SUPÉRIEUR ET DE LA RECHERCHE SCIENTIFIQUE", 10, True, "475569", 40),
        ("ÉCOLE SUPÉRIEURE D'ÉCONOMIE NUMÉRIQUE (ESEN MANOUBA)", 12.5, True, "1E3A5F", 240),
        ("Information and Digital Systems Management", 13.5, True, "2563EB", 60),
        ("Année universitaire 2026–2027", 11, False, "475569", 360),
        ("PROJET FINAL — RAPPORT D'ANALYSE ET DE PILOTAGE", 14, True, "D97706", 120),
        ("Conception d'un Système de Pilotage Décisionnel pour TunisPack Industries", 21, True, "1E3A5F", 160),
        ("Sujet attribué : « Système d'information pour le pilotage d'une entreprise industrielle — Auditer les systèmes de production, qualité, maintenance, stocks et fournisseurs. Identifier les dysfonctionnements et proposer une solution de reporting avec des KPI de production, qualité, maintenance et performance. »", 10.5, False, "334155", 320),
        ("CAS FICTIF — DONNÉES ENTIÈREMENT SIMULÉES À VISÉE PÉDAGOGIQUE (PÉRIODE 2025)", 10, True, "DC2626", 320),
    ])

    doc.add_table(
        ["Information", "Détail"],
        [
            ["Nom du groupe", "Groupe TunisPack"],
            ["Membres du groupe (3)", "Med Aziz Tabakh · Wissal Jaafer · Ikbel Matmati"],
            ["Enseignante encadrante", "Ibtihel Jlassi"],
            ["Chaîne technique retenue", "CSV UTF-8 → Power Query (M) → Modèle en étoile & DAX → Power BI Desktop (kit + maquette 5 pages)"],
            ["Date de remise", "[À compléter selon calendrier communiqué en classe]"],
        ],
        col_widths_dxa=[2800, 6560],
        font_size_pt=9.5,
    )
    doc.add_page_break()

    # =========================================================================
    # SOMMAIRE (Hors pagination de contenu)
    # =========================================================================
    doc.add_heading("Sommaire", level=1)
    sommaire_rows = [
        ["Résumé exécutif", "Synthèse de la démarche, chiffres 2025 calculés et décisions prioritaires"],
        ["Introduction", "Problématique, objectifs, périmètre technique et organisation du rapport"],
        ["Chapitre 1 — Contexte et problème", "Présentation fictive de TunisPack Industries, cinq services et enjeux décisionnels"],
        ["Chapitre 2 — Analyse du système d'information", "Acteurs, flux d'information, dysfonctionnements (4 familles) et besoins BI"],
        ["Chapitre 3 — Données et méthodologie", "Simulation reproductible, contrôle qualité (KPI 10), modèle en étoile et fiches des 10 KPI"],
        ["Chapitre 4 — Résultats et reporting", "Restitution des 5 pages, résultats calculés, lecture croisée et écarts critiques"],
        ["Chapitre 5 — Recommandations", "Causes racines, matrice d'actions, ROI hypothétique, conduite du changement et PDCA"],
        ["Conclusion générale", "Réponse à la problématique, limites du cas simulé et perspectives"],
        ["Références bibliographiques", "Supports ESEN, cadres de référence et documentation officielle"],
        ["Annexes (hors volume)", "Détail stocks et fournisseurs, répartition des contributions des membres"],
    ]
    doc.add_table(["Rubrique", "Contenu principal"], sommaire_rows, [3300, 6060], font_size_pt=9.5)
    doc.add_callout(
        "Avertissement méthodologique (Transparence)",
        "TunisPack Industries est une entreprise fictive et l'ensemble des données (01/01/2025 au 31/12/2025, montants en TND) a été généré de façon déterministe (graine 20250101). Tous les seuils cibles, coûts de maintenance et estimations de ROI constituent des hypothèses pédagogiques.",
        bg="FEF3C7", border_col="D97706"
    )
    doc.add_page_break()

    # =========================================================================
    # DÉBUT DU CONTENU PRINCIPAL (CIBLE : 15 À 20 PAGES)
    # =========================================================================
    doc.add_heading("Résumé exécutif", level=1)
    doc.add_paragraph(
        "Dans le cadre du module Information and Digital Systems Management à l'ESEN Manouba (2026–2027), ce projet conçoit et documente un système de pilotage décisionnel industriel pour une entreprise tunisienne fictive du secteur des emballages plastiques, nommée TunisPack Industries. L'organisation simulée compte environ 80 salariés, trois lignes de production, huit machines, six produits finis, quinze références d'articles stockés et dix fournisseurs fictifs. L'exercice d'observation couvre l'année civile 2025, avec des montants exprimés en dinars tunisiens (TND)."
    )
    doc.add_paragraph(
        "Avant l'intervention décisionnelle, le scénario décrit cinq services opérationnels (Production, Qualité, Maintenance, Stocks et Achats) saisissant leurs opérations dans des feuilles bureautiques séparées. Cette fragmentation provoque des doubles saisies, des fichiers parallèles (shadow IT), des hétérogénéités de format et une absence de visibilité transversale pour la direction. Pour y remédier sans sortir du périmètre académique convenu, une chaîne complète reposant sur des fichiers CSV UTF-8, Power Query (M), un modèle en étoile et des mesures DAX a été implémentée et vérifiée sur 4 195 enregistrements bruts."
    )
    doc.add_bullet("Qualité des données (KPI 10) : ", f"Les règles automatisées Power Query ont écarté {k['KPI10_Taux_erreurs_donnees_avant_pct']['bloquantes']} lignes comportant des erreurs bloquantes ({fmt_dec(k['KPI10_Taux_erreurs_donnees_avant_pct']['valeur'])} % des lignes brutes) et corrigé {k['KPI10_Taux_erreurs_donnees_avant_pct']['mineures']} anomalies mineures de formatage ou de valeurs manquantes, portant le jeu chargé (4 167 lignes de faits) à 0,00 % d'erreur résiduelle.")
    doc.add_bullet("Le piège des moyennes globales : ", f"À l'échelle consolidée de l'usine, le taux d'atteinte du plan atteint {fmt_dec(k['KPI01_Taux_atteinte_plan_pct']['valeur'])} % (cible >= 95 %), le taux de rebut {fmt_dec(k['KPI02_Taux_rebut_pct']['valeur'])} % (<= 3 %), la non-conformité au contrôle {fmt_dec(k['KPI03_Taux_non_conformite_pct']['valeur'])} % (<= 2,5 %) et la disponibilité des machines {fmt_dec(k['KPI04_Disponibilite_machines_pct']['valeur'])} % (>= 90 %). Un tableau de bord limité à ces chiffres rassurerait à tort.")
    doc.add_bullet("Écarts critiques révélés par la désagrégation : ", f"La machine M04 (Souffleuse S1) cumule {fmt_dec(D['maintenance_par_machine']['M04']['HeuresArretNonPlan'])} h d'arrêt non planifié (50,2 % du total usine), tombe à {fmt_dec(D['maintenance_par_machine']['M04']['DisponibilitePct'])} % de disponibilité et affiche un MTTR de {fmt_dec(D['maintenance_par_machine']['M04']['MTTRCorrectifHeures'])} h. Elle coïncide avec le décrochage estival de la ligne L2 ({fmt_dec(D['production_par_ligne']['L2']['atteinte_pct'])} % d'atteinte, {fmt_dec(D['production_par_ligne']['L2']['rebut_pct'])} % de rebut). Côté approvisionnements, l'OTIF global plafonne à {fmt_dec(k['KPI09_OTIF_fournisseurs_pct']['valeur'])} % (cible >= 90 %) à cause de F04 ({fmt_dec(D['fournisseurs_perf']['F04']['TauxOTIFPct'])} %) et F07 ({fmt_dec(D['fournisseurs_perf']['F07']['TauxOTIFPct'])} %), entraînant deux ruptures fin décembre sur A02 et A15.")
    doc.add_paragraph(
        "Le plan d'actions hiérarchise cinq mesures concrètes : verrouillage des saisies à la source (Quick Win), sécurisation des références A02 et A15 avec rééquilibrage fournisseurs, plan préventif ciblé sur M04, standardisation des paramètres thermiques sur L2 et gouvernance mensuelle par propriétaires de données."
    )
    doc.add_page_break()

    # =========================================================================
    # INTRODUCTION
    # =========================================================================
    doc.add_heading("Introduction", level=1)
    doc.add_paragraph(
        "Dans le secteur manufacturier, la performance opérationnelle repose autant sur la maîtrise des équipements que sur la capacité du système d'information (SI) à fournir des indicateurs fiables en temps utile. Lorsqu'une entreprise collecte ses événements d'atelier dans des fichiers isolés et hétérogènes, les équipes consacrent davantage de temps à réconcilier des chiffres divergents qu'à analyser les causes de dérive."
    )
    doc.add_heading("Problématique et objectifs du projet", level=2)
    doc.add_paragraph(
        "La problématique retenue pour TunisPack Industries est formulée ainsi : « Comment un système de pilotage décisionnel fondé sur des données cohérentes peut-il aider TunisPack Industries à suivre sa production, la qualité, la disponibilité des machines, les stocks et la fiabilité des fournisseurs, à repérer les écarts opérationnels et à prioriser des actions d'amélioration ? »"
    )
    doc.add_bullet("Objectif général : ", "Concevoir et démontrer une démarche académique complète de Business Intelligence industrielle qui transforme des enregistrements multi-services simulés en indicateurs normalisés et en visualisations directement utiles à la décision.")
    doc.add_bullet("Objectifs spécifiques : ", "Décrire le contexte fictif et les processus ; cartographier les acteurs, flux et dysfonctionnements du SI ; construire des jeux de données simulés documentés ; préparer et auditer les tables sous Power Query ; modéliser les faits et dimensions en étoile ; calculer dix KPI à dénominateurs explicites ; concevoir un tableau de bord à cinq pages et formuler des recommandations chiffrées et réalistes.")
    doc.add_heading("Périmètre technique et organisation du rapport", level=2)
    doc.add_paragraph(
        "La chaîne d'outils reste strictement fidèle aux consignes du projet : fichiers sources CSV UTF-8, préparation et journalisation sous Power Query (M), modélisation relationnelle en étoile et mesures DAX pour Power BI Desktop. L'environnement d'exécution étant Linux, le projet fournit l'ensemble des requêtes M, les mesures DAX, un guide pas-à-pas d'assemblage `.pbix`, les graphiques analytiques et une maquette HTML interactive reproduisant fidèlement les cinq pages et leurs segments. Toutes les valeurs présentées ont été calculées par un script de réconciliation avant rédaction."
    )
    doc.add_paragraph(
        "Le corps du rapport comporte cinq chapitres : le Chapitre 1 pose le contexte industriel fictif et les questions de gestion ; le Chapitre 2 audite le système d'information, ses flux et ses dysfonctionnements ; le Chapitre 3 détaille la simulation des données, le contrôle qualité, le schéma en étoile et les fiches des dix KPI ; le Chapitre 4 présente le tableau de bord et l'interprétation des résultats ; le Chapitre 5 formule les recommandations priorisées, suivi de la conclusion générale et des références."
    )
    doc.add_page_break()

    # =========================================================================
    # CHAPITRE 1 — CONTEXTE ET PROBLÈME
    # =========================================================================
    doc.add_heading("Chapitre 1 — Présentation du contexte et du problème", level=1)
    doc.add_heading("1.1 Présentation fictive de TunisPack Industries et hypothèses", level=2)
    doc.add_paragraph(
        "TunisPack Industries est une entreprise industrielle tunisienne fictive de taille moyenne (environ 80 employés, implantée par hypothèse pédagogique dans la zone industrielle de Ben Arous). Elle fabrique des emballages plastiques rigides destinés à des clients tunisiens de l'agroalimentaire et des boissons. Toutes les données, raisons sociales de fournisseurs, coûts et cibles utilisés dans ce rapport sont entièrement simulés à des fins pédagogiques."
    )
    doc.add_table(
        ["Dimension du cas fictif", "Hypothèse de cadrage retenue", "Précision et règle de cohérence"],
        [
            ["Lignes de production", "3 lignes (L1 Extrusion/Thermoformage, L2 Injection/Soufflage, L3 Finition)", "Cadences théoriques simulées : 4 200, 3 600 et 5 500 pièces/h"],
            ["Parc machines", "8 équipements (M01 à M08) rattachés aux 3 lignes", "M04 (Souffleuse S1, 2016) incarne un équipement vieillissant critique"],
            ["Produits finis", "6 références (P01 à P06)", "Unité homogène « pièce » sur l'ensemble des faits de production et qualité"],
            ["Matières & consommables", "15 articles (A01 à A15) en 3 familles", "6 résines (kg), 4 additifs (kg/litre), 5 consommables (rouleau/pièce/litre)"],
            ["Fournisseurs", "10 fournisseurs fictifs (F01 à F10)", "Délais contractuels de 5 à 10 jours ; identités inventées"],
            ["Régime & période", "01/01/2025 – 31/12/2025 | 2 postes × 8 h / jour ouvré", "250 jours ouvrés ; 3 968 h planifiées d'ouverture/machine (arrêt août inclus)"],
        ],
        [2200, 3700, 3460], font_size_pt=8.3
    )

    doc.add_heading("1.2 Portefeuille produits et parc machines simulés", level=2)
    prod_cat_rows = [
        [pid, p["Référence"], p["LibelléProduit"], p["Catégorie"], p["LignePrincipale"], f"{float(p['SeuilQualitéCible'])*100:.1f} %"]
        for pid, p in dim_prod.items()
    ]
    doc.add_table(["ID", "Référence", "Désignation du produit fini", "Catégorie", "Ligne", "Seuil qualité cible"], prod_cat_rows, [650, 1450, 3200, 1750, 850, 1460], font_size_pt=8.2)
    mach_cat_rows = [
        [m["MachineID"], m["LibelléMachine"], m["LigneID"], m["TypeMachine"], m["DateMiseEnService"]]
        for m in dim_mach
    ]
    doc.add_table(["Machine", "Désignation", "Ligne", "Type technique", "Mise en service (fictive)"], mach_cat_rows, [1000, 2900, 800, 2600, 2060], font_size_pt=8.2)

    doc.add_heading("1.3 Les cinq services concernés et l'activité opérationnelle", level=2)
    doc.add_bullet("Production : ", "Gère les ordres de fabrication (OF) par date, poste (Matin / Après-midi), ligne et produit. Saisit quantités planifiées, fabriquées, rebutées en ligne et heures de fonctionnement.")
    doc.add_bullet("Qualité : ", "Réalise un contrôle statistique sur environ 50 % des lots fabriqués, en relevant l'échantillon contrôlé, le nombre de pièces défectueuses, la cause principale et le statut du lot.")
    doc.add_bullet("Maintenance : ", "Assure quatre révisions préventives trimestrielles par machine et traite les pannes correctives en consignant dates d'ouverture/clôture, heures d'arrêt, heures de réparation et coût simulé.")
    doc.add_bullet("Stocks : ", "Enregistre les mouvements physiques (entrées fournisseurs, sorties production, ajustements d'inventaire) sur les 15 articles à partir d'un stock initial au 01/01/2025.")
    doc.add_bullet("Achats & Fournisseurs : ", "Passe les commandes d'approvisionnement, fixe les dates promises selon le délai contractuel et enregistre les réceptions (complètes, partielles, en attente ou annulées).")

    doc.add_heading("1.4 Problème étudié et décisions à soutenir", level=2)
    doc.add_paragraph(
        "En l'absence d'un système décisionnel unifié, chaque service produit ses propres bilans hebdomadaires sans lien transversal. La direction ne parvient ni à expliquer rapidement pourquoi certaines lignes manquent leurs objectifs mensuels, ni à relier les pannes machines aux rebuts ou aux ruptures de résines. Le tableau de bord doit soutenir six décisions concrètes : rééquilibrage de charge entre lignes, ciblage des réglages qualité, déclenchement de plans préventifs sur les machines critiques, révision des seuils de stock de sécurité, renégociation avec les fournisseurs retardataires et mise sous contrôle de la saisie à la source."
    )
    doc.add_page_break()

    # =========================================================================
    # CHAPITRE 2 — ANALYSE DU SYSTÈME D'INFORMATION
    # =========================================================================
    doc.add_heading("Chapitre 2 — Analyse du système d'information", level=1)
    doc.add_heading("2.1 Acteurs, sources et outils dans le scénario simulé", level=2)
    doc.add_paragraph(
        "Conformément au Chapitre 1 du cours, un SI combine quatre composantes en interaction : technologie, personnes, processus et données. Dans le scénario TunisPack avant BI, la composante technologique se limite à des fichiers Excel/CSV indépendants par service, centralisés manuellement chaque semaine dans un dossier partagé."
    )
    doc.add_table(
        ["Acteur", "Service", "Données saisies / utilisées", "Support simulé", "Décision soutenue"],
        [
            ["Chef de ligne", "Production", "OF, date, poste, produit, quantités, rebuts, heures", "Production.csv", "Ajuster les cadences et équipes par poste"],
            ["Contrôleur qualité", "Qualité", "Lot contrôlé, échantillon, défauts, cause, verdict", "Qualite.csv", "Bloquer lots douteux, alerter régleurs"],
            ["Technicien maint.", "Maintenance", "Intervention, machine, type, panne, arrêt, coût", "Maintenance.csv", "Planifier réparations et préventif"],
            ["Magasinier", "Stocks", "Entrées, sorties, ajustements, seuil d'alerte", "Mouvements_Stock.csv", "Lancer alertes de réapprovisionnement"],
            ["Acheteur", "Achats", "Commande, fournisseur, date promise, réception", "Commandes_Fournisseurs.csv", "Relancer retards, arbitrer fournisseurs"],
            ["Analyste BI", "Pilotage", "Extraction 5 sources + dimensions, contrôles PQ", "Power Query & Power BI", "Garantir qualité KPI 10 et actualiser modèle"],
            ["Direction & Chefs", "Management", "Tableaux de bord 5 pages et alertes prioritaires", "Power BI (5 pages)", "Allouer budgets maintenance, achats, qualité"],
        ],
        [1450, 1150, 2400, 2100, 2260], font_size_pt=8.1
    )

    doc.add_heading("2.2 Cartographie détaillée des flux d'information et risques associés", level=2)
    doc.add_paragraph(
        "La Figure 1 schématise la circulation de l'information depuis la saisie terrain jusqu'aux décisions managériales et à la boucle de rétroaction corrective. Chaque flux est caractérisé par son émetteur, son destinataire, sa fréquence, son mécanisme de contrôle et son risque principal."
    )
    doc.add_image(os.path.join(ANNEX_DIR, "Schema_flux_SI.png"), "Figure 1 — Cartographie des flux d'information et boucle de rétroaction (scénario simulé TunisPack).", width_inches=6.4)
    doc.add_table(
        ["Flux", "Émetteur → Destinataire", "Contenu & support", "Fréquence", "Contrôle appliqué & risque identifié"],
        [
            ["F1", "Terrain → Fichiers services", "Événements quotidiens (5 CSV)", "Continue / poste", "Risque : casse libre, champs vides, dates locales jj/mm/aaaa"],
            ["F2", "5 Services → Dossier partagé", "Consolidation des 5 tables", "Hebdomadaire", "Risque : imports multiples (doublons), shadow Excel parallèles"],
            ["F3", "Dossier → Power Query (M)", "Import UTF-8 et règles R01–R10", "À l'actualisation", "Contrôle : déduplication, trim/casse, quarantaine erreurs bloquantes"],
            ["F4", "Power Query → Modèle étoile", "4 167 faits propres + 6 dimensions", "À l'actualisation", "Contrôle : intégrité 1:* et réconciliation des sommes sources"],
            ["F5", "Modèle DAX → 5 Pages BI", "10 KPI, courbes, Pareto, alertes", "Hebdo / Mensuelle", "Risque : lecture d'une moyenne globale masquant un écart local"],
            ["F6", "Direction → Services (Retour)", "Actions préventives, achats, réglages", "Mensuelle / Alerte", "Contrôle : suivi PDCA avec responsable, échéance et KPI cible"],
        ],
        [600, 2000, 2100, 1200, 3460], font_size_pt=8.1
    )

    doc.add_heading("2.3 Diagnostic des dysfonctionnements selon les quatre familles (Chapitre 4)", level=2)
    doc.add_paragraph(
        "L'audit du SI simulé met en lumière les quatre familles de dysfonctionnements identifiées dans le cours, en distinguant systématiquement les causes techniques, organisationnelles et humaines :"
    )
    dysf_rows = [
        ["SI contournés (Shadow IT)", "Fichiers Excel locaux parallèles ; écarts entre sorties magasin et conso atelier", "Absence de formulaire simple centralisé", "Aucune règle désignant la source de vérité", "Habitude d'Excel et gain de temps immédiat", "Chiffres contradictoires en réunion"],
        ["Mauvaise intégration", "Casses mixtes (`l2`, `p03`), aucun lien auto Achats → Stocks", "Aucune interface ou clé maître partagée", "Pas de référentiel unique Articles/Fournisseurs", "Ressaisies manuelles propices aux fautes", "Retards d'alerte rupture et doublons"],
        ["Complexité perçue", "Consolidation multi-onglets lente ; unités mixtes (kg, litre, pièce)", "Tableurs hétérogènes, dates mixtes", "Processus mensuel de copier-coller non standardisé", "Charge mentale lors des clôtures mensuelles", "Erreurs d'agrégation et perte de temps"],
        ["Défaut d'appropriation", "Champs optionnels laissés vides (`Poste`, `CauseDéfaut`, `CausePanne`)", "Pas de validation à la saisie", "Absence de data owner et de dictionnaire partagé", "Utilité de la saisie complète non perçue", "KPI biaisés ou incomplets"],
    ]
    doc.add_table(["Famille", "Indice observable", "Cause Technique", "Cause Organisationnelle", "Cause Humaine", "Risque"], dysf_rows, [1350, 1750, 1500, 1650, 1550, 1560], font_size_pt=7.6)

    doc.add_heading("2.4 Besoins décisionnels par niveau et conformité éthique", level=2)
    doc.add_paragraph(
        "En application du Chapitre 3 du cours, le reporting répond à trois niveaux de besoin : stratégique (Direction générale : tendances mensuelles des 5 grands KPI), tactique (Responsables de service : comparaison L1/L2/L3, Pareto défauts, MTTR par machine, OTIF fournisseur) et opérationnel (suivi des ruptures de stock, interventions « En cours » et anomalies détectées). Sur le plan éthique, conformément à la loi organique tunisienne n° 2004-63 (INPDP) citée en cours, aucune donnée nominative individuelle d'opérateur ou de technicien n'est collectée ni évaluée dans le tableau de bord : toutes les mesures sont agrégées par poste, ligne ou équipement."
    )
    doc.add_page_break()

    # =========================================================================
    # CHAPITRE 3 — DONNÉES ET MÉTHODOLOGIE
    # =========================================================================
    doc.add_heading("Chapitre 3 — Données et méthodologie", level=1)
    doc.add_heading("3.1 Génération simulée, transparence et dictionnaire résumé", level=2)
    doc.add_paragraph(
        "L'ensemble des sources a été généré par `02_Preparation/generer_donnees.py` avec la graine fixe `seed = 20250101` (documentée dans `LISEZ_MOI_DONNEES.txt`). Aucun chiffre ne provient d'une société réelle. Le générateur garantit des relations physiques cohérentes tout en simulant des dérives industrielles réalistes (pannes estivales de M04, défauts sur L2, retards F04/F07) et en injectant 28 erreurs bloquantes et 20 anomalies mineures dans les fichiers bruts. Le dictionnaire exhaustif (31 groupes de champs sur 13 tables) est livré dans `02_Preparation/Dictionnaire_donnees.xlsx`."
    )
    doc.add_table(
        ["Table", "Grain exact", "Brutes", "Variables principales et unités", "Règle d'intégrité"],
        [
            ["DIM_DATE", "1 jour civil (2024–2026)", "457", "DateID, Date (jj/mm/aaaa), AnnéeMois, EstOuvré", "Clé unique DateID, table de dates PBI"],
            ["DIM_PRODUIT", "1 produit fini", "6", "ProduitID, LibelléProduit, Unité (pièce), LignePrincipale", "Unité homogène « pièce »"],
            ["DIM_LIGNE", "1 ligne production", "3", "LigneID, LibelléLigne, CapacitéThéoriqueParHeure", "3 lignes (L1, L2, L3)"],
            ["DIM_MACHINE", "1 machine", "8", "MachineID, LigneID, TypeMachine, DateMiseEnService", "Rattachée 1:* depuis DIM_LIGNE"],
            ["DIM_ARTICLE", "1 article stocké", "15", "ArticleID, Famille, UnitéStock, StockInitial, Seuil, CoûtTND", "StockInitial explicite au 01/01/2025"],
            ["DIM_FOURNISSEUR", "1 fournisseur fictif", "10", "FournisseurID, NomFournisseurFictif, DélaiContractuelJours", "Identités 100 % fictives"],
            ["Production.csv", "OF × Date × Poste", "1 248", "QuantitéPlanifiée, Fabriquée, Rebut (pièce), Heures", "Plan > 0 ; 0 <= Rebut <= Fabriquée"],
            ["Qualite.csv", "1 contrôle de lot", "621", "QuantitéContrôlée, Défectueuse (pièce), CauseDéfaut", "Ctrl > 0 ; 0 <= Déf <= Ctrl ; OF valide"],
            ["Maintenance.csv", "1 intervention", "231", "Type (Corrective/Prév.), HeuresArrêt, Réparation, CoûtTND", "Durées/coûts >= 0 ; Clôture >= Ouverture"],
            ["Calendrier_Ouverture", "Machine × Mois", "96", "JoursOuvrés, HeuresPlanifiéesOuverture (h)", "31 744 h total ; base KPI 4"],
            ["Mouvements_Stock.csv", "1 mouvement signé", "1 662", "TypeMouvement, Quantité (> 0), Sens (+1 / -1)", "QuantitéSignée = Quantité × Sens"],
            ["Commandes_Fournisseurs", "1 ligne commande", "433", "Dates Cmd/Prom/Réc, QteCmd, QteReçue, PrixTND, Statut", "Cmd > 0 ; Réception >= Commande"],
        ],
        [1850, 1550, 650, 2950, 2360], font_size_pt=7.8
    )

    doc.add_heading("3.2 Préparation Power Query, règles de contrôle et KPI 10", level=2)
    doc.add_paragraph(
        "Conformément à la règle empirique 1-10-100 du Chapitre 6 (corriger une erreur en aval coûte 100 fois plus qu'à la saisie), la couche Power Query (`03_PowerBI/Requetes_PowerQuery.m`) applique dix étapes structurées : import UTF-8 paramétré (`pDossierSources`), typage explicite, nettoyage trim/casse et conversion de dates locales, remplacement des champs optionnels vides par « Non renseigné », déduplication exacte sur clé primaire, jointures internes anti-orphelins vers les dimensions, filtrage des règles métier bloquantes en quarantaine, désactivation du chargement des requêtes intermédiaires (`stg_*`) et requête de synthèse dynamique (`SYNTHÈSE_QUALITÉ_DONNÉES`)."
    )
    doc.add_image(os.path.join(CAP_DIR, "chart5_qualite_donnees.png"), "Figure 2 — Taux d'erreurs bloquantes interceptées avant Power Query (KPI 10 = 0,67 %) vs état nettoyé (0,00 %).", width_inches=6.2)
    q_rows = [
        [x["Table"], fmt_int(x["LignesBrutes"]), str(x["LignesBloquantes"]), str(x["LignesAnomaliesMineures"]), fmt_int(x["LignesNettoyees"]), f"{fmt_dec(x['TauxErreurBloquantePct'])} %", "0,00 %"]
        for x in D["qualite_donnees_synthese"]
    ]
    k10 = k["KPI10_Taux_erreurs_donnees_avant_pct"]
    q_rows.append(["TOTAL FAITS", fmt_int(k10["brutes"]), str(k10["bloquantes"]), str(k10["mineures"]), fmt_int(k10["nettoyees"]), f"{fmt_dec(k10['valeur'])} %", "0,00 %"])
    doc.add_table(["Table évaluée", "Brutes", "Bloquantes", "Mineures", "Nettoyées", "KPI 10 Avant", "Après PQ"], q_rows, [2160, 1000, 1100, 1000, 1100, 1500, 1500], font_size_pt=8.1)
    doc.add_paragraph(
        "Le détail ligne par ligne des 48 anomalies traitées (8 doublons exacts, 6 clés étrangères orphelines `P99`/`M99`/`A99`/`OF-INCONNU`, 14 violations de bornes numériques ou chronologiques et 20 corrections de casse, d'espaces, de date ou de champs vides) est consigné dans `02_Preparation/Journal_qualite_donnees.xlsx`."
    )

    doc.add_heading("3.3 Modèle en étoile et réconciliation des totaux", level=2)
    doc.add_paragraph(
        "Les six tables de faits possèdent des grains distincts : les fusionner en table plate provoquerait un produit cartésien et multiplierait artificiellement les sommes de production ou d'heures d'arrêt. Le modèle en étoile (Figure 3) conserve six faits séparés reliés aux six dimensions partagées par des relations un-à-plusieurs (`1 : *`) à filtre à sens unique. Pour éviter tout chemin de filtrage ambigu, la dimension `DIM_LIGNE` filtre `FAIT_PRODUCTION` directement et filtre `FAIT_MAINTENANCE` et `FAIT_OUVERTURE_MACHINE` via `DIM_MACHINE`. Aucune relation active directe n'est créée entre `FAIT_PRODUCTION` et `FAIT_QUALITÉ`."
    )
    doc.add_image(os.path.join(ANNEX_DIR, "Schema_modele_etoile.png"), "Figure 3 — Modèle en étoile Power BI : 6 dimensions partagées et 6 tables de faits à grains distincts.", width_inches=6.4)

    doc.add_heading("3.4 Fiches méthodologiques des dix KPI (Formules, Dénominateurs et Cibles)", level=2)
    doc.add_paragraph(
        "Chaque KPI suit les critères du Chapitre 3 (défini, mesurable automatiquement, actionnable, comparable, fiable) et utilise `DIVIDE(numérateur, dénominateur, BLANK())` en DAX afin de ne jamais afficher `0 %` sur un dénominateur nul :"
    )
    kpi_fiches = [
        ["KPI 1 · Atteinte plan (%)", "Tenue des volumes planifiés", "SUM(Fabriquée) / SUM(Planifiée) × 100", "Uniquement OF avec Plan > 0 ; unité homogène pièce ; hebdo/mensuel ; cible >= 95 %"],
        ["KPI 2 · Taux de rebut (%)", "Pertes matière directes en ligne", "SUM(Rebut) / SUM(Fabriquée) × 100", "Fabriquée > 0 ; sous-ensemble fabriqué, non additionné à Qualité ; cible <= 3 %"],
        ["KPI 3 · Non-conformité (%)", "Défauts sur lots inspectés", "SUM(Défectueuse) / SUM(Contrôlée) × 100", "Quantité contrôlée > 0 uniquement (pas prod. totale) ; cible <= 2,5 %"],
        ["KPI 4 · Disponibilité (%)", "Part des heures planifiées utiles", "(OuverturePlan - ArrêtCorrectif) / OuverturePlan × 100", "Dénominateur Calendrier_Ouverture (31 744 h) ; révisions préventives hors arrêt subi ; cible >= 90 %"],
        ["KPI 5 · MTTR (heures)", "Durée moyenne de réparation", "SUM(Réparation corr. clôturée) / Nb clôturées", "Exclut les 2 interventions « En cours » (reportées à part) ; cible <= 4,0 h"],
        ["KPI 6 · Sous seuil (%)", "Risque de rupture au 31/12/2025", "Nb articles StockFin < Seuil / Nb actifs seuil > 0", "Solde = StockInitial + SUM(QuantitéSignée) ; suivi ruptures (<= 0) visé à 0 %"],
        ["KPI 7 · Rotation stock", "Vitesse d'écoulement annuelle", "Conso annuelle TND / Stock moyen mensuel TND", "Calculé en TND au global et en unités physiques par article (pas d'addition kg+litre+pièce)"],
        ["KPI 8 · Reçues à temps (%)", "Ponctualité sur livraisons", "Lignes reçues complètes <= Promesse / Échues reçues", "Exclut annulées et commandes non échues (promesse > 31/12/2025) ; cible >= 95 %"],
        ["KPI 9 · Service OTIF (%)", "Ponctualité + complétude", "Lignes reçues complètes <= Promesse / Toutes échues", "Les partielles et retards non reçus restent au dénominateur ; cible >= 90 %"],
        ["KPI 10 · Erreurs données (%)", "Fiabilité des sources brutes", "Lignes >= 1 erreur bloquante / Lignes brutes × 100", "Une ligne compte 1 fois max ; mesurée avant (0,67 %) et après PQ (0,00 %)"],
    ]
    doc.add_table(["KPI", "Objectif décisionnel", "Formule de calcul", "Règle de dénominateur, exclusions et cible pédagogique"], kpi_fiches, [1600, 1750, 2650, 3360], font_size_pt=7.8)
    doc.add_page_break()

    # =========================================================================
    # CHAPITRE 4 — RÉSULTATS ET REPORTING
    # =========================================================================
    doc.add_heading("Chapitre 4 — Résultats et reporting", level=1)
    doc.add_heading("4.1 Conception du tableau de bord à 5 pages", level=2)
    doc.add_paragraph(
        "Pour éviter la surcharge d'indicateurs (règle des 5 à 8 KPI par audience du Chapitre 3) et protéger la lecture contre les biais (moyennes lissées, données périmées), la restitution s'organise en cinq pages navigables avec segments synchronisés (Mois, Ligne, Fournisseur), bouton « Effacer les filtres », date de dernière actualisation (31/12/2025) et bandeau permanent « Cas fictif — Données simulées 2025 » :"
    )
    doc.add_bullet("Page 1 — Synthèse Direction : ", "Cinq cartes KPI stratégiques, courbe mensuelle Planifié vs Fabriqué, tableau d'alertes prioritaires et encadré analytique.")
    doc.add_bullet("Page 2 — Production & Qualité : ", "Ventilation des volumes et taux par ligne (L1–L3) et produit (P01–P06), distinction explicite rebut vs non-conformité et diagramme de Pareto des causes.")
    doc.add_bullet("Page 3 — Maintenance & Machines : ", "Incidents correctifs, heures d'arrêt, coûts simulés, MTTR, classement des huit machines et tendance mensuelle des pannes.")
    doc.add_bullet("Page 4 — Stocks & Approvisionnement : ", "Articles sous seuil ou en rupture, rotation valorisée et individuelle, performance OTIF des dix fournisseurs avec rappel des dénominateurs.")
    doc.add_bullet("Page 5 — Qualité des Données & Décisions : ", "Audit avant/après Power Query (KPI 10), matrice d'actions hiérarchisées et bloc Limites & Hypothèses.")

    doc.add_heading("4.2 Tableau de bord consolidé des 10 KPI calculés sur 2025", level=2)
    kpi_res_rows = [
        ["KPI 1", "Atteinte du plan", f"{fmt_dec(k['KPI01_Taux_atteinte_plan_pct']['valeur'])} %", ">= 95,0 %", "27 700 444 / 28 859 400 pcs", "Conforme global, mais L2 à 92,75 %"],
        ["KPI 2", "Taux de rebut", f"{fmt_dec(k['KPI02_Taux_rebut_pct']['valeur'])} %", "<= 3,0 %", "726 040 / 27 700 444 pcs", "Conforme global, mais L2 à 3,79 %"],
        ["KPI 3", "Non-conformité contrôle", f"{fmt_dec(k['KPI03_Taux_non_conformite_pct']['valeur'])} %", "<= 2,5 %", "39 249 / 1 908 238 pcs", "P03 (3,44 %) et P01 (3,05 %) hors cible"],
        ["KPI 4", "Disponibilité machines", f"{fmt_dec(k['KPI04_Disponibilite_machines_pct']['valeur'])} %", ">= 90,0 %", "30 701,1 / 31 744 h", "M04 tombe à 86,81 % (523,4 h arrêt)"],
        ["KPI 5", "MTTR correctif", f"{fmt_dec(k['KPI05_MTTR_correctif_heures']['valeur'])} h", "<= 4,0 h", "194 clôturées (2 en cours)", "M04 atteint 6,21 h par panne"],
        ["KPI 6", "Sous seuil (31/12)", f"{fmt_dec(k['KPI06_Couverture_sous_seuil_pct']['valeur'])} %", "<= 10,0 %", "2 / 15 articles (2 ruptures)", "Écart : A02 et A15 à stock 0"],
        ["KPI 7", "Rotation stock (TND)", f"{fmt_dec(k['KPI07_Rotation_stock_valeur']['valeur'])} /an", "4–10 /an", "1 612,3 k / 629,8 k TND", "Sur-stockage A06/A04, tension A02/A15"],
        ["KPI 8", "Reçues à temps", f"{fmt_dec(k['KPI08_Ponctualite_commandes_pct']['valeur'])} %", ">= 95,0 %", "330 / 413 lignes", "Écart majeur (-15,1 pts vs cible)"],
        ["KPI 9", "Service OTIF", f"{fmt_dec(k['KPI09_OTIF_fournisseurs_pct']['valeur'])} %", ">= 90,0 %", "330 / 414 lignes échues", "Écart (-10,3 pts) dû à F04 et F07"],
        ["KPI 10", "Erreurs données avant PQ", f"{fmt_dec(k['KPI10_Taux_erreurs_donnees_avant_pct']['valeur'])} %", "0,00 %", "28 bloq. / 4 195 brutes", "0,00 % résiduel après Power Query"],
    ]
    doc.add_table(["KPI", "Indicateur", "Résultat 2025", "Cible", "Numérateur / Dénominateur", "Constat d'interprétation"], kpi_res_rows, [700, 1850, 1150, 950, 2150, 2560], font_size_pt=8.0)

    doc.add_heading("4.3 Résultats Production et Qualité (Pages 1 & 2)", level=2)
    doc.add_paragraph(
        "Sur l'exercice 2025, 1 239 ordres de fabrication valides totalisent 27 700 444 pièces fabriquées pour 28 859 400 planifiées (écart net de -1 158 956 pièces, soit 95,98 %). La Figure 4 met en évidence une saisonnalité marquée : entre janvier et mai puis entre octobre et décembre, l'atteinte mensuelle oscille entre 96,33 % et 97,13 % avec un taux de rebut inférieur à 2,51 %. De juin à septembre en revanche, l'atteinte descend sous la barre des 95 % (creux à 94,20 % en septembre) pendant que le rebut culmine à 2,99 %."
    )
    doc.add_image(os.path.join(CAP_DIR, "chart1_prod_mensuel.png"), "Figure 4 — Évolution mensuelle Planifié vs Fabriqué et décrochage estival (juin–septembre 2025).", width_inches=6.3)

    prod_detail_rows = []
    for pid, pinfo in dim_prod.items():
        pp = D["production_par_produit"][pid]
        qp = D["qualite_par_produit"][pid]
        prod_detail_rows.append([
            f"{pid} ({pinfo['LignePrincipale']})", pinfo["LibelléProduit"],
            fmt_int(pp["plan"]), fmt_int(pp["fab"]), f"{fmt_dec(pp['atteinte_pct'])} %",
            f"{fmt_dec(pp['rebut_pct'])} %", f"{fmt_dec(qp['nc_pct'])} %"
        ])
    doc.add_table(["Produit", "Libellé", "Planifié", "Fabriqué", "Atteinte", "Rebut ligne", "NC contrôle"], prod_detail_rows, [1050, 2550, 1250, 1250, 1050, 1100, 1110], font_size_pt=8.0)
    doc.add_paragraph(
        "La ventilation par produit et par ligne confirme que L1 (97,54 % d'atteinte, 2,10 % de rebut) et L3 (97,40 %, 2,11 %) respectent largement leurs cibles. À l'opposé, la ligne L2 (Injection/Soufflage) n'atteint que 92,75 % du plan et concentre 321 433 pièces rebutées (3,79 %, soit 44,3 % des rebuts totaux de l'usine) réparties sur P01, P02 et P03. Sur les 615 contrôles qualité (1 908 238 pièces inspectées), 39 249 pièces défectueuses sont relevées (2,06 % global, mais 3,44 % sur P03 et 3,05 % sur P01). Comme l'illustre la Figure 5, trois causes concentrent 78,9 % des non-conformités : bavure de moulage (14 690 pcs, 37,4 %), épaisseur irrégulière (10 464 pcs, 26,7 %) et déformation thermique (5 819 pcs, 14,8 %)."
    )
    doc.add_image(os.path.join(CAP_DIR, "chart2_lignes_qualite.png"), "Figure 5 — Performance par ligne et diagramme de Pareto des causes de non-conformité.", width_inches=6.3)

    doc.add_heading("4.4 Résultats Maintenance et Disponibilité des Machines (Page 3)", level=2)
    doc.add_paragraph(
        "L'historique nettoyé compte 227 interventions (196 correctives, 31 préventives) pour un coût simulé cumulé de 216 785,24 TND. Deux interventions ouvertes fin décembre restent « En cours » et sont exclues du calcul du MTTR (3,96 h sur 194 pannes correctives clôturées). La Figure 6 et le tableau ci-dessous montrent que la disponibilité globale (96,71 %) dissimule un goulet critique sur M04."
    )
    mach_perf_rows = [
        [
            mid, m["LibelléMachine"], m["LigneID"], str(m["NbIncidentsCorrectifs"]),
            f"{fmt_dec(m['HeuresArretNonPlan'], 1)} h", f"{fmt_dec(m['DisponibilitePct'])} %",
            f"{fmt_dec(m['MTTRCorrectifHeures'])} h", f"{fmt_dec(m['CoutTotalTND'], 0)} TND"
        ]
        for mid, m in D["maintenance_par_machine"].items()
    ]
    doc.add_table(["ID", "Machine", "Ligne", "Pannes", "Arrêts", "Dispo.", "MTTR", "Coût simulé"], mach_perf_rows, [650, 2400, 700, 800, 1050, 1100, 1000, 1660], font_size_pt=8.0)
    doc.add_image(os.path.join(CAP_DIR, "chart3_maintenance_machines.png"), "Figure 6 — Arrêts par machine (M04 = 50,2 % du total) et pic estival juin–août 2025.", width_inches=6.3)
    doc.add_paragraph(
        "M04 (Souffleuse S1) totalise 523,38 h d'arrêt sur 1 042,89 h (50,2 %), une disponibilité de 86,81 % (en dessous du seuil de 90 %), un MTTR de 6,21 h (plus du double des machines récentes) et 105 751 TND de coût simulé. En juillet et août, les arrêts mensuels de l'usine culminent à 176,83 h et 162,69 h sous l'effet de fuites hydrauliques et de surchauffes moteur sur M04."
    )

    doc.add_heading("4.5 Résultats Stocks et Fiabilité Fournisseurs (Page 4)", level=2)
    doc.add_paragraph(
        "Au 31/12/2025, 2 des 15 références (13,33 %, supérieur au seuil de 10 %) tombent sous leur seuil de réapprovisionnement et atteignent une rupture complète (stock = 0) : A02 (Résine HDPE soufflage lait, seuil 2 200 kg, rotation 6,72 tours/an) et A15 (Joint haute pression buse, seuil 35 pièces, rotation 9,12 tours/an liée aux pannes M04). À l'inverse, A06 (rPET, 0,94 tour/an) et A04 (PS choc, 1,36 tour/an) présentent des stocks excédentaires en clôture, abaissant la rotation globale valorisée à 2,56 tours/an (1 612,3 kTND consommés sur 629,8 kTND de stock moyen)."
    )
    doc.add_image(os.path.join(CAP_DIR, "chart4_stocks_fournisseurs.png"), "Figure 7 — Articles les plus tendus au 31/12/2025 et taux OTIF par fournisseur.", width_inches=6.3)
    doc.add_paragraph(
        "Sur 429 lignes de commandes nettoyées, 12 ont été annulées et 3 ont une date promise début janvier 2026 (non échues). Sur les 414 lignes échues non annulées, 330 sont livrées complètes à temps, soit 79,90 % de ponctualité sur réceptions (KPI 8) et 79,71 % d'OTIF global (KPI 9), loin de la cible de 90 %. Deux fournisseurs expliquent cet écart : F04 — Sfax Résines & Dérivés (fictif) avec 44,68 % d'OTIF (23 retards et 7 partielles sur 47 lignes) qui approvisionne A02, et F07 — Méditerranée Additifs (fictif) avec 53,33 % d'OTIF impliqué sur A07 et A15."
    )

    doc.add_heading("4.6 Lecture croisée transversale et distinction corrélation / causalité", level=2)
    doc.add_paragraph(
        "En croisant les dimensions Usage (qualité de saisie), Technique (disponibilité M04) et Métier (atteinte plan L2, rebuts, ruptures), un enchaînement plausible apparaît : la chaleur estivale et la vétusté de M04 coïncident avec les fuites/surchauffes de juin–août, allongeant les arrêts de L2, augmentant les rebuts de démarrage (bavures, déformation thermique) et consommant des joints A15, tandis que les retards de F04 et F07 fragilisent l'approvisionnement en HDPE (A02) et en joints (A15). Conformément à la méthodologie du cours (Chapitre 3), cette convergence constitue une hypothèse forte étayée par les données simulées, qui doit être confirmée par un diagnostic mécanique et qualité sur site avant d'affirmer une causalité exclusive."
    )
    doc.add_page_break()

    # =========================================================================
    # CHAPITRE 5 — RECOMMANDATIONS
    # =========================================================================
    doc.add_heading("Chapitre 5 — Recommandations", level=1)
    doc.add_heading("5.1 Analyse des causes racines (Ishikawa 6M et 5 Pourquoi)", level=2)
    doc.add_paragraph(
        "Avant de définir les actions, les outils d'analyse du Chapitre 6 (diagramme d'Ishikawa et 5 Pourquoi) ont été appliqués aux deux dérives majeures observées dans le modèle :"
    )
    doc.add_bullet("Dérive de L2 et M04 (Production, Maintenance, Qualité) : ", "Matériel (M04 âgée de 9 ans, joints A15 en rupture), Méthodes (seuils température/pression non standardisés sur P01/P03, révisions trimestrielles insuffisantes en été), Milieu (chaleur estivale juin–août), Données (aucun indicateur temps réel d'alerte MTTR par machine avant Power BI).")
    doc.add_bullet("Ruptures A02/A15 et sous-performance OTIF : ", "Pourquoi A02 et A15 sont-ils en rupture ? Consommation accrue + livraisons tardives/partielles. Pourquoi ? Dépendance excessive à F04 (44,7 % OTIF) et F07 (53,3 %). Pourquoi ? Absence de suivi hebdomadaire des commandes échues et seuils de sécurité statiques non recalculés selon le délai réel.")

    doc.add_heading("5.2 Matrice complète des recommandations priorisées", level=2)
    doc.add_paragraph(
        "La matrice ci-dessous hiérarchise cinq actions concrètes selon le rapport Valeur / Effort (Quick Wins P1 d'abord, puis projets structurants P2 et gouvernance P3) :"
    )
    rec_full = [
        ["P1 · Quick Win", "KPI 10 = 0,67 % (28 bloq., 20 min.)", "Listes déroulantes Excel, champs obligatoires, format ISO et règles PQ R01–R10", "Analyste BI (Pilote), Chefs de service", "Modèles Excel verrouillés, 2 h formation", "0 erreur bloquante, fin des écarts d'unités", "Contournement si saisie trop lourde", "KPI 10 = 0 % bloq. dès M1"],
        ["P1 · Urgent", "Ruptures A02/A15 ; OTIF F04 (44,7 %) & F07 (53,3 %)", "Rehausser stock sécurité A02/A15, transférer 40 % volumes vers F01/F03/F06, revue hebdo retards", "Resp. Achats & Magasinier", "Trésorerie BFR (~22 kTND), comité achats", "Suppression ruptures, OTIF >= 90 %", "Capacité de reprise chez F01/F03", "Ruptures = 0 % ; OTIF >= 90 % à M2"],
        ["P2 · Structurant", "M04 = 523,4 h arrêt (50,2 % usine), MTTR 6,21 h", "Plan préventif mensuel M04 (hydraulique/refroidissement) + dotation dédiée joints A15", "Resp. Maintenance & Techniciens", "Budget révision ~28 kTND + 6 kTND/an", "Dispo M04 >= 92 %, reprise L2 >= 95 %", "Immobilisation planifiée 1 j/mois", "Dispo M04 >= 92 % ; MTTR <= 4 h à M3"],
        ["P2 · Qualité", "Rebut L2 = 3,79 % ; 78,9 % défauts = 3 causes", "Standardiser paramètres moules P01/P03 et contrôle 1ère pièce systématique", "Resp. Qualité & Chef L2", "Outillage contrôle (~7 kTND), fiches poste", "Réduction rebut L2 sous 2,8 %", "Allongement temps démarrage OF", "Rebut L2 <= 2,8 % ; NC <= 2,5 % à M4"],
        ["P3 · Gouvernance", "Moyennes globales trompeuses & pas de data owners", "Nommer 1 data owner par service, revue mensuelle PDCA sur Power BI (données agrégées)", "Direction & Chefs de service", "1 h/mois comité pilotage BI", "Décisions tracées, conformité loi 2004-63", "Relâchement suivi après M6", "Actualisation < 24 h ; adoption >= 90 %"],
    ]
    doc.add_table(["Prio.", "Problème ciblé", "Action proposée", "Acteurs", "Ressources", "Bénéfice attendu", "Risque / Contrainte", "KPI suivi"], rec_full, [850, 1250, 1550, 1050, 1100, 1200, 1100, 1260], font_size_pt=7.2)

    doc.add_heading("5.3 Évaluation économique indicative (Hypothèses pédagogiques)", level=2)
    doc.add_paragraph(
        "Selon les méthodes du Chapitre 6 (ROI, Délai de récupération et VAN), le tableau suivant simule la rentabilité financière du programme d'amélioration sur un horizon de 3 ans avec un taux d'actualisation hypothétique de 10 %. Ces valeurs restent strictement illustratives."
    )
    doc.add_table(
        ["Poste financier (Hypothèse pédagogique)", "Montant simulé (TND)", "Hypothèse sous-jacente"],
        [
            ["Investissement initial total (Année 0)", "38 500 TND", "Formation/gabarits (3 500) + révision M04 & kit A15 (28 000) + contrôle L2 (7 000)"],
            ["Coût annuel récurrent (Maintenance préventive)", "6 000 TND / an", "Pièces et main-d'œuvre préventive mensuelle M04"],
            ["Gains bruts annuels estimés (arrêts + rebuts)", "65 500 TND / an", "Réduction de 45 % des arrêts M04 (~47 500) + économie rebuts L2 (~18 000)"],
            ["Gain net annuel (Gains - Coûts récurrents)", "59 500 TND / an", "Flux net de trésorerie annuel constant sur 3 ans"],
            ["Délai de récupération (Payback)", "0,65 an (~8 mois)", "38 500 / 59 500 = 0,647 an (inférieur à l'horizon 3 ans)"],
            ["ROI cumulé sur 3 ans", "363,6 %", "(3 × 59 500 - 38 500) / 38 500 × 100"],
            ["VAN à 10 % sur 3 ans (facteur 2,4869)", "+109 471 TND", "59 500 × 2,4869 - 38 500 > 0 (projet acceptable sous ces hypothèses)"],
        ],
        [3100, 1850, 4410], font_size_pt=8.2
    )

    doc.add_heading("5.4 Conduite du changement et cycle d'amélioration continue (PDCA)", level=2)
    doc.add_paragraph(
        "Pour éviter le rejet des nouveaux outils ou l'effet Goodhart (optimiser un indicateur au détriment de la réalité), le déploiement suit la boucle PDCA et les cinq étapes d'accompagnement du cours : (1) Sensibiliser chaque service aux écarts mesurés ; (2) Impliquer les chefs de ligne et magasiniers dans le paramétrage des gabarits ; (3) Former sur cas réels par sessions courtes de 45 min ; (4) Accompagner via un référent BI par service pendant le premier trimestre ; (5) Contrôler mensuellement en comité et ajuster les seuils d'alerte."
    )
    doc.add_page_break()

    # =========================================================================
    # CONCLUSION GÉNÉRALE & RÉFÉRENCES
    # =========================================================================
    doc.add_heading("Conclusion générale", level=1)
    doc.add_paragraph(
        "Ce projet répond à la problématique posée en démontrant qu'un système de pilotage décisionnel fondé sur des données nettoyées, normalisées et modélisées en étoile permet à TunisPack Industries de relier cinq processus industriels jusque-là cloisonnés. L'audit Power Query écarte 28 erreurs bloquantes sur 4 195 lignes brutes (KPI 10 ramené de 0,67 % à 0,00 %) et garantit l'intégrité des calculs DAX."
    )
    doc.add_paragraph(
        "L'apport décisif du tableau de bord à cinq pages réside dans sa capacité à dépasser l'illusion des moyennes globales : alors que l'atteinte du plan (95,98 %), le rebut (2,62 %) et la disponibilité (96,71 %) paraissent conformes à l'échelle de l'usine, l'analyse détaillée isole avec précision la souffleuse M04 (50,2 % des arrêts, disponibilité 86,81 %, MTTR 6,21 h), le décrochage estival de la ligne L2 (92,75 % d'atteinte, 3,79 % de rebut), les trois causes majoritaires de défauts qualité (78,9 % des non-conformités), la défaillance OTIF de F04 (44,68 %) et F07 (53,33 %) ainsi que les ruptures de fin d'exercice sur A02 et A15."
    )
    doc.add_paragraph(
        "Trois limites principales encadrent ces travaux : toutes les données et hypothèses financières sont synthétiques (graine 20250101) ; la modélisation suppose une réception unique par ligne de commande ; enfin, les indicateurs d'usage du tableau de bord (taux d'adoption, DAU/MAU) ne pourront être mesurés qu'après mise en service réelle auprès des équipes. En perspective, l'ouverture du kit Power BI sous Windows Desktop permettra de compiler le fichier `.pbix`, d'automatiser l'alimentation hebdomadaire depuis des formulaires contrôlés et de suivre la réduction effective des écarts via le cycle PDCA."
    )

    doc.add_heading("Références bibliographiques", level=1)
    doc.add_bullet("ESEN Manouba (2026) — ", "Cahier des charges Projets finaux, Information and Digital Systems Management, Année universitaire 2026–2027 (guide_projets_esen2026-1.pdf).")
    doc.add_bullet("Jlassi, I. (2026–2027) — ", "Supports de cours S5 Business Computing : Chapitre 1 (Comprendre le fonctionnement réel d'un SI), Chapitre 2 (Données et problèmes réels), Chapitre 3 & Partie 6 (Performance orientée usage et mesure équilibrée), Chapitre 4 (Dysfonctionnements et limites des SI), Chapitre 6 (Amélioration et optimisation des SI), ESEN Manouba.")
    doc.add_bullet("République Tunisienne (2004) — ", "Loi organique n° 2004-63 du 27 juillet 2004 relative à la protection des données à caractère personnel (INPDP).")
    doc.add_bullet("Microsoft Learn (2025) — ", "Documentation officielle Power Query (langage M), modélisation en étoile dans Power BI Desktop et référence des fonctions DAX (DIVIDE, CALCULATE, SUMX).")
    doc.add_bullet("Jeux de données du projet (2025) — ", "Jeux synthétiques TunisPack Industries (01_Donnees_sources/, graine 20250101), dictionnaire des données (Dictionnaire_donnees.xlsx) et journal qualité (Journal_qualite_donnees.xlsx).")
    doc.add_page_break()

    # =========================================================================
    # ANNEXES (Hors volume des 15-20 pages de contenu)
    # =========================================================================
    doc.add_heading("Annexes (Hors volume principal)", level=1)
    doc.add_heading("Annexe A — État détaillé des 15 articles en stock au 31/12/2025 (Données simulées)", level=2)
    art_rows = [
        [
            aid, a["LibelléArticle"], a["UnitéStock"], fmt_dec(a["StockCloture"], 0),
            fmt_dec(a["SeuilRéappro"], 0), fmt_dec(a["RotationAnnuelle"], 2),
            "RUPTURE" if a["EnRupture"] else ("Sous seuil" if a["SousSeuil"] else "OK")
        ]
        for aid, a in D["stock_par_article"].items()
    ]
    doc.add_table(["Code", "Article", "Unité", "Clôture 31/12", "Seuil", "Rot./an", "Statut"], art_rows, [750, 3200, 900, 1250, 1000, 1000, 1260], font_size_pt=8.0)

    doc.add_heading("Annexe B — Performance détaillée des 10 fournisseurs fictifs (2025)", level=2)
    f_rows = [
        [
            fid, f["NomFournisseurFictif"], f["CatégorieAchat"], str(f["LignesEchues"]),
            str(f["LignesOTIF"]), str(f["LignesPartielles"]), str(f["LignesEnRetard"]),
            f"{fmt_dec(f['TauxOTIFPct'])} %"
        ]
        for fid, f in D["fournisseurs_perf"].items()
    ]
    doc.add_table(["ID", "Fournisseur fictif", "Catégorie", "Échues", "OTIF", "Part.", "Retard", "Taux OTIF"], f_rows, [650, 2850, 1750, 750, 700, 700, 800, 1160], font_size_pt=8.0)

    doc.add_heading("Annexe C — Répartition des rôles et contributions (Groupe TunisPack)", level=2)
    doc.add_table(
        ["Membre", "Pôles principaux pris en charge", "Contribution orale (15 min)"],
        [
            ["Med Aziz Tabakh", "Cadrage, analyse SI & flux (Ch. 1–2), générateur Python, requêtes Power Query M, modèle en étoile et guide PBIX.", "~4 min 30 s + co-démonstration"],
            ["Wissal Jaafer", "Dictionnaire de données (13 tables), contrôles qualité & KPI 10, mesures DAX, réconciliation, recommandations (Ch. 3 & 5).", "~4 min 30 s"],
            ["Ikbel Matmati", "Tableau de bord 5 pages (HTML interactif & captures), mise en page rapport 15–20 p (Ch. 4, Intro, Résumé, Concl.) et support PPTX.", "~4 min 30 s + pilotage démo"],
        ],
        [1900, 5260, 2200], font_size_pt=8.5
    )

    doc.save(OUT_DOCX)


if __name__ == "__main__":
    main()
