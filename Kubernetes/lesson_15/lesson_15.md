## GitHub Actions
In case of single git repo for all services we can use **path-based automatic deployment**
GitHub Actions can detect which service folder changed and deploy only that service.

Let's assume:
develop branch deploys to dev.
staging branch deploys to staging.
main branch deploys to prod.
Your ECR repositories already exist.
Each service has its own Dockerfile under services/<service>/.

Create .github/workflows/deploy.yml.
```yaml
name: Deploy Changed Microservices

on:
  push:
    branches:
      - develop
      - staging
      - main
    paths:
      - 'services/**'

permissions:
  contents: read
  id-token: write

jobs:

  # Detect which microservices have changed
  detect:
    runs-on: ubuntu-latest

    outputs:
      services: ${{ steps.filter.outputs.changes }}
      environment: ${{ steps.env.outputs.environment }}

    steps:
      - name: Checkout
        uses: actions/checkout@v4
        with:
          fetch-depth: 0

      - name: Detect changed services
        id: filter
        uses: dorny/paths-filter@v3
        with:
          filters: |
            tickets:
              - 'services/tickets/**'
            auth:
              - 'services/auth/**'
            client:
              - 'services/client/**'
            expiration:
              - 'services/expiration/**'
            orders:
              - 'services/orders/**'
            payments:
              - 'services/payments/**'

      - name: Determine environment
        id: env
        run: |
          case "${GITHUB_REF_NAME}" in
            develop)
              echo "environment=dev" >> "$GITHUB_OUTPUT"
              ;;
            staging)
              echo "environment=staging" >> "$GITHUB_OUTPUT"
              ;;
            main)
              echo "environment=prod" >> "$GITHUB_OUTPUT"
              ;;
            *)
              echo "Unsupported branch"
              exit 1
              ;;
          esac

  # Build and deploy only changed services
  deploy:
    needs: detect
    if: needs.detect.outputs.services != '[]'

    runs-on: ubuntu-latest

    environment: ${{ needs.detect.outputs.environment }}

    strategy:
      fail-fast: false
      matrix:
        service: ${{ fromJSON(needs.detect.outputs.services) }}

    steps:
      - name: Checkout
        uses: actions/checkout@v4

      - name: Configure AWS credentials
        uses: aws-actions/configure-aws-credentials@v4
        with:
          role-to-assume: ${{ secrets.AWS_ROLE_ARN }}
          aws-region: ${{ vars.AWS_REGION }}

      - name: Login to ECR
        id: ecr
        uses: aws-actions/amazon-ecr-login@v2

      - name: Set image tag
        run: |
          echo "IMAGE_TAG=${GITHUB_SHA}" >> "$GITHUB_ENV"

      - name: Build and push Docker image
        uses: docker/build-push-action@v6
        with:
          context: ./services/${{ matrix.service }}
          push: true
          tags: |
            ${{ steps.ecr.outputs.registry }}/${{ matrix.service }}:${{ github.sha }}

      - name: Setup Helm
        uses: azure/setup-helm@v4

      - name: Connect to EKS
        run: |
          aws eks update-kubeconfig \
            --region "${{ vars.AWS_REGION }}" \
            --name "${{ vars.EKS_CLUSTER_NAME }}"

      - name: Deploy with Helm
        run: |
          SERVICE="${{ matrix.service }}"
          ENV="${{ needs.detect.outputs.environment }}"

          helm upgrade --install "$SERVICE" \
            ./helm/microservice \
            -n "$ENV" \
            --create-namespace \
            -f "./environments/$ENV/${SERVICE}_values.yaml" \
            --set-string image.repository="${{ steps.ecr.outputs.registry }}/$SERVICE" \
            --set-string image.tag="$IMAGE_TAG" \
            --wait \
            --timeout 5m \
            --rollback-on-failure

      - name: Verify deployment
        run: |
          helm status "${{ matrix.service }}" \
            -n "${{ needs.detect.outputs.environment }}"

```

### What in case of need rollback ?
#### 1. Automatic rollback during deployment
In above workflow we alrady used `--rollback-on-failure` so if deployment failed it will rollback, previously in helm 3 it wans `--atomic` but now its deprecated and now need to use `--rollback-on-failure`.
#### 2. Manual rollback using GitHub Actions
In case of code deployed but you realize something not working fine or some bug there, you can add another workflow for rollback

.github/workflows/rollback.yml
```
name: Rollback Microservice

on:
  workflow_dispatch:
    inputs:
      service:
        description: Select microservice
        required: true
        type: choice
        options:
          - tickets
          - auth
          - client
          - expiration
          - orders
          - payments

      environment:
        description: Select environment
        required: true
        type: choice
        options:
          - dev
          - staging
          - prod

      revision:
        description: Helm revision to rollback to (0 = previous)
        required: true
        default: "0"
        type: string

permissions:
  contents: read
  id-token: write

jobs:
  rollback:
    runs-on: ubuntu-latest

    environment: ${{ inputs.environment }}

    steps:
      - name: Configure AWS credentials
        uses: aws-actions/configure-aws-credentials@v4
        with:
          role-to-assume: ${{ secrets.AWS_ROLE_ARN }}
          aws-region: ${{ vars.AWS_REGION }}

      - name: Setup Helm
        uses: azure/setup-helm@v4

      - name: Connect to EKS
        run: |
          aws eks update-kubeconfig \
            --region "${{ vars.AWS_REGION }}" \
            --name "${{ vars.EKS_CLUSTER_NAME }}"

      - name: Show release history
        run: |
          helm history "${{ inputs.service }}" \
            -n "${{ inputs.environment }}"

      - name: Rollback Helm release
        run: |
          helm rollback "${{ inputs.service }}" \
            "${{ inputs.revision }}" \
            -n "${{ inputs.environment }}" \
            --wait \
            --timeout 5m

      - name: Verify rollback
        run: |
          helm status "${{ inputs.service }}" \
            -n "${{ inputs.environment }}"

          helm history "${{ inputs.service }}" \
            -n "${{ inputs.environment }}"
```

#### How to trigger manual rollback
##### 1. Go to:
GitHub Repository → Actions → Rollback Microservice

Click Run workflow.

You'll see the inputs defined in your YAML:

Service: tickets

Environment: dev

Revision: 2 (or 0 for previous revision)

Click Run workflow again to execute it.

##### 2. What happens?
GitHub Actions will:

Connect to your EKS cluster.

Execute helm rollback.

Wait for the Pods to become ready.

Verify the Helm release status.

No new Docker image is built.