# AutoAI Backend

A modern, optimized backend service for AI-powered content generation using FastAPI, Gemini, and Mistral AI models.

## 🚀 Features

- **Multimodal AI Generation**: Support for text + image inputs using Gemini
- **Text-Only Generation**: Efficient text generation using Mistral
- **Recipe Generation**: AI-powered recipe suggestions with image search
- **Travel Planning**: Intelligent travel itinerary generation
- **Model Selection**: Choose between different AI models
- **Async Processing**: High-performance async/await implementation
- **Input Validation**: Comprehensive request validation with Pydantic
- **Error Handling**: Robust error handling and logging
- **Configuration Management**: Environment-based configuration
- **API Documentation**: Auto-generated OpenAPI/Swagger docs
- **Production Hardening**: API key auth, rate limiting, metrics, sentry, gunicorn

## 🏗️ Architecture

```
src/
├── api.py              # FastAPI application and endpoints
├── service.py          # Business logic and AI service orchestration
├── config.py           # Configuration management
├── models.py           # Pydantic data models
├── utils.py            # Utility functions and helpers
├── clients/            # AI client implementations
│   ├── base_client.py
│   ├── gemini_client.py
│   └── mistral_client.py
└── main.py             # Example usage and testing
```

## 📋 Requirements

- Python 3.12+
- See `requirements.txt` (prod) and `requirements-dev.txt` (dev)

## 🛠️ Installation

1. Clone the repository
   ```bash
   git clone <repository-url>
   cd genai-backend
   ```

2. Create a virtual environment
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. Install dependencies
   - Development (includes linting/type-check/testing):
     ```bash
     pip install -r requirements-dev.txt
     ```
   - Production (runtime only):
     ```bash
     pip install -r requirements.txt
     ```

4. Set up environment variables
   ```bash
   cp .env.example .env
   # Edit .env with your API keys and settings
   ```

## ⚙️ Configuration (.env)

```env
# Environment
ENVIRONMENT=development   # development|staging|production
LOG_LEVEL=INFO

# CORS
CORS_ORIGINS=http://localhost:3000

# API keys (protects write/expensive endpoints)
API_KEYS=dev-key-1,dev-key-2
API_KEY_HEADER_NAME=x-api-key

# AI Model API Keys
GEMINI_API_KEY=your_gemini_api_key
MISTRAL_API_KEY=your_mistral_api_key
UNSPLASH_API_KEY=your_unsplash_api_key

# Rate limiting
RATE_LIMIT_DEFAULT=60/minute

# Metrics
ENABLE_METRICS=true
PROTECT_METRICS=true
METRICS_API_KEYS=metrics-key-1

# Sentry (optional)
SENTRY_DSN=
SENTRY_TRACES_SAMPLE_RATE=0.0
SENTRY_PROFILES_SAMPLE_RATE=0.0
```

## 🚀 Running

### Development server
```bash
uvicorn src.api:app --host 0.0.0.0 --port 8000 --reload
```

### Production server (Docker)
```bash
docker build -t autoai-backend .
docker run -p 8000:8000 --env-file .env autoai-backend
```
The container runs gunicorn + uvicorn workers by default.

## 📚 API Endpoints

- POST `/generate/` (multipart/form-data): prompt + optional images
- POST `/generate_recipe_with_image` (JSON): { "prompt": "..." }
- POST `/travel_plan` (JSON): { "prompt": "..." }
- POST `/multimodelchat` (JSON): { "prompt": "...", "model": "gemini|mistral" }
- GET `/health` (public)
- GET `/readiness` (public)
- GET `/version` (public)
- GET `/metrics` (protected if `PROTECT_METRICS=true`)

In production, docs and schema are protected:
- GET `/docs` (requires `x-api-key`)
- GET `/redoc` (requires `x-api-key`)
- GET `/openapi.json` (requires `x-api-key`)

### Auth
Protected endpoints require header:
```http
x-api-key: <one of API_KEYS>
```

## 📊 Observability

- Metrics: Prometheus metrics exposed at `/metrics` (optionally protected).
- Sentry: Initialize via `SENTRY_DSN` and sample rates.
- Logs: Structured, level via `LOG_LEVEL`.

## 🧯 Rate Limiting

- Default limit from `RATE_LIMIT_DEFAULT` (e.g., `60/minute`).
- Client key derived from remote address.

## 🔒 Security

- API key auth for non-read endpoints
- CORS restricted via `CORS_ORIGINS`
- Upload validation: type and size limits
- Docs and schema require API key in production

## 🧪 Testing

```bash
pytest -q
```

## 🧹 Linting & Type Checking

- Ruff (lint) / Black (format) / Mypy (types)
```bash
ruff check .
black --check .
mypy .
```

### Pre-commit
```bash
pip install pre-commit
pre-commit install
pre-commit run -a
```

## 🏗️ CI

GitHub Actions workflow at `.github/workflows/ci.yml` runs lint, type-check, and tests on push/PR to `main`.

## ☸️ Kubernetes Deployment

1. Build and push an image
```bash
docker build -t ghcr.io/your-org/autoai-backend:1.0.0 .
docker push ghcr.io/your-org/autoai-backend:1.0.0
```

2. Prepare manifests (edit values first)
- `secret.yaml`: API keys and auth keys
- `config.yaml`: non-sensitive env (ENVIRONMENT, LOG_LEVEL, CORS, rate limits, metrics flags)
- `deploy.yaml`: Deployment + Service (probes, resources)
- `hpa.yaml`: Horizontal Pod Autoscaler (optional)
- `ingress.yaml`: Ingress with TLS

3. Apply
```bash
kubectl apply -f secret.yaml
kubectl apply -f config.yaml
kubectl apply -f deploy.yaml
kubectl apply -f hpa.yaml      # optional
kubectl apply -f ingress.yaml  # if using ingress
```

4. Access
- Service exposes port 80 → container 8000
- Probes: `/health`, `/readiness`
- Protected endpoints require `x-api-key` header (`API_KEYS`)
- Protected docs: `/docs`, `/openapi.json` (production only)

## 🧭 Tips

- Use `API_KEYS` to protect `/docs`, `/openapi.json`, and write endpoints in production.
- Use `METRICS_API_KEYS` to separate credentials for `/metrics` if desired.
- Prefer gunicorn (container) for prod, uvicorn for local dev.

## 📄 License

MIT
