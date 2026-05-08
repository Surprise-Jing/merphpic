import os
import uuid
from pathlib import Path

from fastapi import APIRouter, File, Form, UploadFile, HTTPException

from workflows.pipeline import run_pipeline

router = APIRouter()

UPLOAD_DIR = "outputs/uploads"


@router.post("/generate")
async def generate_image(
    image: UploadFile = File(...),
    message: str = Form(default=""),
    concept_index: int = Form(default=0),
):
    if not image.content_type or not image.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image")

    Path(UPLOAD_DIR).mkdir(parents=True, exist_ok=True)
    ext = Path(image.filename or "upload.png").suffix or ".png"
    filename = f"{uuid.uuid4().hex}{ext}"
    upload_path = os.path.join(UPLOAD_DIR, filename)

    content = await image.read()
    with open(upload_path, "wb") as f:
        f.write(content)

    try:
        result = run_pipeline(
            image_path=upload_path,
            user_message=message,
            concept_index=concept_index,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Pipeline error: {str(e)}")

    return result
