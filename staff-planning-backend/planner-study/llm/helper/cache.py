import hashlib
import os
import json

CACHE_DIR = os.environ.get("STAFF_ASSESSMENT_CACHE") or "cache_llm"

def cache_result(input: str, result: dict) -> None:
    """Cache the result of the LLM call for the given input."""
    
    hash_object = hashlib.sha256(input.encode())
    hex_dig = hash_object.hexdigest()
    
    os.makedirs(CACHE_DIR, exist_ok=True)
        
    with open(os.path.join(CACHE_DIR, f"{hex_dig}.json"), "w") as f:
        json.dump(result, f)
        
        
def retrieve_cached_result(input: str) -> dict | None:
    """Retrieve the cached result for the given input."""
    
    hash_object = hashlib.sha256(input.encode())
    hex_dig = hash_object.hexdigest()
    
    try:
        with open(os.path.join(CACHE_DIR, f"{hex_dig}.json"), "r") as f:
            return json.load(f)
    except (json.JSONDecodeError, FileNotFoundError) as exc:
        if os.environ.get("STAFF_CACHE_ONLY") == "1":
            raise FileNotFoundError("No matching saved assessment in the configured cache.") from exc
        return None