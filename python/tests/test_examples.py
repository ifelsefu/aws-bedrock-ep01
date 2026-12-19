"""Tests unitaires hors ligne pour les 3 scripts Python de l'Épisode 1."""

from __future__ import annotations

import importlib.util
import pathlib
import sys
import types
import unittest
from unittest.mock import MagicMock

PYTHON_DIR = pathlib.Path(__file__).resolve().parent.parent


def _ensure_stub_deps() -> None:
    """Fournit des stubs légers si boto3 / python-dotenv ne sont pas installés dans l'env de test."""
    if "boto3" not in sys.modules:
        try:
            __import__("boto3")
        except ImportError:
            boto3_stub = types.ModuleType("boto3")
            boto3_stub.Session = MagicMock()
            sys.modules["boto3"] = boto3_stub
    if "botocore.exceptions" not in sys.modules:
        try:
            __import__("botocore.exceptions")
        except ImportError:
            botocore_mod = types.ModuleType("botocore")
            exc_mod = types.ModuleType("botocore.exceptions")

            class ClientError(Exception):
                def __init__(self, error_response, operation_name="Converse"):
                    super().__init__(str(error_response))
                    self.response = error_response

            exc_mod.ClientError = ClientError
            botocore_mod.exceptions = exc_mod
            sys.modules["botocore"] = botocore_mod
            sys.modules["botocore.exceptions"] = exc_mod
    if "dotenv" not in sys.modules:
        try:
            __import__("dotenv")
        except ImportError:
            dotenv_stub = types.ModuleType("dotenv")
            dotenv_stub.load_dotenv = lambda *args, **kwargs: False
            sys.modules["dotenv"] = dotenv_stub


def load_module(filename: str, module_name: str):
    _ensure_stub_deps()
    spec = importlib.util.spec_from_file_location(module_name, PYTHON_DIR / filename)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


class TestBedrockExamples(unittest.TestCase):
    def test_01_converse_basic(self) -> None:
        mod = load_module("01_converse_basic.py", "ep01_basic")
        fake_client = MagicMock()
        fake_client.converse.return_value = {
            "output": {
                "message": {
                    "role": "assistant",
                    "content": [{"text": "1. API unifiée\n2. Sécurité IAM\n3. Paiement à l'usage"}],
                }
            },
            "usage": {"inputTokens": 42, "outputTokens": 120},
        }

        result = mod.invoke_converse(
            fake_client,
            model_id="amazon.nova-lite-v1:0",
            prompt="Test prompt",
            max_tokens=256,
        )

        self.assertIn("API unifiée", result["text"])
        self.assertEqual(result["input_tokens"], 42)
        self.assertEqual(result["output_tokens"], 120)
        self.assertIsNotNone(result["estimated_cost_usd"])
        self.assertAlmostEqual(result["estimated_cost_usd"], 0.00003132, places=8)
        fake_client.converse.assert_called_once()

    def test_02_converse_stream(self) -> None:
        mod = load_module("02_converse_stream.py", "ep01_stream")
        fake_client = MagicMock()
        fake_client.converse_stream.return_value = {
            "stream": [
                {"contentBlockDelta": {"delta": {"text": "Bonjour "}}},
                {"contentBlockDelta": {"delta": {"text": "Bedrock!"}}},
                {"metadata": {"usage": {"inputTokens": 25, "outputTokens": 10}}},
            ]
        }

        received: list[str] = []
        result = mod.stream_converse(
            fake_client,
            model_id="amazon.nova-lite-v1:0",
            prompt="Dis bonjour",
            on_chunk=received.append,
        )

        self.assertEqual(received, ["Bonjour ", "Bedrock!"])
        self.assertEqual(result["text"], "Bonjour Bedrock!")
        self.assertEqual(result["input_tokens"], 25)
        self.assertEqual(result["output_tokens"], 10)
        fake_client.converse_stream.assert_called_once()

    def test_03_compare_models(self) -> None:
        mod = load_module("03_compare_models.py", "ep01_compare")
        fake_client = MagicMock()
        fake_client.converse.side_effect = [
            {
                "output": {"message": {"content": [{"text": "Réponse Nova Micro"}]}},
                "usage": {"inputTokens": 20, "outputTokens": 40},
            },
            {
                "output": {"message": {"content": [{"text": "Réponse Nova Lite"}]}},
                "usage": {"inputTokens": 20, "outputTokens": 55},
            },
            {
                "output": {"message": {"content": [{"text": "Réponse Claude Haiku"}]}},
                "usage": {"inputTokens": 20, "outputTokens": 60},
            },
        ]

        results = mod.compare_models(fake_client, prompt="Compare Terraform et CDK")
        self.assertEqual(len(results), 3)
        self.assertTrue(all(r["status"] == "ok" for r in results))
        self.assertEqual(results[0]["output_tokens"], 40)
        self.assertEqual(results[2]["preview"], "Réponse Claude Haiku")

        table = mod.format_comparison_table(results)
        self.assertIn("Amazon Nova Micro", table)
        self.assertIn("Claude 3.5 Haiku", table)


if __name__ == "__main__":
    unittest.main()
