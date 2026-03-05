from fastapi import FastAPI, UploadFile, File
from fastapi.responses import StreamingResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
import zipfile
import io
from typing import List

app = FastAPI()

@app.get("/", response_class=HTMLResponse)
async def index():
    with open("index.html") as f:
        return f.read()

@app.post("/upload")
async def upload_images(files: List[UploadFile] = File(...)):
    zip_buffer = io.BytesIO()

    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        manifest_lines = ["filename,size_bytes"]

        for file in files:
            contents = await file.read()
            size = len(contents)
            zf.writestr(file.filename, contents)
            manifest_lines.append(f"{file.filename},{size}")

        manifest = "\n".join(manifest_lines)
        zf.writestr("manifest.csv", manifest)

    zip_buffer.seek(0)

    return StreamingResponse(
        zip_buffer,
        media_type="application/zip",
        headers={"Content-Disposition": "attachment; filename=images.zip"}
    )
