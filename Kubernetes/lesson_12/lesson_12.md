## Kubernetes Operator
A Kubernetes Operator is a software component that automates the deployment, management, monitoring, and maintenance of an application inside Kubernetes.

It uses Kubernetes APIs to understand what you want and continuously works to make the actual system match your desired configuration.

You can consider Operator something top of statefulSet. So as its for statefulSet we will not use is for stateless application, so our node js, python or react pods are stateless and we use deployment for these.

### Real-world example: Database Operator
Suppose you want to run a PostgreSQL database.

#### Without an Operator, you might manually:
- Create a StatefulSet.
- Configure storage.
- Configure database credentials.
- Manage backups.
- Perform upgrades.
- Recover from failures.

#### With a PostgreSQL Operator, you can simply declare some configuration
The Operator reads this configuration and creates or manages the necessary Kubernetes resources.

### Who create Operator
There is already Operator created by community for different needs, like mysql, PostgreSQL, Promethheus
You can search and get Operator as below
1. Operator Hub website : https://operatorhub.io/
2. GitHub pages
3. Other Community URls

You can also create your own Operator using Operator SDK if you want.

### Setup Prometheus Monitoring using Operator
There is three ways to do that:
1. Setup your self by createing all configuration files for stateful set, configmap, secret etc. Then execute all configuration in right order because of the dependencies. **This is inefficient and require lots of effort.**
2. Using Operator. For this you need to find a Operator for Prometheus, deploy in cluster using configuration files.
3. Using Helm Chart deploy operator. Prometheus Operator also have a Helm Chart which we can use, **its most efficient**

We will use Option 3 which is most efficient. Helm will do initial setup and then Operator will manage setup.
#### Step 1. Search for `prometheus-community helm chart` in search engine
You will get this url
```
https://prometheus-community.github.io/helm-charts/
```
This url contain all steps, which we are doing, maybe in future steps or repo change.

#### Step 2. Add the Prometheus Helm repository to your kubenetes cluster
```
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
```
Update the Helm repository:
```
helm repo update
```

#### Step 3. Search for the Prometheus chart
```
helm search repo prometheus-community/kube-prometheus-stack
```

#### 4. Create a monitoring namespace
```
kubectl create namespace monitoring
```

#### 5. Install Prometheus Operator using Helm into `monitoring namespace`
```
helm install prometheus prometheus-community/kube-prometheus-stack --namespace monitoring
```
That's it! Helm will install the complete monitoring stack, including Prometheus Operator.

The release name is prometheus, and the chart name is kube-prometheus-stack.

You can also pin a specific chart version for reproducible deployments using --version.

#### 6. Verify the installation
Check Helm release:
```
helm list -n monitoring
```
**Output**
```
NAME            NAMESPACE       REVISION        UPDATED                                 STATUS          CHART                         APP VERSION
prometheus      monitoring      1               2026-11-21 18:24:02.552973 +0530 IST    deployed        kube-prometheus-stack-93.6.1  v0.95.2    
```
Check pods created in monitoring namespace:

```
kubectl get pods -n monitoring
```
**Output**
```
NAME                                                     READY   STATUS             RESTARTS        AGE
alertmanager-prometheus-kube-prometheus-alertmanager-0   0/2     PodInitializing    0               7m33s
prometheus-grafana-7db9c89df7-tws2f                      2/3     Running            0               9m36s
prometheus-kube-prometheus-operator-d7ddf84fb-z8ggk      1/1     Running            0               9m37s
prometheus-kube-state-metrics-6cdcfbc944-2hns8           1/1     Running            1 (3m59s ago)   9m36s
prometheus-prometheus-kube-prometheus-prometheus-0       0/2     PodInitializing    0               7m29s
prometheus-prometheus-node-exporter-ch4st                0/1     CrashLoopBackOff   6 (76s ago)     9m37s
```
As per above output `node-exporter` have some problem when you run below command to see termination reason
```
kubectl get pod prometheus-prometheus-node-exporter-ch4st \
  -n monitoring \
  -o jsonpath='{.status.containerStatuses[*].lastState}'
```
you will get issue
```
{"terminated":{"containerID":"docker://8ed0ef153203582949d5aeaf77c3c8a13f232bb95d1f2e9a216838c50e96be94","exitCode":128,"finishedAt":"2026-11-21T13:00:41Z","message":"path / is mounted on / but it is not a shared or slave mount","reason":"ContainerCannotRun","startedAt":"2026-11-21T13:00:41Z"}}%   
```

