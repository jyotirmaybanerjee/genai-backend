from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import List, Optional
import logging

from src.config import settings
from src.service import AutoAIService
from src.utils import setup_logging, process_uploaded_images, validate_prompt
from src.models import (
    GenerateRequest, GenerateResponse, RecipeRequest, RecipeResponse,
    TravelPlanRequest, ModelSelectionRequest, ErrorResponse, HealthResponse
)

# New: Rate limiting and metrics
from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from fastapi import Request
from prometheus_fastapi_instrumentator import Instrumentator

# New: Sentry
import sentry_sdk

# Setup logging
logger = setup_logging()

# Initialize Sentry (only if DSN provided)
if settings.sentry_dsn:
    sentry_sdk.init(
        dsn=settings.sentry_dsn,
        traces_sample_rate=settings.sentry_traces_sample_rate,
        profiles_sample_rate=settings.sentry_profiles_sample_rate,
        environment=settings.environment,
        enable_tracing=settings.sentry_traces_sample_rate > 0,
    )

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

# New: Limiter setup
limiter = Limiter(key_func=get_remote_address, default_limits=[settings.rate_limit_default])
app.state.limiter = limiter

@app.exception_handler(RateLimitExceeded)
async def rate_limit_handler(request: Request, exc: RateLimitExceeded):
    return JSONResponse(status_code=429, content={"error": "Too Many Requests"})

# New: API key auth dependency
from fastapi import Security
from fastapi.security.api_key import APIKeyHeader

_api_key_header = APIKeyHeader(name=settings.api_key_header_name, auto_error=False)

def verify_api_key(api_key: Optional[str] = Security(_api_key_header)) -> str:
    if not settings.api_keys:
        # If no keys configured, allow in non-production for convenience
        if settings.environment.lower() == "production":
            raise HTTPException(status_code=401, detail="API key required")
        return "anonymous"
    if not api_key or api_key not in settings.api_keys:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return api_key

# New: Metrics (moved here after verify_api_key)
if settings.enable_metrics:
    Instrumentator().instrument(app).expose(app)

    if settings.protect_metrics:
        from fastapi.routing import APIRoute
        from starlette.responses import PlainTextResponse

        # Re-register /metrics with API key protection
        metrics_route = next((r for r in app.routes if isinstance(r, APIRoute) and r.path == "/metrics"), None)
        if metrics_route:
            app.router.routes.remove(metrics_route)

        @app.get("/metrics")
        async def protected_metrics(api_key: str = Depends(verify_api_key)):
            from prometheus_client import generate_latest, CONTENT_TYPE_LATEST
            data = generate_latest()  # type: ignore
            return PlainTextResponse(data, media_type=CONTENT_TYPE_LATEST)

# Protect OpenAPI schema in production
from fastapi.routing import APIRoute
if settings.environment.lower() == "production":
    openapi_route = next((r for r in app.routes if isinstance(r, APIRoute) and r.path == "/openapi.json"), None)
    if openapi_route:
        app.router.routes.remove(openapi_route)

    @app.get("/openapi.json")
    async def protected_openapi(api_key: str = Depends(verify_api_key)):
        return JSONResponse(app.openapi())

    # Protect Swagger UI and ReDoc
    from fastapi.openapi.docs import get_swagger_ui_html, get_redoc_html

    docs_route = next((r for r in app.routes if isinstance(r, APIRoute) and r.path == "/docs"), None)
    if docs_route:
        app.router.routes.remove(docs_route)

    redoc_route = next((r for r in app.routes if isinstance(r, APIRoute) and r.path == "/redoc"), None)
    if redoc_route:
        app.router.routes.remove(redoc_route)

    @app.get("/docs")
    async def protected_swagger_ui(api_key: str = Depends(verify_api_key)):
        return get_swagger_ui_html(openapi_url="/openapi.json", title=f"{settings.api_title} - Swagger UI")

    @app.get("/redoc")
    async def protected_redoc(api_key: str = Depends(verify_api_key)):
        return get_redoc_html(openapi_url="/openapi.json", title=f"{settings.api_title} - ReDoc")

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
@limiter.limit(settings.rate_limit_default)
async def generate(
    request: Request,
    prompt: str = Form(..., description="Text prompt for generation"),
    images: Optional[List[UploadFile]] = File(None, description="Optional images for multimodal generation"),
    api_key: str = Depends(verify_api_key)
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
@limiter.limit(settings.rate_limit_default)
async def generate_recipe_with_image(request: Request, request_body: RecipeRequest, api_key: str = Depends(verify_api_key)):
    """
    Generate recipes based on ingredients with image search.
    
    - **prompt**: Ingredients or recipe description
    """
    try:
        # Validate prompt
        validate_prompt(request_body.prompt)
        
        # Generate recipe (this is a sync method, no need to await)
        result = service.generate_recipe_with_image(request_body.prompt)
        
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
@limiter.limit(settings.rate_limit_default)
async def travel_plan(request: Request, request_body: TravelPlanRequest, api_key: str = Depends(verify_api_key)):
    """
    Generate a travel plan based on destination description.
    
    - **prompt**: Travel destination or plan description
    """
    try:
        # Validate prompt
        validate_prompt(request_body.prompt)
        
        # Generate travel plan (this is a sync method, no need to await)
        result = service.generate_travel_plan(request_body.prompt)
        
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
@limiter.limit(settings.rate_limit_default)
async def multimodelchat(request: Request, request_body: ModelSelectionRequest, api_key: str = Depends(verify_api_key)):
    """
    Generate content using a specific AI model.
    
    - **prompt**: Text prompt for generation
    - **model**: AI model to use ("gemini" or "mistral")
    """
    try:
        # Validate prompt
        validate_prompt(request_body.prompt)
        
        # Generate content (this is a sync method, no need to await)
        result = service.generate_with_selected_model(request_body.prompt, request_body.model)
        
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

@app.get("/readiness", response_model=HealthResponse)
async def readiness_check():
    """Readiness check endpoint for orchestrators."""
    # Minimal readiness: config loaded and service constructible
    status = "ok"
    try:
        _ = service
    except Exception:
        status = "degraded"
    return HealthResponse(status=status, version=settings.api_version)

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