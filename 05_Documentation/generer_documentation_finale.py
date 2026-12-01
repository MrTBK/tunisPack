#!/usr/bin/env python3
"""
Génère les livrables de documentation finale dans 05_Documentation/ en THÈME CLAIR STRICT :
  - Guide_Installation.pdf
  - Architecture_Projet.pdf
  - Checklist_Validation.xlsx
CAS FICTIF — DONNÉES SIMULÉES À DES FINS PÉDAGOGIQUES — EXERCICE 2025.
"""

import json
import os
import subprocess
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JSON_PATH = os.path.join(BASE, "04_Donnees", "Resume_metriques_reconciliees.json")
VIS_DIR = os.path.join(BASE, "05_Documentation", "Visuels_Light")
OUT_DOC = os.path.join(BASE, "05_Documentation")

sys.path.insert(0, os.path.join(BASE, "01_Rapport"))
sys.path.insert(0, os.path.join(BASE, "04_Donnees"))
from docx_helper_light import DocxLightBuilder
from xlsx_helper import write_xlsx

with open(JSON_PATH, "r", encoding="utf-8") as f:
    D = json.load(f)


def convert_docx_to_pdf(docx_path, out_dir):
    cmd = [
        "libreoffice",
        "-env:UserInstallation=file:///tmp/lo_profile",
        "--headless",
        "--convert-to",
        "pdf",
        "--outdir",
        out_dir,
        docx_path,
    ]
    subprocess.run(cmd, check=True)


