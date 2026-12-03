import asyncio
import json
import logging
import os
import re
import shutil
import subprocess
import sys
import time
from typing import Dict, Any, Optional, List
from app.services.ai_gateway.base import LLMProvider, ProviderHealth, LLMResponse, ModelInfo

logger = logging.getLogger("creator_studio.antigravity_cli")

class AntigravityCLIAdapter(LLMProvider):
    """
    Production-grade adapter for the native Antigravity CLI ('agy.exe').
    Executes prompt runs with isolated argument tokens and dynamic live model discovery via `agy.exe models`.
    Uses OS-level threadpool subprocess execution with stdin=DEVNULL and CREATE_NO_WINDOW
    to guarantee 100% compatibility across all Windows event loop policies (Proactor & Selector).
    """
    def __init__(self, cli_path: Optional[str] = None, config: Optional[Dict[str, Any]] = None):
        super().__init__("antigravity_cli", config)
        
        # Resolve binary path
        resolved_path = (
            cli_path
            or os.environ.get("ANTIGRAVITY_AGENTAPI_EXE")
            or shutil.which("agy")
            or r"C:\Users\Rubin\.gemini\bin\agy.exe"
        )
        self.cli_path = resolved_path
        self._is_available = os.path.exists(self.cli_path)
        self.default_model = "gemini-3.8-flash-low"
        self.supported_models = [
            "gemini-3.8-flash-high",
            "gemini-3.8-flash-medium",
            "gemini-3.8-flash-low",
            "claude-sonnet-4-6",
            "claude-opus-4-6-thinking",
            "gpt-oss-120b-medium"
        ]

    def _run_cli_sync(self, args: List[str], timeout: float) -> subprocess.CompletedProcess:
        """
        Synchronous subprocess runner executed inside an async worker thread.
        Bypasses Windows asyncio event loop subprocess limitations.
        """
        env = os.environ.copy()
        creationflags = 0
        if sys.platform == "win32":
            creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)

        cmd = [self.cli_path] + args
        return subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            stdin=subprocess.DEVNULL,
            env=env,
            timeout=timeout,
            creationflags=creationflags
        )

    async def _run_cli(self, args: List[str], timeout: float = 30.0) -> subprocess.CompletedProcess:
        """
        Asynchronous wrapper around threadpool CLI execution.
        """
        return await asyncio.to_thread(self._run_cli_sync, args, timeout)

    async def list_models(self) -> List[ModelInfo]:
        """
        Dynamically calls `agy.exe models` to retrieve live models from the service.
        """
        if not os.path.exists(self.cli_path):
            return self._fallback_models()

        try:
            res = await self._run_cli(["models"], timeout=10.0)
            if res.returncode == 0:
                raw_lines = res.stdout.splitlines()
                models: List[ModelInfo] = []
                for line in raw_lines:
                    line = line.strip()
                    if not line or "fetching available models" in line.lower():
                        continue
                    
                    if "\t" in line:
                        parts = line.split("\t", 1)
                        model_id = parts[0].strip()
                        display_name = parts[1].strip()
                    else:
                        tokens = line.split(None, 1)
                        model_id = tokens[0].strip()
                        display_name = tokens[1].strip() if len(tokens) > 1 else model_id
                    
                    models.append(ModelInfo(
                        id=model_id,
                        display_name=display_name,
                        description=f"Antigravity CLI native model ({model_id})",
                        provider="antigravity_cli",
                        is_default=(model_id == self.default_model)
                    ))
                
                if models:
                    self.supported_models = [m.id for m in models]
                    return models
        except Exception as e:
            logger.warning(f"Failed to fetch live models from agy.exe models: {e}. Using fallback.")

        return self._fallback_models()

    def _fallback_models(self) -> List[ModelInfo]:
        defaults = [
            ("gemini-3.8-flash-low", "Gemini 3.8 Flash (Low)", "Fastest latency, recommended for prompt refinement and realtime generation"),
            ("gemini-3.8-flash-medium", "Gemini 3.8 Flash (Medium)", "Balanced latency and reasoning depth"),
            ("gemini-3.8-flash-high", "Gemini 3.8 Flash (High)", "Deep reasoning for intricate scene planning"),
            ("claude-sonnet-4-6", "Claude Sonnet 4.6 (Thinking)", "High-cadence cinematic storytelling"),
            ("claude-opus-4-6-thinking", "Claude Opus 4.6 (Thinking)", "Maximum reasoning depth for complex scripts"),
            ("gpt-oss-120b-medium", "GPT-OSS 120B (Medium)", "Open architecture 120B parameter model"),
        ]
        return [
            ModelInfo(
                id=mid,
                display_name=dname,
                description=desc,
                provider="antigravity_cli",
                is_default=(mid == self.default_model)
            ) for mid, dname, desc in defaults
        ]

    async def health_check(self) -> ProviderHealth:
        start_time = time.time()
        self._is_available = os.path.exists(self.cli_path)
        
        if not self._is_available:
            return ProviderHealth(
                status="OFFLINE",
                latency_ms=0.0,
                message=f"Antigravity CLI executable '{self.cli_path}' not found",
                provider_name="Antigravity CLI (Native)",
                capabilities=[],
                available_models=[]
            )
            
        try:
            res = await self._run_cli(["--version"], timeout=6.0)
            elapsed = (time.time() - start_time) * 1000
            
            if res.returncode == 0:
                ver_str = res.stdout.strip()
                # Dynamically resolve models
                models = await self.list_models()
                return ProviderHealth(
                    status="HEALTHY",
                    latency_ms=round(elapsed, 2),
                    message=f"Antigravity CLI {ver_str} active and responsive. Live models: {len(models)}.",
                    provider_name="Antigravity CLI (Native)",
                    capabilities=["text-generation", "multi-scene-scripting", "prompt-refinement", "trend-analysis"],
                    available_models=[m.id for m in models]
                )
            else:
                return ProviderHealth(
                    status="DEGRADED",
                    latency_ms=round(elapsed, 2),
                    message=f"CLI returned error code: {res.stderr.strip()}",
                    provider_name="Antigravity CLI (Native)",
                    capabilities=[],
                    available_models=self.supported_models
                )
        except Exception as e:
            return ProviderHealth(
                status="DEGRADED",
                latency_ms=(time.time() - start_time) * 1000,
                message=f"Health check failed: {type(e).__name__} {str(e)}",
                provider_name="Antigravity CLI (Native)",
                capabilities=[],
                available_models=self.supported_models
            )

    async def generate(self, prompt: str, system_prompt: Optional[str] = None, options: Optional[Dict[str, Any]] = None) -> LLMResponse:
        options = options or {}
        model = options.get("model") or self.default_model
        start_time = time.time()

        if not os.path.exists(self.cli_path):
            raise RuntimeError(f"Antigravity CLI binary '{self.cli_path}' not found.")

        # Structured prompt construction
        full_prompt = f"{system_prompt}\n\n{prompt}" if system_prompt else prompt

        args = [
            "-p", full_prompt,
            "--model", model,
            "--disable-slash-commands",
            "--output-format", "text"
        ]

        task_name = options.get("task", "")
        default_timeout = 180.0 if task_name == "script_generation" else 120.0
        timeout_secs = float(options.get("timeout", default_timeout))

        try:
            res = await self._run_cli(args, timeout=timeout_secs)
            elapsed = (time.time() - start_time) * 1000

            if res.returncode != 0:
                err_msg = res.stderr.strip() or res.stdout.strip()
                logger.error(f"Antigravity CLI error ({res.returncode}): {err_msg}")
                raise RuntimeError(f"Antigravity CLI Error ({res.returncode}): {err_msg}")

            output_text = res.stdout.strip()

            # Attempt multi-stage extraction of structured JSON
            structured = None
            codeblock_matches = re.findall(r"```(?:json)?\s*([\s\S]*?)\s*```", output_text, re.DOTALL)
            for block in codeblock_matches:
                block = block.strip()
                if block.startswith("{") and block.endswith("}"):
                    try:
                        structured = json.loads(block)
                        break
                    except Exception:
                        pass

            if structured is None and "{" in output_text and "}" in output_text:
                try:
                    start_idx = output_text.find("{")
                    end_idx = output_text.rfind("}") + 1
                    structured = json.loads(output_text[start_idx:end_idx])
                except Exception:
                    pass

            return LLMResponse(
                content=output_text,
                structured_data=structured,
                provider="antigravity_cli",
                model=model,
                tokens_used=len(output_text.split()),
                latency_ms=round(elapsed, 2)
            )
        except subprocess.TimeoutExpired:
            logger.error(f"Antigravity CLI timeout after {timeout_secs}s")
            raise TimeoutError(f"Antigravity CLI timed out after {timeout_secs} seconds.")
        except Exception as e:
            logger.error(f"Antigravity CLI execution failure: {e}")
            raise
