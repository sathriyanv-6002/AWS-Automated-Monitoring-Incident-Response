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
<img width="1918" height="822" alt="01_EC2_instance_running" src="https://github.com/user-attachments/assets/6c03b253-6831-4288-9b96-c9f2a947404f" />

<img width="1918" height="318" alt="02_EC2_CLI_describe_instances" src="https://github.com/user-attachments/assets/60484a0b-0670-4bbf-946e-71f2149eea15" />


### 3.2 SNS Topic and Email Subscription
<img width="1918" height="822" alt="01_SNS_topic_details" src="https://github.com/user-attachments/assets/c981a6da-4574-4182-a54a-89b3f033e79b" />

<img width="1918" height="822" alt="02_SNS_subscription_confirmed" src="https://github.com/user-attachments/assets/73654995-4a29-4dbe-94cc-5ba2b7a24fdb" />


### 3.3 DynamoDB Incident Table
Table: incident-log (partition key: instance_id, sort key: timestamp, on-demand capacity)

<img width="1918" height="825" alt="01_DynamoDB_table_created" src="https://github.com/user-attachments/assets/438dfc30-44c6-408c-b36b-b08af016da97" />

<img width="973" height="412" alt="02_DynamoDB_on_demand_capacity" src="https://github.com/user-attachments/assets/7fdda1fa-d2d8-4e77-aa3d-999634fd31ec" />


### 3.4 IAM Role for Lambda
Least privilege: ec2:DescribeInstances, ec2:RebootInstances, ec2:StartInstances, dynamodb:PutItem (scoped to the incident-log table). Policy file: [iam-policy.json](iam-policy.json)

<img width="1918" height="817" alt="01_IAM_role_trusted_entity_Lambda" src="https://github.com/user-attachments/assets/4b072214-5d24-4cd7-bcb8-33e1ab788602" />

<img width="1918" height="823" alt="02_IAM_attach_AWSLambdaBasicExecutionRole" src="https://github.com/user-attachments/assets/16480c24-fea8-4558-803a-f45d15d5c45e" />

<img width="1918" height="825" alt="03_IAM_role_created" src="https://github.com/user-attachments/assets/54fc5689-9e68-4185-9bbe-4826003ab83d" />

<img width="1918" height="826" alt="04_IAM_inline_policy_JSON" src="https://github.com/user-attachments/assets/2f29a933-669f-471b-8d3a-3508c248f909" />


### 3.5 Lambda Function
Code: [lambda_function.py](lambda_function.py)

<img width="1918" height="817" alt="01_Lambda_function_overview" src="https://github.com/user-attachments/assets/ebdb08f0-92ec-4cf8-a1f2-fbbae95d0e6d" />

<img width="1918" height="823" alt="02_Lambda_function_code" src="https://github.com/user-attachments/assets/3f3fad36-eeca-4403-9a66-86707da09854" />

<img width="1918" height="825" alt="03_Lambda_runtime_settings" src="https://github.com/user-attachments/assets/aafa770d-a205-47fd-a20b-16e3e8d4fef0" />

<img width="1918" height="717" alt="04_Lambda_SNS_trigger_added" src="https://github.com/user-attachments/assets/659fe1cb-062d-43d0-9999-754579cc7773" />


### 3.6 CloudWatch Alarms
- High CPU: CPUUtilization alarm for monitor-test
- Status check failed: StatusCheckFailed >= 1 for 1 datapoint within 1 minute

<img width="1738" height="879" alt="01_CloudWatch_select_CPUUtilization_metric" src="https://github.com/user-attachments/assets/df30e0fb-e48a-474c-b0ab-f6173f981c3b" />

<img width="1918" height="826" alt="02_CloudWatch_cpu_alarm_conditions - Copy (2)" src="https://github.com/user-attachments/assets/b6c1e27b-9c15-43c2-9dc2-3a598d8ba4d6" />

<img width="1918" height="825" alt="03_CloudWatch_cpu_alarm_name" src="https://github.com/user-attachments/assets/a2d85b82-d17f-4ad6-bb4f-b3320b767234" />

<img width="1734" height="871" alt="04_CloudWatch_select_StatusCheckFailed_metric" src="https://github.com/user-attachments/assets/e41a842a-5eb1-449d-93b6-32229a1093a9" />

<img width="1918" height="819" alt="05_CloudWatch_status_check_alarm_name" src="https://github.com/user-attachments/assets/9a7d674f-f778-4567-bb20-71dd3eef2075" />

<img width="1918" height="828" alt="06_CloudWatch_status_check_alarm_details" src="https://github.com/user-attachments/assets/cdf05ce5-55a0-4be5-86e3-0732b293394e" />
<img width="1918" height="822" alt="07_CloudWatch_alarms_overview" src="https://github.com/user-attachments/assets/2ca01139-0c3d-452d-a844-5a3d7499c726" />


## 4. Testing and Results

The status check alarm was moved to ALARM state manually with `aws cloudwatch set-alarm-state` to test the full flow.

1. SNS email alert received

<img width="1420" height="735" alt="01_SNS_email_alert_received" src="https://github.com/user-attachments/assets/8fef9ace-9434-4837-88aa-eae3652f9d4a" />

![Email alarm details](screenshots/07_Testing/02_SNS_email_alarm_details.png)<img width="1456" height="759" alt="02_SNS_email_alarm_details" src="https://github.com/user-attachments/assets/36493e9c-fdf9-4e50-8102-d4d3853c72bb" />

2. Lambda invoked, incident logged with action REBOOT

<img width="1918" height="822" alt="03_DynamoDB_reboot_entry" src="https://github.com/user-attachments/assets/d76d3e24-fe0f-485f-b118-e0bdf34ed5f4" />


3. Lambda metrics: 1 invocation, 0 errors, 100% success rate

<img width="1918" height="826" alt="05_Lambda_monitor_metrics" src="https://github.com/user-attachments/assets/758c9d55-f99e-4ad7-8454-5a1c851c0117" />

<img width="1918" height="822" alt="06_Lambda_monitor_throttles_concurrency" src="https://github.com/user-attachments/assets/e35aac06-c5c4-4396-a40f-ec5ba3d05f36" />


## 5. Troubleshooting Runbook

See [RUNBOOK.md](RUNBOOK.md): SSH failures, access denied errors, no internet in a VPC, status check failures, high CPU.

## 6. Security Considerations

- Lambda role limited to the required actions only
- No access keys stored in code
- CPU alarm is log-only to avoid unnecessary restarts

## 7. Limitations and Future Improvements

- The CPU alarm was not tested with real load (the status check path was tested via manual alarm state)
- Possible additions: SSM Automation, Auto Scaling, Slack notifications
