"""
Carousel Content Formatter

Extracts Instagram-optimized content from post metadata.
- Slide 1: Short, catchy title from slide_1_text
- Slide 2: First 4 actionable insights from slide_2_text

Pure utility functions with no external dependencies (beyond standard library).
"""


def extract_slide_1_title(slide_1_text: str, max_length: int = 55) -> str:
    """
    Extract short, catchy title from slide_1_text without emoji.

    The slide_1_text has this format:
        "Ever dreamt you're TRAPPED? 🚪 | Locked in with no exit... | ..."

    We extract just the part before the first "|" delimiter and remove emojis.

    Args:
        slide_1_text: Full slide 1 text from metadata
        max_length: Maximum length for title (will truncate if needed to prevent overlap with dream viz)

    Returns:
        Short, catchy title suitable for Slide 1 (no emojis)

    Example:
        Input: "Ever dreamt you're TRAPPED? 🚪 | Locked in..."
        Output: "Ever dreamt you're TRAPPED?"
    """
    # Get text before first "|" delimiter
    title = slide_1_text.split("|")[0].strip()

    # Remove emoji and extra whitespace
    # Simple approach: remove any non-ASCII characters beyond standard punctuation
    title = "".join(char for char in title if ord(char) < 128 or char in " '-?!")
    title = title.strip()

    # Truncate if too long, breaking at word boundary
    if len(title) > max_length:
        title = title[:max_length].rsplit(" ", 1)[0]
        if not title.endswith("?"):
            title += "?"

    return title


def extract_slide_2_full(slide_2_text: str) -> str:
    """
    Extract full Slide 2 text with title and bullet points.

    The slide_2_text has this format:
        "What This Dream Means:
        | 🌸 Deep emotional wounds integrating
        | 💫 Pain transforming into wisdom
        | ✨ You're becoming whole again"

    We extract the title (first line) and all piped bullets (lines starting with |).
    The pipe character is the structural marker for bullets - any emoji works.

    Args:
        slide_2_text: Full slide 2 text from metadata

    Returns:
        Formatted text with title and bullets suitable for Slide 2

    Example:
        Input: "What This Dream Means:\n| 🌸 Deep emotional...\n| 💫 Pain transforming...\n| ✨ You're becoming..."
        Output: "What This Dream Means:\n🌸 Deep emotional wounds integrating\n💫 Pain transforming into wisdom\n✨ You're becoming whole again"
    """
    lines = slide_2_text.split("\n")
    output = []
    title_found = False

    for line in lines:
        clean = line.strip()

        # Include title line (first non-empty line that doesn't start with |)
        if clean and not clean.startswith("|") and not title_found:
            output.append(clean)
            title_found = True
        # Include all non-empty piped lines as bullets (structure-based, not emoji-based)
        elif clean.startswith("|") and len(clean) > 1:
            after_pipe = clean[1:].lstrip()
            if after_pipe:  # Only if there's content after the pipe
                output.append(after_pipe)

    return "\n".join(output)
