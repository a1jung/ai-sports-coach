from flask import Flask, render_template, request, jsonify
import os
import json
from dotenv import load_dotenv
import requests

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

app = Flask(__name__)

def load_local_knowledge():
    knowledge = {}

    # 스포츠 폴더 목록
    sports_folders = ["IceHockey"]

    for sport in sports_folders:
        folder_path = os.path.join(sport)
        if os.path.isdir(folder_path):
            knowledge[sport] = {}
            for file in os.listdir(folder_path):
                if file.endswith(".json"):
                    with open(os.path.join(folder_path, file), "r", encoding="utf-8") as f:
                        knowledge[sport][file.replace(".json", "")] = json.load(f)

    # 피트니스 지식
    if os.path.exists("fitness_knowledge.json"):
        with open("fitness_knowledge.json", "r", encoding="utf-8") as f:
            knowledge["fitness"] = json.load(f)

    return knowledge


def ask_openai(question):
    url = "https://api.openai.com/v1/chat/completions"
    headers = {"Authorization": f"Bearer {OPENAI_API_KEY}"}
    payload = {
        "model": "gpt-4o-mini",
        "messages": [
            {"role": "system", "content": "You are an AI sports coach."},
            {"role": "user", "content": question},
        ]
    }
    response = requests.post(url, json=payload, headers=headers)
    return response.json()["choices"][0]["message"]["content"]


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/ask", methods=["POST"])
def ask():
    data = request.get_json()
    if not data:
        return jsonify({"answer": "ERROR: JSON 형식이 아닙니다."})

    user_question = data.get("question", "")
    knowledge = load_local_knowledge()

    # 1) JSON 지식 검색
    for sport, categories in knowledge.items():
        for category, content in categories.items():
            if isinstance(content, dict):
                for key, value in content.items():
                    if key.lower() in user_question.lower():
                        return jsonify({"answer": value})

    # 2) 없으면 OpenAI 사용
    ai_answer = ask_openai(user_question)
    return jsonify({"answer": ai_answer})


if __name__ == "__main__":
    app.run(debug=True)
