#!/usr/bin/env python3
"""
Library management tools for Arduino Code Generation Crew
Provides tools for selecting, managing, and configuring Arduino libraries
"""

from crewai_tools import tool
from typing import Dict, List, Any
import json


# Arduino Library Database - Component to Library Mapping
LIBRARY_DATABASE = {
    "LED": {
        "libraries": [],  # LEDs don't need libraries
        "includes": [],
        "init_code": "",
        "notes": "Basic digital output, no library required"
    },
    "DHT22": {
        "libraries": ["DHT sensor library"],
        "includes": ["#include <DHT.h>"],
        "init_code": "DHT dht(DHT_PIN, DHT22);",
        "functions": ["dht.begin()", "dht.readTemperature()", "dht.readHumidity()"],
        "notes": "Temperature and humidity sensor"
    },
    "DHT11": {
        "libraries": ["DHT sensor library"],
        "includes": ["#include <DHT.h>"],
        "init_code": "DHT dht(DHT_PIN, DHT11);",
        "functions": ["dht.begin()", "dht.readTemperature()", "dht.readHumidity()"],
        "notes": "Temperature and humidity sensor"
    },
    "LCD_I2C": {
        "libraries": ["LiquidCrystal_I2C"],
        "includes": ["#include <Wire.h>", "#include <LiquidCrystal_I2C.h>"],
        "init_code": "LiquidCrystal_I2C lcd(0x27, 16, 2);",
        "functions": ["lcd.init()", "lcd.backlight()", "lcd.print()"],
        "notes": "I2C LCD display"
    },
    "SERVO": {
        "libraries": ["Servo"],
        "includes": ["#include <Servo.h>"],
        "init_code": "Servo myServo;",
        "functions": ["myServo.attach()", "myServo.write()"],
        "notes": "Servo motor control"
    },
    "ULTRASONIC": {
        "libraries": ["NewPing"],
        "includes": ["#include <NewPing.h>"],
        "init_code": "NewPing sonar(TRIG_PIN, ECHO_PIN, MAX_DISTANCE);",
        "functions": ["sonar.ping_cm()"],
        "notes": "Ultrasonic distance sensor"
    },
    "STEPPER": {
        "libraries": ["Stepper"],
        "includes": ["#include <Stepper.h>"],
        "init_code": "Stepper myStepper(stepsPerRevolution, 8, 9, 10, 11);",
        "functions": ["myStepper.setSpeed()", "myStepper.step()"],
        "notes": "Stepper motor control"
    },
    "WIFI": {
        "libraries": ["WiFi"],
        "includes": ["#include <WiFi.h>"],
        "init_code": "",
        "functions": ["WiFi.begin()", "WiFi.status()"],
        "notes": "WiFi connectivity (ESP32/ESP8266)"
    },
    "BLUETOOTH": {
        "libraries": ["BluetoothSerial"],
        "includes": ["#include <BluetoothSerial.h>"],
        "init_code": "BluetoothSerial SerialBT;",
        "functions": ["SerialBT.begin()", "SerialBT.print()"],
        "notes": "Bluetooth communication (ESP32)"
    },
    "SD_CARD": {
        "libraries": ["SD"],
        "includes": ["#include <SPI.h>", "#include <SD.h>"],
        "init_code": "",
        "functions": ["SD.begin()", "SD.open()"],
        "notes": "SD card data storage"
    },
    "EEPROM": {
        "libraries": ["EEPROM"],
        "includes": ["#include <EEPROM.h>"],
        "init_code": "",
        "functions": ["EEPROM.read()", "EEPROM.write()"],
        "notes": "Non-volatile memory storage"
    }
}


@tool("library_selector")
def library_selector(components: str) -> str:
    """
    Select appropriate Arduino libraries based on project components.

    Args:
        components: JSON string of components list with their types and configurations

    Returns:
        Library selection report with includes and initialization code
    """
    try:
        if isinstance(components, str):
            components_list = json.loads(components)
        else:
            components_list = components
    except:
        return "Error: Invalid components format. Expected JSON string."

    selected_libraries = set()
    includes = set()
    init_codes = []
    functions_available = {}
    notes = []

    for component in components_list:
        component_type = component.get('type', '').upper()
        component_name = component.get('name', 'unknown')

        if component_type in LIBRARY_DATABASE:
            lib_info = LIBRARY_DATABASE[component_type]

            # Add libraries
            for lib in lib_info.get('libraries', []):
                selected_libraries.add(lib)

            # Add includes
            for include in lib_info.get('includes', []):
                includes.add(include)

            # Add initialization code
            if lib_info.get('init_code'):
                # Replace generic pins with actual component pins
                init_code = lib_info['init_code']
                if 'pins' in component:
                    pins = component['pins']
                    if len(pins) > 0:
                        init_code = init_code.replace('DHT_PIN', str(pins[0]))
                        init_code = init_code.replace('TRIG_PIN', str(pins[0]) if len(pins) > 0 else '2')
                        init_code = init_code.replace('ECHO_PIN', str(pins[1]) if len(pins) > 1 else '3')

                init_codes.append(f"// {component_name} ({component_type})")
                init_codes.append(init_code)

            # Add available functions
            if lib_info.get('functions'):
                functions_available[component_name] = lib_info['functions']

            # Add notes
            if lib_info.get('notes'):
                notes.append(f"{component_name}: {lib_info['notes']}")

    # Generate report
    report = "Arduino Library Selection Report\n"
    report += "=" * 40 + "\n\n"

    if selected_libraries:
        report += "Required Libraries:\n"
        for lib in sorted(selected_libraries):
            report += f"- {lib}\n"
        report += "\nInstallation Command:\n"
        report += "// Install via Arduino IDE Library Manager or PlatformIO\n\n"
    else:
        report += "No external libraries required for this project.\n\n"

    if includes:
        report += "Include Statements:\n"
        for include in sorted(includes):
            report += f"{include}\n"
        report += "\n"

    if init_codes:
        report += "Initialization Code:\n"
        for init_code in init_codes:
            report += f"{init_code}\n"
        report += "\n"

    if functions_available:
        report += "Available Functions by Component:\n"
        for comp_name, functions in functions_available.items():
            report += f"{comp_name}:\n"
            for func in functions:
                report += f"  - {func}\n"
        report += "\n"

    if notes:
        report += "Component Notes:\n"
        for note in notes:
            report += f"- {note}\n"

    return report


