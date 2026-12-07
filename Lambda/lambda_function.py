import json
import os
import boto3
from datetime import datetime, timezone

ec2 = boto3.client("ec2")

table = boto3.resource("dynamodb").Table(
    os.environ["TABLE_NAME"]
)

def log_incident(instance_id, alarm, reason, action, result):
    table.put_item(
        Item={
            "instance_id": instance_id,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "alarm_name": alarm,
            "reason": reason,
            "action_taken": action,
            "result": result
        }
    )

def lambda_handler(event, context):

    for record in event["Records"]:

        msg = json.loads(record["Sns"]["Message"])

        alarm = msg.get("AlarmName", "unknown")
        state = msg.get("NewStateValue")
        reason = msg.get("NewStateReason", "")

        dims = msg.get("Trigger", {}).get("Dimensions", [])

        instance_id = next(
            (d["value"] for d in dims
             if d["name"] == "InstanceId"),
            None
        )

        if state != "ALARM" or not instance_id:
            continue

        # CPU alarm: log only
        if "cpu" in alarm.lower():
            log_incident(
                instance_id, alarm, reason,
                "NONE", "Logged only"
            )
            continue

        # Status check alarm: auto-remediation
        try:
            resp = ec2.describe_instances(
                InstanceIds=[instance_id]
            )

            current = (
                resp["Reservations"][0]
                ["Instances"][0]["State"]["Name"]
            )

            if current == "stopped":
                ec2.start_instances(
                    InstanceIds=[instance_id]
                )
                action = "START"

            elif current == "running":
                ec2.reboot_instances(
                    InstanceIds=[instance_id]
                )
                action = "REBOOT"

            else:
                action = f"SKIPPED (state: {current})"

            log_incident(
                instance_id, alarm, reason,
                action, "SUCCESS"
            )

        except Exception as e:
            log_incident(
                instance_id, alarm, reason,
                "FAILED", str(e)
            )
            raise

    return {"statusCode": 200}