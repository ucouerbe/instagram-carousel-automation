#!/usr/bin/env python3
"""
Schedule Instagram carousel posts via Getlate.dev API.

Usage:
    python3 scripts/schedule_posts.py [folder_names...]

    # Schedule specific posts at 7PM Paris time
    python3 scripts/schedule_posts.py "260127 - Running a Marathon You Didn't Train For"

    # Schedule all posts in list at 7PM
    python3 scripts/schedule_posts.py --all --time 19:00
"""

import json
import sys
from pathlib import Path
from datetime import datetime

# Add parent directory for imports
SCRIPT_DIR = Path(__file__).parent
SOCIALS_DIR = SCRIPT_DIR.parent
POSTS_DIR = SOCIALS_DIR / "posts"

from late_api_client import (
    get_instagram_account_id,
    upload_media,
    schedule_carousel_post,
    folder_to_datetime,
    LateAPIError
)


def load_metadata(post_folder: Path) -> dict:
    """Load metadata.json from a post folder."""
    metadata_file = post_folder / "metadata.json"
    if not metadata_file.exists():
        raise FileNotFoundError(f"No metadata.json in {post_folder}")

    with open(metadata_file, 'r', encoding='utf-8') as f:
        return json.load(f)


def get_carousel_slides(post_folder: Path) -> list:
    """Get slide image paths from a post folder."""
    slides = []
    for i in range(1, 4):  # slide1.png, slide2.png, slide3.png
        slide_path = post_folder / f"slide{i}.png"
        if slide_path.exists():
            slides.append(slide_path)

    if len(slides) < 2:
        raise FileNotFoundError(f"Need at least 2 slides, found {len(slides)} in {post_folder}")

    return slides


def build_caption(metadata: dict) -> str:
    """Build full caption from metadata (caption + hashtags)."""
    caption = metadata.get('caption', '')
    hashtags = metadata.get('hashtags', '')

    if hashtags:
        return f"{caption}\n\n{hashtags}"
    return caption


def schedule_post(folder_name: str, post_time: str = "19:00", account_id: str = None) -> dict:
    """
    Schedule a single post.

    Args:
        folder_name: Post folder name (e.g., "260127 - Running a Marathon...")
        post_time: Time to schedule (HH:MM format, default 19:00 = 7PM)
        account_id: Instagram account ID (fetched if not provided)

    Returns:
        Late API response
    """
    post_folder = POSTS_DIR / folder_name

    if not post_folder.exists():
        raise FileNotFoundError(f"Post folder not found: {post_folder}")

    # Get account ID if not provided
    if not account_id:
        account_id = get_instagram_account_id()
        if not account_id:
            raise LateAPIError(0, "No Instagram account found. Connect one in Late dashboard.")

    print(f"\n{'='*60}")
    print(f"Scheduling: {folder_name}")
    print(f"{'='*60}")

    # Load metadata
    print("  Loading metadata...", end=" ")
    metadata = load_metadata(post_folder)
    print("OK")

    # Get slides
    print("  Finding slides...", end=" ")
    slides = get_carousel_slides(post_folder)
    print(f"OK ({len(slides)} slides)")

    # Upload slides
    print("  Uploading slides to Late...")
    media_urls = []
    for slide in slides:
        print(f"    - {slide.name}...", end=" ")
        url = upload_media(slide)
        media_urls.append(url)
        print("OK")

    # Build caption
    caption = build_caption(metadata)

    # Calculate schedule time
    schedule_dt = folder_to_datetime(folder_name, post_time)
    print(f"  Schedule time: {schedule_dt.strftime('%Y-%m-%d %H:%M')} (Paris)")

    # Schedule the post
    print("  Scheduling post...", end=" ")
    response = schedule_carousel_post(
        account_id=account_id,
        caption=caption,
        media_urls=media_urls,
        scheduled_for=schedule_dt,
        timezone="Europe/Paris"
    )
    print("OK")

    post_id = response.get('id') or response.get('postId') or response.get('_id')
    print(f"  Post ID: {post_id}")

    return response


def main():
    """Main entry point."""
    import argparse

    parser = argparse.ArgumentParser(description="Schedule Instagram carousel posts via Late API")
    parser.add_argument('folders', nargs='*', help="Post folder names to schedule")
    parser.add_argument('--time', default="19:00", help="Post time in HH:MM format (default: 19:00)")
    parser.add_argument('--all', action='store_true', help="Schedule all folders provided")

    args = parser.parse_args()

    if not args.folders:
        print("No folders specified. Usage:")
        print('  python3 schedule_posts.py "260127 - Running a Marathon..."')
        sys.exit(1)

    try:
        # Get Instagram account once
        print("Connecting to Late API...")
        account_id = get_instagram_account_id()
        if not account_id:
            print("ERROR: No Instagram account found. Connect one in Late dashboard.")
            sys.exit(1)
        print(f"Instagram account ID: {account_id}")

        # Schedule each post
        results = []
        for folder in args.folders:
            try:
                result = schedule_post(folder, args.time, account_id)
                results.append((folder, "SUCCESS", result))
            except Exception as e:
                results.append((folder, "FAILED", str(e)))
                print(f"  ERROR: {e}")

        # Summary
        print(f"\n{'='*60}")
        print("SCHEDULING SUMMARY")
        print(f"{'='*60}")

        success = sum(1 for _, status, _ in results if status == "SUCCESS")
        failed = len(results) - success

        for folder, status, detail in results:
            icon = "✓" if status == "SUCCESS" else "✗"
            print(f"  {icon} {folder[:40]}...")

        print(f"\n{success} scheduled, {failed} failed")

        if failed > 0:
            sys.exit(1)

    except LateAPIError as e:
        print(f"\nLate API Error: {e.message}")
        sys.exit(1)
    except Exception as e:
        print(f"\nError: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