def build_guide_installation():
    doc = DocxLightBuilder(
        header_text="TunisPack Industries — Guide d'Installation Power BI | ESEN Manouba 2026–2027",
        footer_text="Cas fictif — Données simulées à des fins pédagogiques (Exercice 2025)"
    )
    doc.add_heading("Guide d'Installation et d'Assemblage — Solution BI TunisPack", level=1)
    doc.add_callout(
        "Transparence environnement technique (Linux vs Windows Power BI Desktop)",
        "Tous les livrables sources (CSV UTF-8 bruts/nettoyés, scripts Power Query M complets, mesures DAX, schémas et captures haute résolution en thème clair des 5 pages) sont fournis. Microsoft Power BI Desktop n'étant pas disponible nativement sous Linux, aucun fichier binaire compilé .pbix n'a été généré automatiquement ; la procédure ci-dessous permet d'assembler le classeur .pbix en moins de 15 minutes sous Windows.",
        bg="F8FAFC", border_col="D97706"
    )

    doc.add_heading("1. Prérequis et inventaire des fichiers livrés", level=2)
    doc.add_bullet("Poste Windows : ", "Microsoft Power BI Desktop (version gratuite 64 bits, encodage UTF-8 et paramètres régionaux français activés).")
    doc.add_bullet("Arborescence requise : ", "conserver les 5 répertoires racine (01_Rapport/ à 05_Documentation/) sans renommer 03_Dashboard/ ni 04_Donnees/.")
    doc.add_table(
        ["Dossier", "Fichiers utilisés pour le montage Power BI", "Rôle"],
        [
            ["04_Donnees/CSV_Sources/", "5 CSV de faits + Calendrier_Ouverture_Machines.csv + Dimensions/*.csv", "Sources brutes testant les règles Power Query"],
            ["04_Donnees/CSV_Nettoyes/", "6 tables de faits nettoyées + Tables_Quarantaine_Rejets.csv", "Jeux de contrôle et comparaison"],
            ["03_Dashboard/Power_Query_Scripts.txt", "Requêtes M prêtes à copier (paramètre pDossierSources)", "Nettoyage, typage et filtrage anti-orphelins"],
            ["03_Dashboard/DAX_Measures.txt", "Mesures DAX formatées en français + table Mesures_KPI", "Tous les KPI avec DIVIDE() et exclusions"],
            ["03_Dashboard/Modele_Donnees.png", "Schéma visuel des relations 1:* et filtre sens unique", "Référence de montage de la vue Modèle"],
        ],
        [2400, 3960, 3000], font_size_pt=8.4
    )

    doc.add_heading("2. Procédure pas à pas dans Power BI Desktop", level=2)
    steps = [
        ("Étape 1 — Paramètre de chemin : ", "Ouvrir Power BI Desktop → Transformer les données → Gérer les paramètres → Créer un paramètre texte nommé pDossierSources contenant le chemin complet du dossier 04_Donnees\\CSV_Sources (ex. C:\\tunisPack\\04_Donnees\\CSV_Sources)."),
        ("Étape 2 — Requêtes Power Query (M) : ", "Dans l'Éditeur Power Query, créer une requête vide par table (6 dimensions + 6 faits + Table_Erreurs_Qualite), ouvrir l'Éditeur avancé et coller chaque bloc depuis 03_Dashboard/Power_Query_Scripts.txt. Appliquer et fermer."),
        ("Étape 3 — Marquage calendrier & relations : ", "Dans la vue Table, cliquer sur DIM_DATE → Marquer comme table de dates (colonne Date). Dans la vue Modèle, vérifier les relations 1:* à filtre unique conformément à 03_Dashboard/Modele_Donnees.png (aucune relation directe entre tables de faits)."),
        ("Étape 4 — Mesures DAX : ", "Créer la table calculée Mesures_KPI puis copier chaque mesure depuis 03_Dashboard/DAX_Measures.txt avec les formats numériques indiqués (0,00 %, #,##0, 0,00 h)."),
        ("Étape 5 — Thème Clair & 5 Pages : ", "Appliquer le thème clair officiel (#FFFFFF / #F8FAFC / #2563EB / #172B4D / #E2E8F0) puis reproduire les 5 pages et segments décrits dans 03_Dashboard/Dashboard_Page1..5.png (inclure la mention pédagogique en en-tête)."),
        ("Étape 6 — Contrôle de réconciliation : ", "Sans filtre, vérifier que les 6 KPI principaux affichent exactement : 27 700 444 pcs (95,98 %), 2,06 % non-conformité, 1 042,89 h d'arrêt (96,71 % dispo.), 2 ruptures (A02/A15) et 79,71 % d'OTIF."),
    ]
    for b, t in steps:
        doc.add_bullet(b, t, size_pt=9.4)

    tmp_docx = os.path.join("/tmp", "_tmp_Guide_Installation.docx")
    doc.save(tmp_docx)
    convert_docx_to_pdf(tmp_docx, OUT_DOC)
    os.rename(os.path.join(OUT_DOC, "_tmp_Guide_Installation.pdf"), os.path.join(OUT_DOC, "Guide_Installation.pdf"))
    os.remove(tmp_docx)
    print("PDF généré ->", os.path.join(OUT_DOC, "Guide_Installation.pdf"))


