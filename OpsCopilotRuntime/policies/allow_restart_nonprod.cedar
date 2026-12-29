permit (principal, action == AgentCore::Action::"ops-actions___restart_service", resource == AgentCore::Gateway::"{{GATEWAY_ARN}}")
when { context.input.environment == "dev" || context.input.environment == "staging" };
