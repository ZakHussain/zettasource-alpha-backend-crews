# Arduino Code Generation Crew

A specialized CrewAI implementation for generating production-ready Arduino sketches with comprehensive library integration. Supports both online (OpenAI/Claude) and offline (Ollama) LLM modes.

## Features

- **🎯 Specialized Arduino Code Generation**: Three AI agents focused on architecture, libraries, and optimization
- **📚 Intelligent Library Integration**: Automatic selection and configuration of Arduino libraries
- **🔄 Dual LLM Mode Support**: Switch between online (cloud) and offline (local) AI models
- **📊 Comprehensive Logging**: Full execution traces for debugging and monitoring
- **🚀 REST API**: FastAPI server with OpenAPI documentation
- **🧪 Extensive Testing**: Complete test suite for validation
- **⚡ Hardware-Aware**: Optimizations specific to Arduino board types

## Quick Start

### 1. Installation

```bash
# Clone or extract the project
cd arduino-codegen-crew

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration

Edit `.env` file:

```bash
# LLM Configuration
LLM_MODE=offline  # or "online" for cloud models

# For online mode (OpenAI)
OPENAI_API_KEY=your-api-key-here
MODEL=gpt-4

# For offline mode (Ollama)
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=codellama

# API Server
API_PORT=8005
```

### 3. Running the API Server

```bash
# Start the FastAPI server
python -m src.arduino_codegen.fastapi_server

# API will be available at:
# - Main API: http://localhost:8005
# - Documentation: http://localhost:8005/docs
# - Health Check: http://localhost:8005/health
```

### 4. Testing

```bash
# Test the crew directly
python test_crew.py

# Test LLM mode switching
python test_llm_modes.py

# Test API endpoints (requires server running)
python test_api.py
```

## API Usage

### Generate Arduino Sketch

```bash
curl -X POST "http://localhost:8005/api/generate_sketch" \
  -H "Content-Type: application/json" \
  -d '{
    "project_description": "LED controller with button input",
    "components": [
      {
        "name": "status_led",
        "type": "LED",
        "pins": [13]
      },
      {
        "name": "control_button",
        "type": "button",
        "pins": [2]
      }
    ],
    "board_type": "arduino_uno",
    "features": {
      "serial_debug": true,
      "power_saving": false
    }
  }'
```

### Python Client Example

```python
import requests

# Generate Arduino sketch
response = requests.post("http://localhost:8005/api/generate_sketch", json={
    "project_description": "Temperature monitoring system",
    "components": [
        {"name": "temp_sensor", "type": "DHT22", "pins": [2]},
        {"name": "display", "type": "LCD_I2C", "pins": []}
    ],
    "board_type": "arduino_uno",
    "features": {"serial_debug": True}
})

if response.status_code == 200:
    result = response.json()
    arduino_code = result["sketch"]["main_file"]
    print("Generated Arduino sketch:")
    print(arduino_code)
else:
    print(f"Error: {response.text}")
