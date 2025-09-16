#!/usr/bin/env python3
"""
API Test Suite for Arduino Code Generation Crew
Tests all endpoints and functionality
"""

import requests
import json
import time
from typing import Dict, Any

# Test configuration
BASE_URL = "http://localhost:8005"
TEST_TIMEOUT = 30

class ArduinoAPITester:
    """Test suite for Arduino Code Generation API"""

    def __init__(self, base_url: str = BASE_URL):
        self.base_url = base_url
        self.session = requests.Session()

    def test_health_check(self) -> bool:
        """Test the health endpoint"""
        try:
            response = self.session.get(f"{self.base_url}/health", timeout=5)
            if response.status_code == 200:
                data = response.json()
                print(f"   * Health check passed - Status: {data['status']}")
                print(f"   * LLM Mode: {data['llm_mode']}")
                print(f"   * Model: {data['llm_model']}")
                return True
            else:
                print(f"   * Health check failed - Status: {response.status_code}")
                return False
        except Exception as e:
            print(f"   * Health check failed - Error: {str(e)}")
            return False

    def test_root_endpoint(self) -> bool:
        """Test the root endpoint"""
        try:
            response = self.session.get(f"{self.base_url}/", timeout=5)
            if response.status_code == 200:
                data = response.json()
                print(f"   * Root endpoint passed - Service: {data['service']}")
                print(f"   * Version: {data['version']}")
                return True
            else:
                print(f"   * Root endpoint failed - Status: {response.status_code}")
                return False
        except Exception as e:
            print(f"   * Root endpoint failed - Error: {str(e)}")
            return False

    def test_boards_endpoint(self) -> bool:
        """Test the boards endpoint"""
        try:
            response = self.session.get(f"{self.base_url}/api/boards", timeout=5)
            if response.status_code == 200:
                data = response.json()
                boards = data.get('supported_boards', [])
                print(f"   * Boards endpoint passed - {len(boards)} boards available")
                return True
            else:
                print(f"   * Boards endpoint failed - Status: {response.status_code}")
                return False
        except Exception as e:
            print(f"   * Boards endpoint failed - Error: {str(e)}")
            return False

    def test_models_endpoint(self) -> bool:
        """Test the models endpoint"""
        try:
            response = self.session.get(f"{self.base_url}/api/models", timeout=5)
            if response.status_code == 200:
                data = response.json()
                print(f"   * Models endpoint passed - Current mode: {data['current_mode']}")
                return True
            else:
                print(f"   * Models endpoint failed - Status: {response.status_code}")
                return False
        except Exception as e:
            print(f"   * Models endpoint failed - Error: {str(e)}")
            return False

    def test_validate_sketch(self) -> bool:
        """Test sketch validation endpoint"""
        try:
            test_code = '''
void setup() {
    Serial.begin(9600);
    pinMode(13, OUTPUT);
}

void loop() {
    digitalWrite(13, HIGH);
    delay(1000);
    digitalWrite(13, LOW);
    delay(1000);
}
'''
            payload = {
                "code": test_code,
                "board_type": "arduino_uno",
                "strict_mode": False,
                "check_libraries": True
            }

            response = self.session.post(
                f"{self.base_url}/api/validate_sketch",
                json=payload,
                timeout=TEST_TIMEOUT
            )

            if response.status_code == 200:
                data = response.json()
                print(f"   * Validation passed - Status: {data['validation_status']}")
                print(f"   * Code length: {data['code_length']} characters")
                return True
            else:
                print(f"   * Validation failed - Status: {response.status_code}")
                if response.text:
                    print(f"   * Error: {response.text[:200]}...")
                return False
        except Exception as e:
            print(f"   * Validation failed - Error: {str(e)}")
            return False

    def test_sketch_generation(self) -> Dict[str, Any]:
        """Test sketch generation endpoint (main functionality)"""
        try:
            payload = {
                "project_description": "LED blink controller with button input",
                "components": [
                    {
                        "name": "status_led",
                        "type": "LED",
                        "pins": [13],
                        "configuration": {}
                    },
                    {
                        "name": "control_button",
                        "type": "button",
                        "pins": [2],
                        "configuration": {}
                    }
                ],
                "board_type": "arduino_uno",
                "features": {
                    "serial_debug": True,
                    "power_saving": False,
                    "error_recovery": False
                },
                "optimization_level": "balanced",
                "llm_config": {
                    "mode": "offline",
                    "temperature": 0.3
                }
            }

            print(f"   * Sending generation request...")
            response = self.session.post(
                f"{self.base_url}/api/generate_sketch",
                json=payload,
                timeout=TEST_TIMEOUT
            )

            if response.status_code == 200:
                data = response.json()
                sketch_code = data.get('sketch', {}).get('main_file', '')
                metadata = data.get('metadata', {})

                print(f"   * Generation successful!")
                print(f"   * Code length: {len(sketch_code)} characters")
                print(f"   * Libraries: {len(metadata.get('libraries_used', []))}")
                print(f"   * Pin connections: {len(data.get('documentation', {}).get('pin_connections', []))}")

                # Return the result for further analysis
                return {
                    "success": True,
                    "code_length": len(sketch_code),
                    "has_setup": "void setup()" in sketch_code,
                    "has_loop": "void loop()" in sketch_code,
                    "has_serial": "Serial.begin" in sketch_code,
                    "libraries_count": len(metadata.get('libraries_used', [])),
                    "response": data
                }
            else:
                print(f"   * Generation failed - Status: {response.status_code}")
                if response.text:
                    error_text = response.text[:300] if len(response.text) > 300 else response.text
                    print(f"   * Error: {error_text}")
                return {"success": False, "error": response.text}

        except Exception as e:
            print(f"   * Generation failed - Error: {str(e)}")
            return {"success": False, "error": str(e)}

    def run_all_tests(self) -> Dict[str, bool]:
        """Run all tests and return results"""
        print("=" * 60)
        print("ARDUINO CODE GENERATION API - TEST SUITE")
        print("=" * 60)

        results = {}

        print("\n1. Testing Health Check...")
        results['health'] = self.test_health_check()

        print("\n2. Testing Root Endpoint...")
        results['root'] = self.test_root_endpoint()

        print("\n3. Testing Boards Endpoint...")
        results['boards'] = self.test_boards_endpoint()

        print("\n4. Testing Models Endpoint...")
        results['models'] = self.test_models_endpoint()

        print("\n5. Testing Sketch Validation...")
        results['validation'] = self.test_validate_sketch()

        print("\n6. Testing Sketch Generation...")
        generation_result = self.test_sketch_generation()
        results['generation'] = generation_result.get('success', False)

        # Summary
        print("\n" + "=" * 60)
        print("TEST RESULTS SUMMARY")
        print("=" * 60)

        passed = sum(1 for result in results.values() if result)
        total = len(results)

        for test_name, result in results.items():
            status = "PASS" if result else "FAIL"
            print(f"{test_name.upper():<15}: {status}")

        print(f"\nOVERALL: {passed}/{total} tests passed")

        if passed == total:
            print("All tests PASSED! API is fully functional.")
        else:
            print("Some tests FAILED. Check logs for details.")

        print("=" * 60)
        return results

def main():
    """Main test function"""
    print("Starting API test suite...")
    print("Make sure the API server is running on port 8005")
    print("You can start it with: python -m src.arduino_codegen.fastapi_server")
    print()

    # Wait a moment for server to be ready
    time.sleep(1)

    tester = ArduinoAPITester()
    results = tester.run_all_tests()

    # Return exit code based on results
    if all(results.values()):
        return 0  # Success
    else:
        return 1  # Failure

if __name__ == "__main__":
    import sys
    sys.exit(main())