import csv
import json
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI()

# --------------------------------------------------
# Load Menu
# --------------------------------------------------
def load_menu(path="menu.csv"):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


MENU = load_menu()

# --------------------------------------------------
# TOOL 1 : Search Menu
# --------------------------------------------------
def search_menu(query):

    query = query.lower()

    results = []

    for item in MENU:

        score = 0

        searchable = " ".join(item.values()).lower()

        for word in query.split():
            if word in searchable:
                score += 1

        # vegetarian filter
        if "vegetarian" in query or "veg" in query:
            if item["veg"] != "yes":
                continue

        if "non vegetarian" in query or "non-veg" in query:
            if item["veg"] != "no":
                continue

        # under price
        words = query.split()
        if "under" in words:
            try:
                idx = words.index("under")
                budget = int(words[idx + 1])

                if int(item["price"]) > budget:
                    continue
            except:
                pass

        if score > 0:
            results.append((score, item))

    results.sort(key=lambda x: x[0], reverse=True)

    return [x[1] for x in results]


# --------------------------------------------------
# TOOL 2 : Dish Details
# --------------------------------------------------
def get_dish_details(dish):

    for item in MENU:

        if item["dish"].lower() == dish.lower():
            return item

    return {"error": "Dish not found"}


# --------------------------------------------------
# TOOL 3 : Bill Calculator
# --------------------------------------------------
def calculate_bill(items):

    total = 0

    found = []

    not_found = []

    for dish in items:

        matched = False

        for row in MENU:

            if row["dish"].lower() == dish.lower():
                total += int(row["price"])
                found.append(row)
                matched = True
                break

        if not matched:
            not_found.append(dish)

    return {
        "items": found,
        "not_found": not_found,
        "total": total
    }


# --------------------------------------------------
# Tools Definition
# --------------------------------------------------

tools = [

    {
        "type": "function",
        "function": {
            "name": "search_menu",
            "description": "Search dishes from the restaurant menu.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string"
                    }
                },
                "required": ["query"]
            }
        }
    },

    {
        "type": "function",
        "function": {
            "name": "get_dish_details",
            "description": "Get complete details of a dish.",
            "parameters": {
                "type": "object",
                "properties": {
                    "dish": {
                        "type": "string"
                    }
                },
                "required": ["dish"]
            }
        }
    },

    {
        "type": "function",
        "function": {
            "name": "calculate_bill",
            "description": "Calculate restaurant bill.",
            "parameters": {
                "type": "object",
                "properties": {
                    "items": {
                        "type": "array",
                        "items": {
                            "type": "string"
                        }
                    }
                },
                "required": ["items"]
            }
        }
    }

]

# --------------------------------------------------
# Agent
# --------------------------------------------------
def ask(question):

    messages = [

        {
            "role": "system",
            "content":
            """You are a restaurant assistant.

Use tools whenever needed.

Examples:

If customer asks
- menu
- vegetarian
- desserts
- starters
- beverages
- dishes under budget
- allergens
- spicy food

Call search_menu()

If customer asks about one dish

Call get_dish_details()

If customer asks for total bill

Call calculate_bill()

Always answer politely."""
        },

        {
            "role": "user",
            "content": question
        }

    ]

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        tools=tools,
        tool_choice="auto"
    )

    message = response.choices[0].message

    if not message.tool_calls:
        return message.content

    messages.append(message)

    for tool_call in message.tool_calls:

        name = tool_call.function.name

        args = json.loads(tool_call.function.arguments)

        if name == "search_menu":
            result = search_menu(args["query"])

        elif name == "get_dish_details":
            result = get_dish_details(args["dish"])

        elif name == "calculate_bill":
            result = calculate_bill(args["items"])

        else:
            result = {"error": "Unknown tool"}

        messages.append(
            {
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result)
            }
        )

    final = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages
    )

    return final.choices[0].message.content


# --------------------------------------------------
# Main
# --------------------------------------------------

if __name__ == "__main__":

    print("=" * 50)
    print("🍽 Restaurant AI Agent")
    print("=" * 50)

    print("\nExample Questions\n")

    print("• Show vegetarian dishes")
    print("• Show dishes under 200")
    print("• Recommend a spicy starter")
    print("• What is Paneer Tikka?")
    print("• Calculate bill for Veg Biryani and Gulab Jamun")
    print("• Which dishes contain dairy?")
    print("• Show Chinese dishes")
    print("• Recommend a dessert")
    print()

    while True:

        q = input("You : ")

        if q.lower() in ["quit", "exit"]:
            break

        try:
            ans = ask(q)
            print("\nBot :", ans)
            print()

        except Exception as e:
            print(e)