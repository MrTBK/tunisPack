#!/usr/bin/env python3
"""
Générateur déterministe des données simulées pour TunisPack Industries (2025).
CAS FICTIF — DONNÉES ENTIÈREMENT SYNTHÉTIQUES À VISÉE PÉDAGOGIQUE.
Graine fixe : 20250101
"""

import csv
import datetime
import os
import random

SEED = 20250101
BASE_DIR = "/home/tbk/Projects/tunisPack/TunisPack_BI/01_Donnees_sources"
DIM_DIR = os.path.join(BASE_DIR, "Dimensions")

MOIS_FR = {
    1: "Janvier", 2: "Février", 3: "Mars", 4: "Avril",
    5: "Mai", 6: "Juin", 7: "Juillet", 8: "Août",
    9: "Septembre", 10: "Octobre", 11: "Novembre", 12: "Décembre"
}

# Jours fériés tunisiens fixes/approximatifs retenus comme hypothèse pédagogique pour 2025
JOURS_FERIES_2025 = {
    "2025-01-01", "2025-01-14", "2025-03-20", "2025-03-31", "2025-04-01",
    "2025-04-09", "2025-05-01", "2025-06-06", "2025-06-07", "2025-07-25",
    "2025-08-13", "2025-09-05", "2025-10-15"
}