@tool("dependency_resolver")
def dependency_resolver(libraries: str) -> str:
    """
    Resolve library dependencies and check for conflicts.

    Args:
        libraries: JSON string of library list or comma-separated library names

    Returns:
        Dependency resolution report
    """
    try:
        if isinstance(libraries, str):
            if libraries.startswith('['):
                lib_list = json.loads(libraries)
            else:
                lib_list = [lib.strip() for lib in libraries.split(',')]
        else:
            lib_list = libraries
    except:
        return "Error: Invalid libraries format."

    # Known library dependencies and conflicts
    dependencies = {
        "LiquidCrystal_I2C": ["Wire"],
        "DHT sensor library": [],
        "Servo": [],
        "NewPing": [],
        "WiFi": [],
        "BluetoothSerial": [],
        "SD": ["SPI"],
        "EEPROM": []
    }

    conflicts = {
        "SoftwareSerial": ["Multiple instances can cause timing issues"],
        "Servo": ["Uses Timer1, may conflict with PWM on pins 9 and 10"],
        "tone()": ["Conflicts with Servo library"],
    }

    resolved_libs = set(lib_list)
    warnings = []

    # Add dependencies
    for lib in lib_list:
        if lib in dependencies:
            for dep in dependencies[lib]:
                resolved_libs.add(dep)

    # Check for conflicts
    for lib in lib_list:
        if lib in conflicts:
            for conflict in conflicts[lib]:
                warnings.append(f"{lib}: {conflict}")

    # Generate report
    report = "Library Dependency Resolution\n"
    report += "=" * 35 + "\n\n"

    report += "Requested Libraries:\n"
    for lib in lib_list:
        report += f"- {lib}\n"
    report += "\n"

    if len(resolved_libs) > len(lib_list):
        additional = resolved_libs - set(lib_list)
        report += "Additional Dependencies Required:\n"
        for lib in sorted(additional):
            report += f"- {lib}\n"
        report += "\n"

    report += "Final Library List:\n"
    for lib in sorted(resolved_libs):
        report += f"- {lib}\n"
    report += "\n"

    if warnings:
        report += "⚠️  Potential Conflicts/Warnings:\n"
        for warning in warnings:
            report += f"- {warning}\n"
        report += "\n"

    report += "Memory Impact Estimate:\n"
    total_libs = len(resolved_libs)
    estimated_flash = total_libs * 2000  # Rough estimate
    estimated_sram = total_libs * 100   # Rough estimate
    report += f"- Estimated Flash usage: ~{estimated_flash} bytes\n"
    report += f"- Estimated SRAM usage: ~{estimated_sram} bytes\n"

    return report


@tool("version_checker")
def version_checker(library_name: str) -> str:
    """
    Check library version compatibility and provide version recommendations.

    Args:
        library_name: Name of the Arduino library to check

    Returns:
        Version information and compatibility notes
    """
    # Known library version information (would be expanded with real data)
    version_info = {
        "DHT sensor library": {
            "current_version": "1.4.4",
            "recommended": "1.4.4",
            "compatibility": "Arduino IDE 1.6.0+",
            "notes": "Stable release with bug fixes"
        },
        "LiquidCrystal_I2C": {
            "current_version": "1.1.2",
            "recommended": "1.1.2",
            "compatibility": "Arduino IDE 1.0+",
            "notes": "Works with most I2C LCD displays"
        },
        "Servo": {
            "current_version": "1.1.8",
            "recommended": "1.1.8",
            "compatibility": "Built-in library",
            "notes": "Standard Arduino library"
        },
        "NewPing": {
            "current_version": "1.9.4",
            "recommended": "1.9.4",
            "compatibility": "Arduino IDE 1.0+",
            "notes": "Reliable ultrasonic sensor library"
        },
        "WiFi": {
            "current_version": "1.2.7",
            "recommended": "1.2.7",
            "compatibility": "ESP32/ESP8266 cores",
            "notes": "Core library for ESP boards"
        }
    }

    if library_name in version_info:
        info = version_info[library_name]
        report = f"Version Information for {library_name}\n"
        report += "=" * (25 + len(library_name)) + "\n\n"
        report += f"Current Version: {info['current_version']}\n"
        report += f"Recommended: {info['recommended']}\n"
        report += f"Compatibility: {info['compatibility']}\n"
        report += f"Notes: {info['notes']}\n\n"

        # Add installation instructions
        report += "Installation Instructions:\n"
        if "Built-in" in info['compatibility']:
            report += "- No installation required (built-in library)\n"
        else:
            report += f"- Arduino IDE: Tools > Manage Libraries > Search '{library_name}'\n"
            report += f"- PlatformIO: lib_deps = {library_name}@^{info['current_version']}\n"

        return report
    else:
        return f"Version information not available for '{library_name}'\n" + \
               "Please check Arduino Library Manager or library repository for latest version."


