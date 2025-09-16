#!/usr/bin/env python3
"""
FastAPI server for Arduino Code Generation Crew
Provides REST API endpoints for Arduino sketch generation with library integration
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Dict, List, Any, Optional
import uvicorn
import json
import logging
import os
from datetime import datetime

# Import the main crew
from .crews.codegen_crew import ArduinoCodeGenerationCrew
from .utils.llm_config import LLMConfig, get_llm_status

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Arduino Code Generation API",
    description="Specialized Arduino code generation with library integration using CrewAI",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize the crew
arduino_crew = ArduinoCodeGenerationCrew()

# Pydantic models for API requests/responses
class ComponentConfig(BaseModel):
    name: str = Field(description="Component name/identifier")
    type: str = Field(description="Component type (LED, DHT22, SERVO, etc.)")
    pins: List[int] = Field(default=[], description="Pin numbers used by component")
    model: Optional[str] = Field(default=None, description="Specific component model")
    configuration: Optional[Dict[str, Any]] = Field(default={}, description="Additional configuration")

class ProjectFeatures(BaseModel):
    use_interrupts: Optional[bool] = Field(default=False, description="Enable interrupt handling")
    power_saving: Optional[bool] = Field(default=False, description="Enable power saving features")
    serial_debug: Optional[bool] = Field(default=True, description="Enable serial debugging")
    error_recovery: Optional[bool] = Field(default=False, description="Enable error recovery")
    watchdog: Optional[bool] = Field(default=False, description="Enable watchdog timer")
    ota_update: Optional[bool] = Field(default=False, description="Enable OTA updates")

class LibraryPreferences(BaseModel):
    preferred: Optional[List[str]] = Field(default=[], description="Preferred libraries to use")
    excluded: Optional[List[str]] = Field(default=[], description="Libraries to avoid")
    version_constraints: Optional[Dict[str, str]] = Field(default={}, description="Version constraints")

class CodeStyle(BaseModel):
    naming_convention: Optional[str] = Field(default="camelCase", description="Variable naming style")
    comment_level: Optional[str] = Field(default="standard", description="Comment verbosity")
    structure: Optional[str] = Field(default="modular", description="Code organization style")

class LLMConfig(BaseModel):
    mode: Optional[str] = Field(default="online", description="LLM mode: online or offline")
    model: Optional[str] = Field(default="", description="Specific model to use")
    temperature: Optional[float] = Field(default=0.3, description="LLM temperature")
    max_tokens: Optional[int] = Field(default=4000, description="Maximum tokens")

class GenerateSketchRequest(BaseModel):
    project_description: str = Field(description="Description of the Arduino project")
    components: List[ComponentConfig] = Field(description="List of components in the project")
    board_type: str = Field(default="arduino_uno", description="Arduino board type")
    features: Optional[ProjectFeatures] = Field(default=ProjectFeatures(), description="Project features")
    libraries: Optional[LibraryPreferences] = Field(default=LibraryPreferences(), description="Library preferences")
    optimization_level: Optional[str] = Field(default="balanced", description="Optimization level")
    code_style: Optional[CodeStyle] = Field(default=CodeStyle(), description="Code style preferences")
    llm_config: Optional[LLMConfig] = Field(default=LLMConfig(), description="LLM configuration")

class OptimizeSketchRequest(BaseModel):
    code: str = Field(description="Arduino code to optimize")
    board_type: str = Field(default="arduino_uno", description="Target Arduino board")
    optimization_goals: List[str] = Field(default=["memory", "performance"], description="Optimization goals")
    preserve_functionality: bool = Field(default=True, description="Preserve original functionality")
    llm_config: Optional[LLMConfig] = Field(default=LLMConfig(), description="LLM configuration")

class ValidateSketchRequest(BaseModel):
    code: str = Field(description="Arduino code to validate")
    board_type: str = Field(default="arduino_uno", description="Target Arduino board")
    strict_mode: bool = Field(default=False, description="Enable strict validation")
    check_libraries: bool = Field(default=True, description="Validate library usage")
    llm_config: Optional[LLMConfig] = Field(default=LLMConfig(), description="LLM configuration")

# API Response models
class SketchResponse(BaseModel):
    main_file: str
    header_files: Dict[str, str] = {}
    source_files: Dict[str, str] = {}

class LibraryInfo(BaseModel):
    name: str
    version: str
    purpose: str
    documentation_url: Optional[str] = None

class PinConnection(BaseModel):
    component: str
    pin: int
    type: str
    description: str

class Metadata(BaseModel):
    total_lines: int
    estimated_flash_usage: float
    estimated_sram_usage: float
    libraries_used: List[LibraryInfo]
    board_compatibility: List[str]
    trace_file: Optional[str] = None

class Documentation(BaseModel):
    setup_instructions: str
    usage_guide: str
    pin_connections: List[PinConnection]
    configuration_parameters: Dict[str, Any] = {}

class LLMMetadata(BaseModel):
    mode: str
    model_used: str
    execution_time: float
    tokens_used: Optional[int] = None

class GenerateSketchResponse(BaseModel):
    sketch: SketchResponse
    metadata: Metadata
    documentation: Documentation
    validation_report: str
    optimization_report: str
    llm_metadata: LLMMetadata
    crew_output: Optional[str] = None

class HealthResponse(BaseModel):
    status: str
    llm_mode: str
    llm_model: str
    llm_endpoint: str
    crew_status: str
    uptime: float
    version: str
    timestamp: str

# API Endpoints

@app.get("/")
async def root():
    """API root endpoint with information"""
    return {
        "service": "Arduino Code Generation API",
        "version": "1.0.0",
        "description": "Specialized Arduino code generation with library integration",
        "status": "running",
        "capabilities": [
            "Arduino sketch generation",
            "Library integration",
            "Code optimization",
            "Hardware-specific optimizations",
            "Multi-board support"
        ],
        "endpoints": {
            "generate_sketch": "POST /api/generate_sketch",
            "optimize_sketch": "POST /api/optimize_sketch",
            "validate_sketch": "POST /api/validate_sketch",
            "health": "GET /health",
            "docs": "GET /docs"
        },
        "llm_modes": ["online", "offline"],
        "supported_boards": [
            "arduino_uno", "arduino_nano", "arduino_mega",
            "arduino_leonardo", "esp32", "esp8266"
        ]
    }

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint with LLM status"""
    try:
        llm_status = get_llm_status()

        return HealthResponse(
            status="healthy",
            llm_mode=llm_status["mode"],
            llm_model=llm_status["model"],
            llm_endpoint=llm_status["endpoint"],
            crew_status="initialized",
            uptime=0.0,  # Would track actual uptime
            version="1.0.0",
            timestamp=datetime.now().isoformat()
        )
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Health check failed: {str(e)}")

