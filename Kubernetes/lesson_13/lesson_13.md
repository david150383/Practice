## Helm Remaining Features
Previously we checked First feature of helm `use existing helm chart for complex StatefulSet or Operator setup`

Now we will use Helm Remaining 3 more features all together.
1. Templating Engine : Instead of create multiple yaml files for configuration, create values and use.
2. Release Management : Instead of deploy code using kubectl apply, use helm install, upgrade, rollback.
3. Same applications accross different environments : deploy application on differnt environment like dev, staging and prod without managing different configurations files.

### Templating Engine
Instead of create multiple yaml files for configuration, create values and use.

#### First let's see what steps we need to follow for start our existing `stage8` application
Let's reset cluster using docker desktop, so we don't have anything in cluster.

After reset cluster, We need to run below command in same order for setup and start application in local cluster.

**Step 1:** Install the official Kubernetes NGINX Ingress Controller.
```
kubectl apply -f https://raw.githubusercontent.com/kubernetes/ingress-nginx/main/deploy/static/provider/cloud/deploy.yaml
```

**Step 2:** Create required namespaces
```
kubectl create namespace tickets-app
kubectl create namespace monitoring
```

**Step 3:** Install Mongodb Helm Chart so it will be available before services pods start
```
helm install mongo-srv \
  oci://registry-1.docker.io/cloudpirates/mongodb \
  --namespace tickets-app \
  --version 0.18.12 \
  -f mongo-values.yaml
```
**Step 4:** apply configuration files.
```
cd ticketing/stage8 

kubectl create namespace tickets-app

kubectl apply -f configmaps/
kubectl apply -f secrets/
kubectl apply -f deployments/
kubectl apply -f autoscaling/
```
**Step 5:** Make sure all pods running and ready
```
kubectl get pod -n tickets-app
```

**Step 6:** Install helm chart for prometheus
```
helm install prometheus prometheus-community/kube-prometheus-stack \
  --namespace monitoring \
  --set prometheus-node-exporter.hostRootFsMount.enabled=false
```
**Step 7:** Verify monitoring pods running.
```
kubectl get pods -n monitoring
```

**Step 8:** port forward ingress controller as in our local pc port 80 used by apache
```
kubectl port-forward -n ingress-nginx svc/ingress-nginx-controller 8082:80
```
I used port `8082` because 8080 used by prometheus metrics service.
**Step 9:** Open website and unit test
```
http://ticketing.test:8082
```

#### Let's stop application and clear cluster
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

#### Now let's create helm chart for our application
There is two option
1. create a separate helm chart for each microservice
2. create shared helm chart for all microservices

Or we can create combination of both like shared helm chart for similar and separate for different application.

**Step 1:**. Create an empty state9 folder
```
mkdir stage9
cd stage9
mkdir helm
cd helm
```
**Step 2:**. Create helm chart (it will be a shared Chart which we will use for all microservices like orders, tickets etc.)
<span style="color:blue">Run `helm create <chartneme>` command in helm empty folder for create a helm chart with name `microservice`</span>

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

1. `Chart.yaml :` 
its for describe our chart metadata like name, version etc, consider it like package.json of npm 
2. `.helmignore :` 
its like .gitignore, When we build package archive for our helm chart files to make it available for other, so it will ignore unwanted files to archive in pacakge build.
3. `Values.yaml :`
In this we define default values for chart. You can not name it to different, it should be values.yaml. Helm read it and provide all variables defined in this in Values Object which we can use in configuration files like {{ .Values.appName }}.
Values is a built in object. 

You can create custom value file like dev_values.yaml or order_values.yaml to override default values, Like set default variabels in values.yaml then add only few in custom for override. 
Values are passed into template form 3 sources
- the values.yaml file in the chart
- user supplied file passed with -f flag
- parameter passed with --set flag

There is more Built in Objects. All built in Object names start with capital letter.
- Values
- Release
- Files 

For varriable name, We can use any naming convention but standard is camelCase like appName.


4. Charts folder : its empty folder, in this we can add any dependencies.
5. templates folder : it will contain all our configuration blue print. see list below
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

**Purpose:** Defines reusable template snippets that you can use across multiple Helm templates.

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

