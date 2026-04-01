"""
Carousel Configuration

All styling, colors, positioning, fonts, and Slide 3 content configuration.
This file is the single source of truth for carousel appearance.

CUSTOMIZE: Update colors, fonts, and text to match your brand.
"""

from pathlib import Path

# ============================================================================
# DIRECTORY CONFIGURATION
# ============================================================================

SCRIPT_DIR = Path(__file__).parent
ROOT_DIR = SCRIPT_DIR.parent
ASSETS_DIR = ROOT_DIR / "assets"
POSTS_DIR = ROOT_DIR / "posts"

# ============================================================================
# COLOR PALETTE — CUSTOMIZE these to match your brand
# ============================================================================

COLORS = {
    "cyan": (48, 240, 240),           # #30F0F0 - Primary accent
    "white": (242, 244, 248),         # #F2F4F8 - Light text
    "dark": (10, 15, 28),             # #0A0F1C - Dark background
    "black_overlay": (0, 0, 0),       # Black for overlays
    "purple": (166, 124, 255),        # #A67CFF - Secondary accent
}

# ============================================================================
# FONTS (linked from resources/)
# ============================================================================

FONTS = {
    "bold": str(ASSETS_DIR / "fonts" / "Inter-Bold.ttf"),
    "regular": str(ASSETS_DIR / "fonts" / "Inter-Regular.ttf"),
    "emoji_noto": str(ASSETS_DIR / "fonts" / "NotoColorEmoji.ttf"),
    "emoji_apple": str(ASSETS_DIR / "fonts" / "AppleColorEmoji.ttc"),
}

# ============================================================================
# CAROUSEL DIMENSIONS (Instagram standard)
# ============================================================================

CAROUSEL_WIDTH = 1080
CAROUSEL_HEIGHT = 1350

# ============================================================================
# SLIDE 1 CONFIGURATION
# ============================================================================

SLIDE_1 = {
    "template": "slide_1_background.png",
    "title": {
        "font": FONTS["bold"],
        "size": 90,                # Even bigger text
        "color": COLORS["cyan"],
        "x": "center",             # Horizontally centered
        "y": 140,                  # Moved further up for safety
        "max_width": 900,
        "line_height": 100,        # Line spacing for text wrapping
        "max_y": 280,              # Very conservative - needs 84px safety margin before image at 364
    },
    "image": {
        "width": 750,
        "corner_radius": 30,
        "x": 152,                  # From Canva (X=152.3)
        "y": 364,                  # From Canva (Y=364.1, lower position)
    },
    "logo": {
        "width": 200,              # Much bigger logo
        "x": 20,                   # Pixels from left
        "y": 1180,                 # Near bottom
    },
    "subtext": {
        "text": "Your call to action here",  # CUSTOMIZE
        "font": FONTS["regular"],
        "size": 32,                # Even bigger
        "color": COLORS["cyan"],
        "x": 240,                  # Right of logo
        "y": 1220,                 # Near bottom
    },
}

# ============================================================================
# SLIDE 2 CONFIGURATION
# ============================================================================

SLIDE_2 = {
    "template": "slide_2_background.png",
    "title": {
        "font": FONTS["bold"],
        "size": 64,                # Much bigger title
        "color": COLORS["purple"], # Purple for better contrast on cloudy bg
        "x": 60,                   # Pixels from left
        "y": 60,                   # Pixels from top
        "max_width": 950,
        "underline": True,         # Underline the title
    },
    "insights": {
        "font": FONTS["regular"],  # Use Inter Regular for text + let Pilmoji add colored emoji
        "size": 52,                # Much bigger font size for text and emoji
        "color": COLORS["purple"], # Purple for better readability
        "x": 60,                   # Pixels from left
        "y": 200,                  # Start after title (title at 60 + ~80px) to ensure 3 bullets fit
        "max_width": 950,
        "line_height": 72,         # Much bigger line spacing
        "max_y": 700,              # Increased: 200 + (3 * 72) = 416, well under 700
    },
    "overlay": {
        "enabled": False,          # No overlay - use background only
    },
    "image": {
        "width": 650,
        "height": 480,
        "x": "center",             # Horizontally centered
        "y": 750,                  # Start at 55% of slide height
        "corner_radius": 30,       # Rounded corners like slide 1
        "rotation": 15,            # Tilt 15 degrees to the right
    },
}

# ============================================================================
# SLIDE 3 CONFIGURATION
# ============================================================================

SLIDE_3 = {
    "template": "slide_3_full.png",  # Use full template with text already included
    "skip_text_rendering": True,      # Don't add any text - use template as-is
}

# ============================================================================
# LATE API CONFIGURATION
# ============================================================================

LATE_API_BASE_URL = "https://getlate.dev/api/v1"
DEFAULT_POST_TIME = "09:00"
DEFAULT_TIMEZONE = "Europe/Paris"
