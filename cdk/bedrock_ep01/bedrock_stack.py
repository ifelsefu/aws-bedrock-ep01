"""Stack CDK v2 : IAM moindre privilège pour Amazon Bedrock + alerte AWS Budgets."""

from __future__ import annotations

from aws_cdk import (
    CfnOutput,
    Stack,
    aws_budgets as budgets,
    aws_iam as iam,
)
from constructs import Construct

DEFAULT_MODEL_IDS = [
    "amazon.nova-micro-v1:0",
    "amazon.nova-lite-v1:0",
    "anthropic.claude-3-5-haiku-20241022-v1:0",
]


class BedrockEp01Stack(Stack):
    """Déploie un accès Bedrock moindre privilège et une alerte de budget."""

    def __init__(
        self,
        scope: Construct,
        construct_id: str,
        *,
        target_region: str = "ca-central-1",
        budget_limit_usd: float = 5.0,
        budget_alert_email: str = "",
        **kwargs,
    ) -> None:
        super().__init__(scope, construct_id, **kwargs)

        model_arns = [
            f"arn:aws:bedrock:{target_region}::foundation-model/{model_id}"
            for model_id in DEFAULT_MODEL_IDS
        ]

        bedrock_policy = iam.ManagedPolicy(
            self,
            "BedrockInvokePolicy",
            managed_policy_name="ifelsefu-bedrock-ep01-cdk-invoke-policy",
            description="Accès moindre privilège aux modèles Amazon Bedrock autorisés (Épisode 1)",
            statements=[
                iam.PolicyStatement(
                    sid="AllowBedrockInvokeSpecificModels",
                    effect=iam.Effect.ALLOW,
                    actions=[
                        "bedrock:InvokeModel",
                        "bedrock:InvokeModelWithResponseStream",
                    ],
                    resources=model_arns,
                )
            ],
        )

        bedrock_user = iam.User(
            self,
            "BedrockDevUser",
            user_name="ifelsefu-bedrock-ep01-cdk-dev",
            managed_policies=[bedrock_policy],
        )

        CfnOutput(self, "IamUserName", value=bedrock_user.user_name)
        CfnOutput(self, "IamPolicyArn", value=bedrock_policy.managed_policy_arn)
        CfnOutput(self, "TargetRegion", value=target_region)

        if budget_alert_email:
            budgets.CfnBudget(
                self,
                "MonthlyCostBudget",
                budget=budgets.CfnBudget.BudgetDataProperty(
                    budget_name="ifelsefu-bedrock-ep01-cdk-monthly-budget",
                    budget_type="COST",
                    time_unit="MONTHLY",
                    budget_limit=budgets.CfnBudget.SpendProperty(
                        amount=budget_limit_usd,
                        unit="USD",
                    ),
                ),
                notifications_with_subscribers=[
                    budgets.CfnBudget.NotificationWithSubscribersProperty(
                        notification=budgets.CfnBudget.NotificationProperty(
                            comparison_operator="GREATER_THAN",
                            notification_type="ACTUAL",
                            threshold=80,
                            threshold_type="PERCENTAGE",
                        ),
                        subscribers=[
                            budgets.CfnBudget.SubscriberProperty(
                                address=budget_alert_email,
                                subscription_type="EMAIL",
                            )
                        ],
                    ),
                    budgets.CfnBudget.NotificationWithSubscribersProperty(
                        notification=budgets.CfnBudget.NotificationProperty(
                            comparison_operator="GREATER_THAN",
                            notification_type="FORECASTED",
                            threshold=100,
                            threshold_type="PERCENTAGE",
                        ),
                        subscribers=[
                            budgets.CfnBudget.SubscriberProperty(
                                address=budget_alert_email,
                                subscription_type="EMAIL",
                            )
                        ],
                    ),
                ],
            )
