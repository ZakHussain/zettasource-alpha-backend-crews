#!/usr/bin/env python3
"""
LLM Mode Testing for Arduino Code Generation Crew
Tests both online and offline LLM configurations
"""

import sys
import os
sys.path.append('src')

from src.arduino_codegen.utils.llm_config import LLMConfig, configure_runtime_model, get_llm_status

class LLMModeTester:
    """Test suite for LLM mode switching"""

    def test_configuration_loading(self) -> bool:
        """Test loading configuration from .env"""
        try:
            print("   * Loading LLM configuration...")
            config = LLMConfig()
            print(f"   * Current mode: {config.mode}")
            print(f"   * OpenAI model: {config.openai_model}")
            print(f"   * Ollama model: {config.ollama_model}")
            print(f"   * Ollama URL: {config.ollama_base_url}")
            return True
        except Exception as e:
            print(f"   * Configuration loading failed: {str(e)}")
            return False

    def test_ollama_availability(self) -> bool:
        """Test Ollama server availability"""
        try:
            config = LLMConfig()
            available = config.is_ollama_available()
            print(f"   * Ollama available: {available}")

            if available:
                models = config.list_ollama_models()
                print(f"   * Available models: {len(models)}")
                for model in models[:3]:  # Show first 3
                    print(f"     - {model}")
            else:
                print("   * Ollama not running - this is expected if not installed")

            return True  # Not having Ollama is OK for testing
        except Exception as e:
            print(f"   * Ollama availability test failed: {str(e)}")
            return False

    def test_offline_mode_configuration(self) -> bool:
        """Test offline mode configuration"""
        try:
            print("   * Testing offline mode configuration...")

            # Configure for offline mode
            original_status = get_llm_status()
            configure_runtime_model("codellama", "offline")

            # Check status
            status = get_llm_status()
            print(f"   * Mode: {status['mode']}")
            print(f"   * Model: {status['model']}")
            print(f"   * Endpoint: {status['endpoint']}")

            offline_configured = (
                status['mode'] == 'offline' and
                'ollama' in status['model'].lower()
            )

            print(f"   * Offline mode properly configured: {offline_configured}")
            return offline_configured

        except Exception as e:
            print(f"   * Offline mode test failed: {str(e)}")
            return False

    def test_online_mode_configuration(self) -> bool:
        """Test online mode configuration"""
        try:
            print("   * Testing online mode configuration...")

            # Configure for online mode
            configure_runtime_model("gpt-4", "online")

            # Check status
            status = get_llm_status()
            print(f"   * Mode: {status['mode']}")
            print(f"   * Model: {status['model']}")
            print(f"   * Endpoint: {status['endpoint']}")

            online_configured = (
                status['mode'] == 'online' and
                status['model'] == 'gpt-4'
            )

            print(f"   * Online mode properly configured: {online_configured}")

            # Note about API key
            api_key = os.getenv("OPENAI_API_KEY")
            has_valid_key = api_key and api_key != "your-openai-api-key-here"
            print(f"   * Valid API key configured: {has_valid_key}")

            return online_configured

        except Exception as e:
            print(f"   * Online mode test failed: {str(e)}")
            return False

    def test_mode_switching(self) -> bool:
        """Test switching between modes"""
        try:
            print("   * Testing mode switching...")

            # Start with offline
            configure_runtime_model("codellama", "offline")
            offline_status = get_llm_status()

            # Switch to online
            configure_runtime_model("gpt-3.5-turbo", "online")
            online_status = get_llm_status()

            # Switch back to offline
            configure_runtime_model("codellama", "offline")
            final_status = get_llm_status()

            switching_works = (
                offline_status['mode'] == 'offline' and
                online_status['mode'] == 'online' and
                final_status['mode'] == 'offline'
            )

            print(f"   * Mode switching works: {switching_works}")
            print(f"   * Final mode: {final_status['mode']}")

            return switching_works

        except Exception as e:
            print(f"   * Mode switching test failed: {str(e)}")
            return False

    def test_crew_with_different_modes(self) -> bool:
        """Test crew initialization with different modes"""
        try:
            print("   * Testing crew initialization with different modes...")

            # Import here to avoid circular imports
            from src.arduino_codegen.crews.codegen_crew import ArduinoCodeGenerationCrew

            # Test offline mode
            configure_runtime_model("codellama", "offline")
            crew_offline = ArduinoCodeGenerationCrew()
            offline_mode = crew_offline.llm_config.mode

            # Test online mode (will fall back to offline if no API key)
            configure_runtime_model("gpt-3.5-turbo", "online")
            crew_online = ArduinoCodeGenerationCrew()
            online_mode = crew_online.llm_config.mode

            print(f"   * Crew offline mode: {offline_mode}")
            print(f"   * Crew online mode: {online_mode}")

            # Both crews should initialize successfully
            return True

        except Exception as e:
            print(f"   * Crew mode test failed: {str(e)}")
            return False

    def test_environment_override(self) -> bool:
        """Test environment variable override"""
        try:
            print("   * Testing environment variable override...")

            # Save original values
            original_mode = os.getenv("LLM_MODE")
            original_model = os.getenv("MODEL")

            # Test override
            os.environ["LLM_MODE"] = "offline"
            os.environ["MODEL"] = "test-model"

            # Create new config to pick up changes
            config = LLMConfig()
            print(f"   * Overridden mode: {config.mode}")
            print(f"   * Overridden model: {config.openai_model}")

            # Restore original values
            if original_mode:
                os.environ["LLM_MODE"] = original_mode
            if original_model:
                os.environ["MODEL"] = original_model

            return config.mode == "offline"

        except Exception as e:
            print(f"   * Environment override test failed: {str(e)}")
            return False

    def run_all_tests(self) -> dict:
        """Run all LLM mode tests"""
        print("=" * 60)
        print("ARDUINO CODE GENERATION - LLM MODE TESTS")
        print("=" * 60)

        results = {}

        print("\n1. Testing Configuration Loading...")
        results['configuration'] = self.test_configuration_loading()

        print("\n2. Testing Ollama Availability...")
        results['ollama_check'] = self.test_ollama_availability()

        print("\n3. Testing Offline Mode Configuration...")
        results['offline_config'] = self.test_offline_mode_configuration()

        print("\n4. Testing Online Mode Configuration...")
        results['online_config'] = self.test_online_mode_configuration()

        print("\n5. Testing Mode Switching...")
        results['mode_switching'] = self.test_mode_switching()

        print("\n6. Testing Crew with Different Modes...")
        results['crew_modes'] = self.test_crew_with_different_modes()

        print("\n7. Testing Environment Override...")
        results['env_override'] = self.test_environment_override()

        # Summary
        print("\n" + "=" * 60)
        print("LLM MODE TEST RESULTS SUMMARY")
        print("=" * 60)

        passed = sum(1 for result in results.values() if result)
        total = len(results)

        for test_name, result in results.items():
            status = "PASS" if result else "FAIL"
            print(f"{test_name.upper():<20}: {status}")

        print(f"\nOVERALL: {passed}/{total} tests passed")

        if passed == total:
            print("All LLM mode tests PASSED! Mode switching works correctly.")
        else:
            print("Some tests FAILED. Check LLM configuration.")

        # Additional notes
        print("\nNOTES:")
        print("- Ollama tests may fail if Ollama is not installed (this is OK)")
        print("- Online mode requires valid OpenAI API key for full functionality")
        print("- Crew will automatically fall back to offline mode if online fails")

        print("=" * 60)
        return results

def main():
    """Main test function"""
    tester = LLMModeTester()
    results = tester.run_all_tests()

    # Return exit code based on results
    critical_tests = ['configuration', 'offline_config', 'mode_switching', 'crew_modes']
    critical_passed = all(results.get(test, False) for test in critical_tests)

    if critical_passed:
        return 0  # Success
    else:
        return 1  # Failure

if __name__ == "__main__":
    import sys
    sys.exit(main())