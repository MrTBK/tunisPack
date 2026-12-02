# Synthèse du projet — TunisPack Industries (Cas fictif 2025)

## 1. Cadrage académique
- **Établissement :** École Supérieure d'Économie Numérique (ESEN Manouba), Université de la Manouba.
- **Module :** Information and Digital Systems Management (Année universitaire 2026–2027).
- **Équipe (Groupe TunisPack) :** Med Aziz Tabakh, Wissal Jaafer, Ikbel Matmati.
- **Encadrante :** Mme Ibtihel Jlassi.
- **Périmètre des données :** Entreprise industrielle tunisienne fictive de plasturgie (Ben Arous, ~80 salariés), exercice simulé du `01/01/2025` au `31/12/2025`, génération déterministe (graine `20250101`), valorisation en dinars tunisiens (`TND`). Aucune donnée réelle ou nominative n'est utilisée (conformité à la loi organique tunisienne n° 2004-63 / INPDP).

## 2. Problématique et architecture implémentée
Dans le scénario initial, cinq services (Production, Qualité, Maintenance, Stocks, Achats) consignent leurs journaux dans des fichiers isolés sans clé maître partagée. La solution implémentée suit une architecture décisionnelle en quatre couches :
1. **Sources UTF-8 (`04_Donnees/CSV_Sources/`) :** 5 fichiers de faits (`4 195` lignes brutes), 6 tables de dimensions (`DIM_DATE`, `DIM_PRODUIT`, `DIM_LIGNE`, `DIM_MACHINE`, `DIM_ARTICLE`, `DIM_FOURNISSEUR`), `Calendrier_Ouverture_Machines.csv` (`31 744 h`) et `Cibles_KPI.csv`.
2. **ETL Power Query M (`03_Dashboard/Power_Query_Scripts.txt`) :** 5 requêtes de staging non chargées (`stg_*`), standardisation textuelle et calendaire ISO, déduplication PK (`9` doublons), jointures internes anti-orphelins et quarantaine métier (`19` violations), portant la qualité de `99,33 %` à `100,00 %` (`4 167` lignes valides).
3. **Modèle dimensionnel & DAX (`03_Dashboard/DAX_Measures.txt`) :** 6 tables de faits à grains distincts reliées en `1:*` unidirectionnel aux 6 dimensions, avec `DIVIDE(..., BLANK())` et paires d'indicateurs équilibrées (anti-Goodhart).
4. **Restitution (`03_Dashboard/`) :** 5 pages en thème clair (`Synthèse Direction`, `Production & Qualité`, `Maintenance & Machines`, `Stocks & Approvisionnement`, `Qualité des Données & Décisions`), livrées en maquette HTML interactive et captures PNG haute définition.

## 3. Chiffres clés réconciliés (Exercice 2025)
- **Production :** `27 700 444 / 28 859 400` pièces (`95,98 %` réalisation, cible `>= 95,0 %`), productivité `3 029,6` pièces/h (`9 143,24 h`), rebut ligne `726 040` pièces (`2,62 %`). Fracture inter-lignes : `L1` (`97,54 %`, `3 063,0` pcs/h) et `L3` (`97,40 %`, `4 152,4` pcs/h) vs `L2` (`92,75 %`, `2 395,9` pcs/h, `3,79 %` rebut).
- **Qualité :** `1 908 238` pièces inspectées sur `615` lots, `39 249` défauts (`2,06 %` non-conformité, `97,94 %` conformité). Trois causes expliquent `78,9 %` des défauts : bavure de moulage (`14 690`, `37,4 %`), épaisseur irrégulière (`10 464`, `26,7 %`), déformation thermique (`5 819`, `14,8 %`). Produits hors seuil (`> 2,5 %`) : `P03` (`3,44 %`) et `P01` (`3,05 %`).
- **Maintenance :** `227` interventions (`196` correctives, `31` préventives), `1 042,89 h` d'arrêt sur `31 744 h` (`96,71 %` disponibilité), `MTTR = 3,96 h` (`194` clôturées, `2` en cours exclues), coût simulé `216 785,24 TND`. Goulot `M04` (Souffleuse S1, 2016) : `61` pannes, `523,38 h` (`50,2 %` des arrêts), disponibilité `86,81 %`, `MTTR = 6,21 h`, `105 751,11 TND`.
- **Stocks (`31/12/2025`) :** `984 281,85 TND` clôture, stock moyen `629 810,64 TND`, consommation `1 612 321,45 TND`, rotation `2,56` tours/an. `2 / 15` articles en rupture totale (`A02` Résine HDPE et `A15` Joint buse, `13,33 %` sous seuil) ; `10` articles en surstock (`A06` rPET `0,94/an`, `A04` PS choc `1,36/an`).
- **Fournisseurs :** `414` lignes échues non annulées (`12` annulées et `3` promises en janv. 2026 exclues), ponctualité `79,90 %` (`330 / 413`), OTIF `79,71 %` (`330 / 414`, cible `>= 90,0 %`), complétude `98,45 %`. Critiques : `F04` (`44,68 %`) et `F07` (`53,33 %`).

## 4. Livrables générés sous `output/`
- `output/report/` : projet LaTeX autonome adapté de `/home/tbk/Downloads/Main.tex` (`main.tex`, `AuxFiles/`, `CoverPages/`, `chapters/`, `figures/`, `references.bib`) et PDF de repli `report.pdf`.
- `output/presentation/` : support de soutenance `presentation.pptx` (16 diapositives, 16:9, thème clair blanc/bleu clair/navy), `presentation.pdf`, `build_presentation.py`, `pptx_builder.py` et `assets/`.
- `output/documentation/` : `project_summary.md` et `validation_report.md`.
