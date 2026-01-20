"""Kling AI API Client for video generation."""
import httpx
import asyncio
import jwt
import time
from typing import Optional, Dict, Any
from enum import Enum


class KlingModel(str, Enum):
    """Available Kling AI models."""
    STANDARD = "kling-v1"
    PRO = "kling-v1-pro"


class AspectRatio(str, Enum):
    """Supported aspect ratios."""
    RATIO_16_9 = "16:9"
    RATIO_9_16 = "9:16"
    RATIO_1_1 = "1:1"


class Duration(int, Enum):
    """Video duration in seconds."""
    SHORT = 5
    MEDIUM = 10


class KlingAIClient:
    """Client for interacting with Kling AI video generation API."""

    def __init__(self, access_key: str, secret_key: str, base_url: str = "https://api.klingai.com"):
        """
        Initialize Kling AI client.

        Args:
            access_key: Your Kling AI Access Key ID
            secret_key: Your Kling AI Secret Access Key
            base_url: Base URL for the API (default: https://api.klingai.com)
        """
        self.access_key = access_key
        self.secret_key = secret_key
        self.base_url = base_url.rstrip('/')

    def _generate_jwt_token(self) -> str:
        """
        Generate JWT token for authentication.

        Returns:
            JWT token string
        """
        headers = {
            "alg": "HS256",
            "typ": "JWT"
        }
        payload = {
            "iss": self.access_key,
            "exp": int(time.time()) + 1800,  # Expires in 30 minutes
            "nbf": int(time.time()) - 5  # Valid from 5 seconds ago
        }
        return jwt.encode(payload, self.secret_key, algorithm="HS256", headers=headers)

    def _get_headers(self) -> Dict[str, str]:
        """
        Get headers with fresh JWT token.

        Returns:
            Headers dictionary with Authorization token
        """
        token = self._generate_jwt_token()
        return {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }

    async def generate_video(
        self,
        prompt: str,
        model: KlingModel = KlingModel.STANDARD,
        aspect_ratio: AspectRatio = AspectRatio.RATIO_16_9,
        duration: Duration = Duration.SHORT,
        negative_prompt: Optional[str] = None,
        cfg_scale: float = 0.5,
        seed: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Generate a video from text prompt.

        Args:
            prompt: Text description of the video to generate
            model: Which Kling model to use
            aspect_ratio: Video aspect ratio
            duration: Video duration in seconds
            negative_prompt: What to avoid in the generation
            cfg_scale: Classifier-free guidance scale (0.0-1.0)
            seed: Random seed for reproducibility

        Returns:
            Dict containing task_id and other metadata
        """
        async with httpx.AsyncClient(timeout=30.0) as client:
            payload = {
                "model": model.value,
                "prompt": prompt,
                "aspect_ratio": aspect_ratio.value,
                "duration": duration.value,
                "cfg_scale": cfg_scale
            }

            if negative_prompt:
                payload["negative_prompt"] = negative_prompt
            if seed is not None:
                payload["seed"] = seed

            response = await client.post(
                f"{self.base_url}/v1/videos/text2video",
                headers=self._get_headers(),
                json=payload
            )
            response.raise_for_status()
            return response.json()

    async def generate_video_from_image(
        self,
        image_url: str,
        prompt: str,
        model: KlingModel = KlingModel.STANDARD,
        duration: Duration = Duration.SHORT,
        negative_prompt: Optional[str] = None,
        cfg_scale: float = 0.5,
        seed: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Generate a video from an image and text prompt.

        Args:
            image_url: URL of the source image
            prompt: Text description for animation
            model: Which Kling model to use
            duration: Video duration in seconds
            negative_prompt: What to avoid in the generation
            cfg_scale: Classifier-free guidance scale (0.0-1.0)
            seed: Random seed for reproducibility

        Returns:
            Dict containing task_id and other metadata
        """
        async with httpx.AsyncClient(timeout=30.0) as client:
            payload = {
                "model": model.value,
                "image_url": image_url,
                "prompt": prompt,
                "duration": duration.value,
                "cfg_scale": cfg_scale
            }

            if negative_prompt:
                payload["negative_prompt"] = negative_prompt
            if seed is not None:
                payload["seed"] = seed

            response = await client.post(
                f"{self.base_url}/v1/videos/image2video",
                headers=self._get_headers(),
                json=payload
            )
            response.raise_for_status()
            return response.json()

    async def get_task_status(self, task_id: str) -> Dict[str, Any]:
        """
        Check the status of a video generation task.

        Args:
            task_id: The task ID returned from generate_video

        Returns:
            Dict containing status, video_url (if completed), and other metadata
        """
        async with httpx.AsyncClient(timeout=30.0) as client:
            # Use GET to query task status with task_id as query parameter
            response = await client.get(
                f"{self.base_url}/v1/videos/text2video/{task_id}",
                headers=self._get_headers()
            )
            response.raise_for_status()
            return response.json()

    async def wait_for_completion(
        self,
        task_id: str,
        poll_interval: int = 10,
        max_wait: int = 600
    ) -> Dict[str, Any]:
        """
        Wait for a video generation task to complete.

        Args:
            task_id: The task ID to wait for
            poll_interval: Seconds between status checks
            max_wait: Maximum seconds to wait

        Returns:
            Final task status with video_url

        Raises:
            TimeoutError: If task doesn't complete within max_wait
        """
        elapsed = 0
        while elapsed < max_wait:
            status = await self.get_task_status(task_id)
            data = status.get("data", {})
            task_status = data.get("task_status", "unknown")

            if task_status == "succeed":
                return status
            elif task_status == "failed":
                error_msg = data.get("task_status_msg", "Unknown error")
                raise Exception(f"Video generation failed: {error_msg}")

            await asyncio.sleep(poll_interval)
            elapsed += poll_interval

        raise TimeoutError(f"Task {task_id} did not complete within {max_wait} seconds")

    async def download_video(self, video_url: str, output_path: str) -> str:
        """
        Download generated video to local file.

        Args:
            video_url: URL of the generated video
            output_path: Local path to save the video

        Returns:
            Path to the downloaded file
        """
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.get(video_url)
            response.raise_for_status()

            with open(output_path, 'wb') as f:
                f.write(response.content)

            return output_path
