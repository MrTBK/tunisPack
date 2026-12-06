# TunisPack Industries : Pilotage Décisionnel (BI)

Projet académique réalisé à l'ESEN Manouba (2026-2027) dans le cadre du module *Information and Digital Systems Management* par Med Aziz Tabakh, Wissal Jaafer et Ikbel Matmati, sous l'encadrement de Mme Ibtihel Jlassi.

L'étude porte sur l'audit des systèmes d'information de TunisPack Industries (entreprise fictive de plasturgie, exercice simulé 2025 sous graine `20250101`) et la mise en place d'une chaîne décisionnelle complète : extraction CSV UTF-8, nettoyage Power Query M, modèle dimensionnel en étoile à six tables de faits, douze mesures DAX et prototype HTML interactif à cinq pages.

## Architecture et modèle de données

La chaîne sépare quatre couches : sources CSV brutes (`4 195` lignes), préparation et quarantaine Power Query M (`4 167` lignes conformes, `28` erreurs bloquantes isolées), modèle sémantique en étoile/flocon unidirectionnel (`1:*`) et restitution en cinq pages.

![Modèle dimensionnel en étoile et flocon](01_Rapport/figures/fig06_modele_etoile.png)

## Structure du dépôt

```text
tunisPack/
├── 01_Rapport/          # Rapport LaTeX (main.tex, chapters/, figures/) et report.pdf (18 pages)
├── 02_Presentation/     # Soutenance 16 diapositives (presentation.html, presentation.pptx, assets/)
├── 03_Dashboard/        # Prototype interactif (Tableau_de_Bord_TunisPack.html), scripts M, mesures DAX et captures
├── 04_Donnees/          # CSV sources (Dimensions + Faits), CSV nettoyés, classeurs XLSX et JSON réconcilié
└── 05_Documentation/    # Guides PDF (Installation, Architecture), checklist XLSX et rapports de synthèse
```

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
| Qualité données | Erreurs bloquantes avant ETL | 0,67 % (`4 195` brutes -> `4 167` valides) | 0,0 % |

## Utilisation

Ouvrez [02_Presentation/presentation.html](02_Presentation/presentation.html) dans un navigateur pour la soutenance (raccourcis : flèches, `N` pour les notes, `G` pour l'index des 16 diapositives, `F` pour le plein écran), ou [02_Presentation/presentation.pptx](02_Presentation/presentation.pptx) sous PowerPoint/LibreOffice.

Ouvrez [03_Dashboard/Tableau_de_Bord_TunisPack.html](03_Dashboard/Tableau_de_Bord_TunisPack.html) dans un navigateur pour explorer le prototype interactif à cinq pages avec filtres croisés par mois, ligne, produit, machine et fournisseur.

Consultez [01_Rapport/report.pdf](01_Rapport/report.pdf) ou compilez [01_Rapport/main.tex](01_Rapport/main.tex) sous Overleaf ou TeX Live (`pdflatex`, `bibtex`, `makeglossaries`).

Pour assembler le classeur Power BI Desktop sous Windows, suivez [05_Documentation/Guide_Installation.pdf](05_Documentation/Guide_Installation.pdf) avec [03_Dashboard/Power_Query_Scripts.txt](03_Dashboard/Power_Query_Scripts.txt) et [03_Dashboard/DAX_Measures.txt](03_Dashboard/DAX_Measures.txt) pointant vers [04_Donnees/CSV_Sources](04_Donnees/CSV_Sources).

## Limites et périmètre

Toutes les données (exercice 2025, graine `20250101`, valeurs en TND) sont synthétiques et générées à des fins pédagogiques sans aucune donnée nominative (conformité à la loi tunisienne n° 2004-63). La table des commandes suit une date de réception unique par ligne, la corrélation estivale entre les pannes de `M04` et les rebuts de `L2` reste à confirmer sur machine, et le fichier binaire `.pbix` final doit être assemblé sous Windows Power BI Desktop.
