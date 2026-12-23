"""Provider boundary. Only the explicitly labeled mock receives reference answers."""
import base64
import hashlib
import httpx
from app.core.config import settings,DATA_DIR

class MockProvider:
    def evaluate(self, image, question, *, reference=None, seed=0):
        # Deterministic demonstration with deliberately incorrect responses.
        n=int(hashlib.sha256(f"{seed}:{question}".encode()).hexdigest()[:8],16)
        return (reference if n%4 else "Mock incorrect answer"), {}

class OpenAIProvider:
    def evaluate(self,image,question,*,reference=None):
        if not settings.openai_api_key:
            raise ValueError("Live evaluation requires OPENAI_API_KEY in .env.")
        data=base64.b64encode(image.read_bytes()).decode()
        prompt=("Answer the question using the floor plan. Return only the answer. "
                "For a route return a JSON array of node labels. Question: "+question)
        payload={"model":settings.openai_vision_model,"messages":[{"role":"user","content":[
            {"type":"text","text":prompt},{"type":"image_url","image_url":{"url":"data:image/png;base64,"+data}}]}],
            "temperature":0}
        with httpx.Client(timeout=90) as client:
            r=client.post("https://api.openai.com/v1/chat/completions",headers={"Authorization":"Bearer "+settings.openai_api_key},json=payload)
            r.raise_for_status(); body=r.json()
        return body["choices"][0]["message"]["content"],body.get("usage",{})

def provider_for(name):
    if name=="mock": return MockProvider()
    if name=="openai": return OpenAIProvider()
    raise ValueError("Unknown provider")