def build_architecture_projet():
    doc = DocxLightBuilder(
        header_text="TunisPack Industries — Architecture & Audit Technique | ESEN Manouba 2026–2027",
        footer_text="Cas fictif — Données simulées à des fins pédagogiques (Exercice 2025)"
    )
    doc.add_heading("Architecture du Projet et Bilan de Refonte — TunisPack BI", level=1)
    doc.add_paragraph(
        "Ce document synthétise l'architecture technique à quatre couches du projet décisionnel TunisPack Industries, l'organisation des livrables finaux et la correction des faiblesses identifiées lors de l'audit de la version v1."
    )

    doc.add_heading("1. Architecture décisionnelle en 4 couches (périmètre académique)", level=2)
    doc.add_image(os.path.join(VIS_DIR, "04_Architecture_BI.png"), "Architecture cible Power BI en thème clair.", width_inches=6.2)
    doc.add_image(os.path.join(VIS_DIR, "06_Modele_Donnees.png"), "Schéma dimensionnel en étoile : 6 dimensions partagées et 6 tables de faits.", width_inches=6.2)

    doc.add_heading("2. Audit v1 → v2 : améliorations apportées", level=2)
    doc.add_table(
        ["Domaine audité", "Faiblesse identifiée en v1", "Correction apportée en version finale"],
        [
            ["Identité visuelle", "Hétérogénéité partielle ou absence de charte unifiée sur certains visuels", "Thème Clair strict (#FFFFFF / #F8FAFC / #2563EB / #172B4D) sur 100 % des livrables"],
            ["Périmètre & livrables", "Scripts ou visuels dispersés entre v1, tentatives LaTeX et maquettes", "Nettoyage complet à la racine ; livraison unifiée Rapport + PPTX/PDF + Kit Power BI + Maquette HTML"],
            ["Métriques & productivité", "Chiffres de productivité inter-lignes approximatifs sur certains résumés", "Alignement strict sur Resume_metriques_reconciliees.json (L1 3 063, L2 2 396, L3 4 152 pcs/h)"],
            ["Pagination rapport", "4 pages avec débordement de 1 à 3 lignes isolées en fin de chapitre", "Refonte complète en thème clair exécutif (15 à 20 pages de corps principal)"],
            ["Dictionnaire & audit", "Formats CSV/TXT peu visuels pour les tableaux de contrôle", "Ajout des classeurs Light Theme Dictionnaire_Donnees.xlsx et Audit_Qualite_Donnees.xlsx"],
        ],
        [2000, 3500, 3860], font_size_pt=8.2
    )

    doc.add_heading("3. Organisation finale des répertoires (racine du dépôt)", level=2)
    doc.add_table(
        ["Répertoire", "Contenu final", "Statut"],
        [
            ["01_Rapport/", "Rapport_TunisPack_Final.docx & Rapport_TunisPack_Final.pdf + générateurs Python", "Validé (15–20 p. contenu)"],
            ["02_Presentation/", "Presentation_TunisPack_Final.pptx & .pdf (15 diapos) + Script_Oral_15_Minutes.docx", "Validé (15 min / 3 orateurs)"],
            ["03_Dashboard/", "DAX_Measures.txt, Power_Query_Scripts.txt, Modele_Donnees.png, captures & maquette HTML", "Validé (kit Power BI complet)"],
            ["04_Donnees/", "CSV_Sources (13 fichiers), CSV_Nettoyes, TunisPack_Donnees_Finales.xlsx, Dictionnaire & Audit", "Validé (4 167 lignes propres)"],
            ["05_Documentation/", "Guide_Installation.pdf, Architecture_Projet.pdf, Checklist_Validation.xlsx & visuels", "Validé (Thème Clair 100 %)"],
        ],
        [2000, 5260, 2100], font_size_pt=8.4
    )

    tmp_docx = os.path.join("/tmp", "_tmp_Architecture_Projet.docx")
    doc.save(tmp_docx)
    convert_docx_to_pdf(tmp_docx, OUT_DOC)
    os.rename(os.path.join(OUT_DOC, "_tmp_Architecture_Projet.pdf"), os.path.join(OUT_DOC, "Architecture_Projet.pdf"))
    os.remove(tmp_docx)
    print("PDF généré ->", os.path.join(OUT_DOC, "Architecture_Projet.pdf"))


