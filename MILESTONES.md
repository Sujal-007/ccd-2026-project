# 🏁 SnapCloud Project Milestones

Each milestone upgrades **SnapCloud** from a fragile single-VM prototype into a durable, automated, cost-optimised cloud architecture. Complete each milestone in order and commit your work + screenshots to your repository.

> [!IMPORTANT]
> **Coursework Alignment (Practical Experience Report — 50%, due 18 Dec 2026 16:30):**
> Your report requires an **original** cloud web service + client application for top marks in *Development* (15%). Use these milestones to learn each AWS architecture pattern, then customize or extend the application (e.g., new domain, extra endpoints, authentication, UML diagrams, automated tests) so your final submission is demonstrably your own work.

---

## Milestone Overview

| Milestone | Target Week | Folder | Core Deliverable | AWS Services Used |
| :--- | :--- | :--- | :--- | :--- |
| **M1: Single-VM IaaS Prototype** | Week 2 | `week2-ec2-local/` | FastAPI upload/gallery app running on EC2 with `/tmp/uploads` | EC2 (`t2.micro`), Security Group |
| **M2: Durable Object Storage & VPC** | Week 3 | `week3-s3-vpc/` | Replace local disk with Amazon S3 + IAM Role + VPC networking | S3, IAM Instance Profile, VPC |
| **M3: Managed PaaS & Relational DB** | Week 4 | `week4-eb-rds/` | Deploy via Elastic Beanstalk + store image metadata in PostgreSQL | Elastic Beanstalk, RDS PostgreSQL |
| **M4: REST API & Presigned URLs** | Week 6 | `week6-rest-api/` | Secure download/share/delete endpoints using S3 presigned URLs | S3 Presigned URLs, FastAPI OpenAPI |
| **M5: Event-Driven Processing** | Week 8 | `week8-lambda/` | Auto-generate thumbnails/metadata on S3 upload via Lambda | S3 Event Notifications, AWS Lambda, CloudWatch |
| **M6: NoSQL & CDN Cost Optimisation** | Week 9 | `week9-dynamodb-cloudfront/` | Migrate metadata from RDS to DynamoDB + add CloudFront CDN | DynamoDB, CloudFront, Cost Explorer |
| **M7: IaC & CI/CD Automation** | Week 10 | `week10-terraform-cicd/` | Provision full stack with Terraform + auto-deploy via GitHub Actions | Terraform, IAM, GitHub Actions |
| **M8: Containers & Kubernetes** | Week 11 | `week11-kubernetes/` | Containerize app, push to ECR, deploy multi-replica on EKS | Docker, Amazon ECR, Amazon EKS |

---

## Detailed Acceptance Criteria

### M1 — Single-VM IaaS Prototype (`week2-ec2-local/`)
- **Code:** `main.py` (`GET /health`, `POST /upload`, `GET /gallery`, `GET /uploads/{filename}`, `GET /`) and `requirements.txt`.
- **Verification:**
  - App runs locally on `http://localhost:8000` and `/docs` loads Swagger UI.
  - App runs on an AWS EC2 Ubuntu `t2.micro` instance and is reachable from a laptop browser via `http://<EC2_PUBLIC_IP>:8000`.
- **Evidence:** Screenshots of local UI, live EC2 UI, `curl /gallery` output, and `REFLECTION.md` explaining why local EC2 disk storage fails when instances restart or scale.

### M2 — Durable Object Storage & VPC (`week3-s3-vpc/`)
- **Code:** Replace `/tmp/uploads` writes with `boto3` S3 `put_object` / `list_objects_v2`.
- **Security:** Use an **IAM Role (Instance Profile)** attached to EC2—never hardcode AWS access keys in code.
- **Verification:** Terminate/recreate EC2 instance and confirm previously uploaded photos remain intact in the gallery.

### M3 — Managed PaaS & Relational DB (`week4-eb-rds/`)
- **Deployment:** Deploy the FastAPI service using AWS Elastic Beanstalk (`eb init`, `eb create`, `eb deploy`).
- **Database:** Store image metadata (`id`, `filename`, `s3_key`, `size_bytes`, `uploaded_at`) in Amazon RDS (PostgreSQL Free Tier).

### M4 — REST API & Presigned URLs (`week6-rest-api/`)
- **Endpoints:** Add `GET /share/{id}` (returns time-limited S3 presigned URL) and `DELETE /image/{id}` (removes DB record + S3 object).
- **Verification:** Keep the S3 bucket **100% private** (Block Public Access enabled) while still serving images securely via presigned URLs.

### M5 — Event-Driven Processing (`week8-lambda/`)
- **Trigger:** Configure S3 `ObjectCreated` event notification to invoke an AWS Lambda function.
- **Function:** Lambda processes newly uploaded images (e.g., generates thumbnail or extracts dimensions) and logs execution in CloudWatch.

### M6 — NoSQL & CDN Cost Optimisation (`week9-dynamodb-cloudfront/`)
- **Migration:** Replace RDS PostgreSQL with Amazon DynamoDB (on-demand / Free Tier) for metadata.
- **Delivery:** Place Amazon CloudFront in front of S3.
- **Verification:** Compare monthly estimated cost in AWS Cost Explorer / Pricing Calculator before and after optimisation.

### M7 — Infrastructure as Code & CI/CD (`week10-terraform-cicd/`)
- **IaC:** Define S3, DynamoDB, Lambda, and IAM roles in Terraform (`.tf` files); verify `terraform plan` and `terraform apply`.
- **CI/CD:** Add `.github/workflows/deploy.yml` so pushes to `main` run linting/tests and deploy automatically.

### M8 — Containers & Kubernetes (`week11-kubernetes/`)
- **Container:** Write a `Dockerfile`, build the image, and push it to Amazon ECR (or Docker Hub).
- **Orchestration:** Deploy with `Deployment` (2–3 replicas) and `Service` YAML manifests on local `minikube` and/or AWS EKS; verify pod self-healing by deleting a pod.
