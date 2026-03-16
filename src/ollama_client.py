import aiohttp
from typing import Any


class OllamaClient:
    """Async client for the Ollama HTTP API."""

    def __init__(self, base_url: str = "http://localhost:11434") -> None:
        self.base_url = base_url.rstrip("/")
        self._session: aiohttp.ClientSession | None = None

    async def _get_session(self) -> aiohttp.ClientSession:
        """Get or create the aiohttp session."""
        if self._session is None or self._session.closed:
            self._session = aiohttp.ClientSession()
        return self._session

    async def close(self) -> None:
        """Close the underlying HTTP session."""
        if self._session and not self._session.closed:
            await self._session.close()
            self._session = None

    async def health_check(self) -> bool:
        """Check whether the Ollama server is reachable."""
        try:
            session = await self._get_session()
            async with session.get(self.base_url, timeout=aiohttp.ClientTimeout(total=5)) as resp:
                return resp.status == 200
        except (aiohttp.ClientError, OSError):
            return False

    async def list_models(self) -> list[dict[str, Any]]:
        """List all models available on the Ollama server.

        Returns a list of model dicts from the /api/tags endpoint.
        """
        session = await self._get_session()
        async with session.get(f"{self.base_url}/api/tags") as resp:
            resp.raise_for_status()
            data = await resp.json()
            return data.get("models", [])

    async def chat(
        self,
        model: str,
        messages: list[dict[str, str]],
    ) -> str:
        """Send a chat request (non-streaming) and return the assistant reply.

        Parameters
        ----------
        model:
            Name of the Ollama model to use.
        messages:
            List of message dicts with 'role' and 'content' keys.

        Returns
        -------
        str
            The assistant's response text.
        """
        session = await self._get_session()
        payload = {
            "model": model,
            "messages": messages,
            "stream": False,
        }
        async with session.post(
            f"{self.base_url}/api/chat",
            json=payload,
            timeout=aiohttp.ClientTimeout(total=120),
        ) as resp:
            resp.raise_for_status()
            data = await resp.json()
            return data.get("message", {}).get("content", "")

    async def generate(self, model: str, prompt: str) -> str:
        """Send a generate request (non-streaming) and return the response.

        Parameters
        ----------
        model:
            Name of the Ollama model to use.
        prompt:
            The prompt string.

        Returns
        -------
        str
            The generated text.
        """
        session = await self._get_session()
        payload = {
            "model": model,
            "prompt": prompt,
            "stream": False,
        }
        async with session.post(
            f"{self.base_url}/api/generate",
            json=payload,
            timeout=aiohttp.ClientTimeout(total=120),
        ) as resp:
            resp.raise_for_status()
            data = await resp.json()
            return data.get("response", "")

    async def show_model(self, name: str) -> dict[str, Any]:
        """Get detailed information about a specific model.

        Parameters
        ----------
        name:
            The model name.

        Returns
        -------
        dict
            Model details from the /api/show endpoint.
        """
        session = await self._get_session()
        payload = {"name": name}
        async with session.post(
            f"{self.base_url}/api/show",
            json=payload,
            timeout=aiohttp.ClientTimeout(total=10),
        ) as resp:
            resp.raise_for_status()
            return await resp.json()