**Is it required?** No. You can delete it if you don't use any helper templates.

##### B. `NOTES.txt`

**Purpose:** Displays helpful information after installing your Helm chart.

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
> [!NOTE]
> Instead of kubectl apply when we run `helm upgrade --install` it will create a release for that chart and everthing get created for that like pods, service whatever you added in templates. We have mongo-service, redis, nats, configmap, secret which we need only once. So we will create a shared infra chart as well.

```
cd stage9/helm
helm create shared-infrastructure
```
Above command will create a `shared-infrastructure` folder in helm folder.

##### Let's Set our kubernetes configuation files with helm chart for `shared-infrastructure`
**Step 1:** Delete everything form `templates` folder.
**Step 2:** Copy `mongo-values.yaml` file from `stage8` folder to `shared-infrastructure` folder.
**Step 3:** Copy all configMap yaml files, secret yaml files, expiration-redis-depl.yaml, nats-depl.yaml, ingress.yaml and mongo-depl.yaml into `templates` folder.
**Step 4:** Remove `namespace: tickets-app` from all templates yaml files because now namespace will automatic set by helm `Release` Object. If you want to get namespace in somewhere you can use `{{ .Release.Namespace }}`.
**Step 5:** Run below command in `stage9` folder which will install mongodb statefulSet.
```
helm upgrade --install mongo-srv \
  oci://registry-1.docker.io/cloudpirates/mongodb \
  -n dev --create-namespace \
  --version 0.18.12 \
  -f ./helm/shared-infrastructure/mongo-values.yaml
```
Above command is copy of above line number 25 command just few changes
- instead of `helm install` i used `helm upgrade --install` which do both install or update, so if its not installed then it will install otherwise upgrade, when we use just `helm upgrade` then it should installed. so in production setup normally we already have cluster setup with application running when we changed something only in one service like product service so we use only `helm upgrade` in CI/CD pipeline
- -n dev is for specify dev namespace and `--create-namespace` is for create namespace if not exists.

**Step 6:** Instead of using `kubectl apply -f https://raw.githubusercontent.com/...` for install Ingress controller, let's install it also using existing helm chart.
A. Run below command to add repo in your local so you can install it 
```
helm repo add ingress-nginx https://kubernetes.github.io/ingress-nginx
```

B. Update your repo with updated charts and search ingress contoller
```
helm repo update
helm search repo ingress-nginx/ingress-nginx --versions
```

C. Run below command to install ingress controller helm chart
```
helm upgrade --install ingress-nginx ingress-nginx/ingress-nginx -n ingress-nginx --create-namespace
```

**Step 8:** Delete everything from `values.yaml` files and insert below 
```
reditHost: expiration-redis-srv
mongoHost: mongo-srv
mongoUsername: admin
mongoPassword: mypassword
natsHost: nats-srv
ingressHost: ticketing.test
```
**Step 9:** Update all yaml files of `templates` folder to use .Values object for example see below
```
apiVersion: v1
kind: Service
metadata:
  name: {{ .Values.reditHost}}
```
For now i have created only minimum required variables. Because it will release only once, we will not use multple values yaml files for this as we have to use for microservice chart. That's why we separated it, becuase we need it only once.

**Step 10:** Run below command in `stage9` folder
```
helm upgrade --install shared-infrastructure ./helm/shared-infrastructure -n dev --create-namespace
```
**Output**
```
Release "shared-infrastructure" does not exist. Installing it now.
NAME: shared-infrastructure
LAST DEPLOYED: Wed Nov 25 17:22:31 2026
NAMESPACE: dev
STATUS: deployed
REVISION: 1
DESCRIPTION: Install complete
TEST SUITE: None
```
Here `shared-infrastructure` is release name, you can use anything like see below
```
helm upgrade --install shared-components ./helm/shared-infrastructure -n dev --create-namespace
```

