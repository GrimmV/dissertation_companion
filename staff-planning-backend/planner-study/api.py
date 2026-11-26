import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).with_name(".env"))
os.environ.setdefault("STAFF_CACHE_ONLY", "1")

from flask import Flask, request, jsonify, make_response
from get_recommendations import get_recommendations, prepare_output
from optimize.utils.caching import SavedPlanMissing
from calculate_diff import calculate_diff
from cors_handling import _build_cors_preflight_response, _corsify_actual_response
from evaluate_diff import evaluate_diff
app = Flask(__name__)


@app.errorhandler(FileNotFoundError)
def missing_input(error):
    return _corsify_actual_response(make_response(jsonify({'error': str(error)}), 404))

@app.route('/recommendations', methods=['POST', 'OPTIONS'])
def recommendations():
    if request.method == 'OPTIONS':
        return _build_cors_preflight_response()
    try:
        data = request.get_json() or {}
        
        unavailable_clients = data.get("unavailable_clients", None)
        unavailable_mas = data.get("unavailable_mas", None)
        
        result = get_recommendations(unavailable_clients, unavailable_mas)
        return _corsify_actual_response(jsonify(prepare_output(result)))
            
    except SavedPlanMissing as e:
        if unavailable_mas and unavailable_clients:
            return _corsify_actual_response(make_response('', 204))
        return missing_input(e)
    except FileNotFoundError as e:
        return missing_input(e)
    except Exception as e:
        return _corsify_actual_response(make_response(jsonify({"error": str(e)}), 500))

@app.route('/retrieve_diff', methods=['POST', 'OPTIONS'])
def calculate_diff_endpoint():
    if request.method == 'OPTIONS':
        return _build_cors_preflight_response()
    
    data = request.get_json() or {}
    
    add_client = data.get('add_client', None)
    add_ma = data.get('add_ma', None)
    if add_client is None or add_ma is None:
        return _corsify_actual_response(make_response(jsonify({"error": "add_client and add_ma are required"}), 400))
    unavailable_clients = data.get('unavailable_clients', None)
    unavailable_mas = data.get('unavailable_mas', None)
    
    result, new_mas = calculate_diff(add_client=add_client, add_ma=add_ma, unavailable_clients=unavailable_clients, unavailable_mas=unavailable_mas)
    assessment = evaluate_diff(result, new_mas)
    
    result["assessment"] = assessment
    
    return _corsify_actual_response(jsonify(result))


@app.route("/api/v1/chat", methods=["POST", "OPTIONS"])
def chat_completion():
    if request.method == "OPTIONS":
        return _build_cors_preflight_response()
    if os.environ.get("STAFF_ENABLE_CHAT") != "1":
        return _corsify_actual_response(make_response(jsonify({
            "error": "Der Live-Chat ist für diese lokale Sitzung deaktiviert."
        }), 503))
    prompt = (request.get_json() or {}).get("prompt")
    if not isinstance(prompt, str) or not prompt.strip():
        return _corsify_actual_response(make_response(jsonify({"error": "Bitte eine Frage eingeben."}), 400))
    if not all(os.environ.get(key) for key in ("OPENAI_BASE_URL", "OPENAI_API_KEY", "MODEL_NAME")):
        return _corsify_actual_response(make_response(jsonify({"error": "Der Modelldienst für den Chat ist nicht konfiguriert."}), 503))
    from chat import chat
    try:
        return _corsify_actual_response(jsonify({"response": chat(prompt)}))
    except Exception:
        return _corsify_actual_response(make_response(jsonify({"error": "Der Modelldienst konnte die Frage nicht beantworten."}), 502))

@app.route("/")
def health():
    return {"status": "ok"}

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=int(os.environ.get('PORT', '8080')))
