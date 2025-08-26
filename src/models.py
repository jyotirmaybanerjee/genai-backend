import uuid
from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class ModelType(str, Enum):
    GEMINI = "gemini"
    MISTRAL = "mistral"


class GenerateRequest(BaseModel):
    prompt: str = Field(..., min_length=1, max_length=1000, description="The prompt for generation")
    images: list[bytes] | None = Field(
        None, description="List of image bytes for multimodal generation"
    )


class GenerateResponse(BaseModel):
    id: str = Field(
        default_factory=lambda: str(uuid.uuid4()), description="Unique response identifier"
    )
    result: str = Field(..., description="Generated content")
    model_used: str = Field(..., description="Model used for generation")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Response timestamp")


class RecipeRequest(BaseModel):
    prompt: str = Field(
        ..., min_length=1, max_length=500, description="Ingredients or recipe description"
    )


class RecipeItem(BaseModel):
    id: str = Field(..., description="Unique recipe identifier")
    name: str = Field(..., description="Recipe name")
    image_search_term: str = Field(..., description="Search term for recipe image")
    ingredients: list[str] = Field(..., description="List of ingredients")
    instructions: str = Field(..., description="Cooking instructions")
    image: str | None = Field(None, description="Image URL")


class RecipeResponse(BaseModel):
    type: str = Field(default="recipe_response", description="Response type")
    recipes: list[RecipeItem] = Field(..., description="List of recipes")


class TravelPlanRequest(BaseModel):
    prompt: str = Field(
        ..., min_length=1, max_length=500, description="Travel destination or plan description"
    )


class TravelActivity(BaseModel):
    id: int = Field(..., description="Activity identifier")
    day: int = Field(..., ge=1, description="Day number")
    startTime: str = Field(..., description="Start time (HH:MM format)")
    endTime: str = Field(..., description="End time (HH:MM format)")
    name: str = Field(..., description="Activity name")
    lat: float = Field(..., description="Latitude")
    lng: float = Field(..., description="Longitude")
    address: str = Field(..., description="Full address")
    rating: float = Field(..., ge=0, le=5, description="Rating out of 5")
    phone: str = Field(..., description="Phone number")
    description: str = Field(..., description="Activity description")


class ModelSelectionRequest(BaseModel):
    prompt: str = Field(..., min_length=1, max_length=1000, description="The prompt for generation")
    model: ModelType = Field(default=ModelType.GEMINI, description="AI model to use")


class ErrorResponse(BaseModel):
    error: str = Field(..., description="Error message")
    detail: str | None = Field(None, description="Additional error details")


class HealthResponse(BaseModel):
    status: str = Field(default="ok", description="Service status")
    version: str = Field(default="1.0.0", description="API version")
