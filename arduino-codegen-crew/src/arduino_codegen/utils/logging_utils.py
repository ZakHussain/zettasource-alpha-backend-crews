#!/usr/bin/env python3
"""
Logging utilities for Arduino Code Generation Crew
Provides comprehensive logging with trace capture for debugging
"""

import os
import logging
import sys
import json
from datetime import datetime
from functools import wraps
from typing import Any, Dict, Callable, List
from contextlib import contextmanager


class CrewLogger:
    """Logger for crew operations with file output and trace capture"""

    def __init__(self, crew_name: str, base_dir: str = None):
        """
        Initialize crew logger

        Args:
            crew_name: Name of the crew (e.g., 'codegen_crew')
            base_dir: Base directory for log files
        """
        self.crew_name = crew_name

        # Set base directory - navigate to project root
        if base_dir is None:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            # Navigate from utils to arduino-codegen-crew root
            self.base_dir = os.path.join(current_dir, "..", "..", "..")
        else:
            self.base_dir = base_dir

        self.base_dir = os.path.normpath(self.base_dir)

        # Create logs and traces directories if they don't exist
        self.logs_dir = os.path.join(self.base_dir, "logs")
        self.traces_dir = os.path.join(self.base_dir, "traces")
        os.makedirs(self.logs_dir, exist_ok=True)
        os.makedirs(self.traces_dir, exist_ok=True)

        # Set up logger
        self.logger = logging.getLogger(f"arduino_codegen.{crew_name}")
        self.logger.setLevel(logging.INFO)

        # Create unique log and trace files for this session
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.log_filename = f"{crew_name}_{timestamp}.log"
        self.log_filepath = os.path.join(self.logs_dir, self.log_filename)

        self.trace_filename = f"{crew_name}_{timestamp}_trace.txt"
        self.trace_filepath = os.path.join(self.traces_dir, self.trace_filename)

        # Set up file handler if not already exists
        if not self.logger.handlers:
            file_handler = logging.FileHandler(self.log_filepath, encoding='utf-8')
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            file_handler.setFormatter(formatter)
            self.logger.addHandler(file_handler)

    def log_operation_start(self, operation_name: str, **kwargs):
        """Log the start of an operation"""
        message = f"STARTING OPERATION: {operation_name}"
        if kwargs:
            message += f" | Parameters: {json.dumps(kwargs, default=str)}"
        self.logger.info(message)
        print(f"[LOG] Starting: {operation_name}")
        print(f"[LOG] Log file: {self.log_filepath}")
        print(f"[LOG] Trace file: {self.trace_filepath}")

    def log_operation_end(self, operation_name: str, result: Any = None, **kwargs):
        """Log the end of an operation"""
        message = f"COMPLETED OPERATION: {operation_name}"
        if result:
            result_summary = str(result)[:200] + "..." if len(str(result)) > 200 else str(result)
            message += f" | Result: {result_summary}"
        if kwargs:
            message += f" | Additional Info: {json.dumps(kwargs, default=str)}"
        self.logger.info(message)
        print(f"[LOG] Completed: {operation_name}")

    def log_operation_error(self, operation_name: str, error: Exception, **kwargs):
        """Log an operation error"""
        message = f"ERROR IN OPERATION: {operation_name} | Error: {str(error)}"
        if kwargs:
            message += f" | Context: {json.dumps(kwargs, default=str)}"
        self.logger.error(message)
        print(f"[ERROR] Failed: {operation_name} - {str(error)}")

    def log_agent_activity(self, agent_role: str, task_description: str):
        """Log agent activity"""
        message = f"AGENT ACTIVITY: {agent_role} | Task: {task_description[:150]}..."
        self.logger.info(message)
        print(f"[AGENT] {agent_role}: {task_description[:50]}...")

    def log_crew_kickoff(self, crew_config: Dict[str, Any]):
        """Log crew kickoff"""
        message = f"CREW KICKOFF | Agents: {crew_config.get('agents', 'N/A')} | Tasks: {crew_config.get('tasks', 'N/A')}"
        if 'llm_mode' in crew_config:
            message += f" | LLM Mode: {crew_config['llm_mode']}"
        self.logger.info(message)
        print(f"[CREW] Kickoff with {len(crew_config.get('agents', []))} agents")

    def log_custom(self, message: str, level: str = "info"):
        """Log a custom message"""
        log_method = getattr(self.logger, level.lower(), self.logger.info)
        log_method(message)

    @contextmanager
    def capture_execution_trace(self):
        """Context manager to capture all stdout/stderr output to trace file"""
        # Store original stdout/stderr
        original_stdout = sys.stdout
        original_stderr = sys.stderr

        # Create file handle for trace output
        trace_file = open(self.trace_filepath, 'w', encoding='utf-8')

        try:
            # Create a custom output stream that writes to both file and original stdout
            class TeeOutput:
                def __init__(self, file_handle, original_stream):
                    self.file = file_handle
                    self.original = original_stream

                def write(self, data):
                    try:
                        # Write to trace file
                        self.file.write(data)
                        self.file.flush()
                        # Also write to original stream (console)
                        self.original.write(data)
                        self.original.flush()
                    except UnicodeEncodeError:
                        # Handle encoding issues
                        safe_data = data.encode('utf-8', errors='replace').decode('utf-8')
                        self.file.write(safe_data)
                        self.file.flush()
                        try:
                            self.original.write(safe_data)
                            self.original.flush()
                        except:
                            pass
                    except Exception:
                        pass

                def flush(self):
                    try:
                        self.file.flush()
                        self.original.flush()
                    except:
                        pass

            # Write trace header
            trace_file.write(f"=== ARDUINO CODEGEN CREW EXECUTION TRACE ===\n")
            trace_file.write(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            trace_file.write(f"Crew: {self.crew_name}\n")
            trace_file.write("=" * 50 + "\n\n")
            trace_file.flush()

            # Redirect stdout and stderr to our custom tee
            sys.stdout = TeeOutput(trace_file, original_stdout)
            sys.stderr = TeeOutput(trace_file, original_stderr)

            yield

        finally:
            # Restore original stdout/stderr
            sys.stdout = original_stdout
            sys.stderr = original_stderr

            # Close trace file
            try:
                trace_file.write(f"\n\n=== TRACE END ===\n")
                trace_file.write(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                trace_file.close()
            except:
                pass

    def get_trace_filepath(self):
        """Get the trace file path"""
        return self.trace_filepath

    def get_log_filepath(self):
        """Get the log file path"""
        return self.log_filepath


def log_crew_operation(crew_name: str):
    """
    Decorator to automatically log crew operations

    Args:
        crew_name: Name of the crew for logging
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(self, *args, **kwargs):
            # Initialize logger if not exists
            if not hasattr(self, '_logger'):
                self._logger = CrewLogger(crew_name)

            operation_name = func.__name__

            # Log operation start
            self._logger.log_operation_start(
                operation_name,
                args_count=len(args),
                kwargs_keys=list(kwargs.keys())
            )

            try:
                # Execute the operation with trace capture
                with self._logger.capture_execution_trace():
                    result = func(self, *args, **kwargs)

                # Log operation success
                self._logger.log_operation_end(
                    operation_name,
                    result={"status": "success", "type": type(result).__name__}
                )

                return result

            except Exception as e:
                # Log operation error
                self._logger.log_operation_error(operation_name, e)
                raise

        return wrapper
    return decorator


def setup_crew_logging(crew_instance, crew_name: str):
    """
    Set up logging for a crew instance

    Args:
        crew_instance: The crew instance to add logging to
        crew_name: Name of the crew for logging
    """
    if not hasattr(crew_instance, '_logger'):
        crew_instance._logger = CrewLogger(crew_name)
    return crew_instance._logger


if __name__ == "__main__":
    # Test the logging utilities
    print("Testing Logging Utilities")
    print("=" * 50)

    # Test CrewLogger
    logger = CrewLogger("test_crew")

    # Test logging methods
    logger.log_operation_start("test_operation", param1="value1", param2=42)
    logger.log_agent_activity("Test Agent", "Performing test task with sample data")
    logger.log_crew_kickoff({
        "agents": ["agent1", "agent2"],
        "tasks": ["task1", "task2"],
        "llm_mode": "offline"
    })

    # Test trace capture
    with logger.capture_execution_trace():
        print("This should appear in the trace file")
        print("Testing trace capture functionality")

    logger.log_operation_end("test_operation", result="Success")

    print(f"\nLog file created: {logger.get_log_filepath()}")
    print(f"Trace file created: {logger.get_trace_filepath()}")
    print("=" * 50)