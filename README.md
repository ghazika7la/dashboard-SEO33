# Dashboard SEO (Angular + Django)

Tableau de bord web interactif pour l'analyse du trafic et l'optimisation SEO.

## Stack

- Frontend: Angular 17 (compatible 16+), SCSS, Chart.js
- Backend: Django + Django REST Framework + JWT
- IA/NLP: moteur de recommandations SEO basé sur règles + TF-IDF (scikit-learn)
- Base de données: SQLite par défaut, PostgreSQL/MySQL configurable via `.env`

## Fonctionnalités livrées

- Authentification sécurisée JWT (`/api/auth/login/`)
- Gestion des droits: endpoint de synchronisation Google réservé admin
- Collecte/centralisation SEO (mock prête pour branchement API Google)
- Visualisation interactive: trafic organique, pages les plus consultées, taux de rebond, mots-clés performants
- Filtres par période, page et source
- Module de recommandations SEO IA générées côté backend
- Administration Django (`/admin`)

## Lancement backend

```powershell
# Depuis la racine du projet
c:/python314/python.exe -m pip install -r requirements.txt
c:/python314/python.exe manage.py migrate
c:/python314/python.exe manage.py seed_demo_data
c:/python314/python.exe manage.py runserver
```

Compte admin de démonstration:

- username: `admin`
- password: `admin123`

## Lancement frontend

```powershell
Set-Location frontend
npm install
npm start
```

Frontend: `http://localhost:4200`
Backend API: `http://localhost:8000/api`

## Endpoints principaux

- `POST /api/auth/login/`
- `GET /api/dashboard/overview/`
- `GET /api/dashboard/traffic/`
- `GET /api/dashboard/keywords/`
- `GET /api/recommendations/`
- `POST /api/recommendations/generate/`
- `POST /api/sync/google/` (admin)

## Google Analytics / Search Console

Le service `seo/google_services.py` contient une implémentation mock stable pour développement.
Pour la production, remplacer les méthodes de collecte par des appels authentifiés Google API en utilisant:

- `GOOGLE_ANALYTICS_PROPERTY_ID`
- `GOOGLE_SEARCH_CONSOLE_SITE_URL`
- `GOOGLE_SERVICE_ACCOUNT_FILE`
