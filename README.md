# Stocker

Application de gestion de stock pour restaurants (exemple : pizzeria) construite avec Flask et SQLite.

## Fonctionnalités

- Authentification avec compte administrateur (`superadmin` / `admin0000`) et comptes restaurants.
- Tableau de bord interactif (dépenses, revenus, alertes, tendances de stock).
- Gestion des entrées et sorties avec listes de produits fréquents.
- Administration des restaurants et des produits modèles.
- Notifications d'alerte de seuil et visualisations (Chart.js).
- Interface bilingue (Français/Anglais) et thème clair/sombre.
- Design responsive mobile-first inspiré Material Design.

## Prérequis

- Python 3.11+
- pip

## Installation

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Lancement

```bash
python app.py
```

Le serveur démarre sur `http://localhost:5000`. La base SQLite (`stocker.db`) est initialisée automatiquement avec des données de démonstration.

## Identifiants de test

- **Admin** : `superadmin` / `admin0000`
- **Restaurant** : `pizzeriabella` / `pizzalove`

## Structure

```
.
├── app.py
├── requirements.txt
├── templates/
│   ├── base.html
│   ├── dashboard.html
│   ├── inventory_list.html
│   ├── login.html
│   ├── manage_products.html
│   └── manage_restaurants.html
└── static/
    ├── css/style.css
    └── js/app.js
```

## Tests

Pour vérifier la compilation du projet :

```bash
python -m compileall .
```
