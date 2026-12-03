# 📸 SnapCloud Lab 1: Build & Deploy Your First Cloud App on AWS EC2
**Module:** Cloud Computing Development (Level 6 · CRN 17561)  
**Institution:** Leeds Beckett University · Delivered at The British College Nepal  
**Lecturer:** Sudan Pudasaini  

---

## 🎯 Lab Objectives
By the end of this lab, you will:
1. **Build a Simple Cloud Microservice:** Create a Python **FastAPI** web service with `POST /upload`, `GET /gallery`, and `GET /health` endpoints.
2. **Build a Web Client:** Serve a browser-based upload & gallery UI that communicates with your API.
3. **Test Locally & Explore OpenAPI Docs:** Verify your endpoints using both the browser and FastAPI's built-in `/docs` Swagger interface.
4. **Deploy to AWS IaaS (EC2):** Launch an Ubuntu `t2.micro` instance, configure its Security Group, and run your app live on the internet.
5. **Discover Stateful VM Limitations:** Observe why storing files on an EC2 instance's local disk (`/tmp/uploads`) is fragile—setting up our move to Amazon S3 in the next lab.

```
[ Laptop Browser (Client) ]
           │  HTTP :8000
           ▼
[ AWS EC2 t2.micro (Ubuntu) ]
   ├── FastAPI + Uvicorn (Service)
   └── /tmp/uploads/     (Local Disk — fragile!)
```

> [!TIP]
> **How This Connects to Your Coursework:** Your module coursework requires both a **cloud web service** and a **client application**. In this lab, FastAPI provides the REST service and the HTML/JS page acts as your web client.

---

## 📋 Prerequisites
- Python 3.10+ installed locally (or the CCD course Docker container).
- An active **AWS account** (Free Tier) and **AWS CLI** configured (`aws configure`), or access to the AWS Management Console.
- Your GitHub Classroom repository (`ccd-2026-<username>`) cloned locally.
- An EC2 SSH key pair (`.pem` file with `chmod 400`).

---

## 🛠️ Task 1: Create the Project Structure (5 Mins)

Inside your cloned GitHub Classroom repository, create the Week 2 SnapCloud folder:

```bash
mkdir -p snapcloud/week2-ec2-local
cd snapcloud/week2-ec2-local
```

Create `requirements.txt`:

```txt
fastapi>=0.115.0
uvicorn[standard]>=0.30.0
python-multipart>=0.0.9
```

---

## 💻 Task 2: Build the Simple SnapCloud App (20 Mins)

Create `main.py` in `snapcloud/week2-ec2-local/`:

```python
from pathlib import Path
import socket
import uuid

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse, HTMLResponse

UPLOAD_DIR = Path("/tmp/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".webp"}

app = FastAPI(title="SnapCloud API", version="0.1.0")


@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "host": socket.gethostname(),
        "storage": str(UPLOAD_DIR),
    }


@app.post("/upload")
async def upload_image(file: UploadFile = File(...)):
    original_name = Path(file.filename or "").name
    ext = Path(original_name).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type '{ext}'. Allowed: {sorted(ALLOWED_EXTENSIONS)}",
        )

    saved_name = f"{uuid.uuid4().hex[:8]}_{original_name}"
    dest = UPLOAD_DIR / saved_name
    contents = await file.read()
    dest.write_bytes(contents)

    return {
        "message": "Uploaded to local EC2 disk (/tmp/uploads)",
        "filename": saved_name,
        "size_bytes": len(contents),
        "url": f"/uploads/{saved_name}",
    }


@app.get("/gallery")
def list_gallery():
    files = sorted(
        (p for p in UPLOAD_DIR.iterdir() if p.is_file()),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    return {
        "count": len(files),
        "images": [
            {
                "filename": p.name,
                "size_bytes": p.stat().st_size,
                "url": f"/uploads/{p.name}",
            }
            for p in files
        ],
    }


@app.get("/uploads/{filename}")
def get_image(filename: str):
    safe_name = Path(filename).name
    target = UPLOAD_DIR / safe_name
    if not target.is_file():
        raise HTTPException(status_code=404, detail="Image not found")
    return FileResponse(target)


@app.get("/", response_class=HTMLResponse)
def home():
    hostname = socket.gethostname()
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>SnapCloud · Lab 1</title>
  <style>
    body {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: #0b0f19;
      color: #f8fafc;
      margin: 0;
      padding: 32px 16px;
    }}
    .container {{ max-width: 820px; margin: 0 auto; }}
    .card {{
      background: #111827;
      border: 1px solid #1f2937;
      border-radius: 12px;
      padding: 24px;
      margin-bottom: 24px;
    }}
    h1 {{ margin: 0 0 6px 0; color: #38bdf8; }}
    .meta {{ color: #94a3b8; font-size: 14px; margin-bottom: 16px; }}
    .upload-row {{ display: flex; gap: 12px; flex-wrap: wrap; align-items: center; }}
    button {{
      background: #0284c7;
      color: #fff;
      border: none;
      padding: 10px 18px;
      border-radius: 8px;
      font-weight: 600;
      cursor: pointer;
    }}
    button:hover {{ background: #0369a1; }}
    .grid {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
      gap: 16px;
      margin-top: 16px;
    }}
    .thumb {{
      background: #1e293b;
      border-radius: 8px;
      padding: 8px;
      font-size: 12px;
      word-break: break-all;
    }}
    .thumb img {{
      width: 100%;
      height: 140px;
      object-fit: cover;
      border-radius: 6px;
      display: block;
      margin-bottom: 6px;
    }}
    #status {{ margin-top: 12px; font-size: 14px; color: #4ade80; }}
  </style>
</head>
<body>
  <div class="container">
    <div class="card">
      <h1>SnapCloud v0.1</h1>
      <div class="meta">Host: <code>{hostname}</code> · Storage: <code>/tmp/uploads</code> (Local Disk)</div>
      <form id="uploadForm" class="upload-row">
        <input type="file" id="fileInput" accept="image/*" required />
        <button type="submit">Upload Photo</button>
      </form>
      <div id="status"></div>
    </div>

    <div class="card">
      <h2 style="margin-top: 0;">Gallery</h2>
      <div id="gallery" class="grid">Loading...</div>
    </div>
  </div>

  <script>
    async function loadGallery() {{
      const res = await fetch('/gallery');
      const data = await res.json();
      const el = document.getElementById('gallery');
      if (!data.images.length) {{
        el.innerHTML = '<p style="color:#94a3b8;">No photos uploaded yet.</p>';
        return;
      }}
      el.innerHTML = data.images.map(img => `
        <div class="thumb">
          <img src="${{img.url}}" alt="${{img.filename}}" />
          <div>${{img.filename}}</div>
        </div>
      `).join('');
    }}

    document.getElementById('uploadForm').addEventListener('submit', async (e) => {{
      e.preventDefault();
      const input = document.getElementById('fileInput');
      if (!input.files.length) return;
      const formData = new FormData();
      formData.append('file', input.files[0]);
      const status = document.getElementById('status');
      status.textContent = 'Uploading...';
      const res = await fetch('/upload', {{ method: 'POST', body: formData }});
      const data = await res.json();
      status.textContent = res.ok ? data.message : (data.detail || 'Upload failed');
      input.value = '';
      loadGallery();
    }});

    loadGallery();
  </script>
</body>
</html>"""
```

---

## 🧪 Task 3: Run and Test Locally (15 Mins)

### Step 3.1: Create a Virtual Environment & Install Dependencies
```bash
python3 -m venv .venv
source .venv/bin/activate        # On Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Step 3.2: Start the Server
```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### Step 3.3: Verify Every Endpoint
1. **Browser Gallery Client:** Open `http://localhost:8000` and upload 1–2 test images (`.png` or `.jpg`).
2. **Interactive API Docs:** Open `http://localhost:8000/docs` to see FastAPI's auto-generated Swagger UI.
3. **CLI Check:** In a second terminal, test the JSON endpoints:
   ```bash
   curl http://localhost:8000/health
   curl http://localhost:8000/gallery
   ```

Press `Ctrl+C` in the server terminal once local testing passes.

---

