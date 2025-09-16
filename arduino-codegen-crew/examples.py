#!/usr/bin/env python3
"""
Usage Examples for Arduino Code Generation Crew
Demonstrates various ways to use the crew for Arduino development
"""

import sys
import os
import requests
import json
sys.path.append('src')

from src.arduino_codegen.crews.codegen_crew import ArduinoCodeGenerationCrew
from src.arduino_codegen.utils.llm_config import configure_runtime_model

def example_1_direct_crew_usage():
    """Example 1: Direct crew usage without API"""
    print("=" * 60)
    print("EXAMPLE 1: Direct Crew Usage")
    print("=" * 60)

    # Initialize the crew
    crew = ArduinoCodeGenerationCrew()

    # Configure for offline mode (works without API key)
    configure_runtime_model("codellama", "offline")

    # Define a simple project
    request = {
        "project_description": "Smart garden monitoring system",
        "components": [
            {
                "name": "soil_moisture",
                "type": "analog_sensor",
                "pins": [0],  # A0
                "configuration": {"threshold": 500}
            },
            {
                "name": "water_pump",
                "type": "relay",
                "pins": [7],
                "configuration": {"active_low": False}
            },
            {
                "name": "status_led",
                "type": "LED",
                "pins": [13]
            }
        ],
        "board_type": "arduino_uno",
        "features": {
            "serial_debug": True,
            "power_saving": False,
            "error_recovery": True
        },
        "optimization_level": "balanced"
    }

    print("Generating sketch for smart garden system...")
    print("Note: This will use fallback generation since LLM isn't connected")

    try:
        # This will use fallback generation
        result = crew.generate_sketch(request)

        print("\nGenerated Arduino Sketch:")
        print("-" * 40)
        print(result["sketch"]["main_file"])
        print("-" * 40)

        print(f"\nMetadata:")
        print(f"- Code length: {result['metadata']['total_lines']} lines")
        print(f"- Libraries used: {len(result['metadata']['libraries_used'])}")
        print(f"- Pin connections: {len(result['documentation']['pin_connections'])}")

        print(f"\nTrace file: {result['metadata']['trace_file']}")

    except Exception as e:
        print(f"Error: {str(e)}")

def example_2_api_usage():
    """Example 2: Using the REST API"""
    print("\n" + "=" * 60)
    print("EXAMPLE 2: REST API Usage")
    print("=" * 60)

    api_url = "http://localhost:8005"

    # Check if API is running
    try:
        health_response = requests.get(f"{api_url}/health", timeout=2)
        if health_response.status_code != 200:
            print("API server not running. Start it with:")
            print("python -m src.arduino_codegen.fastapi_server")
            return
    except:
        print("API server not running. Start it with:")
        print("python -m src.arduino_codegen.fastapi_server")
        return

    # Define a robotics project
    robotics_request = {
        "project_description": "Obstacle-avoiding robot with distance sensor",
        "components": [
            {
                "name": "ultrasonic_sensor",
                "type": "ULTRASONIC",
                "pins": [2, 3],  # Trigger, Echo
                "configuration": {"max_distance": 200}
            },
            {
                "name": "left_motor",
                "type": "SERVO",
                "pins": [9],
                "configuration": {"type": "continuous"}
            },
            {
                "name": "right_motor",
                "type": "SERVO",
                "pins": [10],
                "configuration": {"type": "continuous"}
            },
            {
                "name": "buzzer",
                "type": "buzzer",
                "pins": [8]
            }
        ],
        "board_type": "arduino_uno",
        "features": {
            "serial_debug": True,
            "use_interrupts": False,
            "power_saving": False
        },
        "optimization_level": "performance",
        "llm_config": {
            "mode": "offline",
            "temperature": 0.2
        }
    }

    print("Making API request for obstacle-avoiding robot...")

    try:
        response = requests.post(
            f"{api_url}/api/generate_sketch",
            json=robotics_request,
            timeout=30
        )

        if response.status_code == 200:
            result = response.json()
            print("\nAPI Response Success!")
            print(f"Generated code length: {len(result['sketch']['main_file'])} characters")
            print(f"Libraries required: {len(result['metadata']['libraries_used'])}")

            # Show first few lines of generated code
            code_lines = result['sketch']['main_file'].split('\n')
            print("\nFirst 10 lines of generated code:")
            for i, line in enumerate(code_lines[:10]):
                print(f"{i+1:2d}: {line}")

        else:
            print(f"API Error: {response.status_code}")
            print(response.text)

    except Exception as e:
        print(f"API request failed: {str(e)}")

