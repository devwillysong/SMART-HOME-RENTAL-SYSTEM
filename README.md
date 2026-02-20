# Smart Home Rental

Documentation rapide pour installer, lancer et comprendre l'architecture du projet "smart-home-rental".

Ce dépôt contient :
- `backend/` — API Django REST (utilise Django REST Framework et Simple JWT)
- `smart-home-rental-frontend/` — frontend Angular (v21, standalone components)

## Aperçu de l'architecture

- Backend: Django (REST API) exposant des endpoints pour l'authentification, les propriétés, les réservations et les avis.
- Frontend: Angular 21 en mode moderne (bootstrapApplication, signaux). Le frontend consomme l'API via HttpClient et gère l'authentification par JWT (access + refresh tokens).

Communication principale : frontend → backend sur `http://localhost:8000/api/` (par défaut dans les services).

## Prérequis

- Node.js (recommandé 18+)
- npm (le projet indique `npm@11.6.2` dans `package.json`, une version moderne de npm est nécessaire)
- Python 3.10+ (3.11 recommandé)
- pip
- virtualenv (ou venv)

## Installer et lancer le backend (Django)

1. Ouvrez un terminal et placez-vous dans `backend/` :

```cmd
cd backend
```

2. Créez et activez un environnement virtuel :

Windows (cmd.exe)
```cmd
python -m venv .venv
.\.venv\Scripts\activate
```

3. Installer les dépendances. Ce projet n'inclut pas (dans le repo) un `requirements.txt` prêt à l'emploi. Vous pouvez installer les dépendances minimales nécessaires :

```cmd
pip install django djangorestframework djangorestframework-simplejwt django-cors-headers
```

Si vous préférez créer un fichier `requirements.txt`, enregistrez-y au moins les lignes suivantes puis exécutez `pip install -r requirements.txt` :

```
django
djangorestframework
djangorestframework-simplejwt
django-cors-headers
```

4. Migrer la base et créer un superutilisateur :

```cmd
python manage.py migrate
python manage.py createsuperuser
```

5. Lancer le serveur de développement :

```cmd
python manage.py runserver 8000
```

Points importants côté backend :
- La configuration principale est dans `backend/config/settings.py`.
- CORS est configuré pour autoriser `http://localhost:4200` (front local par défaut).
- La base de données par défaut est SQLite (`db.sqlite3` dans `backend/`).
- L'authentification JWT utilise `rest_framework_simplejwt` (configurable via `SIMPLE_JWT`).

## Installer et lancer le frontend (Angular)

1. Ouvrez un nouveau terminal et placez-vous dans le dossier frontend :

```cmd
cd smart-home-rental-frontend
```

2. Installer les dépendances :

```cmd
npm install
```

3. Lancer l'application en développement :

```cmd
npm start
# ou
ng serve
```

Le frontend démarrera normalement sur `http://localhost:4200/`.

Notes importantes côté frontend :
- Le projet utilise Angular 21 et le bootstrap moderne (voir `src/main.ts` qui appelle `bootstrapApplication(App, appConfig)`).
- Beaucoup de services sont codés avec des URLs en dur comme `http://localhost:8000/api/...` (cf. `src/app/services/*`). Il est recommandé de centraliser cette URL dans un token d'injection ou un fichier d'environnement.
- Les tokens JWT (access + refresh) sont stockés dans `localStorage` (implémentation actuelle). L'interceptor `src/app/interceptors/auth-interceptor.ts` ajoute automatiquement le header `Authorization: Bearer ...` et gère le refresh.

## Endpoints API (raccourci)

