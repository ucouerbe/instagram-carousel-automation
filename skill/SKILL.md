---
name: carousel-socials
description: >
  Framework for generating Instagram carousel content.
  Provides content creation principles, formats, and metadata templates
  for creating carousel posts. Invoke when creating new content batches.
---

# Instagram Carousel Content Skill

## Purpose

This skill provides a complete framework for generating Instagram carousel content. It includes:

1. **Content psychology framework** - Three-pillar interpretation system (Scientific, Mysterious, Friendly)
2. **Content format specifications** - Metadata.json structure and carousel slide formats
3. **Reusable templates** - JSON templates for quick post creation

## When to Use This Skill

Invoke this skill when:

- **Creating a new batch of posts** - Use the metadata template and content format
- **Planning content themes** - Reference the framework for relevant ideas
- **Writing post copy** - Follow the three-pillar framework
- **Troubleshooting carousel generation** - Reference format specifications

## Quick Start: Creating a New Post

### 1. Create Post Folder
```
posts/YYMMDD - Theme/
└── metadata.json
```

### 2. Fill Metadata Template
Copy from `assets/metadata-template.json` and fill all 8 fields:
- `date`, `concept`, `dream_input`, `slide_1_text`
- `reveur_explanation`, `slide_2_text`, `caption`, `hashtags`

### 3. Generate Images (Optional)
```bash
python3 scripts/generate_images.py /tmp/content.json
```

### 4. Generate Carousels
```bash
python3 scripts/run_carousel_batch.py
```

## Content Creation Workflow

### Phase 1: Theme Selection
1. Choose a relatable theme for your niche
2. Write a vivid 3-5 sentence narrative

### Phase 2: Content Writing
Follow the **Three Pillars** framework:
1. **Scientific** - Reference real expertise and research
2. **Mysterious** - Appeal to wonder and symbolism
3. **Friendly** - Write like a trusted friend (second-person voice)

### Phase 3: Content Formatting
Structure content using pipe delimiters (`|`) for carousel parsing:
- Slide 1: Hook with sensory details
- Slide 2: Three emoji-prefixed insights
- Caption: CTA + hashtags

### Phase 4: Generation
Run Python scripts to generate images and carousel slides.

## Three Pillars Framework

### 1. Scientific (Ground in Expertise)
Reference established knowledge in your field. Build trust through credibility.

Example phrasing:
> "Research shows that..."
> "According to [expert]..."

### 2. Mysterious (Appeal to Wonder)
Use evocative, symbolic language:
- "Here's something most people don't know..."
- "This has deeper implications than you think..."

### 3. Friendly (Trusted Friend Voice)
Write in second person, conversational tone:
- "You know that feeling when..."
- "We've all been there—"
- "Here's what this really means..."

## Slide Formats

### Slide 1: The Hook
```
Ever [THEME]? [EMOJI]
| [Sensory detail 1]...
| [Sensory detail 2]...
| [Emotional build]...
| Here's what it means
```

### Slide 2: The Insights
```
What This Means:
| [EMOJI] [Insight 1]
| [EMOJI] [Pattern 2]
| [EMOJI] [Deeper truth 3]
```

### Slide 3: Product/Brand
Pre-designed template (no dynamic content needed)

## Metadata.json Structure

```json
{
  "date": "DD/MM",
  "concept": "Theme [EMOJI]",
  "dream_input": "3-5 vivid sentences describing the topic...",
  "slide_1_text": "Ever [THEME]? [EMOJI] | [detail] | [detail] | Here's what it means",
  "reveur_explanation": "TL;DR:\n- [insight]\n\nKey Points:\n- [point]: [detail]\n\nDeep Dive:\n- [analysis]",
  "slide_2_text": "What This Means:\n| [EMOJI] [insight 1]\n| [EMOJI] [insight 2]\n| [EMOJI] [insight 3]",
  "caption": "[Hook]\n[What your product does]\n[CTA + link in bio]\n\n\n[hashtags]",
  "hashtags": "#YourBrand #YourNiche #ContentCreation [+5-7 specific]"
}
```

## Bundled References

- `references/content-psychology-framework.md` - Deep dive on three pillars
- `references/carousel-content-format.md` - Complete JSON structure with examples

## Bundled Assets

- `assets/metadata-template.json` - Blank template for new posts

## File Naming Convention

Posts follow `YYMMDD - Theme` format:
- `260112 - Failing Your Resolution`
- `260113 - Frozen in Place`

Year prefix uses 2-digit format (26 = 2026).

## Red Flags to Avoid

- **No faces** - AI images must avoid human faces (API constraint)
- **No text in images** - Carousel generator adds text; AI images should be visual only
- **Generic content** - Make each post feel personal and specific
- **Missing pipe delimiters** - Carousel parser needs `|` for bullet separation

## Local-Only Files

These files are required for carousel generation but **excluded from git** (too large):

| File | Purpose | How to Obtain |
|------|---------|---------------|
| `assets/fonts/AppleColorEmoji.ttc` | Emoji rendering | Copy from `/System/Library/Fonts/Apple Color Emoji.ttc` |
| `assets/fonts/NotoColorEmoji.ttf` | Fallback emoji | Download from Google Fonts |
| `posts/**/slide*.png` | Generated carousels | Run `run_carousel_batch.py` |
