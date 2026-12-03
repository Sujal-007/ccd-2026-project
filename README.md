# 📸 SnapCloud — Progressive AWS Cloud Project
**Module:** Cloud Computing Development (Level 6 · CRN 17561)  
**Institution:** Leeds Beckett University · Delivered at The British College Nepal  
**Lecturer:** Sudan Pudasaini

---

## 🎯 Project Overview
**SnapCloud** is a progressive photo-upload and gallery cloud application built using **FastAPI** and **AWS services**. You start with a minimal single-VM IaaS prototype and evolve it milestone by milestone into a durable, event-driven, cost-optimised, automated cloud system.

> [!NOTE]
> **Coursework Alignment:** Your Practical Experience Report (50%) requires an **original** cloud web service and client application for top marks in *Development*. Use SnapCloud as your learning scaffold and starter architecture, then extend or adapt it with your own features, UML diagrams, and tests.

---

## 📚 Core Documents
* **[MILESTONES.md](MILESTONES.md)** — Full 8-milestone roadmap with weekly deliverables and acceptance criteria.
* **[AWS_SERVICE_SELECTION_GUIDE.md](AWS_SERVICE_SELECTION_GUIDE.md)** — Decision matrix and exact AWS Console/CLI steps to choose regions, Free-Tier instance types, security groups, S3, RDS, Lambda, and DynamoDB.
* **[Lab 1 Guide (EC2 + Local Disk)](week2-ec2-local/SNAPCLOUD_LAB_1_GUIDE.md)** — Step-by-step guide to build and deploy the starter app (`week2-ec2-local/`).

---

## 📁 Repository Structure

```text
snapcloud/
├── README.md                              ← Project overview (this file)
├── MILESTONES.md                          ← 8-stage project milestones & criteria
├── AWS_SERVICE_SELECTION_GUIDE.md         ← Precise guide for choosing AWS services
├── .gitignore                             ← Blocks .pem keys, .env, venv, tfstate
└── week2-ec2-local/                       ← Milestone 1 starter code & lab guide
    ├── SNAPCLOUD_LAB_1_GUIDE.md
    ├── main.py
    └── requirements.txt
```

---

## 🚀 Quick Start (Milestone 1)
```bash
cd week2-ec2-local
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```
Open `http://localhost:8000` for the web gallery client and `http://localhost:8000/docs` for the FastAPI Swagger API docs.
