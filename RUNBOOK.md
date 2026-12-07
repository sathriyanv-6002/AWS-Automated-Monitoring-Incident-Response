# Troubleshooting Runbook: EC2, IAM, S3, VPC

## 1. SSH connection failures
Symptoms: Connection timed out / Permission denied (publickey)

Checks:
1. Instance state is running and status checks pass.
2. Security group allows inbound TCP 22 from your current public IP.
3. Subnet route table has 0.0.0.0/0 -> Internet Gateway.
4. Network ACL allows inbound 22 and outbound ephemeral ports (1024-65535).
5. Instance has a public IPv4 address or Elastic IP.
6. Key pair matches the instance; run chmod 400 key.pem.
7. Correct username: ec2-user (Amazon Linux), ubuntu (Ubuntu).

Fix: Correct the failing item; use EC2 Instance Connect or SSM Session Manager as a fallback.

## 2. Access Denied errors (IAM / S3)
Symptoms: AccessDenied, UnauthorizedOperation

Checks:
1. Identify the caller: aws sts get-caller-identity.
2. Check the IAM policy attached to the user/role for the required action.
3. Look for explicit Deny statements (explicit Deny always wins).
4. For S3: check bucket policy, Block Public Access settings, and object ownership.
5. Check permission boundaries or SCPs if using Organizations.
6. For EC2 roles: confirm the instance profile is attached.

Tools: IAM Policy Simulator, CloudTrail event history (find the denied API call).

Fix: Add the minimum required permission, then retest.

## 3. No internet access in a VPC
Symptoms: yum/curl/ping to external sites fails

Public subnet checks:
1. Internet Gateway is attached to the VPC.
2. Route table has 0.0.0.0/0 -> igw-xxxx.
3. Instance has a public IP / Elastic IP.
4. Security group outbound and NACL rules allow traffic.

Private subnet checks:
1. NAT Gateway exists in a public subnet and is in Available state.
2. Private route table has 0.0.0.0/0 -> nat-xxxx.
3. NAT Gateway's subnet has a route to the Internet Gateway.
4. DNS resolution and DNS hostnames are enabled on the VPC.

Tools: VPC Reachability Analyzer, VPC Flow Logs.

## 4. Instance status check failures
- System status check failed: AWS hardware/host issue. Stop and start the instance (moves to a new host).
- Instance status check failed: OS-level issue. Reboot, then review the System Log and screenshot (Actions > Monitor and troubleshoot).

## 5. High CPU
1. Confirm in CloudWatch (CPUUtilization).
2. Connect to the instance and run top / htop to find the process.
3. Fix or kill the process; consider resizing the instance type.