##### Let's Set our kubernetes configuation files with microservice helm chart
**Step 1:** Delete everything form `templates` folder of `helm/microservice`.
**Step 2:** Create `deployment.yaml` file and copy / paste only deployment configuration from `tickets-depl.yaml`
**Step 3:** Create `service.yaml` file and copy / paste only service configuration from `tickets-depl.yaml`
**Step 4:** Create `hpa.yaml` file and copy / paste everything from `tickets-hpa.yaml`
**Step 5:** Create `vpa.yaml` file and copy / paste everything from `tickets-vpa.yaml`
**Step 6:** Create `pdb.yaml` file and copy / paste everything from `tickets-pdb.yaml`
**Step 7:** Remove everything from `values.yaml` and put below
```
appName: auth
containerConfig:
  nginx: false
replicaCount: 1
image:
  repository: ticketing-nats-auth-app
  tag: 1.2
livenessProbePath: /api/users/health/live
readinessProbePath: /api/users/health/ready

service:
  enabled: true
  port: 3000
  targetPort: 3000

autoscaling:
  hpa: 
    enabled: false
  vpa:
    enabled: false
pdb:
  enabled: false

envFrom:
  - secretRef:
      name: my-app-secret
env:
  - name: MONGO_URI
    valueFrom:
      configMapKeyRef:
        name: app-configuration
        key: MONGO_URI_AUTH
``` 
All above variables i set as per auth service `auth-depl.yaml`, Let's understand each variable : 
- service.enabled : added this because expiration don't need external clusterIP service, that's why i set it enable in default, so only for expiration we will set it false.
- autoscaling.hpa.enabled, autoscaling.vpa.enabled and pdb.enabled : for now we are working in local which have limited resource like cpu and ram, that's why we added this and will enable it only for. tickets.
- envFrom and env : each deployment have different envFrom and env or some don't have, so just copy pasted `auth-depl.yaml` envFrom and env as it is and in `deployment.yaml` will add condition too place it.

We created configMap and secret in `shared-infrastructure`, so they will accessible in this chart as well if both in same namespace, so as above `shared-infrastructure` release in dev, we will release this in dev as well.

**Step 8:** Updated `templates/deployment.yaml` file to use .Values Object. see below
```
apiVersion: apps/v1
kind: Deployment
metadata:
  name: {{ .Release.Name }}-depl
spec:
  # Omit replicas if HPA manages scaling.
  {{- if not .Values.autoscaling.hpa.enabled }}
  replicas: {{ .Values.replicaCount }}
  {{- end }}
  selector:
    matchLabels:
      app: {{ .Values.appName }}
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 1
      maxUnavailable: 0

  minReadySeconds: 10
  progressDeadlineSeconds: 600
  revisionHistoryLimit: 5

  template:
    metadata:
      labels:
        app: {{ .Values.appName }}
    spec:
      securityContext:
        runAsNonRoot: true
        runAsUser: 1000
        runAsGroup: 1000

        seccompProfile:
          type: RuntimeDefault
      
      volumes:
        - name: tmp
          emptyDir:
            sizeLimit: 100Mi

      terminationGracePeriodSeconds: 45
      
      topologySpreadConstraints:
        - maxSkew: 1
          topologyKey: kubernetes.io/hostname
          whenUnsatisfiable: DoNotSchedule
          labelSelector:
            matchLabels:
              app: {{ .Values.appName }}
              
      containers:
        - name: {{ .Values.appName }}
          image: "{{.Values.image.repository}}:{{.Values.image.tag}}"
          securityContext:
            allowPrivilegeEscalation: false
            readOnlyRootFilesystem: true
            capabilities:
              drop:
                - ALL

          volumeMounts:
            - name: tmp
              mountPath: /tmp

            {{- if .Values.containerConfig.nginx }}
            - name: tmp
              mountPath: /var/cache/nginx

            - name: tmp
              mountPath: /var/run
            {{- end }}

          resources:
            requests:
              cpu: "100m"
              memory: "128Mi"
            limits:
              cpu: "200m"
              memory: "256Mi"
          startupProbe:
            httpGet:
              path: {{.Values.livenessProbePath}}
              port: {{.Values.service.targetPort}}
            periodSeconds: 10
            timeoutSeconds: 5
            failureThreshold: 30

          livenessProbe:
            httpGet:
              path: {{.Values.livenessProbePath}}
              port: {{.Values.service.targetPort}}
            periodSeconds: 10
            timeoutSeconds: 2
            failureThreshold: 3

          readinessProbe:
            httpGet:
              path: {{.Values.readinessProbePath}}
              port: {{.Values.service.targetPort}}
            periodSeconds: 5
            timeoutSeconds: 2
            failureThreshold: 3
            successThreshold: 2
          {{- if .Values.envFrom }}
          envFrom:
            {{- toYaml .Values.envFrom | nindent 12 }}
          {{- end }}

          {{- if .Values.env }}
          env:
            {{- toYaml .Values.env | nindent 12 }}
          {{- end }}
```
- for deployment name i used `{{ .Release.Name }}` so when we run helm upgrade and pass tickets it will set it name tickets
- for replicas added condition, so if hpa enabled then no need replicas
- for concate two variable we need to use double quates see `"{{.Values.image.repository}}:{{.Values.image.tag}}"`
- for envFrom used if so if values file have this then it will plcaed otherwise no empty tag