@app.post("/api/generate_sketch", response_model=GenerateSketchResponse)
async def generate_sketch(request: GenerateSketchRequest):
    """
    Generate complete Arduino sketch with library integration

    This endpoint uses specialized AI agents to:
    - Design sketch architecture
    - Select and integrate appropriate libraries
    - Optimize for target board and performance goals
    """
    try:
        logger.info(f"Generating sketch for: {request.project_description}")

        # Convert Pydantic models to dict for crew processing
        crew_request = {
            "project_description": request.project_description,
            "components": [comp.dict() for comp in request.components],
            "board_type": request.board_type,
            "features": request.features.dict() if request.features else {},
            "libraries": request.libraries.dict() if request.libraries else {},
            "optimization_level": request.optimization_level,
            "code_style": request.code_style.dict() if request.code_style else {},
            "llm_config": request.llm_config.dict() if request.llm_config else {}
        }

        # Generate sketch using the crew
        result = arduino_crew.generate_sketch(crew_request)

        logger.info(f"Sketch generated successfully: {len(result['sketch']['main_file'])} characters")

        # Convert response to Pydantic model
        return GenerateSketchResponse(
            sketch=SketchResponse(**result["sketch"]),
            metadata=Metadata(
                **{k: v for k, v in result["metadata"].items() if k != "libraries_used"},
                libraries_used=[LibraryInfo(**lib) for lib in result["metadata"]["libraries_used"]]
            ),
            documentation=Documentation(
                **{k: v for k, v in result["documentation"].items() if k != "pin_connections"},
                pin_connections=[PinConnection(**_sanitize_pin_connection(pin)) for pin in result["documentation"]["pin_connections"]]
            ),
            validation_report=result["validation_report"],
            optimization_report=result["optimization_report"],
            llm_metadata=LLMMetadata(**result["llm_metadata"]),
            crew_output=result.get("crew_output")
        )

    except Exception as e:
        logger.error(f"Sketch generation failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Sketch generation failed: {str(e)}")

def _sanitize_pin_connection(pin_data: dict) -> dict:
    """Sanitize pin connection data to ensure valid types for Pydantic model"""
    sanitized = pin_data.copy()

    # Try to convert pin to integer
    pin_value = pin_data.get('pin')
    if isinstance(pin_value, str):
        # Try to extract number from strings like "LED_PIN", "13", etc.
        import re
        numbers = re.findall(r'\d+', pin_value)
        if numbers:
            sanitized['pin'] = int(numbers[-1])  # Take the last number found
        else:
            # Default to pin 13 if can't parse
            sanitized['pin'] = 13
    elif isinstance(pin_value, (int, float)):
        sanitized['pin'] = int(pin_value)
    else:
        sanitized['pin'] = 0  # Default fallback

    # Ensure all required fields exist with defaults
    sanitized.setdefault('component', 'Unknown')
    sanitized.setdefault('type', 'digital')
    sanitized.setdefault('description', f"Pin {sanitized['pin']} connection")

    return sanitized

@app.post("/api/optimize_sketch")
async def optimize_sketch(request: OptimizeSketchRequest):
    """
    Optimize existing Arduino sketch for performance and memory usage

    Analyzes the provided code and applies optimizations based on:
    - Target board constraints
    - Optimization goals (memory, performance, power)
    - Code quality improvements
    """
    try:
        logger.info(f"Optimizing sketch for {request.board_type}")

        crew_request = {
            "code": request.code,
            "board_type": request.board_type,
            "optimization_goals": request.optimization_goals,
            "preserve_functionality": request.preserve_functionality,
            "llm_config": request.llm_config.dict() if request.llm_config else {}
        }

        result = arduino_crew.optimize_sketch(crew_request)

        logger.info("Sketch optimization completed")
        return result

    except Exception as e:
        logger.error(f"Sketch optimization failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Sketch optimization failed: {str(e)}")

