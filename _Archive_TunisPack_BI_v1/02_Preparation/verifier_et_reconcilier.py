#!/usr/bin/env python3
"""
Script de contrôle qualité, nettoyage (miroir Power Query), réconciliation des KPI
et génération des classeurs XLSX officiels (Journal qualité, Dictionnaire, Liste KPI).
CAS FICTIF — DONNÉES ENTIÈREMENT SIMULÉES (TunisPack Industries, 2025).
"""

import csv
import datetime
import json
import os
import re
import sys

sys.path.insert(0, "/home/tbk/Projects/tunisPack/TunisPack_BI/02_Preparation")
from xlsx_helper import write_xlsx

SRC_DIR = "/home/tbk/Projects/tunisPack/TunisPack_BI/01_Donnees_sources"
DIM_DIR = os.path.join(SRC_DIR, "Dimensions")
PREP_DIR = "/home/tbk/Projects/tunisPack/TunisPack_BI/02_Preparation"
CLEAN_DIR = os.path.join(PREP_DIR, "Donnees_nettoyees")
ANNEX_DIR = "/home/tbk/Projects/tunisPack/TunisPack_BI/06_Livrables_annexes"

REF_DATE = "2025-12-31"


def read_csv(path):
    with open(path, "r", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_csv(path, fieldnames, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


def norm_date(val):
    """Normalise YYYY-MM-DD ou DD/MM/YYYY -> YYYY-MM-DD, sinon None."""
    s = (val or "").strip()
    if not s:
        return None, False
    if re.match(r"^\d{4}-\d{2}-\d{2}$", s):
        try:
            datetime.date.fromisoformat(s)
            return s, False
        except ValueError:
            return None, False
    if re.match(r"^\d{2}/\d{2}/\d{4}$", s):
        try:
            dt = datetime.datetime.strptime(s, "%d/%m/%Y").date()
            return dt.isoformat(), True  # corrigée depuis format local
        except ValueError:
            return None, False
    return None, False


def norm_case_label(val, mapping):
    s = (val or "").strip()
    key = s.lower()
    # Normaliser accents fréquents
    key_ascii = (
        key.replace("é", "e").replace("è", "e").replace("ê", "e")
           .replace("ô", "o").replace("û", "u").replace("à", "a")
    )
    if key in mapping:
        return mapping[key], (s != mapping[key])
    if key_ascii in mapping:
        return mapping[key_ascii], (s != mapping[key_ascii])
    return s, False


def main():
    os.makedirs(CLEAN_DIR, exist_ok=True)

    # Charger dimensions de référence
    dim_date = read_csv(os.path.join(DIM_DIR, "DIM_DATE.csv"))
    dim_produit = read_csv(os.path.join(DIM_DIR, "DIM_PRODUIT.csv"))
    dim_ligne = read_csv(os.path.join(DIM_DIR, "DIM_LIGNE.csv"))
    dim_machine = read_csv(os.path.join(DIM_DIR, "DIM_MACHINE.csv"))
    dim_article = read_csv(os.path.join(DIM_DIR, "DIM_ARTICLE.csv"))
    dim_fourn = read_csv(os.path.join(DIM_DIR, "DIM_FOURNISSEUR.csv"))
    cal_ouv = read_csv(os.path.join(SRC_DIR, "Calendrier_Ouverture_Machines.csv"))
    cibles_kpi = read_csv(os.path.join(SRC_DIR, "Cibles_KPI.csv"))

    valid_dates = {r["DateID"] for r in dim_date}
    valid_dates_2025 = {r["DateID"] for r in dim_date if r["Année"] == "2025"}
    valid_produits = {r["ProduitID"] for r in dim_produit}
    valid_lignes = {r["LigneID"] for r in dim_ligne}
    valid_machines = {r["MachineID"] for r in dim_machine}
    valid_articles = {r["ArticleID"] for r in dim_article}
    valid_fourn = {r["FournisseurID"] for r in dim_fourn}

    anomalies_journal = []  # (Table, TypeAnomalie, Gravité, Champ, LigneID, ValeurBrute, Traitement, Impact)
    qualite_synthese = []   # résumé par table

    # =========================================================================
    # 1. PRODUCTION
    # =========================================================================
    raw_prod = read_csv(os.path.join(SRC_DIR, "Production.csv"))
    seen_prod_ids = set()
    clean_prod = []
    prod_blocking_rows = 0
    prod_minor_rows = 0

    poste_map = {"matin": "Matin", "apres-midi": "Après-midi", "après-midi": "Après-midi"}
    for r in raw_prod:
        pid = (r["ProductionID"] or "").strip()
        raw_date = r["DateID"]
        d_norm, d_fixed = norm_date(raw_date)
        prod_id = (r["ProduitID"] or "").strip().upper()
        ligne_id = (r["LigneID"] or "").strip().upper()
        poste_raw = (r["Poste"] or "").strip()

        row_has_blocking = False
        row_has_minor = False

        # Normalisations mineures
        if prod_id != r["ProduitID"]:
            row_has_minor = True
            anomalies_journal.append(("Production.csv", "Casse/espaces identifiant", "Mineure (corrigée)", "ProduitID", pid, r["ProduitID"], f"Normalisé en '{prod_id}'", "Aucun après Power Query"))
        if ligne_id != r["LigneID"]:
            row_has_minor = True
            anomalies_journal.append(("Production.csv", "Casse/espaces identifiant", "Mineure (corrigée)", "LigneID", pid, r["LigneID"], f"Normalisé en '{ligne_id}'", "Aucun après Power Query"))
        if d_fixed:
            row_has_minor = True
            anomalies_journal.append(("Production.csv", "Format date non ISO", "Mineure (corrigée)", "DateID", pid, raw_date, f"Convertie en '{d_norm}'", "Aucun après Power Query"))
        if not poste_raw:
            poste_norm = "Non renseigné"
            row_has_minor = True
            anomalies_journal.append(("Production.csv", "Valeur manquante", "Mineure (corrigée)", "Poste", pid, "<vide>", "Remplacé par 'Non renseigné'", "Conservée dans totaux"))
        else:
            poste_norm, p_changed = norm_case_label(poste_raw, poste_map)
            if p_changed or poste_raw != r["Poste"]:
                row_has_minor = True
                anomalies_journal.append(("Production.csv", "Casse/espaces libellé", "Mineure (corrigée)", "Poste", pid, r["Poste"], f"Normalisé en '{poste_norm}'", "Aucun"))

        # Contrôles bloquants
        reasons = []
        if pid in seen_prod_ids:
            reasons.append(("Doublon exact de clé métier", "ProductionID", pid, "Ligne dédupliquée (exclue)", "Évite double comptage fabrication"))
        if not d_norm or d_norm not in valid_dates_2025:
            reasons.append(("Date hors période 2025 ou invalide", "DateID", raw_date, "Exclue / Quarantaine", "Hors périmètre 2025"))
        if prod_id not in valid_produits:
            reasons.append(("Clé étrangère orpheline", "ProduitID", prod_id, "Exclue / Quarantaine", "Évite rupture relationnelle"))
        if ligne_id not in valid_lignes:
            reasons.append(("Clé étrangère orpheline", "LigneID", ligne_id, "Exclue / Quarantaine", "Évite rupture relationnelle"))

        q_plan = int(float(r["QuantitéPlanifiée"]))
        q_fab = int(float(r["QuantitéFabriquée"]))
        q_reb = int(float(r["QuantitéRebut"]))
        h_plan = float(r["HeuresPlanifiées"])
        h_fonct = float(r["HeuresFonctionnement"])

        if q_plan <= 0:
            reasons.append(("Quantité planifiée nulle/négative", "QuantitéPlanifiée", str(q_plan), "Exclue / Quarantaine", "Protège dénominateur KPI 1"))
        if q_fab < 0:
            reasons.append(("Quantité fabriquée négative", "QuantitéFabriquée", str(q_fab), "Exclue / Quarantaine", "Protège KPI 1 et KPI 2"))
        if q_reb < 0 or q_reb > q_fab:
            reasons.append(("Règle métier violée (rebut < 0 ou > fabriqué)", "QuantitéRebut", f"{q_reb} vs fab {q_fab}", "Exclue / Quarantaine", "Empêche taux de rebut > 100 % ou < 0"))

        if reasons:
            row_has_blocking = True
            for typ, fld, valb, trt, imp in reasons:
                anomalies_journal.append(("Production.csv", typ, "Bloquante (exclue)", fld, pid, valb, trt, imp))
        else:
            seen_prod_ids.add(pid)
            clean_prod.append({
                "ProductionID": pid,
                "DateID": d_norm,
                "Poste": poste_norm,
                "ProduitID": prod_id,
                "LigneID": ligne_id,
                "QuantitéPlanifiée": q_plan,
                "QuantitéFabriquée": q_fab,
                "QuantitéRebut": q_reb,
                "HeuresPlanifiées": h_plan,
                "HeuresFonctionnement": h_fonct,
            })

        if row_has_blocking:
            prod_blocking_rows += 1
        elif row_has_minor:
            prod_minor_rows += 1

    write_csv(
        os.path.join(CLEAN_DIR, "Production_Clean.csv"),
        ["ProductionID", "DateID", "Poste", "ProduitID", "LigneID", "QuantitéPlanifiée", "QuantitéFabriquée", "QuantitéRebut", "HeuresPlanifiées", "HeuresFonctionnement"],
        clean_prod,
    )
    qualite_synthese.append({
        "Table": "Production.csv",
        "LignesBrutes": len(raw_prod),
        "LignesBloquantes": prod_blocking_rows,
        "LignesAnomaliesMineures": prod_minor_rows,
        "LignesNettoyees": len(clean_prod),
        "TauxErreurBloquantePct": round(prod_blocking_rows / len(raw_prod) * 100, 2),
        "TauxApresNettoyagePct": 0.0,
    })

    clean_prod_ids = {r["ProductionID"] for r in clean_prod}

    # =========================================================================
    # 2. QUALITÉ
    # =========================================================================
    raw_qual = read_csv(os.path.join(SRC_DIR, "Qualite.csv"))
    seen_qual_ids = set()
    clean_qual = []
    qual_blocking_rows = 0
    qual_minor_rows = 0
    res_map = {"conforme": "Conforme", "non conforme": "Non conforme", "sous reserve": "Sous réserve", "sous réserve": "Sous réserve"}

    for r in raw_qual:
        cid = (r["ControleID"] or "").strip()
        d_norm, _ = norm_date(r["DateID"])
        pid_of = (r["ProductionID"] or "").strip()
        prod_id = (r["ProduitID"] or "").strip().upper()
        cause_raw = (r["CauseDéfaut"] or "").strip()
        res_raw = (r["RésultatContrôle"] or "").strip()

        row_has_minor = False
        if prod_id != r["ProduitID"]:
            row_has_minor = True
            anomalies_journal.append(("Qualite.csv", "Casse/espaces identifiant", "Mineure (corrigée)", "ProduitID", cid, r["ProduitID"], f"Normalisé en '{prod_id}'", "Aucun"))
        res_norm, r_changed = norm_case_label(res_raw, res_map)
        if r_changed or res_raw != r["RésultatContrôle"]:
            row_has_minor = True
            anomalies_journal.append(("Qualite.csv", "Casse/espaces statut", "Mineure (corrigée)", "RésultatContrôle", cid, r["RésultatContrôle"], f"Normalisé en '{res_norm}'", "Aucun"))

        q_ctrl = int(float(r["QuantitéContrôlée"]))
        q_def = int(float(r["QuantitéDéfectueuse"]))
        if not cause_raw:
            cause_norm = "Non renseigné" if q_def > 0 else "Aucune"
            row_has_minor = True
            anomalies_journal.append(("Qualite.csv", "Valeur manquante", "Mineure (corrigée)", "CauseDéfaut", cid, "<vide>", f"Remplacé par '{cause_norm}'", "Préserve l'échantillon"))
        else:
            cause_norm = cause_raw

        reasons = []
        if cid in seen_qual_ids:
            reasons.append(("Doublon exact de clé métier", "ControleID", cid, "Ligne dédupliquée (exclue)", "Évite double comptage contrôle"))
        if not d_norm or d_norm not in valid_dates_2025:
            reasons.append(("Date hors période 2025 ou invalide", "DateID", r["DateID"], "Exclue / Quarantaine", "Cohérence temporelle"))
        if pid_of not in clean_prod_ids:
            reasons.append(("Clé étrangère ProductionID orpheline/exclue", "ProductionID", pid_of, "Exclue / Quarantaine", "Référentiel OF valide"))
        if prod_id not in valid_produits:
            reasons.append(("Clé étrangère ProduitID orpheline", "ProduitID", prod_id, "Exclue / Quarantaine", "Intégrité produit"))
        if q_ctrl <= 0:
            reasons.append(("Quantité contrôlée nulle/négative", "QuantitéContrôlée", str(q_ctrl), "Exclue / Quarantaine", "Protège dénominateur KPI 3"))
        if q_def < 0 or q_def > q_ctrl:
            reasons.append(("Règle métier violée (défectueuse < 0 ou > contrôlée)", "QuantitéDéfectueuse", f"{q_def} vs ctrl {q_ctrl}", "Exclue / Quarantaine", "Empêche taux > 100 %"))

        if reasons:
            qual_blocking_rows += 1
            for typ, fld, valb, trt, imp in reasons:
                anomalies_journal.append(("Qualite.csv", typ, "Bloquante (exclue)", fld, cid, valb, trt, imp))
        else:
            if row_has_minor:
                qual_minor_rows += 1
            seen_qual_ids.add(cid)
            clean_qual.append({
                "ControleID": cid,
                "DateID": d_norm,
                "ProductionID": pid_of,
                "ProduitID": prod_id,
                "QuantitéContrôlée": q_ctrl,
                "QuantitéDéfectueuse": q_def,
                "CauseDéfaut": cause_norm,
                "RésultatContrôle": res_norm,
            })

    write_csv(
        os.path.join(CLEAN_DIR, "Qualite_Clean.csv"),
        ["ControleID", "DateID", "ProductionID", "ProduitID", "QuantitéContrôlée", "QuantitéDéfectueuse", "CauseDéfaut", "RésultatContrôle"],
        clean_qual,
    )
    qualite_synthese.append({
        "Table": "Qualite.csv",
        "LignesBrutes": len(raw_qual),
        "LignesBloquantes": qual_blocking_rows,
        "LignesAnomaliesMineures": qual_minor_rows,
        "LignesNettoyees": len(clean_qual),
        "TauxErreurBloquantePct": round(qual_blocking_rows / len(raw_qual) * 100, 2),
        "TauxApresNettoyagePct": 0.0,
    })

    # =========================================================================
    # 3. MAINTENANCE
    # =========================================================================
    raw_maint = read_csv(os.path.join(SRC_DIR, "Maintenance.csv"))
    seen_maint_ids = set()
    clean_maint = []
    maint_blocking_rows = 0
    maint_minor_rows = 0
    statut_m_map = {"cloturee": "Clôturée", "clôturée": "Clôturée", "en cours": "En cours"}
    type_m_map = {"corrective": "Corrective", "preventive": "Préventive", "préventive": "Préventive"}

    for r in raw_maint:
        iid = (r["InterventionID"] or "").strip()
        d_open, _ = norm_date(r["DateOuvertureID"])
        d_close_raw = (r["DateClotureID"] or "").strip()
        d_close, _ = norm_date(d_close_raw) if d_close_raw else ("", False)
        mid = (r["MachineID"] or "").strip().upper()
        type_norm, t_changed = norm_case_label(r["TypeIntervention"], type_m_map)
        statut_norm, s_changed = norm_case_label(r["Statut"], statut_m_map)
        cause_raw = (r["CausePanne"] or "").strip()

        row_has_minor = False
        if t_changed or r["TypeIntervention"].strip() != r["TypeIntervention"]:
            row_has_minor = True
            anomalies_journal.append(("Maintenance.csv", "Casse/espaces type", "Mineure (corrigée)", "TypeIntervention", iid, r["TypeIntervention"], f"Normalisé en '{type_norm}'", "Aucun"))
        if s_changed or r["Statut"].strip() != r["Statut"]:
            row_has_minor = True
            anomalies_journal.append(("Maintenance.csv", "Casse/espaces statut", "Mineure (corrigée)", "Statut", iid, r["Statut"], f"Normalisé en '{statut_norm}'", "Aucun"))
        if not cause_raw:
            cause_norm = "Non renseigné"
            row_has_minor = True
            anomalies_journal.append(("Maintenance.csv", "Valeur manquante", "Mineure (corrigée)", "CausePanne", iid, "<vide>", "Remplacé par 'Non renseigné'", "Conservée"))
        else:
            cause_norm = cause_raw

        h_arr = float(r["HeuresArrêt"])
        h_rep = float(r["HeuresRéparation"])
        cout = float(r["CoûtTND"])

        reasons = []
        if iid in seen_maint_ids:
            reasons.append(("Doublon exact de clé métier", "InterventionID", iid, "Ligne dédupliquée (exclue)", "Évite double comptage pannes"))
        if not d_open or d_open not in valid_dates_2025:
            reasons.append(("Date ouverture invalide/hors 2025", "DateOuvertureID", r["DateOuvertureID"], "Exclue / Quarantaine", "Périmètre"))
        if mid not in valid_machines:
            reasons.append(("Clé étrangère MachineID orpheline", "MachineID", mid, "Exclue / Quarantaine", "Intégrité machine"))
        if h_arr < 0 or h_rep < 0 or cout < 0:
            reasons.append(("Durée ou coût négatif", "HeuresArrêt/Réparation", f"arr={h_arr}, rep={h_rep}", "Exclue / Quarantaine", "Protège KPI 4 et KPI 5"))
        if statut_norm == "Clôturée" and d_open and d_close and d_close < d_open:
            reasons.append(("Date clôture antérieure à ouverture", "DateClotureID", f"{d_close} < {d_open}", "Exclue / Quarantaine", "Cohérence chronologique"))

        if reasons:
            maint_blocking_rows += 1
            for typ, fld, valb, trt, imp in reasons:
                anomalies_journal.append(("Maintenance.csv", typ, "Bloquante (exclue)", fld, iid, valb, trt, imp))
        else:
            if row_has_minor:
                maint_minor_rows += 1
            seen_maint_ids.add(iid)
            clean_maint.append({
                "InterventionID": iid,
                "DateOuvertureID": d_open,
                "DateClotureID": d_close,
                "MachineID": mid,
                "TypeIntervention": type_norm,
                "CausePanne": cause_norm,
                "HeuresArrêt": h_arr,
                "HeuresRéparation": h_rep,
                "CoûtTND": cout,
                "Statut": statut_norm,
            })

    write_csv(
        os.path.join(CLEAN_DIR, "Maintenance_Clean.csv"),
        ["InterventionID", "DateOuvertureID", "DateClotureID", "MachineID", "TypeIntervention", "CausePanne", "HeuresArrêt", "HeuresRéparation", "CoûtTND", "Statut"],
        clean_maint,
    )
    qualite_synthese.append({
        "Table": "Maintenance.csv",
        "LignesBrutes": len(raw_maint),
        "LignesBloquantes": maint_blocking_rows,
        "LignesAnomaliesMineures": maint_minor_rows,
        "LignesNettoyees": len(clean_maint),
        "TauxErreurBloquantePct": round(maint_blocking_rows / len(raw_maint) * 100, 2),
        "TauxApresNettoyagePct": 0.0,
    })

    # =========================================================================
    # 4. COMMANDES FOURNISSEURS
    # =========================================================================
    raw_cmd = read_csv(os.path.join(SRC_DIR, "Commandes_Fournisseurs.csv"))
    seen_cmd_ids = set()
    clean_cmd = []
    cmd_blocking_rows = 0
    cmd_minor_rows = 0
    statut_c_map = {"recue": "Reçue", "reçue": "Reçue", "partielle": "Partielle", "en attente": "En attente", "annulee": "Annulée", "annulée": "Annulée"}

    for r in raw_cmd:
        lcid = (r["LigneCommandeID"] or "").strip()
        cid = (r["CommandeID"] or "").strip()
        fid = (r["FournisseurID"] or "").strip().upper()
        aid = (r["ArticleID"] or "").strip().upper()
        d_cmd, _ = norm_date(r["DateCommandeID"])
        d_prom, _ = norm_date(r["DatePromesseID"])
        d_rec_raw = (r["DateRéceptionID"] or "").strip()
        d_rec, _ = norm_date(d_rec_raw) if d_rec_raw else ("", False)
        statut_norm, s_changed = norm_case_label(r["Statut"], statut_c_map)

        row_has_minor = False
        if fid != r["FournisseurID"]:
            row_has_minor = True
            anomalies_journal.append(("Commandes_Fournisseurs.csv", "Casse/espaces identifiant", "Mineure (corrigée)", "FournisseurID", lcid, r["FournisseurID"], f"Normalisé en '{fid}'", "Aucun"))
        if s_changed or r["Statut"].strip() != r["Statut"]:
            row_has_minor = True
            anomalies_journal.append(("Commandes_Fournisseurs.csv", "Casse/espaces statut", "Mineure (corrigée)", "Statut", lcid, r["Statut"], f"Normalisé en '{statut_norm}'", "Aucun"))

        q_cmd = int(float(r["QuantitéCommandée"]))
        q_rec = int(float(r["QuantitéReçue"]))
        pu = float(r["PrixUnitaireTND"])

        reasons = []
        if lcid in seen_cmd_ids:
            reasons.append(("Doublon exact de clé métier", "LigneCommandeID", lcid, "Ligne dédupliquée (exclue)", "Évite double comptage commandes"))
        if fid not in valid_fourn:
            reasons.append(("Clé étrangère FournisseurID orpheline", "FournisseurID", fid, "Exclue / Quarantaine", "Intégrité fournisseur"))
        if aid not in valid_articles:
            reasons.append(("Clé étrangère ArticleID orpheline", "ArticleID", aid, "Exclue / Quarantaine", "Intégrité article"))
        if not d_cmd or d_cmd not in valid_dates or not d_prom or d_prom not in valid_dates:
            reasons.append(("Date commande ou promesse invalide", "DateCommandeID/Promesse", f"{r['DateCommandeID']}/{r['DatePromesseID']}", "Exclue / Quarantaine", "Cohérence calendrier"))
        if q_cmd <= 0 or q_rec < 0 or pu < 0:
            reasons.append(("Quantité commandée <= 0 ou reçue/prix < 0", "QuantitéCommandée/Reçue", f"cmd={q_cmd}, rec={q_rec}", "Exclue / Quarantaine", "Protège KPI 8 et KPI 9"))
        if d_rec and d_cmd and d_rec < d_cmd:
            reasons.append(("Date réception antérieure à date commande", "DateRéceptionID", f"{d_rec} < {d_cmd}", "Exclue / Quarantaine", "Cohérence chronologique"))

        if reasons:
            cmd_blocking_rows += 1
            for typ, fld, valb, trt, imp in reasons:
                anomalies_journal.append(("Commandes_Fournisseurs.csv", typ, "Bloquante (exclue)", fld, lcid, valb, trt, imp))
        else:
            if row_has_minor:
                cmd_minor_rows += 1
            seen_cmd_ids.add(lcid)
            clean_cmd.append({
                "LigneCommandeID": lcid,
                "CommandeID": cid,
                "FournisseurID": fid,
                "ArticleID": aid,
                "DateCommandeID": d_cmd,
                "DatePromesseID": d_prom,
                "DateRéceptionID": d_rec,
                "QuantitéCommandée": q_cmd,
                "QuantitéReçue": q_rec,
                "PrixUnitaireTND": pu,
                "Statut": statut_norm,
            })

    write_csv(
        os.path.join(CLEAN_DIR, "Commandes_Fournisseurs_Clean.csv"),
        ["LigneCommandeID", "CommandeID", "FournisseurID", "ArticleID", "DateCommandeID", "DatePromesseID", "DateRéceptionID", "QuantitéCommandée", "QuantitéReçue", "PrixUnitaireTND", "Statut"],
        clean_cmd,
    )
    qualite_synthese.append({
        "Table": "Commandes_Fournisseurs.csv",
        "LignesBrutes": len(raw_cmd),
        "LignesBloquantes": cmd_blocking_rows,
        "LignesAnomaliesMineures": cmd_minor_rows,
        "LignesNettoyees": len(clean_cmd),
        "TauxErreurBloquantePct": round(cmd_blocking_rows / len(raw_cmd) * 100, 2),
        "TauxApresNettoyagePct": 0.0,
    })

    # =========================================================================
    # 5. MOUVEMENTS STOCK
    # =========================================================================
    raw_mvt = read_csv(os.path.join(SRC_DIR, "Mouvements_Stock.csv"))
    seen_mvt_ids = set()
    clean_mvt = []
    mvt_blocking_rows = 0
    mvt_minor_rows = 0
    type_s_map = {"entree": "Entrée", "entrée": "Entrée", "sortie": "Sortie", "ajustement": "Ajustement"}

    for r in raw_mvt:
        mid = (r["MouvementID"] or "").strip()
        d_norm, _ = norm_date(r["DateID"])
        aid = (r["ArticleID"] or "").strip().upper()
        type_norm, t_changed = norm_case_label(r["TypeMouvement"], type_s_map)
        qte = float(r["Quantité"])
        sens = int(float(r["Sens"]))
        ref_src = (r["RéférenceSource"] or "").strip()

        row_has_minor = False
        if aid != r["ArticleID"]:
            row_has_minor = True
            anomalies_journal.append(("Mouvements_Stock.csv", "Casse/espaces identifiant", "Mineure (corrigée)", "ArticleID", mid, r["ArticleID"], f"Normalisé en '{aid}'", "Aucun"))
        if t_changed or r["TypeMouvement"].strip() != r["TypeMouvement"]:
            row_has_minor = True
            anomalies_journal.append(("Mouvements_Stock.csv", "Casse/espaces type", "Mineure (corrigée)", "TypeMouvement", mid, r["TypeMouvement"], f"Normalisé en '{type_norm}'", "Aucun"))

        reasons = []
        if mid in seen_mvt_ids:
            reasons.append(("Doublon exact de clé métier", "MouvementID", mid, "Ligne dédupliquée (exclue)", "Évite double mouvement stock"))
        if not d_norm or d_norm not in valid_dates_2025:
            reasons.append(("Date invalide/hors 2025", "DateID", r["DateID"], "Exclue / Quarantaine", "Périmètre"))
        if aid not in valid_articles:
            reasons.append(("Clé étrangère ArticleID orpheline", "ArticleID", aid, "Exclue / Quarantaine", "Intégrité stock"))
        if qte <= 0:
            reasons.append(("Quantité <= 0 (le signe doit être dans Sens)", "Quantité", str(qte), "Exclue / Quarantaine", "Protège solde stock KPI 6/7"))
        if sens not in (1, -1):
            reasons.append(("Sens invalide (attendu +1 ou -1)", "Sens", str(sens), "Exclue / Quarantaine", "Protège calcul stock"))

        if reasons:
            mvt_blocking_rows += 1
            for typ, fld, valb, trt, imp in reasons:
                anomalies_journal.append(("Mouvements_Stock.csv", typ, "Bloquante (exclue)", fld, mid, valb, trt, imp))
        else:
            if row_has_minor:
                mvt_minor_rows += 1
            seen_mvt_ids.add(mid)
            clean_mvt.append({
                "MouvementID": mid,
                "DateID": d_norm,
                "ArticleID": aid,
                "TypeMouvement": type_norm,
                "Quantité": qte,
                "Sens": sens,
                "QuantitéSignée": round(qte * sens, 4),
                "RéférenceSource": ref_src,
            })

    write_csv(
        os.path.join(CLEAN_DIR, "Mouvements_Stock_Clean.csv"),
        ["MouvementID", "DateID", "ArticleID", "TypeMouvement", "Quantité", "Sens", "QuantitéSignée", "RéférenceSource"],
        clean_mvt,
    )
    qualite_synthese.append({
        "Table": "Mouvements_Stock.csv",
        "LignesBrutes": len(raw_mvt),
        "LignesBloquantes": mvt_blocking_rows,
        "LignesAnomaliesMineures": mvt_minor_rows,
        "LignesNettoyees": len(clean_mvt),
        "TauxErreurBloquantePct": round(mvt_blocking_rows / len(raw_mvt) * 100, 2),
        "TauxApresNettoyagePct": 0.0,
    })

    # =========================================================================
    # CALCULS ET RÉCONCILIATION DES 10 KPI
    # =========================================================================
    # KPI 1 & KPI 2 : Production
    tot_plan = sum(r["QuantitéPlanifiée"] for r in clean_prod)
    tot_fab = sum(r["QuantitéFabriquée"] for r in clean_prod)
    tot_reb = sum(r["QuantitéRebut"] for r in clean_prod)
    kpi1_atteinte = round(tot_fab / tot_plan * 100, 2)
    kpi2_rebut = round(tot_reb / tot_fab * 100, 2)

    prod_par_mois = {}
    prod_par_ligne = {}
    prod_par_produit = {}
    for r in clean_prod:
        ym = r["DateID"][:7]
        for bucket, key in [(prod_par_mois, ym), (prod_par_ligne, r["LigneID"]), (prod_par_produit, r["ProduitID"])]:
            b = bucket.setdefault(key, {"plan": 0, "fab": 0, "reb": 0, "ordres": 0})
            b["plan"] += r["QuantitéPlanifiée"]
            b["fab"] += r["QuantitéFabriquée"]
            b["reb"] += r["QuantitéRebut"]
            b["ordres"] += 1
    for bucket in (prod_par_mois, prod_par_ligne, prod_par_produit):
        for k, b in bucket.items():
            b["atteinte_pct"] = round(b["fab"] / b["plan"] * 100, 2)
            b["rebut_pct"] = round(b["reb"] / b["fab"] * 100, 2)

    # KPI 3 : Qualité
    tot_ctrl = sum(r["QuantitéContrôlée"] for r in clean_qual)
    tot_def = sum(r["QuantitéDéfectueuse"] for r in clean_qual)
    kpi3_nc = round(tot_def / tot_ctrl * 100, 2)

    qual_par_cause = {}
    qual_par_produit = {}
    qual_par_mois = {}
    for r in clean_qual:
        ym = r["DateID"][:7]
        if r["QuantitéDéfectueuse"] > 0:
            qual_par_cause[r["CauseDéfaut"]] = qual_par_cause.get(r["CauseDéfaut"], 0) + r["QuantitéDéfectueuse"]
        for bucket, key in [(qual_par_produit, r["ProduitID"]), (qual_par_mois, ym)]:
            b = bucket.setdefault(key, {"ctrl": 0, "def": 0, "lots": 0})
            b["ctrl"] += r["QuantitéContrôlée"]
            b["def"] += r["QuantitéDéfectueuse"]
            b["lots"] += 1
    for bucket in (qual_par_produit, qual_par_mois):
        for k, b in bucket.items():
            b["nc_pct"] = round(b["def"] / b["ctrl"] * 100, 2)

    # KPI 4 & KPI 5 : Maintenance & Disponibilité
    tot_ouv_plan = sum(float(r["HeuresPlanifiéesOuverture"]) for r in cal_ouv)
    corr_rows = [r for r in clean_maint if r["TypeIntervention"] == "Corrective"]
    prev_rows = [r for r in clean_maint if r["TypeIntervention"] == "Préventive"]
    tot_arret_non_plan = round(sum(r["HeuresArrêt"] for r in corr_rows), 2)
    kpi4_dispo = round((tot_ouv_plan - tot_arret_non_plan) / tot_ouv_plan * 100, 2)

    closed_corr = [r for r in corr_rows if r["Statut"] == "Clôturée" and r["HeuresRéparation"] > 0]
    open_corr = [r for r in corr_rows if r["Statut"] == "En cours"]
    closed_all = [r for r in clean_maint if r["Statut"] == "Clôturée" and r["HeuresRéparation"] > 0]
    # KPI 5 selon guide : interventions clôturées éligibles (on calcule sur toutes clôturées ET sur correctives clôturées)
    mttr_corr = round(sum(r["HeuresRéparation"] for r in closed_corr) / len(closed_corr), 2)
    mttr_all = round(sum(r["HeuresRéparation"] for r in closed_all) / len(closed_all), 2)
    cout_maint_tot = round(sum(r["CoûtTND"] for r in clean_maint), 2)

    maint_par_machine = {}
    for m in dim_machine:
        mid = m["MachineID"]
        ouv_m = sum(float(x["HeuresPlanifiéesOuverture"]) for x in cal_ouv if x["MachineID"] == mid)
        m_corr = [x for x in corr_rows if x["MachineID"] == mid]
        m_closed_corr = [x for x in closed_corr if x["MachineID"] == mid]
        h_arr_m = round(sum(x["HeuresArrêt"] for x in m_corr), 2)
        h_rep_m = round(sum(x["HeuresRéparation"] for x in m_closed_corr), 2)
        cout_m = round(sum(x["CoûtTND"] for x in clean_maint if x["MachineID"] == mid), 2)
        maint_par_machine[mid] = {
            "LibelléMachine": m["LibelléMachine"],
            "LigneID": m["LigneID"],
            "HeuresOuverturePlan": ouv_m,
            "NbIncidentsCorrectifs": len(m_corr),
            "HeuresArretNonPlan": h_arr_m,
            "DisponibilitePct": round((ouv_m - h_arr_m) / ouv_m * 100, 2),
            "MTTRCorrectifHeures": round(h_rep_m / len(m_closed_corr), 2) if m_closed_corr else None,
            "CoutTotalTND": cout_m,
        }

    maint_par_mois = {}
    for m in range(1, 13):
        ym = f"2025-{m:02d}"
        ouv_ym = sum(float(x["HeuresPlanifiéesOuverture"]) for x in cal_ouv if x["AnnéeMois"] == ym)
        arr_ym = round(sum(x["HeuresArrêt"] for x in corr_rows if x["DateOuvertureID"][:7] == ym), 2)
        nb_ym = len([x for x in corr_rows if x["DateOuvertureID"][:7] == ym])
        cout_ym = round(sum(x["CoûtTND"] for x in clean_maint if x["DateOuvertureID"][:7] == ym), 2)
        maint_par_mois[ym] = {
            "HeuresOuverture": ouv_ym,
            "NbIncidentsCorrectifs": nb_ym,
            "HeuresArret": arr_ym,
            "DisponibilitePct": round((ouv_ym - arr_ym) / ouv_ym * 100, 2),
            "CoutTND": cout_ym,
        }

    # KPI 6 & KPI 7 : Stocks
    # Calcul des soldes mensuels de clôture par article
    art_info = {a["ArticleID"]: a for a in dim_article}
    soldes_fin_mois = {aid: {} for aid in art_info}
    conso_annuelle_qte = {aid: 0.0 for aid in art_info}

    for aid, info in art_info.items():
        solde = float(info["StockInitial"])
        mvts_a = sorted([x for x in clean_mvt if x["ArticleID"] == aid], key=lambda x: (x["DateID"], x["MouvementID"]))
        idx = 0
        for m in range(1, 13):
            ym = f"2025-{m:02d}"
            while idx < len(mvts_a) and mvts_a[idx]["DateID"][:7] <= ym:
                solde += mvts_a[idx]["QuantitéSignée"]
                if mvts_a[idx]["TypeMouvement"] == "Sortie":
                    conso_annuelle_qte[aid] += mvts_a[idx]["Quantité"]
                idx += 1
            soldes_fin_mois[aid][ym] = round(solde, 2)

    stock_par_article = {}
    nb_sous_seuil = 0
    nb_rupture = 0
    val_conso_tot_tnd = 0.0
    val_stock_moy_tot_tnd = 0.0

    for aid, info in art_info.items():
        seuil = float(info["SeuilRéapprovisionnement"])
        cible = float(info["StockCible"])
        pu = float(info["CoûtUnitaireMoyenTND"])
        solde_fin = soldes_fin_mois[aid]["2025-12"]
        stock_moy_qte = sum(soldes_fin_mois[aid].values()) / 12.0
        rot_art = round(conso_annuelle_qte[aid] / stock_moy_qte, 2) if stock_moy_qte > 0 else None
        val_conso = conso_annuelle_qte[aid] * pu
        val_stock_moy = stock_moy_qte * pu
        val_conso_tot_tnd += val_conso
        val_stock_moy_tot_tnd += val_stock_moy

        sous_seuil = solde_fin < seuil
        en_rupture = solde_fin <= 0
        if sous_seuil:
            nb_sous_seuil += 1
        if en_rupture:
            nb_rupture += 1

        stock_par_article[aid] = {
            "RéférenceArticle": info["RéférenceArticle"],
            "LibelléArticle": info["LibelléArticle"],
            "Famille": info["Famille"],
            "UnitéStock": info["UnitéStock"],
            "StockInitial": float(info["StockInitial"]),
            "SeuilRéappro": seuil,
            "StockCible": cible,
            "StockCloture": solde_fin,
            "StockMoyenMensuel": round(stock_moy_qte, 1),
            "ConsoAnnuelle": round(conso_annuelle_qte[aid], 1),
            "RotationAnnuelle": rot_art,
            "SousSeuil": sous_seuil,
            "EnRupture": en_rupture,
            "ValeurStockClotureTND": round(solde_fin * pu, 2),
        }

    kpi6_sous_seuil_pct = round(nb_sous_seuil / len(art_info) * 100, 2)
    kpi6_rupture_pct = round(nb_rupture / len(art_info) * 100, 2)
    kpi7_rotation_valeur = round(val_conso_tot_tnd / val_stock_moy_tot_tnd, 2)

    # KPI 8 & KPI 9 : Fournisseurs
    echues_non_annulees = [r for r in clean_cmd if r["Statut"] != "Annulée" and r["DatePromesseID"] <= REF_DATE]
    non_echues = [r for r in clean_cmd if r["Statut"] != "Annulée" and r["DatePromesseID"] > REF_DATE]
    annulees = [r for r in clean_cmd if r["Statut"] == "Annulée"]

    echues_recues_entieres = [r for r in echues_non_annulees if r["Statut"] == "Reçue"]
    a_temps_entieres = [r for r in echues_recues_entieres if r["DateRéceptionID"] <= r["DatePromesseID"]]

    # KPI 8 : lignes entièrement reçues à temps / lignes échues reçues (Reçue + Partielle échues)
    echues_avec_reception = [r for r in echues_non_annulees if r["Statut"] in ("Reçue", "Partielle")]
    kpi8_ponctualite = round(len(a_temps_entieres) / len(echues_avec_reception) * 100, 2)
    # KPI 9 (OTIF strict sur toutes lignes échues non annulées, incluant En attente en retard)
    kpi9_otif = round(len(a_temps_entieres) / len(echues_non_annulees) * 100, 2)

    fourn_perf = {}
    for f in dim_fourn:
        fid = f["FournisseurID"]
        f_echues = [r for r in echues_non_annulees if r["FournisseurID"] == fid]
        f_rec = [r for r in echues_avec_reception if r["FournisseurID"] == fid]
        f_otif = [r for r in a_temps_entieres if r["FournisseurID"] == fid]
        f_part = [r for r in f_echues if r["Statut"] == "Partielle"]
        f_ret = [r for r in f_echues if (r["Statut"] == "En attente") or (r["DateRéceptionID"] and r["DateRéceptionID"] > r["DatePromesseID"])]
        fourn_perf[fid] = {
            "NomFournisseurFictif": f["NomFournisseurFictif"],
            "CatégorieAchat": f["CatégorieAchat"],
            "LignesEchues": len(f_echues),
            "LignesOTIF": len(f_otif),
            "LignesPartielles": len(f_part),
            "LignesEnRetard": len(f_ret),
            "TauxPonctualitePct": round(len(f_otif) / len(f_rec) * 100, 2) if f_rec else None,
            "TauxOTIFPct": round(len(f_otif) / len(f_echues) * 100, 2) if f_echues else None,
        }

    # KPI 10 : Qualité globale des données (5 tables de faits évaluées)
    tot_brutes = sum(x["LignesBrutes"] for x in qualite_synthese)
    tot_bloq = sum(x["LignesBloquantes"] for x in qualite_synthese)
    tot_min = sum(x["LignesAnomaliesMineures"] for x in qualite_synthese)
    tot_net = sum(x["LignesNettoyees"] for x in qualite_synthese)
    kpi10_err_avant = round(tot_bloq / tot_brutes * 100, 2)

    resume = {
        "meta": {
            "entreprise": "TunisPack Industries (Cas fictif)",
            "periode": "01/01/2025 - 31/12/2025",
            "date_reference": "31/12/2025",
            "devise": "TND",
            "statut": "Données entièrement simulées (graine 20250101)",
        },
        "kpi": {
            "KPI01_Taux_atteinte_plan_pct": {"valeur": kpi1_atteinte, "num": tot_fab, "den": tot_plan, "unite": "pièce", "cible": 95.0},
            "KPI02_Taux_rebut_pct": {"valeur": kpi2_rebut, "num": tot_reb, "den": tot_fab, "unite": "pièce", "cible": 3.0},
            "KPI03_Taux_non_conformite_pct": {"valeur": kpi3_nc, "num": tot_def, "den": tot_ctrl, "unite": "pièce", "cible": 2.5},
            "KPI04_Disponibilite_machines_pct": {"valeur": kpi4_dispo, "heures_ouverture": tot_ouv_plan, "heures_arret_non_plan": tot_arret_non_plan, "cible": 90.0},
            "KPI05_MTTR_correctif_heures": {"valeur": mttr_corr, "mttr_global_cloture": mttr_all, "nb_cloturees_corr": len(closed_corr), "nb_ouvertes": len(open_corr), "cible": 4.0},
            "KPI06_Couverture_sous_seuil_pct": {"valeur": kpi6_sous_seuil_pct, "nb_sous_seuil": nb_sous_seuil, "nb_rupture": nb_rupture, "rupture_pct": kpi6_rupture_pct, "den": len(art_info), "cible": 10.0},
            "KPI07_Rotation_stock_valeur": {"valeur": kpi7_rotation_valeur, "conso_tnd": round(val_conso_tot_tnd, 2), "stock_moy_tnd": round(val_stock_moy_tot_tnd, 2), "cible": 6.0},
            "KPI08_Ponctualite_commandes_pct": {"valeur": kpi8_ponctualite, "num": len(a_temps_entieres), "den": len(echues_avec_reception), "cible": 95.0},
            "KPI09_OTIF_fournisseurs_pct": {"valeur": kpi9_otif, "num": len(a_temps_entieres), "den": len(echues_non_annulees), "non_echues": len(non_echues), "annulees": len(annulees), "cible": 90.0},
            "KPI10_Taux_erreurs_donnees_avant_pct": {"valeur": kpi10_err_avant, "apres": 0.0, "bloquantes": tot_bloq, "mineures": tot_min, "brutes": tot_brutes, "nettoyees": tot_net, "cible": 0.0},
        },
        "production_par_mois": prod_par_mois,
        "production_par_ligne": prod_par_ligne,
        "production_par_produit": prod_par_produit,
        "qualite_par_cause": qual_par_cause,
        "qualite_par_produit": qual_par_produit,
        "qualite_par_mois": qual_par_mois,
        "maintenance_totaux": {
            "nb_total_nettoye": len(clean_maint),
            "nb_correctives": len(corr_rows),
            "nb_preventives": len(prev_rows),
            "nb_en_cours": len(open_corr),
            "cout_total_tnd": cout_maint_tot,
        },
        "maintenance_par_machine": maint_par_machine,
        "maintenance_par_mois": maint_par_mois,
        "stock_par_article": stock_par_article,
        "fournisseurs_perf": fourn_perf,
        "qualite_donnees_synthese": qualite_synthese,
    }

    with open(os.path.join(PREP_DIR, "Resume_metriques_reconciliees.json"), "w", encoding="utf-8") as f:
        json.dump(resume, f, ensure_ascii=False, indent=2)
    print("JSON réconcilié écrit -> Resume_metriques_reconciliees.json")

    # =========================================================================
    # GÉNÉRATION DES 3 CLASSEURS EXCEL OFFICIELS (.xlsx)
    # =========================================================================
    # 1) Journal_qualite_donnees.xlsx
    synth_rows = [
        [
            x["Table"], x["LignesBrutes"], x["LignesBloquantes"],
            x["LignesAnomaliesMineures"], x["LignesNettoyees"],
            x["TauxErreurBloquantePct"], x["TauxApresNettoyagePct"],
            "Déduplication + quarantaine erreurs métier + normalisation Power Query"
        ]
        for x in qualite_synthese
    ]
    synth_rows.append([
        "TOTAL FAITS ÉVALUÉS", tot_brutes, tot_bloq, tot_min, tot_net,
        kpi10_err_avant, 0.0, "0 erreur bloquante résiduelle dans le modèle Power BI"
    ])

    regles_rows = [
        ["R01", "Unicité clé métier", "Toutes tables de faits", "Supprimer les doublons exacts sur la clé primaire (ProductionID, ControleID, InterventionID, LigneCommandeID, MouvementID)", "Exclue (dédupliquée)"],
        ["R02", "Intégrité référentielle", "Toutes tables de faits", "Toute clé étrangère (ProduitID, LigneID, MachineID, ArticleID, FournisseurID, ProductionID) doit exister dans sa dimension", "Exclue (quarantaine)"],
        ["R03", "Plage calendaire 2025", "Production, Qualité, Maintenance, Stock", "Date comprise entre 01/01/2025 et 31/12/2025 (Commandes autorisées fin 2025 avec promesse début 2026)", "Exclue (quarantaine)"],
        ["R04", "Cohérence production", "Production.csv", "QuantitéPlanifiée > 0, QuantitéFabriquée >= 0, 0 <= QuantitéRebut <= QuantitéFabriquée", "Exclue (quarantaine)"],
        ["R05", "Cohérence qualité", "Qualite.csv", "QuantitéContrôlée > 0, 0 <= QuantitéDéfectueuse <= QuantitéContrôlée", "Exclue (quarantaine)"],
        ["R06", "Cohérence maintenance", "Maintenance.csv", "HeuresArrêt >= 0, HeuresRéparation >= 0, CoûtTND >= 0, DateCloture >= DateOuverture si clôturée", "Exclue (quarantaine)"],
        ["R07", "Cohérence commandes", "Commandes_Fournisseurs.csv", "QuantitéCommandée > 0, QuantitéReçue >= 0, DateRéception >= DateCommande si reçue", "Exclue (quarantaine)"],
        ["R08", "Cohérence mouvements stock", "Mouvements_Stock.csv", "Quantité > 0 et Sens dans {+1, -1}", "Exclue (quarantaine)"],
        ["R09", "Normalisation libellés/dates", "Toutes tables", "Trim espaces, uniformisation casse/accents, conversion dates jj/mm/aaaa -> ISO", "Corrigée automatiquement"],
        ["R10", "Valeurs manquantes non bloquantes", "Production, Qualité, Maintenance", "Poste, CauseDéfaut ou CausePanne vides remplacés par 'Non renseigné'", "Conservée avec libellé explicite"],
    ]

    write_xlsx(
        os.path.join(PREP_DIR, "Journal_qualite_donnees.xlsx"),
        [
            ("Synthèse_Qualité", ["Table source", "Lignes brutes", "Erreurs bloquantes (lignes)", "Anomalies mineures (corrigées)", "Lignes nettoyées", "KPI 10 Avant (%)", "KPI 10 Après (%)", "Traitement global"], synth_rows),
            ("Journal_Anomalies", ["Table", "Type d'anomalie", "Gravité", "Champ", "Identifiant ligne", "Valeur brute", "Traitement appliqué", "Impact analytique"], [list(a) for a in anomalies_journal]),
            ("Règles_Validation", ["Code règle", "Intitulé", "Périmètre", "Condition métier contrôlée", "Action si violation"], regles_rows),
        ],
    )

    # 2) Dictionnaire_donnees.xlsx
    dict_rows = [
        # Dimensions
        ["DateID", "DIM_DATE", "Identifiant unique du jour (format ISO)", "Texte / Clé", "N/A", "Clé primaire, non nul", "2024-11-01 à 2026-01-31", "Générateur simulé", "Clé de relation vers faits", "2025-07-15"],
        ["Date", "DIM_DATE", "Date calendaire affichée", "Date", "jj/mm/aaaa", "Non nul", "Calendrier civil", "Générateur simulé", "Format date locale Power BI", "15/07/2025"],
        ["Année / Trimestre / Mois / AnnéeMois", "DIM_DATE", "Attributs de regroupement temporel", "Texte / Entier", "N/A", "Non nul", "2024–2026, T1–T4, 01–12", "Dérivé Date", "Hiérarchie calendrier", "2025-07"],
        ["EstOuvré", "DIM_DATE", "Indique un jour ouvré industriel (hors week-end et fériés)", "Texte", "N/A", "Non nul", "Oui, Non", "Hypothèse calendrier tunisien", "Aucun", "Oui"],
        ["ProduitID", "DIM_PRODUIT", "Identifiant unique du produit fini", "Texte", "N/A", "Clé primaire, non nul", "P01 à P06", "Référentiel simulé", "Trim + Majuscule", "P03"],
        ["LibelléProduit", "DIM_PRODUIT", "Désignation commerciale de l'emballage", "Texte", "N/A", "Non nul", "6 produits finis", "Référentiel simulé", "Aucun", "Flacon HDPE 1 L Lait"],
        ["Unité", "DIM_PRODUIT", "Unité de mesure homogène de production", "Texte", "pièce", "Non nul", "pièce", "Référentiel simulé", "Homogénéité agrégats", "pièce"],
        ["LigneID", "DIM_LIGNE", "Identifiant unique de la ligne de production", "Texte", "N/A", "Clé primaire, non nul", "L1, L2, L3", "Référentiel simulé", "Trim + Majuscule", "L2"],
        ["CapacitéThéoriqueParHeure", "DIM_LIGNE", "Cadence nominale théorique de la ligne", "Entier", "pièces/h", "Non nul, > 0", "3600 à 5500", "Hypothèse pédagogique", "Typage entier", "3600"],
        ["MachineID", "DIM_MACHINE", "Identifiant unique de la machine", "Texte", "N/A", "Clé primaire, non nul", "M01 à M08", "Référentiel simulé", "Trim + Majuscule", "M04"],
        ["LibelléMachine / TypeMachine", "DIM_MACHINE", "Nom et famille technique de l'équipement", "Texte", "N/A", "Non nul", "8 machines", "Référentiel simulé", "Aucun", "Souffleuse S1 (ancienne)"],
        ["ArticleID", "DIM_ARTICLE", "Identifiant unique matière première ou consommable", "Texte", "N/A", "Clé primaire, non nul", "A01 à A15", "Référentiel simulé", "Trim + Majuscule", "A02"],
        ["Famille / UnitéStock", "DIM_ARTICLE", "Catégorie d'article et unité de stockage", "Texte", "kg, litre, pièce, rouleau", "Non nul", "3 familles", "Référentiel simulé", "Séparation calculs unités", "Résines / kg"],
        ["StockInitial / SeuilRéappro / StockCible", "DIM_ARTICLE", "Solde au 01/01/2025, seuil d'alerte et stock cible", "Décimal", "UnitéStock", "Non nul, >= 0", "> 0 pour seuils actifs", "Hypothèse pédagogique", "Typage décimal", "2600 / 2200 / 5200"],
        ["CoûtUnitaireMoyenTND", "DIM_ARTICLE", "Coût unitaire standard pondéré simulé", "Décimal", "TND", "Non nul, > 0", "0,12 à 65,00", "Hypothèse pédagogique", "Valorisation rotation stock", "4.65"],
        ["FournisseurID / NomFournisseurFictif", "DIM_FOURNISSEUR", "Identifiant et raison sociale fictive du fournisseur", "Texte", "N/A", "Clé primaire, non nul", "F01 à F10", "Noms inventés (fictifs)", "Trim + Majuscule", "F04 / Sfax Résines (fictif)"],
        # Faits
        ["ProductionID", "FAIT_PRODUCTION", "Identifiant unique de l'ordre de fabrication", "Texte", "N/A", "Clé primaire, non nul", "OF-2025-XXXX", "Fichier Production simulé", "Déduplication sur clé", "OF-2025-0142"],
        ["QuantitéPlanifiée", "FAIT_PRODUCTION", "Volume prévu sur l'ordre de fabrication", "Entier", "pièce", "Non nul, > 0", "> 0", "Fichier Production simulé", "Quarantaine si <= 0", "17500"],
        ["QuantitéFabriquée", "FAIT_PRODUCTION", "Volume total produit (bons + rebuts)", "Entier", "pièce", "Non nul, >= 0", ">= 0", "Fichier Production simulé", "Quarantaine si < 0", "16100"],
        ["QuantitéRebut", "FAIT_PRODUCTION", "Volume mis au rebut en ligne (sous-ensemble fabriqué)", "Entier", "pièce", "Non nul, 0 <= reb <= fab", "0 à QuantitéFabriquée", "Fichier Production simulé", "Quarantaine si > fab ou < 0", "740"],
        ["ControleID", "FAIT_QUALITÉ", "Identifiant unique du contrôle qualité sur lot", "Texte", "N/A", "Clé primaire, non nul", "CQ-2025-XXXX", "Fichier Qualité simulé", "Déduplication sur clé", "CQ-2025-0088"],
        ["QuantitéContrôlée / QuantitéDéfectueuse", "FAIT_QUALITÉ", "Échantillon inspecté et pièces non conformes détectées", "Entier", "pièce", "Ctrl > 0 ; 0 <= Déf <= Ctrl", "> 0 / >= 0", "Fichier Qualité simulé", "Quarantaine si hors plage", "2400 / 85"],
        ["CauseDéfaut / RésultatContrôle", "FAIT_QUALITÉ", "Motif principal de défaut et verdict du contrôle", "Texte", "N/A", "Non nul après PQ", "5 causes / 3 statuts", "Fichier Qualité simulé", "Trim/casse + 'Non renseigné'", "Bavure moulage / Non conforme"],
        ["InterventionID", "FAIT_MAINTENANCE", "Identifiant unique d'intervention maintenance", "Texte", "N/A", "Clé primaire, non nul", "INT-2025-XXXX", "Fichier Maintenance simulé", "Déduplication sur clé", "INT-2025-0065"],
        ["TypeIntervention / Statut", "FAIT_MAINTENANCE", "Nature (Corrective/Préventive) et avancement", "Texte", "N/A", "Non nul", "Corrective, Préventive / Clôturée, En cours", "Fichier Maintenance simulé", "Normalisation casse/accents", "Corrective / Clôturée"],
        ["HeuresArrêt / HeuresRéparation / CoûtTND", "FAIT_MAINTENANCE", "Durée d'immobilisation machine, temps de réparation et coût", "Décimal", "heures / TND", "Non nul, >= 0", ">= 0", "Fichier Maintenance simulé", "Quarantaine si < 0", "7.40 / 5.20 / 1380.50"],
        ["HeuresPlanifiéesOuverture", "FAIT_OUVERTURE_MACHINE", "Heures théoriques d'ouverture planifiées par machine et mois", "Décimal", "heures", "Non nul, > 0", "304 à 368 h/mois", "Calendrier opérationnel simulé", "Base dénominateur KPI 4", "336.0"],
        ["MouvementID / TypeMouvement / Quantité / Sens", "FAIT_STOCK_MOUVEMENT", "Mouvement signé de stock (+1 Entrée, -1 Sortie, +/-1 Ajustement)", "Texte / Décimal / Entier", "UnitéStock", "Qte > 0 ; Sens in {+1,-1}", "Entrée, Sortie, Ajustement", "Fichier Stocks simulé", "Ajout colonne QuantitéSignée", "MVT-2025-00412 / +1"],
        ["LigneCommandeID / CommandeID", "FAIT_COMMANDE", "Identifiant ligne et bon de commande fournisseur", "Texte", "N/A", "Clé primaire, non nul", "LC-XXXX / CMD-2025-XXXX", "Fichier Achats simulé", "Déduplication sur LigneCommandeID", "LC-0105"],
        ["DateCommandeID / DatePromesseID / DateRéceptionID", "FAIT_COMMANDE", "Jalons chronologiques de la ligne de commande", "Date", "jj/mm/aaaa", "Réception nul si En attente", "DateRéception >= DateCommande", "Fichier Achats simulé", "Quarantaine si Réception < Cmd", "2025-07-04 / 2025-07-13"],
        ["QuantitéCommandée / QuantitéReçue / Statut", "FAIT_COMMANDE", "Quantités commandées/reçues et état final de ligne", "Entier / Texte", "UnitéStock", "Cmd > 0 ; Rec >= 0", "Reçue, Partielle, En attente, Annulée", "Fichier Achats simulé", "Normalisation statut", "2000 / 2000 / Reçue"],
    ]
    write_xlsx(
        os.path.join(PREP_DIR, "Dictionnaire_donnees.xlsx"),
        [("Dictionnaire_Données", ["Champ", "Table", "Définition métier", "Type", "Unité", "Clé / Nullabilité", "Valeurs autorisées", "Origine simulée", "Transformation Power Query", "Exemple"], dict_rows)],
    )

    # 3) Liste_KPI_et_formules.xlsx
    kpi_rows = [
        ["KPI 1", "Taux d'atteinte du plan de production", "%", "Mesurer la capacité de l'usine à réaliser les volumes planifiés.", "SUM(QuantitéFabriquée) / SUM(QuantitéPlanifiée) × 100", "DIVIDE([Quantité fabriquée], [Quantité planifiée])", "Production.csv (grain OF, plans > 0, unité pièce)", "Hebdomadaire / Mensuel", ">= 95,0 %", kpi1_atteinte, f"{tot_fab:,} / {tot_plan:,} pièces", "En dessous de la cible (-" + str(round(95.0 - kpi1_atteinte, 2)) + " pts), tiré vers le bas par la ligne L2 en été (juin-sept)."],
        ["KPI 2", "Taux de rebut", "%", "Mesurer la perte matière directe sur les lignes de fabrication.", "SUM(QuantitéRebut) / SUM(QuantitéFabriquée) × 100", "DIVIDE([Quantité rebutée], [Quantité fabriquée])", "Production.csv (fabriquée > 0, sinon BLANK)", "Quotidien / Mensuel", "<= 3,0 %", kpi2_rebut, f"{tot_reb:,} / {tot_fab:,} pièces", "Légèrement au-dessus du seuil cible, concentré sur L2 (Flacon HDPE P03 et Bouteille PET P01)."],
        ["KPI 3", "Taux de non-conformité au contrôle", "%", "Mesurer la proportion de pièces défectueuses sur les lots inspectés.", "SUM(QuantitéDéfectueuse) / SUM(QuantitéContrôlée) × 100", "DIVIDE([Quantité défectueuse], [Quantité contrôlée])", "Qualite.csv (contrôlée > 0 ; distinct des rebuts ligne)", "Hebdomadaire / Mensuel", "<= 2,5 %", kpi3_nc, f"{tot_def:,} / {tot_ctrl:,} pièces", "Au-dessus de la cible ; 3 causes (bavure moulage, épaisseur irrégulière, déformation thermique) expliquent l'essentiel des défauts."],
        ["KPI 4", "Disponibilité opérationnelle des machines", "%", "Mesurer la part des heures planifiées d'ouverture réellement disponibles (hors pannes subies).", "(HeuresPlanifiéesOuverture - HeuresArrêtNonPlanifiées) / HeuresPlanifiéesOuverture × 100", "DIVIDE([Heures ouverture planifiées] - [Heures arrêt non planifiées], [Heures ouverture planifiées])", "Calendrier_Ouverture_Machines.csv + Maintenance.csv (Corrective)", "Mensuel", ">= 90,0 %", kpi4_dispo, f"({tot_ouv_plan:,.0f} - {tot_arret_non_plan:,.1f}) / {tot_ouv_plan:,.0f} h", "Globalement conforme mais masque une forte disparité : la machine M04 chute fortement en été."],
        ["KPI 5", "Durée moyenne de réparation (MTTR)", "heures", "Mesurer la réactivité de la maintenance sur les pannes clôturées.", "SUM(HeuresRéparation correctives clôturées) / Nb interventions correctives clôturées", "DIVIDE(CALCULATE(SUM(...), Statut='Clôturée', Type='Corrective'), [Nb interventions corr. clôturées])", "Maintenance.csv (clôturées uniquement ; ouvertes reportées à part)", "Mensuel", "<= 4,0 h", mttr_corr, f"{len(closed_corr)} clôturées ({len(open_corr)} en cours exclues)", "Dépasse la cible de 4 h ; tiré vers le haut par la complexité des pannes hydrauliques/moteurs sur M04."],
        ["KPI 6", "Couverture sous seuil de réapprovisionnement", "%", "Repérer les références actives menacées de rupture au 31/12/2025.", "Nb articles actifs avec StockClôture < SeuilRéappro / Nb articles actifs avec seuil > 0 × 100", "DIVIDE([Nb articles sous seuil], [Nb articles actifs avec seuil])", "DIM_ARTICLE (StockInitial) + Mouvements_Stock.csv", "Hebdomadaire / Clôture", "<= 10,0 % (0 % rupture)", kpi6_sous_seuil_pct, f"{nb_sous_seuil} / {len(art_info)} articles ({nb_rupture} en rupture)", "Tensions critiques fin 2025 : " + str(nb_sous_seuil) + " articles sous seuil dont " + str(nb_rupture) + " en rupture (A02, A15)."],
        ["KPI 7", "Rotation du stock (en valeur TND)", "tours/an", "Évaluer la vitesse d'écoulement du stock sans sommer des unités physiques hétérogènes.", "Consommation annuelle valorisée (TND) / Stock moyen mensuel valorisé (TND)", "DIVIDE([Consommation annuelle TND], [Stock moyen mensuel TND])", "DIM_ARTICLE + Mouvements_Stock.csv (calcul par article en annexe)", "Mensuel / Annuel", "4 à 10 tours/an", kpi7_rotation_valeur, f"{val_conso_tot_tnd:,.0f} / {val_stock_moy_tot_tnd:,.0f} TND", "Rotation globale saine mais masque des sur-rotations risquées sur A02 et A15 provoquant les ruptures."],
        ["KPI 8", "Taux de lignes de commande reçues à temps", "%", "Mesurer la ponctualité des livraisons sur les commandes échues réceptionnées.", "Nb lignes échues entièrement reçues avec DateRéception <= DatePromesse / Nb lignes échues reçues × 100", "DIVIDE([Lignes reçues à temps], [Lignes échues réceptionnées])", "Commandes_Fournisseurs.csv (hors annulées et non échues)", "Mensuel", ">= 95,0 %", kpi8_ponctualite, f"{len(a_temps_entieres)} / {len(echues_avec_reception)} lignes", "Sous la cible ; fort retard concentré sur F04 et F07."],
        ["KPI 9", "Taux de service fournisseur complet et à temps (OTIF)", "%", "Mesurer la fiabilité conjointe (ponctualité + complétude) sur toutes les lignes échues.", "Nb lignes échues reçues intégralement à temps / Nb lignes échues non annulées × 100", "DIVIDE([Lignes reçues complètes à temps], [Lignes échues non annulées])", "Commandes_Fournisseurs.csv (inclut partielles et en attente échues)", "Mensuel", ">= 90,0 %", kpi9_otif, f"{len(a_temps_entieres)} / {len(echues_non_annulees)} lignes", "Écart significatif face à la cible 90 % à cause des retards et livraisons partielles de F04 et F07."],
        ["KPI 10", "Taux d'erreurs de données détectées (avant nettoyage)", "%", "Quantifier la fiabilité des fichiers sources avant préparation Power Query.", "Nb lignes avec >= 1 erreur bloquante / Nb lignes brutes évaluées × 100", "Mesure calculée via requête synthèse Power Query", "5 tables de faits brutes (avant / après Power Query = 0 %)", "À chaque actualisation", "Tendre vers 0 %", kpi10_err_avant, f"{tot_bloq} bloquantes / {tot_brutes} lignes (+ {tot_min} mineures)", "Les contrôles Power Query interceptent 100 % des erreurs bloquantes avant le chargement du modèle."],
    ]
    write_xlsx(
        os.path.join(ANNEX_DIR, "Liste_KPI_et_formules.xlsx"),
        [("Liste_KPI_TunisPack", ["KPI", "Nom de l'indicateur", "Unité", "Objectif décisionnel", "Formule mathématique", "Mesure DAX (résumé)", "Source et règle de dénominateur", "Fréquence", "Cible pédagogique", "Valeur 2025 calculée", "Détail numérateur / dénominateur", "Interprétation synthétique"], kpi_rows)],
    )


if __name__ == "__main__":
    main()