**Step 9:** Similar to `templates/deployment.yaml` file updated `hpa.yaml, pdb.yaml, service.yaml, vpa.yaml` to use .Values Object.

**Step 10:** Run below command in `stage9` folder to check our microservice chart have any error
```
helm lint ./helm/microservice
```
**Output**
```
==> Linting ./helm/microservice
[INFO] Chart.yaml: icon is recommended

1 chart(s) linted, 0 chart(s) failed
```
As per above output there is no error.

**Step 11:** Run below command in `stage9` folder to Render templates without installing
```
helm template auth ./helm/microservice -n dev
```

**Step 12:** Run below command in `stage9` folder to Check Kubernetes manifests. It will validate your Helm-generated Kubernetes YAML against the Kubernetes API server without actually creating or updating resources.
```
helm template auth ./helm/microservice -n dev | kubectl apply --dry-run=server -f -
```
**Output**
```
service/auth-srv created (server dry run)
deployment.apps/auth-depl created (server dry run)
```
**Step 13:** Run below command in `stage9` folder to create all components for auth service as per variable settings, as default values.yaml file is for auth so we are not passing it as default automatic pick
```
helm upgrade --install auth ./helm/microservice -n dev --create-namespace
```
**Output**
```
Release "auth" does not exist. Installing it now.
NAME: auth
LAST DEPLOYED: Wed Nov 25 17:40:50 2026
NAMESPACE: dev
STATUS: deployed
REVISION: 1
DESCRIPTION: Install complete
TEST SUITE: None
```

##### Let's use microservice helm chart for other remaining services as well
**Step 1:** Create `tickets_values.yaml` file in `microservice` folder with below variables
```
appName: tickets
replicaCount: 1
image:
  repository: ticketing-nats-tickets-app
  tag: 1.2
livenessProbePath: /api/tickets/health/live
readinessProbePath: /api/tickets/health/ready

service:
  targetPort: 3001

autoscaling:
  hpa: 
    enabled: true
  vpa:
    enabled: false
pdb:
  enabled: true

envFrom:
  - configMapRef:
      name: nats-configuration
  - secretRef:
      name: my-app-secret
env:
  - name: NATS_CLIENT_ID
    valueFrom:
      fieldRef:
        fieldPath: metadata.name
  - name: MONGO_URI
    valueFrom:
      configMapKeyRef:
        name: app-configuration
        key: MONGO_URI_TICKETS
```
**Step 2:** Run below command in `stage9` folder to create all components for tickets service.
```
helm upgrade --install tickets ./helm/microservice -f ./helm/microservice/tickets_values.yaml -n dev 
```
Above command is same as above Step 13 only change it we pass `tickets` as release name and override default Values Object using tickets_values.yaml. Also not used `--create-namespace` because dev namespace already exists as we run above Step 13 command.

**Output**
```
Release "tickets" does not exist. Installing it now.
NAME: tickets
LAST DEPLOYED: Wed Nov 25 18:23:38 2026
NAMESPACE: dev
STATUS: deployed
REVISION: 1
DESCRIPTION: Install complete
TEST SUITE: None
```