Les endpoints exposés côté backend (liste non exhaustive — se baser sur les views pour le détail) :
- Auth: `POST /api/auth/login/`, `POST /api/auth/register/`, `POST /api/auth/token/refresh/`
- Properties: `GET /api/properties/`, `GET /api/properties/:id/`, `POST /api/properties/`, `PUT /api/properties/:id/`, `DELETE /api/properties/:id/`, `GET /api/properties/owner/properties/`, `GET /api/properties/?search=...`
- Bookings: `GET /api/bookings/`, `GET /api/bookings/:id/`, `POST /api/bookings/`, `PATCH /api/bookings/:id/`, `GET /api/bookings/my-bookings/`, `GET /api/bookings/check-availability/?...`
- Reviews: `GET /api/reviews/`, `GET /api/reviews/:id/`, `POST /api/reviews/`, `PATCH /api/reviews/:id/`, `DELETE /api/reviews/:id/`, `GET /api/reviews/property/:propertyId/`

Vérifiez les routes exactes dans `backend/config/urls.py` et les `views.py` de chaque app.

## Structure importante des fichiers

- backend/
  - manage.py — utilitaire Django
  - db.sqlite3 — base SQLite (développement)
  - config/
    - settings.py — configuration Django
    - urls.py — routes principales
    - wsgi.py / asgi.py
    - users/, properties/, bookings/, reviews/ — apps Django contenant modèles, serializers, vues

- smart-home-rental-frontend/
  - package.json — dépendances & scripts (start, build, test)
  - src/
    - main.ts — bootstrap de l'app (bootstrapApplication)
    - app/
      - app.config.ts — providers et configuration du routeur (standalone)
      - app.routes.ts — routes de l'application
      - app.ts / app.html / app.css — composant racine (standalone)
      - components/ — composants UI (property-list, booking-form, login, register...)
      - services/ — services Angular consommant l'API (auth, property, booking, review)
      - interceptors/ — `auth-interceptor.ts` (gestion JWT + refresh)
      - guards/ — `auth-guard.ts` (protéger routes)

## Tests

- Frontend : `npm test` (le projet contient `vitest` en devDependencies, et des fichiers `*.spec.ts`). Vérifiez la configuration de test (Angular + Vitest).
- Backend : si des tests Django existent, lancez `python manage.py test` depuis le dossier `backend`.

## Conseils pour développeurs (bonnes pratiques)

- Centralisez l'URL de l'API (InjectionToken `API_BASE_URL` ou fichiers d'environnement) au lieu d'avoir des URLs en dur dans chaque service.
- Réfléchir à l'amélioration sécurité : déplacer le refresh token vers un cookie `HttpOnly` (côté backend) pour réduire la surface XSS.
- Ajouter un `requirements.txt` dans `backend/` et un fichier `.nvmrc`/`engines` dans le `package.json` frontend pour verrouiller la version Node.
- Ajouter ESLint et un workflow CI (GitHub Actions) qui exécute `npm ci`, `npm run build` et tests frontend, puis `python -m pip install -r requirements.txt` et `python manage.py test` pour le backend.

## Comment contribuer

1. Fork + branche feature.
2. Respecter le typage strict TS (le projet a `strict: true`) et les options strictes d'Angular.
3. Ajouter des tests unitaires pour toute nouvelle logique métier (services + interceptors côté frontend, tests Django côté backend).
4. Ouvrir une Pull Request décrivant les changements et les étapes pour tester.

## Dépannage rapide

- Si le frontend ne peut pas joindre l'API : vérifier que le backend tourne sur le port 8000 et que CORS autorise `localhost:4200`.
- 401 non attendu : vérifier les tokens dans `localStorage` et que `SIMPLE_JWT` du backend est configuré correctement (durée et rotate).

---

Si vous voulez, je peux :
- 1) ajouter un `backend/requirements.txt` minimal et le committer ;
- 2) modifier le frontend pour centraliser la `API_BASE_URL` dans un `InjectionToken` et mettre à jour les services ;
- 3) ajouter un README spécifique au frontend (`smart-home-rental-frontend/README.md`) si vous préférez la séparation.

Quel travail voulez-vous que j'exécute ensuite ?
