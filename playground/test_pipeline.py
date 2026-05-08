"""
Local pipeline runner with interactive character confirmation.

Usage:
    python playground/test_pipeline.py <image_path> [message]
"""
import sys
import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from workflows.pipeline import analyze_image, confirm_character, generate_from_profile


def main():
    if len(sys.argv) < 2:
        print("Usage: python playground/test_pipeline.py <image_path> [message]")
        print("Example: python playground/test_pipeline.py my_badge.png 帅气一点")
        sys.exit(1)

    image_path = sys.argv[1]
    user_message = sys.argv[2] if len(sys.argv) > 2 else ""

    if not Path(image_path).exists():
        print(f"Error: Image not found: {image_path}")
        sys.exit(1)

    print(f"Input image: {image_path}")
    print(f"User message: {user_message or '(none)'}")
    print("-" * 50)

    print("\n[Phase 1] Analyzing image...")
    profile = analyze_image(image_path)

    print("\n=== Character Candidates ===")
    for i, c in enumerate(profile.possible_characters):
        print(f"  {i + 1}. {c.name} ({c.confidence:.2f})")

    print("\nOptions:")
    print("  Enter number to confirm, type a name to override, or press Enter to skip")
    choice = input("> ").strip()

    if choice == "":
        confirmed = ""
    elif choice.isdigit() and 1 <= int(choice) <= len(profile.possible_characters):
        confirmed = profile.possible_characters[int(choice) - 1].name
    else:
        confirmed = choice

    profile = confirm_character(profile, confirmed)
    print(f"\nConfirmed character: {profile.confirmed_character or '(generic mode)'}")

    print("\n[Phase 2] Generating image...")
    result = generate_from_profile(profile, image_path, user_message)

    print("\n=== Aesthetic Profile ===")
    print(json.dumps(result["aesthetic_profile"], ensure_ascii=False, indent=2))

    print("\n=== Concepts ===")
    for i, concept in enumerate(result["concepts"]):
        print(f"\n  [{i}] {concept['name']}: {concept['description']}")

    print(f"\n=== Selected Concept ===")
    print(f"  {result['selected_concept']['name']}")

    print(f"\n=== Prompt Package ===")
    print(json.dumps(result["prompt_package"], ensure_ascii=False, indent=2))

    print(f"\n=== Output ===")
    print(f"  Generated image: {result['image_path']}")
    print("\nDone!")


if __name__ == "__main__":
    main()