def build_checklist_validation():
    k = D["kpi"]
    k10 = k["KPI10_Taux_erreurs_donnees_avant_pct"]
    sheets = [
        (
            "Checklist_Livrables",
            ["Catégorie", "Critère vérifié", "Valeur / Preuve constatée", "Statut"],
            [
                ["Langue", "100 % français (hormis acronymes KPI, MTTR, OTIF, DAX expliqués)", "Vérifié sur rapport, PPTX, dashboard et documentation", "Validé"],
                ["Thème visuel", "Thème Clair strict (#FFFFFF / #F8FAFC / #2563EB) sans fond sombre", "Vérifié visuellement sur toutes pages PDF/PPTX/PNG/XLSX", "Validé"],
                ["Données", "Traçabilité déterministe (seed 20250101) et 0 valeur aberrante chargée", f"{k10['brutes']} brutes → {k10['bloquantes']} bloquantes écartées → {k10['nettoyees']} valides (100 %)", "Validé"],
                ["Modèle étoile", "6 dimensions partagées + 6 tables de faits sans fusion ni lien N:N", "Modele_Donnees.png & Power_Query_Scripts.txt cohérents", "Validé"],
                ["Dashboard", "5 pages Power BI fonctionnelles + kit M/DAX + captures HD", "Pages 1 à 5 inspectées sans chevauchement (.pbix à assembler sous Windows)", "Validé (kit prêt)"],
                ["Rapport ESEN", "Volume contenu principal strictement entre 15 et 20 pages", "15 pages de contenu principal + garde + sommaire + 3 annexes (20 p. total)", "Validé"],
                ["Présentation", "15 diapositives en thème clair + script oral minuté 15 minutes", "3 orateurs × 5 diapositives × 5 min", "Validé"],
            ],
        ),
        (
            "Reconciliation_KPI",
            ["Code KPI", "Indicateur", "Valeur réconciliée 2025", "Numérateur / Dénominateur exacts", "Cible", "Statut"],
            [
                ["KPI 1", "Taux de réalisation production", "95,98 %", "27 700 444 / 28 859 400 pcs", ">= 95 %", "Conforme"],
                ["KPI 1b", "Productivité moyenne (L1/L2/L3)", "3 029,6 pcs/h (3 063 / 2 396 / 4 152)", "27 700 444 pcs / 9 143,24 h", "Suivi comparatif", "L2 sous-performante"],
                ["KPI 2", "Taux de rebut ligne", "2,62 %", "726 040 / 27 700 444 pcs", "<= 3,0 %", "Alerte L2 (3,79 %)"],
                ["KPI 3", "Taux de non-conformité contrôle", "2,06 %", "39 249 / 1 908 238 pcs (615 lots)", "<= 2,5 %", "Alerte P03/P01"],
                ["KPI 3b", "Taux de conformité contrôle", "97,94 %", "1 868 989 / 1 908 238 pcs", ">= 97,5 %", "Conforme"],
                ["KPI 4", "Disponibilité machines", "96,71 %", "(31 744 - 1 042,89) / 31 744 h", ">= 90 %", "Alerte M04 (86,81 %)"],
                ["KPI 5", "MTTR correctif (clôturées)", "3,96 h", "Moyenne sur 194 pannes clôturées (2 en cours exclues)", "<= 4,0 h", "Alerte M04 (6,21 h)"],
                ["KPI 6", "Rotation des stocks", "2,56 tours/an", "1 612 321,45 / 629 810,64 TND", "4–6 tours/an", "A04/A06 surstock"],
                ["KPI 7", "Articles sous seuil / Ruptures", "2 / 15 (13,33 %)", "A02 (HDPE) et A15 (Joint buse) = 0", "0 rupture", "Critique"],
                ["KPI 8", "Ponctualité réceptions", "79,90 %", "330 / 413 réceptions reçues à temps", ">= 95 %", "Critique (F04/F07)"],
                ["KPI 9", "Service OTIF fournisseurs", "79,71 %", "330 / 414 commandes échues (12 ann. + 3 janv. 26 excl.)", ">= 90 %", "Critique (F04/F07)"],
                ["KPI 10", "Qualité des données (avant → après)", "99,33 % → 100,00 %", "28 bloquantes écartées sur 4 195 brutes", "100 % après PQ", "Conforme"],
            ],
        ),
    ]
    out_xlsx = os.path.join(OUT_DOC, "Checklist_Validation.xlsx")
    write_xlsx(out_xlsx, sheets)
    print("XLSX généré ->", out_xlsx)


if __name__ == "__main__":
    build_guide_installation()
    build_architecture_projet()
    build_checklist_validation()
