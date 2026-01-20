"""Check Kling AI status response format."""
import asyncio
from kling_client import KlingAIClient
import os
from dotenv import load_dotenv

load_dotenv()

async def check_status():
    """Check status response format."""

    client = KlingAIClient(
        access_key=os.getenv("KLING_ACCESS_KEY"),
        secret_key=os.getenv("KLING_SECRET_KEY"),
        base_url=os.getenv("KLING_API_BASE_URL")
    )

    # Use the task ID from our previous generation
    task_id = "842608999580844060"

    try:
        status = await client.get_task_status(task_id)
        print("Status response structure:")
        print(status)
    except Exception as e:
        print(f"Error: {e}")
        if hasattr(e, 'response'):
            print(f"Response: {e.response.text}")

if __name__ == "__main__":
    asyncio.run(check_status())
