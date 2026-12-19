#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF'
Usage: ./cleanup.sh [--terraform | --cdk]

Supprime proprement les ressources déployées pour l'Épisode 1 AWS Bedrock.

Options:
  --terraform   Exécute 'terraform destroy' dans ./terraform
  --cdk         Exécute 'cdk destroy' dans ./cdk
  -h, --help    Affiche cette aide
EOF
}

if [[ $# -ne 1 ]]; then
  usage
  exit 1
fi

MODE="$1"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

case "$MODE" in
  --terraform)
    TARGET_DESC="les ressources Terraform (./terraform)"
    ;;
  --cdk)
    TARGET_DESC="la stack AWS CDK (./cdk)"
    ;;
  -h|--help)
    usage
    exit 0
    ;;
  *)
    echo "Option inconnue : $MODE" >&2
    usage
    exit 1
    ;;
esac

echo "============================================================"
echo "  Nettoyage — ifelsefu AWS Bedrock Épisode 1"
echo "============================================================"
echo "Tu es sur le point de supprimer : $TARGET_DESC"
read -r -p "Confirmer la suppression ? (oui/non) : " CONFIRM

if [[ "$CONFIRM" != "oui" ]]; then
  echo "Annulé. Aucune ressource n'a été supprimée."
  exit 0
fi

if [[ "$MODE" == "--terraform" ]]; then
  cd "$SCRIPT_DIR/terraform"
  terraform destroy
elif [[ "$MODE" == "--cdk" ]]; then
  cd "$SCRIPT_DIR/cdk"
  cdk destroy
fi

echo "Nettoyage terminé !"
