#!/usr/bin/env python3
"""Épisode 1 — Streaming temps réel avec AWS Bedrock converse_stream().

Affiche chaque morceau de texte dès qu'il est généré, puis imprime
le résumé des tokens en fin de flux.
"""

from __future__ import annotations

import os
import sys
from typing import Any, Callable

import boto3
from dotenv import load_dotenv


def create_bedrock_client(region: str, profile: str | None = None) -> Any:
    """Initialise un client boto3 bedrock-runtime."""
    session = boto3.Session(profile_name=profile, region_name=region) if profile else boto3.Session(region_name=region)
    return session.client("bedrock-runtime", region_name=region)


def stream_converse(
    client: Any,
    model_id: str,
    prompt: str,
    max_tokens: int = 512,
    temperature: float = 0.4,
    on_chunk: Callable[[str], None] | None = None,
) -> dict[str, Any]:
    """Appelle converse_stream(), diffuse les chunks et retourne le texte complet + usage."""
    response = client.converse_stream(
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

    chunks: list[str] = []
    input_tokens = 0
    output_tokens = 0

    for event in response.get("stream", []):
        if "contentBlockDelta" in event:
            delta_text = event["contentBlockDelta"].get("delta", {}).get("text", "")
            if delta_text:
                chunks.append(delta_text)
                if on_chunk is not None:
                    on_chunk(delta_text)
        elif "metadata" in event:
            usage = event["metadata"].get("usage", {})
            input_tokens = int(usage.get("inputTokens", input_tokens))
            output_tokens = int(usage.get("outputTokens", output_tokens))

    return {
        "model_id": model_id,
        "text": "".join(chunks),
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
    }


def main() -> None:
    load_dotenv()
    region = os.getenv("AWS_REGION", "ca-central-1")
    profile = os.getenv("AWS_PROFILE") or None
    model_id = os.getenv("BEDROCK_MODEL_ID", "amazon.nova-lite-v1:0")
    max_tokens = int(os.getenv("BEDROCK_MAX_TOKENS", "512"))

    prompt = (
        "Donne-moi une checklist de 5 réflexes de sécurité essentiels "
        "quand on démarre un nouveau compte AWS pour l'IA générative."
    )

    print(f"Streaming Bedrock — Région : {region} | Modèle : {model_id}")
    print("-" * 60)

    client = create_bedrock_client(region=region, profile=profile)

    def print_chunk(chunk: str) -> None:
        sys.stdout.write(chunk)
        sys.stdout.flush()

    result = stream_converse(
        client,
        model_id=model_id,
        prompt=prompt,
        max_tokens=max_tokens,
        on_chunk=print_chunk,
    )

    print("\n" + "-" * 60)
    print(f"Tokens entrée : {result['input_tokens']} | Tokens sortie : {result['output_tokens']}")


if __name__ == "__main__":
    main()
