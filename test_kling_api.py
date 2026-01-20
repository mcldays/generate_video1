"""Test script to verify Kling AI API format."""
import httpx
import os
from dotenv import load_dotenv
import json

load_dotenv()

API_KEY = os.getenv("KLING_API_KEY")
BASE_URL = os.getenv("KLING_API_BASE_URL", "https://api.klingai.com")

async def test_api():
    """Test different API formats to find the correct one."""

    # Test 1: Official endpoint format
    print("=" * 60)
    print("Test 1: Official Kling AI format")
    print("=" * 60)

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": "kling-v1",
        "prompt": "A beautiful sunset over the ocean",
        "aspect_ratio": "16:9",
        "duration": 5,
        "cfg_scale": 7.5
    }

    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.post(
                f"{BASE_URL}/v1/videos/text2video",
                headers=headers,
                json=payload
            )
            print(f"Status: {response.status_code}")
            print(f"Headers: {dict(response.headers)}")
            print(f"Response: {response.text}")
        except Exception as e:
            print(f"Error: {e}")

    # Test 2: Alternative header format
    print("\n" + "=" * 60)
    print("Test 2: Alternative header format (X-API-Key)")
    print("=" * 60)

    headers2 = {
        "X-API-Key": API_KEY,
        "Content-Type": "application/json"
    }

    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.post(
                f"{BASE_URL}/v1/videos/text2video",
                headers=headers2,
                json=payload
            )
            print(f"Status: {response.status_code}")
            print(f"Response: {response.text}")
        except Exception as e:
            print(f"Error: {e}")

    # Test 3: Check if base URL is correct
    print("\n" + "=" * 60)
    print("Test 3: Testing base URL connectivity")
    print("=" * 60)

    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.get(BASE_URL)
            print(f"Status: {response.status_code}")
            print(f"Response: {response.text[:500]}")
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    import asyncio
    asyncio.run(test_api())
