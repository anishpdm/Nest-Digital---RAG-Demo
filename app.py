"""
Flask web UI for the Restaurant Menu Bot (RAG over menu.csv, answered by GPT).

SETUP
  pip install flask openai python-dotenv
  Create a .env file with:  OPENAI_API_KEY=your-key-here

RUN
  python app.py
  then open  http://localhost:5000
"""

import csv
import os
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI()  # reads OPENAI_API_KEY from the environment

app = Flask(__name__)


def load_menu(path="menu.csv"):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


MENU = load_menu()


def row_to_text(row):
    diet = "vegetarian" if row["veg"] == "yes" else "non-vegetarian"
    allergens = "none" if row["allergens"] == "none" else row["allergens"]
    return (f"{row['dish']} ({row['category']}) - Rs.{row['price']}, {diet}, "
            f"spice: {row['spicy']}, ingredients: {row['ingredients']}, "
            f"allergens: {allergens}")


def answer(question):
    # Small menu -> give the model everything so it filters accurately.
    context = "\n".join(row_to_text(r) for r in MENU)
    system = (
        "You are a friendly restaurant menu assistant named Saffron. Answer "
        "using ONLY the menu items in the context. Never invent dishes, prices, "
        "or ingredients. If nothing on the menu fits, say so warmly. Prices are "
        "in Indian Rupees (Rs.). Be concise, friendly, and helpful."
    )
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        temperature=0.3,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": f"Menu:\n{context}\n\nCustomer: {question}"},
        ],
    )
    return response.choices[0].message.content.strip()


@app.route("/")
def home():
    return render_template("index.html", count=len(MENU))


@app.route("/ask", methods=["POST"])
def ask():
    question = (request.json or {}).get("question", "").strip()
    if not question:
        return jsonify({"error": "Please type a question."}), 400
    try:
        return jsonify({"reply": answer(question)})
    except Exception as e:
        return jsonify({"error": f"Something went wrong: {e}"}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)
