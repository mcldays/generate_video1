"""Example usage of Kling AI client directly (without web service)."""
import asyncio
from kling_client import KlingAIClient, KlingModel, AspectRatio, Duration
import os
from dotenv import load_dotenv

load_dotenv()


async def example_text2video():
    """Example: Generate video from text prompt."""
    client = KlingAIClient(api_key=os.getenv("KLING_API_KEY"))

    print("Generating video from text prompt...")
    result = await client.generate_video(
        prompt="A beautiful sunset over the ocean with waves gently crashing on the beach",
        model=KlingModel.STANDARD,
        aspect_ratio=AspectRatio.RATIO_16_9,
        duration=Duration.SHORT,
        cfg_scale=7.5
    )

    print(f"Task created: {result}")
    task_id = result.get("task_id")

    if task_id:
        print("Waiting for completion...")
        final_result = await client.wait_for_completion(task_id)
        print(f"Video ready: {final_result.get('video_url')}")

        # Optionally download the video
        if final_result.get('video_url'):
            output_path = f"output_{task_id}.mp4"
            await client.download_video(final_result['video_url'], output_path)
            print(f"Video downloaded to: {output_path}")


async def example_image2video():
    """Example: Generate video from image."""
    client = KlingAIClient(api_key=os.getenv("KLING_API_KEY"))

    print("Generating video from image...")
    result = await client.generate_video_from_image(
        image_url="https://example.com/your-image.jpg",
        prompt="Make the scene come alive with gentle movement",
        model=KlingModel.STANDARD,
        duration=Duration.SHORT
    )

    print(f"Task created: {result}")
    task_id = result.get("task_id")

    if task_id:
        print("Waiting for completion...")
        final_result = await client.wait_for_completion(task_id)
        print(f"Video ready: {final_result.get('video_url')}")


async def example_check_status():
    """Example: Check status of existing task."""
    client = KlingAIClient(api_key=os.getenv("KLING_API_KEY"))

    task_id = "your-task-id-here"
    status = await client.get_task_status(task_id)
    print(f"Task status: {status}")


if __name__ == "__main__":
    # Run text-to-video example
    asyncio.run(example_text2video())

    # Or run image-to-video example
    # asyncio.run(example_image2video())

    # Or check task status
    # asyncio.run(example_check_status())
