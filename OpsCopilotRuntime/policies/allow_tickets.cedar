permit (principal, action == AgentCore::Action::"ops-actions___create_incident_ticket", resource == AgentCore::Gateway::"{{GATEWAY_ARN}}")
when { context.input.severity == "SEV1" || context.input.severity == "SEV2" || context.input.severity == "SEV3" };