As we are running Kubernetes using Docker Desktop on macOS, and Node Exporter is failing because of a mount propagation issue.

##### Why is this happening?

Node Exporter needs access to host-level filesystem information to collect Linux system metrics.

The kube-prometheus-stack chart configures Node Exporter with host filesystem mounts and mount propagation.

However, Docker Desktop runs Kubernetes inside a Linux VM. Its host filesystem mounts do not necessarily support the shared mount propagation expected by Node Exporter.

This is why the Node Exporter container cannot start.

Your Prometheus Operator is not broken. We just need to adjust Node Exporter for your local development environment.

#####  Fix: Disable Node Exporter's host root filesystem mount
Run
```
helm upgrade prometheus prometheus-community/kube-prometheus-stack \
  --namespace monitoring \
  --reuse-values \
  --set prometheus-node-exporter.hostRootFsMount.enabled=false
```
**Important:** The value is prometheus-node-exporter.hostRootFsMount.enabled, not nodeExporter.hostRootFsMount.enabled

##### Restart and verify Node Exporter
```
kubectl rollout status daemonset/prometheus-prometheus-node-exporter -n monitoring
```
Verify pods
```
kubectl get pods -n monitoring
```
**Output**
```
NAME                                                     READY   STATUS    RESTARTS      AGE
alertmanager-prometheus-kube-prometheus-alertmanager-0   2/2     Running   0             45m
prometheus-grafana-54fd5d6c47-qkh6c                      3/3     Running   1 (21m ago)   25m
prometheus-kube-prometheus-operator-d7ddf84fb-z8ggk      1/1     Running   1 (20m ago)   47m
prometheus-kube-state-metrics-6cdcfbc944-2hns8           1/1     Running   5 (19m ago)   47m
prometheus-prometheus-kube-prometheus-prometheus-0       2/2     Running   0             45m
prometheus-prometheus-node-exporter-2bzjm                1/1     Running   0             25m
```

##### Important limitation
Disabling the host root filesystem mount means Node Exporter cannot collect all host filesystem metrics. Some host-level metrics may also be incomplete in Docker Desktop because Kubernetes runs inside a Linux VM.

This workaround is suitable for learning Prometheus locally. For production Linux Kubernetes clusters, keep the normal host filesystem configuration.

#### Let's see all components created in monitoring namespace by prometheus helm chart

