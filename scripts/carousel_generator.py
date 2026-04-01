"""
Instagram Carousel Generator

Generates professional 3-slide Instagram carousel posts from metadata.
- Slide 1: Hook title + visualization image
- Slide 2: Actionable insights + visualization image
- Slide 3: Product/brand screenshot (template)

Dependencies: Pillow (PIL), pilmoji (optional, for colored emoji)
Uses: carousel_config.py, carousel_content_formatter.py
"""

from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import json

try:
    from pilmoji import Pilmoji
    PILMOJI_AVAILABLE = True
except ImportError:
    PILMOJI_AVAILABLE = False

from carousel_config import (
    ASSETS_DIR,
    CAROUSEL_WIDTH,
    CAROUSEL_HEIGHT,
    SLIDE_1,
    SLIDE_2,
    SLIDE_3,
)
from carousel_content_formatter import extract_slide_1_title, extract_slide_2_full


def load_metadata(post_folder: Path) -> dict:
    """Load metadata.json from post folder."""
    metadata_file = post_folder / "metadata.json"
    if not metadata_file.exists():
        raise FileNotFoundError(f"No metadata.json in {post_folder}")

    with open(metadata_file, "r", encoding="utf-8") as f:
        return json.load(f)


def load_dream_images(post_folder: Path) -> dict:
    """Get paths to dream visualizations (1.png, 2.png)."""
    return {
        "image_1": post_folder / "1.png",
        "image_2": post_folder / "2.png",
    }


def round_corners(img: Image.Image, radius: int) -> Image.Image:
    """
    Round corners of image.

    Args:
        img: PIL Image
        radius: Corner radius in pixels

    Returns:
        Image with rounded corners and transparency
    """
    # Create a mask for rounded corners
    mask = Image.new("L", img.size, 0)
    mask_draw = ImageDraw.Draw(mask)
    mask_draw.rounded_rectangle(
        (0, 0, img.size[0], img.size[1]), radius=radius, fill=255
    )

    # Apply alpha channel
    img.putalpha(mask)
    return img


def resize_with_aspect_ratio(
    img: Image.Image, width: int = None, height: int = None
) -> Image.Image:
    """
    Resize image maintaining aspect ratio.

    Args:
        img: PIL Image
        width: Target width (height calculated automatically)
        height: Target height (width calculated automatically)

    Returns:
        Resized image
    """
    if width:
        aspect_ratio = img.size[1] / img.size[0]
        new_height = int(width * aspect_ratio)
        return img.resize((width, new_height), Image.Resampling.LANCZOS)
    elif height:
        aspect_ratio = img.size[0] / img.size[1]
        new_width = int(height * aspect_ratio)
        return img.resize((new_width, height), Image.Resampling.LANCZOS)
    return img


