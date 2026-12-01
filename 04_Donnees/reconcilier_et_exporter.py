#!/usr/bin/env python3
"""
Audit qualité complet, nettoyage (miroir Power Query), calcul et réconciliation de tous les KPI
(incluant Productivité, Taux de conformité, Valeur de stock, Complétude commandes et détail anomalies)
+ export des classeurs Excel en thème clair (Light Theme) dans 04_Donnees/.
CAS FICTIF — DONNÉES ENTIÈREMENT SIMULÉES (TunisPack Industries, 2025, graine 20250101).
"""

import csv
import datetime
import json
import os
import re
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE, "04_Donnees")
SRC_DIR = os.path.join(DATA_DIR, "CSV_Sources")
DIM_DIR = os.path.join(SRC_DIR, "Dimensions")
CLEAN_DIR = os.path.join(DATA_DIR, "CSV_Nettoyes")

sys.path.insert(0, DATA_DIR)
from xlsx_helper import write_xlsx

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
            return dt.isoformat(), True
        except ValueError:
            return None, False
    return None, False


def norm_case_label(val, mapping):
    s = (val or "").strip()
    key = s.lower()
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

    dim_date = read_csv(os.path.join(DIM_DIR, "DIM_DATE.csv"))
    dim_produit = read_csv(os.path.join(DIM_DIR, "DIM_PRODUIT.csv"))
    dim_ligne = read_csv(os.path.join(DIM_DIR, "DIM_LIGNE.csv"))
    dim_machine = read_csv(os.path.join(DIM_DIR, "DIM_MACHINE.csv"))
    dim_article = read_csv(os.path.join(DIM_DIR, "DIM_ARTICLE.csv"))
    dim_fourn = read_csv(os.path.join(DIM_DIR, "DIM_FOURNISSEUR.csv"))
    cal_ouv = read_csv(os.path.join(SRC_DIR, "Calendrier_Ouverture_Machines.csv"))

    valid_dates = {r["DateID"] for r in dim_date}
    valid_dates_2025 = {r["DateID"] for r in dim_date if r["Année"] == "2025"}
    valid_produits = {r["ProduitID"] for r in dim_produit}
    prod_ligne_map = {r["ProduitID"]: r["LignePrincipale"] for r in dim_produit}
    valid_lignes = {r["LigneID"] for r in dim_ligne}
    valid_machines = {r["MachineID"] for r in dim_machine}
    valid_articles = {r["ArticleID"] for r in dim_article}
    valid_fourn = {r["FournisseurID"] for r in dim_fourn}

    anomalies_journal = []
    qualite_synthese = []

    # Compteurs précis par typologie d'anomalie
    err_stats = {"doublons": 0, "manquantes": 0, "invalides_bloquantes": 0, "format_casse": 0}

    # 1. PRODUCTION
    raw_prod = read_csv(os.path.join(SRC_DIR, "Production.csv"))
    seen_prod_ids = set()
    clean_prod = []
    p_bloq = p_min = p_dup = p_miss = p_inv = p_fmt = 0
    poste_map = {"matin": "Matin", "apres-midi": "Après-midi", "après-midi": "Après-midi"}

    for r in raw_prod:
        pid = (r["ProductionID"] or "").strip()
        raw_date = r["DateID"]
        d_norm, d_fixed = norm_date(raw_date)
        prod_id = (r["ProduitID"] or "").strip().upper()
        ligne_id = (r["LigneID"] or "").strip().upper()
        poste_raw = (r["Poste"] or "").strip()
        row_minor = False

        if prod_id != r["ProduitID"]:
            row_minor = True; p_fmt += 1; err_stats["format_casse"] += 1
            anomalies_journal.append(("Production.csv", "Format/Casse", "Mineure (corrigée)", "ProduitID", pid, r["ProduitID"], f"Normalisé '{prod_id}'", "Aucun"))
        if ligne_id != r["LigneID"]:
            row_minor = True; p_fmt += 1; err_stats["format_casse"] += 1
            anomalies_journal.append(("Production.csv", "Format/Casse", "Mineure (corrigée)", "LigneID", pid, r["LigneID"], f"Normalisé '{ligne_id}'", "Aucun"))
        if d_fixed:
            row_minor = True; p_fmt += 1; err_stats["format_casse"] += 1
            anomalies_journal.append(("Production.csv", "Format date local", "Mineure (corrigée)", "DateID", pid, raw_date, f"Convertie '{d_norm}'", "Aucun"))
        if not poste_raw:
            poste_norm = "Non renseigné"
            row_minor = True; p_miss += 1; err_stats["manquantes"] += 1
            anomalies_journal.append(("Production.csv", "Valeur manquante", "Mineure (corrigée)", "Poste", pid, "<vide>", "Remplacé par 'Non renseigné'", "Conservée"))
        else:
            poste_norm, pc = norm_case_label(poste_raw, poste_map)
            if pc or poste_raw != r["Poste"]:
                row_minor = True; p_fmt += 1; err_stats["format_casse"] += 1
                anomalies_journal.append(("Production.csv", "Format/Casse", "Mineure (corrigée)", "Poste", pid, r["Poste"], f"Normalisé '{poste_norm}'", "Aucun"))

        reasons = []
        is_dup = False
        if pid in seen_prod_ids:
            is_dup = True
            reasons.append(("Doublon exact", "ProductionID", pid, "Dédupliquée (exclue)", "Évite double comptage"))
        if not d_norm or d_norm not in valid_dates_2025:
            reasons.append(("Date hors période 2025", "DateID", raw_date, "Quarantaine (exclue)", "Périmètre 2025"))
        if prod_id not in valid_produits:
            reasons.append(("Clé étrangère orpheline", "ProduitID", prod_id, "Quarantaine (exclue)", "Intégrité référentielle"))
        if ligne_id not in valid_lignes:
            reasons.append(("Clé étrangère orpheline", "LigneID", ligne_id, "Quarantaine (exclue)", "Intégrité référentielle"))

        q_plan = int(float(r["QuantitéPlanifiée"]))
        q_fab = int(float(r["QuantitéFabriquée"]))
        q_reb = int(float(r["QuantitéRebut"]))
        h_plan = float(r["HeuresPlanifiées"])
        h_fonct = float(r["HeuresFonctionnement"])
        if q_plan <= 0:
            reasons.append(("Quantité planifiée <= 0", "QuantitéPlanifiée", str(q_plan), "Quarantaine (exclue)", "Protège dénominateur"))
        if q_fab < 0:
            reasons.append(("Quantité fabriquée < 0", "QuantitéFabriquée", str(q_fab), "Quarantaine (exclue)", "Protège somme"))
        if q_reb < 0 or q_reb > q_fab:
            reasons.append(("Rebut < 0 ou > fabriqué", "QuantitéRebut", f"{q_reb} vs {q_fab}", "Quarantaine (exclue)", "Protège taux de rebut"))

        if reasons:
            p_bloq += 1
            if is_dup:
                p_dup += 1; err_stats["doublons"] += 1
            else:
                p_inv += 1; err_stats["invalides_bloquantes"] += 1
            for typ, fld, valb, trt, imp in reasons:
                anomalies_journal.append(("Production.csv", typ, "Bloquante (exclue)", fld, pid, valb, trt, imp))
        else:
            if row_minor:
                p_min += 1
            seen_prod_ids.add(pid)
            clean_prod.append({
                "ProductionID": pid, "DateID": d_norm, "Poste": poste_norm,
                "ProduitID": prod_id, "LigneID": ligne_id,
                "QuantitéPlanifiée": q_plan, "QuantitéFabriquée": q_fab, "QuantitéRebut": q_reb,
                "HeuresPlanifiées": h_plan, "HeuresFonctionnement": h_fonct,
            })

    write_csv(os.path.join(CLEAN_DIR, "Production_Clean.csv"),
              ["ProductionID", "DateID", "Poste", "ProduitID", "LigneID", "QuantitéPlanifiée", "QuantitéFabriquée", "QuantitéRebut", "HeuresPlanifiées", "HeuresFonctionnement"],
              clean_prod)
    qualite_synthese.append({
        "Table": "Production.csv", "LignesBrutes": len(raw_prod), "Doublons": p_dup,
        "ValeursManquantes": p_miss, "ValeursInvalides": p_inv, "NormalisationsFormat": p_fmt,
        "LignesBloquantes": p_bloq, "LignesAnomaliesMineures": p_min, "LignesNettoyees": len(clean_prod),
        "TauxErreurBloquantePct": round(p_bloq / len(raw_prod) * 100, 2),
        "TauxQualiteAvantPct": round((len(raw_prod) - p_bloq) / len(raw_prod) * 100, 2),
        "TauxQualiteApresPct": 100.0,
    })
    clean_prod_ids = {r["ProductionID"] for r in clean_prod}

    # 2. QUALITÉ
    raw_qual = read_csv(os.path.join(SRC_DIR, "Qualite.csv"))
    seen_qual_ids = set()
    clean_qual = []
    q_bloq = q_min = q_dup = q_miss = q_inv = q_fmt = 0
    res_map = {"conforme": "Conforme", "non conforme": "Non conforme", "sous reserve": "Sous réserve", "sous réserve": "Sous réserve"}

    for r in raw_qual:
        cid = (r["ControleID"] or "").strip()
        d_norm, _ = norm_date(r["DateID"])
        pid_of = (r["ProductionID"] or "").strip()
        prod_id = (r["ProduitID"] or "").strip().upper()
        cause_raw = (r["CauseDéfaut"] or "").strip()
        res_raw = (r["RésultatContrôle"] or "").strip()
        row_minor = False

        if prod_id != r["ProduitID"]:
            row_minor = True; q_fmt += 1; err_stats["format_casse"] += 1
            anomalies_journal.append(("Qualite.csv", "Format/Casse", "Mineure (corrigée)", "ProduitID", cid, r["ProduitID"], f"Normalisé '{prod_id}'", "Aucun"))
        res_norm, rc = norm_case_label(res_raw, res_map)
        if rc or res_raw != r["RésultatContrôle"]:
            row_minor = True; q_fmt += 1; err_stats["format_casse"] += 1
            anomalies_journal.append(("Qualite.csv", "Format/Casse", "Mineure (corrigée)", "RésultatContrôle", cid, r["RésultatContrôle"], f"Normalisé '{res_norm}'", "Aucun"))

        q_ctrl = int(float(r["QuantitéContrôlée"]))
        q_def = int(float(r["QuantitéDéfectueuse"]))
        if not cause_raw:
            cause_norm = "Non renseigné" if q_def > 0 else "Aucune"
            row_minor = True; q_miss += 1; err_stats["manquantes"] += 1
            anomalies_journal.append(("Qualite.csv", "Valeur manquante", "Mineure (corrigée)", "CauseDéfaut", cid, "<vide>", f"Remplacé '{cause_norm}'", "Préserve échantillon"))
        else:
            cause_norm = cause_raw

        reasons = []
        is_dup = False
        if cid in seen_qual_ids:
            is_dup = True
            reasons.append(("Doublon exact", "ControleID", cid, "Dédupliquée (exclue)", "Évite double comptage"))
        if not d_norm or d_norm not in valid_dates_2025:
            reasons.append(("Date invalide", "DateID", r["DateID"], "Quarantaine (exclue)", "Périmètre 2025"))
        if pid_of not in clean_prod_ids:
            reasons.append(("ProductionID orphelin", "ProductionID", pid_of, "Quarantaine (exclue)", "Intégrité OF"))
        if prod_id not in valid_produits:
            reasons.append(("ProduitID orphelin", "ProduitID", prod_id, "Quarantaine (exclue)", "Intégrité produit"))
        if q_ctrl <= 0:
            reasons.append(("Quantité contrôlée <= 0", "QuantitéContrôlée", str(q_ctrl), "Quarantaine (exclue)", "Protège dénominateur"))
        if q_def < 0 or q_def > q_ctrl:
            reasons.append(("Défectueuse < 0 ou > contrôlée", "QuantitéDéfectueuse", f"{q_def} vs {q_ctrl}", "Quarantaine (exclue)", "Protège taux défauts"))

        if reasons:
            q_bloq += 1
            if is_dup:
                q_dup += 1; err_stats["doublons"] += 1
            else:
                q_inv += 1; err_stats["invalides_bloquantes"] += 1
            for typ, fld, valb, trt, imp in reasons:
                anomalies_journal.append(("Qualite.csv", typ, "Bloquante (exclue)", fld, cid, valb, trt, imp))
        else:
            if row_minor:
                q_min += 1
            seen_qual_ids.add(cid)
            clean_qual.append({
                "ControleID": cid, "DateID": d_norm, "ProductionID": pid_of, "ProduitID": prod_id,
                "QuantitéContrôlée": q_ctrl, "QuantitéDéfectueuse": q_def,
                "CauseDéfaut": cause_norm, "RésultatContrôle": res_norm,
            })

    write_csv(os.path.join(CLEAN_DIR, "Qualite_Clean.csv"),
              ["ControleID", "DateID", "ProductionID", "ProduitID", "QuantitéContrôlée", "QuantitéDéfectueuse", "CauseDéfaut", "RésultatContrôle"],
              clean_qual)
    qualite_synthese.append({
        "Table": "Qualite.csv", "LignesBrutes": len(raw_qual), "Doublons": q_dup,
        "ValeursManquantes": q_miss, "ValeursInvalides": q_inv, "NormalisationsFormat": q_fmt,
        "LignesBloquantes": q_bloq, "LignesAnomaliesMineures": q_min, "LignesNettoyees": len(clean_qual),
        "TauxErreurBloquantePct": round(q_bloq / len(raw_qual) * 100, 2),
        "TauxQualiteAvantPct": round((len(raw_qual) - q_bloq) / len(raw_qual) * 100, 2),
        "TauxQualiteApresPct": 100.0,
    })

    # 3. MAINTENANCE
    raw_maint = read_csv(os.path.join(SRC_DIR, "Maintenance.csv"))
    seen_maint_ids = set()
    clean_maint = []
    m_bloq = m_min = m_dup = m_miss = m_inv = m_fmt = 0
    statut_m_map = {"cloturee": "Clôturée", "clôturée": "Clôturée", "en cours": "En cours"}
    type_m_map = {"corrective": "Corrective", "preventive": "Préventive", "préventive": "Préventive"}

    for r in raw_maint:
        iid = (r["InterventionID"] or "").strip()
        d_open, _ = norm_date(r["DateOuvertureID"])
        d_close_raw = (r["DateClotureID"] or "").strip()
        d_close, _ = norm_date(d_close_raw) if d_close_raw else ("", False)
        mid = (r["MachineID"] or "").strip().upper()
        type_norm, tc = norm_case_label(r["TypeIntervention"], type_m_map)
        statut_norm, sc = norm_case_label(r["Statut"], statut_m_map)
        cause_raw = (r["CausePanne"] or "").strip()
        row_minor = False

        if tc or r["TypeIntervention"].strip() != r["TypeIntervention"]:
            row_minor = True; m_fmt += 1; err_stats["format_casse"] += 1
            anomalies_journal.append(("Maintenance.csv", "Format/Casse", "Mineure (corrigée)", "TypeIntervention", iid, r["TypeIntervention"], f"Normalisé '{type_norm}'", "Aucun"))
        if sc or r["Statut"].strip() != r["Statut"]:
            row_minor = True; m_fmt += 1; err_stats["format_casse"] += 1
            anomalies_journal.append(("Maintenance.csv", "Format/Casse", "Mineure (corrigée)", "Statut", iid, r["Statut"], f"Normalisé '{statut_norm}'", "Aucun"))
        if not cause_raw:
            cause_norm = "Non renseigné"
            row_minor = True; m_miss += 1; err_stats["manquantes"] += 1
            anomalies_journal.append(("Maintenance.csv", "Valeur manquante", "Mineure (corrigée)", "CausePanne", iid, "<vide>", "Remplacé 'Non renseigné'", "Conservée"))
        else:
            cause_norm = cause_raw

        h_arr = float(r["HeuresArrêt"])
        h_rep = float(r["HeuresRéparation"])
        cout = float(r["CoûtTND"])
        reasons = []
        is_dup = False
        if iid in seen_maint_ids:
            is_dup = True
            reasons.append(("Doublon exact", "InterventionID", iid, "Dédupliquée (exclue)", "Évite double comptage"))
        if not d_open or d_open not in valid_dates_2025:
            reasons.append(("Date ouverture invalide", "DateOuvertureID", r["DateOuvertureID"], "Quarantaine (exclue)", "Périmètre 2025"))
        if mid not in valid_machines:
            reasons.append(("MachineID orphelin", "MachineID", mid, "Quarantaine (exclue)", "Intégrité machine"))
        if h_arr < 0 or h_rep < 0 or cout < 0:
            reasons.append(("Durée ou coût négatif", "HeuresArrêt", str(h_arr), "Quarantaine (exclue)", "Protège dispo/MTTR"))
        if statut_norm == "Clôturée" and d_open and d_close and d_close < d_open:
            reasons.append(("Clôture < Ouverture", "DateClotureID", f"{d_close} < {d_open}", "Quarantaine (exclue)", "Cohérence dates"))

        if reasons:
            m_bloq += 1
            if is_dup:
                m_dup += 1; err_stats["doublons"] += 1
            else:
                m_inv += 1; err_stats["invalides_bloquantes"] += 1
            for typ, fld, valb, trt, imp in reasons:
                anomalies_journal.append(("Maintenance.csv", typ, "Bloquante (exclue)", fld, iid, valb, trt, imp))
        else:
            if row_minor:
                m_min += 1
            seen_maint_ids.add(iid)
            clean_maint.append({
                "InterventionID": iid, "DateOuvertureID": d_open, "DateClotureID": d_close,
                "MachineID": mid, "TypeIntervention": type_norm, "CausePanne": cause_norm,
                "HeuresArrêt": h_arr, "HeuresRéparation": h_rep, "CoûtTND": cout, "Statut": statut_norm,
            })

    write_csv(os.path.join(CLEAN_DIR, "Maintenance_Clean.csv"),
              ["InterventionID", "DateOuvertureID", "DateClotureID", "MachineID", "TypeIntervention", "CausePanne", "HeuresArrêt", "HeuresRéparation", "CoûtTND", "Statut"],
              clean_maint)
    qualite_synthese.append({
        "Table": "Maintenance.csv", "LignesBrutes": len(raw_maint), "Doublons": m_dup,
        "ValeursManquantes": m_miss, "ValeursInvalides": m_inv, "NormalisationsFormat": m_fmt,
        "LignesBloquantes": m_bloq, "LignesAnomaliesMineures": m_min, "LignesNettoyees": len(clean_maint),
        "TauxErreurBloquantePct": round(m_bloq / len(raw_maint) * 100, 2),
        "TauxQualiteAvantPct": round((len(raw_maint) - m_bloq) / len(raw_maint) * 100, 2),
        "TauxQualiteApresPct": 100.0,
    })

    # 4. COMMANDES FOURNISSEURS
    raw_cmd = read_csv(os.path.join(SRC_DIR, "Commandes_Fournisseurs.csv"))
    seen_cmd_ids = set()
    clean_cmd = []
    c_bloq = c_min = c_dup = c_miss = c_inv = c_fmt = 0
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
        statut_norm, sc = norm_case_label(r["Statut"], statut_c_map)
        row_minor = False

        if fid != r["FournisseurID"]:
            row_minor = True; c_fmt += 1; err_stats["format_casse"] += 1
            anomalies_journal.append(("Commandes_Fournisseurs.csv", "Format/Casse", "Mineure (corrigée)", "FournisseurID", lcid, r["FournisseurID"], f"Normalisé '{fid}'", "Aucun"))
        if sc or r["Statut"].strip() != r["Statut"]:
            row_minor = True; c_fmt += 1; err_stats["format_casse"] += 1
            anomalies_journal.append(("Commandes_Fournisseurs.csv", "Format/Casse", "Mineure (corrigée)", "Statut", lcid, r["Statut"], f"Normalisé '{statut_norm}'", "Aucun"))

        q_cmd = int(float(r["QuantitéCommandée"]))
        q_rec = int(float(r["QuantitéReçue"]))
        pu = float(r["PrixUnitaireTND"])
        reasons = []
        is_dup = False
        if lcid in seen_cmd_ids:
            is_dup = True
            reasons.append(("Doublon exact", "LigneCommandeID", lcid, "Dédupliquée (exclue)", "Évite double comptage"))
        if fid not in valid_fourn:
            reasons.append(("FournisseurID orphelin", "FournisseurID", fid, "Quarantaine (exclue)", "Intégrité fournisseur"))
        if aid not in valid_articles:
            reasons.append(("ArticleID orphelin", "ArticleID", aid, "Quarantaine (exclue)", "Intégrité article"))
        if not d_cmd or d_cmd not in valid_dates or not d_prom or d_prom not in valid_dates:
            reasons.append(("Date invalide", "DateCommandeID", r["DateCommandeID"], "Quarantaine (exclue)", "Cohérence calendrier"))
        if q_cmd <= 0 or q_rec < 0 or pu < 0:
            reasons.append(("Quantité <= 0 ou < 0", "QuantitéCommandée/Reçue", f"{q_cmd}/{q_rec}", "Quarantaine (exclue)", "Protège OTIF"))
        if d_rec and d_cmd and d_rec < d_cmd:
            reasons.append(("Réception < Commande", "DateRéceptionID", f"{d_rec} < {d_cmd}", "Quarantaine (exclue)", "Cohérence dates"))

        if reasons:
            c_bloq += 1
            if is_dup:
                c_dup += 1; err_stats["doublons"] += 1
            else:
                c_inv += 1; err_stats["invalides_bloquantes"] += 1
            for typ, fld, valb, trt, imp in reasons:
                anomalies_journal.append(("Commandes_Fournisseurs.csv", typ, "Bloquante (exclue)", fld, lcid, valb, trt, imp))
        else:
            if row_minor:
                c_min += 1
            seen_cmd_ids.add(lcid)
            clean_cmd.append({
                "LigneCommandeID": lcid, "CommandeID": cid, "FournisseurID": fid, "ArticleID": aid,
                "DateCommandeID": d_cmd, "DatePromesseID": d_prom, "DateRéceptionID": d_rec,
                "QuantitéCommandée": q_cmd, "QuantitéReçue": q_rec, "PrixUnitaireTND": pu, "Statut": statut_norm,
            })

    write_csv(os.path.join(CLEAN_DIR, "Commandes_Fournisseurs_Clean.csv"),
              ["LigneCommandeID", "CommandeID", "FournisseurID", "ArticleID", "DateCommandeID", "DatePromesseID", "DateRéceptionID", "QuantitéCommandée", "QuantitéReçue", "PrixUnitaireTND", "Statut"],
              clean_cmd)
    qualite_synthese.append({
        "Table": "Commandes_Fournisseurs.csv", "LignesBrutes": len(raw_cmd), "Doublons": c_dup,
        "ValeursManquantes": c_miss, "ValeursInvalides": c_inv, "NormalisationsFormat": c_fmt,
        "LignesBloquantes": c_bloq, "LignesAnomaliesMineures": c_min, "LignesNettoyees": len(clean_cmd),
        "TauxErreurBloquantePct": round(c_bloq / len(raw_cmd) * 100, 2),
        "TauxQualiteAvantPct": round((len(raw_cmd) - c_bloq) / len(raw_cmd) * 100, 2),
        "TauxQualiteApresPct": 100.0,
    })

    # 5. MOUVEMENTS STOCK
    raw_mvt = read_csv(os.path.join(SRC_DIR, "Mouvements_Stock.csv"))
    seen_mvt_ids = set()
    clean_mvt = []
    s_bloq = s_min = s_dup = s_miss = s_inv = s_fmt = 0
    type_s_map = {"entree": "Entrée", "entrée": "Entrée", "sortie": "Sortie", "ajustement": "Ajustement"}

    for r in raw_mvt:
        mid = (r["MouvementID"] or "").strip()
        d_norm, _ = norm_date(r["DateID"])
        aid = (r["ArticleID"] or "").strip().upper()
        type_norm, tc = norm_case_label(r["TypeMouvement"], type_s_map)
        qte = float(r["Quantité"])
        sens = int(float(r["Sens"]))
        ref_src = (r["RéférenceSource"] or "").strip()
        row_minor = False

        if aid != r["ArticleID"]:
            row_minor = True; s_fmt += 1; err_stats["format_casse"] += 1
            anomalies_journal.append(("Mouvements_Stock.csv", "Format/Casse", "Mineure (corrigée)", "ArticleID", mid, r["ArticleID"], f"Normalisé '{aid}'", "Aucun"))
        if tc or r["TypeMouvement"].strip() != r["TypeMouvement"]:
            row_minor = True; s_fmt += 1; err_stats["format_casse"] += 1
            anomalies_journal.append(("Mouvements_Stock.csv", "Format/Casse", "Mineure (corrigée)", "TypeMouvement", mid, r["TypeMouvement"], f"Normalisé '{type_norm}'", "Aucun"))

        reasons = []
        is_dup = False
        if mid in seen_mvt_ids:
            is_dup = True
            reasons.append(("Doublon exact", "MouvementID", mid, "Dédupliquée (exclue)", "Évite double mouvement"))
        if not d_norm or d_norm not in valid_dates_2025:
            reasons.append(("Date invalide", "DateID", r["DateID"], "Quarantaine (exclue)", "Périmètre 2025"))
        if aid not in valid_articles:
            reasons.append(("ArticleID orphelin", "ArticleID", aid, "Quarantaine (exclue)", "Intégrité stock"))
        if qte <= 0:
            reasons.append(("Quantité <= 0", "Quantité", str(qte), "Quarantaine (exclue)", "Protège solde"))
        if sens not in (1, -1):
            reasons.append(("Sens invalide", "Sens", str(sens), "Quarantaine (exclue)", "Protège solde"))

        if reasons:
            s_bloq += 1
            if is_dup:
                s_dup += 1; err_stats["doublons"] += 1
            else:
                s_inv += 1; err_stats["invalides_bloquantes"] += 1
            for typ, fld, valb, trt, imp in reasons:
                anomalies_journal.append(("Mouvements_Stock.csv", typ, "Bloquante (exclue)", fld, mid, valb, trt, imp))
        else:
            if row_minor:
                s_min += 1
            seen_mvt_ids.add(mid)
            clean_mvt.append({
                "MouvementID": mid, "DateID": d_norm, "ArticleID": aid, "TypeMouvement": type_norm,
                "Quantité": qte, "Sens": sens, "QuantitéSignée": round(qte * sens, 4), "RéférenceSource": ref_src,
            })

    write_csv(os.path.join(CLEAN_DIR, "Mouvements_Stock_Clean.csv"),
              ["MouvementID", "DateID", "ArticleID", "TypeMouvement", "Quantité", "Sens", "QuantitéSignée", "RéférenceSource"],
              clean_mvt)
    qualite_synthese.append({
        "Table": "Mouvements_Stock.csv", "LignesBrutes": len(raw_mvt), "Doublons": s_dup,
        "ValeursManquantes": s_miss, "ValeursInvalides": s_inv, "NormalisationsFormat": s_fmt,
        "LignesBloquantes": s_bloq, "LignesAnomaliesMineures": s_min, "LignesNettoyees": len(clean_mvt),
        "TauxErreurBloquantePct": round(s_bloq / len(raw_mvt) * 100, 2),
        "TauxQualiteAvantPct": round((len(raw_mvt) - s_bloq) / len(raw_mvt) * 100, 2),
        "TauxQualiteApresPct": 100.0,
    })

    # =========================================================================
    # CALCULS ÉTENDUS & RÉCONCILIATION DES KPI
    # =========================================================================
    tot_plan = sum(r["QuantitéPlanifiée"] for r in clean_prod)
    tot_fab = sum(r["QuantitéFabriquée"] for r in clean_prod)
    tot_reb = sum(r["QuantitéRebut"] for r in clean_prod)
    tot_h_fonct = round(sum(r["HeuresFonctionnement"] for r in clean_prod), 2)
    kpi_realisation = round(tot_fab / tot_plan * 100, 2)
    kpi_productivite = round(tot_fab / tot_h_fonct, 1)
    kpi_rebut = round(tot_reb / tot_fab * 100, 2)

    prod_par_mois, prod_par_ligne, prod_par_produit = {}, {}, {}
    for r in clean_prod:
        ym = r["DateID"][:7]
        for bucket, key in [(prod_par_mois, ym), (prod_par_ligne, r["LigneID"]), (prod_par_produit, r["ProduitID"])]:
            b = bucket.setdefault(key, {"plan": 0, "fab": 0, "reb": 0, "h_fonct": 0.0, "ordres": 0})
            b["plan"] += r["QuantitéPlanifiée"]
            b["fab"] += r["QuantitéFabriquée"]
            b["reb"] += r["QuantitéRebut"]
            b["h_fonct"] += r["HeuresFonctionnement"]
            b["ordres"] += 1
    for bucket in (prod_par_mois, prod_par_ligne, prod_par_produit):
        for b in bucket.values():
            b["h_fonct"] = round(b["h_fonct"], 2)
            b["atteinte_pct"] = round(b["fab"] / b["plan"] * 100, 2)
            b["rebut_pct"] = round(b["reb"] / b["fab"] * 100, 2)
            b["productivite_pcs_h"] = round(b["fab"] / b["h_fonct"], 1)

    # Qualité
    tot_ctrl = sum(r["QuantitéContrôlée"] for r in clean_qual)
    tot_def = sum(r["QuantitéDéfectueuse"] for r in clean_qual)
    kpi_nc = round(tot_def / tot_ctrl * 100, 2)
    kpi_conformite = round((tot_ctrl - tot_def) / tot_ctrl * 100, 2)

    qual_par_cause, qual_par_produit, qual_par_ligne, qual_par_mois = {}, {}, {}, {}
    for r in clean_qual:
        ym = r["DateID"][:7]
        lid = prod_ligne_map[r["ProduitID"]]
        if r["QuantitéDéfectueuse"] > 0:
            qual_par_cause[r["CauseDéfaut"]] = qual_par_cause.get(r["CauseDéfaut"], 0) + r["QuantitéDéfectueuse"]
        for bucket, key in [(qual_par_produit, r["ProduitID"]), (qual_par_ligne, lid), (qual_par_mois, ym)]:
            b = bucket.setdefault(key, {"ctrl": 0, "def": 0, "lots": 0})
            b["ctrl"] += r["QuantitéContrôlée"]
            b["def"] += r["QuantitéDéfectueuse"]
            b["lots"] += 1
    for bucket in (qual_par_produit, qual_par_ligne, qual_par_mois):
        for b in bucket.values():
            b["nc_pct"] = round(b["def"] / b["ctrl"] * 100, 2)
            b["conformite_pct"] = round((b["ctrl"] - b["def"]) / b["ctrl"] * 100, 2)

    # Maintenance
    tot_ouv_plan = sum(float(r["HeuresPlanifiéesOuverture"]) for r in cal_ouv)
    corr_rows = [r for r in clean_maint if r["TypeIntervention"] == "Corrective"]
    prev_rows = [r for r in clean_maint if r["TypeIntervention"] == "Préventive"]
    tot_arret_non_plan = round(sum(r["HeuresArrêt"] for r in corr_rows), 2)
    kpi_dispo = round((tot_ouv_plan - tot_arret_non_plan) / tot_ouv_plan * 100, 2)
    closed_corr = [r for r in corr_rows if r["Statut"] == "Clôturée" and r["HeuresRéparation"] > 0]
    open_corr = [r for r in corr_rows if r["Statut"] == "En cours"]
    mttr_corr = round(sum(r["HeuresRéparation"] for r in closed_corr) / len(closed_corr), 2)
    cout_maint_tot = round(sum(r["CoûtTND"] for r in clean_maint), 2)

    maint_par_cause = {}
    for r in corr_rows:
        c = r["CausePanne"]
        b = maint_par_cause.setdefault(c, {"nb": 0, "heures_arret": 0.0, "cout": 0.0})
        b["nb"] += 1
        b["heures_arret"] = round(b["heures_arret"] + r["HeuresArrêt"], 2)
        b["cout"] = round(b["cout"] + r["CoûtTND"], 2)

    maint_par_machine = {}
    for m in dim_machine:
        mid = m["MachineID"]
        ouv_m = sum(float(x["HeuresPlanifiéesOuverture"]) for x in cal_ouv if x["MachineID"] == mid)
        m_corr = [x for x in corr_rows if x["MachineID"] == mid]
        m_closed = [x for x in closed_corr if x["MachineID"] == mid]
        h_arr_m = round(sum(x["HeuresArrêt"] for x in m_corr), 2)
        h_rep_m = round(sum(x["HeuresRéparation"] for x in m_closed), 2)
        cout_m = round(sum(x["CoûtTND"] for x in clean_maint if x["MachineID"] == mid), 2)
        maint_par_machine[mid] = {
            "LibelléMachine": m["LibelléMachine"], "LigneID": m["LigneID"],
            "HeuresOuverturePlan": ouv_m, "NbIncidentsCorrectifs": len(m_corr),
            "HeuresArretNonPlan": h_arr_m, "DisponibilitePct": round((ouv_m - h_arr_m) / ouv_m * 100, 2),
            "MTTRCorrectifHeures": round(h_rep_m / len(m_closed), 2) if m_closed else None,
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
            "HeuresOuverture": ouv_ym, "NbIncidentsCorrectifs": nb_ym,
            "HeuresArret": arr_ym, "DisponibilitePct": round((ouv_ym - arr_ym) / ouv_ym * 100, 2),
            "CoutTND": cout_ym,
        }

    # Stocks
    art_info = {a["ArticleID"]: a for a in dim_article}
    soldes_fin_mois = {aid: {} for aid in art_info}
    conso_annuelle_qte = {aid: 0.0 for aid in art_info}
    conso_par_mois_tnd = {f"2025-{m:02d}": 0.0 for m in range(1, 13)}
    stock_val_par_mois_tnd = {f"2025-{m:02d}": 0.0 for m in range(1, 13)}

    for aid, info in art_info.items():
        solde = float(info["StockInitial"])
        pu = float(info["CoûtUnitaireMoyenTND"])
        mvts_a = sorted([x for x in clean_mvt if x["ArticleID"] == aid], key=lambda x: (x["DateID"], x["MouvementID"]))
        idx = 0
        for m in range(1, 13):
            ym = f"2025-{m:02d}"
            while idx < len(mvts_a) and mvts_a[idx]["DateID"][:7] <= ym:
                solde += mvts_a[idx]["QuantitéSignée"]
                if mvts_a[idx]["TypeMouvement"] == "Sortie":
                    conso_annuelle_qte[aid] += mvts_a[idx]["Quantité"]
                    conso_par_mois_tnd[ym] = round(conso_par_mois_tnd[ym] + mvts_a[idx]["Quantité"] * pu, 2)
                idx += 1
            soldes_fin_mois[aid][ym] = round(solde, 2)
            stock_val_par_mois_tnd[ym] = round(stock_val_par_mois_tnd[ym] + solde * pu, 2)

    stock_par_article = {}
    nb_sous_seuil = nb_rupture = nb_surstock = 0
    val_conso_tot_tnd = val_stock_moy_tot_tnd = val_stock_cloture_tot_tnd = 0.0
    for aid, info in art_info.items():
        seuil = float(info["SeuilRéapprovisionnement"])
        cible = float(info["StockCible"])
        pu = float(info["CoûtUnitaireMoyenTND"])
        solde_fin = soldes_fin_mois[aid]["2025-12"]
        stock_moy = sum(soldes_fin_mois[aid].values()) / 12.0
        rot_art = round(conso_annuelle_qte[aid] / stock_moy, 2) if stock_moy > 0 else None
        val_conso = conso_annuelle_qte[aid] * pu
        val_moy = stock_moy * pu
        val_clot = solde_fin * pu
        val_conso_tot_tnd += val_conso
        val_stock_moy_tot_tnd += val_moy
        val_stock_cloture_tot_tnd += val_clot

        sous_seuil = solde_fin < seuil
        en_rupture = solde_fin <= 0
        surstock = solde_fin > (cible * 3.0)
        if sous_seuil: nb_sous_seuil += 1
        if en_rupture: nb_rupture += 1
        if surstock: nb_surstock += 1

        stock_par_article[aid] = {
            "RéférenceArticle": info["RéférenceArticle"], "LibelléArticle": info["LibelléArticle"],
            "Famille": info["Famille"], "UnitéStock": info["UnitéStock"],
            "StockInitial": float(info["StockInitial"]), "SeuilRéappro": seuil, "StockCible": cible,
            "StockCloture": solde_fin, "StockMoyenMensuel": round(stock_moy, 1),
            "ConsoAnnuelle": round(conso_annuelle_qte[aid], 1), "RotationAnnuelle": rot_art,
            "SousSeuil": sous_seuil, "EnRupture": en_rupture, "Surstock": surstock,
            "ValeurStockClotureTND": round(val_clot, 2),
        }

    kpi_sous_seuil_pct = round(nb_sous_seuil / len(art_info) * 100, 2)
    kpi_rotation_valeur = round(val_conso_tot_tnd / val_stock_moy_tot_tnd, 2)

    # Fournisseurs
    echues_non_annulees = [r for r in clean_cmd if r["Statut"] != "Annulée" and r["DatePromesseID"] <= REF_DATE]
    non_echues = [r for r in clean_cmd if r["Statut"] != "Annulée" and r["DatePromesseID"] > REF_DATE]
    annulees = [r for r in clean_cmd if r["Statut"] == "Annulée"]
    echues_avec_reception = [r for r in echues_non_annulees if r["Statut"] in ("Reçue", "Partielle")]
    a_temps_entieres = [r for r in echues_non_annulees if r["Statut"] == "Reçue" and r["DateRéceptionID"] <= r["DatePromesseID"]]

    kpi_ponctualite = round(len(a_temps_entieres) / len(echues_avec_reception) * 100, 2)
    kpi_otif = round(len(a_temps_entieres) / len(echues_non_annulees) * 100, 2)
    tot_q_cmd_ech = sum(r["QuantitéCommandée"] for r in echues_non_annulees)
    tot_q_rec_ech = sum(r["QuantitéReçue"] for r in echues_non_annulees)
    kpi_completude_qte = round(tot_q_rec_ech / tot_q_cmd_ech * 100, 2)

    fourn_perf = {}
    for f in dim_fourn:
        fid = f["FournisseurID"]
        fe = [r for r in echues_non_annulees if r["FournisseurID"] == fid]
        fr = [r for r in echues_avec_reception if r["FournisseurID"] == fid]
        fo = [r for r in a_temps_entieres if r["FournisseurID"] == fid]
        fp = [r for r in fe if r["Statut"] == "Partielle"]
        fret = [r for r in fe if (r["Statut"] == "En attente") or (r["DateRéceptionID"] and r["DateRéceptionID"] > r["DatePromesseID"])]
        q_c = sum(r["QuantitéCommandée"] for r in fe)
        q_r = sum(r["QuantitéReçue"] for r in fe)
        fourn_perf[fid] = {
            "NomFournisseurFictif": f["NomFournisseurFictif"], "CatégorieAchat": f["CatégorieAchat"],
            "LignesEchues": len(fe), "LignesOTIF": len(fo), "LignesPartielles": len(fp), "LignesEnRetard": len(fret),
            "TauxPonctualitePct": round(len(fo) / len(fr) * 100, 2) if fr else None,
            "TauxOTIFPct": round(len(fo) / len(fe) * 100, 2) if fe else None,
            "TauxSatisfactionQtePct": round(q_r / q_c * 100, 2) if q_c else None,
        }

    # Qualité données globale
    tot_brutes = sum(x["LignesBrutes"] for x in qualite_synthese)
    tot_bloq = sum(x["LignesBloquantes"] for x in qualite_synthese)
    tot_min = sum(x["LignesAnomaliesMineures"] for x in qualite_synthese)
    tot_net = sum(x["LignesNettoyees"] for x in qualite_synthese)
    kpi_err_avant = round(tot_bloq / tot_brutes * 100, 2)
    kpi_qualite_avant = round((tot_brutes - tot_bloq) / tot_brutes * 100, 2)

    resume = {
        "meta": {
            "entreprise": "TunisPack Industries (Cas fictif)",
            "periode": "01/01/2025 - 31/12/2025",
            "date_reference": "31/12/2025",
            "devise": "TND",
            "statut": "Cas fictif — Données simulées à des fins pédagogiques — Exercice 2025 (graine 20250101)",
        },
        "kpi": {
            "KPI01_Taux_atteinte_plan_pct": {"valeur": kpi_realisation, "num": tot_fab, "den": tot_plan, "unite": "pièce", "cible": 95.0},
            "KPI01b_Productivite_pcs_h": {"valeur": kpi_productivite, "num": tot_fab, "den": tot_h_fonct, "unite": "pièces/h", "cible": 3500.0},
            "KPI02_Taux_rebut_pct": {"valeur": kpi_rebut, "num": tot_reb, "den": tot_fab, "unite": "pièce", "cible": 3.0},
            "KPI03_Taux_non_conformite_pct": {"valeur": kpi_nc, "num": tot_def, "den": tot_ctrl, "unite": "pièce", "cible": 2.5},
            "KPI03b_Taux_conformite_pct": {"valeur": kpi_conformite, "num": tot_ctrl - tot_def, "den": tot_ctrl, "unite": "pièce", "cible": 97.5},
            "KPI04_Disponibilite_machines_pct": {"valeur": kpi_dispo, "heures_ouverture": tot_ouv_plan, "heures_arret_non_plan": tot_arret_non_plan, "cible": 90.0},
            "KPI05_MTTR_correctif_heures": {"valeur": mttr_corr, "nb_cloturees_corr": len(closed_corr), "nb_ouvertes": len(open_corr), "cible": 4.0},
            "KPI06_Couverture_sous_seuil_pct": {"valeur": kpi_sous_seuil_pct, "nb_sous_seuil": nb_sous_seuil, "nb_rupture": nb_rupture, "nb_surstock": nb_surstock, "den": len(art_info), "val_stock_cloture_tnd": round(val_stock_cloture_tot_tnd, 2), "cible": 10.0},
            "KPI07_Rotation_stock_valeur": {"valeur": kpi_rotation_valeur, "conso_tnd": round(val_conso_tot_tnd, 2), "stock_moy_tnd": round(val_stock_moy_tot_tnd, 2), "cible": 6.0},
            "KPI08_Ponctualite_commandes_pct": {"valeur": kpi_ponctualite, "num": len(a_temps_entieres), "den": len(echues_avec_reception), "cible": 95.0},
            "KPI09_OTIF_fournisseurs_pct": {"valeur": kpi_otif, "num": len(a_temps_entieres), "den": len(echues_non_annulees), "completude_qte_pct": kpi_completude_qte, "non_echues": len(non_echues), "annulees": len(annulees), "cible": 90.0},
            "KPI10_Taux_erreurs_donnees_avant_pct": {"valeur": kpi_err_avant, "qualite_avant_pct": kpi_qualite_avant, "qualite_apres_pct": 100.0, "apres": 0.0, "bloquantes": tot_bloq, "mineures": tot_min, "brutes": tot_brutes, "nettoyees": tot_net, "detail_types": err_stats, "cible": 0.0},
        },
        "production_par_mois": prod_par_mois,
        "production_par_ligne": prod_par_ligne,
        "production_par_produit": prod_par_produit,
        "qualite_par_cause": qual_par_cause,
        "qualite_par_produit": qual_par_produit,
        "qualite_par_ligne": qual_par_ligne,
        "qualite_par_mois": qual_par_mois,
        "maintenance_totaux": {"nb_total_nettoye": len(clean_maint), "nb_correctives": len(corr_rows), "nb_preventives": len(prev_rows), "nb_en_cours": len(open_corr), "cout_total_tnd": cout_maint_tot},
        "maintenance_par_cause": maint_par_cause,
        "maintenance_par_machine": maint_par_machine,
        "maintenance_par_mois": maint_par_mois,
        "stock_par_article": stock_par_article,
        "stock_conso_mensuelle_tnd": conso_par_mois_tnd,
        "stock_valeur_mensuelle_tnd": stock_val_par_mois_tnd,
        "fournisseurs_perf": fourn_perf,
        "qualite_donnees_synthese": qualite_synthese,
    }

    with open(os.path.join(DATA_DIR, "Resume_metriques_reconciliees.json"), "w", encoding="utf-8") as f:
        json.dump(resume, f, ensure_ascii=False, indent=2)

    # Exporter classeurs Excel en Thème Clair dans 04_Donnees/
    # 1) TunisPack_Donnees_Finales.xlsx (données nettoyées prêtes pour consultation directe)
    def to_rows(dict_list, cols):
        out = []
        for r in dict_list:
            row = []
            for c in cols:
                v = r[c]
                if isinstance(v, (int, float)):
                    row.append(v)
                else:
                    row.append(v)
            out.append(row)
        return out

    write_xlsx(
        os.path.join(DATA_DIR, "TunisPack_Donnees_Finales.xlsx"),
        [
            ("DIM_PRODUIT", list(dim_produit[0].keys()), to_rows(dim_produit, list(dim_produit[0].keys()))),
            ("DIM_LIGNE", list(dim_ligne[0].keys()), to_rows(dim_ligne, list(dim_ligne[0].keys()))),
            ("DIM_MACHINE", list(dim_machine[0].keys()), to_rows(dim_machine, list(dim_machine[0].keys()))),
            ("DIM_ARTICLE", list(dim_article[0].keys()), to_rows(dim_article, list(dim_article[0].keys()))),
            ("DIM_FOURNISSEUR", list(dim_fourn[0].keys()), to_rows(dim_fourn, list(dim_fourn[0].keys()))),
            ("CALENDRIER_OUV", list(cal_ouv[0].keys()), to_rows(cal_ouv, list(cal_ouv[0].keys()))),
            ("FAIT_PRODUCTION", list(clean_prod[0].keys()), to_rows(clean_prod, list(clean_prod[0].keys()))),
            ("FAIT_QUALITE", list(clean_qual[0].keys()), to_rows(clean_qual, list(clean_qual[0].keys()))),
            ("FAIT_MAINTENANCE", list(clean_maint[0].keys()), to_rows(clean_maint, list(clean_maint[0].keys()))),
            ("FAIT_STOCK_MVT", list(clean_mvt[0].keys()), to_rows(clean_mvt, list(clean_mvt[0].keys()))),
            ("FAIT_COMMANDE", list(clean_cmd[0].keys()), to_rows(clean_cmd, list(clean_cmd[0].keys()))),
        ],
    )

    # 2) Audit_Qualite_Donnees.xlsx
    synth_rows = [
        [x["Table"], x["LignesBrutes"], x["Doublons"], x["ValeursManquantes"], x["ValeursInvalides"], x["NormalisationsFormat"], x["LignesNettoyees"], x["TauxErreurBloquantePct"], x["TauxQualiteAvantPct"], x["TauxQualiteApresPct"]]
        for x in qualite_synthese
    ]
    synth_rows.append([
        "TOTAL FAITS", tot_brutes, err_stats["doublons"], err_stats["manquantes"],
        err_stats["invalides_bloquantes"], err_stats["format_casse"], tot_net,
        kpi_err_avant, kpi_qualite_avant, 100.0
    ])
    write_xlsx(
        os.path.join(DATA_DIR, "Audit_Qualite_Donnees.xlsx"),
        [
            ("Synthèse_Audit", ["Table source", "Brutes", "Doublons", "Valeurs manquantes", "Invalides bloquantes", "Formats corrigés", "Nettoyées", "Erreurs bloq. (%)", "Qualité avant (%)", "Qualité après (%)"], synth_rows),
            ("Journal_Anomalies", ["Table", "Type", "Gravité", "Champ", "Identifiant", "Valeur brute", "Traitement", "Impact"], [list(a) for a in anomalies_journal]),
        ],
    )

    # 3) Dictionnaire_Donnees.xlsx (copieLight-Theme enrichie)
    dict_rows = [
        ["DateID", "DIM_DATE", "Clé jour format ISO", "Texte", "N/A", "Clé primaire, non nul", "2024-11-01 à 2026-01-31", "2025-07-15"],
        ["Date / AnnéeMois / EstOuvré", "DIM_DATE", "Date civile, mois et statut jour ouvré", "Date / Texte", "jj/mm/aaaa", "Non nul", "Oui / Non", "15/07/2025 / Oui"],
        ["ProduitID / LibelléProduit / Unité", "DIM_PRODUIT", "Identifiant produit fini (unité homogène pièce)", "Texte", "pièce", "Clé primaire, non nul", "P01 à P06", "P03 / Flacon HDPE 1 L"],
        ["LigneID / CapacitéThéoriqueParHeure", "DIM_LIGNE", "Ligne de production et cadence théorique", "Texte / Entier", "pièces/h", "Clé primaire, > 0", "L1, L2, L3", "L2 / 3600"],
        ["MachineID / LibelléMachine / LigneID", "DIM_MACHINE", "Équipement rattaché à une ligne", "Texte", "N/A", "Clé primaire, non nul", "M01 à M08", "M04 / Souffleuse S1"],
        ["ArticleID / Famille / UnitéStock", "DIM_ARTICLE", "Article matière/consommable et unité physique", "Texte", "kg, l, pcs, roul.", "Clé primaire, non nul", "A01 à A15", "A02 / Résines / kg"],
        ["StockInitial / SeuilRéappro / StockCible / CoûtTND", "DIM_ARTICLE", "Solde au 01/01/2025, seuils et coût unitaire", "Décimal", "UnitéStock / TND", "Non nul, >= 0", "Seuil > 0", "2600 / 2200 / 4,65"],
        ["FournisseurID / NomFournisseurFictif / DélaiJours", "DIM_FOURNISSEUR", "Fournisseur fictif et délai contractuel", "Texte / Entier", "jours", "Clé primaire, non nul", "F01 à F10", "F04 / 9 j"],
        ["ProductionID / QuantitéPlanifiée / Fabriquée / Rebut", "FAIT_PRODUCTION", "OF journalier par poste et quantités en pièces", "Texte / Entier", "pièce", "Plan > 0 ; 0<=Reb<=Fab", "OF-2025-XXXX", "17500 / 16100 / 740"],
        ["HeuresPlanifiées / HeuresFonctionnement", "FAIT_PRODUCTION", "Heures allouées et temps réel de marche", "Décimal", "heures", "> 0", "0 à 12 h/OF", "8,0 / 7,15"],
        ["ControleID / QuantitéContrôlée / Défectueuse / Cause", "FAIT_QUALITÉ", "Contrôle qualité sur lot et défauts détectés", "Texte / Entier", "pièce", "Ctrl > 0 ; 0<=Déf<=Ctrl", "5 causes", "2400 / 85 / Bavure"],
        ["InterventionID / Type / Statut / HeuresArrêt / Réparation / Coût", "FAIT_MAINTENANCE", "Intervention corrective/préventive, durées et coût", "Texte / Décimal", "heures / TND", "Durées/coût >= 0", "Clôturée / En cours", "7,4 / 5,2 / 1380,5"],
        ["CalendrierID / HeuresPlanifiéesOuverture", "FAIT_OUVERTURE_MACHINE", "Heures d'ouverture planifiées (Machine × Mois)", "Texte / Décimal", "heures", "Non nul, > 0", "304 à 368 h/mois", "336,0 h"],
        ["MouvementID / TypeMouvement / Quantité / Sens", "FAIT_STOCK_MOUVEMENT", "Mouvement signé (+1 Entrée, -1 Sortie)", "Texte / Décimal", "UnitéStock", "Qte > 0 ; Sens in {+1,-1}", "Entrée/Sortie/Ajust.", "MVT-2025-00412 / +1"],
        ["LigneCommandeID / Dates Cmd-Prom-Réc / Qtes / Statut", "FAIT_COMMANDE", "Ligne commande fournisseur et réception", "Texte / Date / Entier", "UnitéStock / TND", "Cmd > 0 ; Réc >= Cmd", "Reçue/Partielle/Att./Ann.", "LC-0105 / Reçue"],
    ]
    write_xlsx(
        os.path.join(DATA_DIR, "Dictionnaire_Donnees.xlsx"),
        [("Dictionnaire_Données", ["Champ(s)", "Table", "Définition métier", "Type", "Unité", "Clé / Règle", "Valeurs autorisées", "Exemple"], dict_rows)],
    )

    # 4) Documentation_Generation_Donnees.txt
    with open(os.path.join(DATA_DIR, "Documentation_Generation_Donnees.txt"), "w", encoding="utf-8") as f:
        f.write(f"""DOCUMENTATION DE GÉNÉRATION DES DONNÉES — TUNISPACK INDUSTRIES
=======================================================================
STATUT : CAS FICTIF — DONNÉES ENTIÈREMENT SYNTHÉTIQUES (EXERCICE 2025)
=======================================================================

1. Reproductibilité et sources
- Graine aléatoire fixe : seed = 20250101 (générateur déterministe).
- Période simulée : 01/01/2025 au 31/12/2025 (date de référence : 31/12/2025).
- Formats : CSV UTF-8 (séparateur virgule) + classeur consolidé TunisPack_Donnees_Finales.xlsx.
- Total enregistrements de faits bruts : {tot_brutes:,} lignes -> {tot_net:,} lignes nettoyées ({tot_bloq} erreurs bloquantes exclues : {err_stats['doublons']} doublons exacts, {err_stats['invalides_bloquantes']} violations de règles/intégrité ; {tot_min} lignes avec anomalies mineures normalisées : {err_stats['manquantes']} valeurs manquantes, {err_stats['format_casse']} formats/casses).

2. Chiffres clés réconciliés (2025)
- Production : {tot_fab:,} pièces fabriquées / {tot_plan:,} planifiées (Taux de réalisation = {kpi_realisation:.2f} %) ; Productivité = {kpi_productivite:.1f} pièces/h ({tot_h_fonct:,.2f} h fonctionnement) ; Rebuts = {tot_reb:,} pièces ({kpi_rebut:.2f} %).
- Qualité : {tot_ctrl:,} pièces inspectées, {tot_def:,} défectueuses (Taux de défauts = {kpi_nc:.2f} % ; Taux de conformité = {kpi_conformite:.2f} %).
- Maintenance : {len(corr_rows)} pannes correctives + {len(prev_rows)} préventives ({len(clean_maint)} total), {tot_arret_non_plan:.2f} h d'arrêt non planifiées sur {tot_ouv_plan:,.0f} h d'ouverture planifiées (Disponibilité = {kpi_dispo:.2f} %), MTTR = {mttr_corr:.2f} h ({len(closed_corr)} clôturées, {len(open_corr)} en cours exclues), coût simulé = {cout_maint_tot:,.2f} TND.
- Stocks (31/12/2025) : valeur de clôture = {val_stock_cloture_tot_tnd:,.2f} TND, {nb_sous_seuil} articles sous seuil et {nb_rupture} en rupture (A02, A15 = {kpi_sous_seuil_pct:.2f} %), rotation globale valorisée = {kpi_rotation_valeur:.2f} tours/an.
- Fournisseurs : {len(echues_non_annulees)} lignes échues non annulées ({len(non_echues)} non échues en 2026 et {len(annulees)} annulées exclues) ; Ponctualité sur réceptions = {kpi_ponctualite:.2f} % ({len(a_temps_entieres)}/{len(echues_avec_reception)}) ; Service OTIF = {kpi_otif:.2f} % ({len(a_temps_entieres)}/{len(echues_non_annulees)}) ; Complétude quantités = {kpi_completude_qte:.2f} %.
""".replace(",", " "))
    print("Réconciliation et exports 04_Donnees/ terminés.")
    print(f"Productivité: {kpi_productivite} pcs/h | Conformité: {kpi_conformite}% | Valeur stock clôture: {val_stock_cloture_tot_tnd:.2f} TND")


if __name__ == "__main__":
    main()
