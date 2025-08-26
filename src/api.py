from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import List, Optional
import logging

from src.config import settings
from src.service import AutoAIService
from src.utils import setup_logging, process_uploaded_images, validate_prompt, run_with_timeout
from src.models import (
    GenerateRequest, GenerateResponse, RecipeRequest, RecipeResponse,
    TravelPlanRequest, ModelSelectionRequest, ErrorResponse, HealthResponse
)

# Setup logging
logger = setup_logging()

# Initialize FastAPI app with configuration
app = FastAPI(
    title=settings.api_title,
    version=settings.api_version,
    description=settings.api_description
)

# Initialize service
service = AutoAIService()

# Add CORS middleware with configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=settings.cors_allow_credentials,
    allow_methods=settings.cors_allow_methods,
    allow_headers=settings.cors_allow_headers,
)

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler for unhandled errors."""
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(
            error="Internal server error",
            detail="An unexpected error occurred"
        ).dict()
    )

@app.post("/generate/", response_model=GenerateResponse)
async def generate(
    prompt: str = Form(..., description="Text prompt for generation"),
    images: Optional[List[UploadFile]] = File(None, description="Optional images for multimodal generation")
):
    """
    Generate content based on text prompt and optional images.
    
    - **prompt**: Text prompt for generation
    - **images**: Optional list of images for multimodal generation
    """
    try:
        # Validate prompt
        validate_prompt(prompt)
        
        # Process images if provided
        image_bytes_list = []
        if images:
            image_bytes_list = await process_uploaded_images(images)
            logger.info(f"Processing {len(images)} images for multimodal generation")
        
        # Generate content (this is a sync method, no need to await)
        result = service.generate(prompt, image_bytes_list=image_bytes_list)
        
        # Ensure result is a string and clean it up
        if isinstance(result, str):
            # Clean up any potential duplicate content or malformed responses
            result = result.strip()
            # Remove any duplicate newlines or spaces
            result = " ".join(result.split())
            # Ensure the result is not empty
            if not result:
                result = "No content generated. Please try again."
        else:
            # Convert to string if it's not already
            result = str(result)
        
        # Determine which model was used
        model_used = "gemini" if image_bytes_list else "mistral"
        
        # Log the response for debugging
        logger.info(f"Generated response with ID for {model_used} model")
        
        return GenerateResponse(
            result=result,
            model_used=model_used
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in generate endpoint: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Generation failed: {str(e)}"
        )

@app.post("/generate_recipe_with_image", response_model=RecipeResponse)
async def generate_recipe_with_image(request: RecipeRequest):
    """
    Generate recipes based on ingredients with image search.
    
    - **prompt**: Ingredients or recipe description
    """
    try:
        # Validate prompt
        validate_prompt(request.prompt)
        
        # Generate recipe (this is a sync method, no need to await)
        result = service.generate_recipe_with_image(request.prompt)
        
        if result.get("type") == "recipe_response":
            return RecipeResponse(**result)
        else:
            # Handle text response case
            raise HTTPException(
                status_code=400,
                detail="Failed to generate structured recipe"
            )
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in generate_recipe_with_image: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Recipe generation failed: {str(e)}"
        )

@app.post("/travel_plan")
async def travel_plan(request: TravelPlanRequest):
    """
    Generate a travel plan based on destination description.
    
    - **prompt**: Travel destination or plan description
    """
    try:
        # Validate prompt
        validate_prompt(request.prompt)
        
        # Generate travel plan (this is a sync method, no need to await)
        result = service.generate_travel_plan(request.prompt)
        
        return {"result": result}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in travel_plan: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Travel plan generation failed: {str(e)}"
        )

@app.post("/multimodelchat")
async def multimodelchat(request: ModelSelectionRequest):
    """
    Generate content using a specific AI model.
    
    - **prompt**: Text prompt for generation
    - **model**: AI model to use ("gemini" or "mistral")
    """
    try:
        # Validate prompt
        validate_prompt(request.prompt)
        
        # Generate content (this is a sync method, no need to await)
        result = service.generate_with_selected_model(request.prompt, request.model)
        return {"result": result}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in generate_with_selected_model: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Generation failed: {str(e)}"
        )

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return HealthResponse(
        status="ok",
        version=settings.api_version
    )

@app.get("/", response_model=dict)
async def read_root():
    """Root endpoint with API information."""
    return {
        "message": "Welcome to the AutoAI Backend!",
        "version": settings.api_version,
        "docs": "/docs",
        "health": "/health"
    }

@app.get("/version", response_model=dict)
async def get_version():
    """Get API version information."""
    return {"version": settings.api_version}