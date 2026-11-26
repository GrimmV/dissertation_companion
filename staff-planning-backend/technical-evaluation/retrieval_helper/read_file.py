import json

# Read file
def read_file(filename: str) -> dict | None:
    try:
        with open(f'data/{filename}.json', encoding='utf-8-sig') as openfile:
        
            # Reading from json file
            output = json.load(openfile)
        return output
    except (PermissionError, FileNotFoundError):
        return None
    
    