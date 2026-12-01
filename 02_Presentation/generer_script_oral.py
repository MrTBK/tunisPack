#!/usr/bin/env python3
"""
Génère le script oral complet en français pour une soutenance de 15 minutes
(02_Presentation/Script_Oral_15_Minutes.docx) en Thème Clair, couvrant les
15 diapositives avec répartition équitable entre les 3 membres.
CAS FICTIF — DONNÉES SIMULÉES À DES FINS PÉDAGOGIQUES — EXERCICE 2025.
"""

import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE, "01_Rapport"))
from docx_helper_light import DocxLightBuilder

OUT_DOCX = os.path.join(BASE, "02_Presentation", "Script_Oral_15_Minutes.docx")


def main():
    doc = DocxLightBuilder(
        header_text="Script Oral 15 Minutes — Soutenance TunisPack Industries | Groupe TunisPack",
        footer_text="ESEN Manouba · Information and Digital Systems Management · 2026–2027"
    )

    doc.add_heading("Script de Présentation Orale (15 minutes) — Groupe TunisPack", level=1)
    doc.add_paragraph(
        "Ce document structure l'intervention orale des trois membres du groupe (Med Aziz Tabakh, Wissal Jaafer, Ikbel Matmati) devant le jury de l'ESEN Manouba. Chaque membre dispose d'environ 5 minutes (5 diapositives chacun) pour un total exact de 15 minutes, tout en maîtrisant l'ensemble du projet pour la séance de questions."
    )
    doc.add_table(
        ["Orateur", "Diapositives", "Thèmes couverts", "Durée cible"],
        [
            ["Med Aziz Tabakh", "Diapositives 1 à 5", "Accueil, TunisPack, Problématique, Objectifs, Audit SI (4 familles)", "5 min 00 s"],
            ["Wissal Jaafer", "Diapositives 6 à 10", "Flux SI, Audit Qualité (Power Query), Modèle étoile, KPI, Synthèse Direction", "5 min 00 s"],
            ["Ikbel Matmati", "Diapositives 11 à 15", "Résultats Prod/Qual/Maint, Stocks/Fournisseurs, Dysfonctionnements, Actions, Conclusion", "5 min 00 s"],
        ],
        [2000, 1800, 4160, 1400], font_size_pt=9.0
    )

    slides_script = [
        ("Diapositive 1 — Page de garde", "Med Aziz Tabakh", "0 min 45 s",
         "Bonjour Madame, bonjour à tous. Nous sommes le groupe TunisPack, composé de Wissal Jaafer, Ikbel Matmati et moi-même, Med Aziz Tabakh. Nous présentons aujourd'hui notre projet final d'Information and Digital Systems Management portant sur le pilotage décisionnel d'une entreprise industrielle fictive, TunisPack Industries, sur l'exercice simulé 2025.",
         "Insister dès l'ouverture sur le caractère 100 % fictif de l'entreprise et des données simulées en dinars tunisiens (graine 20250101).",
         "Passons sans transition à la présentation de l'organisation étudiée."),

        ("Diapositive 2 — Présentation de TunisPack Industries", "Med Aziz Tabakh", "1 min 00 s",
         "TunisPack Industries est une PME industrielle fictive d'environ 80 salariés spécialisée dans les emballages plastiques pour l'agroalimentaire et les boissons. Comme le montre l'organigramme, le site s'appuie sur trois lignes de fabrication, huit machines, six produits finis mesurés en pièces, quinze articles en stock et dix fournisseurs fictifs, répartis sur cinq services : Production, Qualité, Maintenance, Stocks et Achats.",
         "Montrer la cohérence du dimensionnement et l'unité homogène en pièces pour les produits finis.",
         "Voyons maintenant pourquoi cette organisation rencontre des difficultés de pilotage."),

        ("Diapositive 3 — Contexte et problématique", "Med Aziz Tabakh", "1 min 00 s",
         "Dans le scénario initial, les cinq services travaillent sur des fichiers Excel et CSV isolés. Il en résulte des doubles saisies, des fichiers parallèles et une incapacité à croiser les pannes machines avec les rebuts ou les ruptures de stock. Notre problématique est donc la suivante : comment un système de pilotage décisionnel fondé sur des données cohérentes peut-il aider TunisPack à suivre ses cinq processus, repérer les écarts opérationnels et prioriser ses actions ? Six décisions concrètes en découlent, du rééquilibrage des lignes au verrouillage des saisies.",
         "Lire la problématique avec clarté et la relier aux six décisions managériales.",
         "Pour y répondre, nous avons fixé des objectifs précis et une architecture cible."),

        ("Diapositive 4 — Objectifs du projet et architecture BI cible", "Med Aziz Tabakh", "0 min 50 s",
         "Notre démarche respecte strictement le périmètre académique Power BI : extraction des CSV UTF-8, préparation et contrôle qualité sous Power Query en langage M, modélisation en étoile avec mesures DAX, et restitution sur cinq pages. Aucune infrastructure lourde n'a été ajoutée inutilement.",
         "Mettre en avant la simplicité et la reproductibilité de l'architecture à quatre couches.",
         "Avant de construire cette solution, nous avons audité les dysfonctionnements du système existant."),

        ("Diapositive 5 — Analyse du système d'information : les 4 dysfonctionnements", "Med Aziz Tabakh", "1 min 25 s",
         "En mobilisant le cadre du Chapitre 4, notre audit identifie quatre familles de dysfonctionnements : des SI contournés avec tableurs parallèles, une mauvaise intégration entre Achats et Stocks générant casses mixtes et doublons, une complexité perçue lors des clôtures avec unités incompatibles, et un défaut d'appropriation marqué par l'absence de propriétaire de données. Enfin, par respect de la loi organique tunisienne 2004-63 sur les données personnelles, tous nos indicateurs sont agrégés par ligne, machine ou poste sans suivi individuel. Je passe la parole à Wissal pour les flux et la qualité des données.",
         "Distinguer causes techniques, organisationnelles et humaines, puis citer la conformité INPDP.",
         "Je passe la parole à Wissal Jaafer pour la cartographie des flux et la préparation des données."),

        ("Diapositive 6 — Cartographie des flux d'information", "Wissal Jaafer", "1 min 00 s",
         "Merci Med Aziz. Ce schéma décrit les six flux d'information. Les cinq services produisent les fichiers bruts consolidés chaque semaine dans un dossier partagé. La couche Power Query joue le rôle de sas de contrôle avant le modèle en étoile, puis le tableau de bord alimente les décisions de la direction et revient vers le terrain via une boucle corrective.",
         "Insister sur la boucle de rétroaction décision -> action -> mesure.",
         "Voyons concrètement ce que ce sas Power Query a intercepté dans nos fichiers."),

        ("Diapositive 7 — Sources de données et audit qualité", "Wissal Jaafer", "1 min 15 s",
         "Sur 4 195 lignes de faits brutes générées avec graine fixe, notre audit qualité a détecté 48 anomalies : 9 doublons exacts supprimés, 19 erreurs métier bloquantes mises en quarantaine — comme des rebuts supérieurs à la production ou des clés orphelines — ainsi que 5 valeurs manquantes et 15 formats corrigés automatiquement. La qualité passe ainsi de 99,33 % avant nettoyage à 100 % sur les 4 167 lignes chargées dans le modèle.",
         "Rappeler la règle 1-10-100 : on ne modifie jamais silencieusement une valeur substantielle.",
         "Ces données propres alimentent maintenant notre modèle dimensionnel."),

        ("Diapositive 8 — Modèle dimensionnel en étoile", "Wissal Jaafer", "1 min 00 s",
         "Nous avons conçu un véritable schéma en étoile avec six dimensions partagées et six tables de faits séparées. Comme chaque fait possède son propre grain — un ordre de fabrication, un contrôle de lot ou un mouvement de stock —, il est exclu de les fusionner en table plate. La table DIM_DATE sert de calendrier officiel, et une table dédiée d'ouverture machine fournit les 31 744 heures planifiées nécessaires au calcul rigoureux de la disponibilité.",
         "Expliquer pourquoi la séparation des faits évite de multiplier les sommes.",
         "Sur cette base relationnelle saine, nous avons codé et vérifié notre catalogue de KPI."),

        ("Diapositive 9 — Catalogue et validation des KPI", "Wissal Jaafer", "1 min 00 s",
         "Chaque indicateur DAX utilise la fonction DIVIDE pour renvoyer vide en cas de dénominateur nul. Nous distinguons strictement le taux de rebut en ligne de la non-conformité sur échantillon inspecté, excluons du MTTR les deux interventions encore en cours fin décembre, valorisons la rotation des stocks en dinars pour ne pas additionner des kilos et des pièces, et excluons les commandes annulées ou non échues du calcul de l'OTIF.",
         "Montrer la maîtrise des dénominateurs et des exclusions.",
         "Voici la restitution concrète de ces indicateurs sur la première page du tableau de bord."),

        ("Diapositive 10 — Tableau de bord : Synthèse Direction", "Wissal Jaafer", "0 min 45 s",
         "Voici la page Synthèse Direction, conçue intégralement en thème clair. Au premier regard, les indicateurs consolidés paraissent bons : 95,98 % de réalisation, 2,06 % de défauts et 96,71 % de disponibilité. Mais comme nous l'avons vu en cours, les moyennes globales rassurent à tort. Les alertes à droite signalent immédiatement des écarts critiques locaux. Je cède la parole à Ikbel pour l'analyse détaillée des résultats.",
         "Souligner le contraste entre KPI consolidés verts et alertes locales rouges.",
         "Je passe la parole à Ikbel Matmati pour l'analyse détaillée par domaine."),

        ("Diapositive 11 — Résultats : Production, qualité et maintenance", "Ikbel Matmati", "1 min 30 s",
         "Merci Wissal. En désagrégeant les résultats, le problème principal apparaît clairement sur la ligne L2 et la machine M04. Alors que L1 et L3 dépassent 97,4 % de réalisation, L2 chute à 92,75 % avec 3,79 % de rebut et une productivité ramenée à 2 396 pièces/h contre 4 152 sur L3. Au contrôle qualité, le Pareto montre que trois causes — bavures, épaisseur et déformation thermique — expliquent 78,9 % des défauts. En parallèle, la souffleuse M04 concentre à elle seule 523,4 heures d'arrêt, soit 50,2 % des arrêts de toute l'usine, avec un MTTR de 6,21 heures.",
         "Relier visuellement les deux graphiques (creux estival de L2 et pic d'arrêts de M04 en juillet–août).",
         "Voyons maintenant ce qui se passe en aval sur les stocks et les fournisseurs."),

        ("Diapositive 12 — Résultats : Stocks et fournisseurs", "Ikbel Matmati", "1 min 15 s",
         "Sur la page Stocks et Approvisionnement, la valeur de clôture atteint 984 282 TND pour une rotation globale de 2,56 tours par an. Mais deux références critiques tombent en rupture complète fin décembre : la résine HDPE A02 et les joints haute pression A15 utilisés lors des pannes. L'explication apparaît à droite : sur 414 commandes échues, l'OTIF global n'est que de 79,71 %, tiré vers le bas par F04 à 44,7 % et F07 à 53,3 %.",
         "Montrer le contraste entre ruptures critiques (A02, A15) et surstockage (A04, A06).",
         "Croisons maintenant ces constats pour formuler notre diagnostic."),

        ("Diapositive 13 — Principaux dysfonctionnements identifiés", "Ikbel Matmati", "1 min 00 s",
         "En lecture croisée, deux vulnérabilités dominent : la dérive estivale autour de M04 et L2, et la dépendance aux fournisseurs F04 et F07 qui déclenche les ruptures A02 et A15. Par rigueur méthodologique, nous rappelons que la coïncidence entre M04 et les rebuts de L2 reste une corrélation forte à confirmer par un audit mécanique terrain avant d'investir.",
         "Rappeler explicitement que corrélation n'est pas causalité.",
         "Sur la base de ces constats mesurés, voici notre plan d'action."),

        ("Diapositive 14 — Recommandations et plan d'action priorisé", "Ikbel Matmati", "0 min 45 s",
         "Notre matrice Effort/Impact ordonne cinq actions : d'abord deux Quick Wins à 1–2 mois pour verrouiller les saisies Excel et sécuriser A02/A15 en réallouant 40 % des achats vers F01, F03 et F06 ; ensuite deux projets structurants sur le préventif mensuel de M04 et les réglages moules L2 ; enfin la gouvernance PDCA par propriétaires de données. À titre purement illustratif, ces mesures simuleraient un retour sur investissement en environ 8 mois.",
         "Préciser que le chiffrage financier (38 500 TND d'investissement) reste une hypothèse pédagogique.",
         "Pour conclure notre présentation."),

        ("Diapositive 15 — Conclusion et perspectives", "Ikbel Matmati", "0 min 30 s",
         "En conclusion, ce projet montre comment une chaîne BI rigoureuse — de Power Query au modèle en étoile — transforme des fichiers isolés en décisions ciblées sur M04, L2, F04/F07 et A02/A15. Nous restons transparents sur nos limites : données entièrement simulées et kit Power BI prêt à assembler sous Windows Desktop, faute de compilateur PBIX natif sous Linux. Je vous remercie pour votre attention ; nous sommes à votre disposition pour vos questions.",
         "Conclure avec assurance et ouvrir la discussion au jury.",
         "Fin de la présentation (15 min 00 s)."),
    ]

    for idx_s, (titre, orateur, duree, texte, emphase, transition) in enumerate(slides_script, start=1):
        doc.add_heading(f"{titre}  [{orateur} · {duree}]", level=2)
        doc.add_paragraph(texte, bold_prefix="Texte à dire : ", size_pt=9.6, space_after=55)
        doc.add_bullet("Point à souligner : ", emphase, size_pt=9.0)
        doc.add_bullet("Transition : ", transition, size_pt=9.0)
        if idx_s == 10:
            doc.add_page_break()

    doc.save(OUT_DOCX)


if __name__ == "__main__":
    main()
