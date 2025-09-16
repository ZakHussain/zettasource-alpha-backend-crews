#!/usr/bin/env python3
"""
Arduino Code Generation Crew
Specialized crew for generating Arduino sketches with library integration
"""

from crewai import Agent, Task, Crew, Process
from typing import List, Dict, Any
import json
import re

# Import utility functions
from ..tools.simple_tools import (
    generate_arduino_sketch,
    validate_arduino_code,
    select_arduino_libraries,
    optimize_arduino_code
)

# Import logging and LLM configuration
from ..utils.logging_utils import log_crew_operation, setup_crew_logging
from ..utils.llm_config import initialize_llm_config, configure_runtime_model


class ArduinoCodeGenerationCrew:
    """Specialized crew for Arduino code generation with library integration"""

    def __init__(self):
        # Setup logging with trace capture
        self._logger = setup_crew_logging(self, "arduino_codegen_crew")

        # Initialize LLM configuration
        self.llm_config = initialize_llm_config()
        self._logger.log_custom(f"Initialized with LLM mode: {self.llm_config.mode}")

    def create_code_architect(self) -> Agent:
        """Create the Arduino Code Architect agent"""
        return Agent(
            role='Arduino Code Architect',
            goal='Design and generate well-structured Arduino sketches with clean architecture',
            backstory='''You are an expert Arduino developer with 10+ years of experience in embedded systems.
            You understand design patterns, memory management, and hardware constraints. You write clean,
            maintainable code that follows Arduino best practices. You always consider the target board's
            limitations and optimize for memory usage and performance.''',
            verbose=True,
            allow_delegation=False
        )

    def create_library_specialist(self) -> Agent:
        """Create the Arduino Library Specialist agent"""
        return Agent(
            role='Arduino Library Specialist',
            goal='Select and integrate optimal Arduino libraries for project requirements',
            backstory='''You have deep knowledge of the Arduino library ecosystem. You know which libraries
            work best for different components, how to resolve conflicts, and optimize library usage for
            memory-constrained environments. You understand library dependencies and can recommend the most
            efficient combinations for any project.''',
            verbose=True,
            allow_delegation=False
        )

    def create_optimization_expert(self) -> Agent:
        """Create the Arduino Optimization Expert agent"""
        return Agent(
            role='Arduino Optimization Expert',
            goal='Optimize Arduino code for performance, memory, and power efficiency',
            backstory='''You specialize in optimizing code for microcontrollers. You understand SRAM vs Flash
            trade-offs, interrupt handling, and power management. You can reduce code size while maintaining
            functionality and improve execution speed through efficient algorithms and data structures.''',
            verbose=True,
            allow_delegation=False
        )

    @log_crew_operation("arduino_codegen_crew")
    def generate_sketch(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate complete Arduino sketch with library integration

        Args:
            request: Dictionary containing project requirements

        Returns:
            Generated sketch with metadata and documentation
        """

        # Configure LLM if runtime model specified
        if 'llm_config' in request:
            llm_conf = request['llm_config']
            if 'model' in llm_conf or 'mode' in llm_conf:
                configure_runtime_model(
                    llm_conf.get('model', ''),
                    llm_conf.get('mode', '')
                )
                self._logger.log_custom(f"Runtime LLM configured: {llm_conf}")

        # Extract request parameters
        project_description = request.get('project_description', 'Arduino project')
        components = request.get('components', [])
        board_type = request.get('board_type', 'arduino_uno')
        features = request.get('features', {})
        optimization_level = request.get('optimization_level', 'balanced')

        # Create agents
        code_architect = self.create_code_architect()
        library_specialist = self.create_library_specialist()
        optimization_expert = self.create_optimization_expert()

        # Define architecture task
        architecture_task = Task(
            description=f"""
            Design Arduino sketch architecture for: {project_description}

            Requirements:
            - Target board: {board_type}
            - Components: {json.dumps(components, indent=2)}
            - Features: {json.dumps(features, indent=2)}

            Create a well-structured Arduino sketch with:
            1. Proper pin definitions and assignments
            2. Clean setup() function with initialization
            3. Efficient loop() function with main logic
            4. Modular helper functions where appropriate
            5. Appropriate comments and documentation
            6. Memory-efficient variable declarations

            Consider the hardware constraints of {board_type} and design for optimal performance.
            """,
            expected_output="Complete Arduino sketch with clean architecture and proper structure",
            agent=code_architect
        )

        # Define library integration task
        library_task = Task(
            description=f"""
            Analyze the components and determine required Arduino libraries:

            Components to support:
            {json.dumps(components, indent=2)}

            For each component, determine:
            1. Required Arduino libraries
            2. Include statements needed
            3. Initialization code
            4. Key functions to use
            5. Any library dependencies or conflicts

            Provide recommendations for library versions and installation instructions.
            Consider memory usage and choose the most efficient libraries.
            """,
            expected_output="Complete library analysis with installation guide and integration code",
            agent=library_specialist
        )

        # Define optimization task
        optimization_task = Task(
            description=f"""
            Optimize the Arduino sketch for {board_type} with optimization level: {optimization_level}

            Focus areas:
            1. Memory optimization (SRAM and Flash usage)
            2. Performance improvements
            3. Power efficiency (if requested)
            4. Code size reduction
            5. Best practices compliance

            Provide specific optimizations and explain the trade-offs.
            Ensure the code remains readable and maintainable.
            """,
            expected_output="Optimized Arduino sketch with detailed optimization report",
            agent=optimization_expert
        )

        # Log crew kickoff
        self._logger.log_crew_kickoff({
            "agents": ["code_architect", "library_specialist", "optimization_expert"],
            "tasks": ["architecture", "library_integration", "optimization"],
            "project": project_description[:50],
            "board": board_type,
            "components_count": len(components),
            "llm_mode": self.llm_config.mode
        })

        # Log agent activities
        self._logger.log_agent_activity("Arduino Code Architect", architecture_task.description[:100])
        self._logger.log_agent_activity("Arduino Library Specialist", library_task.description[:100])
        self._logger.log_agent_activity("Arduino Optimization Expert", optimization_task.description[:100])

        # Create and execute crew
        crew = Crew(
            agents=[code_architect, library_specialist, optimization_expert],
            tasks=[architecture_task, library_task, optimization_task],
            process=Process.sequential,
            verbose=True
        )

        # Execute with trace capture
        with self._logger.capture_execution_trace():
            result = crew.kickoff()

        # Format response
        return self._format_response(result, request)

    def _format_response(self, crew_result, request: Dict) -> Dict[str, Any]:
        """Format crew result into structured response"""

        # Handle CrewOutput object (newer CrewAI versions) or string
        if hasattr(crew_result, 'raw'):
            # CrewOutput object
            result_text = str(crew_result.raw)
        elif hasattr(crew_result, 'output'):
            # Alternative CrewOutput format
            result_text = str(crew_result.output)
        else:
            # String or other format
            result_text = str(crew_result)

        # Extract Arduino code from result using multiple patterns
        code_patterns = [
            r'```(?:cpp|c\+\+|arduino|c)\s*\n(.*?)\n```',
            r'```\s*\n(.*?)\n```',
            r'(?:sketch|code):\s*\n(.*?)(?:\n\n|\Z)'
        ]

        main_code = ""
        for pattern in code_patterns:
            match = re.search(pattern, result_text, re.DOTALL | re.IGNORECASE)
            if match:
                main_code = match.group(1).strip()
                break

        # If no code block found, try to extract Arduino-like code
        if not main_code:
            lines = result_text.split('\n')
            code_lines = []
            in_code = False

            for line in lines:
                if any(keyword in line for keyword in ['void setup()', 'void loop()', '#include', '#define']):
                    in_code = True

                if in_code:
                    code_lines.append(line)

                # Stop at certain markers
                if in_code and (line.strip() == '' and len(code_lines) > 10):
                    break

            if code_lines:
                main_code = '\n'.join(code_lines)

        # Generate fallback code if extraction failed
        if not main_code or len(main_code) < 50:
            self._logger.log_custom("Code extraction failed, generating fallback sketch")
            main_code = generate_arduino_sketch(
                request.get('project_description', 'Arduino Project'),
                request.get('components', []),
                request.get('board_type', 'arduino_uno')
            )

        # Extract libraries used
        libraries = []
        if '#include' in main_code:
            includes = re.findall(r'#include\s*[<"](.+?)[>"]', main_code)
            for lib in includes:
                libraries.append({
                    'name': lib,
                    'version': 'latest',
                    'purpose': 'Component support'
                })

        # Analyze the code
        validation_result = validate_arduino_code(main_code)
        optimization_analysis = optimize_arduino_code(main_code, request.get('board_type', 'arduino_uno'))

        # Extract pin connections
        pin_connections = self._extract_pin_connections(main_code)

        # Build response
        response = {
            "sketch": {
                "main_file": main_code,
                "header_files": {},
                "source_files": {}
            },
            "metadata": {
                "total_lines": len(main_code.split('\n')),
                "estimated_flash_usage": len(main_code) * 1.2,  # Rough estimate
                "estimated_sram_usage": 512,  # Base estimate
                "libraries_used": libraries,
                "board_compatibility": [request.get('board_type', 'arduino_uno')],
                "trace_file": self._logger.get_trace_filepath()
            },
            "documentation": {
                "setup_instructions": "Upload sketch using Arduino IDE or PlatformIO",
                "usage_guide": "Connect components according to pin assignments below",
                "pin_connections": pin_connections,
                "configuration_parameters": {}
            },
            "validation_report": validation_result,
            "optimization_report": optimization_analysis,
            "llm_metadata": {
                "mode": self.llm_config.mode,
                "model_used": (self.llm_config.ollama_model if self.llm_config.mode == 'offline'
                              else self.llm_config.openai_model),
                "execution_time": 0  # Would be calculated from timestamps
            },
            "crew_output": result_text  # Include full crew output for debugging
        }

        self._logger.log_custom(f"Generated sketch with {len(main_code)} characters, {len(libraries)} libraries")
        return response

    def _extract_pin_connections(self, code: str) -> List[Dict]:
        """Extract pin assignments from Arduino code"""
        connections = []

        # Look for #define statements
        defines = re.findall(r'#define\s+(\w+)\s+(\d+)', code)
        for name, pin in defines:
            if 'PIN' in name.upper():
                connections.append({
                    "component": name.replace('_PIN', '').replace('PIN', '').lower(),
                    "pin": int(pin),
                    "type": "digital",
                    "description": f"{name} connected to pin {pin}"
                })

        # Look for pinMode declarations
        pin_modes = re.findall(r'pinMode\s*\(\s*(\d+|[A-Z_]+)\s*,\s*(\w+)\s*\)', code)
        for pin, mode in pin_modes:
            pin_type = "digital"
            if mode in ["INPUT", "OUTPUT"]:
                pin_type = "digital"
            elif "ANALOG" in mode:
                pin_type = "analog"

            connections.append({
                "component": "Unknown",
                "pin": pin,
                "type": pin_type,
                "description": f"Pin {pin} configured as {mode}"
            })

        return connections

    @log_crew_operation("arduino_codegen_crew")
    def optimize_sketch(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """Optimize existing Arduino sketch"""

        code = request.get('code', '')
        board_type = request.get('board_type', 'arduino_uno')
        optimization_goals = request.get('optimization_goals', ['memory', 'performance'])

        optimization_expert = self.create_optimization_expert()

        optimization_task = Task(
            description=f"""
            Optimize this Arduino code for {board_type}:

            ```cpp
            {code}
            ```

            Optimization goals: {optimization_goals}

            Provide:
            1. Optimized version of the code
            2. Detailed explanation of changes made
            3. Expected performance improvements
            4. Memory usage improvements
            5. Any trade-offs involved
            """,
            expected_output="Optimized Arduino code with detailed improvement analysis",
            agent=optimization_expert
        )

        crew = Crew(
            agents=[optimization_expert],
            tasks=[optimization_task],
            process=Process.sequential,
            verbose=True
        )

        with self._logger.capture_execution_trace():
            result = crew.kickoff()

        return {
            "optimized_code": str(result),
            "original_size": len(code),
            "optimization_goals": optimization_goals,
            "board_type": board_type
        }

    @log_crew_operation("arduino_codegen_crew")
    def test_workflow(self) -> Dict[str, Any]:
        """Test the crew with sample data"""

        print("Testing Arduino Code Generation Crew...")
        self._logger.log_custom("Starting crew test workflow")

        # Test data
        test_request = {
            "project_description": "LED and button controller with temperature monitoring",
            "components": [
                {"name": "status_led", "type": "LED", "pins": [13]},
                {"name": "user_button", "type": "button", "pins": [2]},
                {"name": "temp_sensor", "type": "DHT22", "pins": [7]}
            ],
            "board_type": "arduino_uno",
            "features": {
                "serial_debug": True,
                "power_saving": False,
                "error_recovery": True
            },
            "optimization_level": "balanced"
        }

        try:
            print("1. Testing sketch generation...")
            self._logger.log_custom("Test 1: Sketch generation starting")

            result = self.generate_sketch(test_request)

            print(f"   * Sketch generated successfully")
            print(f"   * Code length: {len(result['sketch']['main_file'])} characters")
            print(f"   * Libraries required: {len(result['metadata']['libraries_used'])}")
            print(f"   * Pin connections: {len(result['documentation']['pin_connections'])}")

            self._logger.log_custom("Sketch generation test completed successfully")

            return {
                "status": "success",
                "test_results": {
                    "sketch_generation": "passed",
                    "code_length": len(result['sketch']['main_file']),
                    "libraries_count": len(result['metadata']['libraries_used']),
                    "pin_connections": len(result['documentation']['pin_connections'])
                },
                "trace_file": self._logger.get_trace_filepath()
            }

        except Exception as e:
            print(f"   Test failed: {str(e)}")
            self._logger.log_operation_error("test_workflow", e)
            return {
                "status": "failed",
                "error": str(e)
            }


def main():
    """Main function to test the Arduino Code Generation Crew independently"""
    print("=" * 60)
    print("ARDUINO CODE GENERATION CREW - TEST")
    print("=" * 60)

    # Initialize the crew
    crew = ArduinoCodeGenerationCrew()

    # Run the test workflow
    result = crew.test_workflow()

    print("\n" + "=" * 60)
    print("TEST RESULTS")
    print("=" * 60)

    if result["status"] == "success":
        print("All tests passed!")
        test_res = result["test_results"]
        print(f"- Code generated: {test_res['code_length']} characters")
        print(f"- Libraries identified: {test_res['libraries_count']}")
        print(f"- Pin connections: {test_res['pin_connections']}")
        print(f"\nTrace file: {result['trace_file']}")
    else:
        print(f"Tests failed: {result['error']}")

    print("\n" + "=" * 60)
    return result


if __name__ == "__main__":
    main()