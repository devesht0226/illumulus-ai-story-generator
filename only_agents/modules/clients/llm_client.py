# modules/clients/llm_client.py

import os
import json
import requests
import yaml
import time
import psutil
from typing import Any

from dotenv import load_dotenv
from requests.exceptions import JSONDecodeError
try:
    from modules.utils.log_config import get_logger
except ModuleNotFoundError:
    from only_agents.modules.utils.log_config import get_logger

# Load .env into os.environ (so env vars override YAML)
load_dotenv()
logger = get_logger(__name__)

class LLMClient:
    """
    A thin wrapper over the LLM API endpoint, supporting both blocking and streaming modes.
    Reads defaults from agentic_story/configs/api_config.yml, with ENV override.
    Supports per-call overrides for generation parameters.
    """
    def __init__(self, config_path: str = None):
        # Determine config file
        if config_path:
            cfg_path = config_path
        elif os.getenv("API_CONFIG_PATH"):
            cfg_path = os.getenv("API_CONFIG_PATH")
        else:
            # Default path: <project_root>/configs/api_config.yml
            llm_client_file_dir = os.path.dirname(os.path.abspath(__file__))
            # Go up two levels from .../modules/clients/ to .../only_agents/
            only_agents_root = os.path.abspath(
                os.path.join(llm_client_file_dir, os.pardir, os.pardir)
            )
            cfg_path = os.path.join(only_agents_root, "configs", "api_config.yml")

        # Always resolve cfg_path to absolute path
        cfg_path = os.path.abspath(cfg_path)
        if not os.path.exists(cfg_path):
            raise FileNotFoundError(f"Config file not found: {cfg_path}")

        with open(cfg_path, "r") as f:
            cfg = yaml.safe_load(f)

        # LLM API settings
        api_cfg = cfg.get("llm_api", {})
        self.api_url = os.getenv("LLM_API_URL", api_cfg.get("url"))
        self.model = os.getenv("LLM_MODEL", api_cfg.get("model", "default"))
        self.timeout = api_cfg.get("timeout", 60)
        self.default_stream = api_cfg.get("stream", False)

        # Generation defaults
        gen_cfg = cfg.get("generation", {})
        self.gen_defaults = {
            key: gen_cfg[key]
            for key in (
                "max_tokens",
                "temperature",
                "top_p",
                "frequency_penalty",
                "presence_penalty",
            )
            if key in gen_cfg
        }

        if not self.api_url:
            raise ValueError("LLM_API_URL must be set via env or api_config.yml")

    def send(
        self,
        messages: list,
        stream: bool = None,
        max_tokens: int = None,
        temperature: float = None,
        top_p: float = None,
        frequency_penalty: float = None,
        presence_penalty: float = None,
        agent_name: str = "default_agent",
        **extra_kwargs
    ) -> str:
        """
        Send a chat payload.
        - If stream=False, returns the full assistant response (handles JSON or NDJSON).
        - If stream=True, prints and returns streamed content.
        - If stream is None, uses the default from api_config.yml.
        - Per-call overrides for generation params are accepted.
        """
        use_stream = self.default_stream if stream is None else stream

        # Build payload with defaults
        payload = {
            "model": self.model,
            "messages": messages,
            **self.gen_defaults,
        }

        # Override defaults if args provided
        overrides = {
            "max_tokens": max_tokens,
            "temperature": temperature,
            "top_p": top_p,
            "frequency_penalty": frequency_penalty,
            "presence_penalty": presence_penalty,
        }
        for param, val in overrides.items():
            if val is not None:
                payload[param] = val

        # Include any additional kwargs (e.g., stop sequences)
        payload.update(extra_kwargs)

        start_time = time.time()
        headers = {"Content-Type": "application/json"}
        payload_size = len(json.dumps(payload))
        response_size = 0

        try:
            last_content = ""
            if messages and isinstance(messages[-1], dict):
                last_content = messages[-1].get("content") or ""
            logger.info({
                "event": "LLM_REQUEST",
                "agent": agent_name,
                "model": self.model,
                "payload_size_bytes": payload_size,
                "prompt_preview": str(last_content)[:200]
            })

            response = requests.post(
                self.api_url,
                json=payload,
                headers=headers,
                stream=use_stream,
                timeout=self.timeout,
            )
            response.raise_for_status()
            duration = time.time() - start_time

            response_size = len(response.content or b"")

            logger.info({
                "event": "LLM_RESPONSE",
                "agent": agent_name,
                "model": self.model,
                "duration_seconds": duration,
                "response_size_bytes": response_size,
                "cpu_percent": psutil.cpu_percent(),
                "memory_percent": psutil.virtual_memory().percent
            })
            if use_stream:
                return self._stream_response(response)

            # Non-streaming: try single JSON parse
            try:
                data = response.json()
                return self._extract_content(data)
            except JSONDecodeError:
                # Fallback: handle NDJSON lines
                full_content = []
                for line in response.iter_lines(decode_unicode=True):
                    if not line:
                        continue
                    try:
                        chunk = json.loads(line)
                    except json.JSONDecodeError:
                        continue

                    # Extract content
                    content = None
                    if "message" in chunk and isinstance(chunk["message"], dict):
                        content = chunk["message"].get("content")
                    elif "response" in chunk:
                        # Ollama-style NDJSON chunks
                        content = chunk.get("response")
                    elif "choices" in chunk:
                        try:
                            content = chunk["choices"][0]["message"]["content"]
                        except (KeyError, IndexError):
                            content = None

                    if content:
                        full_content.append(content)
                merged = "".join(full_content).strip()
                if merged:
                    return merged
                raw = (response.text or "").strip()
                # Keep historical behavior for plain invalid text.
                # Only return raw when it looks like structured JSON/NDJSON payloads.
                if raw and (raw.startswith("{") or raw.startswith("[")):
                    return raw
                return ""
            except ValueError:
                # JSON parsed but unknown shape should surface as an error.
                raise

        except Exception as e:
            logger.error({
                "event": "LLM_ERROR",
                "agent": agent_name,
                "error": str(e),
                "duration_seconds": time.time() - start_time
            })
            raise

    def _stream_response(self, response) -> str:

        full_content = []
        for line in response.iter_lines(decode_unicode=True):
            if not line:
                continue
            try:
                chunk = json.loads(line)
            except json.JSONDecodeError:
                continue
            msg = chunk.get("message", {})
            content = msg.get("content")
            if content is None and "response" in chunk:
                # Ollama-style stream chunk
                content = chunk.get("response")
            if content:
                print(content, end="", flush=True)
                full_content.append(content)
            if chunk.get("done", False) or chunk.get("done_reason"):
                break
        print()
        return "".join(full_content).strip()

    def _extract_content(self, data: dict) -> str:
        # OpenAI-style chat completion
        if "message" in data and isinstance(data["message"], dict):
            content = data["message"].get("content")
            if content is not None:
                return content.strip()

        # OpenAI responses list style
        if "messages" in data and isinstance(data["messages"], list):
            parts = []
            for msg in data["messages"]:
                if isinstance(msg, dict) and isinstance(msg.get("content"), str):
                    parts.append(msg["content"])
            merged = "\n".join(p.strip() for p in parts if p and p.strip()).strip()
            if merged:
                return merged

        # Generic wrappers often used by gateways/proxies
        for key in ("content", "response", "text", "output", "result", "answer"):
            value = data.get(key)
            if isinstance(value, str) and value.strip():
                return value.strip()

        if "choices" in data:
            try:
                msg = data["choices"][0].get("message", {})
                if isinstance(msg, dict) and isinstance(msg.get("content"), str):
                    return msg["content"].strip()
                text = data["choices"][0].get("text")
                if isinstance(text, str) and text.strip():
                    return text.strip()
            except (KeyError, IndexError, TypeError):
                pass

        # Deep scan nested payloads to find the first meaningful string content.
        scanned = self._deep_find_text(data)
        if scanned:
            return scanned

        raise ValueError(f"Unexpected response format: {json.dumps(data)}")

    def _deep_find_text(self, obj: Any) -> str | None:
        """
        Recursively find a likely model-output text string in nested JSON payloads.
        """
        preferred_keys = {"content", "text", "response", "output", "result", "answer"}

        if isinstance(obj, dict):
            for key in preferred_keys:
                value = obj.get(key)
                if isinstance(value, str) and value.strip():
                    return value.strip()

            for value in obj.values():
                found = self._deep_find_text(value)
                if found:
                    return found
            return None

        if isinstance(obj, list):
            for item in obj:
                found = self._deep_find_text(item)
                if found:
                    return found
            return None

        if isinstance(obj, str) and obj.strip():
            return obj.strip()

        return None
    