**Step 3:** Create `payments_values.yaml` file in `microservice` folder with below variables
```
appName: payments
replicaCount: 1
image:
  repository: ticketing-nats-payments-app
  tag: 1.2
livenessProbePath: /api/payments/health/live
readinessProbePath: /api/payments/health/ready

service:
  targetPort: 3002

envFrom:
  - configMapRef:
      name: nats-configuration
  - secretRef:
      name: my-app-secret
  - secretRef:
      name: my-stripe-secret
env:
  - name: NATS_CLIENT_ID
    valueFrom:
      fieldRef:
        fieldPath: metadata.name
  - name: MONGO_URI
    valueFrom:
      configMapKeyRef:
        name: app-configuration
        key: MONGO_URI_PAYMENTS
```

**Step 4:** Run below command in `stage9` folder to create all components for payments service.
```
helm upgrade --install payments ./helm/microservice -f ./helm/microservice/payments_values.yaml -n dev 
```
**Step 5:** Create `orders_values.yaml` file in `microservice` folder with below variables
```
appName: orders
replicaCount: 1
image:
  repository: ticketing-nats-orders-app
  tag: 1.2
livenessProbePath: /api/orders/health/live
readinessProbePath: /api/orders/health/ready

service:
  targetPort: 3003

envFrom:
  - configMapRef:
      name: nats-configuration
  - secretRef:
      name: my-app-secret
env:
  - name: NATS_CLIENT_ID
    valueFrom:
      fieldRef:
        fieldPath: metadata.name  
  - name: MONGO_URI
    valueFrom:
      configMapKeyRef:
        name: app-configuration
        key: MONGO_URI_ORDERS
```

**Step 6:** Run below command in `stage9` folder to create all components for orders service.
```
helm upgrade --install orders ./helm/microservice -f ./helm/microservice/orders_values.yaml -n dev 
```

**Step 7:** Create `expiration_values.yaml` file in `microservice` folder with below variables
```
appName: expiration
replicaCount: 1
image:
  repository: ticketing-nats-expiration-app
  tag: 1.2
livenessProbePath: /api/expiration/health/live
readinessProbePath: /api/expiration/health/ready

service:
  enabled: false
  targetPort: 3004

envFrom:
  - configMapRef:
      name: nats-configuration
  - secretRef:
      name: my-app-secret
env:
  - name: NATS_CLIENT_ID
    valueFrom:
      fieldRef:
        fieldPath: metadata.name  
  - name: MONGO_URI
    valueFrom:
      configMapKeyRef:
        name: app-configuration
        key: MONGO_URI_ORDERS
```

**Step 8:** Run below command in `stage9` folder to create all components for expiration service.
```
helm upgrade --install expiration ./helm/microservice -f ./helm/microservice/expiration_values.yaml -n dev 
```

**Step 9:** Create `client_values.yaml` file in `microservice` folder with below variables
```
appName: client
containerConfig:
  nginx: true
replicaCount: 1
image:
  repository: ticketing-nats-client-app
  tag: 1.2
livenessProbePath: /health
readinessProbePath: /health

service:
  port: 80
  targetPort: 80

envFrom: []
env: []
```

**Step 10:** Run below command in `stage9` folder to create all components for client service.
```
helm upgrade --install client ./helm/microservice -f ./helm/microservice/client_values.yaml -n dev 
```

##### Let's test our application
**Step 1:** First make sure all components working fine
```
kubectl get all -n dev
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

#### Let's stop application and clear cluster
Now instead of uninstall all one by one we can just delete namespace and everything from that namaspace will remove.
```
kubectl delete namespace dev
kubectl delete namespace ingress-nginx
```

Now we don't need to run below commands for clear as above namespace delete cleared everthing in that namespace.
```
helm uninstall shared-infrastructure -n dev
helm uninstall tickets -n dev
helm uninstall auth -n dev
helm uninstall client -n dev
helm uninstall expiration -n dev
helm uninstall orders -n dev
helm uninstall payments -n dev
helm uninstall mongo-srv -n dev
helm uninstall ingress-nginx -n ingress-nginx
```

#### Let's See how we can restart our application
run below commands in stage9 folder.
```
helm upgrade --install mongo-srv \
  oci://registry-1.docker.io/cloudpirates/mongodb \
  -n dev --create-namespace \
  --version 0.18.12 \
  -f ./helm/shared-infrastructure/mongo-values.yaml

