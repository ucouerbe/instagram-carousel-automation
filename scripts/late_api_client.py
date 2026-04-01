#!/usr/bin/env python3
"""
Getlate.dev API Client

Handles authentication, media upload, and post scheduling via Late API.
Late is a social media scheduling platform supporting Instagram carousels.
Free tier: up to 20 posts/month.

API Documentation: https://docs.getlate.dev/

Usage:
    from late_api_client import get_instagram_account_id, upload_media, schedule_carousel_post
"""

import json
import os
import sys
import requests
from pathlib import Path
from datetime import datetime
from typing import Optional, List, Tuple

# Configuration
SCRIPT_DIR = Path(__file__).parent
SOCIALS_DIR = SCRIPT_DIR.parent
ENV_FILE = SOCIALS_DIR / ".env"

# Late API Configuration
LATE_API_BASE_URL = "https://getlate.dev/api/v1"
DEFAULT_TIMEZONE = "Europe/Paris"
DEFAULT_POST_TIME = "09:00"

# Module-level API key (loaded once)
_API_KEY = None


class LateAPIError(Exception):
    """Custom exception for Late API errors"""
    def __init__(self, status_code: int, message: str, response_body: dict = None):
        self.status_code = status_code
        self.message = message
        self.response_body = response_body or {}
        super().__init__(f"Late API Error ({status_code}): {message}")


def load_late_api_key() -> str:
    """Load Late API key from .env file"""
    global _API_KEY

    if _API_KEY:
        return _API_KEY

    if not ENV_FILE.exists():
        raise LateAPIError(0, f"Environment file not found: {ENV_FILE}")

    with open(ENV_FILE, 'r') as f:
        for line in f:
            line = line.strip()
            if line.startswith('LATE_API_KEY='):
                _API_KEY = line.split('=', 1)[1].strip()
                return _API_KEY

    raise LateAPIError(0, "LATE_API_KEY not found in .env")


def _get_headers() -> dict:
    """Get authorization headers for Late API requests"""
    api_key = load_late_api_key()
    return {
        'Authorization': f'Bearer {api_key}',
        'Content-Type': 'application/json'
    }


def _make_request(method: str, endpoint: str, data: dict = None, timeout: int = 30) -> dict:
    """Make authenticated request to Late API"""
    url = f"{LATE_API_BASE_URL}{endpoint}"
    headers = _get_headers()

    try:
        if method.upper() == 'GET':
            response = requests.get(url, headers=headers, timeout=timeout)
        elif method.upper() == 'POST':
            response = requests.post(url, headers=headers, json=data, timeout=timeout)
        else:
            raise ValueError(f"Unsupported HTTP method: {method}")

        # Parse response
        try:
            response_data = response.json()
        except json.JSONDecodeError:
            response_data = {"raw": response.text}

        # Check for errors
        if response.status_code >= 400:
            error_msg = response_data.get('message', response_data.get('error', str(response_data)))
            raise LateAPIError(response.status_code, error_msg, response_data)

        return response_data

    except requests.exceptions.Timeout:
        raise LateAPIError(0, f"Request timed out after {timeout}s")
    except requests.exceptions.RequestException as e:
        raise LateAPIError(0, f"Request failed: {str(e)}")


def get_accounts() -> List[dict]:
    """
    List all connected social media accounts.

    Returns:
        List of account dictionaries with id, platform, username, etc.
    """
    response = _make_request('GET', '/accounts')
    return response.get('accounts', response.get('data', []))


def get_instagram_account_id() -> Optional[str]:
    """
    Get the first Instagram account ID from connected accounts.

    Returns:
        Instagram account ID string, or None if not found
    """
    accounts = get_accounts()

    for account in accounts:
        # Check for Instagram platform (case-insensitive)
        platform = account.get('platform', '').lower()
        if platform == 'instagram':
            return account.get('id') or account.get('_id') or account.get('accountId')

    return None


def upload_media(image_path: Path) -> str:
    """
    Upload a media file to Late's storage using presigned URL.

    Process:
    1. Request presigned upload URL from Late
    2. Upload file directly to cloud storage
    3. Return public URL for use in posts

    Args:
        image_path: Path to the image file (PNG, JPG, etc.)

    Returns:
        Public URL of the uploaded media
    """
    image_path = Path(image_path)

    if not image_path.exists():
        raise LateAPIError(0, f"Image file not found: {image_path}")

    # Determine content type
    suffix = image_path.suffix.lower()
    content_types = {
        '.png': 'image/png',
        '.jpg': 'image/jpeg',
        '.jpeg': 'image/jpeg',
        '.gif': 'image/gif',
        '.webp': 'image/webp'
    }
    content_type = content_types.get(suffix, 'image/png')

    # Get file size
    file_size = image_path.stat().st_size

    # Step 1: Request presigned URL
    presign_data = {
        "filename": image_path.name,
        "contentType": content_type,
        "size": file_size
    }

    presign_response = _make_request('POST', '/media/presign', presign_data)

    upload_url = presign_response.get('uploadUrl')
    public_url = presign_response.get('publicUrl')

    if not upload_url or not public_url:
        raise LateAPIError(0, f"Invalid presign response: {presign_response}")

    # Step 2: Upload file directly to presigned URL
    with open(image_path, 'rb') as f:
        file_data = f.read()

    upload_headers = {
        'Content-Type': content_type,
        'Content-Length': str(file_size)
    }

    try:
        upload_response = requests.put(
            upload_url,
            data=file_data,
            headers=upload_headers,
            timeout=60
        )

        if upload_response.status_code >= 400:
            raise LateAPIError(
                upload_response.status_code,
                f"Upload failed: {upload_response.text}"
            )

    except requests.exceptions.RequestException as e:
        raise LateAPIError(0, f"Upload request failed: {str(e)}")

    return public_url


