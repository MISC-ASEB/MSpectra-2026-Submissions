from flask import Blueprint, jsonify, request
from services.interview_engine import get_questions, evaluate, followup

interview_bp = Blueprint("interview", __name__)

@interview_bp.route("/api/start", methods=["POST"])
def start():
    data = request.json
    jd = data.get("jd")

    if not jd:
        return jsonify({"error": "Missing JD"}), 400

    questions = get_questions(jd)

    if not questions:
        return jsonify({"error": "AI failed"}), 500

    return jsonify({"questions": questions})

@interview_bp.route("/api/followup", methods=["POST"])
def followup_question():
    data = request.json
    q = data.get("question")
    a = data.get("answer")
    w = data.get("weaknesses")

    question = followup(q, a, w)

    return jsonify({"followup": question})

@interview_bp.route("/api/evaluate", methods=["POST"])
def evaluate_answer():
    data = request.json
    q = data.get("question")
    ans = data.get("answer")

    if not q or not ans:
        return jsonify({"error": "Missing data"}), 400

    result = evaluate(q, ans)

    if not result:
        return jsonify({"error": "Evaluation failed"}), 500

    return jsonify(result)