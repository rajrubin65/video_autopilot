import asyncio
import json
import logging
import os
import shutil
import time
from typing import Dict, Any, Optional, List
from app.services.ai_gateway.base import LLMProvider, ProviderHealth, LLMResponse, ModelInfo

logger = logging.getLogger("creator_studio.antigravity_cli")

class AntigravityCLIAdapter(LLMProvider):
    """
    Production-grade adapter for the native Antigravity CLI ('agy.exe').
    Executes prompt runs with isolated argument tokens and dynamic live model discovery via `agy.exe models`.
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

    async def list_models(self) -> List[ModelInfo]:
        """
        Dynamically calls `agy.exe models` to retrieve live models from the service.
        """
        if not os.path.exists(self.cli_path):
            return self._fallback_models()

        try:
            proc = await asyncio.create_subprocess_exec(
                self.cli_path, "models",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=8.0)
            if proc.returncode == 0:
                raw_lines = stdout.decode(errors="replace").splitlines()
                models: List[ModelInfo] = []
                for line in raw_lines:
                    line = line.strip()
                    if not line or "fetching available models" in line.lower():
                        continue
                    
                    # agy models outputs: <model-id>\t<Display Name>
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
            proc = await asyncio.create_subprocess_exec(
                self.cli_path, "--version",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=5.0)
            elapsed = (time.time() - start_time) * 1000
            
            if proc.returncode == 0:
                ver_str = stdout.decode().strip()
                # Dynamically resolve models
                models = await self.list_models()
                return ProviderHealth(
                    status="HEALTHY",
                    latency_ms=round(elapsed, 2),
                    message=f"Antigravity CLI {ver_str} active. Live models queried: {len(models)}.",
                    provider_name="Antigravity CLI (Native)",
                    capabilities=["text-generation", "multi-scene-scripting", "prompt-refinement", "trend-analysis"],
                    available_models=[m.id for m in models]
                )
            else:
                return ProviderHealth(
                    status="DEGRADED",
                    latency_ms=round(elapsed, 2),
                    message=f"CLI returned error code: {stderr.decode().strip()}",
                    provider_name="Antigravity CLI (Native)",
                    capabilities=[],
                    available_models=self.supported_models
                )
        except Exception as e:
            return ProviderHealth(
                status="DEGRADED",
                latency_ms=(time.time() - start_time) * 1000,
                message=f"Health check failed: {str(e)}",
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

        cmd = [
            self.cli_path,
            "-p", full_prompt,
            "--model", model,
            "--disable-slash-commands",
            "--output-format", "text"
        ]

        timeout_secs = float(options.get("timeout", 45.0))

        try:
            proc = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=timeout_secs)
            elapsed = (time.time() - start_time) * 1000

            if proc.returncode != 0:
                err_msg = stderr.decode(errors="replace").strip()
                logger.error(f"Antigravity CLI error: {err_msg}")
                raise RuntimeError(f"Antigravity CLI Error ({proc.returncode}): {err_msg}")

            output_text = stdout.decode(errors="replace").strip()

            # Attempt to extract enclosed JSON for structured tasks
            structured = None
            if "{" in output_text and "}" in output_text:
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
        except asyncio.TimeoutError:
            logger.error(f"Antigravity CLI timeout after {timeout_secs}s")
            raise TimeoutError(f"Antigravity CLI timed out after {timeout_secs} seconds.")
        except Exception as e:
            logger.error(f"Antigravity CLI execution failure: {e}")
            raise
