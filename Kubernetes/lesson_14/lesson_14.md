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

