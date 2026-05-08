import os
from openai import OpenAI
from dashscope import MultiModalConversation
import dashscope
from dotenv import load_dotenv

load_dotenv()

_API_KEY = os.getenv("DASHSCOPE_API_KEY")
_BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"

dashscope.base_http_api_url = "https://dashscope.aliyuncs.com/api/v1"


def _get_client() -> OpenAI:
    return OpenAI(api_key=_API_KEY, base_url=_BASE_URL)


def call_llm(system_prompt: str, user_message: str) -> str:
    client = _get_client()
    response = client.chat.completions.create(
        model="qwen-max",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ],
        temperature=0.7,
    )
    return response.choices[0].message.content


def call_vision_llm(system_prompt: str, image_base64: str, user_message: str) -> str:
    client = _get_client()
    response = client.chat.completions.create(
        model="qwen-vl-max",
        messages=[
            {"role": "system", "content": system_prompt},
            {
                "role": "user",
                "content": [
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/png;base64,{image_base64}"
                        },
                    },
                    {"type": "text", "text": user_message},
                ],
            },
        ],
    )
    return response.choices[0].message.content


def call_image_edit(
    image_base64: str,
    prompt: str,
    negative_prompt: str,
    size: str = "2048*2048",
) -> str:
    messages = [
        {
            "role": "user",
            "content": [
                {"image": f"data:image/png;base64,{image_base64}"},
                {"text": prompt},
            ],
        }
    ]
    response = MultiModalConversation.call(
        api_key=_API_KEY,
        model="qwen-image-2.0-pro",
        messages=messages,
        result_format="message",
        stream=False,
        watermark=False,
        prompt_extend=True,
        negative_prompt=negative_prompt,
        size=size,
    )
    if response.status_code != 200:
        raise RuntimeError(
            f"Image edit failed: {response.code} - {response.message}"
        )
    content = response.output.choices[0].message.content
    for item in content:
        if isinstance(item, dict) and "image" in item:
            return item["image"]
    raise ValueError(f"No image URL in response: {content}")
