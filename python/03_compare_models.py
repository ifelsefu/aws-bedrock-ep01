#!/usr/bin/env python3
"""Épisode 1 — Comparer plusieurs modèles AWS Bedrock sur le même prompt.

Compare Amazon Nova Micro, Amazon Nova Lite et Claude 3.5 Haiku :
latence (ms), tokens entrée/sortie et aperçu de la réponse.
"""

from __future__ import annotations

import os
import time
from typing import Any

import boto3
from botocore.exceptions import ClientError
from dotenv import load_dotenv

DEFAULT_MODELS: list[tuple[str, str]] = [
    ("Amazon Nova Micro", "amazon.nova-micro-v1:0"),
    ("Amazon Nova Lite", "amazon.nova-lite-v1:0"),
    ("Claude 3.5 Haiku", "anthropic.claude-3-5-haiku-20241022-v1:0"),
]


def create_bedrock_client(region: str, profile: str | None = None) -> Any:
    """Initialise un client boto3 bedrock-runtime."""
    session = boto3.Session(profile_name=profile, region_name=region) if profile else boto3.Session(region_name=region)
    return session.client("bedrock-runtime", region_name=region)


def compare_models(
    client: Any,
    prompt: str,
    models: list[tuple[str, str]] | None = None,
    max_tokens: int = 256,
) -> list[dict[str, Any]]:
    """Exécute le même prompt sur chaque modèle et collecte latence + tokens."""
    target_models = models if models is not None else DEFAULT_MODELS
    results: list[dict[str, Any]] = []

    for label, model_id in target_models:
        start = time.perf_counter()
        try:
            response = client.converse(
                modelId=model_id,
                messages=[{"role": "user", "content": [{"text": prompt}]}],
                inferenceConfig={"maxTokens": max_tokens, "temperature": 0.2},
            )
            elapsed_ms = round((time.perf_counter() - start) * 1000, 1)
            blocks = response["output"]["message"]["content"]
            text = "".join(b.get("text", "") for b in blocks).strip()
            usage = response.get("usage", {})
            results.append(
                {
                    "label": label,
                    "model_id": model_id,
                    "status": "ok",
                    "latency_ms": elapsed_ms,
                    "input_tokens": int(usage.get("inputTokens", 0)),
                    "output_tokens": int(usage.get("outputTokens", 0)),
                    "preview": text[:160].replace("\n", " "),
                }
            )
        except ClientError as exc:
            elapsed_ms = round((time.perf_counter() - start) * 1000, 1)
            code = exc.response.get("Error", {}).get("Code", "ClientError")
            results.append(
                {
                    "label": label,
                    "model_id": model_id,
                    "status": f"error:{code}",
                    "latency_ms": elapsed_ms,
                    "input_tokens": 0,
                    "output_tokens": 0,
                    "preview": f"Accès ou disponibilité à vérifier ({code})",
                }
            )

    return results


def format_comparison_table(results: list[dict[str, Any]]) -> str:
    """Formate les résultats en tableau lisible pour le terminal."""
    header = f"{'Modèle':<20} | {'Statut':<12} | {'Latence':>9} | {'In/Out tok':>11}"
    sep = "-" * len(header)
    lines = [header, sep]
    for row in results:
        tok = f"{row['input_tokens']}/{row['output_tokens']}"
        lines.append(
            f"{row['label']:<20} | {row['status']:<12} | {row['latency_ms']:>7.1f}ms | {tok:>11}"
        )
    return "\n".join(lines)


def main() -> None:
    load_dotenv()
    region = os.getenv("AWS_REGION", "ca-central-1")
    profile = os.getenv("AWS_PROFILE") or None
    prompt = "Résume en deux phrases la différence entre Terraform et AWS CDK."

    print(f"Comparaison Bedrock — Région : {region}")
    print(f"Prompt : {prompt}\n")

    client = create_bedrock_client(region=region, profile=profile)
    results = compare_models(client, prompt=prompt)

    print(format_comparison_table(results))
    print("\nAperçus des réponses :")
    for row in results:
        print(f"  - [{row['label']}] {row['preview']}")


if __name__ == "__main__":
    main()
