import hashlib
import os
import json

CACHE_DIR = os.environ.get("STAFF_PLAN_CACHE") or "cache"

class SavedPlanMissing(FileNotFoundError):
    """No saved plan for the requested assignment state."""

def cache_path(unique_settings: str) -> str:
    digest = hashlib.sha256(unique_settings.encode()).hexdigest()
    return os.path.join(CACHE_DIR, f"{digest}.json")


def cache_result(unique_settings: str, result: dict) -> None:
    """Cache the result of the optimization for the given unique settings."""
    
    
    os.makedirs(CACHE_DIR, exist_ok=True)
        
    with open(cache_path(unique_settings), "w") as f:
        json.dump(result, f)
        
        
def retrieve_cached_result(unique_settings: str) -> dict | None:
    """Retrieve the cached result for the given unique settings."""
    
    
    try:
        with open(cache_path(unique_settings), "r") as f:
            return json.load(f)
    except FileNotFoundError as exc:
        if os.environ.get("STAFF_CACHE_ONLY") == "1":
            raise SavedPlanMissing("No matching saved plan in the configured cache.") from exc
        return None
    except json.JSONDecodeError:
        if os.environ.get("STAFF_CACHE_ONLY") == "1":
            raise
        return None