def schedule_carousel_post(
    account_id: str,
    caption: str,
    media_urls: List[str],
    scheduled_for: datetime,
    timezone: str = DEFAULT_TIMEZONE
) -> dict:
    """
    Schedule an Instagram carousel post via Late API.

    Args:
        account_id: Instagram account ID from get_instagram_account_id()
        caption: Post caption including hashtags
        media_urls: List of public URLs for carousel slides (2-10 images)
        scheduled_for: When to publish the post
        timezone: Timezone for scheduling (default: Europe/Paris)

    Returns:
        API response with post ID and status
    """
    if not media_urls or len(media_urls) < 2:
        raise LateAPIError(0, "Carousel requires at least 2 media items")

    if len(media_urls) > 10:
        raise LateAPIError(0, "Carousel cannot exceed 10 media items")

    # Format datetime to ISO 8601
    if isinstance(scheduled_for, datetime):
        scheduled_iso = scheduled_for.strftime('%Y-%m-%dT%H:%M:%S')
    else:
        scheduled_iso = scheduled_for

    # Build mediaItems array from URLs with required type field
    media_items = [{"url": url, "type": "image"} for url in media_urls]

    post_data = {
        "content": caption,
        "platforms": [
            {
                "platform": "instagram",
                "accountId": account_id
            }
        ],
        "mediaItems": media_items,
        "scheduledFor": scheduled_iso,
        "timezone": timezone
    }

    response = _make_request('POST', '/posts', post_data, timeout=60)
    return response


def get_post_status(post_id: str) -> dict:
    """
    Check the status of a scheduled post.

    Args:
        post_id: The post ID returned from schedule_carousel_post()

    Returns:
        Post details including status (scheduled, published, failed, etc.)
    """
    response = _make_request('GET', f'/posts/{post_id}')
    return response


def folder_to_datetime(folder_name: str, default_time: str = DEFAULT_POST_TIME) -> datetime:
    """
    Convert folder name to datetime for scheduling.

    Args:
        folder_name: Format "YYMMDD - Theme Name"
        default_time: Time to schedule (HH:MM format)

    Returns:
        datetime object for the scheduled post

    Example:
        "260112 - Failing Your Resolution" -> datetime(2026, 1, 12, 9, 0)
    """
    # Extract date part (first 6 characters before " - ")
    date_part = folder_name.split(" - ")[0].strip()

    if len(date_part) != 6:
        raise ValueError(f"Invalid folder date format: {folder_name}")

    year = int("20" + date_part[:2])  # 26 -> 2026
    month = int(date_part[2:4])        # 01 -> 1
    day = int(date_part[4:6])          # 12 -> 12

    hour, minute = map(int, default_time.split(":"))

    return datetime(year, month, day, hour, minute)


# CLI for testing
if __name__ == "__main__":
    print("=" * 60)
    print("Late API Client - Connection Test")
    print("=" * 60)

    try:
        # Test API key loading
        print("\n1. Loading API key...", end=" ")
        load_late_api_key()
        print("OK")

        # Test account listing
        print("2. Fetching accounts...", end=" ")
        accounts = get_accounts()
        print(f"OK ({len(accounts)} accounts)")

        for acc in accounts:
            platform = acc.get('platform', 'unknown')
            username = acc.get('username', acc.get('name', 'unknown'))
            acc_id = acc.get('id', acc.get('_id', 'unknown'))
            print(f"   - {platform}: {username} (ID: {acc_id})")

        # Test Instagram account
        print("3. Getting Instagram account...", end=" ")
        ig_id = get_instagram_account_id()
        if ig_id:
            print(f"OK (ID: {ig_id})")
        else:
            print("NOT FOUND - Please connect Instagram in Late dashboard")

        print("\n" + "=" * 60)
        print("Connection test completed!")
        print("=" * 60)

    except LateAPIError as e:
        print(f"FAILED")
        print(f"\nError: {e.message}")
        if e.response_body:
            print(f"Details: {json.dumps(e.response_body, indent=2)}")
        sys.exit(1)
