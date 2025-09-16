#!/usr/bin/env python3
"""
LLM Configuration Module for Arduino Code Generation Crew
Handles switching between OpenAI API and Ollama based on environment variables
"""

import os
from typing import Optional, Dict, List
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class LLMConfig:
    """Configuration manager for LLM providers (OpenAI API vs Ollama)"""

    def __init__(self):
        # Get configuration from environment
        self.mode = os.getenv("LLM_MODE", "online").lower()  # online/offline
        self.openai_api_key = os.getenv("OPENAI_API_KEY")
        self.openai_model = os.getenv("MODEL", "gpt-4")

        # Ollama configuration
        self.ollama_base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        self.ollama_model = os.getenv("OLLAMA_MODEL", "codellama")

        # Validate configuration
        self._validate_config()

    def _validate_config(self):
        """Validate the configuration based on selected mode"""
        if self.mode == "online":
            if not self.openai_api_key or self.openai_api_key == "your-openai-api-key-here":
                print("[WARNING] OpenAI API key not configured. Switching to offline mode.")
                self.mode = "offline"
        elif self.mode == "offline":
            if not self.ollama_model:
                raise ValueError("OLLAMA_MODEL is required when LLM_MODE=offline")
            # Check if Ollama is available
            if not self.is_ollama_available():
                print(f"[WARNING] Ollama not available at {self.ollama_base_url}")
                print("[INFO] Please ensure Ollama is running: ollama serve")
        else:
            raise ValueError(f"Invalid LLM_MODE: {self.mode}. Must be 'online' or 'offline'")

    def configure_crewai_environment(self):
        """Configure environment variables for CrewAI based on selected mode"""
        if self.mode == "online":
            # Configure for OpenAI API
            os.environ["OPENAI_API_KEY"] = self.openai_api_key
            os.environ["MODEL"] = self.openai_model
            # Remove Ollama configuration to avoid conflicts
            os.environ.pop("OLLAMA_BASE_URL", None)
            os.environ.pop("OLLAMA_MODEL_NAME", None)
            print(f"[OK] Configured for OpenAI API: {self.openai_model}")

        elif self.mode == "offline":
            # Configure for Ollama with proper CrewAI/LiteLLM setup

            # Ensure the model has the ollama/ prefix for LiteLLM
            if not self.ollama_model.startswith("ollama/"):
                formatted_model = f"ollama/{self.ollama_model}"
            else:
                formatted_model = self.ollama_model

            # Set the model name for CrewAI
            os.environ["MODEL"] = formatted_model

            # Configure Ollama connection for LiteLLM
            os.environ["OLLAMA_API_BASE"] = self.ollama_base_url
            os.environ["OLLAMA_BASE_URL"] = self.ollama_base_url

            # Remove OpenAI configuration to avoid conflicts
            os.environ.pop("OPENAI_API_BASE", None)
            if "OPENAI_API_KEY" in os.environ:
                del os.environ["OPENAI_API_KEY"]

            print(f"[OK] Configured for Ollama: {formatted_model} at {self.ollama_base_url}")

    def get_status(self) -> Dict[str, any]:
        """Get current configuration status"""
        if self.mode == "offline":
            formatted_model = f"ollama/{self.ollama_model}" if not self.ollama_model.startswith("ollama/") else self.ollama_model
            model_name = formatted_model
        else:
            model_name = self.openai_model

        return {
            "mode": self.mode,
            "model": model_name,
            "endpoint": self.ollama_base_url if self.mode == "offline" else "https://api.openai.com",
            "configured": True
        }

    def is_ollama_available(self) -> bool:
        """Check if Ollama server is available"""
        try:
            import requests
            response = requests.get(f"{self.ollama_base_url}/api/tags", timeout=2)
            return response.status_code == 200
        except Exception:
            return False

    def list_ollama_models(self) -> List[str]:
        """List available models on Ollama server"""
        try:
            import requests
            response = requests.get(f"{self.ollama_base_url}/api/tags", timeout=5)
            if response.status_code == 200:
                data = response.json()
                return [model["name"] for model in data.get("models", [])]
            return []
        except Exception:
            return []

# Global configuration instance
llm_config = LLMConfig()

def initialize_llm_config(runtime_model=None):
    """Initialize LLM configuration for the current application"""
    if runtime_model:
        # Temporarily override the model for this request
        original_model = llm_config.ollama_model if llm_config.mode == "offline" else llm_config.openai_model
        if llm_config.mode == "offline":
            llm_config.ollama_model = runtime_model
        else:
            llm_config.openai_model = runtime_model

        llm_config.configure_crewai_environment()

        # Restore original model
        if llm_config.mode == "offline":
            llm_config.ollama_model = original_model
        else:
            llm_config.openai_model = original_model
    else:
        llm_config.configure_crewai_environment()
    return llm_config

def configure_runtime_model(model_name: str, mode: str = None):
    """Configure a specific model at runtime without changing .env"""
    if mode:
        llm_config.mode = mode

    if llm_config.mode == "offline":
        llm_config.ollama_model = model_name
    else:
        llm_config.openai_model = model_name

    llm_config.configure_crewai_environment()
    return llm_config

def get_llm_status():
    """Get current LLM configuration status"""
    return llm_config.get_status()

if __name__ == "__main__":
    # Test the configuration
    print("LLM Configuration Test")
    print("=" * 50)

    config = initialize_llm_config()
    status = get_llm_status()

    print(f"Mode: {status['mode']}")
    print(f"Model: {status['model']}")
    print(f"Endpoint: {status['endpoint']}")

    if status['mode'] == 'offline':
        if config.is_ollama_available():
            print("[OK] Ollama server is available")
            models = config.list_ollama_models()
            print(f"Available models: {models}")
        else:
            print("[ERROR] Ollama server is not available")
            print("Please start Ollama: ollama serve")

    print("=" * 50)