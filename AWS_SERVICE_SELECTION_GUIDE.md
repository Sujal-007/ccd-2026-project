# 🧭 Precise Guide: How to Choose & Configure AWS Services for SnapCloud

This guide gives you **exact criteria and step-by-step decisions** for picking the right AWS service, region, tier, and configuration at every stage of the project—while staying safely inside the **AWS Free Tier**.

---

## 1. Global Setup Rules (Apply to Every Milestone)

1. **Choose One Region and Stick to It:**
   - Recommended: **`us-east-1` (N. Virginia)** or **`ap-south-1` (Mumbai)** (lowest latency from Nepal).
   - **Rule:** Keep your EC2, S3, RDS, Lambda, and DynamoDB in the **same region** to avoid cross-region data transfer fees and latency.
2. **Always Select Free-Tier Eligible Options:**
   - Enable a **Billing Alarm** in AWS Billing & Cost Management (`$1` or `$5` threshold) before launching resources.
3. **Never Hardcode AWS Credentials:**
   - Local laptop: use `aws configure` (`~/.aws/credentials`).
   - EC2 / Lambda / Elastic Beanstalk: attach an **IAM Role** with least-privilege permissions.

---

## 2. Decision Matrix: Which AWS Service to Choose?

| Need | Option A | Option B | What to Choose for SnapCloud & Why |
| :--- | :--- | :--- | :--- |
| **Compute (Start)** | **EC2 (`t2.micro` / `t3.micro`)** | Lightsail / ECS | **Choose EC2** in M1–M2 to learn IaaS fundamentals (OS, SSH, Security Groups, VPC). |
| **Compute (Managed)** | **Elastic Beanstalk** | Manual EC2 | **Choose Elastic Beanstalk** in M3 when you want PaaS auto-provisioning, load balancing, and zero manual OS patching. |
| **File / Image Storage** | EC2 EBS / `/tmp` | **Amazon S3** | **Choose S3** from M2 onward. Local disk is ephemeral/tied to one VM; S3 offers 11 9s durability and decouples storage from compute. |
| **Database (Relational)** | **RDS PostgreSQL (`db.t3.micro` / `db.t4g.micro`)** | Self-managed Postgres on EC2 | **Choose RDS** in M3 for managed backups and relational schemas. |
| **Database (Serverless / Low Cost)** | RDS | **DynamoDB** | **Choose DynamoDB** in M6 when metadata is key-value/document shaped—eliminates idle hourly DB instance charges. |
| **Background Image Processing** | Always-on EC2 worker | **AWS Lambda** | **Choose Lambda** in M5 for bursty S3 upload events—you pay per invocation (`$0` when idle). |
| **Provisioning** | Clicking AWS Console | **Terraform** | **Choose Terraform** in M7 so your infrastructure is reproducible, version-controlled, and easy to destroy (`terraform destroy`). |
| **Container Orchestration** | Single Docker container | **Amazon EKS (or minikube)** | **Choose EKS** in M8 when you need multi-replica scaling, rolling updates, and pod self-healing. |

---

## 3. Precise Steps to Choose & Provision Services (Milestone 1 — EC2)

Follow these exact settings when launching your first EC2 server so you stay in Free Tier and avoid common errors:

### Step A: Choose the AMI (Operating System)
1. Open **AWS Console → EC2 → Launch instance**.
2. Name: `snapcloud-lab1`.
3. Under **Application and OS Images (Amazon Machine Image)**:
   - Select **Ubuntu**.
   - Choose **Ubuntu Server 22.04 LTS** or **24.04 LTS (HVM), SSD Volume Type** (`64-bit (x86)`), marked **Free tier eligible**.

### Step B: Choose the Instance Type
1. Under **Instance type**:
   - Select **`t2.micro`** (or **`t3.micro`** if `t2.micro` is unavailable in your region) — verify the **Free tier eligible** badge is shown (1 vCPU, 1 GiB RAM; 750 hours/month free in first 12 months).

### Step C: Choose / Create Key Pair (SSH Access)
1. Under **Key pair (login)** → click **Create new key pair**.
2. Name: `snapcloud-key`.
3. Key pair type: **RSA**, Private key file format: **`.pem`**.
4. Save `snapcloud-key.pem` to `~/.ssh/` and lock permissions:
   ```bash
   chmod 400 ~/.ssh/snapcloud-key.pem
   ```

### Step D: Configure Network & Security Group (Firewall)
1. Under **Network settings** → click **Edit**.
2. Ensure **Auto-assign public IP** is **Enable**.
3. Create a security group named `snapcloud-sg` with **exact inbound rules**:
   | Type | Protocol | Port Range | Source | Purpose |
   | :--- | :--- | :--- | :--- | :--- |
   | **SSH** | TCP | `22` | **My IP** | Securely SSH and `scp` files from your laptop |
   | **Custom TCP** | TCP | `8000` | **Anywhere (`0.0.0.0/0`)** | Access SnapCloud FastAPI + Gallery UI in your browser |

### Step E: Configure Storage
1. Under **Configure storage**:
   - Keep **1x 8 GiB `gp3`** (or `gp2`) root volume (Free Tier covers up to 30 GiB EBS).

### Step F: Launch & Verify
1. Click **Launch instance**.
2. Wait until **Instance state = Running** and **Status check = 2/2 checks passed**.
3. Copy the **Public IPv4 address** (do **not** use the Private IPv4 address).

---

## 4. Precise Steps for Choosing Future AWS Services (M2–M8 Quick Reference)

* **Amazon S3 (M2):**
  * Bucket name must be **globally unique** lowercase (e.g., `snapcloud-<your-username>-2026`).
  * Keep **Block all public access = ON** (enabled); grant access via EC2 IAM Role and presigned URLs.
  * Region: same as your EC2 instance.
* **IAM Role for EC2 (M2):**
  * Trusted entity: **AWS Service → EC2**.
  * Permissions: create an inline/managed policy scoped to your bucket ARN (`arn:aws:s3:::snapcloud-<your-username>-2026/*`) for `s3:PutObject`, `s3:GetObject`, `s3:ListBucket`, `s3:DeleteObject`.
* **AWS Elastic Beanstalk (M3):**
  * Environment tier: **Web server environment**; Platform: **Python**; Instance type: **`t2.micro` / `t3.micro`**; Single-instance (free-tier friendly) or Load-balanced when testing scaling.
* **Amazon RDS (M3):**
  * Engine: **PostgreSQL**; Template: **Free tier**; DB instance class: **`db.t3.micro` / `db.t4g.micro`**; Public access: **No** (allow access only from your EB/EC2 security group on port `5432`).
* **AWS Lambda (M5):**
  * Runtime: **Python 3.12**; Trigger: **S3 (`All object create events`)**; Execution role: least-privilege S3 read + CloudWatch Logs write.
* **Amazon DynamoDB (M6):**
  * Capacity mode: **On-demand** (or Provisioned within 25 WCU/RCU Free Tier); Partition key: `image_id` (String).

---

## 5. Mandatory Cleanup Checklist (After Every Lab Session)

Always tear down billable resources as soon as you finish testing and capturing screenshots:

```bash
# Terminate EC2 instance
aws ec2 terminate-instances --instance-ids <INSTANCE_ID> --region <REGION>

# Delete RDS instance / Elastic Beanstalk environment / EKS cluster when idle
# (EKS control plane costs ~$0.10/hour — delete immediately after Week 11 verification!)
```
