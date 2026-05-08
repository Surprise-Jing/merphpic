from tools.llm import call_image_edit
from tools.image_tools import load_image_as_base64, save_image_from_url


class GenerateAgent:

    def __init__(self, output_dir: str = "outputs"):
        self.output_dir = output_dir

    def generate(
        self,
        image_path: str,
        prompt: str,
        negative_prompt: str,
        size: str = "2048*2048",
    ) -> str:
        image_base64 = load_image_as_base64(image_path)
        image_url = call_image_edit(
            image_base64=image_base64,
            prompt=prompt,
            negative_prompt=negative_prompt,
            size=size,
        )
        return save_image_from_url(image_url, self.output_dir)
