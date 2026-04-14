# FocusMode Backend (FastAPI + SQLite)

Backend MVP para la app FocusMode con autenticacion JWT (24h), restricciones por app del dispositivo y estadisticas semanales.

## Requisitos

- Python 3.11+

## Instalacion

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Configuracion

```bash
cp .env.example .env
```

Variables principales:

- `SECRET_KEY`
- `ALGORITHM=HS256`
- `ACCESS_TOKEN_EXPIRE_MINUTES=1440`
- `DATABASE_URL=sqlite:///./focusmode.db`

## Ejecutar

```bash
uvicorn app.main:app --reload
```

Docs:

- Swagger UI: `http://127.0.0.1:8000/docs`
- OpenAPI JSON: `http://127.0.0.1:8000/openapi.json`

## Endpoints

- `GET /health`
- `POST /auth/signup`
- `POST /auth/login`
- `GET /me`
- `GET /restrictions`
- `PUT /restrictions`
- `PATCH /restrictions/{app_key}`
- `DELETE /restrictions/{app_key}`
- `GET /stats/weekly`

## Ejemplo rapido

Signup:

```bash
curl -X POST http://127.0.0.1:8000/auth/signup \
  -H "Content-Type: application/json" \
  -d '{"name":"Juan","email":"juan@example.com","password":"secret123"}'
```

Login:

```bash
curl -X POST http://127.0.0.1:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"juan@example.com","password":"secret123"}'
```

Sync restrictions:

```bash
curl -X PUT http://127.0.0.1:8000/restrictions \
  -H "Authorization: Bearer <TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{
    "restrictions": [
      {
        "app_key": "com.instagram.android",
        "app_name": "Instagram",
        "platform": "android",
        "minutes_limit": 30,
        "started_at": null
      }
    ]
  }'
```
