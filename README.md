# Instagram Carousel Automation

Automate your Instagram carousel content creation with AI-generated images and Python-powered slide generation. From brainstorm to scheduled posts in minutes.

This is the exact setup I use to run [@reveur.ai](https://www.instagram.com/reveur.ai/) on Instagram — a dream interpretation account with fully automated carousel content.

## Quick Start

```bash
# 1. Clone the repo
git clone https://github.com/ucouerbe/instagram-carousel-automation.git
cd instagram-carousel-automation

# 2. Install dependencies
pip install -r requirements.txt

# 3. Copy example post to posts/ and generate
mkdir -p posts
cp -r "example/260112 - Failing Your New Year's Resolution" posts/
python3 scripts/run_carousel_batch.py

# 4. Check the output
open "posts/260112 - Failing Your New Year's Resolution/slide1.png"
```

You should see 3 generated carousel slides (1080x1350px each) ready for Instagram.

---

## How It Works (5 Steps)

### Step 1: Choose Your Format

Start by brainstorming your carousel format with AI. Use Claude Code, ChatGPT, or Perplexity to define what kind of content you'll post.

Here's a prompt template to get started:

> Act as a senior Instagram growth strategist. Analyze my niche, identify the 7 most saturated content patterns, and create 10 post ideas that break those patterns without losing algorithm compatibility. For each idea, bring: concept, hook, ideal format, why it feels fresh, and why it would generate saves or shares. Niche: **[NICHE]** Audience: **[AUDIENCE]** Goal: **[GOAL]**

The format I landed on: **3-slide carousels** where each slide has a clear role:

| Slide | Role | Content |
|-------|------|---------|
| Slide 1 | **Hook** | Eye-catching title + AI-generated visual |
| Slide 2 | **Value** | 3 actionable insights + second visual |
| Slide 3 | **CTA** | Product screenshot or brand promo |

### Step 2: Create Your Canva Template

Design 3 background templates in Canva (free tier works). Each slide is **1080x1350px** (Instagram carousel standard).

What you need:
- **slide_1_background.png** — Dark/themed background for the hook slide
- **slide_2_background.png** — Background for the insights slide
- **slide_3_full.png** — Pre-designed CTA slide (used as-is)
- **logo.png** — Your brand logo (transparent PNG)

Export them and place in `assets/templates/`.

> This repo includes example templates from ReveurAI that you can use as a starting point. Replace them with your own Canva exports when ready.

All positioning, colors, and fonts are configured in [`scripts/carousel_config.py`](scripts/carousel_config.py) — change it once, regenerate everything.

### Step 3: Generate Images with Nano Banana Pro

Use [Nano Banana Pro](https://nanobananapro.com) (powered by Google Gemini 2.5 Flash) to generate 2 visuals per post.

**Setup:**
1. Get a Google Gemini API key at [ai.google.dev](https://ai.google.dev/)
   - Google offers **$300 free credits** for new accounts
2. Copy `.env.example` to `.env` and add your key:
   ```bash
   cp .env.example .env
   # Edit .env and add your GOOGLE_AI_API_KEY
   ```

**Generate images:**
```bash
# Prepare a JSON file with your content
# (see example/260112 - Failing Your New Year's Resolution/metadata.json)

python3 scripts/generate_images.py /path/to/dreams.json
```

The script auto-detects mood (anxious, peaceful, mysterious, joyful, surreal) and generates matching visuals. Two images per post: `1.png` and `2.png`.

### Step 4: Industrialize with Claude Code

This is where it gets powerful. Give Claude Code this repo + your example carousel, and ask it to batch-generate content.

The `skill/` directory contains a Claude Code skill that teaches the AI your content format, psychology framework, and metadata structure. Claude can then:

1. **Generate the copy** — hooks, insights, captions, hashtags
2. **Assemble the metadata** — fill `metadata.json` for each post
3. **Call the image API** — generate visuals via Gemini
4. **Build the carousels** — run the batch generator

**One command to generate everything:**
```bash
python3 scripts/run_carousel_batch.py
```

This auto-discovers all posts in `posts/` that have a `metadata.json`, generates 3 slides each, and creates copy-paste HTML files for captions.

**Result:** 15 carousels generated and ready in minutes.

### Step 5: Publish with Getlate.dev

Schedule your posts using [Getlate.dev](https://getlate.dev/) — free up to 20 posts/month.

**Setup:**
1. Create an account at [getlate.dev](https://getlate.dev/)
2. Connect your Instagram (must be a **business account**)
3. Add your Late API key to `.env`:
   ```
   LATE_API_KEY=your_late_api_key_here
   ```

**Schedule posts:**
```bash
# Schedule a specific post at 7PM Paris time
python3 scripts/schedule_posts.py "260112 - Failing Your New Year's Resolution" --time 19:00
```

The script uploads your 3 slides, attaches the caption from `metadata.json`, and schedules the carousel.

---

## Project Structure

```
instagram-carousel-automation/
├── scripts/                    # Python automation
│   ├── run_carousel_batch.py   # Main: batch generate carousels
│   ├── carousel_generator.py   # Core rendering engine
│   ├── carousel_config.py      # All styling & positioning (CUSTOMIZE THIS)
│   ├── generate_images.py      # Gemini API image generation
│   ├── schedule_posts.py       # Getlate.dev post scheduling
│   ├── late_api_client.py      # Late API wrapper
│   └── carousel_content_formatter.py
│
├── assets/
│   ├── fonts/                  # Inter Bold/Regular (included)
│   └── templates/              # Canva slide backgrounds + logo
│
├── skill/                      # Claude Code content generation skill
│   ├── SKILL.md                # Skill documentation
│   └── assets/                 # Metadata template
│
├── posts/                      # Your carousel posts (create this)
│   └── YYMMDD - Theme/
│       ├── metadata.json
│       ├── 1.png, 2.png        # AI-generated visuals
│       └── slide1-3.png        # Generated carousel slides
│
├── example/                    # Working example post
├── docs/                       # Architecture & content docs
├── .env.example                # API key template
└── requirements.txt            # Python dependencies
```

## Configuration

Everything visual lives in [`scripts/carousel_config.py`](scripts/carousel_config.py):

- **Colors** — Brand palette (cyan, purple, etc.)
- **Fonts** — Inter Bold/Regular (included), emoji fonts (optional)
- **Slide layouts** — Position of every element on each slide
- **Text** — CTA subtext, font sizes, spacing

Change the config, run `python3 scripts/run_carousel_batch.py`, and all carousels regenerate with your new style.

## Optional: Emoji Support

For colored emoji rendering in slides, install emoji fonts:

```bash
# macOS — copy Apple emoji font
cp "/System/Library/Fonts/Apple Color Emoji.ttc" assets/fonts/AppleColorEmoji.ttc

# Or download Noto Color Emoji from Google Fonts
# https://fonts.google.com/noto/specimen/Noto+Color+Emoji
# Place in: assets/fonts/NotoColorEmoji.ttf
```

Without emoji fonts, the carousel generator still works — it just renders emoji as text placeholders.

## Limitations

Two things to keep in mind:

1. **Account warm-up is manual.** When launching a new Instagram account, you need to like, follow, and comment on accounts in your niche so the algorithm understands your audience. This can't be automated (well, not safely).

2. **One format gets stale.** Automating carousel generation is great for consistency, but the real next step is analyzing what performs and evolving — videos, UGC, new formats. The pipeline doesn't replace strategy.

## License

MIT — use it however you want.

---

Built with Claude Code. Questions? Open an issue.
