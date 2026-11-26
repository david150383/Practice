## Helm Remaining Features
Now only one feature remaining to discover
### Same applications accross different environments
deploy application on differnt environment like dev, staging and prod without managing different configurations files.

#### Let's stop application and clear cluster
Instead of uninstall all one by one we can just delete namespace and everything from that namaspace will remove.
```
kubectl delete namespace dev
kubectl delete namespace ingress-nginx
```

> [!NOTE]
> I have copied stage9 project all files and folder into stage10 and will change them now for improvements

#### Let's setup dev, staging and prod environments
**Step 1:** Create `environments` folder in stage10 folder.
**Step 2:** Create `dev, staging, prod` folders in `environments` folder.
**Step 3:** Move `client_values.yaml, expiration_values.yaml, orders_values.yaml, payments_values.yaml, tickets_values.yaml` files in `environments/dev`
**Step 4:** For `auth` we did not created values yaml because default `values.yaml` have all variables as per auth service, but for now let's copy this as well in `environments/dev` and rename `auth_values.yaml`
**Step 5:** Now copy all `dev` folder files into `staging, prod` folders as well. So now we have three environment.

#### Environment-specific values
Now as all `dev, staging, prod` have their own values, you can change as per requirement, like in prod you may need hpa, pdb, vpa for all deployments, different resource limit etc. for now we are not updading anything, you can see its now just a values file change.

#### Let's see how we can deploy application on different namespace

run below commands in stage10 folder for deploy in staging namespace.
```
helm upgrade --install mongo-srv \
  oci://registry-1.docker.io/cloudpirates/mongodb \
  -n staging --create-namespace \
  --version 0.18.12 \
  -f ./helm/shared-infrastructure/mongo-values.yaml

helm upgrade --install ingress-nginx ingress-nginx/ingress-nginx -n ingress-nginx --create-namespace

helm upgrade --install shared-infrastructure ./helm/shared-infrastructure -n staging
helm upgrade --install auth ./helm/microservice -f ./environments/staging/auth_values.yaml -n staging
helm upgrade --install tickets ./helm/microservice -f ./environments/staging/tickets_values.yaml -n staging 
helm upgrade --install payments ./helm/microservice -f ./environments/staging/payments_values.yaml -n staging 
helm upgrade --install orders ./helm/microservice -f ./environments/staging/orders_values.yaml -n staging 
helm upgrade --install expiration ./helm/microservice -f ./environments/staging/expiration_values.yaml -n staging 
helm upgrade --install client ./helm/microservice -f ./environments/staging/client_values.yaml -n staging
```

##### Let's test our application
**Step 1:** First make sure all components working fine
```
kubectl get all -n staging
```

**Step 2:** port forward ingress controller as in our local pc port 80 used by apache
```
kubectl port-forward -n ingress-nginx svc/ingress-nginx-controller 8082:80
```
I used port `8082` because 8080 used by prometheus metrics service.
**Step 3:** Open website and unit test
```
http://ticketing.test:8082
```

So now you can see for different environment we just need to pass specific values file, desire namespace if same cluster otherwise we can use default namespace as well if only one application in cluster.

#### Let's see how we can automate this for our local, so instead of running lots of command run bash file
Uninstall everything from staging namaspace.
```
kubectl delete namespace staging
kubectl delete namespace ingress-nginx
```

**Step 1:** Create `scripts` folder in stage10 folder.
**Step 2:** Create `setup-helm.sh` file in `scripts` folder with below code.
```
#!/bin/bash
set -e

echo "Configuring Helm repositories..."
helm repo add ingress-nginx https://kubernetes.github.io/ingress-nginx
helm repo update
echo "Helm repositories configured!"
```
We created `setup-helm.sh` file in case we run commands in a new pc/machiene where previously we did not added repo. You may think why not added mongo repo ? 
Because for MongoDB, we're using an OCI registry. OCI charts are referenced directly through their registry URL.

**Step 3:** Create `install-infrastructure.sh` file in `scripts` folder with below code.
```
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
```

In above script i have added two parameters `Namespace and host url'. Also set default value if not pass anything. So first param will be namespace and second will be url, for each envrionment we have different domain name or url, so we need to set in ingress service.

**Step 4:** Create `install-applications.sh` file in `scripts` folder with below code.
```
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
```

**Step 5:** Create `cleanup.sh` file in `scripts` folder with below code.
```
set -e

NAMESPACE=${1:-dev}

