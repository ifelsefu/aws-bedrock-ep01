variable "aws_region" {
  description = "Région AWS cible (exemple : ca-central-1 Montréal, à adapter selon ton contexte et ta région)"
  type        = string
  default     = "ca-central-1"
}

variable "project_name" {
  description = "Préfixe utilisé pour nommer les ressources IAM et Budgets"
  type        = string
  default     = "ifelsefu-bedrock-ep01"
}

variable "allowed_model_ids" {
  description = "Liste explicite des IDs de modèles Bedrock autorisés (moindre privilège)"
  type        = list(string)
  default = [
    "amazon.nova-micro-v1:0",
    "amazon.nova-lite-v1:0",
    "anthropic.claude-3-5-haiku-20241022-v1:0",
  ]
}

variable "create_budget_alert" {
  description = "Active la création d'une alerte AWS Budgets mensuelle"
  type        = bool
  default     = true
}

variable "monthly_budget_limit_usd" {
  description = "Plafond mensuel en USD pour l'alerte AWS Budgets"
  type        = string
  default     = "5"
}

variable "budget_alert_email" {
  description = "Adresse courriel pour recevoir les alertes AWS Budgets (requis si create_budget_alert = true)"
  type        = string
  default     = ""
}
