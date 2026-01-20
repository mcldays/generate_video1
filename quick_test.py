"""Quick test of Kling AI API with JWT authentication."""
import asyncio
from kling_client import KlingAIClient, KlingModel, AspectRatio, Duration
import os
from dotenv import load_dotenv

load_dotenv()

async def test_generation():
    """Test video generation with JWT auth."""

    access_key = os.getenv("KLING_ACCESS_KEY")
    secret_key = os.getenv("KLING_SECRET_KEY")
    base_url = os.getenv("KLING_API_BASE_URL", "https://api.klingai.com")

    print(f"Using Access Key: {access_key[:10]}...")
    print(f"Using API URL: {base_url}")
    print("=" * 60)

    client = KlingAIClient(
        access_key=access_key,
        secret_key=secret_key,
        base_url=base_url
    )

    print("Starting video generation...")
    try:
        result = await client.generate_video(
            prompt="A beautiful sunset over the ocean with gentle waves",
            model=KlingModel.STANDARD,
            aspect_ratio=AspectRatio.RATIO_16_9,
            duration=Duration.SHORT,
            cfg_scale=0.5
        )

        print("\nSuccess! Video generation started!")
        print(f"Response: {result}")

        if result.get("task_id"):
            task_id = result["task_id"]
            print(f"\nTask ID: {task_id}")
            print("\nChecking status...")

            status = await client.get_task_status(task_id)
            print(f"Status: {status}")

    except Exception as e:
        print(f"\nError: {e}")
        if hasattr(e, 'response'):
            print(f"Response status: {e.response.status_code}")
            print(f"Response body: {e.response.text}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_generation())