## ☁️ Task 4: Deploy SnapCloud to AWS EC2 (30 Mins)

### Step 4.1: Launch an EC2 Instance (Free Tier)
In the **AWS Management Console** (or via **AWS CLI**):
1. Launch an **Ubuntu Server 22.04 / 24.04 LTS** instance (`t2.micro`).
2. Select your SSH key pair (`.pem`).
3. Create/attach a **Security Group** with these **Inbound Rules**:
   - **SSH (`TCP 22`)** — Source: `My IP` (recommended)
   - **Custom TCP (`TCP 8000`)** — Source: `0.0.0.0/0` (so your browser can reach SnapCloud)

*(Optional CLI snippet if using AWS CLI:)*
```bash
# Replace <KEY_NAME> and <SG_ID> with your key pair and security group ID
aws ec2 run-instances \
  --image-id resolve:ssm:/aws/service/canonical/ubuntu/server/22.04/stable/current/amd64/hvm/ebs-gp2/ami-id \
  --count 1 \
  --instance-type t2.micro \
  --key-name <KEY_NAME> \
  --security-group-ids <SG_ID>
```

### Step 4.2: Copy Your App to EC2 & Connect via SSH
Note your EC2 instance's **Public IPv4 address** (`<EC2_PUBLIC_IP>`):

```bash
# Copy project files from your laptop to EC2
scp -i ~/.ssh/<YOUR_KEY>.pem main.py requirements.txt ubuntu@<EC2_PUBLIC_IP>:~/

# SSH into the EC2 instance
ssh -i ~/.ssh/<YOUR_KEY>.pem ubuntu@<EC2_PUBLIC_IP>
```

### Step 4.3: Install Python & Run SnapCloud on EC2
Inside your EC2 SSH session:

```bash
sudo apt-get update
sudo apt-get install -y python3-venv python3-pip

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Run SnapCloud in the background so it keeps running after you check logs
nohup uvicorn main:app --host 0.0.0.0 --port 8000 > snapcloud.log 2>&1 &

# Verify it is listening
curl http://localhost:8000/health
```

### Step 4.4: Test Live from Your Laptop Browser
Open:
👉 **`http://<EC2_PUBLIC_IP>:8000`**

Upload an image from your laptop or phone and confirm it appears in the gallery! Notice that **Host** now shows your EC2 private hostname (`ip-...`) instead of your laptop name.

---

## 🧠 Task 5: Architecture Reflection & Cleanup (10 Mins)

### Answer These Questions in Your `REFLECTION.md`
1. **The Fragile Storage Problem:** Look at `UPLOAD_DIR = Path("/tmp/uploads")`. What happens to all user photos if:
   - You terminate this EC2 instance and launch a replacement?
   - You scale out to **2 EC2 instances** behind a Load Balancer?
2. **AI Exploration Task:** Ask an AI assistant: *"What are the advantages of storing user uploads in Amazon S3 instead of EC2 local disk?"* — summarize what you verified and learned.

### Clean Up AWS Resources (Avoid Unnecessary Charges)
When you finish capturing screenshots for your submission:
- Stop or terminate your `t2.micro` EC2 instance from the AWS Console or CLI (`aws ec2 terminate-instances --instance-ids <INSTANCE_ID>`).

---

## 📦 GitHub Submission Checklist (5 Mins)

In your repository (`ccd-2026-<username>`), ensure you have:
- `snapcloud/week2-ec2-local/main.py`
- `snapcloud/week2-ec2-local/requirements.txt`
- `screenshots/` containing:
  1. Local browser screenshot (`localhost:8000` with uploaded photo)
  2. Live AWS EC2 browser screenshot (`http://<EC2_PUBLIC_IP>:8000`)
  3. Terminal output of `curl http://<EC2_PUBLIC_IP>:8000/gallery`
- `REFLECTION.md` at repo root (at least 5 lines, documenting your architecture findings and how you used/verified AI assistance)

Commit and push:
```bash
git add snapcloud/week2-ec2-local/ screenshots/ REFLECTION.md
git commit -m "feat(snapcloud-lab1): build FastAPI upload app and deploy on AWS EC2"
git push origin main
```
