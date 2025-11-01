import os
import zipfile
import uuid
from pathlib import Path
from dotenv import load_dotenv
from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse

from app.utils.sandbox import run_in_sandbox

router = APIRouter(prefix="/upload", tags=["upload"])

BASE_UPLOAD_DIR = Path(os.getenv("BASE_UPLOAD_DIR", "zip_uploads")).resolve()
os.makedirs(BASE_UPLOAD_DIR, exist_ok=True)

@router.post("/zip")
async def upload_zip(file: UploadFile = File(...)):
    """
    Accepts a ZIP file, extracts it, runs the extracted code inside the Docker sandbox,
    and returns both the extracted file list and sandbox output.
    """
    # 1) Validate
    if not file.filename.endswith(".zip"):
        raise HTTPException(status_code=400, detail="Only .zip files are allowed")

    # 2) Paths
    upload_id = str(uuid.uuid4())[:8]
    upload_dir = os.path.join(BASE_UPLOAD_DIR, f"uploaded_zip_{upload_id}")
    extract_dir = os.path.join(upload_dir, "extracted")
    os.makedirs(extract_dir, exist_ok=True)

    # 3) Save ZIP
    zip_path = os.path.join(upload_dir, file.filename)
    with open(zip_path, "wb") as f:
        f.write(await file.read())

    # 4) Extract safely
    try:
        with zipfile.ZipFile(zip_path, "r") as zip_ref:
            for member in zip_ref.namelist():
                member_path = os.path.join(extract_dir, member)
                if not os.path.abspath(member_path).startswith(os.path.abspath(extract_dir)):
                    raise HTTPException(status_code=400, detail="Unsafe ZIP file path detected")
            zip_ref.extractall(extract_dir)
    except zipfile.BadZipFile:
        raise HTTPException(status_code=400, detail="Invalid ZIP file")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Unexpected error: {str(e)}")

    # 4b) If the ZIP creates a single top-level folder, descend into it
    subitems = [os.path.join(extract_dir, name) for name in os.listdir(extract_dir)]
    if len(subitems) == 1 and os.path.isdir(subitems[0]):
        extract_dir = subitems[0]  # e.g., ...\extracted\Zip test

    # 5) List extracted files
    extracted_files = []
    for root, _, files in os.walk(extract_dir):
        for fname in files:
            rel_path = os.path.relpath(os.path.join(root, fname), extract_dir)
            extracted_files.append(rel_path)

    # 6) Run in sandbox
    try:
        rc, out, err = run_in_sandbox(extract_dir)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Sandbox execution failed: {str(e)}")

    # 7) Return
    return JSONResponse({
        "message": "ZIP extracted and executed successfully",
        "upload_folder": upload_dir,
        "extracted_root": extract_dir,  # now shows ...\extracted\Zip test when applicable
        "extracted_files": extracted_files,
        "sandbox_output": {
            "exit_code": rc,
            "stdout": out,
            "stderr": err
        }
    })
