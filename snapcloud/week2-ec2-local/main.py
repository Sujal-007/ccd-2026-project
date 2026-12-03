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
