"""Endpoint tests for GenAI-SchemaHub.

No network calls: the model and the image search are replaced with stubs, so
the tests prove the routing, the template dispatch and the response shape.

Run with:  python -m unittest discover tests
"""
import importlib
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

import app as app_module

# Every schema module imports generate_text by name, so each one is patched.
SCHEMA_MODULES = sorted(
    p.stem for p in (Path(__file__).resolve().parent.parent / "schemas").glob("schema*.py")
)


class EndpointTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app_module.app)
        self.patches = [
            patch("utils.generate_text", lambda prompt, max_tokens=200: "stub"),
            patch("utils.search_image", lambda prompt: "https://example.com/image.png"),
            # app.py imports generate_text by name, so patch it there too.
            patch.object(app_module, "generate_text", lambda prompt, max_tokens=200: "stub"),
        ]
        for name in SCHEMA_MODULES:
            module = importlib.import_module(f"schemas.{name}")
            self.patches.append(patch.object(module, "generate_text", lambda p, max_tokens=200: "stub"))
            if hasattr(module, "search_image"):
                self.patches.append(patch.object(module, "search_image", lambda p: "https://example.com/image.png"))
        for p in self.patches:
            p.start()

    def tearDown(self):
        for p in self.patches:
            p.stop()

    def test_generate_schema_returns_a_structured_body(self):
        r = self.client.post("/generate-schema", json={"user_text": "a coffee shop", "TemplateId": 1})
        self.assertEqual(r.status_code, 200)
        body = r.json()
        self.assertIn("templateInfo", body)
        self.assertEqual(body["templateInfo"]["title"], "stub")

    def test_unknown_template_is_404(self):
        r = self.client.post("/generate-schema", json={"user_text": "x", "TemplateId": 999})
        self.assertEqual(r.status_code, 404)

    def test_regenerate_text_returns_a_string_not_a_coroutine(self):
        r = self.client.post("/regenerate-text", json={"text": "some text"})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json(), {"regenerated_text": "stub"})


class RateLimitTests(unittest.TestCase):
    def test_the_limiter_returns_429_after_the_configured_number_of_calls(self):
        import app as module
        original = module.RATE_LIMIT_REQUESTS
        module.RATE_LIMIT_REQUESTS = 2
        module._hits.clear()
        try:
            client = TestClient(module.app)
            for _ in range(2):
                client.post("/regenerate-text", json={"text": "x"})
            third = client.post("/regenerate-text", json={"text": "x"})
            self.assertEqual(third.status_code, 429)
        finally:
            module.RATE_LIMIT_REQUESTS = original
            module._hits.clear()


if __name__ == "__main__":
    unittest.main()
