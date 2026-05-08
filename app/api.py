import os
import uuid
from pathlib import Path

from fastapi import APIRouter, File, Form, UploadFile, HTTPException

from workflows.pipeline import analyze_image, confirm_character, generate_from_profile, run_pipeline

router = APIRouter()

UPLOAD_DIR = "outputs/uploads"


async def _save_upload(image: UploadFile) -> tuple[str, str]:
    if not image.content_type or not image.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image")
    Path(UPLOAD_DIR).mkdir(parents=True, exist_ok=True)
    ext = Path(image.filename or "upload.png").suffix or ".png"
    filename = f"{uuid.uuid4().hex}{ext}"
    upload_path = os.path.join(UPLOAD_DIR, filename)
    content = await image.read()
    with open(upload_path, "wb") as f:
        f.write(content)
    return filename, upload_path


@router.post("/analyze")
async def analyze_merch(
    image: UploadFile = File(...),
):
    filename, upload_path = await _save_upload(image)
    profile = analyze_image(upload_path)
    return {
        "image_id": filename,
        "aesthetic_profile": profile.to_dict(),
    }


@router.post("/generate")
async def generate_image(
    image: UploadFile = File(default=None),
    image_id: str = Form(default=""),
    message: str = Form(default=""),
    concept_index: int = Form(default=0),
    confirmed_character: str = Form(default=None),
):
    if image_id:
        upload_path = os.path.join(UPLOAD_DIR, image_id)
        if not os.path.exists(upload_path):
            raise HTTPException(status_code=404, detail="image_id not found")
    elif image:
        _, upload_path = await _save_upload(image)
    else:
        raise HTTPException(status_code=400, detail="Provide image or image_id")

    try:
        result = run_pipeline(
            image_path=upload_path,
            user_message=message,
            concept_index=concept_index,
            confirmed_character=confirmed_character,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Pipeline error: {str(e)}")

    return result
