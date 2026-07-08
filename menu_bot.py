

import csv
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI()   # reads OPENAI_API_KEY from the environment


def load_menu(path="menu.csv"):
    """1) LOAD — read every dish row from the CSV into a list of dicts."""
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def row_to_text(row):
    """Turn one CSV row into a readable line for the model."""
    diet = "vegetarian" if row["veg"] == "yes" else "non-vegetarian"
    allergens = "none" if row["allergens"] == "none" else row["allergens"]
    return (f"{row['dish']} ({row['category']}) - Rs.{row['price']}, {diet}, "
            f"spice: {row['spicy']}, ingredients: {row['ingredients']}, "
            f"allergens: {allergens}")


def retrieve(question, menu, top_k=8):
    """
    2) RETRIEVE — find the dishes relevant to the question.

    For a SMALL menu like this (15 dishes), the most reliable approach is to
    give the model the whole menu so it can filter accurately by price, diet,
    allergens, etc. Keyword retrieval shines on LARGE knowledge bases where you
    can't send everything — so we show that path too, then fall back to the
    full menu to guarantee correct filtering in the demo.
    """
    # For a menu this small, just return everything — cheap and always correct.
    if len(menu) <= 30:
        return menu

    # (For a LARGE menu, you'd retrieve only the relevant rows like this:)
    stop = {"the", "a", "an", "is", "are", "do", "you", "have", "any", "what",
            "whats", "under", "over", "me", "i", "want", "for", "with", "and",
            "or", "of", "to", "can", "please", "some", "show", "give", "list"}
    q_words = {w.strip("?.,").lower() for w in question.split()} - stop
    scored = []
    for row in menu:
        text = row_to_text(row).lower()
        overlap = sum(1 for w in q_words if w and w in text)
        scored.append((overlap, row))
    scored.sort(key=lambda pair: pair[0], reverse=True)
    hits = [row for score, row in scored if score > 0][:top_k]
    return hits if hits else menu


def answer(question, menu):
    hits = retrieve(question, menu)

    # 3) AUGMENT — build the menu context from retrieved dishes
    context = "\n".join(row_to_text(r) for r in hits)

    system = (
        "You are a friendly restaurant menu assistant. Answer using ONLY the "
        "menu items in the context. Never invent dishes, prices, or ingredients. "
        "If nothing on the menu fits, say so politely. Prices are in Indian "
        "Rupees (Rs.). Be concise and helpful."
    )

    # 4) ANSWER — GPT replies, grounded in the menu
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        temperature=0.2,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": f"Menu:\n{context}\n\nCustomer: {question}"},
        ],
    )
    return response.choices[0].message.content.strip()


if __name__ == "__main__":
    menu = load_menu()
    print(f"🍽️  Restaurant Menu Bot — {len(menu)} dishes loaded (type 'quit' to exit)\n")
    print("Try:  What's vegetarian under 200?")
    print("      Any desserts without dairy?")
    print("      Recommend a spicy chicken starter")
    print("      Do you have pizza?   <- not on the menu\n")

    while True:
        q = input("You: ").strip()
        if q.lower() in ("quit", "exit", ""):
            print("Thanks for visiting! 👋")
            break
        try:
            print(f"Bot: {answer(q, menu)}\n")
        except Exception as e:
            print(f"Bot: (error — check your key/network: {e})\n")