helm upgrade --install ingress-nginx ingress-nginx/ingress-nginx -n ingress-nginx --create-namespace
helm upgrade --install shared-infrastructure ./helm/shared-infrastructure -n dev --create-namespace

helm upgrade --install auth ./helm/microservice -n dev --create-namespace
helm upgrade --install tickets ./helm/microservice -f ./helm/microservice/tickets_values.yaml -n dev 
helm upgrade --install payments ./helm/microservice -f ./helm/microservice/payments_values.yaml -n dev 
helm upgrade --install orders ./helm/microservice -f ./helm/microservice/orders_values.yaml -n dev 
helm upgrade --install expiration ./helm/microservice -f ./helm/microservice/expiration_values.yaml -n dev 
helm upgrade --install client ./helm/microservice -f ./helm/microservice/client_values.yaml -n dev 
  ```

> [!NOTE]
> You may notice, We did not installed prometheus because we did not using it much right now, but if you want, its simiple as before just run helm command as before.

**You may think previously we are running just `kubectl apply -f .` for all deployment, now need to run helm command multiple times for each microservice**
In production CI/CD, each microservice have its own CI/CD pipleline. Each service can have different git repo or different folder. In case of single repo with different folder we use path based CI/CD pipeline, so if changed in orders than only orders docker image will build, push and helm command execute on EKS.

So initial shared-infa, mongo, ingress need only once when setup cluster.

### Release Management 
Instead of deploy code using kubectl apply, use helm install, upgrade, rollback.

You may notice when we run helm install or upgrade command it show a message `Release "shared-infrastructure" does not exist. Installing it now.`

In Helm, a Release is an installed instance of a Helm chart inside a Kubernetes cluster.

#### How to manage releases
**List all releases:**
```
helm list -A
```
Above command will show all releases in all nemaspaces.
**Output**
```
NAME                    NAMESPACE       REVISION        UPDATED                                 STATUS          CHART                        APP VERSION
auth                    dev             1               2026-11-26 08:00:53.514748 +0530 IST    deployed        microservice-0.1.0           1.16.0     
client                  dev             1               2026-11-26 08:01:50.644662 +0530 IST    deployed        microservice-0.1.0           1.16.0     
expiration              dev             1               2026-11-26 08:01:31.106243 +0530 IST    deployed        microservice-0.1.0           1.16.0     
ingress-nginx           ingress-nginx   1               2026-11-26 07:56:52.846237 +0530 IST    deployed        ingress-nginx-4.15.1         1.15.1     
mongo-srv               dev             1               2026-11-26 07:56:36.923573 +0530 IST    deployed        mongodb-0.18.12              8.3.8      
orders                  dev             1               2026-11-26 08:01:24.129904 +0530 IST    deployed        microservice-0.1.0           1.16.0     
payments                dev             1               2026-11-26 08:01:12.345733 +0530 IST    deployed        microservice-0.1.0           1.16.0     
shared-infrastructure   dev             1               2026-11-26 07:58:46.198489 +0530 IST    deployed        shared-infrastructure-0.1.0  1.16.0     
tickets                 dev             1               2026-11-26 08:01:04.569496 +0530 IST    deployed        microservice-0.1.0           1.16.0  
```

If you execute simple `helm list` you may get nothing because right now we have nothing in `default` namespace

**List releases in dev:**
```
helm list -n dev
```
**Output**
```
NAME                    NAMESPACE       REVISION        UPDATED                                 STATUS          CHART                           APP VERSION
auth                    dev             1               2026-11-26 08:00:53.514748 +0530 IST    deployed        microservice-0.1.0              1.16.0     
client                  dev             1               2026-11-26 08:01:50.644662 +0530 IST    deployed        microservice-0.1.0              1.16.0     
expiration              dev             1               2026-11-26 08:01:31.106243 +0530 IST    deployed        microservice-0.1.0              1.16.0     
mongo-srv               dev             1               2026-11-26 07:56:36.923573 +0530 IST    deployed        mongodb-0.18.12                 8.3.8      
orders                  dev             1               2026-11-26 08:01:24.129904 +0530 IST    deployed        microservice-0.1.0              1.16.0     
payments                dev             1               2026-11-26 08:01:12.345733 +0530 IST    deployed        microservice-0.1.0              1.16.0     
shared-infrastructure   dev             1               2026-11-26 07:58:46.198489 +0530 IST    deployed        shared-infrastructure-0.1.0     1.16.0     
tickets                 dev             1               2026-11-26 08:01:04.569496 +0530 IST    deployed        microservice-0.1.0              1.16.0   
```

**Check release details**
```
helm status tickets -n dev
```
It will show all kubenetes components and their details.

**See resources belonging to a release:**
```
helm get manifest tickets -n dev
```
Above command will show all yaml files related to tickets like hpa, deployment, service and pdb.

**Check revision history**
```
helm history client -n dev
```
**Output**
```
REVISION        UPDATED                         STATUS          CHART                   APP VERSION     DESCRIPTION     
1               Thu Nov 26 08:01:50 2026        deployed        microservice-0.1.0      1.16.0          Install complete
```
Above you can see Revision is 1, because we did not used upgrade command after initial install. Let's update something in client react app, rebuild image and upgrade



#### For Now we are doing it manually but in CI/CD it will be automatic.
**Step 1:** Update `RND-repo/ticketing microservices/ticketing-jwt-nats-k8/client/src/components/NavBar.jsx`
Just change Heading from `My Ticketing App` to `My Ticketing App 1.3`

**Step 2:** Build image. Run below command in client folder
``` 
docker build -f Dockerfile_prod -t ticketing-nats-client-app:1.3 .
```

**Step 3:** Update image tag in `stage9/microservice/client_values.yaml` file
Just change tag from `tag: 1.2` to `tag: 1.3`

**Step 4:** Deploy our changes in cluster
Run below command in stage9 folder.
```
helm upgrade --install client ./helm/microservice -f ./helm/microservice/client_values.yaml -n dev
```
After few seconds when you open website `http://ticketing.test:8082`, it will show updated heading, So here we deployed code without any delay. its called rolling update deployment 
Kubernetes gradually replaces old Pods with new Pods, according to the Deployment's rolling update strategy.

