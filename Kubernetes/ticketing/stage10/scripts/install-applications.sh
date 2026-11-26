
#!/bin/bash
set -euo pipefail

ENV=${1:-dev}
NAMESPACE=${2:-$ENV}

VALUES_DIR="./environments/$ENV"

echo "================================"
echo "Installing Applications"
echo "Environment : $ENV"
echo "Namespace   : $NAMESPACE"
echo "================================"

for APP in tickets auth client expiration orders payments
do
  VALUES_FILE="$VALUES_DIR/${APP}_values.yaml"

  if [[ ! -f "$VALUES_FILE" ]]; then
    echo "ERROR: Values file not found: $VALUES_FILE"
    exit 1
  fi

  echo "Installing $APP..."

  helm upgrade --install "$APP" \
    ./helm/microservice \
    -f "$VALUES_FILE" \
    -n "$NAMESPACE" \
    --create-namespace \
    --wait \
    --timeout 5m \
    --rollback-on-failure

done

echo "All applications installed successfully!"
