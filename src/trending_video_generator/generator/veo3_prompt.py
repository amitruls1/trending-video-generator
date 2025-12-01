"""Generate Veo 3–optimized video prompts using Google Gemini."""

from __future__ import annotations

import os

import google.generativeai as genai

VEO3_TEMPLATE = """\
Create a 1080x1920 vertical cinematic video, 12–15 seconds long.

STYLE:
Ultra-cinematic, hyper-detailed, smooth motion, shallow depth of field, subtle film grain, rich color grading.

CAMERA:
Dynamic sweeping camera, slow push-ins, orbiting close-ups, fast punch-zoom for emphasis.

LIGHTING:
Soft volumetric rays, dramatic contrast, warm highlights, ambient atmospheric glow.

SCENE:
{scene_description}

MOTION:
Add particles, dust, lens flares, dynamic foreground depth.

HOOK:
Begin with a visually striking, fast motion moment to grab attention in the first 1 second.

EDITING:
Fast pacing, modern transitions, text-safe layouts (no baked-in text).

OUTPUT:
Vertical 9:16, 1080x1920, cinematic short-form video.
"""

SCENE_SYSTEM_PROMPT = """\
Create a vivid 3-5 sentence description of a visually stunning scene for a short vertical video about the topic below.

Focus on:
- Beautiful lighting and rich colors  
- Smooth camera movements (sweeping shots, close-ups)
- An attention-grabbing opening moment
- Family-friendly, brand-safe content

Write ONLY the scene description, no titles or commentary.

Topic: """


def _configure_gemini() -> None:
    """Configure the Gemini API with the user's key."""
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError("GOOGLE_API_KEY environment variable is required.")
    genai.configure(api_key=api_key)


def _create_fallback_scene(topic: str) -> str:
    """Create a generic but usable scene description when API fails."""
    clean_topic = topic.lstrip("#").strip()
    return (
        f"A dynamic montage showcasing {clean_topic} with smooth camera movements. "
        f"Opens with a dramatic wide shot, then transitions to detailed close-ups "
        f"with soft volumetric lighting. Rich colors and subtle motion blur create "
        f"an engaging, cinematic feel perfect for social media."
    )


async def generate_veo3_prompt(topic: str) -> str:
    """
    Generate a Veo 3–optimized prompt for the given trending topic.

    Uses Google Gemini to create a vivid scene description, then fills the template.
    Returns the full prompt string ready for Veo 3.
    """
    _configure_gemini()

    # Use gemini-2.5-pro for best quality scene descriptions
    model = genai.GenerativeModel("gemini-2.5-pro")

    # Clean up the topic for better prompting
    clean_topic = topic.lstrip("#").strip()
    prompt = f"{SCENE_SYSTEM_PROMPT}{clean_topic}"

    try:
        # Use synchronous API for better Python 3.9 compatibility
        # Note: Gemini 2.5 Pro uses internal "thinking" tokens, so we need a higher limit
        response = model.generate_content(
            prompt,
            generation_config=genai.GenerationConfig(
                temperature=0.7,
                max_output_tokens=8192,
            ),
        )

        # Check if we got a valid response
        if response.text:
            scene_description = response.text.strip()
        else:
            # Response was blocked or empty - use fallback
            scene_description = _create_fallback_scene(clean_topic)

    except Exception as e:
        # Log the error for debugging, use fallback
        import sys
        print(f"[Gemini API] Error for '{clean_topic}': {type(e).__name__}: {e}", file=sys.stderr)
        scene_description = _create_fallback_scene(clean_topic)

    return VEO3_TEMPLATE.format(scene_description=scene_description)