def write_csv(path, fieldnames, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Écrit {len(rows)} lignes -> {path}")


def generer_dim_date():
    start = datetime.date(2024, 11, 1)
    end = datetime.date(2026, 1, 31)
    rows = []
    cur = start
    while cur <= end:
        iso = cur.isoformat()
        est_ouvre = "Oui" if (cur.weekday() < 5 and iso not in JOURS_FERIES_2025) else "Non"
        rows.append({
            "DateID": iso,
            "Date": cur.strftime("%d/%m/%Y"),
            "Année": cur.year,
            "Trimestre": f"T{(cur.month - 1) // 3 + 1}",
            "MoisNo": cur.month,
            "Mois": MOIS_FR[cur.month],
            "AnnéeMois": f"{cur.year}-{cur.month:02d}",
            "Semaine": int(cur.strftime("%V")),
            "Jour": cur.day,
            "EstOuvré": est_ouvre,
        })
        cur += datetime.timedelta(days=1)
    write_csv(
        os.path.join(DIM_DIR, "DIM_DATE.csv"),
        ["DateID", "Date", "Année", "Trimestre", "MoisNo", "Mois", "AnnéeMois", "Semaine", "Jour", "EstOuvré"],
        rows,
    )
    return rows


def generer_dimensions():
    produits = [
        {"ProduitID": "P01", "Référence": "EMB-PET-150", "LibelléProduit": "Bouteille PET 1,5 L Eau", "Catégorie": "Boissons", "Unité": "pièce", "LignePrincipale": "L2", "SeuilQualitéCible": 0.025},
        {"ProduitID": "P02", "Référence": "EMB-PET-050", "LibelléProduit": "Bouteille PET 0,5 L Jus", "Catégorie": "Boissons", "Unité": "pièce", "LignePrincipale": "L2", "SeuilQualitéCible": 0.025},
        {"ProduitID": "P03", "Référence": "EMB-HDPE-100", "LibelléProduit": "Flacon HDPE 1 L Lait", "Catégorie": "Produits laitiers", "Unité": "pièce", "LignePrincipale": "L2", "SeuilQualitéCible": 0.030},
        {"ProduitID": "P04", "Référence": "EMB-PP-500", "LibelléProduit": "Barquette PP 500 g", "Catégorie": "Agroalimentaire", "Unité": "pièce", "LignePrincipale": "L1", "SeuilQualitéCible": 0.030},
        {"ProduitID": "P05", "Référence": "EMB-PS-125", "LibelléProduit": "Pot Yaourt PS 125 g", "Catégorie": "Produits laitiers", "Unité": "pièce", "LignePrincipale": "L1", "SeuilQualitéCible": 0.025},
        {"ProduitID": "P06", "Référence": "EMB-BOU-28", "LibelléProduit": "Bouchon PEHD 28 mm", "Catégorie": "Fermetures", "Unité": "pièce", "LignePrincipale": "L3", "SeuilQualitéCible": 0.020},
    ]
    write_csv(
        os.path.join(DIM_DIR, "DIM_PRODUIT.csv"),
        ["ProduitID", "Référence", "LibelléProduit", "Catégorie", "Unité", "LignePrincipale", "SeuilQualitéCible"],
        produits,
    )

    lignes = [
        {"LigneID": "L1", "LibelléLigne": "Ligne 1 — Extrusion & Thermoformage", "Site": "Ben Arous (Site fictif)", "CapacitéThéoriqueParHeure": 4200},
        {"LigneID": "L2", "LibelléLigne": "Ligne 2 — Injection & Soufflage", "Site": "Ben Arous (Site fictif)", "CapacitéThéoriqueParHeure": 3600},
        {"LigneID": "L3", "LibelléLigne": "Ligne 3 — Conditionnement & Bouchonnerie", "Site": "Ben Arous (Site fictif)", "CapacitéThéoriqueParHeure": 5500},
    ]
    write_csv(
        os.path.join(DIM_DIR, "DIM_LIGNE.csv"),
        ["LigneID", "LibelléLigne", "Site", "CapacitéThéoriqueParHeure"],
        lignes,
    )

    machines = [
        {"MachineID": "M01", "LibelléMachine": "Extrudeuse E1", "LigneID": "L1", "TypeMachine": "Extrusion feuille", "DateMiseEnService": "2019-03-15"},
        {"MachineID": "M02", "LibelléMachine": "Thermoformeuse T1", "LigneID": "L1", "TypeMachine": "Thermoformage", "DateMiseEnService": "2020-06-10"},
        {"MachineID": "M03", "LibelléMachine": "Thermoformeuse T2", "LigneID": "L1", "TypeMachine": "Thermoformage", "DateMiseEnService": "2021-11-05"},
        {"MachineID": "M04", "LibelléMachine": "Souffleuse S1 (ancienne)", "LigneID": "L2", "TypeMachine": "Soufflage PET/HDPE", "DateMiseEnService": "2016-02-20"},
        {"MachineID": "M05", "LibelléMachine": "Souffleuse S2", "LigneID": "L2", "TypeMachine": "Soufflage PET/HDPE", "DateMiseEnService": "2022-04-12"},
        {"MachineID": "M06", "LibelléMachine": "Presse Injection Préformes I1", "LigneID": "L2", "TypeMachine": "Injection", "DateMiseEnService": "2020-09-01"},
        {"MachineID": "M07", "LibelléMachine": "Presse Bouchons B1", "LigneID": "L3", "TypeMachine": "Injection rapide", "DateMiseEnService": "2021-01-18"},
        {"MachineID": "M08", "LibelléMachine": "Empileuse & Contrôle C1", "LigneID": "L3", "TypeMachine": "Finition", "DateMiseEnService": "2023-05-22"},
    ]
    write_csv(
        os.path.join(DIM_DIR, "DIM_MACHINE.csv"),
        ["MachineID", "LibelléMachine", "LigneID", "TypeMachine", "DateMiseEnService"],
        machines,
    )

    articles = [
        {"ArticleID": "A01", "RéférenceArticle": "MP-PET-01", "LibelléArticle": "Résine PET vierge alimentaire", "Famille": "Résines", "UnitéStock": "kg", "StockInitial": 4800, "SeuilRéapprovisionnement": 2500, "StockCible": 6000, "CoûtUnitaireMoyenTND": 4.20, "StatutArticle": "Actif"},
        {"ArticleID": "A02", "RéférenceArticle": "MP-HDPE-02", "LibelléArticle": "Résine HDPE soufflage lait", "Famille": "Résines", "UnitéStock": "kg", "StockInitial": 2600, "SeuilRéapprovisionnement": 2200, "StockCible": 5200, "CoûtUnitaireMoyenTND": 4.65, "StatutArticle": "Actif"},
        {"ArticleID": "A03", "RéférenceArticle": "MP-PP-03", "LibelléArticle": "Granulés PP thermoformage", "Famille": "Résines", "UnitéStock": "kg", "StockInitial": 4200, "SeuilRéapprovisionnement": 2000, "StockCible": 5000, "CoûtUnitaireMoyenTND": 3.90, "StatutArticle": "Actif"},
        {"ArticleID": "A04", "RéférenceArticle": "MP-PS-04", "LibelléArticle": "Polystyrène PS choc", "Famille": "Résines", "UnitéStock": "kg", "StockInitial": 3100, "SeuilRéapprovisionnement": 1500, "StockCible": 3800, "CoûtUnitaireMoyenTND": 4.10, "StatutArticle": "Actif"},
        {"ArticleID": "A05", "RéférenceArticle": "MP-PEHD-05", "LibelléArticle": "Résine PEHD haute fluidité", "Famille": "Résines", "UnitéStock": "kg", "StockInitial": 3500, "SeuilRéapprovisionnement": 1600, "StockCible": 4200, "CoûtUnitaireMoyenTND": 4.35, "StatutArticle": "Actif"},
        {"ArticleID": "A06", "RéférenceArticle": "MP-RPET-06", "LibelléArticle": "Granulés rPET recyclés", "Famille": "Résines", "UnitéStock": "kg", "StockInitial": 2200, "SeuilRéapprovisionnement": 1200, "StockCible": 3000, "CoûtUnitaireMoyenTND": 3.50, "StatutArticle": "Actif"},
        {"ArticleID": "A07", "RéférenceArticle": "ADD-COL-BL", "LibelléArticle": "Colorant Blanc Titane", "Famille": "Additifs & Colorants", "UnitéStock": "kg", "StockInitial": 420, "SeuilRéapprovisionnement": 300, "StockCible": 700, "CoûtUnitaireMoyenTND": 18.50, "StatutArticle": "Actif"},
        {"ArticleID": "A08", "RéférenceArticle": "ADD-COL-BE", "LibelléArticle": "Colorant Bleu Boisson", "Famille": "Additifs & Colorants", "UnitéStock": "kg", "StockInitial": 380, "SeuilRéapprovisionnement": 180, "StockCible": 450, "CoûtUnitaireMoyenTND": 16.00, "StatutArticle": "Actif"},
        {"ArticleID": "A09", "RéférenceArticle": "ADD-UV-09", "LibelléArticle": "Additif stabilisant Anti-UV", "Famille": "Additifs & Colorants", "UnitéStock": "kg", "StockInitial": 290, "SeuilRéapprovisionnement": 140, "StockCible": 350, "CoûtUnitaireMoyenTND": 22.00, "StatutArticle": "Actif"},
        {"ArticleID": "A10", "RéférenceArticle": "ADD-LUB-10", "LibelléArticle": "Lubrifiant alimentaire moules", "Famille": "Additifs & Colorants", "UnitéStock": "litre", "StockInitial": 160, "SeuilRéapprovisionnement": 80, "StockCible": 200, "CoûtUnitaireMoyenTND": 28.00, "StatutArticle": "Actif"},
        {"ArticleID": "A11", "RéférenceArticle": "CON-FILM-11", "LibelléArticle": "Film étirable palettisation", "Famille": "Consommables & Emballage", "UnitéStock": "rouleau", "StockInitial": 190, "SeuilRéapprovisionnement": 90, "StockCible": 220, "CoûtUnitaireMoyenTND": 24.50, "StatutArticle": "Actif"},
        {"ArticleID": "A12", "RéférenceArticle": "CON-CART-12", "LibelléArticle": "Carton intercalaire 120x80", "Famille": "Consommables & Emballage", "UnitéStock": "pièce", "StockInitial": 1800, "SeuilRéapprovisionnement": 800, "StockCible": 2200, "CoûtUnitaireMoyenTND": 1.35, "StatutArticle": "Actif"},
        {"ArticleID": "A13", "RéférenceArticle": "CON-ETIQ-13", "LibelléArticle": "Étiquette lot traçabilité", "Famille": "Consommables & Emballage", "UnitéStock": "pièce", "StockInitial": 9500, "SeuilRéapprovisionnement": 4000, "StockCible": 11000, "CoûtUnitaireMoyenTND": 0.12, "StatutArticle": "Actif"},
        {"ArticleID": "A14", "RéférenceArticle": "CON-ENCR-14", "LibelléArticle": "Encre marquage jet industriel", "Famille": "Consommables & Emballage", "UnitéStock": "litre", "StockInitial": 95, "SeuilRéapprovisionnement": 40, "StockCible": 110, "CoûtUnitaireMoyenTND": 65.00, "StatutArticle": "Actif"},
        {"ArticleID": "A15", "RéférenceArticle": "CON-JOIN-15", "LibelléArticle": "Joint haute pression buse", "Famille": "Consommables & Emballage", "UnitéStock": "pièce", "StockInitial": 48, "SeuilRéapprovisionnement": 35, "StockCible": 80, "CoûtUnitaireMoyenTND": 34.00, "StatutArticle": "Actif"},
    ]
    write_csv(
        os.path.join(DIM_DIR, "DIM_ARTICLE.csv"),
        ["ArticleID", "RéférenceArticle", "LibelléArticle", "Famille", "UnitéStock", "StockInitial", "SeuilRéapprovisionnement", "StockCible", "CoûtUnitaireMoyenTND", "StatutArticle"],
        articles,
    )

    fournisseurs = [
        {"FournisseurID": "F01", "NomFournisseurFictif": "PolyMaghreb Distribution (fictif)", "Région": "Grand Tunis", "CatégorieAchat": "Résines", "DélaiContractuelJours": 7},
        {"FournisseurID": "F02", "NomFournisseurFictif": "Carthage Polymères SARL (fictif)", "Région": "Ben Arous", "CatégorieAchat": "Résines", "DélaiContractuelJours": 6},
        {"FournisseurID": "F03", "NomFournisseurFictif": "Tunisie Plasturgie Négoce (fictif)", "Région": "Nabeul", "CatégorieAchat": "Résines", "DélaiContractuelJours": 8},
        {"FournisseurID": "F04", "NomFournisseurFictif": "Sfax Résines & Dérivés (fictif)", "Région": "Sfax", "CatégorieAchat": "Résines", "DélaiContractuelJours": 9},
        {"FournisseurID": "F05", "NomFournisseurFictif": "Bizerte Chimie Industrielle (fictif)", "Région": "Bizerte", "CatégorieAchat": "Additifs & Colorants", "DélaiContractuelJours": 7},
        {"FournisseurID": "F06", "NomFournisseurFictif": "Sahel Pigments & Maîtres (fictif)", "Région": "Sousse", "CatégorieAchat": "Additifs & Colorants", "DélaiContractuelJours": 8},
        {"FournisseurID": "F07", "NomFournisseurFictif": "Méditerranée Additifs (fictif)", "Région": "Grand Tunis", "CatégorieAchat": "Additifs & Colorants", "DélaiContractuelJours": 10},
        {"FournisseurID": "F08", "NomFournisseurFictif": "Atlas Conditionnement Pro (fictif)", "Région": "Ariana", "CatégorieAchat": "Consommables & Emballage", "DélaiContractuelJours": 5},
        {"FournisseurID": "F09", "NomFournisseurFictif": "Cap Bon Emballage & Papier (fictif)", "Région": "Nabeul", "CatégorieAchat": "Consommables & Emballage", "DélaiContractuelJours": 6},
        {"FournisseurID": "F10", "NomFournisseurFictif": "MecaPlast Pièces Techniques (fictif)", "Région": "Ben Arous", "CatégorieAchat": "Consommables & Emballage", "DélaiContractuelJours": 7},
    ]
    write_csv(
        os.path.join(DIM_DIR, "DIM_FOURNISSEUR.csv"),
        ["FournisseurID", "NomFournisseurFictif", "Région", "CatégorieAchat", "DélaiContractuelJours"],
        fournisseurs,
    )

    return produits, lignes, machines, articles, fournisseurs


def generer_calendrier_ouverture(dim_dates, machines):
    # Heures d'ouverture planifiées par machine et par mois = nb jours ouvrés du mois * 16h (2 postes)
    # Hypothèse : arrêt annuel léger en août (-16h pour maintenance préventive générale)
    jours_par_mois = {}
    for d in dim_dates:
        if d["Année"] == 2025 and d["EstOuvré"] == "Oui":
            jours_par_mois[d["MoisNo"]] = jours_par_mois.get(d["MoisNo"], 0) + 1

    rows = []
    for m in machines:
        for mois in range(1, 13):
            heures_base = jours_par_mois[mois] * 16
            if mois == 8:
                heures_base -= 16  # Maintenance annuelle d'août planifiée hors ouverture
            rows.append({
                "CalendrierID": f"CAL-{m['MachineID']}-2025-{mois:02d}",
                "DateRéférenceID": f"2025-{mois:02d}-01",
                "AnnéeMois": f"2025-{mois:02d}",
                "MachineID": m["MachineID"],
                "LigneID": m["LigneID"],
                "JoursOuvrés": jours_par_mois[mois],
                "HeuresPlanifiéesOuverture": float(heures_base),
            })
    write_csv(
        os.path.join(BASE_DIR, "Calendrier_Ouverture_Machines.csv"),
        ["CalendrierID", "DateRéférenceID", "AnnéeMois", "MachineID", "LigneID", "JoursOuvrés", "HeuresPlanifiéesOuverture"],
        rows,
    )
    return rows


def generer_cibles_kpi():
    cibles = [
        {"KPI_ID": "KPI01", "NomKPI": "Taux d'atteinte du plan de production", "Unité": "%", "ValeurCible": 95.0, "SeuilAlerte": 90.0, "SensCible": "Supérieur ou égal", "Fréquence": "Hebdomadaire / Mensuel", "Justification": "Seuil pédagogique standard de tenue de planning industriel."},
        {"KPI_ID": "KPI02", "NomKPI": "Taux de rebut", "Unité": "%", "ValeurCible": 3.0, "SeuilAlerte": 4.0, "SensCible": "Inférieur ou égal", "Fréquence": "Quotidien / Mensuel", "Justification": "Seuil pédagogique de maîtrise matière en plasturgie."},
        {"KPI_ID": "KPI03", "NomKPI": "Taux de non-conformité au contrôle", "Unité": "%", "ValeurCible": 2.5, "SeuilAlerte": 3.5, "SensCible": "Inférieur ou égal", "Fréquence": "Hebdomadaire / Mensuel", "Justification": "Seuil pédagogique de conformité lots agroalimentaires."},
        {"KPI_ID": "KPI04", "NomKPI": "Disponibilité opérationnelle des machines", "Unité": "%", "ValeurCible": 90.0, "SeuilAlerte": 85.0, "SensCible": "Supérieur ou égal", "Fréquence": "Mensuel", "Justification": "Seuil pédagogique sur heures planifiées d'ouverture."},
        {"KPI_ID": "KPI05", "NomKPI": "Durée moyenne de réparation (MTTR)", "Unité": "heures", "ValeurCible": 4.0, "SeuilAlerte": 5.5, "SensCible": "Inférieur ou égal", "Fréquence": "Mensuel", "Justification": "Cible indicative d'efficacité d'intervention maintenance."},
        {"KPI_ID": "KPI06", "NomKPI": "Couverture sous seuil de réapprovisionnement", "Unité": "%", "ValeurCible": 10.0, "SeuilAlerte": 20.0, "SensCible": "Inférieur ou égal", "Fréquence": "Hebdomadaire / Clôture", "Justification": "Limiter les articles en tension et viser 0 % en rupture."},
        {"KPI_ID": "KPI07", "NomKPI": "Rotation du stock (en valeur TND)", "Unité": "tours/an", "ValeurCible": 6.0, "SeuilAlerte": 4.0, "SensCible": "Zone cible (4 à 10)", "Fréquence": "Mensuel / Annuel", "Justification": "Suivi de fluidité sans exposer aux ruptures."},
        {"KPI_ID": "KPI08", "NomKPI": "Taux de lignes de commande reçues à temps", "Unité": "%", "ValeurCible": 95.0, "SeuilAlerte": 88.0, "SensCible": "Supérieur ou égal", "Fréquence": "Mensuel", "Justification": "Ponctualité des lignes entièrement réceptionnées."},
        {"KPI_ID": "KPI09", "NomKPI": "Taux de service fournisseur complet et à temps (OTIF)", "Unité": "%", "ValeurCible": 90.0, "SeuilAlerte": 82.0, "SensCible": "Supérieur ou égal", "Fréquence": "Mensuel", "Justification": "Ponctualité et complétude cumulées sur commandes échues."},
        {"KPI_ID": "KPI10", "NomKPI": "Taux d'erreurs de données détectées", "Unité": "%", "ValeurCible": 0.0, "SeuilAlerte": 2.0, "SensCible": "Tendre vers 0 %", "Fréquence": "À chaque actualisation", "Justification": "Fiabilité des données sources avant et après Power Query."},
    ]
    write_csv(
        os.path.join(BASE_DIR, "Cibles_KPI.csv"),
        ["KPI_ID", "NomKPI", "Unité", "ValeurCible", "SeuilAlerte", "SensCible", "Fréquence", "Justification"],
        cibles,
    )


def main():
    rng = random.Random(SEED)
    dim_dates = generer_dim_date()
    produits, lignes, machines, articles, fournisseurs = generer_dimensions()
    generer_calendrier_ouverture(dim_dates, machines)
    generer_cibles_kpi()

    workdays_2025 = [d for d in dim_dates if d["Année"] == 2025 and d["EstOuvré"] == "Oui"]

    # ---------------------------------------------------------
    # 1. PRODUCTION (FAIT_PRODUCTION)
    # ---------------------------------------------------------
    prod_rows = []
    prod_counter = 1
    # Répartition par jour ouvré : ~5 ordres/jour couvrant L1, L2, L3
    for d in workdays_2025:
        mois = d["MoisNo"]
        # L1 : P04 ou P05 (2 ordres/jour ou alternance)
        ordres_jour = [
            ("L1", "P04", "Matin", 22000),
            ("L1", "P05", "Après-midi", 25000),
            ("L2", "P01", "Matin", 19000),
            ("L2", "P03" if d["Jour"] % 2 == 0 else "P02", "Après-midi", 17500),
            ("L3", "P06", "Matin" if d["Jour"] % 2 == 1 else "Après-midi", 32000),
        ]
        for ligne_id, prod_id, poste, base_qte in ordres_jour:
            q_plan = int(round(base_qte * rng.uniform(0.90, 1.12), -2))
            h_plan = 8.0

            # Récit industriel : L2 dérive en été (juin-sept) à cause de M04 + matières
            if ligne_id == "L2" and mois in (6, 7, 8, 9):
                taux_real = rng.uniform(0.82, 0.94)
                taux_rebut = rng.uniform(0.038, 0.062)
                h_fonct = round(h_plan * rng.uniform(0.76, 0.92), 2)
            elif ligne_id == "L2":
                taux_real = rng.uniform(0.91, 0.99)
                taux_rebut = rng.uniform(0.025, 0.040)
                h_fonct = round(h_plan * rng.uniform(0.86, 0.97), 2)
            else:
                taux_real = rng.uniform(0.94, 1.01)
                taux_rebut = rng.uniform(0.014, 0.028)
                h_fonct = round(h_plan * rng.uniform(0.90, 0.99), 2)

            q_fab = int(round(q_plan * taux_real))
            q_reb = int(round(q_fab * taux_rebut))

            prod_rows.append({
                "ProductionID": f"OF-2025-{prod_counter:04d}",
                "DateID": d["DateID"],
                "Poste": poste,
                "ProduitID": prod_id,
                "LigneID": ligne_id,
                "QuantitéPlanifiée": q_plan,
                "QuantitéFabriquée": q_fab,
                "QuantitéRebut": q_reb,
                "HeuresPlanifiées": h_plan,
                "HeuresFonctionnement": h_fonct,
                "_MoisNo": mois,
            })
            prod_counter += 1

    # Copie propre avant injection d'anomalies pour construire Qualité sur des OF valides
    valid_prod_sample = [r for r in prod_rows]

    # Injection d'anomalies contrôlées dans Production.csv
    # a) 4 cas de casse/espaces corrigeables
    prod_rows[12]["LigneID"] = " l2 "
    prod_rows[45]["ProduitID"] = " p03"
    prod_rows[88]["Poste"] = "matin "
    prod_rows[120]["DateID"] = "18/02/2025"  # format jj/mm/aaaa texte récupérable
    # b) 3 doublons exacts
    prod_rows.append(dict(prod_rows[20]))
    prod_rows.append(dict(prod_rows[250]))
    prod_rows.append(dict(prod_rows[600]))
    # c) 2 valeurs manquantes Poste (remplacées par "Non renseigné")
    prod_rows[310]["Poste"] = ""
    prod_rows[510]["Poste"] = ""
    # d) 6 erreurs bloquantes (mises en quarantaine dans Power Query)
    prod_rows[70]["QuantitéRebut"] = prod_rows[70]["QuantitéFabriquée"] + 450  # Rebut > Fabriqué
    prod_rows[190]["QuantitéPlanifiée"] = 0  # Plan nul
    prod_rows[340]["QuantitéFabriquée"] = -1200  # Quantité négative
    prod_rows[490]["ProduitID"] = "P99"  # Clé étrangère orpheline
    prod_rows[720]["QuantitéRebut"] = -80  # Rebut négatif
    prod_rows[890]["DateID"] = "2026-03-10"  # Date hors période 2025

    for r in prod_rows:
        r.pop("_MoisNo", None)
    write_csv(
        os.path.join(BASE_DIR, "Production.csv"),
        ["ProductionID", "DateID", "Poste", "ProduitID", "LigneID", "QuantitéPlanifiée", "QuantitéFabriquée", "QuantitéRebut", "HeuresPlanifiées", "HeuresFonctionnement"],
        prod_rows,
    )

    # ---------------------------------------------------------
    # 2. QUALITÉ (FAIT_QUALITÉ)
    # ---------------------------------------------------------
    # Exclure les lignes qui seront corrompues en prod pour l'échantillon de base
    corrupted_of = {
        prod_rows[70]["ProductionID"], prod_rows[190]["ProductionID"],
        prod_rows[340]["ProductionID"], prod_rows[490]["ProductionID"],
        prod_rows[720]["ProductionID"], prod_rows[890]["ProductionID"],
        prod_rows[120]["ProductionID"],
    }
    eligible_of = [r for r in valid_prod_sample if r["ProductionID"] not in corrupted_of]
    checked_of = [r for idx, r in enumerate(eligible_of) if idx % 2 == 0]  # ~50% des lots contrôlés

    causes_poids = [
        ("Bavure moulage", 0.38),
        ("Épaisseur irrégulière", 0.27),
        ("Déformation thermique", 0.16),
        ("Défaut teinte", 0.11),
        ("Étanchéité", 0.08),
    ]
    causes_list = [c for c, _ in causes_poids]
    weights_list = [w for _, w in causes_poids]

    qual_rows = []
    for idx, of in enumerate(checked_of, start=1):
        q_ctrl = int(round(of["QuantitéFabriquée"] * rng.uniform(0.10, 0.18)))
        q_ctrl = max(200, q_ctrl)
        mois = int(of["DateID"][5:7])

        if of["ProduitID"] in ("P01", "P03") and mois in (6, 7, 8, 9):
            taux_def = rng.uniform(0.028, 0.052)
        elif of["LigneID"] == "L2":
            taux_def = rng.uniform(0.018, 0.034)
        else:
            taux_def = rng.uniform(0.010, 0.022)

        q_def = int(round(q_ctrl * taux_def))
        if q_def == 0:
            cause = "Aucune"
            res = "Conforme"
        else:
            cause = rng.choices(causes_list, weights=weights_list, k=1)[0]
            res = "Non conforme" if (q_def / q_ctrl) > 0.025 else "Sous réserve"

        qual_rows.append({
            "ControleID": f"CQ-2025-{idx:04d}",
            "DateID": of["DateID"],
            "ProductionID": of["ProductionID"],
            "ProduitID": of["ProduitID"],
            "QuantitéContrôlée": q_ctrl,
            "QuantitéDéfectueuse": q_def,
            "CauseDéfaut": cause,
            "RésultatContrôle": res,
        })

    # Anomalies volontaires dans Qualite.csv
    qual_rows[15]["RésultatContrôle"] = " conforme "
    qual_rows[42]["RésultatContrôle"] = "NON CONFORME"
    qual_rows[95]["ProduitID"] = " p01 "
    qual_rows[130]["CauseDéfaut"] = ""  # Non renseigné
    qual_rows[210]["CauseDéfaut"] = ""
    # Doublons exacts
    qual_rows.append(dict(qual_rows[50]))
    qual_rows.append(dict(qual_rows[300]))
    # Erreurs bloquantes (quarantaine)
    qual_rows[80]["QuantitéDéfectueuse"] = qual_rows[80]["QuantitéContrôlée"] + 120  # Défectueuse > Contrôlée
    qual_rows[175]["QuantitéContrôlée"] = 0  # Contrôlée nulle
    qual_rows[260]["QuantitéDéfectueuse"] = -15  # Négatif
    qual_rows[350]["ProductionID"] = "OF-INCONNU"  # Orphelin

    write_csv(
        os.path.join(BASE_DIR, "Qualite.csv"),
        ["ControleID", "DateID", "ProductionID", "ProduitID", "QuantitéContrôlée", "QuantitéDéfectueuse", "CauseDéfaut", "RésultatContrôle"],
        qual_rows,
    )

    # ---------------------------------------------------------
    # 3. MAINTENANCE (FAIT_MAINTENANCE)
    # ---------------------------------------------------------
    maint_rows = []
    int_idx = 1

    # Interventions préventives planifiées (1 par machine par trimestre = 32)
    for m in machines:
        for q_month in (2, 5, 8, 11):
            day = rng.randint(10, 22)
            dt = datetime.date(2025, q_month, day)
            while dt.weekday() >= 5 or dt.isoformat() in JOURS_FERIES_2025:
                dt += datetime.timedelta(days=1)
            h_rep = round(rng.uniform(2.0, 3.5), 2)
            maint_rows.append({
                "InterventionID": f"INT-2025-{int_idx:04d}",
                "DateOuvertureID": dt.isoformat(),
                "DateClotureID": dt.isoformat(),
                "MachineID": m["MachineID"],
                "TypeIntervention": "Préventive",
                "CausePanne": "Révision planifiée",
                "HeuresArrêt": 0.0,  # Planifiée hors heures ouverture
                "HeuresRéparation": h_rep,
                "CoûtTND": round(180 + h_rep * 65 + rng.uniform(50, 220), 2),
                "Statut": "Clôturée",
            })
            int_idx += 1

    # Interventions correctives (pannes subies) : concentration sur M04 (Souffleuse S1) en été
    corr_counts = {
        "M01": 16, "M02": 18, "M03": 15,
        "M04": 62, "M05": 24, "M06": 28,
        "M07": 21, "M08": 14,
    }
    pannes_m04 = ["Fuite hydraulique", "Surchauffe moteur", "Capteur défaillant", "Usure moule"]
    pannes_gen = ["Capteur défaillant", "Bourrage", "Usure moule", "Fuite hydraulique", "Surchauffe moteur"]

    for mid, count in corr_counts.items():
        for k in range(count):
            # M04 pique entre juin et septembre
            if mid == "M04" and k < int(count * 0.60):
                mois = rng.choice([6, 7, 8, 9])
            else:
                mois = rng.randint(1, 12)
            cand_days = [d for d in workdays_2025 if d["MoisNo"] == mois]
            d_open = rng.choice(cand_days)
            dt_open = datetime.date.fromisoformat(d_open["DateID"])

            if mid == "M04":
                h_rep = round(rng.uniform(3.8, 8.2), 2)
                h_arr = round(h_rep + rng.uniform(1.2, 3.5), 2)  # Attente pièce + redémarrage
                cause = rng.choice(pannes_m04)
                cout = round(450 + h_rep * 110 + rng.uniform(250, 950), 2)
            elif mid in ("M05", "M06"):
                h_rep = round(rng.uniform(2.0, 5.2), 2)
                h_arr = round(h_rep + rng.uniform(0.5, 1.8), 2)
                cause = rng.choice(pannes_gen)
                cout = round(250 + h_rep * 95 + rng.uniform(120, 550), 2)
            else:
                h_rep = round(rng.uniform(1.2, 3.8), 2)
                h_arr = round(h_rep + rng.uniform(0.3, 1.2), 2)
                cause = rng.choice(pannes_gen)
                cout = round(180 + h_rep * 85 + rng.uniform(80, 350), 2)

            # 4 interventions fin décembre restent ouvertes ("En cours")
            if mois == 12 and dt_open.day >= 26 and mid in ("M04", "M06", "M02") and len([x for x in maint_rows if x["Statut"] == "En cours"]) < 4:
                statut = "En cours"
                dt_close_str = ""
                h_rep = 0.0
            else:
                statut = "Clôturée"
                delta_d = 1 if h_arr > 8 else 0
                dt_close = min(datetime.date(2025, 12, 31), dt_open + datetime.timedelta(days=delta_d))
                dt_close_str = dt_close.isoformat()

            maint_rows.append({
                "InterventionID": f"INT-2025-{int_idx:04d}",
                "DateOuvertureID": dt_open.isoformat(),
                "DateClotureID": dt_close_str,
                "MachineID": mid,
                "TypeIntervention": "Corrective",
                "CausePanne": cause,
                "HeuresArrêt": h_arr,
                "HeuresRéparation": h_rep,
                "CoûtTND": cout,
                "Statut": statut,
            })
            int_idx += 1

    # Anomalies volontaires dans Maintenance.csv
    maint_rows[8]["Statut"] = "clôturée "
    maint_rows[35]["TypeIntervention"] = "corrective"
    maint_rows[72]["CausePanne"] = ""
    # Doublon exact
    maint_rows.append(dict(maint_rows[40]))
    # Erreurs bloquantes (quarantaine)
    maint_rows[18]["HeuresArrêt"] = -4.5
    maint_rows[55]["DateClotureID"] = "2024-12-01"  # Clôture < Ouverture
    maint_rows[90]["MachineID"] = "M99"  # Orphelin

    write_csv(
        os.path.join(BASE_DIR, "Maintenance.csv"),
        ["InterventionID", "DateOuvertureID", "DateClotureID", "MachineID", "TypeIntervention", "CausePanne", "HeuresArrêt", "HeuresRéparation", "CoûtTND", "Statut"],
        maint_rows,
    )

    # ---------------------------------------------------------
    # 4. COMMANDES FOURNISSEURS (FAIT_COMMANDE)
    # ---------------------------------------------------------
    # Mapping article -> fournisseurs possibles
    art_fourn = {
        "A01": ["F01", "F02"], "A02": ["F04", "F03"], "A03": ["F01", "F03"],
        "A04": ["F02", "F03"], "A05": ["F01", "F04"], "A06": ["F02", "F04"],
        "A07": ["F07", "F05"], "A08": ["F05", "F06"], "A09": ["F06", "F07"],
        "A10": ["F05", "F07"], "A11": ["F08", "F09"], "A12": ["F09", "F08"],
        "A13": ["F08", "F09"], "A14": ["F08", "F10"], "A15": ["F10", "F07"],
    }
    fourn_delai = {f["FournisseurID"]: f["DélaiContractuelJours"] for f in fournisseurs}
    art_dict = {a["ArticleID"]: a for a in articles}

    cmd_rows = []
    receptions_reelles = []  # Pour alimenter FAIT_STOCK_MOUVEMENT de manière cohérente
    cmd_num = 1
    ligne_num = 1

    for mois in range(1, 13):
        # Environ 34-36 lignes de commandes par mois (~420 lignes sur l'année)
        for art in articles:
            aid = art["ArticleID"]
            nb_cmd_mois = 3 if art["Famille"] == "Résines" else 2
            for n in range(nb_cmd_mois):
                fid = art_fourn[aid][n % len(art_fourn[aid])]
                day = rng.randint(2, 26)
                dt_cmd = datetime.date(2025, mois, day)
                dt_prom = dt_cmd + datetime.timedelta(days=fourn_delai[fid])

                # Quantité commandée réaliste selon famille
                if art["Famille"] == "Résines":
                    q_cmd = rng.choice([1500, 2000, 2500, 3000])
                elif aid in ("A07", "A08", "A09"):
                    q_cmd = rng.choice([150, 200, 250])
                elif aid == "A13":
                    q_cmd = rng.choice([4000, 5000, 6000])
                elif aid == "A12":
                    q_cmd = rng.choice([600, 800, 1000])
                elif aid == "A15":
                    q_cmd = rng.choice([25, 30, 40])
                else:
                    q_cmd = rng.choice([50, 80, 100])

                # Cas particulier fin décembre : commandes non encore échues (DatePromesse > 2025-12-31)
                if dt_prom > datetime.date(2025, 12, 31):
                    statut = "En attente"
                    dt_rec_str = ""
                    q_rec = 0
                else:
                    # 2% annulées
                    if rng.random() < 0.02:
                        statut = "Annulée"
                        dt_rec_str = ""
                        q_rec = 0
                    else:
                        # F04 et F07 ont de mauvais résultats (surtout T3/T4)
                        prob_retard = 0.36 if fid in ("F04", "F07") else 0.07
                        prob_partiel = 0.14 if fid in ("F04", "F07") else 0.03
                        is_late = rng.random() < prob_retard
                        is_partial = rng.random() < prob_partiel

                        if is_late:
                            retard_j = rng.randint(2, 11)
                            dt_rec = dt_prom + datetime.timedelta(days=retard_j)
                        else:
                            dt_rec = dt_prom - datetime.timedelta(days=rng.randint(0, 2))

                        # Si retard dépasse 31/12/2025 -> En attente échue en retard !
                        if dt_rec > datetime.date(2025, 12, 31):
                            statut = "En attente"
                            dt_rec_str = ""
                            q_rec = 0
                        elif is_partial:
                            statut = "Partielle"
                            dt_rec_str = dt_rec.isoformat()
                            q_rec = int(round(q_cmd * rng.uniform(0.65, 0.85)))
                        else:
                            statut = "Reçue"
                            dt_rec_str = dt_rec.isoformat()
                            q_rec = q_cmd

                prix_u = round(art["CoûtUnitaireMoyenTND"] * rng.uniform(0.95, 1.05), 2)
                cid = f"CMD-2025-{cmd_num:04d}"
                lid = f"LC-{ligne_num:04d}"
                cmd_rows.append({
                    "LigneCommandeID": lid,
                    "CommandeID": cid,
                    "FournisseurID": fid,
                    "ArticleID": aid,
                    "DateCommandeID": dt_cmd.isoformat(),
                    "DatePromesseID": dt_prom.isoformat(),
                    "DateRéceptionID": dt_rec_str,
                    "QuantitéCommandée": q_cmd,
                    "QuantitéReçue": q_rec,
                    "PrixUnitaireTND": prix_u,
                    "Statut": statut,
                })
                if q_rec > 0 and dt_rec_str:
                    receptions_reelles.append((dt_rec_str, aid, q_rec, lid))
                cmd_num += 1
                ligne_num += 1

    # Anomalies volontaires dans Commandes_Fournisseurs.csv
    cmd_rows[10]["Statut"] = "reçue "
    cmd_rows[33]["Statut"] = "ANNULÉE"
    cmd_rows[66]["FournisseurID"] = " f04"
    # Doublon exact
    cmd_rows.append(dict(cmd_rows[25]))
    # Erreurs bloquantes (quarantaine)
    cmd_rows[140]["QuantitéCommandée"] = 0
    cmd_rows[220]["DateRéceptionID"] = "2024-11-15"  # Réception < Commande
    cmd_rows[315]["QuantitéReçue"] = -10

    write_csv(
        os.path.join(BASE_DIR, "Commandes_Fournisseurs.csv"),
        ["LigneCommandeID", "CommandeID", "FournisseurID", "ArticleID", "DateCommandeID", "DatePromesseID", "DateRéceptionID", "QuantitéCommandée", "QuantitéReçue", "PrixUnitaireTND", "Statut"],
        cmd_rows,
    )

    # ---------------------------------------------------------
    # 5. MOUVEMENTS DE STOCK (FAIT_STOCK_MOUVEMENT)
    # ---------------------------------------------------------
    # Construction cohérente : entrées = réceptions réelles + sorties hebdomadaires calibrées
    # pour illustrer tensions/ruptures sur A02 (Résine HDPE) et A15 (Joint buse) et sous-seuil sur A07
    stock_courant = {a["ArticleID"]: float(a["StockInitial"]) for a in articles}
    entrées_par_date_art = {}
    for dt_str, aid, q_rec, ref in receptions_reelles:
        entrées_par_date_art.setdefault((dt_str, aid), []).append((q_rec, ref))

    mvt_rows = []
    mvt_idx = 1

    # Consommation cible par sortie (2 sorties par semaine pour résines/additifs, 1 par semaine pour consommables)
    conso_moy_sortie = {
        "A01": 620, "A02": 510, "A03": 520, "A04": 390, "A05": 430, "A06": 290,
        "A07": 42, "A08": 34, "A09": 28, "A10": 15,
        "A11": 30, "A12": 290, "A13": 1600, "A14": 14, "A15": 11,
    }

    for d in [x for x in dim_dates if x["Année"] == 2025]:
        dt_str = d["DateID"]
        dt_obj = datetime.date.fromisoformat(dt_str)

        # 1) Entrées fournisseurs du jour
        for art in articles:
            aid = art["ArticleID"]
            for q_rec, ref in entrées_par_date_art.get((dt_str, aid), []):
                stock_courant[aid] += q_rec
                mvt_rows.append({
                    "MouvementID": f"MVT-2025-{mvt_idx:05d}",
                    "DateID": dt_str,
                    "ArticleID": aid,
                    "TypeMouvement": "Entrée",
                    "Quantité": float(q_rec),
                    "Sens": 1,
                    "RéférenceSource": ref,
                })
                mvt_idx += 1

        # 2) Sorties production (mardi et vendredi pour résines/additifs, mercredi pour consommables)
        if d["EstOuvré"] == "Oui":
            wd = dt_obj.weekday()
            for art in articles:
                aid = art["ArticleID"]
                do_sortie = (art["Famille"] != "Consommables & Emballage" and wd in (1, 4)) or (art["Famille"] == "Consommables & Emballage" and wd == 2)
                if not do_sortie:
                    continue

                base_c = conso_moy_sortie[aid]
                # Accentuer la consommation A02 (rebuts L2 été), A07 et A15 (pannes M04) pour créer tensions réalistes
                if aid == "A02" and d["MoisNo"] >= 7:
                    q_out = round(base_c * rng.uniform(1.05, 1.32), 0)
                elif aid == "A15" and d["MoisNo"] in (7, 8, 9, 11, 12):
                    q_out = round(base_c * rng.uniform(1.15, 1.50), 0)
                elif aid == "A07" and d["MoisNo"] >= 9:
                    q_out = round(base_c * rng.uniform(1.05, 1.25), 0)
                else:
                    q_out = round(base_c * rng.uniform(0.85, 1.12), 0)

                # Ne pas descendre artificiellement trop négatif : si stock_courant <= 0, rupture (sortie impossible ou plafonnée à 0)
                if stock_courant[aid] <= 0:
                    continue
                q_out = min(q_out, stock_courant[aid])
                if q_out > 0:
                    stock_courant[aid] -= q_out
                    mvt_rows.append({
                        "MouvementID": f"MVT-2025-{mvt_idx:05d}",
                        "DateID": dt_str,
                        "ArticleID": aid,
                        "TypeMouvement": "Sortie",
                        "Quantité": float(q_out),
                        "Sens": -1,
                        "RéférenceSource": f"CONSO-{d['AnnéeMois']}",
                    })
                    mvt_idx += 1

        # 3) Ajustement d'inventaire semestriel (30/06 et 30/12) sur quelques références
        if dt_str in ("2025-06-30", "2025-12-30"):
            for aid in ("A01", "A04", "A12"):
                ecart = rng.choice([-15, 10, -20, 15])
                if stock_courant[aid] + ecart >= 0:
                    stock_courant[aid] += ecart
                    mvt_rows.append({
                        "MouvementID": f"MVT-2025-{mvt_idx:05d}",
                        "DateID": dt_str,
                        "ArticleID": aid,
                        "TypeMouvement": "Ajustement",
                        "Quantité": float(abs(ecart)),
                        "Sens": 1 if ecart > 0 else -1,
                        "RéférenceSource": f"INV-{dt_str[:7]}",
                    })
                    mvt_idx += 1

    # Injecter fin décembre une baisse volontaire sur A02 et A15 si pas déjà sous seuil pour assurer un scénario clair
    if stock_courant["A02"] > 0:
        q_extra = round(stock_courant["A02"], 0)
        stock_courant["A02"] -= q_extra
        mvt_rows.append({
            "MouvementID": f"MVT-2025-{mvt_idx:05d}",
            "DateID": "2025-12-29",
            "ArticleID": "A02",
            "TypeMouvement": "Sortie",
            "Quantité": float(q_extra),
            "Sens": -1,
            "RéférenceSource": "CONSO-2025-12-URG",
        })
        mvt_idx += 1
    if stock_courant["A15"] > 0:
        q_extra = round(stock_courant["A15"], 0)
        stock_courant["A15"] -= q_extra
        mvt_rows.append({
            "MouvementID": f"MVT-2025-{mvt_idx:05d}",
            "DateID": "2025-12-29",
            "ArticleID": "A15",
            "TypeMouvement": "Sortie",
            "Quantité": float(q_extra),
            "Sens": -1,
            "RéférenceSource": "MAINT-2025-12-URG",
        })
        mvt_idx += 1

    # Anomalies volontaires dans Mouvements_Stock.csv
    mvt_rows[14]["TypeMouvement"] = "entree "
    mvt_rows[52]["TypeMouvement"] = "SORTIE"
    mvt_rows[105]["ArticleID"] = " a01"
    # Doublons exacts
    mvt_rows.append(dict(mvt_rows[30]))
    mvt_rows.append(dict(mvt_rows[210]))
    # Erreurs bloquantes (quarantaine)
    mvt_rows[75]["Quantité"] = -250.0  # Quantité négative alors que Sens porte le signe
    mvt_rows[160]["ArticleID"] = "A99"  # Orphelin
    mvt_rows[320]["Sens"] = 0  # Sens invalide

    write_csv(
        os.path.join(BASE_DIR, "Mouvements_Stock.csv"),
        ["MouvementID", "DateID", "ArticleID", "TypeMouvement", "Quantité", "Sens", "RéférenceSource"],
        mvt_rows,
    )


if __name__ == "__main__":
    main()
