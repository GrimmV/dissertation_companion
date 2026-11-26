import json
import os
from pathlib import Path

# Read file
def read_file(filename: str) -> dict | None:
    try:
        with (Path(os.environ.get('STAFF_DATA_DIR') or 'data') / f'{filename}.json').open(encoding='utf-8-sig') as openfile:
        
            # Reading from json file
            output = json.load(openfile)
        return output
    except (PermissionError, FileNotFoundError):
        return None
    
    