import json
import logging
from typing import Any

import requests

from src.config import settings

logger = logging.getLogger(__name__)


class AutoAIService:
    """Service class for AI-powered content generation."""

    def __init__(self) -> None:
        self.unsplash_api_key = settings.unsplash_api_key
        # Lazy import to avoid circular import issues
        self._gemini: object | None = None
        self._mistral: object | None = None

        if not self.unsplash_api_key:
            logger.warning("UNSPLASH_API_KEY not set. Image search functionality will be disabled.")

    @property
    def gemini(self):  # type: ignore[no-untyped-def]
        """Lazy load Gemini client."""
        if self._gemini is None:
            from src.clients.gemini_client import GeminiClient

            self._gemini = GeminiClient()
        return self._gemini

    @property
    def mistral(self):  # type: ignore[no-untyped-def]
        """Lazy load Mistral client."""
        if self._mistral is None:
            from src.clients.mistral_client import MistralClient

            self._mistral = MistralClient()
        return self._mistral

    def generate(self, prompt: str, image_bytes_list: list[bytes] | None = None) -> str:
        """
        Generate content based on prompt and optional images.

        Args:
            prompt: Text prompt for generation
            image_bytes_list: Optional list of image bytes for multimodal generation

        Returns:
            Generated content as string
        """
        try:
            if image_bytes_list:
                # Multimodal: images + prompt
                logger.info(f"Generating multimodal content with {len(image_bytes_list)} images")
                result = self.gemini.generate_multimodal(prompt, image_bytes_list=image_bytes_list)

                # Clean up multimodal response to prevent duplicate content
                if isinstance(result, str):
                    # Remove any potential duplicate content
                    lines = result.split("\n")
                    unique_lines: list[str] = []
                    seen_lines = set()

                    for line in lines:
                        line = line.strip()
                        if line and line not in seen_lines:
                            unique_lines.append(line)
                            seen_lines.add(line)

                    result = "\n".join(unique_lines)

                return str(result)
            else:
                # Text only
                logger.info("Generating text-only content")
                return str(self.mistral.generate_text(prompt))
        except Exception as e:
            logger.error(f"Error in generate: {e}")
            raise

    def search_unsplash_image(self, query: str) -> str | None:
        """
        Search Unsplash for an image and return the URL.

        Args:
            query: Search query for the image

        Returns:
            Image URL or None if not found
        """
        if not self.unsplash_api_key:
            logger.warning("Unsplash API key not available")
            return None

        url = "https://api.unsplash.com/search/photos"
        params: dict[str, Any] = {
            "query": query,
            "per_page": 1,
            "client_id": self.unsplash_api_key,
        }

        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data: dict[str, Any] = response.json()

            if data.get("results"):
                first = data["results"][0]
                urls = first.get("urls", {})
                small = urls.get("small")
                if isinstance(small, str):
                    return small
            return None
        except requests.exceptions.RequestException as e:
            logger.error(f"Unsplash API Error: {e}")
            return None

    def generate_recipe_with_image(self, prompt: str) -> dict[str, Any]:
        """
        Generate recipes based on ingredients with image search.

        Args:
            prompt: Ingredients or recipe description

        Returns:
            Dictionary containing recipe data and images
        """
        recipe_prompt = self._build_recipe_prompt(prompt)

        try:
            response = self.gemini.generate_text(recipe_prompt)
            recipes_json = self._parse_recipe_response(response)

            # Enhance recipes with images
            enhanced_recipes = self._enhance_recipes_with_images(recipes_json)

            return {
                "type": "recipe_response",
                "recipes": enhanced_recipes,
            }
        except Exception as e:
            logger.error(f"Error generating recipe: {e}")
            return {
                "type": "text_response",
                "text": response.strip() if "response" in locals() else "Error generating recipe",
            }

    def _build_recipe_prompt(self, ingredients: str) -> str:
        """Build the recipe generation prompt."""
        return f"""
        You are a recipe assistant. Based on the following ingredients, suggest 1 to 3 recipes.
        For each recipe, provide the following fields in a single JSON array: "id", "name", "image_search_term", "ingredients", and "instructions".
        The "id" should be a unique string.
        The "image_search_term" should be a short phrase to search for a relevant image (e.g., "spaghetti carbonara").
        The "ingredients" field must be a JSON array of strings.
        The "instructions" field must be a single string.
        
        Example JSON response:
        [
            {{
                "id": "unique-id-1",
                "name": "Spaghetti Carbonara",
                "image_search_term": "spaghetti carbonara",
                "ingredients": ["spaghetti", "eggs", "bacon", "parmesan cheese", "black pepper"],
                "instructions": "Cook spaghetti according to package directions..."
            }}
        ]
        
        Ingredients provided by the user: {ingredients}
        
        Return ONLY the JSON array. Do not include any other text.
        """

    def _parse_recipe_response(self, response: str) -> list[dict[str, Any]]:
        """Parse the AI response into structured recipe data."""
        try:
            recipe_text = response.strip().removeprefix("```json\n").removesuffix("\n```")
            parsed: list[dict[str, Any]] = json.loads(recipe_text)
            return parsed
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse recipe JSON: {e}")
            raise ValueError("Invalid recipe response format") from e

    def _enhance_recipes_with_images(self, recipes: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Enhance recipes with image URLs from Unsplash."""
        for recipe in recipes:
            search_term = recipe.get("image_search_term")
            if isinstance(search_term, str) and search_term:
                image_url = self.search_unsplash_image(search_term)
                recipe["image"] = (
                    image_url or "https://via.placeholder.com/300?text=Image+Not+Found"
                )
            else:
                recipe["image"] = "https://via.placeholder.com/300?text=Image+Not+Found"
        return recipes

    def generate_travel_plan(self, prompt: str) -> str:
        """
        Generate a travel plan based on the user prompt.

        Args:
            prompt: Travel destination or plan description

        Returns:
            JSON string containing travel activities
        """
        travel_prompt = self._build_travel_prompt(prompt)

        try:
            response = self.gemini.generate_text(travel_prompt)
            return self._clean_json_response(response)
        except Exception as e:
            logger.error(f"Error generating travel plan: {e}")
            raise

    def _build_travel_prompt(self, destination: str) -> str:
        """Build the travel plan generation prompt."""
        return f"""
        Create a detailed travel plan based on this prompt: {destination}
        
        Return ONLY valid JSON in this structure:
        [
            {{
                "id": 1,
                "day": 1,
                "startTime": "09:00",
                "endTime": "10:00",
                "name": "Eiffel Tower",
                "lat": 48.8584,
                "lng": 2.2945,
                "address": "Champ de Mars, 5 Avenue Anatole France, 75007 Paris, France",
                "rating": 4.8,
                "phone": "+33 892 701 230",
                "description": "Iconic landmark offering panoramic views."
            }}
        ]

        Rules:
        - Split activities evenly across days.
        - Each day must have 2–4 activities.
        - Use realistic times (09:00, 11:00, 14:00, 17:00).
        - Keep reasonable duration between startTime and endTime.
        - Do not return any text outside of the JSON.
        """

    def _clean_json_response(self, response: str) -> str:
        """Clean and extract JSON from AI response."""
        return response.strip().removeprefix("```json\n").removesuffix("\n```")

    def generate_with_selected_model(self, prompt: str, model: str = "gemini") -> str:
        """
        Generate content using a specific AI model.

        Args:
            prompt: Text prompt for generation
            model: AI model to use ("gemini" or "mistral")

        Returns:
            Generated content as string
        """
        try:
            if model == "gemini":
                return str(self.gemini.generate_text(prompt))
            elif model == "mistral":
                return str(self.mistral.generate_text(prompt))
            else:
                raise ValueError(f"Unsupported model: {model}")
        except Exception as e:
            logger.error(f"Error in generate_with_selected_model: {e}")
            raise
