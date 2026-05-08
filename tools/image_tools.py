import base64
import os
import uuid
from pathlib import Path

import httpx


def load_image_as_base64(image_path: str) -> str:
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def save_image_from_url(url: str, output_dir: str = "outputs") -> str:
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    filename = f"{uuid.uuid4().hex}.png"
    filepath = os.path.join(output_dir, filename)
    response = httpx.get(url, timeout=60.0)
    response.raise_for_status()
    with open(filepath, "wb") as f:
        f.write(response.content)
    return filepath
