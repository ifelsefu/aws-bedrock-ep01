#!/usr/bin/env python3
"""Point d'entrée AWS CDK v2 pour l'Épisode 1 AWS Bedrock."""

import os
import aws_cdk as cdk

from bedrock_ep01.bedrock_stack import BedrockEp01Stack

app = cdk.App()

target_region = app.node.try_get_context("aws_region") or os.getenv("CDK_DEFAULT_REGION", "ca-central-1")
budget_limit = float(app.node.try_get_context("monthly_budget_limit_usd") or 5)
budget_email = str(app.node.try_get_context("budget_alert_email") or "")

BedrockEp01Stack(
    app,
    "IfelsefuBedrockEp01Stack",
    target_region=target_region,
    budget_limit_usd=budget_limit,
    budget_alert_email=budget_email,
    env=cdk.Environment(
        account=os.getenv("CDK_DEFAULT_ACCOUNT"),
        region=target_region,
    ),
)

app.synth()
