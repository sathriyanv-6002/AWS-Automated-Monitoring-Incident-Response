# AWS Automated Monitoring and Incident Response

Automated detection and remediation of EC2 failures using CloudWatch, SNS, Lambda and DynamoDB.

Region: eu-north-1 (Stockholm)

## 1. Architecture

<img width="1536" height="1024" alt="AWS Automated Incident Response Architecture" src="https://github.com/user-attachments/assets/16442fc3-90ae-4be8-b8d2-f6d4d7951f31" />

Flow: EC2 -> CloudWatch Alarm -> SNS Topic -> Email + Lambda -> EC2 reboot/start + DynamoDB incident log

## 2. AWS Services Used

| Service | Purpose |
|---|---|
| EC2 | Monitored test instance (monitor-test) |
| CloudWatch | CPU utilization and status check alarms |
| SNS | Email notification and Lambda trigger |
| Lambda (Python 3.12) | Auto-remediation logic |
| DynamoDB | Incident log storage (incident-log) |
| IAM | Least-privilege execution role for Lambda |

## 3. Implementation

### 3.1 EC2 Instance
![EC2 instance running](screenshots/01_EC2/01_EC2_instance_running.png)
![EC2 CLI](screenshots/01_EC2/02_EC2_CLI_describe_instances.png)

### 3.2 SNS Topic and Email Subscription
![SNS topic](screenshots/02_SNS/01_SNS_topic_details.png)
![SNS subscription confirmed](screenshots/02_SNS/02_SNS_subscription_confirmed.png)

### 3.3 DynamoDB Incident Table
Table: incident-log (partition key: instance_id, sort key: timestamp, on-demand capacity)

![DynamoDB table](screenshots/03_DynamoDB/01_DynamoDB_table_created.png)
![DynamoDB capacity](screenshots/03_DynamoDB/02_DynamoDB_on_demand_capacity.png)

### 3.4 IAM Role for Lambda
Least privilege: ec2:DescribeInstances, ec2:RebootInstances, ec2:StartInstances, dynamodb:PutItem (scoped to the incident-log table). Policy file: [iam-policy.json](iam-policy.json)

![IAM trusted entity](screenshots/04_IAM/01_IAM_role_trusted_entity_Lambda.png)
![IAM basic execution policy](screenshots/04_IAM/02_IAM_attach_AWSLambdaBasicExecutionRole.png)
![IAM role created](screenshots/04_IAM/03_IAM_role_created.png)
![IAM inline policy JSON](screenshots/04_IAM/04_IAM_inline_policy_JSON.png)
![IAM policy review](screenshots/04_IAM/05_IAM_policy_review.png)

### 3.5 Lambda Function
Code: [lambda_function.py](lambda_function.py)

![Lambda overview](screenshots/05_Lambda/01_Lambda_function_overview.png)
![Lambda code](screenshots/05_Lambda/02_Lambda_function_code.png)
![Lambda runtime](screenshots/05_Lambda/03_Lambda_runtime_settings.png)
![Lambda SNS trigger](screenshots/05_Lambda/04_Lambda_SNS_trigger_added.png)

### 3.6 CloudWatch Alarms
- High CPU: CPUUtilization alarm for monitor-test
- Status check failed: StatusCheckFailed >= 1 for 1 datapoint within 1 minute

![Select CPU metric](screenshots/06_CloudWatch_Alarms/01_CloudWatch_select_CPUUtilization_metric.png)
![CPU alarm conditions](screenshots/06_CloudWatch_Alarms/02_CloudWatch_cpu_alarm_conditions.png)
![CPU alarm name](screenshots/06_CloudWatch_Alarms/03_CloudWatch_cpu_alarm_name.png)
![Select status check metric](screenshots/06_CloudWatch_Alarms/04_CloudWatch_select_StatusCheckFailed_metric.png)
![Status check alarm name](screenshots/06_CloudWatch_Alarms/05_CloudWatch_status_check_alarm_name.png)
![Status check alarm details](screenshots/06_CloudWatch_Alarms/06_CloudWatch_status_check_alarm_details.png)
![Alarms overview](screenshots/06_CloudWatch_Alarms/07_CloudWatch_alarms_overview.png)

## 4. Testing and Results

The status check alarm was moved to ALARM state manually with `aws cloudwatch set-alarm-state` to test the full flow.

1. SNS email alert received

![Email alert](screenshots/07_Testing/01_SNS_email_alert_received.png)
![Email alarm details](screenshots/07_Testing/02_SNS_email_alarm_details.png)

2. Lambda invoked, incident logged with action REBOOT

![DynamoDB entry](screenshots/07_Testing/03_DynamoDB_reboot_entry.png)

3. Lambda metrics: 1 invocation, 0 errors, 100% success rate

![Lambda metrics](screenshots/05_Lambda/05_Lambda_monitor_metrics.png)
![Lambda throttles and concurrency](screenshots/05_Lambda/06_Lambda_monitor_throttles_concurrency.png)

## 5. Troubleshooting Runbook

See [RUNBOOK.md](RUNBOOK.md): SSH failures, access denied errors, no internet in a VPC, status check failures, high CPU.

## 6. Security Considerations

- Lambda role limited to the required actions only
- No access keys stored in code
- CPU alarm is log-only to avoid unnecessary restarts

## 7. Limitations and Future Improvements

- The CPU alarm was not tested with real load (the status check path was tested via manual alarm state)
- Possible additions: SSM Automation, Auto Scaling, Slack notifications
