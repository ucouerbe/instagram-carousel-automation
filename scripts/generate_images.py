#!/usr/bin/env python3
"""
AI Image Generator (Nano Banana Pro / Google Gemini API)

Generates surreal, dreamlike visualizations using Google Gemini 2.5 Flash Image API.

Usage:
    python3 generate_images.py /path/to/dreams.json

Requirements:
    - requests library
    - Google Gemini API key in ../.env
    - Dream data (JSON file with dream concepts)
"""

import json
import os
import sys
import requests
import base64
from pathlib import Path

# Configuration
SCRIPT_DIR = Path(__file__).parent
SOCIALS_DIR = SCRIPT_DIR.parent
ENV_FILE = SOCIALS_DIR / ".env"
POSTS_DIR = SOCIALS_DIR / "posts"

# API Configuration
API_KEY = None
API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-image:generateContent"

# Mood Detection Keywords
MOOD_KEYWORDS = {
    "peaceful": ["calm", "serene", "gentle", "soft", "quiet", "tranquil", "peace", "soothing"],
    "mysterious": ["dark", "shadow", "unknown", "hidden", "secret", "strange", "mystic", "occult"],
    "anxious": ["chase", "run", "fear", "scared", "worried", "panic", "stress", "terror", "drown", "suffocate", "naked", "exam", "late", "betray", "teeth", "scream", "apocalypse", "paralyzed"],
    "joyful": ["happy", "joy", "laugh", "celebrate", "bright", "light", "beautiful", "bliss"],
    "surreal": ["flying", "floating", "impossible", "magic", "weird", "bizarre", "transform", "morph", "reality-bending"]
}

def load_api_key():
    """Load API key from .env file"""
    global API_KEY

    if not ENV_FILE.exists():
        print(f"❌ Error: {ENV_FILE} not found")
        print(f"   Create file with: GOOGLE_AI_API_KEY=your_key_here")
        sys.exit(1)

    with open(ENV_FILE, 'r') as f:
        for line in f:
            if line.startswith('GOOGLE_AI_API_KEY='):
                API_KEY = line.split('=', 1)[1].strip()
                return

    print("Error: GOOGLE_AI_API_KEY not found in .env")
    sys.exit(1)

def detect_mood(text):
    """Detect mood from dream text"""
    text_lower = text.lower()
    mood_scores = {mood: 0 for mood in MOOD_KEYWORDS}

    for mood, keywords in MOOD_KEYWORDS.items():
        for keyword in keywords:
            if keyword in text_lower:
                mood_scores[mood] += 1

    if not any(mood_scores.values()):
        return "anxious"
    return max(mood_scores, key=mood_scores.get)

def get_mood_description(mood):
    """Get detailed mood description for API prompt"""
    moods = {
        "anxious": "tense, unsettling, psychologically weighted, with shadows and emotional depth",
        "peaceful": "calm, ethereal, serene with soft light and gentle flowing forms",
        "mysterious": "dark, enigmatic, with hidden symbols in shadows and darkness",
        "joyful": "vibrant, uplifting, with radiant light and expansive feeling",
        "surreal": "dreamlike, impossible, reality-bending with surreal logic and abstract forms"
    }
    return moods.get(mood, "surreal and dreamlike")

def generate_dream_image(dream_concept, dream_input, mood):
    """Generate image from dream using Google Gemini API"""
    mood_desc = get_mood_description(mood)

    prompt = f"""Create a vivid, dreamlike visualization of this dream scenario:

Dream Concept: {dream_concept}
Dream Details: {dream_input}

Visual style: Surreal, ethereal, cinematic, highly artistic, abstract
Mood: {mood_desc}

CRITICAL REQUIREMENTS:
- NO text, letters, numbers, or readable words anywhere in the image
- NO human faces or recognizable people
- Create a SINGLE unified visual composition (not multiple separate scenes or split images)
- Compose as ONE cohesive dreamscape - all elements integrated into one scene
- Use dreamlike color palette and atmospheric lighting
- Focus on symbolism, emotion, and psychological imagery over literal representation
- Suitable for social media carousel post
- High quality, detailed, visually striking"""

    payload = {
        "contents": [
            {
                "parts": [
                    {
                        "text": prompt
                    }
                ]
            }
        ]
    }

    headers = {
        'x-goog-api-key': API_KEY,
        'Content-Type': 'application/json'
    }

    try:
        response = requests.post(API_URL, json=payload, headers=headers, timeout=60)
        response.raise_for_status()

        data = response.json()

        # Extract image data
        if 'candidates' in data and len(data['candidates']) > 0:
            candidate = data['candidates'][0]
            if 'content' in candidate and 'parts' in candidate['content']:
                for part in candidate['content']['parts']:
                    inline_data = part.get('inlineData')
                    if inline_data and 'data' in inline_data:
                        base64_data = inline_data['data']
                        mime_type = inline_data.get('mimeType', 'image/png')
                        return base64_data, mime_type

        return None, None

    except Exception as e:
        return None, str(e)

