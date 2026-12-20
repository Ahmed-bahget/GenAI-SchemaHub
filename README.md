# GenAI-SchemaHub

A powerful FastAPI-based backend that dynamically generates structured text using predefined schemas and integrates AI-based text regeneration and Google Custom Image Search.

## What it is

A FastAPI service that turns one line of user text into a structured website schema: a template id picks a shape, the language model fills the text, and an image search supplies the artwork.

## Stack

Python, FastAPI, Pydantic, httpx, DeepSeek chat completions for the text, Google Custom Search for images.

## Run it locally

```bash
pip install -r requirements.txt
cp .env.example .env               # or export the variables below
export DEEPSEEK_API_KEY=...        # required
export GOOGLE_API_KEYS=key1,key2   # optional, comma separated, rotated on quota errors
export GOOGLE_CSE_ID=...           # optional
export ALLOWED_ORIGINS=http://localhost:3000
uvicorn app:app --reload
```

![Swagger UI of both endpoints](docs/swagger.png)

*The API running locally with the language model stubbed: no API key needed to reach this page.*

Endpoints: `POST /generate-schema` with `{user_text, TemplateId}`, and `POST /regenerate-text` with `{text}`. Swagger at `/docs`.

## Architecture in five lines

- `app.py` is the HTTP surface: two endpoints, one Pydantic model each, and the template dispatch table.
- `schemas/schema*.py` each build one response shape, calling the model for the strings that need writing.
- `utils.py` holds the outbound calls: the model client and the image search, with keys read from the environment only.
- An unknown template id returns 404 instead of falling through to a default.
- CORS is an explicit allow-list from `ALLOWED_ORIGINS`, because every call costs money.

## Notes

The endpoints are synchronous on purpose: the schema builders are plain functions, so the model client is synchronous too. There is no rate limiting yet; put this behind a gateway if it is exposed publicly.

---

---

## 🚀 Features

- 🔧 Select from multiple pre-defined schemas for structured content generation.
- ✍️ Regenerate text using AI (powered by Gradio Gemini API).
- 🔍 Search for related images using Google Custom Search API.
- 🌐 CORS enabled for frontend integration.
- 📄 Swagger docs for easy API testing and exploration.

---

## 📥 Installation

1. **Clone the repository:**

```bash
git clone https://github.com/Ahmed-bahget/GenAI-SchemaHub.git
cd GenAI-SchemaHub
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # add your own keys
uvicorn app:app --reload
Open docs in your browser: http://localhost:8000/docs