@tool("library_configurator")
def library_configurator(component_type: str, pins: str, board_type: str = "arduino_uno") -> str:
    """
    Generate library-specific configuration code for components.

    Args:
        component_type: Type of component (e.g., 'DHT22', 'LCD_I2C')
        pins: JSON string or comma-separated list of pin numbers
        board_type: Arduino board type

    Returns:
        Complete configuration code for the component
    """
    try:
        if isinstance(pins, str):
            if pins.startswith('['):
                pin_list = json.loads(pins)
            else:
                pin_list = [int(p.strip()) for p in pins.split(',')]
        else:
            pin_list = pins
    except:
        return "Error: Invalid pins format."

    component_type = component_type.upper()

    configurations = {
        "DHT22": {
            "includes": ["#include <DHT.h>"],
            "defines": [f"#define DHT_PIN {pin_list[0] if pin_list else 2}"],
            "globals": ["DHT dht(DHT_PIN, DHT22);"],
            "setup": ["dht.begin();"],
            "usage": [
                "float temperature = dht.readTemperature();",
                "float humidity = dht.readHumidity();"
            ]
        },
        "LCD_I2C": {
            "includes": ["#include <Wire.h>", "#include <LiquidCrystal_I2C.h>"],
            "defines": [],
            "globals": ["LiquidCrystal_I2C lcd(0x27, 16, 2);"],
            "setup": ["lcd.init();", "lcd.backlight();"],
            "usage": [
                "lcd.setCursor(0, 0);",
                "lcd.print(\"Hello World!\");"
            ]
        },
        "SERVO": {
            "includes": ["#include <Servo.h>"],
            "defines": [f"#define SERVO_PIN {pin_list[0] if pin_list else 9}"],
            "globals": ["Servo myServo;"],
            "setup": ["myServo.attach(SERVO_PIN);"],
            "usage": [
                "myServo.write(90);  // Move to 90 degrees",
                "delay(1000);"
            ]
        }
    }

    if component_type not in configurations:
        available = ", ".join(configurations.keys())
        return f"Configuration not available for '{component_type}'. Available: {available}"

    config = configurations[component_type]

    code = f"// Configuration for {component_type}\n"
    code += f"// Board: {board_type}\n"
    code += f"// Pins: {pin_list}\n\n"

    if config.get("includes"):
        code += "// Include statements\n"
        for include in config["includes"]:
            code += f"{include}\n"
        code += "\n"

    if config.get("defines"):
        code += "// Pin definitions\n"
        for define in config["defines"]:
            code += f"{define}\n"
        code += "\n"

    if config.get("globals"):
        code += "// Global objects\n"
        for global_obj in config["globals"]:
            code += f"{global_obj}\n"
        code += "\n"

    if config.get("setup"):
        code += "// Add to setup() function\n"
        for setup_line in config["setup"]:
            code += f"  {setup_line}\n"
        code += "\n"

    if config.get("usage"):
        code += "// Usage examples\n"
        for usage_line in config["usage"]:
            code += f"  {usage_line}\n"

    return code


if __name__ == "__main__":
    # Test the library management tools
    print("Testing Library Management Tools")
    print("=" * 50)

    # Test library selector
    test_components = [
        {"name": "temp_sensor", "type": "DHT22", "pins": [2]},
        {"name": "display", "type": "LCD_I2C", "pins": []},
        {"name": "servo_motor", "type": "SERVO", "pins": [9]}
    ]

    selection = library_selector(json.dumps(test_components))
    print("Library Selection:")
    print(selection)
    print("=" * 50)

    # Test dependency resolver
    dependencies = dependency_resolver("DHT sensor library, LiquidCrystal_I2C, Servo")
    print("Dependency Resolution:")
    print(dependencies)
    print("=" * 50)

    # Test version checker
    version_info = version_checker("DHT sensor library")
    print("Version Information:")
    print(version_info)
    print("=" * 50)

    # Test library configurator
    config = library_configurator("DHT22", "[2]", "arduino_uno")
    print("Library Configuration:")
    print(config)
    print("=" * 50)