```
kubectl get all -n monitoring
```
**Output**
```
NAME                                                         READY   STATUS    RESTARTS      AGE
pod/alertmanager-prometheus-kube-prometheus-alertmanager-0   2/2     Running   0             46m
pod/prometheus-grafana-54fd5d6c47-qkh6c                      3/3     Running   1 (22m ago)   26m
pod/prometheus-kube-prometheus-operator-d7ddf84fb-z8ggk      1/1     Running   1 (21m ago)   48m
pod/prometheus-kube-state-metrics-6cdcfbc944-2hns8           1/1     Running   5 (20m ago)   48m
pod/prometheus-prometheus-kube-prometheus-prometheus-0       2/2     Running   0             46m
pod/prometheus-prometheus-node-exporter-2bzjm                1/1     Running   0             26m

NAME                                              TYPE        CLUSTER-IP       EXTERNAL-IP   PORT(S)                      AGE
service/alertmanager-operated                     ClusterIP   None             <none>        9093/TCP,9094/TCP,9094/UDP   46m
service/prometheus-grafana                        ClusterIP   10.98.240.231    <none>        80/TCP                       48m
service/prometheus-kube-prometheus-alertmanager   ClusterIP   10.110.220.207   <none>        9093/TCP,8080/TCP            48m
service/prometheus-kube-prometheus-operator       ClusterIP   10.102.102.77    <none>        443/TCP                      48m
service/prometheus-kube-prometheus-prometheus     ClusterIP   10.104.5.12      <none>        9090/TCP,8080/TCP            48m
service/prometheus-kube-state-metrics             ClusterIP   10.105.116.170   <none>        8080/TCP                     48m
service/prometheus-operated                       ClusterIP   None             <none>        9090/TCP                     46m
service/prometheus-prometheus-node-exporter       ClusterIP   10.97.235.136    <none>        9100/TCP                     48m

NAME                                                 DESIRED   CURRENT   READY   UP-TO-DATE   AVAILABLE   NODE SELECTOR            AGE
daemonset.apps/prometheus-prometheus-node-exporter   1         1         1       1            1           kubernetes.io/os=linux   48m

NAME                                                  READY   UP-TO-DATE   AVAILABLE   AGE
deployment.apps/prometheus-grafana                    1/1     1            1           48m
deployment.apps/prometheus-kube-prometheus-operator   1/1     1            1           48m
deployment.apps/prometheus-kube-state-metrics         1/1     1            1           48m

NAME                                                            DESIRED   CURRENT   READY   AGE
replicaset.apps/prometheus-grafana-54fd5d6c47                   1         1         1       27m
replicaset.apps/prometheus-grafana-7db9c89df7                   0         0         0       48m
replicaset.apps/prometheus-kube-prometheus-operator-d7ddf84fb   1         1         1       48m
replicaset.apps/prometheus-kube-state-metrics-6cdcfbc944        1         1         1       48m

NAME                                                                    READY   AGE
statefulset.apps/alertmanager-prometheus-kube-prometheus-alertmanager   1/1     46m
statefulset.apps/prometheus-prometheus-kube-prometheus-prometheus       1/1     46m
```

We have 3 deploymennts including (pods, replicaset), statefulset, services and a new thing `daemonset`.

#### DaemonSet
its a component which will run on every working node, right now in local docker desktop we have only one node that's why above only one daemonset. This daemonset connect with server and translate server (worker node) metrics (CPU/Ram usage, Load on server etc) into prometheus metrics. So now your kubernetes cluster worker nodes metrics monitored and also k8s components (pod, replicaset, deployments, stateful set) monitored. All these configured. 

If you want to see all configurations you can run below command for see configMaps in monitoring monitoring namespace
```
kubectl get configMap -n monitoring
```
**Output**
```
NAME                                                           DATA   AGE
kube-root-ca.crt                                               1      108m
prometheus-grafana                                             1      106m
prometheus-grafana-config-dashboards                           1      106m
prometheus-kube-prometheus-alertmanager-overview               1      106m
prometheus-kube-prometheus-apiserver                           1      106m
prometheus-kube-prometheus-cluster-total                       1      106m
prometheus-kube-prometheus-controller-manager                  1      106m
prometheus-kube-prometheus-etcd                                1      106m
prometheus-kube-prometheus-grafana-datasource                  1      106m
prometheus-kube-prometheus-grafana-overview                    1      106m
prometheus-kube-prometheus-k8s-coredns                         1      106m
prometheus-kube-prometheus-k8s-resources-cluster               1      106m
prometheus-kube-prometheus-k8s-resources-multicluster          1      106m
prometheus-kube-prometheus-k8s-resources-namespace             1      106m
prometheus-kube-prometheus-k8s-resources-node                  1      106m
prometheus-kube-prometheus-k8s-resources-nodes-overview        1      106m
prometheus-kube-prometheus-k8s-resources-pod                   1      106m
prometheus-kube-prometheus-k8s-resources-workload              1      106m
prometheus-kube-prometheus-k8s-resources-workloads-namespace   1      106m
prometheus-kube-prometheus-kubelet                             1      106m
prometheus-kube-prometheus-namespace-by-pod                    1      106m
prometheus-kube-prometheus-namespace-by-workload               1      106m
prometheus-kube-prometheus-node-cluster-rsrc-use               1      106m
prometheus-kube-prometheus-node-rsrc-use                       1      106m
prometheus-kube-prometheus-nodes                               1      106m
prometheus-kube-prometheus-nodes-aix                           1      106m
prometheus-kube-prometheus-nodes-darwin                        1      106m
prometheus-kube-prometheus-persistentvolumesusage              1      106m
prometheus-kube-prometheus-pod-total                           1      106m
prometheus-kube-prometheus-prometheus                          1      106m
prometheus-kube-prometheus-proxy                               1      106m
prometheus-kube-prometheus-scheduler                           1      106m
prometheus-kube-prometheus-workload-total                      1      106m
prometheus-prometheus-kube-prometheus-prometheus-rulefiles-0   35     104m
```

