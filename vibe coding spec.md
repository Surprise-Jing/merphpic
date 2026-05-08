PROJECT NAME: merchpic

GOAL:
Build an AI system that takes a user-uploaded image of a fandom merchandise item ("谷子") and automatically generates suitable promotional images ("营业图") without requiring detailed prompts from the user. The system must infer aesthetic intent from both image content and vague user instructions.

GENERAL PRINCIPLES:
- Agents over functions.
- Simple linear pipeline.
- Text reasoning before image generation.
- Prompt logic must live outside core code.
- Each agent must be independently runnable.
- System must be easy to extend with new agents.

TECH STACK:
- Python 3.10+
- FastAPI (API layer)
- Pillow (image processing)
- dotenv
- One multimodal LLM API
- One image generation API

FOLDER STRUCTURE:

vibe-agent/
│
├── app/
│   ├── main.py
│   └── api.py
│
├── agents/
│   ├── vision_agent.py
│   ├── vibe_agent.py
│   ├── prompt_agent.py
│   └── generate_agent.py
│
├── agents/system_prompts/
│   ├── vision.txt
│   ├── vibe.txt
│   ├── prompt.txt
│   └── critic.txt
│
├── schemas/
│   ├── aesthetic.py
│   └── prompt.py
│
├── workflows/
│   └── pipeline.py
│
├── tools/
│   ├── llm.py
│   └── image_tools.py
│
├── playground/
│   └── test_pipeline.py
│
├── outputs/
│
├── .env
└── README.md


PIPELINE OVERVIEW:

INPUT:
- image
- optional short user instruction

PROCESS:
VisionAgent
→ VibeAgent
→ PromptAgent
→ GenerateAgent

OUTPUT:
- generated promotional image
- intermediate reasoning artifacts


AGENT DEFINITIONS:

VisionAgent
-----------
INPUT:
- image_path

RESPONSIBILITY:
- Analyze image visually.
- Infer fandom character if possible.
- Detect product type.
- Extract color palette.
- Infer emotional tone.
- Infer suitable promotion scenarios.

OUTPUT SCHEMA:
{
  character: str,
  product_type: str,
  color_palette: str,
  mood: str,
  visual_features: list[str],
  suggested_scene: str
}

REQUIREMENTS:
- Must call multimodal LLM.
- Must load system prompt from agents/system_prompts/vision.txt.
- No hardcoded prompt text inside code.


VibeAgent
---------
INPUT:
- aesthetic_profile
- user_message

RESPONSIBILITY:
- Translate vague intent into aesthetic design language.
- Expand implicit emotional intent.
- Produce multiple promotion concepts.

OUTPUT SCHEMA:
{
  concepts: [
    {
      name: str,
      description: str,
      aesthetic_keywords: list[str],
      lighting_style: str,
      composition_style: str
    }
  ]
}

REQUIREMENTS:
- Always produce exactly 3 concepts.
- Must load system prompt from vibe.txt.


PromptAgent
-----------
INPUT:
- selected_concept
- aesthetic_profile

RESPONSIBILITY:
- Convert concept into executable generation prompt.
- Produce positive prompt.
- Produce negative prompt.
- Produce layout instructions.

OUTPUT SCHEMA:
{
  prompt: str,
  negative_prompt: str,
  layout: str
}

REQUIREMENTS:
- Must load prompt.txt.
- Must not call image generation directly.


GenerateAgent
-------------
INPUT:
- prompt
- negative_prompt

RESPONSIBILITY:
- Call image generation model.
- Save result to outputs/.
- Return file path.

OUTPUT:
{
  image_path: str
}

REQUIREMENTS:
- No reasoning logic.
- Only generation.


WORKFLOW IMPLEMENTATION:

File: workflows/pipeline.py

FUNCTION:
run_pipeline(image_path: str, user_message: str)

STEPS:
1. vision_agent.analyze()
2. vibe_agent.translate()
3. select first concept by default
4. prompt_agent.compose()
5. generate_agent.generate()
6. return final image path + metadata


TOOLS:

tools/llm.py
------------
Provide:
- call_llm(messages)
- call_vision_llm(image, messages)

All API keys read from .env.

tools/image_tools.py
--------------------
Provide:
- load_image(path)
- save_image(image, path)


SCHEMAS:

schemas/aesthetic.py
--------------------
Define AestheticProfile dataclass.

schemas/prompt.py
-----------------
Define PromptPackage dataclass.


API LAYER:

app/api.py
----------
Endpoint:

POST /generate

FORM DATA:
- image file
- optional text message

RETURN:
{
  image_path,
  aesthetic_profile,
  concepts
}


PLAYGROUND:

playground/test_pipeline.py
---------------------------
Must allow running pipeline locally with a single image.


SYSTEM PROMPT RULES:

- All prompts stored as .txt files.
- Agents must load prompts dynamically.
- Prompts must never be embedded directly in Python code.


OUTPUT RULES:

- All generated images saved in outputs/.
- Filenames must be unique.
- Intermediate JSON outputs saved for debugging.


CODING RULES:

- Use classes for agents.
- Keep files under 200 lines.
- No global state.
- No async required.
- Prefer readability over abstraction.
- Do not introduce frameworks beyond listed stack.


FIRST IMPLEMENTATION TARGET:

Minimum working system that:
1. Accepts an image.
2. Produces aesthetic analysis.
3. Generates three promotion concepts.
4. Generates one promotional image automatically.