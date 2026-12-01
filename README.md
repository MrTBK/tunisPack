# TunisPack Industries — Projet BI Industrielle

> **Cas fictif** : toutes les données (exercice 2025, `01/01/2025` au `31/12/2025`, graine `20250101`) sont entièrement synthétiques et générées à des fins pédagogiques.

Projet académique réalisé à l'ESEN Manouba (2026–2027) dans le cadre du cours *Information and Digital Systems Management*. Audit des systèmes d'information (production, qualité, maintenance, stocks, achats/fournisseurs) et mise en place d'une solution décisionnelle Power BI (modèle en étoile, Power Query M, mesures DAX, maquette interactive 5 pages).

**Équipe** : Med Aziz Tabakh, Wissal Jaafer, Ikbel Matmati  
**Encadrante** : Ibtihel Jlassi

---

## Structure du dépôt

```text
tunisPack/
├── 01_Rapport/          # Rapport final (DOCX, PDF) et générateurs Python
├── 02_Presentation/     # Support de soutenance (PPTX, PDF), script oral 15 min (DOCX) et générateurs
├── 03_Dashboard/        # Scripts Power Query M, mesures DAX, captures PNG 5 pages et maquette HTML
├── 04_Donnees/          # CSV bruts (Dimensions + Faits), CSV nettoyés, classeurs XLSX et JSON réconcilié
└── 05_Documentation/    # Guides d'installation et d'architecture (PDF), checklist XLSX et visuels
```

---

## Indicateurs clés réconciliés (Exercice 2025)

| Domaine | KPI | Valeur 2025 | Cible |
| --- | --- | --- | --- |
| Production | Taux d'atteinte du plan | 95,98 % (`27 700 444 / 28 859 400` pièces) | >= 95,0 % |
| Production | Productivité | 3 029,6 pièces/h (`9 143,24` h) | 3 500,0 pièces/h |
| Production | Taux de rebut | 2,62 % (`726 040` pièces) | <= 3,0 % |
| Qualité | Taux de non-conformité | 2,06 % (`39 249 / 1 908 238` pièces) | <= 2,5 % |
| Qualité | Taux de conformité | 97,94 % | >= 97,5 % |
| Maintenance | Disponibilité machines | 96,71 % (`1 042,89` h d'arrêt / `31 744` h) | >= 90,0 % |
| Maintenance | MTTR correctif | 3,96 h (`194` clôturées, `2` en cours) | <= 4,0 h |
| Stocks | Articles sous seuil | 13,33 % (`2 / 15`, dont `2` ruptures) | <= 10,0 % |
| Stocks | Rotation stock (valeur) | 2,56 tours/an (`984 281,85` TND clôture) | 6,0 tours/an |
| Fournisseurs | Ponctualité commandes | 79,90 % (`330 / 413`) | >= 95,0 % |
| Fournisseurs | Service OTIF | 79,71 % (`330 / 414`) | >= 90,0 % |
| Qualité données | Erreurs bloquantes avant nettoyage | 0,67 % (`4 195` brutes -> `4 167` nettoyées) | 0,0 % |

---

## Utilisation rapide

- **Aperçu immédiat du tableau de bord** : ouvrir `03_Dashboard/Tableau_de_Bord_TunisPack.html` dans un navigateur.
- **Montage Power BI Desktop (Windows)** : suivre `05_Documentation/Guide_Installation.pdf` avec les scripts de `03_Dashboard/Power_Query_Scripts.txt` et `03_Dashboard/DAX_Measures.txt` pointant vers `04_Donnees/CSV_Sources/`.
- **Régénération des livrables (Python)** : exécuter `04_Donnees/reconcilier_et_exporter.py`, `03_Dashboard/generer_dashboard_captures.py`, `03_Dashboard/generer_dashboard_html.py`, `05_Documentation/generer_visuels_light.py`, `05_Documentation/generer_documentation_finale.py`, `01_Rapport/generer_rapport_final.py`, `02_Presentation/generer_presentation_final.py`, `02_Presentation/generer_script_oral.py`.
