# Kubernetes Starter on AWS

A tiny Python HTTP API packaged in Docker and deployed to Kubernetes on AWS EKS.

You will practice:

- Building and pushing a container image to Amazon ECR
- Creating an EKS cluster with `eksctl`
- Deploying a `ConfigMap`, `Deployment`, and `LoadBalancer` `Service`
- Checking pods, logs, rollout status, scaling, and cleanup

Expected time with tools already installed: about 60-90 minutes.

## What you are building

The app exposes:

- `GET /` - returns app metadata, message, hostname, and version
- `GET /healthz` - health check used by Kubernetes probes
- `GET /time` - returns the current UTC time

The `hostname` value changes depending on which pod handles the request, which makes replicas easy to see.

## Prerequisites

Install and configure these first:

- Docker Desktop
- AWS CLI
- `kubectl`
- `eksctl`
- An AWS account with permissions for ECR, EKS, EC2, IAM, and Elastic Load Balancing

Confirm your AWS identity:

```powershell
aws sts get-caller-identity
```

Set the region used by this project:

```powershell
$env:AWS_REGION="us-west-2"
$env:APP_NAME="k8s-starter"
```

## 1. Run locally

```powershell
python app.py
```

In another terminal:

```powershell
curl http://localhost:8080/
curl http://localhost:8080/healthz
```

Stop the app with `Ctrl+C`.

## 2. Build the container

```powershell
docker build -t "${env:APP_NAME}:local" .
docker run --rm -p 8080:8080 "${env:APP_NAME}:local"
```

Test again:

```powershell
curl http://localhost:8080/
curl http://localhost:8080/time
```

Stop the container with `Ctrl+C`.

## 3. Create an ECR repository

```powershell
aws ecr create-repository --repository-name $env:APP_NAME --region $env:AWS_REGION
```

Capture your AWS account ID and image URI:

```powershell
$env:AWS_ACCOUNT_ID = aws sts get-caller-identity --query Account --output text
$env:ECR_URI = "$env:AWS_ACCOUNT_ID.dkr.ecr.$env:AWS_REGION.amazonaws.com/$env:APP_NAME"
```

Log Docker in to ECR:

```powershell
aws ecr get-login-password --region $env:AWS_REGION | docker login --username AWS --password-stdin "$env:AWS_ACCOUNT_ID.dkr.ecr.$env:AWS_REGION.amazonaws.com"
```

Tag and push:

```powershell
docker tag "${env:APP_NAME}:local" "${env:ECR_URI}:v1"
docker push "${env:ECR_URI}:v1"
```

## 4. Create the EKS cluster

This is the slowest step. It commonly takes 15-25 minutes.

```powershell
eksctl create cluster -f eksctl/cluster.yaml
```

Check access:

```powershell
kubectl get nodes
```

## 5. Deploy the app

Replace the placeholder image in the deployment manifest:

```powershell
(Get-Content k8s/deployment.yaml) -replace 'REPLACE_WITH_ECR_IMAGE_URI', "${env:ECR_URI}:v1" | Set-Content k8s/deployment.generated.yaml
```

Apply the Kubernetes resources:

```powershell
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/deployment.generated.yaml
kubectl apply -f k8s/service.yaml
```

Watch it start:

```powershell
kubectl get pods -n k8s-starter -w
```

When both pods are `Running`, press `Ctrl+C`.

## 6. Open the app

Get the external load balancer hostname:

```powershell
kubectl get service k8s-starter -n k8s-starter
```

Copy the `EXTERNAL-IP` value, then test:

```powershell
curl http://YOUR_EXTERNAL_HOSTNAME/
```

It may take a few minutes before the load balancer starts returning responses.

## 7. Practice Kubernetes basics

See your resources:

```powershell
kubectl get all -n k8s-starter
```

Read logs:

```powershell
kubectl logs -n k8s-starter deployment/k8s-starter
```

Scale the app:

```powershell
kubectl scale deployment/k8s-starter -n k8s-starter --replicas=3
kubectl get pods -n k8s-starter
```

Change the app message:

```powershell
kubectl edit configmap/k8s-starter-config -n k8s-starter
kubectl rollout restart deployment/k8s-starter -n k8s-starter
kubectl rollout status deployment/k8s-starter -n k8s-starter
```

Watch traffic move between pods:

```powershell
1..10 | ForEach-Object { curl http://YOUR_EXTERNAL_HOSTNAME/ }
```

## 8. Clean up

Do this when you are done to avoid ongoing AWS charges.

```powershell
kubectl delete namespace k8s-starter
eksctl delete cluster -f eksctl/cluster.yaml
aws ecr delete-repository --repository-name $env:APP_NAME --force --region $env:AWS_REGION
```

## Stretch goals

- Build and push a `v2` image that changes the `version` field in `app.py`
- Deploy `v2` and watch `kubectl rollout status`
- Change `/time` to return a custom timezone
- Add a `HorizontalPodAutoscaler`
