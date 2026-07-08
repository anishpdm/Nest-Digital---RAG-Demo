# Restaurant Bot

This project is a small restaurant menu assistant built around `menu.csv`.

It has two entry points:

- `app.py` runs a Flask web UI for chatting with the menu bot.
- `menu_bot.py` is a simple command-line demo that prints answers in the terminal.

## Features

- Answers questions using only items from `menu.csv`
- Supports menu filtering by dish type, ingredients, allergens, and spice level
- Includes a web interface and a terminal demo

## Requirements

- Python 3.10+
- An OpenAI API key

## Setup

Install dependencies:

```bash
pip install flask openai python-dotenv
```

Create a `.env` file in the project root:

```env
OPENAI_API_KEY=your-api-key-here
```

## Run the Web UI

Start the Flask app:

```bash
python app.py
```

Open the app in your browser at:

```text
http://localhost:5000
```

## Run the CLI Demo

Start the terminal version:

```bash
python menu_bot.py
```

You can ask things like:

- What's vegetarian under 200?
- Any desserts without dairy?
- Recommend a spicy chicken starter

## Project Files

- `app.py` - Flask web app and API endpoint
- `menu_bot.py` - terminal demo
- `menu.csv` - menu data
- `templates/index.html` - web UI template
