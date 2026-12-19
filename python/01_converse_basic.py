#!/usr/bin/env python3
"""Épisode 1 — Premier appel AWS Bedrock avec l'API unifiée converse().

Affiche la réponse du modèle, le décompte exact des tokens (input/output)
et une estimation indicative du coût en USD.
"""

from __future__ import annotations

import os
from typing import Any

import boto3
from dotenv import load_dotenv

# Ordres de grandeur indicatifs (USD pour 1 million de tokens)
# Vérifier les tarifs officiels : https://aws.amazon.com/bedrock/pricing/
INDICATIVE_PRICING_PER_1M: dict[str, tuple[float, float]] = {
    "amazon.nova-micro-v1:0": (0.035, 0.14),
    "amazon.nova-lite-v1:0": (0.06, 0.24),
    "anthropic.claude-3-5-haiku-20241022-v1:0": (0.80, 4.00),
}


def estimate_cost_usd(model_id: str, input_tokens: int, output_tokens: int) -> float | None:
    """Calcule une estimation indicative du coût d'un appel en USD."""
    rates = INDICATIVE_PRICING_PER_1M.get(model_id)
    if rates is None:
        return None
    in_rate, out_rate = rates
    return (input_tokens / 1_000_000) * in_rate + (output_tokens / 1_000_000) * out_rate


def create_bedrock_client(region: str, profile: str | None = None) -> Any:
    """Initialise un client boto3 bedrock-runtime."""
    session = boto3.Session(profile_name=profile, region_name=region) if profile else boto3.Session(region_name=region)
    return session.client("bedrock-runtime", region_name=region)


def invoke_converse(
    client: Any,
    model_id: str,
    prompt: str,
    max_tokens: int = 512,
    temperature: float = 0.3,
) -> dict[str, Any]:
    """Appelle Amazon Bedrock via converse() et retourne texte + métriques."""
    response = client.converse(
        modelId=model_id,
        messages=[
            {
                "role": "user",
                "content": [{"text": prompt}],
            }
        ],
        inferenceConfig={
            "maxTokens": max_tokens,
            "temperature": temperature,
        },
    )

    content_blocks = response["output"]["message"]["content"]
    text = "".join(block.get("text", "") for block in content_blocks)
    usage = response.get("usage", {})
    input_tokens = int(usage.get("inputTokens", 0))
    output_tokens = int(usage.get("outputTokens", 0))

    return {
        "model_id": model_id,
        "text": text,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "estimated_cost_usd": estimate_cost_usd(model_id, input_tokens, output_tokens),
    }


def main() -> None:
    load_dotenv()
    region = os.getenv("AWS_REGION", "ca-central-1")
    profile = os.getenv("AWS_PROFILE") or None
    model_id = os.getenv("BEDROCK_MODEL_ID", "amazon.nova-lite-v1:0")
    max_tokens = int(os.getenv("BEDROCK_MAX_TOKENS", "512"))

    prompt = (
        "Explique en 3 points simples pourquoi Amazon Bedrock est pratique "
        "pour intégrer l'IA générative dans une application Python."
    )

    print(f"Région : {region} | Modèle : {model_id}")
    print("-" * 60)

    client = create_bedrock_client(region=region, profile=profile)
    result = invoke_converse(client, model_id=model_id, prompt=prompt, max_tokens=max_tokens)

    print(result["text"])
    print("-" * 60)
    print(f"Tokens entrée : {result['input_tokens']} | Tokens sortie : {result['output_tokens']}")
    if result["estimated_cost_usd"] is not None:
        print(f"Coût estimé   : ${result['estimated_cost_usd']:.6f} USD (indicatif)")
    else:
        print("Coût estimé   : consulter https://aws.amazon.com/bedrock/pricing/")


if __name__ == "__main__":
    main()
