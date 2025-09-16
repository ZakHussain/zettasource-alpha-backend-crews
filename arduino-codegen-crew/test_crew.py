#!/usr/bin/env python3
"""
Direct Crew Test Suite for Arduino Code Generation Crew
Tests the crew functionality without the API layer
"""

import sys
import os
sys.path.append('src')

from src.arduino_codegen.crews.codegen_crew import ArduinoCodeGenerationCrew
from src.arduino_codegen.tools.simple_tools import (
    generate_arduino_sketch,
    validate_arduino_code,
    select_arduino_libraries,
    optimize_arduino_code
)

class CrewTester:
    """Test suite for Arduino Code Generation Crew (direct)"""

    def __init__(self):
        self.crew = None

    def test_crew_initialization(self) -> bool:
        """Test crew initialization"""
        try:
            print("   * Initializing Arduino Code Generation Crew...")
            self.crew = ArduinoCodeGenerationCrew()
            print("   * Crew initialized successfully")
            print(f"   * LLM mode: {self.crew.llm_config.mode}")
            return True
        except Exception as e:
            print(f"   * Crew initialization failed: {str(e)}")
            return False

    def test_agent_creation(self) -> bool:
        """Test agent creation"""
        try:
            if not self.crew:
                return False

            print("   * Creating agents...")
            architect = self.crew.create_code_architect()
            specialist = self.crew.create_library_specialist()
            optimizer = self.crew.create_optimization_expert()

            print(f"   * Code Architect: {architect.role}")
            print(f"   * Library Specialist: {specialist.role}")
            print(f"   * Optimization Expert: {optimizer.role}")
            return True
        except Exception as e:
            print(f"   * Agent creation failed: {str(e)}")
            return False

    def test_simple_tools(self) -> bool:
        """Test the simple tools directly"""
        try:
            print("   * Testing sketch generation tool...")
            test_components = [
                {"name": "led", "type": "LED", "pins": [13]},
                {"name": "button", "type": "button", "pins": [2]}
            ]

            sketch = generate_arduino_sketch("Test Project", test_components)
            if len(sketch) < 100:
                print("   * Generated sketch too short")
                return False

            print(f"   * Generated sketch: {len(sketch)} characters")

            print("   * Testing validation tool...")
            validation = validate_arduino_code(sketch)
            print(f"   * Validation result: {validation[:50]}...")

            print("   * Testing library selection...")
            libraries = select_arduino_libraries(test_components)
            print(f"   * Library result: {libraries[:50]}...")

            print("   * Testing optimization...")
            optimization = optimize_arduino_code(sketch)
            print(f"   * Optimization result: {optimization[:50]}...")

            return True
        except Exception as e:
            print(f"   * Simple tools test failed: {str(e)}")
            return False

    def test_fallback_generation(self) -> bool:
        """Test fallback code generation without LLM"""
        try:
            if not self.crew:
                return False

            print("   * Testing fallback sketch generation...")

            # Simulate a request
            test_request = {
                "project_description": "Simple LED controller",
                "components": [
                    {"name": "status_led", "type": "LED", "pins": [13]}
                ],
                "board_type": "arduino_uno",
                "features": {"serial_debug": True},
                "optimization_level": "balanced"
            }

            # Test the response formatting directly
            result = self.crew._format_response("Test crew output", test_request)

            if not result.get('sketch', {}).get('main_file'):
                print("   * No main file generated")
                return False

            main_file = result['sketch']['main_file']
            print(f"   * Generated fallback sketch: {len(main_file)} characters")

            # Check for basic Arduino structure
            has_setup = "void setup()" in main_file
            has_loop = "void loop()" in main_file
            has_serial = "Serial.begin" in main_file

            print(f"   * Has setup(): {has_setup}")
            print(f"   * Has loop(): {has_loop}")
            print(f"   * Has Serial: {has_serial}")

            return has_setup and has_loop

        except Exception as e:
            print(f"   * Fallback generation test failed: {str(e)}")
            return False

    def test_pin_extraction(self) -> bool:
        """Test pin connection extraction"""
        try:
            if not self.crew:
                return False

            test_code = '''
#define LED_PIN 13
#define BUTTON_PIN 2

void setup() {
    pinMode(13, OUTPUT);
    pinMode(2, INPUT);
}
'''

            pins = self.crew._extract_pin_connections(test_code)
            print(f"   * Extracted {len(pins)} pin connections")

            for pin in pins:
                print(f"   * Pin {pin['pin']}: {pin['component']} ({pin['type']})")

            return len(pins) > 0

        except Exception as e:
            print(f"   * Pin extraction test failed: {str(e)}")
            return False

    def run_all_tests(self) -> dict:
        """Run all crew tests"""
        print("=" * 60)
        print("ARDUINO CODE GENERATION CREW - DIRECT TESTS")
        print("=" * 60)

        results = {}

        print("\n1. Testing Crew Initialization...")
        results['initialization'] = self.test_crew_initialization()

        print("\n2. Testing Agent Creation...")
        results['agents'] = self.test_agent_creation()

        print("\n3. Testing Simple Tools...")
        results['tools'] = self.test_simple_tools()

        print("\n4. Testing Fallback Generation...")
        results['fallback'] = self.test_fallback_generation()

        print("\n5. Testing Pin Extraction...")
        results['pin_extraction'] = self.test_pin_extraction()

        # Summary
        print("\n" + "=" * 60)
        print("DIRECT TEST RESULTS SUMMARY")
        print("=" * 60)

        passed = sum(1 for result in results.values() if result)
        total = len(results)

        for test_name, result in results.items():
            status = "PASS" if result else "FAIL"
            print(f"{test_name.upper():<20}: {status}")

        print(f"\nOVERALL: {passed}/{total} tests passed")

        if passed == total:
            print("All direct tests PASSED! Crew core functionality works.")
        else:
            print("Some tests FAILED. Check implementation.")

        print("=" * 60)
        return results

def main():
    """Main test function"""
    tester = CrewTester()
    results = tester.run_all_tests()

    # Return exit code based on results
    if all(results.values()):
        return 0  # Success
    else:
        return 1  # Failure

if __name__ == "__main__":
    import sys
    sys.exit(main())