echo "Clear namespace: $NAMESPACE"
kubectl delete namespace "$NAMESPACE"
```

#### Let's deploy application on staging env
**Step 1:** In stage10 folder run below command
```
bash ./scripts/setup-helm.sh
```
**Output**
```
Configuring Helm repositories...
"ingress-nginx" already exists with the same configuration, skipping
Hang tight while we grab the latest from your chart repositories...
...Successfully got an update from the "ingress-nginx" chart repository
...Successfully got an update from the "mongodb" chart repository
...Successfully got an update from the "prometheus-community" chart repository
Update Complete. ⎈Happy Helming!⎈
Helm repositories configured!
```

**Step 2:** Run below command for ingress controller, we can create sh file for this as well, but its only one line so we can execute direct and its required only once in cluster, All 3 env (dev, staging, prod) can use same if in same cluster. We have separate ingress service in shared infra for different url.
```
helm upgrade --install ingress-nginx ingress-nginx/ingress-nginx -n ingress-nginx --create-namespace
```
**Step 3:** In stage10 folder run below command
```
bash ./scripts/install-infrastructure.sh staging ticketing.test
```
**Output**
```
================================
Installing Infrastructure
Namespace    : staging
Ingress Host : ticketing.test
================================
Release "mongo-srv" does not exist. Installing it now.
Pulled: registry-1.docker.io/cloudpirates/mongodb:0.18.12
Digest: sha256:fd80547d06709d3a3a59e60048a98eb6c9179081b8322e8c4bfef05442ac5aa8
I1126 11:40:36.038235   70038 warnings.go:107] "Warning: spec.SessionAffinity is ignored for headless services"
NAME: mongo-srv
LAST DEPLOYED: Thu Nov 26 11:40:35 2026
NAMESPACE: staging
STATUS: deployed
REVISION: 1
DESCRIPTION: Install complete
TEST SUITE: None
Release "shared-infrastructure" does not exist. Installing it now.
NAME: shared-infrastructure
LAST DEPLOYED: Thu Nov 26 11:40:36 2026
NAMESPACE: staging
STATUS: deployed
REVISION: 1
DESCRIPTION: Install complete
TEST SUITE: None
Infrastructure installation completed!
```

**Step 4:** In stage10 folder run below command
```
bash ./scripts/install-applications.sh staging
```
**Output**
```
================================
Installing Applications
Environment : staging
Namespace   : staging
================================
Installing tickets...
Release "tickets" does not exist. Installing it now.
NAME: tickets
LAST DEPLOYED: Thu Nov 26 11:51:37 2026
NAMESPACE: staging
STATUS: deployed
REVISION: 1
DESCRIPTION: Install complete
TEST SUITE: None
Installing auth...
Release "auth" does not exist. Installing it now.
NAME: auth
LAST DEPLOYED: Thu Nov 26 11:52:15 2026
NAMESPACE: staging
STATUS: deployed
REVISION: 1
DESCRIPTION: Install complete
TEST SUITE: None
Installing client...
Release "client" does not exist. Installing it now.
NAME: client
LAST DEPLOYED: Thu Nov 26 11:52:50 2026
NAMESPACE: staging
STATUS: deployed
REVISION: 1
DESCRIPTION: Install complete
TEST SUITE: None
Installing expiration...
Release "expiration" does not exist. Installing it now.
NAME: expiration
LAST DEPLOYED: Thu Nov 26 11:53:16 2026
NAMESPACE: staging
STATUS: deployed
REVISION: 1
DESCRIPTION: Install complete
TEST SUITE: None
Installing orders...
Release "orders" does not exist. Installing it now.
NAME: orders
LAST DEPLOYED: Thu Nov 26 11:53:45 2026
NAMESPACE: staging
STATUS: deployed
REVISION: 1
DESCRIPTION: Install complete
TEST SUITE: None
Installing payments...
Release "payments" does not exist. Installing it now.
NAME: payments
LAST DEPLOYED: Thu Nov 26 11:54:28 2026
NAMESPACE: staging
STATUS: deployed
REVISION: 1
DESCRIPTION: Install complete
TEST SUITE: None
All applications installed successfully!
```

##### Let's test our application
**Step 1:** First make sure all components working fine
```
kubectl get all -n staging
```

**Step 2:** port forward ingress controller as in our local pc port 80 used by apache
```
kubectl port-forward -n ingress-nginx svc/ingress-nginx-controller 8082:80
```
I used port `8082` because 8080 used by prometheus metrics service.
**Step 3:** Open website and unit test
```
http://ticketing.test:8082
```

#### After test done clear cluster
In stage10 folder run below command
```
bash ./scripts/cleanup.sh staging
```