def example_3_validation_and_optimization():
    """Example 3: Code validation and optimization"""
    print("\n" + "=" * 60)
    print("EXAMPLE 3: Code Validation and Optimization")
    print("=" * 60)

    # Sample Arduino code with some issues
    sample_code = '''
#include <Wire.h>
#include <SPI.h>

String message = "Hello World";
int sensorValue = 0;
long timestamp = 0;

void setup() {
    pinMode(13, OUTPUT);
    // Missing Serial.begin()
}

void loop() {
    sensorValue = analogRead(A0);
    Serial.println("Sensor: " + String(sensorValue));
    digitalWrite(13, HIGH);
    delay(1000);  // Blocking delay
    digitalWrite(13, LOW);
    delay(1000);
}
'''

    api_url = "http://localhost:8005"

    # Test validation
    print("1. Testing code validation...")
    try:
        validation_response = requests.post(
            f"{api_url}/api/validate_sketch",
            json={
                "code": sample_code,
                "board_type": "arduino_uno",
                "strict_mode": True
            },
            timeout=10
        )

        if validation_response.status_code == 200:
            result = validation_response.json()
            print("Validation completed:")
            print(result["validation_report"])
        else:
            print("Validation request failed - using offline validation")
            # Use direct tool
            from src.arduino_codegen.tools.simple_tools import validate_arduino_code
            print(validate_arduino_code(sample_code))

    except:
        print("API not available - using offline validation")
        from src.arduino_codegen.tools.simple_tools import validate_arduino_code
        print(validate_arduino_code(sample_code))

    # Test optimization
    print("\n2. Testing code optimization...")
    try:
        optimization_response = requests.post(
            f"{api_url}/api/optimize_sketch",
            json={
                "code": sample_code,
                "board_type": "arduino_uno",
                "optimization_goals": ["memory", "performance"]
            },
            timeout=10
        )

        if optimization_response.status_code == 200:
            result = optimization_response.json()
            print("Optimization completed:")
            print(f"Original size: {result['original_size']} characters")
        else:
            print("Optimization request failed - using offline analysis")
            from src.arduino_codegen.tools.simple_tools import optimize_arduino_code
            print(optimize_arduino_code(sample_code, "arduino_uno"))

    except:
        print("API not available - using offline analysis")
        from src.arduino_codegen.tools.simple_tools import optimize_arduino_code
        print(optimize_arduino_code(sample_code, "arduino_uno"))

def example_4_multiple_boards():
    """Example 4: Generating code for different Arduino boards"""
    print("\n" + "=" * 60)
    print("EXAMPLE 4: Multi-Board Code Generation")
    print("=" * 60)

    # Project that works on multiple boards
    iot_project = {
        "project_description": "IoT temperature logger with WiFi",
        "components": [
            {
                "name": "temp_sensor",
                "type": "DHT22",
                "pins": [2]
            },
            {
                "name": "wifi_module",
                "type": "WIFI",
                "pins": [],
                "configuration": {"ssid": "your_wifi", "password": "your_password"}
            }
        ],
        "features": {
            "serial_debug": True,
            "power_saving": True
        }
    }

    boards_to_test = ["arduino_uno", "esp32", "arduino_mega"]

    for board in boards_to_test:
        print(f"\nGenerating for {board}:")
        print("-" * 30)

        # Use direct crew for demonstration
        crew = ArduinoCodeGenerationCrew()
        configure_runtime_model("codellama", "offline")

        request = {**iot_project, "board_type": board}

        try:
            # This will use fallback generation
            result = crew.generate_sketch(request)
            code = result["sketch"]["main_file"]

            print(f"Generated {len(code)} characters of code")
            print(f"Estimated flash usage: {result['metadata']['estimated_flash_usage']:.0f} bytes")

            # Check for board-specific features
            if "esp32" in board.lower() and "WiFi" in code:
                print("✓ ESP32 WiFi support detected")
            elif "mega" in board.lower():
                print("✓ Arduino Mega support detected")
            else:
                print("✓ Standard Arduino support")

        except Exception as e:
            print(f"Error generating for {board}: {str(e)}")

def example_5_library_management():
    """Example 5: Library management and component support"""
    print("\n" + "=" * 60)
    print("EXAMPLE 5: Library Management")
    print("=" * 60)

    from src.arduino_codegen.tools.simple_tools import select_arduino_libraries

    # Test different component types
    component_sets = [
        {
            "name": "Sensor Package",
            "components": [
                {"type": "DHT22"},
                {"type": "ULTRASONIC"},
                {"type": "LCD_I2C"}
            ]
        },
        {
            "name": "Motor Control",
            "components": [
                {"type": "SERVO"},
                {"type": "STEPPER"},
                {"type": "ENCODER"}
            ]
        },
        {
            "name": "Communication",
            "components": [
                {"type": "WIFI"},
                {"type": "BLUETOOTH"},
                {"type": "SD_CARD"}
            ]
        }
    ]

    for component_set in component_sets:
        print(f"\n{component_set['name']}:")
        print("-" * 30)

        library_info = select_arduino_libraries(component_set['components'])
        print(library_info)

def main():
    """Run all examples"""
    print("ARDUINO CODE GENERATION CREW - USAGE EXAMPLES")
    print("This script demonstrates various ways to use the crew")
    print()

    try:
        # Run examples
        example_1_direct_crew_usage()
        example_2_api_usage()
        example_3_validation_and_optimization()
        example_4_multiple_boards()
        example_5_library_management()

        print("\n" + "=" * 60)
        print("ALL EXAMPLES COMPLETED")
        print("=" * 60)
        print("\nNext Steps:")
        print("1. Check the generated trace files in traces/ directory")
        print("2. Try the API documentation at http://localhost:8005/docs")
        print("3. Experiment with different component combinations")
        print("4. Test with your own Arduino projects")

    except KeyboardInterrupt:
        print("\nExamples interrupted by user")
    except Exception as e:
        print(f"\nExample execution failed: {str(e)}")

if __name__ == "__main__":
    main()