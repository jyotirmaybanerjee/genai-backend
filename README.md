# AutoAI Backend

A modern, optimized backend service for AI-powered content generation using FastAPI, Gemini, and Mistral AI models.

## 🚀 Features

- **Multimodal AI Generation**: Support for text + image inputs using Gemini
- **Text-Only Generation**: Efficient text generation using Mistral
- **Recipe Generation**: AI-powered recipe suggestions with image search
- **Travel Planning**: Intelligent travel itinerary generation
- **Model Selection**: Choose between different AI models
- **Async Processing**: High-performance async/await implementation
- **Input Validation**: Comprehensive request validation with Pydantic
- **Error Handling**: Robust error handling and logging
- **Configuration Management**: Environment-based configuration
- **API Documentation**: Auto-generated OpenAPI/Swagger docs

## 🏗️ Architecture

```
src/
├── api.py              # FastAPI application and endpoints
├── service.py          # Business logic and AI service orchestration
├── config.py           # Configuration management
├── models.py           # Pydantic data models
├── utils.py            # Utility functions and helpers
├── clients/            # AI client implementations
│   ├── base_client.py
│   ├── gemini_client.py
│   └── mistral_client.py
└── main.py             # Example usage and testing
```

## 📋 Requirements

- Python 3.8+
- FastAPI
- Pydantic
- Uvicorn
- Requests
- Python-dotenv

## 🛠️ Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd genai-backend
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your API keys
   ```

## ⚙️ Configuration

Create a `.env` file with the following variables:

```env
# AI Model API Keys
GOOGLE_API_KEY=your_gemini_api_key
MISTRAL_API_KEY=your_mistral_api_key

# External Services
UNSPLASH_API_KEY=your_unsplash_api_key

# Application Settings
LOG_LEVEL=INFO
CORS_ORIGINS=http://localhost:3000,http://localhost:3001
MAX_PROMPT_LENGTH=1000
MAX_IMAGE_SIZE_MB=10
REQUEST_TIMEOUT=30
```

## 🚀 Running the Application

### Development Server
```bash
python run.py
```

### Production Server
```bash
uvicorn src.api:app --host 0.0.0.0 --port 8000
```

### Debug
```bash
uvicorn src.api:app --reload --host 0.0.0.0 --port 8000 --log-level debug
```

### Using Docker
```bash
docker build -t autoai-backend .
docker run -p 8000:8000 autoai-backend
```

## 📚 API Endpoints

### 1. Generate Content
```http
POST /generate/
Content-Type: multipart/form-data

prompt: "Your text prompt here"
images: [optional image files]
```

### 2. Generate Recipe with Image
```http
POST /generate_recipe_with_image
Content-Type: application/json

{
  "prompt": "chicken, rice, broccoli"
}
```

### 3. Generate Travel Plan
```http
POST /travel_plan
Content-Type: application/json

{
  "prompt": "3 days in Paris"
}
```

### 4. Generate with Selected Model
```http
POST /generate_with_selected_model
Content-Type: application/json

{
  "prompt": "Your prompt here",
  "model": "gemini"  // or "mistral"
}
```

### 5. Health Check
```http
GET /health
```

## 🔧 Development

### Running Tests
```bash
# Install test dependencies
pip install pytest pytest-asyncio

# Run tests
pytest
```

### Code Quality
```bash
# Install linting tools
pip install black isort flake8

# Format code
black src/
isort src/

# Lint code
flake8 src/
```

### Adding New Endpoints

1. **Define the model** in `src/models.py`
2. **Add business logic** in `src/service.py`
3. **Create the endpoint** in `src/api.py`
4. **Add validation** in `src/utils.py` if needed

## 🚀 Performance Optimizations

- **Async Processing**: All endpoints use async/await for better performance
- **Timeout Handling**: Configurable request timeouts prevent hanging requests
- **Image Validation**: Efficient image processing with size and type validation
- **Error Caching**: Intelligent error handling with proper HTTP status codes
- **Logging**: Structured logging for better debugging and monitoring

## 🔒 Security Features

- **Input Validation**: Comprehensive request validation using Pydantic
- **File Upload Security**: Image type and size validation
- **CORS Configuration**: Configurable cross-origin resource sharing
- **Error Sanitization**: Safe error messages without sensitive information
- **Rate Limiting**: Built-in request timeout handling

## 📊 Monitoring

- **Health Checks**: `/health` endpoint for service monitoring
- **Structured Logging**: JSON-formatted logs for easy parsing
- **Error Tracking**: Comprehensive error logging and handling
- **Performance Metrics**: Request timing and processing statistics

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Create an issue in the repository
- Check the API documentation at `/docs` when running the server
- Review the example usage in `src/main.py`
