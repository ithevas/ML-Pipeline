#!/usr/bin/env bash
# Run by GitHub Actions: push the image to ECR, then start it on the EC2 instance.
set -euo pipefail

IMAGE="$REGISTRY/churn-api:$GITHUB_SHA"
docker tag churn-api "$IMAGE"
docker push "$IMAGE"

PARAMS=$(jq -n --arg image "$IMAGE" --arg registry "$REGISTRY" --arg region "$AWS_REGION" '{commands: [
  "set -e",
  "aws ecr get-login-password --region \($region) | docker login --username AWS --password-stdin \($registry)",
  "docker pull \($image)",
  "docker rm -f churn-api || true",
  "docker run -d --name churn-api --restart unless-stopped -p 8000:8000 -v /var/lib/churn-logs:/app/logs \($image)",
  "docker image prune -af",
  "for i in $(seq 30); do curl -sf localhost:8000/health && exit 0; sleep 3; done",
  "docker logs churn-api; exit 1"
]}')

ID=$(aws ssm send-command --instance-ids "$INSTANCE_ID" --document-name AWS-RunShellScript \
  --parameters "$PARAMS" --query Command.CommandId --output text)

for _ in $(seq 60); do
  sleep 10
  STATUS=$(aws ssm get-command-invocation --command-id "$ID" --instance-id "$INSTANCE_ID" \
    --query Status --output text 2>/dev/null || echo Pending)
  case "$STATUS" in
    Pending|InProgress|Delayed) ;;
    *) break ;;
  esac
done

aws ssm get-command-invocation --command-id "$ID" --instance-id "$INSTANCE_ID" \
  --query '[StandardOutputContent, StandardErrorContent]' --output text
echo "Deploy status: $STATUS"
test "$STATUS" = Success
