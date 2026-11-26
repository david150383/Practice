
#!/bin/bash
set -euo pipefail

NAMESPACE=${1:-dev}
INGRESS_HOST=${2:-ticketing.test}

echo "================================"
echo "Installing Infrastructure"
echo "Namespace    : $NAMESPACE"
echo "Ingress Host : $INGRESS_HOST"
echo "================================"

# Install MongoDB
helm upgrade --install mongo-srv \
  oci://registry-1.docker.io/cloudpirates/mongodb \
  -n "$NAMESPACE" \
  --create-namespace \
  --version 0.18.12 \
  -f ./helm/shared-infrastructure/mongo-values.yaml

# Install shared infrastructure
helm upgrade --install shared-infrastructure ./helm/shared-infrastructure -n "$NAMESPACE" --set ingressHost="$INGRESS_HOST"

echo "Infrastructure installation completed!"