@app.post("/api/validate_sketch")
async def validate_sketch(request: ValidateSketchRequest):
    """
    Validate Arduino sketch for syntax, structure, and best practices

    Performs comprehensive validation including:
    - Syntax checking
    - Structure validation
    - Library usage verification
    - Best practices compliance
    """
    try:
        logger.info(f"Validating sketch for {request.board_type}")

        # Import validation function
        from .tools.simple_tools import validate_arduino_code, select_arduino_libraries

        # Perform validation
        validation_result = validate_arduino_code(request.code)

        # Extract components for library validation if needed
        components = []
        if request.check_libraries:
            # Simple component extraction from code
            import re
            includes = re.findall(r'#include\s*[<"](.+?)[>"]', request.code)
            for include in includes:
                components.append({"type": include.replace(".h", "").upper()})

        library_analysis = select_arduino_libraries(components) if components else "No libraries detected"

        result = {
            "validation_status": "completed",
            "board_type": request.board_type,
            "code_length": len(request.code),
            "validation_report": validation_result,
            "library_analysis": library_analysis,
            "strict_mode": request.strict_mode,
            "timestamp": datetime.now().isoformat()
        }

        logger.info("Sketch validation completed")
        return result

    except Exception as e:
        logger.error(f"Sketch validation failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Sketch validation failed: {str(e)}")

@app.get("/api/models")
async def get_available_models():
    """Get available LLM models for both online and offline modes"""
    try:
        llm_config = LLMConfig()

        models = {
            "online": {
                "openai": ["gpt-4", "gpt-4-turbo", "gpt-3.5-turbo"],
                "anthropic": ["claude-3-opus", "claude-3-sonnet"],
                "current": llm_config.openai_model if llm_config.mode == "online" else None
            },
            "offline": {
                "ollama": llm_config.list_ollama_models() if llm_config.is_ollama_available() else [],
                "recommended": ["codellama", "deepseek-coder", "starcoder2"],
                "current": llm_config.ollama_model if llm_config.mode == "offline" else None
            },
            "current_mode": llm_config.mode
        }

        return models

    except Exception as e:
        logger.error(f"Failed to get models: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get models: {str(e)}")

@app.get("/api/boards")
async def get_supported_boards():
    """Get list of supported Arduino boards"""
    return {
        "supported_boards": [
            {
                "id": "arduino_uno",
                "name": "Arduino Uno",
                "flash": 32768,
                "sram": 2048,
                "eeprom": 1024,
                "frequency": 16
            },
            {
                "id": "arduino_nano",
                "name": "Arduino Nano",
                "flash": 32768,
                "sram": 2048,
                "eeprom": 1024,
                "frequency": 16
            },
            {
                "id": "arduino_mega",
                "name": "Arduino Mega 2560",
                "flash": 262144,
                "sram": 8192,
                "eeprom": 4096,
                "frequency": 16
            },
            {
                "id": "arduino_leonardo",
                "name": "Arduino Leonardo",
                "flash": 32768,
                "sram": 2560,
                "eeprom": 1024,
                "frequency": 16
            },
            {
                "id": "esp32",
                "name": "ESP32",
                "flash": 4194304,
                "sram": 520192,
                "eeprom": 0,
                "frequency": 240
            },
            {
                "id": "esp8266",
                "name": "ESP8266",
                "flash": 4194304,
                "sram": 81920,
                "eeprom": 0,
                "frequency": 80
            }
        ]
    }

# Error handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Custom HTTP exception handler"""
    return {
        "error": exc.detail,
        "status_code": exc.status_code,
        "timestamp": datetime.now().isoformat()
    }

@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """General exception handler for unexpected errors"""
    logger.error(f"Unexpected error: {str(exc)}")
    return {
        "error": "Internal server error",
        "detail": str(exc),
        "status_code": 500,
        "timestamp": datetime.now().isoformat()
    }

# Startup/shutdown events
@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    logger.info("Arduino Code Generation API starting up...")
    logger.info(f"LLM Mode: {get_llm_status()['mode']}")
    logger.info("API ready to accept requests")

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("Arduino Code Generation API shutting down...")

if __name__ == "__main__":
    # Get port from environment or default
    port = int(os.getenv("API_PORT", 8005))

    print("=" * 60)
    print("ARDUINO CODE GENERATION API")
    print("=" * 60)
    print(f"Starting server on port {port}")
    print(f"API Documentation: http://localhost:{port}/docs")
    print(f"Health Check: http://localhost:{port}/health")
    print("=" * 60)

    uvicorn.run(
        "src.arduino_codegen.fastapi_server:app",
        host="0.0.0.0",
        port=port,
        reload=True,
        log_level="info"
    )