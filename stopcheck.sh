#!/usr/bin/env bash
# Ops Copilot: run at every stop
echo "--- Must be EMPTY (hourly billers) ---"
aws opensearchserverless list-collections --query "collectionSummaries[].name" --output text
aws ec2 describe-nat-gateways --filter Name=state,Values=available --query "NatGateways[].NatGatewayId" --output text
echo "--- Expected lab resources (cheap at rest) ---"
aws bedrock-agent list-knowledge-bases --query "knowledgeBaseSummaries[].name" --output text
aws bedrock-agentcore-control list-agent-runtimes --query "agentRuntimes[].agentRuntimeName" --output text
aws bedrock-agentcore-control list-memories --query "memories[].id" --output text
aws bedrock-agentcore-control list-gateways --query "items[].name" --output text
echo "--- Log groups without retention ---"
aws logs describe-log-groups --query "logGroups[?retentionInDays==null].logGroupName" --output text