```

## Project Structure

```
arduino-codegen-crew/
├── src/
│   └── arduino_codegen/
│       ├── crews/
│       │   └── codegen_crew.py          # Main crew implementation
│       ├── tools/
│       │   ├── simple_tools.py          # Core generation functions
│       │   ├── code_generator.py        # Advanced code tools
│       │   ├── library_manager.py       # Library management
│       │   └── optimizer_tools.py       # Code optimization
│       ├── utils/
│       │   ├── llm_config.py           # LLM configuration
│       │   └── logging_utils.py        # Logging and tracing
│       └── fastapi_server.py           # REST API server
├── logs/                               # Operation logs
├── traces/                             # Execution traces
├── templates/                          # Code templates
├── test_crew.py                        # Direct crew tests
├── test_llm_modes.py                   # LLM mode tests
├── test_api.py                         # API endpoint tests
├── requirements.txt                    # Dependencies
├── .env                               # Configuration
└── README.md                          # This file
```

## Crew Architecture

### Specialized Agents

1. **Arduino Code Architect**
   - Designs sketch structure and architecture
   - Implements design patterns and best practices
   - Manages pin assignments and configurations

2. **Arduino Library Specialist**
   - Selects optimal libraries for components
   - Handles library dependencies and conflicts
   - Provides installation and configuration guidance

3. **Arduino Optimization Expert**
   - Optimizes code for memory and performance
   - Applies board-specific optimizations
   - Balances trade-offs between speed, size, and power

### Workflow Process

1. **Architecture Phase**: Design overall sketch structure
2. **Library Integration**: Select and configure required libraries
3. **Optimization**: Apply board-specific optimizations
4. **Validation**: Ensure code quality and functionality

## API Endpoints

### Core Endpoints

- `POST /api/generate_sketch` - Generate complete Arduino sketch
- `POST /api/optimize_sketch` - Optimize existing code
- `POST /api/validate_sketch` - Validate Arduino code
- `GET /health` - Health check and status
- `GET /api/models` - Available LLM models
- `GET /api/boards` - Supported Arduino boards

### Request Examples

#### Generate Sketch Request
```json
{
  "project_description": "Smart home sensor hub",
  "components": [
    {
      "name": "temp_humidity",
      "type": "DHT22",
      "pins": [2],
      "configuration": {"update_interval": 5000}
    },
    {
      "name": "motion_detector",
      "type": "PIR",
      "pins": [3]
    }
  ],
  "board_type": "arduino_uno",
  "features": {
    "serial_debug": true,
    "power_saving": true,
    "error_recovery": false
  },
  "optimization_level": "balanced",
  "llm_config": {
    "mode": "offline",
    "temperature": 0.3
  }
}
```

#### Response Example
```json
{
  "sketch": {
    "main_file": "/* Generated Arduino sketch */\n#include <DHT.h>\n...",
    "header_files": {},
    "source_files": {}
  },
  "metadata": {
    "total_lines": 45,
    "estimated_flash_usage": 2048,
    "estimated_sram_usage": 512,
    "libraries_used": [
      {
        "name": "DHT sensor library",
        "version": "latest",
        "purpose": "Temperature and humidity sensing"
      }
    ],
    "board_compatibility": ["arduino_uno"]
  },
  "documentation": {
    "setup_instructions": "Upload sketch using Arduino IDE",
    "usage_guide": "Connect components as specified",
    "pin_connections": [
      {
        "component": "temp_humidity",
        "pin": 2,
        "type": "digital",
        "description": "DHT22 data pin"
      }
    ]
  }
}
```

## LLM Configuration

### Online Mode (Cloud)

Supports multiple providers:
- **OpenAI**: GPT-4, GPT-3.5-turbo
- **Anthropic**: Claude-3 (with appropriate adapter)
- **Azure OpenAI**: Enterprise models

```bash
# .env configuration for online mode
LLM_MODE=online
OPENAI_API_KEY=sk-your-key-here
MODEL=gpt-4
```

### Offline Mode (Local)

Uses Ollama for local model execution:

```bash
# Install Ollama (https://ollama.ai)
# Pull a code generation model
ollama pull codellama

# .env configuration for offline mode
LLM_MODE=offline
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=codellama
```

### Runtime Mode Switching

```python
from src.arduino_codegen.utils.llm_config import configure_runtime_model

# Switch to offline mode
configure_runtime_model("codellama", "offline")

