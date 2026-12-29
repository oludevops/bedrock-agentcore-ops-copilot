import { AgentCoreApplication, type AgentCoreApplicationProps } from '@aws/agentcore-cdk';
import { Stack, type StackProps } from 'aws-cdk-lib';
import * as iam from 'aws-cdk-lib/aws-iam';
import * as agentcore from 'aws-cdk-lib/aws-bedrockagentcore';
import { existsSync, readdirSync, readFileSync } from 'fs';
import * as path from 'path';
import { Construct } from 'constructs';

export interface AgentCoreStackProps extends StackProps {
  application: AgentCoreApplicationProps;
}

// Read a setting from the shell, so no IDs live in git.
function need(name: string): string {
  const value = process.env[name];
  if (!value) throw new Error(`${name} is not set. Run "source ~/ops-copilot/.env" first.`);
  return value;
}

export class AgentCoreStack extends Stack {
  public readonly application: AgentCoreApplication;

  constructor(scope: Construct, id: string, props: AgentCoreStackProps) {
    super(scope, id, props);
    this.application = new AgentCoreApplication(this, 'Application', props.application);
    const agent = this.application.runtime('agent');

    // 1. The settings agent.py and tools.py read.
    for (const name of ['MODEL_ID', 'KB_ID', 'GUARDRAIL_ID', 'GUARDRAIL_VERSION']) {
      agent.addEnvironmentVariable(name, need(name));
    }

    // 2. Extra permissions. Model calls are already allowed by the construct.
    agent.addToRolePolicy(new iam.PolicyStatement({
      actions: ['bedrock:Retrieve'],
      resources: [`arn:${this.partition}:bedrock:${this.region}:${this.account}:knowledge-base/${need('KB_ID')}`],
    }));
    agent.addToRolePolicy(new iam.PolicyStatement({
      actions: ['bedrock:ApplyGuardrail'],
      resources: [`arn:${this.partition}:bedrock:${this.region}:${this.account}:guardrail/${need('GUARDRAIL_ID')}`,
        // Standard tier can process text in these US Regions.
        ...['us-east-1', 'us-east-2', 'us-west-2'].map(
          (r) => `arn:${this.partition}:bedrock:${r}:${this.account}:guardrail-profile/us.guardrail.v1:0`),
      ],
    }));

    // One Cedar policy per policies/*.cedar file. {{GATEWAY_ARN}} is filled in at
    // deploy time, so the account number never appears in git.
    const engine = this.application.policyEngines.get('OpsPolicy');
    const gateway = this.application.gateways.get('OpsActions');
    const dir = [path.resolve(__dirname, '../../../policies'), path.resolve(__dirname, '../../../../policies')]
      .find((d) => existsSync(d));
    if (!engine || !gateway || !dir) throw new Error('Policy engine, gateway or policies/ folder not found.');
    for (const file of readdirSync(dir).filter((f) => f.endsWith('.cedar')).sort()) {
      const name = file.replace('.cedar', '');
      const cedar = readFileSync(path.join(dir, file), 'utf8').trim();
      new agentcore.CfnPolicy(this, `Policy-${name}`, {
        name,
        policyEngineId: engine.policyEngineId,
        definition: { cedar: { statement: cedar.split('{{GATEWAY_ARN}}').join(gateway.gatewayArn) } },
      });
    }
  }
}
