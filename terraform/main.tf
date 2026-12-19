terraform {
  required_version = ">= 1.6.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = ">= 5.60.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

locals {
  model_arns = [
    for id in var.allowed_model_ids :
    "arn:aws:bedrock:${var.aws_region}::foundation-model/${id}"
  ]
}

# Politique IAM moindre privilège : uniquement InvokeModel et InvokeModelWithResponseStream
# sur la liste explicite des modèles autorisés dans la région choisie.
data "aws_iam_policy_document" "bedrock_invoke" {
  statement {
    sid    = "AllowBedrockInvokeSpecificModels"
    effect = "Allow"
    actions = [
      "bedrock:InvokeModel",
      "bedrock:InvokeModelWithResponseStream",
    ]
    resources = local.model_arns
  }
}

resource "aws_iam_policy" "bedrock_invoke" {
  name        = "${var.project_name}-invoke-policy"
  description = "Accès moindre privilège aux modèles Amazon Bedrock autorisés pour l'épisode 1"
  policy      = data.aws_iam_policy_document.bedrock_invoke.json
}

# Utilisateur IAM dédié aux tests locaux (ne jamais utiliser le compte root)
resource "aws_iam_user" "bedrock_dev" {
  name = "${var.project_name}-dev"
  tags = {
    Project = var.project_name
    Series  = "ifelsefu-bedrock"
  }
}

resource "aws_iam_user_policy_attachment" "bedrock_dev_attach" {
  user       = aws_iam_user.bedrock_dev.name
  policy_arn = aws_iam_policy.bedrock_invoke.arn
}

# Alerte AWS Budgets mensuelle (5 $ USD par défaut, alertes à 80 % et 100 %)
resource "aws_budgets_budget" "monthly_cost" {
  count        = var.create_budget_alert && var.budget_alert_email != "" ? 1 : 0
  name         = "${var.project_name}-monthly-budget"
  budget_type  = "COST"
  limit_amount = var.monthly_budget_limit_usd
  limit_unit   = "USD"
  time_unit    = "MONTHLY"

  notification {
    comparison_operator        = "GREATER_THAN"
    threshold                  = 80
    threshold_type             = "PERCENTAGE"
    notification_type          = "ACTUAL"
    subscriber_email_addresses = [var.budget_alert_email]
  }

  notification {
    comparison_operator        = "GREATER_THAN"
    threshold                  = 100
    threshold_type             = "PERCENTAGE"
    notification_type          = "FORECASTED"
    subscriber_email_addresses = [var.budget_alert_email]
  }
}
