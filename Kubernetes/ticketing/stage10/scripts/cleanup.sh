set -e

NAMESPACE=${1:-dev}

echo "Clear namespace: $NAMESPACE"
kubectl delete namespace "$NAMESPACE"