#!/usr/bin/env python3
"""
Génère la maquette interactive 5 pages du tableau de bord Power BI
(03_PowerBI/Maquette_Tableau_de_Bord.html) directement à partir des données
nettoyées et réconciliées (02_Preparation/Donnees_nettoyees & JSON).
CAS FICTIF — DONNÉES SIMULÉES 2025.
"""

import csv
import json
import os

BASE = "/home/tbk/Projects/tunisPack/TunisPack_BI"
JSON_PATH = os.path.join(BASE, "02_Preparation", "Resume_metriques_reconciliees.json")
CLEAN_DIR = os.path.join(BASE, "02_Preparation", "Donnees_nettoyees")
DIM_DIR = os.path.join(BASE, "01_Donnees_sources", "Dimensions")
OUT_HTML = os.path.join(BASE, "03_PowerBI", "Maquette_Tableau_de_Bord.html")

with open(JSON_PATH, "r", encoding="utf-8") as f:
    resume = json.load(f)


def load_csv(path):
    with open(path, "r", encoding="utf-8") as f:
        return list(csv.DictReader(f))


# Agrégats légers embarqués pour permettre un filtrage réel interactif par mois/ligne/machine/fournisseur
prod_clean = load_csv(os.path.join(CLEAN_DIR, "Production_Clean.csv"))
qual_clean = load_csv(os.path.join(CLEAN_DIR, "Qualite_Clean.csv"))
maint_clean = load_csv(os.path.join(CLEAN_DIR, "Maintenance_Clean.csv"))
cmd_clean = load_csv(os.path.join(CLEAN_DIR, "Commandes_Fournisseurs_Clean.csv"))
cal_ouv = load_csv(os.path.join(BASE, "01_Donnees_sources", "Calendrier_Ouverture_Machines.csv"))
dim_prod = {r["ProduitID"]: r for r in load_csv(os.path.join(DIM_DIR, "DIM_PRODUIT.csv"))}
dim_ligne = {r["LigneID"]: r for r in load_csv(os.path.join(DIM_DIR, "DIM_LIGNE.csv"))}
dim_mach = {r["MachineID"]: r for r in load_csv(os.path.join(DIM_DIR, "DIM_MACHINE.csv"))}
dim_fourn = {r["FournisseurID"]: r for r in load_csv(os.path.join(DIM_DIR, "DIM_FOURNISSEUR.csv"))}

# Pré-agréger par (Mois, LigneID, ProduitID) pour filtrage JS instantané
prod_agg = {}
for r in prod_clean:
    k = f"{r['DateID'][:7]}|{r['LigneID']}|{r['ProduitID']}"
    b = prod_agg.setdefault(k, {"m": r["DateID"][:7], "l": r["LigneID"], "p": r["ProduitID"], "plan": 0, "fab": 0, "reb": 0})
    b["plan"] += int(r["QuantitéPlanifiée"])
    b["fab"] += int(r["QuantitéFabriquée"])
    b["reb"] += int(r["QuantitéRebut"])

qual_agg = {}
for r in qual_clean:
    p_ligne = dim_prod[r["ProduitID"]]["LignePrincipale"]
    k = f"{r['DateID'][:7]}|{p_ligne}|{r['ProduitID']}|{r['CauseDéfaut']}"
    b = qual_agg.setdefault(k, {"m": r["DateID"][:7], "l": p_ligne, "p": r["ProduitID"], "c": r["CauseDéfaut"], "ctrl": 0, "def": 0})
    b["ctrl"] += int(r["QuantitéContrôlée"])
    b["def"] += int(r["QuantitéDéfectueuse"])

maint_agg = []
for r in maint_clean:
    mid = r["MachineID"]
    maint_agg.append({
        "m": r["DateOuvertureID"][:7],
        "mid": mid,
        "l": dim_mach[mid]["LigneID"],
        "t": r["TypeIntervention"],
        "st": r["Statut"],
        "arr": float(r["HeuresArrêt"]),
        "rep": float(r["HeuresRéparation"]),
        "cout": float(r["CoûtTND"]),
    })

ouv_agg = [
    {"m": r["AnnéeMois"], "mid": r["MachineID"], "l": r["LigneID"], "h": float(r["HeuresPlanifiéesOuverture"])}
    for r in cal_ouv
]

cmd_agg = [
    {
        "m": r["DatePromesseID"][:7],
        "fid": r["FournisseurID"],
        "st": r["Statut"],
        "echue": r["DatePromesseID"] <= "2025-12-31",
        "otif": (r["Statut"] == "Reçue" and r["DatePromesseID"] <= "2025-12-31" and r["DateRéceptionID"] != "" and r["DateRéceptionID"] <= r["DatePromesseID"]),
    }
    for r in cmd_clean
]

payload = {
    "resume": resume,
    "prod_agg": list(prod_agg.values()),
    "qual_agg": list(qual_agg.values()),
    "maint_agg": maint_agg,
    "ouv_agg": ouv_agg,
    "cmd_agg": cmd_agg,
    "dim_prod": dim_prod,
    "dim_ligne": dim_ligne,
    "dim_mach": dim_mach,
    "dim_fourn": dim_fourn,
}