Above prometheus chart also create some `secrets`. It can be username and password for different UI.

You don't need to understand all configMaps and secrets of prometheus configuration. You just need to focus on two things
1. How to add/adjust alert rules ?
2. How to adjust Prometheus configuration for add new endpoint for scraping. 

#### With kube-prometheus-stack, you get 3 main web UIs.

| UI | Port | Purpose |
| --- | --- | --- |
| Prometheus | 9090 | Query and explore metrics |
| Grafana | 3000 | Dashboards and visualization |
| Alertmanager | 9093 | View and manage alerts |

Let's see what services we get in monitoring namespace
```
kubectl get services -n monitoring
```
**Output**
```
NAME                                      TYPE        CLUSTER-IP       EXTERNAL-IP   PORT(S)                      AGE
alertmanager-operated                     ClusterIP   None             <none>        9093/TCP,9094/TCP,9094/UDP   142m
prometheus-grafana                        ClusterIP   10.98.240.231    <none>        80/TCP                       144m
prometheus-kube-prometheus-alertmanager   ClusterIP   10.110.220.207   <none>        9093/TCP,8080/TCP            144m
prometheus-kube-prometheus-operator       ClusterIP   10.102.102.77    <none>        443/TCP                      144m
prometheus-kube-prometheus-prometheus     ClusterIP   10.104.5.12      <none>        9090/TCP,8080/TCP            144m
prometheus-kube-state-metrics             ClusterIP   10.105.116.170   <none>        8080/TCP                     144m
prometheus-operated                       ClusterIP   None             <none>        9090/TCP                     142m
prometheus-prometheus-node-exporter       ClusterIP   10.97.235.136    <none>        9100/TCP                     144m
```

You see all are ClusterIP services, so we can use `port-forward` for view in host browser.

##### 1. Prometheus UI
```bash
kubectl port-forward -n monitoring svc/prometheus-kube-prometheus-prometheus 9090:9090
```

Open: http://localhost:9090

##### 2. Grafana UI
```bash
kubectl port-forward -n monitoring svc/prometheus-grafana 3020:80
```

Open: http://localhost:3020

Username: `admin`

Get password:

bash

```bash
kubectl get secret prometheus-grafana -n monitoring \
  -o jsonpath="{.data.admin-password}" | base64 -d
```
Output may contain `%` at last in password, so don't include it while login. base64 -d is decoding it as in secret its added as base64 encoded.

##### 3. Alertmanager UI
```bash
kubectl port-forward -n monitoring \
  svc/prometheus-kube-prometheus-alertmanager 9093:9093
```

Open: http://localhost:9093

## Kubernetes Authenticate and Autherization

We can create users, groups and permissions in Kubernetes cluster.

### Why do we need permissions in k8s
administrator manage cluster
developers deploy code to cluster

For this we have least privilege Rule

### Role and Role Binding
for example you have multiple namaspaces in cluster. each developer team deploy their code in their namespace only. So here we need to restrict access for other namespace for other developers. For this we have RBAC