**Check revision history**
```
helm history client -n dev
```
**Output**
```
REVISION        UPDATED                         STATUS          CHART                   APP VERSION     DESCRIPTION     
1               Thu Nov 26 08:01:50 2026        superseded      microservice-0.1.0      1.16.0          Install complete
2               Thu Nov 26 08:29:49 2026        deployed        microservice-0.1.0      1.16.0          Upgrade complete
```
**Check release details**
```
helm status client -n dev
```
**Output**
```
NAME: client
LAST DEPLOYED: Thu Nov 26 08:29:49 2026
NAMESPACE: dev
STATUS: deployed
REVISION: 2
DESCRIPTION: Upgrade complete
......
```
Now you can see above **Revision 2 is currently deployed and running**

In case of you found some error in your current deployment, you can run rollback
**Rollback to the previous revision automatically**
```
helm rollback client 0 -n dev
```
**Output**
```
Rollback was a success! Happy Helming!
```
Revision 0 means the previous release revision.

After few seconds when you open website `http://ticketing.test:8082`, it will show previous heading,

**Rollback to a specific revision**
For example, rollback from revision 6 to revision 2:
```
helm rollback tickets 2 -n dev
```

> [!NOTE]
> Make sure Docker image must still exist in the container registry when you perform a Helm rollback. This is an important consideration for production deployments. For example you rollback from 6 to 2 but image tag used in revison 2 it deleted.

Also make sure you are using correct namespace, For example you have dev, staging and prod. It will not happen in live, because we will use CI/CD. but if running manually then make sure to select prolect kubernetes cluster, context and namespace.

When we run Helm command in background it run kubectl commands.

## Helm vs kubectl command comparison

| Helm command | Closest kubectl equivalent |
| --- | --- |
| `helm install` | `kubectl apply -f` |
| `helm upgrade` | `kubectl apply -f` |
| `helm upgrade --install` | `kubectl apply -f` |
| `helm uninstall` | `kubectl delete -f` |
| `helm rollback` | No direct equivalent |
| `helm list` | No direct equivalent |
| `helm status` | `kubectl get all` (partial) |
| `helm get manifest` | View applied YAML |
| `helm history` | No direct equivalent |
| `helm template` | Generate YAML without deploying |


