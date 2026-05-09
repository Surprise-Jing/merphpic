import asyncio
import os
import uuid
from pathlib import Path

from fastapi import APIRouter, File, Form, UploadFile, HTTPException

from schemas.aesthetic import AestheticProfile
from schemas.prompt import Concept
from workflows.pipeline import analyze_image, confirm_character
from agents.vibe_agent import VibeAgent
from agents.prompt_agent import PromptAgent
from agents.generate_agent import GenerateAgent

router = APIRouter()

UPLOAD_DIR = "outputs/uploads"

_profile_cache: dict[str, AestheticProfile] = {}
_concepts_cache: dict[str, list[Concept]] = {}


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
    profile = await asyncio.to_thread(analyze_image, upload_path)
    _profile_cache[filename] = profile
    return {
        "image_id": filename,
        "aesthetic_profile": profile.to_dict(),
    }


@router.post("/concepts")
async def get_concepts(
    image_id: str = Form(...),
    confirmed_character: str = Form(default=""),
    message: str = Form(default=""),
):
    upload_path = os.path.join(UPLOAD_DIR, image_id)
    if not os.path.exists(upload_path):
        raise HTTPException(status_code=404, detail="image_id not found")

    profile = _profile_cache.get(image_id)
    if profile is None:
        profile = await asyncio.to_thread(analyze_image, upload_path)
        _profile_cache[image_id] = profile
    profile = confirm_character(profile, confirmed_character)

    vibe_agent = VibeAgent()
    concepts = await asyncio.to_thread(vibe_agent.translate, profile, message)
    _concepts_cache[image_id] = concepts
    concepts_data = [
        {
            "name": c.name,
            "description": c.description,
            "aesthetic_keywords": c.aesthetic_keywords,
            "lighting_style": c.lighting_style,
            "composition_rules": c.composition_rules.to_dict(),
            "background_complexity": c.background_complexity,
        }
        for c in concepts
    ]
    return {"concepts": concepts_data}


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
        image_id, upload_path = await _save_upload(image)
    else:
        raise HTTPException(status_code=400, detail="Provide image or image_id")

    try:
        profile = _profile_cache.get(image_id)
        if profile is None:
            profile = await asyncio.to_thread(analyze_image, upload_path)
            _profile_cache[image_id] = profile
        profile = confirm_character(profile, confirmed_character)

        concepts = _concepts_cache.get(image_id)
        if concepts is None:
            vibe_agent = VibeAgent()
            concepts = await asyncio.to_thread(vibe_agent.translate, profile, message)
            _concepts_cache[image_id] = concepts

        selected = concepts[concept_index]

        prompt_agent = PromptAgent()
        prompt_package = await asyncio.to_thread(prompt_agent.compose, selected, profile)

        generate_agent = GenerateAgent()
        result_path = await asyncio.to_thread(
            generate_agent.generate,
            upload_path,
            prompt_package.prompt,
            prompt_package.negative_prompt,
        )

        concepts_data = [
            {
                "name": c.name,
                "description": c.description,
                "aesthetic_keywords": c.aesthetic_keywords,
                "lighting_style": c.lighting_style,
                "composition_rules": c.composition_rules.to_dict(),
                "background_complexity": c.background_complexity,
            }
            for c in concepts
        ]
        result = {
            "image_path": result_path,
            "aesthetic_profile": profile.to_dict(),
            "concepts": concepts_data,
            "selected_concept": concepts_data[concept_index],
            "prompt_package": {
                "prompt": prompt_package.prompt,
                "negative_prompt": prompt_package.negative_prompt,
                "layout": prompt_package.layout,
            },
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Pipeline error: {str(e)}")

    return result