def get_folder_name(date_str, concept, year="26"):
    """Convert date and concept to folder name (YYMMDD - Theme format).

    Args:
        date_str: Date in DD/MM format (e.g., "12/01")
        concept: Dream concept string
        year: 2-digit year (default "26")
    """
    day, month = date_str.split('/')
    folder_date = f"{year}{month}{day}"

    # Strip emoji from concept to get clean theme name
    import re
    theme = re.sub(r'[^\w\s\'-]', '', concept, flags=re.UNICODE).strip()
    # Remove any double spaces left behind
    theme = re.sub(r'\s+', ' ', theme)

    return f"{folder_date} - {theme}"

def main():
    """Main function"""
    load_api_key()

    # Load dream data (expects JSON file as argument or from /tmp)
    dreams_file = sys.argv[1] if len(sys.argv) > 1 else "/tmp/interpretations_10.json"

    if not os.path.exists(dreams_file):
        print(f"❌ Error: Dream file {dreams_file} not found")
        sys.exit(1)

    with open(dreams_file, 'r', encoding='utf-8') as f:
        dreams = json.load(f)

    print("🚀 Generating dream images from Google Gemini API...\n")

    total_generated = 0
    errors = 0

    for dream in dreams:
        date = dream.get('date', '')
        concept = dream.get('concept', '')
        dream_input = dream.get('dream_input', '')

        # Get folder name
        folder_name = get_folder_name(date, concept)
        folder_path = POSTS_DIR / folder_name

        if not folder_path.exists():
            print(f"⚠️  Folder {folder_name} does not exist, skipping...")
            continue

        # Detect mood
        mood = detect_mood(dream_input)

        print(f"📌 {concept}")

        # Generate 2 images
        for img_num in range(1, 3):
            print(f"  Image {img_num}/2 (Mood: {mood})...", end=" ", flush=True)

            base64_image, mime_type = generate_dream_image(concept, dream_input, mood)

            if base64_image and isinstance(base64_image, str):
                # Decode and save
                try:
                    image_data = base64.b64decode(base64_image)
                    image_path = folder_path / f'{img_num}.png'

                    with open(image_path, 'wb') as f:
                        f.write(image_data)

                    # Verify file was created
                    if image_path.exists() and image_path.stat().st_size > 0:
                        print(f"✅ ({image_path.stat().st_size // 1024}KB)")
                        total_generated += 1
                    else:
                        print(f"❌ (File write failed)")
                        errors += 1

                except Exception as e:
                    print(f"❌ (Save error: {str(e)[:30]})")
                    errors += 1
            else:
                error_msg = mime_type if mime_type else "(API returned no image)"
                print(f"❌ {error_msg}")
                errors += 1

    print(f"\n{'='*60}")
    print(f"📊 Generation Complete!")
    print(f"{'='*60}")
    print(f"✅ Generated: {total_generated}/{len(dreams)*2} images")
    print(f"❌ Errors: {errors}")
    print(f"{'='*60}\n")

    if total_generated == len(dreams) * 2:
        print("🎉 ALL IMAGES GENERATED SUCCESSFULLY!")
        return 0
    elif total_generated > 0:
        print(f"⚠️  Partial success. Generated {total_generated} images.")
        return 1
    else:
        print("❌ No images generated. Check API connectivity.")
        return 2

if __name__ == "__main__":
    sys.exit(main())