#### RBAC (Role based access control)
- with role component you can define namespaced permissions.
- Bound to specific namespace
- Define what resources in that namespace role can access

For attach role with developers team we have another component called `Role Binding`
- With role binding we can lint a role to a user or users group

### Cluster Role and ClusterRole Binding
Admin do cluster wide operations, role only limited to namespace, so for cluster level permission we use `ClusterRole` component
- Can view Nodes
- Can create Nodes
-  Can delete Nodes

We use ClusterRole Binding for bind ClusterRole with users or users group

### Users and Groups
- Kubernetes does not namage users natively
- admins can choose from different authentication strategies
- it rely on external resources for create users and group.

External resources can be
- static files like csv file with details
- certificate
- 3rd party identity service like LDAP

So admin configure external source for uers and group

API Server in k8s handle authentication of all ther requests

### Service Accounts 
Applications also access cluster it can be internal or external, internal means prometheus access other applications in cluster for access metrics and external means CI/CD access cluster for deployment, Terraform access for setup/configure cluster.
For this we have a k8s component called `ServiceAccount` which represent an application user.

### Role Configuration File
```
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: developer
rules:
  - apiGroups: [""]
    resources:
      - pods
      - pods/log
    verbs:
      - get
      - list
      - watch
      - create
      - delete

  - apiGroups: [""]
    resources:
      - services
    verbs:
      - get
      - list
      - watch
```

- `apiGroups: [""]` its default core Api Group, for others we need to specify.
- in resource we set which resource 
-  above example is for default namespace, you can also specify different namespace using namespace field as normal we di

We can also use resourceNames fiels for permit only specic name resource see below
```
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: pod-specific-access
  namespace: dev
rules:
  - apiGroups: [""]
    resources:
      - pods
    resourceNames:
      - nginx-pod
      - redis-pod
    verbs:
      - get
      - update
      - patch
      - delete
```

### Role Binding Configuration File
```
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata:
  name: jane-developer-binding
  namespace: dev

subjects:
  # Bind to a User
  - kind: User
    name: jane
    apiGroup: rbac.authorization.k8s.io

roleRef:
  kind: Role
  name: developer
  apiGroup: rbac.authorization.k8s.io
```
Above we attached jane `User` with developer `role`. We can also bind `Group` or `ServiceAccount` with developer role

#### Example: Bind to a Group
```
subjects:
  - kind: Group
    name: developers
    apiGroup: rbac.authorization.k8s.io
```

#### Example: Bind to a ServiceAccount
```
subjects:
  - kind: ServiceAccount
    name: dev-service-account
    namespace: dev
```

### Cluster Role Configuration File
```
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRole
metadata:
  name: cluster-admin
rules:
  # Core API resources
  - apiGroups: [""]
    resources:
      - pods
      - services
      - configmaps
    verbs:
      - get
      - list
      - watch

  # Apps API resources
  - apiGroups: ["apps"]
    resources:
      - deployments
      - replicasets
      - statefulsets
    verbs:
      - get
      - list
      - watch

  # Cluster-scoped resources
  - apiGroups: [""]
    resources:
      - nodes
      - namespaces
    verbs:
      - get
      - list
      - watch
```

You can also restrict access to specific named resources same as role.
```
- apiGroups: [""]
    resources:
      - pods
    resourceNames:
      - nginx-pod
      - redis-pod
```

#### ClusterRole with full permissions
```
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRole
metadata:
  name: custom-cluster-admin
rules:
  - apiGroups: ["*"]
    resources: ["*"]
    verbs: ["*"]
```

### Bind ClusterRole using RoleBinding
```
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata:
  name: custom-cluster-admin-binding
  namespace: dev

subjects:
  - kind: User
    name: jone-admin
    apiGroup: rbac.authorization.k8s.io

roleRef:
  kind: ClusterRole
  name: custom-cluster-admin
  apiGroup: rbac.authorization.k8s.io
```