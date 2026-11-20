import asyncio
import json
import logging
import shutil
import time
from typing import Dict, Any, Optional
from app.services.ai_gateway.base import LLMProvider, ProviderHealth, LLMResponse

logger = logging.getLogger("creator_studio.antigravity_cli")

class AntigravityCLIAdapter(LLMProvider):
    """
    Subprocess-safe adapter for Antigravity CLI ('agy').
    Executes commands with argument list isolation (no raw shell string concatenation)
    and robust error handling.
    """
    def __init__(self, cli_path: str = "agy", config: Optional[Dict[str, Any]] = None):
        super().__init__("antigravity_cli", config)
        self.cli_path = cli_path
        self._is_available = shutil.which(self.cli_path) is not None

    async def health_check(self) -> ProviderHealth:
        start_time = time.time()
        self._is_available = shutil.which(self.cli_path) is not None
        
        if not self._is_available:
            return ProviderHealth(
                status="OFFLINE",
                latency_ms=0.0,
                message=f"CLI executable '{self.cli_path}' not found in PATH",
                provider_name=self.name,
                capabilities=["text-generation"]
            )
            
        try:
            # Check version
            proc = await asyncio.create_subprocess_exec(
                self.cli_path, "--version",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=5.0)
            elapsed = (time.time() - start_time) * 1000
            
            if proc.returncode == 0:
                return ProviderHealth(
                    status="HEALTHY",
                    latency_ms=round(elapsed, 2),
                    message=f"Antigravity CLI operational ({stdout.decode().strip()})",
                    provider_name=self.name,
                    capabilities=["text-generation", "structured-json"]
                )
            else:
                return ProviderHealth(
                    status="DEGRADED",
                    latency_ms=round(elapsed, 2),
                    message=f"CLI returned error: {stderr.decode().strip()}",
                    provider_name=self.name,
                    capabilities=[]
                )
        except Exception as e:
            return ProviderHealth(
                status="DEGRADED",
                latency_ms=(time.time() - start_time) * 1000,
                message=f"Health check failed: {str(e)}",
                provider_name=self.name,
                capabilities=[]
            )

    async def generate(self, prompt: str, system_prompt: Optional[str] = None, options: Optional[Dict[str, Any]] = None) -> LLMResponse:
        options = options or {}
        model = options.get("model", "default")
        start_time = time.time()

        if not self._is_available:
            raise RuntimeError(f"Antigravity CLI executable '{self.cli_path}' is not installed or available in PATH.")

        cmd = [self.cli_path, "run"]
        if model and model != "default":
            cmd.extend(["--model", model])
        
        # Combine system prompt with prompt cleanly
        full_prompt = f"{system_prompt}\n\n{prompt}" if system_prompt else prompt
        cmd.extend(["--prompt", full_prompt])

        try:
            proc = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=options.get("timeout", 60.0))
            elapsed = (time.time() - start_time) * 1000

            if proc.returncode != 0:
                err_msg = stderr.decode(errors="replace")
                logger.error(f"Antigravity CLI exited with code {proc.returncode}: {err_msg}")
                raise RuntimeError(f"CLI Error: {err_msg}")

            output_text = stdout.decode(errors="replace").strip()
            
            # Attempt to parse structured data if JSON is enclosed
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
                provider=self.name,
                model=model,
                tokens_used=len(output_text.split()),
                latency_ms=round(elapsed, 2)
            )
        except asyncio.TimeoutError:
            logger.error("Antigravity CLI execution timed out")
            raise TimeoutError("Antigravity CLI request timed out")
        except Exception as e:
            logger.error(f"Error during Antigravity CLI execution: {e}")
            raise
