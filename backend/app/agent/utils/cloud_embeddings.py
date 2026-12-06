import httpx
import numpy as np
from typing import Iterable, Generator

class CloudflareDenseEmbedding:
    def __init__(
        self,
        account_id: str,
        api_token: str,
        model_name: str = "@cf/baai/bge-large-en-v1.5",
        batch_size: int = 50,
    ):
        self.url = f"https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/run/{model_name}"
        self.headers = {"Authorization": f"Bearer {api_token}"}
        self.batch_size = batch_size
        self.client = httpx.AsyncClient(headers=self.headers, timeout=20.0)

    async def embed(self, texts: Iterable[str]) -> list[np.ndarray]:
        text_list = list(texts)
        if not text_list:
            return []

        embeddings: list[np.ndarray] = []
        for i in range(0, len(text_list), self.batch_size):
            batch = text_list[i : i + self.batch_size]
            resp = await self.client.post(self.url, json={"text": batch})
            resp.raise_for_status()

            for raw_vec in resp.json()["result"]["data"]:
                vec = np.array(raw_vec, dtype=np.float32)
                norm = np.linalg.norm(vec)
                embeddings.append(vec / norm if norm > 0 else vec)

        return embeddings

    async def aclose(self) -> None:
        await self.client.aclose()