html_content = f"""<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>TunisPack Industries — Tableau de Bord BI Industrielle (Cas fictif)</title>
  <style>
    :root {{
      --navy: #0f2540;
      --navy-2: #1e3a5f;
      --blue: #2563eb;
      --teal: #0d9488;
      --amber: #d97706;
      --red: #dc2626;
      --bg: #f1f5f9;
      --card: rgba(255, 255, 255, 0.88);
      --border: rgba(148, 163, 184, 0.35);
      --text: #0f172a;
      --muted: #475569;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: "Plus Jakarta Sans", "Segoe UI", system-ui, -apple-system, sans-serif;
      background: radial-gradient(circle at top left, #e2e8f0 0%, #f8fafc 45%, #eef2ff 100%);
      color: var(--text);
      min-height: 100vh;
      line-height: 1.45;
    }}
    .mono, .num {{
      font-family: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, monospace;
      font-variant-numeric: tabular-nums;
    }}
    .sim-banner {{
      background: linear-gradient(90deg, var(--navy) 0%, var(--navy-2) 60%, #1d4ed8 100%);
      color: #fff;
      padding: 8px 24px;
      font-size: 12px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 8px;
      position: sticky;
      top: 0;
      z-index: 50;
      box-shadow: 0 4px 20px rgba(15, 37, 64, 0.25);
    }}
    .sim-badge {{
      background: rgba(251, 191, 36, 0.2);
      border: 1px solid rgba(251, 191, 36, 0.6);
      color: #fde68a;
      padding: 2px 10px;
      border-radius: 999px;
      font-weight: 700;
      letter-spacing: 0.03em;
    }}
    header.app-header {{
      max-width: 1400px;
      margin: 16px auto 12px;
      padding: 0 20px;
      display: flex;
      justify-content: space-between;
      align-items: flex-end;
      flex-wrap: wrap;
      gap: 14px;
    }}
    .brand h1 {{
      font-size: 22px;
      font-weight: 800;
      color: var(--navy);
      text-wrap: balance;
    }}
    .brand p {{
      font-size: 13px;
      color: var(--muted);
      text-wrap: pretty;
    }}
    .slicers {{
      display: flex;
      gap: 10px;
      flex-wrap: wrap;
      align-items: center;
      background: var(--card);
      backdrop-filter: blur(12px);
      padding: 10px 14px;
      border-radius: 14px;
      border: 1px solid var(--border);
      box-shadow: inset 0 1px 0 rgba(255,255,255,0.8), 0 6px 20px rgba(15,23,42,0.06);
    }}
    .slicer-group {{
      display: flex;
      flex-direction: column;
      gap: 2px;
    }}
    .slicer-group label {{
      font-size: 10px;
      font-weight: 700;
      text-transform: uppercase;
      color: var(--muted);
      letter-spacing: 0.05em;
    }}
    select, button.reset-btn {{
      font-family: inherit;
      font-size: 12.5px;
      padding: 6px 10px;
      border-radius: 8px;
      border: 1px solid #cbd5e1;
      background: #fff;
      color: var(--text);
      cursor: pointer;
      transition: transform 0.12s ease, border-color 0.15s ease;
    }}
    select:focus {{ outline: 2px solid var(--blue); border-color: var(--blue); }}
    button.reset-btn {{
      background: var(--navy);
      color: #fff;
      border-color: var(--navy);
      font-weight: 600;
      margin-top: 12px;
    }}
    button.reset-btn:hover {{ background: var(--blue); border-color: var(--blue); }}
    button.reset-btn:active, .tab-btn:active {{ transform: scale(0.98); }}

    nav.tabs {{
      max-width: 1400px;
      margin: 0 auto 16px;
      padding: 0 20px;
      display: flex;
      gap: 8px;
      flex-wrap: wrap;
    }}
    .tab-btn {{
      border: 1px solid var(--border);
      background: rgba(255,255,255,0.75);
      backdrop-filter: blur(8px);
      padding: 9px 16px;
      border-radius: 10px;
      font-size: 13px;
      font-weight: 600;
      color: var(--muted);
      cursor: pointer;
      transition: all 0.18s ease;
    }}
    .tab-btn.active {{
      background: var(--navy);
      color: #fff;
      border-color: var(--navy);
      box-shadow: 0 8px 20px rgba(15, 37, 64, 0.22);
    }}

    main {{
      max-width: 1400px;
      margin: 0 auto 40px;
      padding: 0 20px;
    }}
    .page {{ display: none; }}
    .page.active {{ display: block; }}

    .question-bar {{
      background: linear-gradient(135deg, rgba(30,58,95,0.06), rgba(37,99,235,0.05));
      border-left: 4px solid var(--blue);
      padding: 10px 14px;
      border-radius: 8px;
      margin-bottom: 16px;
      font-size: 13px;
      color: var(--navy);
      display: flex;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 8px;
    }}

    .kpi-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
      gap: 14px;
      margin-bottom: 16px;
    }}
    .card {{
      position: relative;
      background: var(--card);
      backdrop-filter: blur(12px);
      border-radius: 14px;
      padding: 16px;
      border: 1px solid var(--border);
      box-shadow: inset 0 1px 0 rgba(255,255,255,0.9), 0 8px 24px rgba(15, 23, 42, 0.06);
      overflow: hidden;
      transition: transform 0.15s ease, box-shadow 0.2s ease;
    }}
    .card::before {{
      content: "";
      position: absolute;
      inset: 0;
      background: radial-gradient(350px circle at var(--mouse-x, 50%) var(--mouse-y, 50%), rgba(37, 99, 235, 0.09), transparent 45%);
      pointer-events: none;
    }}
    .kpi-label {{
      font-size: 11.5px;
      font-weight: 700;
      color: var(--muted);
      text-transform: uppercase;
      letter-spacing: 0.04em;
    }}
    .kpi-value {{
      font-size: 28px;
      font-weight: 800;
      margin: 6px 0 4px;
      color: var(--navy);
    }}
    .kpi-meta {{
      font-size: 11.5px;
      color: var(--muted);
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 6px;
    }}
    .pill {{
      padding: 2px 8px;
      border-radius: 999px;
      font-size: 11px;
      font-weight: 700;
      display: inline-block;
    }}
    .pill.ok {{ background: #dcfce7; color: #166534; }}
    .pill.warn {{ background: #fef3c7; color: #92400e; }}
    .pill.bad {{ background: #fee2e2; color: #991b1b; }}

    .bento-2 {{
      display: grid;
      grid-template-columns: 7fr 5fr;
      gap: 14px;
      margin-bottom: 16px;
    }}
    .bento-equal {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 14px;
      margin-bottom: 16px;
    }}
    @media (max-width: 980px) {{
      .bento-2, .bento-equal {{ grid-template-columns: 1fr; }}
    }}

    .card h3 {{
      font-size: 14.5px;
      font-weight: 700;
      color: var(--navy);
      margin-bottom: 4px;
      text-wrap: balance;
    }}
    .card .sub {{
      font-size: 11.5px;
      color: var(--muted);
      margin-bottom: 12px;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 12px;
    }}
    th {{
      text-align: left;
      padding: 8px 10px;
      background: #f1f5f9;
      color: var(--navy);
      font-weight: 700;
      border-bottom: 2px solid #cbd5e1;
    }}
    td {{
      padding: 7px 10px;
      border-bottom: 1px solid #e2e8f0;
      vertical-align: top;
    }}
    tr:hover td {{ background: rgba(241, 245, 249, 0.7); }}
    .right {{ text-align: right; }}
    .comment-box {{
      background: #fffbeb;
      border: 1px solid #fcd34d;
      border-radius: 10px;
      padding: 12px 14px;
      font-size: 12.5px;
      color: #78350f;
      margin-top: 8px;
    }}
    .comment-box strong {{ color: #451a03; }}
    svg.chart {{ width: 100%; height: auto; display: block; }}
    .tooltip-note {{
      font-size: 11px;
      color: var(--muted);
      margin-top: 8px;
      font-style: italic;
    }}
  </style>
</head>
<body>

<div class="sim-banner">
  <div><span class="sim-badge">CAS FICTIF — DONNÉES SIMULÉES 2025</span> &nbsp; TunisPack Industries (Ben Arous, Tunisie fictive) | Période : 01/01/2025 – 31/12/2025 | Devise : TND</div>
  <div class="mono">Dernière actualisation : 31/12/2025 | Power Query : 4 167 lignes valides (0 % erreur résiduelle)</div>
</div>

<header class="app-header">
  <div class="brand">
    <h1>Pilotage Industriel — Tableau de Bord Power BI (Maquette Interactive)</h1>
    <p>Groupe TunisPack (Med Aziz Tabakh, Wissal Jaafer, Ikbel Matmati) · Enseignante : Ibtihel Jlassi · ESEN 2026–2027</p>
  </div>
  <div class="slicers">
    <div class="slicer-group">
      <label for="fMois">Mois (2025)</label>
      <select id="fMois">
        <option value="ALL">Tous les mois (Année)</option>
      </select>
    </div>
    <div class="slicer-group">
      <label for="fLigne">Ligne production</label>
      <select id="fLigne">
        <option value="ALL">Toutes les lignes</option>
        <option value="L1">L1 — Extrusion</option>
        <option value="L2">L2 — Inj. & Soufflage</option>
        <option value="L3">L3 — Bouchonnerie</option>
      </select>
    </div>
    <div class="slicer-group">
      <label for="fFourn">Fournisseur</label>
      <select id="fFourn">
        <option value="ALL">Tous fournisseurs</option>
      </select>
    </div>
    <button class="reset-btn" id="btnReset">Effacer les filtres</button>
  </div>
</header>

<nav class="tabs">
  <button class="tab-btn active" data-page="p1">1. Synthèse Direction</button>
  <button class="tab-btn" data-page="p2">2. Production & Qualité</button>
  <button class="tab-btn" data-page="p3">3. Maintenance & Machines</button>
  <button class="tab-btn" data-page="p4">4. Stocks & Approvisionnement</button>
  <button class="tab-btn" data-page="p5">5. Qualité Données & Décisions</button>
</nav>

<main>
  <!-- PAGE 1 : SYNTHÈSE DIRECTION -->
  <section id="p1" class="page active">
    <div class="question-bar">
      <span><strong>Question de gestion :</strong> La performance globale satisfait-elle les cibles ou masque-t-elle des dérives critiques sur certaines lignes, machines ou fournisseurs ?</span>
      <span class="mono">Niveau : Stratégique</span>
    </div>
    <div class="kpi-grid" id="p1-kpis"></div>
    <div class="bento-2">
      <div class="card">
        <h3>Évolution mensuelle : Planifié vs Fabriqué & Taux d'atteinte (%)</h3>
        <div class="sub">Unité homogène : millions de pièces | Cible atteinte : ≥ 95 % (décrochage L2 en juin–sept.)</div>
        <div id="chart-p1-prod"></div>
      </div>
      <div class="card">
        <h3>Alertes & Écarts Prioritaires (Lecture croisée)</h3>
        <div class="sub">Pourquoi la moyenne globale (95,98 %) rassure à tort sans ventilation</div>
        <table>
          <thead><tr><th>Domaine</th><th>Cible vs Réel</th><th>Statut</th></tr></thead>
          <tbody>
            <tr><td><strong>Ligne L2 (P01, P02, P03)</strong></td><td class="num">92,75 % atteinte / 3,79 % rebut</td><td><span class="pill bad">Écart</span></td></tr>
            <tr><td><strong>Machine M04 (Souffleuse S1)</strong></td><td class="num">86,81 % dispo / 523,4 h arrêt</td><td><span class="pill bad">Critique</span></td></tr>
            <tr><td><strong>OTIF Fournisseurs (F04, F07)</strong></td><td class="num">44,68 % (F04) / 53,33 % (F07)</td><td><span class="pill bad">Critique</span></td></tr>
            <tr><td><strong>Stocks A02 & A15 (31/12)</strong></td><td class="num">0 en stock (rupture)</td><td><span class="pill bad">Rupture</span></td></tr>
            <tr><td><strong>Qualité Contrôle (P03, P01)</strong></td><td class="num">3,44 % (P03) / 3,05 % (P01)</td><td><span class="pill warn">Vigilance</span></td></tr>
          </tbody>
        </table>
        <div class="comment-box">
          <strong>Constats Direction :</strong> Au niveau consolidé, l'atteinte du plan (95,98 %) et la disponibilité (96,71 %) dépassent les cibles pédagogiques. Toutefois, la désagrégation révèle que <strong>M04 concentre 50,2 % des heures d'arrêt</strong>, entraînant la dérive de <strong>L2</strong> en été, tandis que <strong>F04 et F07</strong> pénalisent l'OTIF global (79,71 %) et exposent les articles critiques <strong>A02</strong> et <strong>A15</strong>.
        </div>
      </div>
    </div>
  </section>

  <!-- PAGE 2 : PRODUCTION & QUALITÉ -->
  <section id="p2" class="page">
    <div class="question-bar">
      <span><strong>Question de gestion :</strong> Quelles lignes, quels produits et quelles causes de défauts expliquent les écarts de volume et les pertes matière ?</span>
      <span class="mono">Niveau : Tactique (Production & Qualité)</span>
    </div>
    <div class="kpi-grid" id="p2-kpis"></div>
    <div class="bento-equal">
      <div class="card">
        <h3>Performance par Ligne & Produit (Atteinte vs Rebut)</h3>
        <div class="sub">Distingue Taux de rebut (en ligne, sur fabriqué) et Non-conformité contrôle (sur échantillon)</div>
        <div id="table-p2-prod"></div>
      </div>
      <div class="card">
        <h3>Pareto des causes de non-conformité (FAIT_QUALITÉ)</h3>
        <div class="sub">Les 3 premières causes cumulent ~79 % des pièces défectueuses contrôlées</div>
        <div id="chart-p2-pareto"></div>
      </div>
    </div>
  </section>

  <!-- PAGE 3 : MAINTENANCE & MACHINES -->
  <section id="p3" class="page">
    <div class="question-bar">
      <span><strong>Question de gestion :</strong> Quelles machines concentrent les arrêts non planifiés et quel est le délai moyen de réparation (MTTR) ?</span>
      <span class="mono">Niveau : Tactique / Opérationnel (Maintenance)</span>
    </div>
    <div class="kpi-grid" id="p3-kpis"></div>
    <div class="bento-2">
      <div class="card">
        <h3>Classement des 8 machines par heures d'arrêt non planifiées</h3>
        <div class="sub">Base : HeuresPlanifiéesOuverture (3 968 h/machine/an) | Coûts en TND purement hypothétiques</div>
        <div id="table-p3-mach"></div>
      </div>
      <div class="card">
        <h3>Tendance mensuelle des arrêts correctifs (heures)</h3>
        <div class="sub">Pic estival juin–août lié aux surchauffes et fuites hydrauliques sur M04</div>
        <div id="chart-p3-trend"></div>
        <p class="tooltip-note">Note de périmètre : 2 interventions correctives encore « En cours » au 31/12/2025 sont exclues du dénominateur du MTTR et suivies séparément.</p>
      </div>
    </div>
  </section>

  <!-- PAGE 4 : STOCKS & APPROVISIONNEMENT -->
  <section id="p4" class="page">
    <div class="question-bar">
      <span><strong>Question de gestion :</strong> Quels articles sont sous seuil ou en rupture au 31/12/2025, et quels fournisseurs compromettent l'OTIF ?</span>
      <span class="mono">Niveau : Tactique (Stocks & Achats)</span>
    </div>
    <div class="kpi-grid" id="p4-kpis"></div>
    <div class="bento-equal">
      <div class="card">
        <h3>Situation des stocks par article (Clôture 31/12 vs Seuil & Rotation)</h3>
        <div class="sub">Rotation globale en valeur (2,56 tours/an) pour éviter d'additionner kg, litres, pièces et rouleaux</div>
        <div id="table-p4-stock" style="max-height:380px;overflow:auto;"></div>
      </div>
      <div class="card">
        <h3>Performance fournisseurs : Ponctualité vs OTIF (cible ≥ 90 %)</h3>
        <div class="sub">Dénominateur OTIF : 414 lignes échues non annulées (3 non échues fin déc. & 12 annulées exclues)</div>
        <div id="table-p4-fourn"></div>
      </div>
    </div>
  </section>

  <!-- PAGE 5 : QUALITÉ DES DONNÉES & DÉCISIONS -->
  <section id="p5" class="page">
    <div class="question-bar">
      <span><strong>Question de gestion :</strong> Les données sources sont-elles fiables après Power Query et quelles actions prioriser pour TunisPack Industries ?</span>
      <span class="mono">Niveau : Gouvernance & Aide à la décision</span>
    </div>
    <div class="bento-2">
      <div class="card">
        <h3>KPI 10 — Audit Qualité des Données (Avant vs Après Power Query)</h3>
        <div class="sub">4 195 lignes brutes évaluées → 28 erreurs bloquantes mises en quarantaine + 20 normalisations mineures</div>
        <div id="table-p5-dq"></div>
      </div>
      <div class="card">
        <h3>Limites, Hypothèses & Gouvernance</h3>
        <div class="sub">Transparence méthodologique (Cahier des charges ESEN & Loi tunisienne 2004-63)</div>
        <ul style="font-size:12.5px;padding-left:18px;display:grid;gap:6px;">
          <li><strong>Caractère simulé :</strong> 100 % des enregistrements (graine 20250101), prix, coûts maintenance et cibles KPI sont des hypothèses pédagogiques.</li>
          <li><strong>Corrélation ≠ Causalité :</strong> Les arrêts M04 et retards F04/F07 coïncident avec la baisse estivale de L2 ; une validation terrain est requise avant investissement réel.</li>
          <li><strong>Protection des données :</strong> Les indicateurs restent agrégés par ligne, machine ou poste (sans notation individuelle nominative, conformément à la loi n° 2004-63 / INPDP).</li>
        </ul>
      </div>
    </div>
    <div class="card">
      <h3>Matrice de Recommandations Priorisées (Liées aux constats 2025)</h3>
      <div class="sub">Classées selon la matrice Valeur / Effort (Quick Wins en P1 puis Projets structurants)</div>
      <table>
        <thead>
          <tr><th>Priorité</th><th>Constat mesuré (2025)</th><th>Action recommandée</th><th>Responsable</th><th>Échéance</th><th>KPI & Cible suivi</th><th>Hypothèse Coût / ROI</th></tr>
        </thead>
        <tbody>
          <tr>
            <td><span class="pill bad">P1 — Quick Win</span></td>
            <td class="num">28 erreurs bloquantes & 20 mineures (shadow Excel)</td>
            <td>Déployer listes contrôlées, champs obligatoires et gabarits Excel verrouillés + Power Query</td>
            <td>Analyste BI & Resp. Services</td>
            <td>1 mois</td>
            <td>KPI 10 = 0 % erreurs bloquantes</td>
            <td>Effort faible (3 500 TND formation interne)</td>
          </tr>
          <tr>
            <td><span class="pill bad">P1 — Urgent</span></td>
            <td class="num">A02 & A15 en rupture (0 stock) ; F04 OTIF 44,7 % ; F07 53,3 %</td>
            <td>Rehausser stock sécurité A02/A15, rééquilibrer volumes vers F01/F03/F06 et revue hebdo retards</td>
            <td>Resp. Achats & Magasinier</td>
            <td>1–2 mois</td>
            <td>Ruptures = 0 % ; OTIF ≥ 90 %</td>
            <td>BFR +22 000 TND ; évite arrêts ligne</td>
          </tr>
          <tr>
            <td><span class="pill warn">P2 — Structurant</span></td>
            <td class="num">M04 : 523,4 h arrêt (50,2 % du total), MTTR 6,21 h, coût 105,8 kTND</td>
            <td>Plan de maintenance préventive mensuelle M04 (circuit hydraulique/refroidissement) + kit joints A15</td>
            <td>Resp. Maintenance</td>
            <td>3 mois</td>
            <td>Dispo M04 ≥ 92 % ; MTTR ≤ 4,0 h</td>
            <td>Invest. ~28 000 TND ; gain estimé ~45 000 TND/an (ROI ~160 % à 2 ans, hypothèse)</td>
          </tr>
          <tr>
            <td><span class="pill warn">P2 — Qualité</span></td>
            <td class="num">L2 rebut 3,79 % ; 79 % défauts = bavure, épaisseur, déformation</td>
            <td>Standardiser paramètres température/pression moules sur P01/P03 et contrôle 1ère pièce renforcé</td>
            <td>Resp. Qualité & Chef L2</td>
            <td>2–4 mois</td>
            <td>Rebut L2 ≤ 2,8 % ; NC ≤ 2,2 %</td>
            <td>Économie rebuts ~140 000 pièces/an</td>
          </tr>
        </tbody>
      </table>
    </div>
  </section>
</main>

<script>
const DB = {json.dumps(payload, ensure_ascii=False)};

const MOIS_NOMS = {{
  "2025-01":"Janvier","2025-02":"Février","2025-03":"Mars","2025-04":"Avril",
  "2025-05":"Mai","2025-06":"Juin","2025-07":"Juillet","2025-08":"Août",
  "2025-09":"Septembre","2025-10":"Octobre","2025-11":"Novembre","2025-12":"Décembre"
}};

// Remplir segments
const selMois = document.getElementById("fMois");
Object.entries(MOIS_NOMS).forEach(([k, v]) => {{
  const o = document.createElement("option");
  o.value = k; o.textContent = v + " 2025";
  selMois.appendChild(o);
}});
const selFourn = document.getElementById("fFourn");
Object.entries(DB.dim_fourn).forEach(([k, v]) => {{
  const o = document.createElement("option");
  o.value = k; o.textContent = k + " — " + v.NomFournisseurFictif;
  selFourn.appendChild(o);
}});

// Navigation onglets
document.querySelectorAll(".tab-btn").forEach(btn => {{
  btn.addEventListener("click", () => {{
    document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
    document.querySelectorAll(".page").forEach(p => p.classList.remove("active"));
    btn.classList.add("active");
    document.getElementById(btn.dataset.page).classList.add("active");
  }});
}});

// Effet Spotlight sur cartes
document.addEventListener("mousemove", e => {{
  document.querySelectorAll(".card").forEach(card => {{
    const rect = card.getBoundingClientRect();
    card.style.setProperty("--mouse-x", (e.clientX - rect.left) + "px");
    card.style.setProperty("--mouse-y", (e.clientY - rect.top) + "px");
  }});
}});

function fmtInt(n) {{ return Math.round(n).toLocaleString("fr-FR"); }}
function fmtDec(n, d=2) {{ return n == null ? "N.D." : n.toLocaleString("fr-FR", {{minimumFractionDigits: d, maximumFractionDigits: d}}); }}
function pill(ok, labelOk, labelBad) {{
  return `<span class="pill ${{ok ? 'ok' : 'bad'}}">${{ok ? labelOk : labelBad}}</span>`;
}}

function kpiCard(title, value, sub, ok, targetTxt) {{
  return `<div class="card">
    <div class="kpi-label">${{title}}</div>
    <div class="kpi-value num">${{value}}</div>
    <div class="kpi-meta"><span>${{sub}}</span>${{pill(ok, "Cible " + targetTxt, "Écart " + targetTxt)}}</div>
  </div>`;
}}

function renderAll() {{
  const fM = document.getElementById("fMois").value;
  const fL = document.getElementById("fLigne").value;
  const fF = document.getElementById("fFourn").value;

  // Filtrage Production
  const prodF = DB.prod_agg.filter(r => (fM === "ALL" || r.m === fM) && (fL === "ALL" || r.l === fL));
  const sumPlan = prodF.reduce((s, r) => s + r.plan, 0);
  const sumFab = prodF.reduce((s, r) => s + r.fab, 0);
  const sumReb = prodF.reduce((s, r) => s + r.reb, 0);
  const pctAtt = sumPlan > 0 ? sumFab / sumPlan * 100 : null;
  const pctReb = sumFab > 0 ? sumReb / sumFab * 100 : null;

  // Filtrage Qualité
  const qualF = DB.qual_agg.filter(r => (fM === "ALL" || r.m === fM) && (fL === "ALL" || r.l === fL));
  const sumCtrl = qualF.reduce((s, r) => s + r.ctrl, 0);
  const sumDef = qualF.reduce((s, r) => s + r.def, 0);
  const pctNC = sumCtrl > 0 ? sumDef / sumCtrl * 100 : null;

  // Filtrage Maintenance & Ouverture
  const maintF = DB.maint_agg.filter(r => (fM === "ALL" || r.m === fM) && (fL === "ALL" || r.l === fL));
  const ouvF = DB.ouv_agg.filter(r => (fM === "ALL" || r.m === fM) && (fL === "ALL" || r.l === fL));
  const sumOuv = ouvF.reduce((s, r) => s + r.h, 0);
  const corrF = maintF.filter(r => r.t === "Corrective");
  const sumArr = corrF.reduce((s, r) => s + r.arr, 0);
  const pctDispo = sumOuv > 0 ? (sumOuv - sumArr) / sumOuv * 100 : null;
  const closedCorr = corrF.filter(r => r.st === "Clôturée" && r.rep > 0);
  const mttr = closedCorr.length > 0 ? closedCorr.reduce((s, r) => s + r.rep, 0) / closedCorr.length : null;
  const coutMaint = maintF.reduce((s, r) => s + r.cout, 0);

  // Filtrage Fournisseurs
  const cmdF = DB.cmd_agg.filter(r => (fM === "ALL" || r.m === fM) && (fF === "ALL" || r.fid === fF));
  const echues = cmdF.filter(r => r.st !== "Annulée" && r.echue);
  const recues = echues.filter(r => r.st === "Reçue" || r.st === "Partielle");
  const otifN = echues.filter(r => r.otif).length;
  const pctPonc = recues.length > 0 ? otifN / recues.length * 100 : null;
  const pctOTIF = echues.length > 0 ? otifN / echues.length * 100 : null;

  const sousSeuilPct = DB.resume.kpi.KPI06_Couverture_sous_seuil_pct.valeur;
  const rotVal = DB.resume.kpi.KPI07_Rotation_stock_valeur.valeur;

  // PAGE 1 KPIs
  document.getElementById("p1-kpis").innerHTML =
    kpiCard("KPI 1 · Atteinte du plan", fmtDec(pctAtt) + " %", `${{fmtInt(sumFab)}} / ${{fmtInt(sumPlan)}} pcs`, pctAtt >= 95, "≥ 95 %") +
    kpiCard("KPI 2 · Taux de rebut", fmtDec(pctReb) + " %", `${{fmtInt(sumReb)}} pièces rebutées`, pctReb <= 3, "≤ 3 %") +
    kpiCard("KPI 4 · Dispo. machines", fmtDec(pctDispo) + " %", `${{fmtDec(sumArr,1)}} h arrêt / ${{fmtInt(sumOuv)}} h`, pctDispo >= 90, "≥ 90 %") +
    kpiCard("KPI 6 · Stocks sous seuil", fmtDec(sousSeuilPct) + " %", "2 / 15 articles (2 ruptures)", false, "≤ 10 %") +
    kpiCard("KPI 9 · Service OTIF", fmtDec(pctOTIF) + " %", `${{otifN}} / ${{echues.length}} lignes échues`, pctOTIF >= 90, "≥ 90 %");

  // SVG Chart Page 1 (12 mois, respecte filtre Ligne)
  const mKeys = Object.keys(MOIS_NOMS);
  const mStats = mKeys.map(mk => {{
    const rows = DB.prod_agg.filter(r => r.m === mk && (fL === "ALL" || r.l === fL));
    const p = rows.reduce((s, r) => s + r.plan, 0);
    const f = rows.reduce((s, r) => s + r.fab, 0);
    const rb = rows.reduce((s, r) => s + r.reb, 0);
    return {{ mk, lbl: MOIS_NOMS[mk].slice(0,3), p, f, att: p>0?f/p*100:0, reb: f>0?rb/f*100:0 }};
  }});
  const maxV = Math.max(...mStats.map(x => Math.max(x.p, x.f)), 1);
  let svg1 = `<svg class="chart" viewBox="0 0 680 250">`;
  mStats.forEach((d, i) => {{
    const x0 = 42 + i * 52;
    const hp = (d.p / maxV) * 165;
    const hf = (d.f / maxV) * 165;
    const active = (fM === "ALL" || fM === d.mk) ? 1 : 0.3;
    svg1 += `<g opacity="${{active}}">
      <rect x="${{x0}}" y="${{195-hp}}" width="16" height="${{hp}}" rx="3" fill="#94a3b8"><title>${{d.lbl}} Planifié: ${{fmtInt(d.p)}}</title></rect>
      <rect x="${{x0+18}}" y="${{195-hf}}" width="16" height="${{hf}}" rx="3" fill="${{d.att < 95 ? '#dc2626' : '#1e3a5f'}}"><title>${{d.lbl}} Fabriqué: ${{fmtInt(d.f)}} (${{fmtDec(d.att)}}%)</title></rect>
      <text x="${{x0+17}}" y="212" text-anchor="middle" font-size="10" fill="#475569">${{d.lbl}}</text>
      <text x="${{x0+17}}" y="226" text-anchor="middle" font-size="9.5" font-weight="700" fill="${{d.att < 95 ? '#dc2626' : '#0d9488'}}">${{d.att.toFixed(1)}}%</text>
    </g>`;
  }});
  svg1 += `<text x="12" y="242" font-size="10" fill="#64748b">Gris = Planifié | Bleu/Rouge = Fabriqué (% atteinte en bas ; rouge si &lt; 95 %)</text></svg>`;
  document.getElementById("chart-p1-prod").innerHTML = svg1;

  // PAGE 2 : Production & Qualité
  document.getElementById("p2-kpis").innerHTML =
    kpiCard("KPI 1 · Atteinte plan", fmtDec(pctAtt) + " %", `${{fmtInt(sumFab - sumPlan)}} pcs écart`, pctAtt >= 95, "≥ 95 %") +
    kpiCard("KPI 2 · Taux de rebut", fmtDec(pctReb) + " %", "Sous-ensemble fabriqué", pctReb <= 3, "≤ 3 %") +
    kpiCard("KPI 3 · Non-conformité contrôle", fmtDec(pctNC) + " %", `${{fmtInt(sumDef)}} / ${{fmtInt(sumCtrl)}} contrôlées`, pctNC <= 2.5, "≤ 2,5 %");

  const prodRowsHtml = Object.entries(DB.dim_prod).map(([pid, pinfo]) => {{
    const pr = prodF.filter(r => r.p === pid);
    const qr = qualF.filter(r => r.p === pid);
    const pl = pr.reduce((s,r)=>s+r.plan,0), fb = pr.reduce((s,r)=>s+r.fab,0), rb = pr.reduce((s,r)=>s+r.reb,0);
    const ct = qr.reduce((s,r)=>s+r.ctrl,0), df = qr.reduce((s,r)=>s+r.def,0);
    if (pl === 0) return "";
    const att = fb/pl*100, rbp = rb/fb*100, ncp = ct>0?df/ct*100:null;
    return `<tr>
      <td><strong>${{pid}}</strong> (${{pinfo.LignePrincipale}}) — ${{pinfo.LibelléProduit}}</td>
      <td class="num right">${{fmtInt(fb)}}</td>
      <td class="num right">${{pill(att>=95, fmtDec(att)+"%", fmtDec(att)+"%")}}</td>
      <td class="num right">${{pill(rbp<=3, fmtDec(rbp)+"%", fmtDec(rbp)+"%")}}</td>
      <td class="num right">${{ncp==null?"N.D.":fmtDec(ncp)+"%"}}</td>
    </tr>`;
  }}).join("");
  document.getElementById("table-p2-prod").innerHTML = `<table><thead><tr><th>Produit (Ligne)</th><th class="right">Fabriqué</th><th class="right">Atteinte</th><th class="right">Rebut</th><th class="right">NC Contrôle</th></tr></thead><tbody>${{prodRowsHtml}}</tbody></table>`;

  // Pareto Qualité
  const causeTotals = {{}};
  qualF.forEach(r => {{ if (r.def > 0) causeTotals[r.c] = (causeTotals[r.c] || 0) + r.def; }});
  const cSorted = Object.entries(causeTotals).sort((a,b) => b[1]-a[1]);
  const maxC = cSorted.length ? cSorted[0][1] : 1;
  const sumC = cSorted.reduce((s,x)=>s+x[1],0) || 1;
  let cumC = 0;
  let paretoHtml = cSorted.map(([c, v]) => {{
    cumC += v;
    const w = Math.round(v / maxC * 100);
    return `<div style="margin-bottom:10px;">
      <div style="display:flex;justify-content:space-between;font-size:12px;margin-bottom:3px;">
        <span><strong>${{c}}</strong></span>
        <span class="num">${{fmtInt(v)}} pcs (${{fmtDec(v/sumC*100,1)}} % · Cumul ${{fmtDec(cumC/sumC*100,1)}} %)</span>
      </div>
      <div style="background:#e2e8f0;height:10px;border-radius:999px;overflow:hidden;">
        <div style="width:${{w}}%;height:100%;background:linear-gradient(90deg,#1e3a5f,#2563eb);border-radius:999px;"></div>
      </div>
    </div>`;
  }}).join("");
  document.getElementById("chart-p2-pareto").innerHTML = paretoHtml || "<p>Aucun défaut sur la sélection.</p>";

  // PAGE 3 : Maintenance
  const openN = corrF.filter(r => r.st === "En cours").length;
  document.getElementById("p3-kpis").innerHTML =
    kpiCard("KPI 4 · Disponibilité", fmtDec(pctDispo) + " %", `${{fmtDec(sumArr,1)}} h arrêts correctifs`, pctDispo >= 90, "≥ 90 %") +
    kpiCard("KPI 5 · MTTR (Clôturées)", fmtDec(mttr) + " h", `${{closedCorr.length}} clôturées (${{openN}} en cours)`, mttr <= 4, "≤ 4,0 h") +
    kpiCard("Incidents correctifs", fmtInt(corrF.length), "Hors révisions préventives", corrF.length <= 200, "suivi") +
    kpiCard("Coût maintenance simulé", fmtInt(coutMaint) + " TND", "Hypothèse pédagogique", true, "indicatif");

  const machRows = Object.entries(DB.dim_mach).map(([mid, minfo]) => {{
    if (fL !== "ALL" && minfo.LigneID !== fL) return "";
    const mm = corrF.filter(r => r.mid === mid);
    const om = ouvF.filter(r => r.mid === mid).reduce((s,r)=>s+r.h,0);
    const ha = mm.reduce((s,r)=>s+r.arr,0);
    const mc = mm.filter(r => r.st === "Clôturée" && r.rep > 0);
    const mt = mc.length ? mc.reduce((s,r)=>s+r.rep,0)/mc.length : null;
    const dp = om > 0 ? (om - ha)/om*100 : null;
    const ct = maintF.filter(r => r.mid === mid).reduce((s,r)=>s+r.cout,0);
    return `<tr>
      <td><strong>${{mid}}</strong> — ${{minfo.LibelléMachine}} (${{minfo.LigneID}})</td>
      <td class="num right">${{mm.length}}</td>
      <td class="num right">${{fmtDec(ha,1)}} h</td>
      <td class="num right">${{pill(dp>=90, fmtDec(dp)+"%", fmtDec(dp)+"%")}}</td>
      <td class="num right">${{mt==null?"N.D.":fmtDec(mt)+" h"}}</td>
      <td class="num right">${{fmtInt(ct)}} TND</td>
    </tr>`;
  }}).join("");
  document.getElementById("table-p3-mach").innerHTML = `<table><thead><tr><th>Machine</th><th class="right">Pannes</th><th class="right">Arrêt</th><th class="right">Dispo.</th><th class="right">MTTR</th><th class="right">Coût (fictif)</th></tr></thead><tbody>${{machRows}}</tbody></table>`;

  const mMaint = mKeys.map(mk => {{
    const rows = DB.maint_agg.filter(r => r.m === mk && r.t === "Corrective" && (fL === "ALL" || r.l === fL));
    return {{ mk, lbl: MOIS_NOMS[mk].slice(0,3), arr: rows.reduce((s,r)=>s+r.arr,0) }};
  }});
  const maxArr = Math.max(...mMaint.map(x=>x.arr), 1);
  let svg3 = `<svg class="chart" viewBox="0 0 480 210">`;
  mMaint.forEach((d, i) => {{
    const x0 = 20 + i * 38;
    const h = (d.arr / maxArr) * 145;
    svg3 += `<rect x="${{x0}}" y="${{170-h}}" width="24" height="${{h}}" rx="3" fill="${{d.arr > 100 ? '#dc2626' : '#2563eb'}}"><title>${{d.lbl}}: ${{fmtDec(d.arr,1)}} h</title></rect>
      <text x="${{x0+12}}" y="185" text-anchor="middle" font-size="9.5" fill="#475569">${{d.lbl}}</text>
      <text x="${{x0+12}}" y="${{165-h}}" text-anchor="middle" font-size="8.5" font-weight="700" fill="#1e293b">${{Math.round(d.arr)}}</text>`;
  }});
  svg3 += `</svg>`;
  document.getElementById("chart-p3-trend").innerHTML = svg3;

  // PAGE 4 : Stocks & Fournisseurs
  document.getElementById("p4-kpis").innerHTML =
    kpiCard("KPI 6 · Sous seuil (31/12)", fmtDec(sousSeuilPct) + " %", "2 / 15 articles (A02, A15)", false, "≤ 10 %") +
    kpiCard("Ruptures de stock", fmtInt(DB.resume.kpi.KPI06_Couverture_sous_seuil_pct.nb_rupture) + " articles", "Stock ≤ 0 (A02, A15)", false, "0 rupture") +
    kpiCard("KPI 7 · Rotation stock", fmtDec(rotVal) + " /an", "Valorisée en TND (homogène)", true, "4–10 /an") +
    kpiCard("KPI 8 · Reçues à temps", fmtDec(pctPonc) + " %", `${{otifN}} / ${{recues.length}} réceptionnées`, pctPonc >= 95, "≥ 95 %") +
    kpiCard("KPI 9 · OTIF Fournisseurs", fmtDec(pctOTIF) + " %", `${{otifN}} / ${{echues.length}} lignes échues`, pctOTIF >= 90, "≥ 90 %");

  const stRows = Object.entries(DB.resume.stock_par_article).map(([aid, a]) => {{
    const badge = a.EnRupture ? '<span class="pill bad">Rupture</span>' : (a.SousSeuil ? '<span class="pill warn">Sous seuil</span>' : '<span class="pill ok">OK</span>');
    return `<tr>
      <td><strong>${{aid}}</strong> — ${{a.LibelléArticle}}</td>
      <td>${{a.UnitéStock}}</td>
      <td class="num right">${{fmtInt(a.StockCloture)}}</td>
      <td class="num right">${{fmtInt(a.SeuilRéappro)}}</td>
      <td class="num right">${{fmtDec(a.RotationAnnuelle)}}</td>
      <td>${{badge}}</td>
    </tr>`;
  }}).join("");
  document.getElementById("table-p4-stock").innerHTML = `<table><thead><tr><th>Article</th><th>Unité</th><th class="right">Clôture</th><th class="right">Seuil</th><th class="right">Rot./an</th><th>État</th></tr></thead><tbody>${{stRows}}</tbody></table>`;

  const fRows = Object.entries(DB.dim_fourn).map(([fid, finfo]) => {{
    if (fF !== "ALL" && fid !== fF) return "";
    const fc = DB.cmd_agg.filter(r => r.fid === fid && (fM === "ALL" || r.m === fM) && r.st !== "Annulée" && r.echue);
    const fr = fc.filter(r => r.st === "Reçue" || r.st === "Partielle");
    const fo = fc.filter(r => r.otif).length;
    const otif = fc.length ? fo/fc.length*100 : null;
    const ponc = fr.length ? fo/fr.length*100 : null;
    return `<tr>
      <td><strong>${{fid}}</strong> — ${{finfo.NomFournisseurFictif}}</td>
      <td class="num right">${{fc.length}}</td>
      <td class="num right">${{ponc==null?"N.D.":fmtDec(ponc)+"%"}}</td>
      <td class="num right">${{otif==null?"N.D.":pill(otif>=90, fmtDec(otif)+"%", fmtDec(otif)+"%")}}</td>
    </tr>`;
  }}).join("");
  document.getElementById("table-p4-fourn").innerHTML = `<table><thead><tr><th>Fournisseur</th><th class="right">Échues</th><th class="right">Ponctualité</th><th class="right">OTIF</th></tr></thead><tbody>${{fRows}}</tbody></table>`;

  // PAGE 5 : Qualité des données
  const dqRows = DB.resume.qualite_donnees_synthese.map(x => `<tr>
    <td><strong>${{x.Table}}</strong></td>
    <td class="num right">${{fmtInt(x.LignesBrutes)}}</td>
    <td class="num right">${{x.LignesBloquantes}}</td>
    <td class="num right">${{x.LignesAnomaliesMineures}}</td>
    <td class="num right">${{fmtInt(x.LignesNettoyees)}}</td>
    <td class="num right"><span class="pill warn">${{fmtDec(x.TauxErreurBloquantePct)}} %</span></td>
    <td class="num right"><span class="pill ok">0,00 %</span></td>
  </tr>`).join("");
  const k10 = DB.resume.kpi.KPI10_Taux_erreurs_donnees_avant_pct;
  document.getElementById("table-p5-dq").innerHTML = `<table>
    <thead><tr><th>Table source</th><th class="right">Brutes</th><th class="right">Bloquantes</th><th class="right">Mineures</th><th class="right">Nettoyées</th><th class="right">KPI 10 Avant</th><th class="right">Après PQ</th></tr></thead>
    <tbody>${{dqRows}}
      <tr style="font-weight:700;background:#f8fafc;">
        <td>TOTAL FAITS</td><td class="num right">${{fmtInt(k10.brutes)}}</td><td class="num right">${{k10.bloquantes}}</td><td class="num right">${{k10.mineures}}</td>
        <td class="num right">${{fmtInt(k10.nettoyees)}}</td><td class="num right">${{fmtDec(k10.valeur)}} %</td><td class="num right"><span class="pill ok">0,00 %</span></td>
      </tr>
    </tbody>
  </table>`;
}}

["fMois", "fLigne", "fFourn"].forEach(id => document.getElementById(id).addEventListener("change", renderAll));
document.getElementById("btnReset").addEventListener("click", () => {{
  document.getElementById("fMois").value = "ALL";
  document.getElementById("fLigne").value = "ALL";
  document.getElementById("fFourn").value = "ALL";
  renderAll();
}});

renderAll();
</script>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/lenis@1.1.18/dist/lenis.min.js"></script>
<script>
if (window.Lenis) {{
  const lenis = new Lenis({{ duration: 1.0, smoothWheel: true }});
  function raf(time) {{ lenis.raf(time); requestAnimationFrame(raf); }}
  requestAnimationFrame(raf);
}}
if (window.gsap) {{
  gsap.from(".card", {{ y: 14, opacity: 0, duration: 0.45, stagger: 0.04, ease: "power2.out", clearProps: "all" }});
}}
</script>
</body>
</html>
"""

with open(OUT_HTML, "w", encoding="utf-8") as f:
    f.write(html_content)
print(f"Maquette HTML interactive écrite -> {OUT_HTML}")
