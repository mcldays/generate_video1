"""FastAPI web service for Kling AI video generation."""
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import Optional, Dict
import uuid
from datetime import datetime, UTC

from kling_client import KlingAIClient, KlingModel, AspectRatio, Duration
from config import settings


app = FastAPI(
    title="Kling AI Video Generator",
    description="Web service for generating videos using Kling AI API",
    version="1.0.0"
)

# Initialize Kling AI client
kling_client = KlingAIClient(
    access_key=settings.kling_access_key,
    secret_key=settings.kling_secret_key,
    base_url=settings.kling_api_base_url
)

# In-memory storage for task tracking (use Redis/DB in production)
tasks_storage: Dict[str, dict] = {}


class Text2VideoRequest(BaseModel):
    """Request model for text-to-video generation."""
    prompt: str = Field(..., description="Text description of the video to generate")
    model: KlingModel = Field(default=KlingModel.STANDARD, description="Model to use")
    aspect_ratio: AspectRatio = Field(default=AspectRatio.RATIO_16_9, description="Video aspect ratio")
    duration: Duration = Field(default=Duration.SHORT, description="Video duration in seconds")
    negative_prompt: Optional[str] = Field(None, description="What to avoid in generation")
    cfg_scale: float = Field(default=0.5, ge=0.0, le=1.0, description="Guidance scale")
    seed: Optional[int] = Field(None, description="Random seed for reproducibility")


class Image2VideoRequest(BaseModel):
    """Request model for image-to-video generation."""
    image_url: str = Field(..., description="URL of the source image")
    prompt: str = Field(..., description="Text description for animation")
    model: KlingModel = Field(default=KlingModel.STANDARD, description="Model to use")
    duration: Duration = Field(default=Duration.SHORT, description="Video duration in seconds")
    negative_prompt: Optional[str] = Field(None, description="What to avoid in generation")
    cfg_scale: float = Field(default=0.5, ge=0.0, le=1.0, description="Guidance scale")
    seed: Optional[int] = Field(None, description="Random seed for reproducibility")


class TaskResponse(BaseModel):
    """Response model for task creation."""
    task_id: str
    status: str
    message: str
    created_at: str


class TaskStatusResponse(BaseModel):
    """Response model for task status."""
    task_id: str
    status: str
    video_url: Optional[str] = None
    error: Optional[str] = None
    created_at: str
    completed_at: Optional[str] = None


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "name": "Kling AI Video Generator API",
        "version": "1.0.0",
        "endpoints": {
            "generate_text2video": "/api/v1/generate/text2video",
            "generate_image2video": "/api/v1/generate/image2video",
            "task_status": "/api/v1/tasks/{task_id}",
            "health": "/health"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "timestamp": datetime.now(UTC).isoformat()}


@app.post("/api/v1/generate/text2video", response_model=TaskResponse)
async def generate_text2video(request: Text2VideoRequest, background_tasks: BackgroundTasks):
    """
    Generate a video from text prompt.

    This endpoint initiates video generation and returns a task_id.
    Use the task_id to check status and retrieve the video URL when ready.
    """
    try:
        # Generate video
        result = await kling_client.generate_video(
            prompt=request.prompt,
            model=request.model,
            aspect_ratio=request.aspect_ratio,
            duration=request.duration,
            negative_prompt=request.negative_prompt,
            cfg_scale=request.cfg_scale,
            seed=request.seed
        )

        # Extract task_id from Kling AI response
        data = result.get("data", {})
        task_id = data.get("task_id") or str(uuid.uuid4())
        created_at = datetime.now(UTC).isoformat()

        # Store task info
        tasks_storage[task_id] = {
            "task_id": task_id,
            "status": data.get("task_status", "processing"),
            "created_at": created_at,
            "kling_response": result
        }

        return TaskResponse(
            task_id=task_id,
            status="processing",
            message="Video generation started successfully",
            created_at=created_at
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to start video generation: {str(e)}")


@app.post("/api/v1/generate/image2video", response_model=TaskResponse)
async def generate_image2video(request: Image2VideoRequest):
    """
    Generate a video from an image and text prompt.

    This endpoint initiates video generation from an image and returns a task_id.
    Use the task_id to check status and retrieve the video URL when ready.
    """
    try:
        # Generate video
        result = await kling_client.generate_video_from_image(
            image_url=request.image_url,
            prompt=request.prompt,
            model=request.model,
            duration=request.duration,
            negative_prompt=request.negative_prompt,
            cfg_scale=request.cfg_scale,
            seed=request.seed
        )

        # Extract task_id from Kling AI response
        data = result.get("data", {})
        task_id = data.get("task_id") or str(uuid.uuid4())
        created_at = datetime.now(UTC).isoformat()

        # Store task info
        tasks_storage[task_id] = {
            "task_id": task_id,
            "status": data.get("task_status", "processing"),
            "created_at": created_at,
            "kling_response": result
        }

        return TaskResponse(
            task_id=task_id,
            status="processing",
            message="Video generation from image started successfully",
            created_at=created_at
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to start video generation: {str(e)}")


@app.get("/api/v1/tasks/{task_id}", response_model=TaskStatusResponse)
async def get_task_status(task_id: str):
    """
    Check the status of a video generation task.

    Returns the current status and video URL if completed.
    """
    try:
        # Check Kling API for current status
        status_result = await kling_client.get_task_status(task_id)

        # Parse Kling AI response structure
        data = status_result.get("data", {})
        task_status = data.get("task_status", "unknown")
        task_result = data.get("task_result", {})
        videos = task_result.get("videos", [])
        video_url = videos[0].get("url") if videos else None

        # Map Kling AI status to our status
        status_map = {
            "submitted": "processing",
            "processing": "processing",
            "succeed": "completed",
            "failed": "failed"
        }
        mapped_status = status_map.get(task_status, task_status)

        # Update local storage
        if task_id in tasks_storage:
            tasks_storage[task_id].update({
                "status": mapped_status,
                "video_url": video_url,
                "error": data.get("task_status_msg") if task_status == "failed" else None
            })
            if mapped_status == "completed":
                tasks_storage[task_id]["completed_at"] = datetime.now(UTC).isoformat()

        return TaskStatusResponse(
            task_id=task_id,
            status=mapped_status,
            video_url=video_url,
            error=data.get("task_status_msg") if task_status == "failed" else None,
            created_at=tasks_storage.get(task_id, {}).get("created_at", ""),
            completed_at=tasks_storage.get(task_id, {}).get("completed_at")
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get task status: {str(e)}")


@app.get("/api/v1/tasks")
async def list_tasks():
    """List all tracked tasks."""
    return {
        "tasks": list(tasks_storage.values()),
        "total": len(tasks_storage)
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=settings.host, port=settings.port)
