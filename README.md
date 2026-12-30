# AI-Powered E-Commerce Website

A beginner-friendly, responsive e-commerce demonstration built with vanilla HTML/CSS/JavaScript and a FastAPI backend. Product data is stored locally in JSON and no database or payment processing is used.

## Architecture

- `frontend/`: static product catalogue, cart, search, category filtering, and AI chatbot
- `backend/app/main.py`: FastAPI routes and CORS configuration
- `backend/app/catalog.py`: product loading and relevant-context selection
- `backend/app/services/gemini_service.py`: Gemini SDK integration and response validation
- `backend/data/products.json`: dummy catalogue

## Setup

1. Install Python 3.10 or newer.
2. Create and activate a virtual environment:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

3. Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

For tests, install the development requirements:

```powershell
python -m pip install -r requirements-dev.txt
```

4. Copy the environment template:

```powershell
Copy-Item .env.example .env
```

5. Add an API key to `.env`:

```text
GEMINI_API_KEY=your_real_api_key
```

Obtain a key from Google AI Studio. Keep it only in `.env`; never place it in frontend code or commit it.

The default model is `gemini-3.5-flash-lite`, a live, lightweight model identifier verified in Google's current model documentation. `gemini-3.1-flash` is not currently listed as an available model. Override `GEMINI_MODEL` if you intentionally use a different verified model.

## Run

Start the backend:

```powershell
python -m uvicorn main:app --reload
```

FastAPI documentation is at `http://127.0.0.1:8000/docs`.

The FastAPI server also serves the frontend at its root. Open `http://127.0.0.1:8000`.

## API

- `GET /api/health`
- `GET /api/products`
- `GET /api/products/{product_id}`
- `GET /api/categories`
- `POST /api/ai/chat` with `{"message":"Which headphones are available?"}`
- `POST /api/ai/recommend` with `{"category":"Audio","budget":150,"features":"noise cancellation"}`

## Tests

```powershell
python -m pytest -q
```

The tests cover health, catalogue access, unknown products, and invalid chat input. Gemini calls require a configured API key and are not mocked in the smoke tests.

## Security and limits

- AI input is limited to 2,000 characters by default.
- AI context includes at most 10 relevant catalogue products.
- Output is capped at 300 tokens by default.
- AI requests use an application timeout.
- AI endpoints use a 10-request-per-minute in-memory limiter by default.
- The limiter is process-local. A Redis-backed or other shared limiter is required for distributed or multi-worker deployments.
- Product IDs emitted by the model are checked against the server catalogue.
- Untrusted text is rendered with `textContent`, not HTML injection.