# Switch to online mode
configure_runtime_model("gpt-4", "online")
```

## Supported Arduino Boards

- **Arduino Uno**: 32KB Flash, 2KB SRAM, 16MHz
- **Arduino Nano**: 32KB Flash, 2KB SRAM, 16MHz
- **Arduino Mega 2560**: 256KB Flash, 8KB SRAM, 16MHz
- **Arduino Leonardo**: 32KB Flash, 2.5KB SRAM, 16MHz
- **ESP32**: 4MB Flash, 520KB SRAM, 240MHz
- **ESP8266**: 4MB Flash, 80KB SRAM, 80MHz

## Component Support

### Sensors
- DHT22/DHT11 (Temperature/Humidity)
- Ultrasonic (HC-SR04)
- PIR Motion sensors
- Analog sensors (potentiometers, LDR, etc.)

### Actuators
- LEDs and RGB LEDs
- Servo motors
- Stepper motors
- Relays and switches

### Communication
- I2C devices (LCD, OLED displays)
- SPI devices
- Serial communication
- WiFi/Bluetooth (ESP boards)

### Storage
- SD cards
- EEPROM
- External memory

## Advanced Features

### Logging and Tracing

All crew operations are automatically logged with full trace capture:

```python
# Logs saved to: logs/arduino_codegen_crew_YYYYMMDD_HHMMSS.log
# Traces saved to: traces/arduino_codegen_crew_YYYYMMDD_HHMMSS_trace.txt
```

### Custom Templates

Add your own Arduino code templates in the `templates/` directory:

```cpp
// templates/custom_pattern.cpp
void customFunction() {
    // Your template code here
}
```

### Error Handling

The system includes comprehensive error handling:
- Automatic fallback to offline mode if online fails
- Fallback code generation if LLM fails
- Detailed error logging and reporting
- Recovery mechanisms for common issues

## Frontend Integration

### React Component Example

```typescript
// Arduino Code Generation Hook
const useArduinoCodeGen = () => {
  const [llmMode, setLlmMode] = useState<'online' | 'offline'>('offline');

  const generateSketch = useMutation({
    mutationFn: async (request: GenerateSketchRequest) => {
      const response = await fetch('/api/generate_sketch', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ ...request, llm_config: { mode: llmMode } })
      });
      return response.json();
    }
  });

  return { generateSketch, llmMode, setLlmMode };
};
```

### Adding to ZettaSource Frontend

Update `zettasource-alpha/src/config/endpoints.config.ts`:

```typescript
arduino_codegen: {
  base: import.meta.env.VITE_ARDUINO_CODEGEN_URL || 'http://localhost:8005',
  endpoints: {
    generate: {
      path: '/api/generate_sketch',
      name: 'Arduino Code Generation',
      description: 'Generate complete Arduino sketches with library integration'
    }
  }
}
```

## Development

### Adding New Components

1. Update component database in `tools/library_manager.py`
2. Add component-specific code patterns
3. Update template generation logic
4. Add tests for new component type

### Adding New Boards

1. Update board specifications in `fastapi_server.py`
2. Add board-specific optimizations
3. Update memory estimation calculations
4. Test with board-specific constraints

### Extending LLM Support

1. Add new provider configuration in `llm_config.py`
2. Update model switching logic
3. Add provider-specific optimizations
4. Test with new provider

## Troubleshooting

### Common Issues

1. **Ollama Connection Failed**
   ```bash
   # Install and start Ollama
   ollama serve
   ollama pull codellama
   ```

2. **OpenAI API Key Invalid**
   ```bash
   # Update .env with valid key
   OPENAI_API_KEY=sk-your-actual-key-here
   ```

3. **Import Errors**
   ```bash
   # Ensure you're in the project directory
   cd arduino-codegen-crew
   # Install dependencies
   pip install -r requirements.txt
   ```

4. **Port Already in Use**
   ```bash
   # Change port in .env
   API_PORT=8006
   ```

### Debug Mode

Enable verbose logging:

```bash
# Set environment variable
export LOG_LEVEL=DEBUG

# Or in .env file
LOG_LEVEL=DEBUG
```

### Viewing Traces

```bash
# View latest trace file
ls -la traces/
cat traces/arduino_codegen_crew_*.txt
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

### Running Tests

```bash
# Test core functionality
python test_crew.py

# Test LLM modes
python test_llm_modes.py

# Test API (requires server running)
python -m src.arduino_codegen.fastapi_server &
python test_api.py
```

## License

This project is part of the ZettaSource ecosystem and follows the same licensing terms.

## Support

For issues and support:
1. Check the troubleshooting section
2. Review trace files in `traces/` directory
3. Check API documentation at `/docs` endpoint
4. Create an issue with detailed error information

---

**Note**: This is a specialized crew implementation focused solely on Arduino code generation. For other microcontroller platforms or general code generation, consider the other crews in the ZettaSource ecosystem.