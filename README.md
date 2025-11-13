
# Konan Backend (FastAPI)

## Prérequis
- Docker + Docker Compose (recommandé) ou Python 3.11
- OpenAI API key (facultatif pour test hors ligne)

## Démarrage rapide (Docker)
```bash
cp .env.example .env
docker compose up --build
# API: http://127.0.0.1:8000
# Seed: POST http://127.0.0.1:8000/seed
```

## Local sans Docker
```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --host 192.168.0.133 --port 8000 --reload
```

## Endpoints
- POST /auth/register
- POST /auth/login
- POST /seed
- POST /chat
- POST /pdf

## Configuration Réseau (Local Dev)

- API : `http://192.168.0.133:8000`
- WebApp : `http://192.168.0.133:5173`
- Expo Mobile : `exp://192.168.0.133:19000`

Assurez-vous que toutes les applications clientes (web, mobile, scripts) ciblent cette IP LAN.

## Mode Test (Auth Bypass)

- Par défaut, l’authentification JWT est requise (`KONAN_TEST_MODE=0`).
- Pour tester rapidement l’application (mobile ou web) sans login, positionner `KONAN_TEST_MODE=1` dans `.env`, puis redémarrer le backend.
- Ne l’activez qu’en environnement de développement (`APP_ENV=development` ou `local`) : en production, le backend journalise un avertissement si le bypass reste actif.
- En mode test, l’endpoint `/api/auth/me` retourne automatiquement un utilisateur factice (`test-temp@konan.ai`) et les journaux affichent `MODE TEST : AUTH BYPASS ACTIVÉ`.
- Rebasculer sur `KONAN_TEST_MODE=0` avant toute exécution en production.
