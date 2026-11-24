## Helm Remaining Features
Previously we checked First feature of helm `use existing helm chart for complex StatefulSet or Operator setup`

Now we will use Helm Remaining 3 more features all together.
1. Templating Engine : Instead of create multiple yaml files for configuration, create values and use.
2. Release Management : Instead of deploy code using kubectl apply, use helm install, upgrade, rollback.
3. Same applications accross different environments : deploy application on differnt environment like dev, staging and prod without managing different configurations files.

### First let's see what steps we need to follow for start our existing `stage8` application
Let's reset cluster using docker desktop, so we don't have anything in cluster.

We need to run below command in same order.

#### 1. Install the official Kubernetes NGINX Ingress Controller.
```
kubectl apply -f https://raw.githubusercontent.com/kubernetes/ingress-nginx/main/deploy/static/provider/cloud/deploy.yaml
```

#### 2. Create required namespaces
```
kubectl create namespace tickets-app
kubectl create namespace monitoring
```

#### 3. Install Mongodb Helm Chart so it will be available before services pods start
```
helm install mongo-srv \
  oci://registry-1.docker.io/cloudpirates/mongodb \
  --namespace tickets-app \
  --version 0.18.12 \
  -f mongo-values.yaml
```
#### 4. apply configuration files.
```
cd ticketing/stage8 

kubectl create namespace tickets-app

kubectl apply -f configmaps/
kubectl apply -f secrets/
kubectl apply -f deployments/
kubectl apply -f autoscaling/
```
#### 5. Make sure all pods running and ready
```
kubectl get pod -n tickets-app
```

#### 6. Install helm chart for prometheus
```
helm install prometheus prometheus-community/kube-prometheus-stack \
  --namespace monitoring \
  --set prometheus-node-exporter.hostRootFsMount.enabled=false
```
#### 7. Verify monitoring pods running.
```
kubectl get pods -n monitoring
```

#### 8. port forward ingress controller as in our local pc port 80 used by apache
```
kubectl port-forward -n ingress-nginx svc/ingress-nginx-controller 8082:80
```
I used port `8082` because 8080 used by prometheus metrics service.
#### 9. Open website and unit test
```
http://ticketing.test:8082
```

### Let's stop application and clear cluster
 ```
kubectl delete -f deployments/
kubectl delete -f autoscaling/
kubectl delete -f secrets/
kubectl delete -f configmaps/

helm uninstall mongo-srv --namespace tickets-app
helm uninstall prometheus --namespace monitoring
kubectl delete namespace monitoring
kubectl delete namespace tickets-app

kubectl delete -f https://raw.githubusercontent.com/kubernetes/ingress-nginx/main/deploy/static/provider/cloud/deploy.yaml
```

### Now let's create helm chart for our application
There is two option
1. create a separate helm chart for each microservice
2. create shared helm chart for all microservices

Or we can create combination of both like shared helm chart for similar and separate for different application.

#### 1. Create an empty state9 folder
```
mkdir stage9
cd stage9
```

#### 2. Create helm chart
<span style="color:blue">Run `helm create <chartneme>` command in stage9 empty folder for create a helm chart with name `microservice`</span>

```
helm create microservice
```
**Output**
```
Creating microservice
```
Above command will create following files
```
microservice/
│
├── charts/
└── templates/
├── .helmignore
├── Chart.yaml
├── values.yaml
```

1. Chart.yaml : its for describe our chart metadata like name, version etc, consider it like package.json of npm 
2. .helmignore : its like .gitignore, When we build package archive for our helm chart files to make it available for other, so it will ignore unwanted files to archive in pacakge build.
3. Values.yaml : In this we define default values for chart.
3. Charts folder : its empty folder, in this we can add any dependencies.
4. templates folder : it will contain all our configuration blue print. see list below
- _helpers.tpl
- deployment.yaml 
- hpa.yaml
- httproute.yaml
- ingress.yqml
- NOTES.txt
- service.yaml
- serviceaccount.yaml

By the name you can understand for what that file provided, like deployment.yaml provided for `Deployment` but its not required to name them same like this all depends on file configuration like file name is deployment.yaml but in configuration kind is `ConfigMap`. So you can name it anything you want like `my-deployment.yaml`.

Here important to understand two files `_helpers.tpl` and `NOTES.txt`. Its not required to keep them you can delete both if you don't want.

Let's understand each one.

##### A. `_helpers.tpl`

Purpose: Defines reusable template snippets that you can use across multiple Helm templates.

For example, you can define a common application name:

```yaml
{{- define "mychart.name" -}}
{{- .Chart.Name | trunc 63 | trimSuffix "-" }}
{{- end }}
```

Then reuse it in `deployment.yaml`:

```yaml
metadata:
  name: {{ include "mychart.name" . }}
```

Benefits:

- Avoids repeating template logic.
- Helps maintain consistent resource names and labels.
- Makes your Helm templates cleaner.

Is it required? No. You can delete it if you don't use any helper templates.

##### B. `NOTES.txt`

Purpose: Displays helpful information after installing your Helm chart.

For example:

```text
1. Get the application URL by running:

   kubectl get svc -n {{ .Release.Namespace }}

2. Check application pods:

   kubectl get pods -n {{ .Release.Namespace }}
```

When you install your chart:

```bash
helm install myapp ./mychart
```

Helm displays the contents of `NOTES.txt` after installation.

Example output:

```text
1. Get the application URL by running:

   kubectl get svc -n default

2. Check application pods:

   kubectl get pods -n default
```