def draw_text_centered(
    draw: ImageDraw.ImageDraw,
    text: str,
    center_x: int,
    y: int,
    font: ImageFont.FreeTypeFont,
    color: tuple,
    max_width: int = None,
    line_height: int = None,
    max_y: int = None,
) -> bool:
    """
    Draw text centered horizontally at given x position with wrapping support.

    Args:
        draw: ImageDraw object
        text: Text to draw
        center_x: X position to center on
        y: Y position from top
        font: ImageFont object
        color: RGB color tuple
        max_width: Optional max width for text wrapping
        line_height: Optional line height (default: auto)
        max_y: Optional maximum Y position - raise error if text would exceed this

    Returns:
        True if text fit within bounds, False if text would exceed max_y

    Raises:
        ValueError: If text would be cut off (would exceed max_y)
    """
    # Wrap text if max_width provided
    if max_width:
        words = text.split()
        lines = []
        current_line = ""

        for word in words:
            test_line = current_line + word + " "
            bbox = draw.textbbox((0, 0), test_line, font=font)
            if bbox[2] - bbox[0] > max_width:
                if current_line:
                    lines.append(current_line.strip())
                    current_line = word + " "
                else:
                    lines.append(word)
                    current_line = ""
            else:
                current_line = test_line

        if current_line.strip():
            lines.append(current_line.strip())
    else:
        lines = text.split("\n")

    # Calculate total height
    total_height = 0
    line_heights = []
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        line_h = bbox[3] - bbox[1]
        line_heights.append(line_h)
        total_height += line_h

    # Use provided line_height or auto
    if line_height is None:
        line_height = max(line_heights) if line_heights else 0

    # Start position adjusted for multi-line centering
    y_offset = y - (total_height // 2)

    # Check if text would exceed max_y boundary
    final_y = y_offset + total_height
    if max_y and final_y > max_y:
        raise ValueError(
            f"Title too long and would overlap image. "
            f"Requires {final_y}px but max_y is {max_y}px. "
            f"Please shorten the title in slide_1_text."
        )

    # Draw all lines
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        text_width = bbox[2] - bbox[0]
        x = center_x - (text_width // 2)
        draw.text((x, y_offset), line, font=font, fill=color)
        y_offset += line_height

    return True


def draw_text_wrapped(
    draw: ImageDraw.ImageDraw,
    text: str,
    x: int,
    y: int,
    font: ImageFont.FreeTypeFont,
    color: tuple,
    max_width: int,
    line_height: int,
    align: str = "left",
) -> None:
    """
    Draw text with word wrapping and alignment support.

    Args:
        draw: ImageDraw object
        text: Text to draw (may contain newlines)
        x: X position (left for left align, right for right align)
        y: Y position from top
        font: ImageFont object
        color: RGB color tuple
        max_width: Maximum width before wrapping
        line_height: Pixel height between lines
        align: Text alignment ("left" or "right")
    """
    # Handle existing newlines
    paragraphs = text.split("\n")
    current_y = y
    lines_to_draw = []

    for paragraph in paragraphs:
        words = paragraph.split()
        current_line = ""

        for word in words:
            test_line = current_line + word + " "
            bbox = draw.textbbox((0, 0), test_line, font=font)
            line_width = bbox[2] - bbox[0]

            if line_width > max_width:
                if current_line:
                    lines_to_draw.append(current_line.strip())
                    current_line = word + " "
                else:
                    lines_to_draw.append(word)
                    current_line = ""
            else:
                current_line = test_line

        # Add remaining text
        if current_line.strip():
            lines_to_draw.append(current_line.strip())

    # Draw all lines with alignment
    current_y = y
    for line in lines_to_draw:
        if align == "right":
            bbox = draw.textbbox((0, 0), line, font=font)
            line_width = bbox[2] - bbox[0]
            line_x = x - line_width
        else:
            line_x = x

        draw.text((line_x, current_y), line, font=font, fill=color)
        current_y += line_height


def create_slide_1(metadata: dict, image_paths: dict, output_path: Path) -> bool:
    """
    Create Slide 1: Dream hook title + visualization with rounded corners.

    Args:
        metadata: Dream metadata dict
        image_paths: Dict with paths to 1.png and 2.png
        output_path: Where to save slide1.png

    Returns:
        True if successful, False otherwise
    """
    try:
        # Load background template
        template_path = (
            ASSETS_DIR / "templates" / SLIDE_1["template"]
        )
        bg = Image.open(template_path).convert("RGB")

        # Load dream visualization
        if not image_paths["image_1"].exists():
            print(f"     ❌ Missing 1.png")
            return False

        dream_img = Image.open(image_paths["image_1"]).convert("RGB")

        # Resize maintaining aspect ratio
        dream_img = resize_with_aspect_ratio(
            dream_img, width=SLIDE_1["image"]["width"]
        )

        # Round corners
        dream_img = round_corners(dream_img, SLIDE_1["image"]["corner_radius"])

        # Use exact positioning from config
        x_pos = SLIDE_1["image"]["x"]
        y_pos = SLIDE_1["image"]["y"]

        # Composite dream image onto background
        bg.paste(dream_img, (x_pos, y_pos), dream_img)

        # Add title text
        title = extract_slide_1_title(metadata["slide_1_text"])
        draw = ImageDraw.Draw(bg)
        font = ImageFont.truetype(
            SLIDE_1["title"]["font"], SLIDE_1["title"]["size"]
        )

        try:
            draw_text_centered(
                draw,
                title,
                CAROUSEL_WIDTH // 2,
                SLIDE_1["title"]["y"],
                font,
                SLIDE_1["title"]["color"],
                SLIDE_1["title"]["max_width"],
                line_height=SLIDE_1["title"].get("line_height", 80),
                max_y=SLIDE_1["title"].get("max_y"),
            )
        except ValueError as e:
            print(f"     ❌ {str(e)}")
            return False

        # Add logo at bottom left
        logo_path = ASSETS_DIR / "templates" / "logo.png"
        if logo_path.exists():
            logo = Image.open(logo_path)
            logo_height = SLIDE_1["logo"]["width"]
            logo = resize_with_aspect_ratio(logo, width=SLIDE_1["logo"]["width"])
            bg.paste(logo, (SLIDE_1["logo"]["x"], SLIDE_1["logo"]["y"]), logo)

        # Add subtext at bottom
        subtext_font = ImageFont.truetype(
            SLIDE_1["subtext"]["font"], SLIDE_1["subtext"]["size"]
        )
        draw.text(
            (SLIDE_1["subtext"]["x"], SLIDE_1["subtext"]["y"]),
            SLIDE_1["subtext"]["text"],
            font=subtext_font,
            fill=SLIDE_1["subtext"]["color"],
        )

        bg.save(output_path)
        return True

    except Exception as e:
        print(f"     ❌ Error: {str(e)[:50]}")
        return False


def create_slide_2(metadata: dict, image_paths: dict, output_path: Path) -> bool:
    """
    Create Slide 2: Actionable insights + dream visualization.

    Args:
        metadata: Dream metadata dict
        image_paths: Dict with paths to 1.png and 2.png
        output_path: Where to save slide2.png

    Returns:
        True if successful, False otherwise
    """
    try:
        # Load background template
        template_path = (
            ASSETS_DIR / "templates" / SLIDE_2["template"]
        )
        bg = Image.open(template_path).convert("RGBA")

        # Extract title and insights from slide_2_text
        full_text = extract_slide_2_full(metadata["slide_2_text"])
        lines = full_text.split("\n")

        # First line is the title
        title = lines[0] if lines else ""
        insights = "\n".join(lines[1:]) if len(lines) > 1 else ""

        # Create ImageDraw for standard drawing operations
        draw = ImageDraw.Draw(bg, "RGBA")

        # Add semi-transparent overlay for text readability (draw rectangle)
        if SLIDE_2["overlay"]["enabled"]:
            overlay_color = (
                *SLIDE_2["overlay"]["color"],
                int(255 * SLIDE_2["overlay"]["opacity"]),
            )
            draw.rectangle(
                [(0, 0), (CAROUSEL_WIDTH, SLIDE_2["overlay"]["height"])],
                fill=overlay_color,
            )

        # Draw title with underline and text wrapping
        font_title = ImageFont.truetype(
            SLIDE_2["title"]["font"], SLIDE_2["title"]["size"]
        )
        title_y = SLIDE_2["title"]["y"]

        # Wrap title if too long
        title_max_width = SLIDE_2["title"].get("max_width", 950)
        words = title.split()
        title_lines = []
        current_line = ""

        for word in words:
            test_line = current_line + word + " "
            bbox = draw.textbbox((0, 0), test_line, font=font_title)
            line_width = bbox[2] - bbox[0]

            if line_width > title_max_width:
                if current_line:
                    title_lines.append(current_line.strip())
                    current_line = word + " "
                else:
                    title_lines.append(word)
                    current_line = ""
            else:
                current_line = test_line

        if current_line.strip():
            title_lines.append(current_line.strip())

        # Draw each title line with minimal dark outline for readability
        current_title_y = title_y
        for title_line in title_lines:
            # Draw very subtle dark outline (just bottom-right 1px offset)
            outline_color = (10, 15, 28)  # Dark color from palette
            draw.text(
                (SLIDE_2["title"]["x"] + 1, current_title_y + 1),
                title_line,
                font=font_title,
                fill=outline_color,
            )

            # Draw main text on top
            draw.text(
                (SLIDE_2["title"]["x"], current_title_y),
                title_line,
                font=font_title,
                fill=SLIDE_2["title"]["color"],
            )

            current_title_y += SLIDE_2["title"].get("line_height", SLIDE_2["insights"]["line_height"])

        # Draw underline under title
        if SLIDE_2["title"].get("underline", False):
            last_line = title_lines[-1] if title_lines else title
            bbox = draw.textbbox((SLIDE_2["title"]["x"], current_title_y - SLIDE_2["title"].get("line_height", SLIDE_2["insights"]["line_height"])), last_line, font=font_title)
            underline_y = bbox[3] + 8
            underline_end_x = bbox[2]
            draw.line(
                [(SLIDE_2["title"]["x"], underline_y), (underline_end_x, underline_y)],
                fill=SLIDE_2["title"]["color"],
                width=3,
            )

        # Draw insights text with emoji support and max_y constraint
        font_insights = ImageFont.truetype(
            SLIDE_2["insights"]["font"], SLIDE_2["insights"]["size"]
        )

        # Calculate max_y to prevent text overlap with image
        max_y = SLIDE_2["insights"].get("max_y", 650)  # Default to 650 if not specified
        insights_y = SLIDE_2["insights"]["y"]
        line_height = SLIDE_2["insights"]["line_height"]

        if PILMOJI_AVAILABLE:
            # Use pilmoji for colored emoji rendering with wrapping
            # Split insights into paragraphs first (respecting existing newlines)
            # Then handle word wrapping within each paragraph
            paragraphs = insights.split("\n")
            current_y = insights_y
            lines_to_draw = []

            for paragraph in paragraphs:
                words = paragraph.split()
                current_line = ""

                for word in words:
                    test_line = current_line + word + " "
                    bbox = draw.textbbox((0, 0), test_line, font=font_insights)
                    line_width = bbox[2] - bbox[0]

                    if line_width > SLIDE_2["insights"]["max_width"]:
                        if current_line:
                            lines_to_draw.append((current_line.strip(), current_y))
                            current_y += line_height
                            current_line = word + " "
                        else:
                            lines_to_draw.append((word, current_y))
                            current_y += line_height
                            current_line = ""
                    else:
                        current_line = test_line

                # Add remaining text from paragraph
                if current_line.strip():
                    lines_to_draw.append((current_line.strip(), current_y))
                    current_y += line_height

            # Draw each line, stopping before max_y, with dark outline for readability
            with Pilmoji(bg) as pilmoji_drawer:
                for line_text, line_y in lines_to_draw:
                    if line_y + line_height > max_y:
                        break  # Stop drawing if we'd go past max_y

                    # Draw very subtle dark outline (just bottom-right 1px offset)
                    outline_color = (10, 15, 28)  # Dark color from palette
                    pilmoji_drawer.text(
                        (SLIDE_2["insights"]["x"] + 1, line_y + 1),
                        line_text,
                        font=font_insights,
                        fill=outline_color,
                    )

                    # Draw main text on top
                    pilmoji_drawer.text(
                        (SLIDE_2["insights"]["x"], line_y),
                        line_text,
                        font=font_insights,
                        fill=SLIDE_2["insights"]["color"],
                    )
        else:
            # Fallback to standard text rendering without emoji support
            draw_text_wrapped(
                draw,
                insights,
                SLIDE_2["insights"]["x"],
                SLIDE_2["insights"]["y"],
                font_insights,
                SLIDE_2["insights"]["color"],
                SLIDE_2["insights"]["max_width"],
                SLIDE_2["insights"]["line_height"],
            )

        # Load and composite dream visualization
        if not image_paths["image_2"].exists():
            print(f"     ❌ Missing 2.png")
            return False

        dream_img = Image.open(image_paths["image_2"]).convert("RGB")

        # Resize maintaining aspect ratio (use max width, height calculated automatically)
        dream_img = resize_with_aspect_ratio(
            dream_img,
            width=SLIDE_2["image"]["width"]
        )

        # Round corners
        dream_img = round_corners(dream_img, SLIDE_2["image"]["corner_radius"])

        # Rotate 15 degrees to the right
        dream_img = dream_img.rotate(
            -SLIDE_2["image"]["rotation"],  # Negative for right tilt
            expand=True,
            resample=Image.Resampling.BICUBIC
        )

        # Center horizontally (adjusted for rotated image width)
        if SLIDE_2["image"]["x"] == "center":
            x_pos = (CAROUSEL_WIDTH - dream_img.width) // 2
        else:
            x_pos = SLIDE_2["image"]["x"]

        y_pos = SLIDE_2["image"]["y"]

        # Composite onto background with transparency
        bg.paste(dream_img, (x_pos, y_pos), dream_img)

        # Convert back to RGB for saving as JPEG-compatible format
        bg = bg.convert("RGB")
        bg.save(output_path)
        return True

    except Exception as e:
        print(f"     ❌ Error: {str(e)[:50]}")
        return False


def create_slide_3(output_path: Path) -> bool:
    """
    Create Slide 3: App screenshot + text overlay.

    Content comes from carousel_config.py (SLIDE_3 dict).

    Args:
        output_path: Where to save slide3.png

    Returns:
        True if successful, False otherwise
    """
    try:
        # Load background template
        template_path = (
            ASSETS_DIR / "templates" / SLIDE_3["template"]
        )
        bg = Image.open(template_path).convert("RGB")

        # If skip_text_rendering is True, just use template as-is
        if SLIDE_3.get("skip_text_rendering", False):
            bg.save(output_path)
            return True

        draw = ImageDraw.Draw(bg)

        # Draw main text (right-aligned)
        font_main = ImageFont.truetype(
            SLIDE_3["main_text"]["font"], SLIDE_3["main_text"]["size"]
        )
        draw_text_wrapped(
            draw,
            SLIDE_3["main_text"]["text"],
            SLIDE_3["main_text"]["x"],
            SLIDE_3["main_text"]["y"],
            font_main,
            SLIDE_3["main_text"]["color"],
            max_width=400,
            line_height=40,
            align=SLIDE_3["main_text"].get("align", "left"),
        )

        # Draw subtext (right-aligned)
        font_sub = ImageFont.truetype(
            SLIDE_3["subtext"]["font"], SLIDE_3["subtext"]["size"]
        )
        draw_text_wrapped(
            draw,
            SLIDE_3["subtext"]["text"],
            SLIDE_3["subtext"]["x"],
            SLIDE_3["subtext"]["y"],
            font_sub,
            SLIDE_3["subtext"]["color"],
            max_width=400,
            line_height=28,
            align=SLIDE_3["subtext"].get("align", "left"),
        )

        # Draw bullets (left-aligned, with emoji support)
        font_bullets = ImageFont.truetype(
            SLIDE_3["bullets"]["font"], SLIDE_3["bullets"]["size"]
        )
        # Use the text items directly (which include emojis in config)
        bullets_text = "\n".join(SLIDE_3["bullets"]["text"])

        draw_text_wrapped(
            draw,
            bullets_text,
            SLIDE_3["bullets"]["x"],
            SLIDE_3["bullets"]["y"],
            font_bullets,
            SLIDE_3["bullets"]["color"],
            max_width=900,
            line_height=SLIDE_3["bullets"]["line_height"],
            align=SLIDE_3["bullets"].get("align", "left"),
        )

        bg.save(output_path)
        return True

    except Exception as e:
        print(f"     ❌ Error: {str(e)[:50]}")
        return False


def generate_carousel(post_folder: Path) -> bool:
    """
    Generate complete 3-slide carousel for a post.

    Creates slide1.png, slide2.png, slide3.png directly in the post folder.

    Args:
        post_folder: Path to post folder (e.g., "251115 - Trapped")

    Returns:
        True if all slides created successfully, False otherwise
    """
    try:
        # Load metadata and image paths
        metadata = load_metadata(post_folder)
        image_paths = load_dream_images(post_folder)

        # Output directly to post folder
        output_folder = post_folder

        # Generate slides
        results = []

        # Slide 1: Title + visualization
        print(f"  Slide 1...", end=" ", flush=True)
        result_1 = create_slide_1(
            metadata, image_paths, output_folder / "slide1.png"
        )
        results.append(result_1)
        print("✅" if result_1 else "❌")

        # Slide 2: Insights + visualization
        print(f"  Slide 2...", end=" ", flush=True)
        result_2 = create_slide_2(
            metadata, image_paths, output_folder / "slide2.png"
        )
        results.append(result_2)
        print("✅" if result_2 else "❌")

        # Slide 3: App screenshot + text
        print(f"  Slide 3...", end=" ", flush=True)
        result_3 = create_slide_3(output_folder / "slide3.png")
        results.append(result_3)
        print("✅" if result_3 else "❌")

        return all(results)

    except Exception as e:
        print(f"❌ Error: {str(e)[:50]}")
        return False
