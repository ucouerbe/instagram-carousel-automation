# Technical Architecture

**Status**: ✅ Production Ready | **Last Updated**: November 14, 2025

System design, data flow, and technical implementation details.

## System Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    Carousel Automation                       │
└─────────────────────────────────────────────────────────────┘

Input Layer
├── posts/YYMMDD - Theme/metadata.json (dream metadata)
└── carousel_assets/ (fonts, templates, images)
              ↓
Processing Layer
├── carousel_content_formatter.py (extract & format text)
├── carousel_config.py (styling & positioning)
└── carousel_generator.py (main rendering engine)
              ↓
Output Layer
└── carousel_output/YYMMDD - Theme/
    ├── slide1.png (1080x1350px)
    ├── slide2.png (1080x1350px)
    └── slide3.png (1080x1350px)
              ↓
Distribution
└── Instagram (direct upload or via scheduling service)
```

## File Structure

```
socials/
│
├── 📄 Documentation
│   ├── README.md (quick start & overview)
│   └── scripts/ (see below)
│
├── 🐍 Scripts (automation)
│   ├── carousel_generator.py (main carousel engine, ~690 lines)
│   │   ├── create_slide_1() - Hook + visualization with title overlap protection
│   │   ├── create_slide_2() - Insights + emoji + visualization (3-bullet format)
│   │   ├── create_slide_3() - Template screenshot (no text)
│   │   └── Helper functions (round_corners, text rendering, draw_text_centered, etc.)
│   │
│   ├── carousel_config.py (configuration, ~130 lines)
│   │   ├── SLIDE_1.title.y = 140 (moved up for safety)
│   │   ├── SLIDE_1.title.max_y = 280 (prevents overlap with image at 364)
│   │   ├── SLIDE_2 with 3-bullet constraint
│   │   └── All colors, fonts, positioning centralized
│   │
│   ├── carousel_content_formatter.py (text processing, ~90 lines)
│   │   ├── extract_slide_1_title() - Structure-based validation
│   │   └── extract_slide_2_full() - Pipe-based bullet extraction (emoji-agnostic)
│   │
│   ├── generate_dream_images.py (Google Gemini API, ~200 lines)
│   │   ├── Dream concept → Gemini 2.5 Flash Image API
│   │   ├── Mood-aware prompt engineering
│   │   └── Save 1.png and 2.png (dream visualizations)
│
├── 🎨 Assets (carousel_assets/)
│   ├── fonts/
│   │   ├── Inter-Bold.ttf (336KB - for titles)
│   │   ├── Inter-Regular.ttf (334KB - for body text)
│   │   └── AppleColorEmoji.ttc (12MB - system emoji support)
│   │
│   └── templates/
│       ├── slide_1_background_no_text_no_logo.png
│       │   (dark background with accent colors)
│       ├── slide_2_background.png
│       │   (cloudy, dreamy background)
│       ├── slide_3_full.png
│       │   (pre-designed app screenshot)
│       └── logo.png
│           (small logo for Slide 1)
│
├── 📋 Content (posts/)
│   └── YYMMDD - Dream Theme/ (25 folders)
│       ├── 1.png (dream visualization #1, 1.5MB)
│       ├── 2.png (dream visualization #2, 1.5MB)
│       ├── metadata.json (structured content)
│       └── metadata.html (browser-friendly, click-to-copy)
│
├── 📊 Output (carousel_output/)
│   └── YYMMDD - Dream Theme/ (25+ folders)
│       ├── slide1.png (1080x1350, ~800KB)
│       ├── slide2.png (1080x1350, ~900KB)
│       └── slide3.png (1080x1350, ~600KB)
│
└── 📅 Calendar
    └── Content Calendar.csv (master schedule, 25 posts)
```

## Data Flow

### Input: metadata.json

```json
{
  "date": "14/11",
  "concept": "🚪 Being Trapped",
  "dream_input": "You're in a locked room...",
  "slide_1_text": "Ever dreamt you're TRAPPED? 🚪 | Locked...",
  "reveur_explanation": "🌙 TL;DR: ...",
  "slide_2_text": "The exit is within you: | 🚪 Name the...",
  "caption": "We fed a trapped dream...",
  "hashtags": ["#YourBrand", "#YourNiche", ...]
}
```

### Processing: carousel_generator.py

```python
# 1. Load metadata
metadata = load_metadata(post_folder)

# 2. Format text for each slide
slide_1_title = extract_slide_1_title(metadata["slide_1_text"])
slide_2_full = extract_slide_2_full(metadata["slide_2_text"])

# 3. Generate slides
create_slide_1(metadata, image_paths, output_path)  # Hook + viz
create_slide_2(metadata, image_paths, output_path)  # Insights + emoji + viz
create_slide_3(output_path)                         # Template

# 4. Output: 3 PNG files
```

### Output: slide1.png, slide2.png, slide3.png

- **Format**: PNG (web-safe, supports transparency)
- **Dimensions**: 1080x1350px (Instagram carousel standard)
- **Size**: ~800-900KB per slide
- **Total**: ~2.3MB per carousel

## Module Responsibilities

### carousel_config.py
**Purpose**: Single source of truth for all styling

**Contains**:
- Color palette (COLORS dict)
- Font paths (FONTS dict)
- Canvas dimensions (WIDTH, HEIGHT)
- Per-slide configuration (SLIDE_1, SLIDE_2, SLIDE_3)

**Usage**: Import at top of carousel_generator.py
```python
from carousel_config import (
    CAROUSEL_WIDTH,
    CAROUSEL_HEIGHT,
    COLORS,
    FONTS,
    SLIDE_1,
    SLIDE_2,
    SLIDE_3,
)
```

**Why**: Change styling in ONE place, regenerate all carousels

### carousel_content_formatter.py
**Purpose**: Extract and format text from metadata

**Functions**:
```python
def extract_slide_1_title(slide_1_text: str, max_length: int = 55) -> str
    # Extracts short title before first "|"
    # Removes emoji, enforces max 55 chars
    # Prevents overlap with dream visualization

def extract_slide_2_full(slide_2_text: str) -> str
    # Extracts title and emoji-prefixed insights
    # Removes pipe delimiters
    # Preserves emoji for Pilmoji rendering
```

**Why**: Separate content logic from image rendering

### carousel_generator.py
**Purpose**: Main carousel generation engine

**Core Functions**:
```python
def create_slide_1(metadata, image_paths, output_path) -> bool
def create_slide_2(metadata, image_paths, output_path) -> bool
def create_slide_3(output_path) -> bool
def generate_carousel(post_folder, output_dir) -> bool
```

**Helper Functions**:
```python
def round_corners(img: Image, radius: int) -> Image
    # Apply rounded corners with transparency mask

def resize_with_aspect_ratio(img: Image, width=None, height=None) -> Image
    # Smart resize maintaining aspect ratio

def draw_text_centered(draw, text, center_x, y, font, color, ...) -> None
    # Draw text centered horizontally with wrapping

def draw_text_wrapped(draw, text, x, y, font, color, max_width, ...) -> None
    # Draw wrapped text with alignment (left/right/center)
```

**Process**:
1. Load background template
2. Extract and format text
3. Render text with Pillow (or Pilmoji for emoji)
4. Load, resize, process images
5. Composite everything together
6. Save as PNG

### run_carousel_batch.py
**Purpose**: Batch process multiple posts

**Logic**:
```python
for post_folder in get_posts(start_date, end_date):
    output_dir = get_output_dir(post_folder)
    success = generate_carousel(post_folder, output_dir)
    print status
```

**Reports**:
- ✅ Generated: X carousels
- ❌ Failed: Y carousels
- ⚠️  Skipped: Z carousels

## Technology Stack

### Core Libraries

| Library | Version | Purpose | Installed |
|---------|---------|---------|-----------|
| Pillow | 11.3.0 | Image creation, manipulation, compositing | ✅ |
| Pilmoji | 2.0.4 | Colored emoji rendering | ✅ |
| Emoji | 1.7.0 | Emoji handling (pinned for compatibility) | ✅ |
| Python | 3.9+ | Runtime | ✅ |

### Installation

```bash
pip install Pillow==11.3.0 pilmoji==2.0.4 emoji==1.7.0
```

### Why These Versions?

- **Pillow 11.3.0**: Latest, has Image.Resampling.LANCZOS needed by Pilmoji
- **Pilmoji 2.0.4**: Requires Pillow 10.0+, newer than 2.0.3
- **Emoji 1.7.0**: Pinned because Pilmoji 2.0.4 incompatible with 2.x

## Image Composition Pipeline

### Slide 1 Pipeline

```
slide_1_background_no_text_no_logo.png (template)
                    ↓
        [Load as RGB image, 1080x1350]
                    ↓
        [Load 1.png, resize to 750px width]
                    ↓
        [Apply 30px rounded corners with alpha]
                    ↓
        [Composite at x=152, y=364 using alpha as mask]
                    ↓
        [Render title centered at y=180 (90px cyan bold)]
                    ↓
        [Load and composite logo at bottom left]
                    ↓
        [Draw subtext "Start understanding..." at bottom]
                    ↓
        [Save as slide1.png]
```

**Key Points**:
- Alpha channel enables transparent rounded corners
- Exact positioning from Canva specs (x=152, y=364)
- Title centered at y=180 to avoid overlap

### Slide 2 Pipeline

```
slide_2_background.png (template)
                    ↓
        [Load as RGBA image, 1080x1350]
                    ↓
        [Create ImageDraw object]
                    ↓
        [Draw overlay rectangle (optional)]
                    ↓
        [Draw title "The exit is within you:" (42px purple)]
                    ↓
        [Draw underline under title]
                    ↓
        [Use Pilmoji to render insights with emoji]
                    ↓
        [Load 2.png, resize to 650x480]
                    ↓
        [Rotate 15° to the right with expand=True]
                    ↓
        [Apply 30px rounded corners]
                    ↓
        [Composite at center x, y=750]
                    ↓
        [Convert RGBA → RGB]
                    ↓
        [Save as slide2.png]
```

**Key Points**:
- RGBA mode allows transparency and layering
- Pilmoji handles both emoji AND text rendering
- Rotation happens BEFORE rounding corners
- RGBA→RGB conversion before saving (Instagram compatibility)

### Slide 3 Pipeline

```
slide_3_full.png (pre-designed template)
                    ↓
        [Load as RGB image]
                    ↓
        [Check skip_text_rendering flag = True]
                    ↓
        [Save unchanged as slide3.png]
```

**Key Points**:
- No processing needed
- Template is already complete with text and design
- Direct pass-through

## Text Rendering Engine

### Pillow Text Rendering (Standard)

```python
draw = ImageDraw.Draw(image)
font = ImageFont.truetype("Inter-Regular.ttf", 32)
draw.text((x, y), "Text here", font=font, fill=(255, 0, 0))
```

**Pros**: Simple, fast, standard
**Cons**: No colored emoji support

### Pilmoji Text Rendering (With Emoji)

```python
with Pilmoji(image) as pilmoji_drawer:
    pilmoji_drawer.text(
        (x, y),
        "🚪 Door text",  # Mix emoji + regular text
        font=font,
        fill=(255, 0, 0)
    )
```

**Pros**: Colored emoji + regular text
**Cons**: Slightly slower, requires special font configuration

**Key**: Use `FONTS["regular"]` (Inter-Regular), not emoji font
- Inter has Latin characters
- Pilmoji adds emoji rendering
- Result: Both work together perfectly

## Configuration System

### SLIDE_1 Configuration

```python
SLIDE_1 = {
    "template": "slide_1_background_no_text_no_logo.png",
    "title": {
        "font": FONTS["bold"],      # Path to Inter-Bold.ttf
        "size": 90,                 # Pixel size
        "color": COLORS["cyan"],    # RGB tuple: (48, 240, 240)
        "x": "center",              # Centered horizontally
        "y": 180,                   # Y position from top
        "max_width": 900,           # For text wrapping
        "line_height": 100,         # Space between lines
    },
    "image": {
        "width": 750,               # Resize to 750px width
        "corner_radius": 30,        # Rounded corners radius
        "x": 152,                   # Exact X from Canva
        "y": 364,                   # Exact Y from Canva
    },
    "logo": {
        "width": 200,
        "x": 20,
        "y": 1180,
    },
    "subtext": {
        "text": "Start understanding your dreams today",
        "font": FONTS["regular"],
        "size": 32,
        "color": COLORS["cyan"],
        "x": 240,
        "y": 1220,
    },
}
```

### SLIDE_2 Configuration

```python
SLIDE_2 = {
    "template": "slide_2_background.png",
    "title": {
        "font": FONTS["bold"],
        "size": 42,
        "color": COLORS["purple"],
        "x": 60,
        "y": 60,
        "max_width": 950,
        "underline": True,
    },
    "insights": {
        "font": FONTS["regular"],  # ⚠️ KEY: NOT emoji font!
        "size": 32,                # Bigger font
        "color": COLORS["purple"],
        "x": 60,
        "y": 130,
        "max_width": 950,
        "line_height": 50,         # Space between bullets
    },
    "overlay": {
        "enabled": False,
    },
    "image": {
        "width": 650,
        "height": 480,
        "x": "center",
        "y": 750,
        "corner_radius": 30,
        "rotation": 15,            # 15 degrees right
    },
}
```

### SLIDE_3 Configuration

```python
SLIDE_3 = {
    "template": "slide_3_full.png",
    "skip_text_rendering": True,   # No text, use as-is
}
```

## Performance Characteristics

### Generation Time
| Task | Duration |
|------|----------|
| 1 carousel | 0.5 seconds |
| 5 carousels | 2-3 seconds |
| 10 carousels | 5-6 seconds |
| 25 carousels | 12-15 seconds |

(Nearly negligible; bottleneck is image loading, not rendering)

### Memory Usage
- Per carousel: ~50-100MB (temporary)
- Peak: Sum of all images in memory during processing

### File Sizes
| File | Size |
|------|------|
| 1.png (input) | ~1.5MB |
| 2.png (input) | ~1.5MB |
| slide1.png (output) | ~800KB |
| slide2.png (output) | ~900KB |
| slide3.png (output) | ~600KB |
| **Per carousel total** | **~2.3MB** |

## Error Handling

### Graceful Degradation

**Missing images**:
```python
if not image_paths["image_1"].exists():
    print(f"     ❌ Missing 1.png")
    return False
```

**Missing fonts**:
```python
try:
    font = ImageFont.truetype(font_path, size)
except OSError:
    print(f"❌ Font not found: {font_path}")
    return False
```

**API failures** (in 01_generate_images.py):
```python
try:
    response = requests.post(url, json=payload, timeout=60)
except requests.Timeout:
    print("❌ API timeout, retrying...")
    retry_count += 1
```

## Extensibility Points

### Adding New Slide Types

```python
def create_slide_4_video_preview(...) -> bool:
    """Example: Add a 4th slide"""
    bg = Image.open(template_path).convert("RGB")
    # ... processing ...
    bg.save(output_path)
    return True
```

### Adding New Text Treatments

```python
def draw_text_shadow(draw, text, x, y, font, color, shadow_offset=2):
    """Add drop shadow effect"""
    shadow_color = (0, 0, 0, 100)
    draw.text((x + shadow_offset, y + shadow_offset), text, font=font, fill=shadow_color)
    draw.text((x, y), text, font=font, fill=color)
```

### Adding Animations

Future: Use Pillow ImageSequence for animated GIF carousel preview

## Dependencies & Compatibility

### Python Version
- **Minimum**: 3.9
- **Tested**: 3.9
- **Recommended**: 3.10+

### OS Compatibility
- ✅ macOS (tested)
- ✅ Linux (should work)
- ✅ Windows (should work)

### External Dependencies
- Google Gemini API (for image generation in 01_generate_images.py)
- System emoji font (for Pilmoji color emoji)

---

**Key Principle**: Configuration-driven design means styling changes don't require code changes.

**Implementation Details**:
- See `carousel_config.py` for all styling and constraints
- See `carousel_generator.py` for image composition pipeline
- See `carousel_content_formatter.py` for text extraction logic
