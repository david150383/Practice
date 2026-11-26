
#!/bin/bash
set -e

echo "Configuring Helm repositories..."
helm repo add ingress-nginx https://kubernetes.github.io/ingress-nginx
helm repo update
echo "Helm repositories configured!"
