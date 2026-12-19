output "iam_user_name" {
  description = "Nom de l'utilisateur IAM moindre privilège créé pour Bedrock"
  value       = aws_iam_user.bedrock_dev.name
}

output "iam_policy_arn" {
  description = "ARN de la politique IAM Bedrock moindre privilège"
  value       = aws_iam_policy.bedrock_invoke.arn
}

output "allowed_model_arns" {
  description = "ARNs des modèles fondationnels autorisés dans la région cible"
  value       = local.model_arns
}

output "budget_name" {
  description = "Nom de l'alerte AWS Budgets (null si non créée)"
  value       = length(aws_budgets_budget.monthly_cost) > 0 ? aws_budgets_budget.monthly_cost[0].name : null
}
