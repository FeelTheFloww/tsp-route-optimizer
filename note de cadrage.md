# Note de Cadrage

## Quel est l’objectif principal du projet ?

- Dev app web de recherche du meilleur chemin pour des destinations avec des étapes données
    - → en km

## Utilisateurs finaux ?

- Touristes ayant besoin d’être guidés avec un niveau en informatique varié.

## Bénéfices attendus ?

- Meilleur chemin pour un ensemble de positions données
- Interface adaptée à plusieurs besoins
- Rapidité d’exécution de la recherche

## Risques

- Obsolescence de la carte utilisée (hors cadre)
- Surcharge du site pour des grands ensembles de destination

## Périmètre

### Inclus

- Fonctionne sur différents navigateurs : Chromium et Firefox
- Sélection des villes selon critères (taille, altitude, distance, ensoleillement etc…)
- Trouver un chemin et l'afficher
- Mesurabilité des recherches (ex: Temps de recherche, Temps CPU)

### Exclus

- Mise en ligne

## Critères de succès

- Délais 27/11
    - [ ]  App
    - [ ]  Présentation
- Qualité
    - [ ]  Frontend validée par le PO
    - [ ]  Backend implémentation  : Exécution en moins de 10(?) sec
        - [ ]  Brut
        - [ ]  2-opt
        - [ ]  Branch & Bound
        - [ ]  Algorithmme génétique
    - [ ]  Mesurer l’impact des recherches
- Budget
    
    0€
    

## Parties prenantes

- PO
    - Avoir un site qui fonctionne donnant un plus court chemin reliant plusieurs villes choisies avec des outils de filtrage
- Expert Technique
    - Avoir une architecture informatique optimisée et adaptée.
- Coach SM
    - Avoir un suivi propre et clair du projet
- Touristes
    - gestion de plusieurs type de demande

## Contraintes

### Technique

- Front full Javascript
- LeafletJS
- Back en python
    - proposé : OpenAPI
- Tenir un journal d'action

### Contraintes légales

- non

### Contraintes budget

- 0€

## Mesure de réussite

- Une application web qui donne une réponse cohérente avec la réalité (Ordre des villes à passer)
- User stories de Priorité 1-4 terminées
- Une note d’expérience utilisateur avec des testeurs pris de manière aléatoire de ⅘
- Un temps de réponse satisfaisant (<10 sec) 


## Étapes clés

semaine 1

- Algorithmes
- Squelette frontend

semaine 2

- début API
- Affichage de routes

mid semaine 3

- fin API
- Filtres

fin semaine 3

- présentation & livrables
- polish
