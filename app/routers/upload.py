import os
import zipfile
import uuid
import shutil
from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse

router = APIRouter(prefix="/upload", tags=["upload"])

# Base directory for ZIP uploads (change this path to your system)
BASE_UPLOAD_DIR = r"C:\Users\mfaza\Desktop\FYP Codebase\mas-backend\zip_uploads"

# Ensure base directory exists
os.makedirs(BASE_UPLOAD_DIR, exist_ok=True)

@router.post("/zip")
async def upload_zip(file: UploadFile = File(...)):
    """
    Accepts a ZIP file, saves it to BASE_UPLOAD_DIR,
    extracts it into a subfolder, and returns the list of files.
    """

    # Validate file extension
    if not file.filename.endswith(".zip"):
        raise HTTPException(status_code=400, detail="Only .zip files are allowed")

    # Create a unique folder for this upload
    upload_id = str(uuid.uuid4())[:8]  # short unique id
    upload_dir = os.path.join(BASE_UPLOAD_DIR, f"uploaded_zip_{upload_id}")
    os.makedirs(upload_dir, exist_ok=True)

    # Save the uploaded ZIP file
    zip_path = os.path.join(upload_dir, file.filename)
    with open(zip_path, "wb") as f:
        f.write(await file.read())

    # Create folder for extracted contents
    extract_dir = os.path.join(upload_dir, "extracted")
    os.makedirs(extract_dir, exist_ok=True)

    try:
        # Extract ZIP safely
        with zipfile.ZipFile(zip_path, "r") as zip_ref:
            # Security check: avoid Zip Slip
            for member in zip_ref.namelist():
                member_path = os.path.join(extract_dir, member)
                if not os.path.abspath(member_path).startswith(os.path.abspath(extract_dir)):
                    raise HTTPException(status_code=400, detail="Unsafe ZIP file path detected")
            zip_ref.extractall(extract_dir)

        # List extracted files
        extracted_files = []
        for root, _, files in os.walk(extract_dir):
            for fname in files:
                rel_path = os.path.relpath(os.path.join(root, fname), extract_dir)
                extracted_files.append(rel_path)

        return JSONResponse({
            "message": "ZIP extracted successfully",
            "upload_folder": upload_dir,
            "extracted_files": extracted_files
        })

    except zipfile.BadZipFile:
        raise HTTPException(status_code=400, detail="Invalid ZIP file")

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Unexpected error: {str(e)}")
