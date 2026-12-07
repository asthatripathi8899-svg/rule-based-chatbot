# Simple Rule-Based Chatbot (SynBot)

A console chatbot built in pure Python using **pattern matching (regular expressions)**.
Developed as **Project 1 – Simple Rule-Based Chatbot** during the SYNTECXHUB Virtual
Artificial Intelligence Internship.

## Features

| Requirement | How it is done |
|---|---|
| Pattern matching | Regex rules for every intent in `chatbot/data/intents.json` |
| Intents (greeting, help, small talk) | 11 intents: greeting, how_are_you, name, help, thanks, joke, time, date, age, creator, farewell |
| Small knowledge base | 20 AI topics in `chatbot/data/knowledge_base.json`, with fuzzy matching for typos |
| Interactive via console | `python main.py` with commands `/history`, `/clear`, `/help`, `/exit` |
| Log conversation history | Every chat is saved to `logs/chat_<timestamp>.txt` and `.json` |

## Project structure

```
rule-based-chatbot/
├── main.py                    # console interface
├── chatbot/
│   ├── __init__.py
│   ├── bot.py                 # RuleBasedChatbot engine
│   └── data/
│       ├── intents.json       # intent patterns + responses
│       └── knowledge_base.json
├── tests/test_bot.py          # unit tests
├── docs/sample_conversation.txt
├── logs/                      # saved conversations (git-ignored)
├── requirements.txt
└── LICENSE
```

## How it works

```
User message ──► Intent match (regex) ──► found? ──► random scripted reply
                        │ no
                        ▼
              Knowledge-base lookup (exact → keyword → fuzzy) ──► answer
                        │ no
                        ▼
                  Fallback reply
```

Every turn (user and bot) is appended to the history and written to `logs/` on exit.

## Run it

Requires Python 3.9+. No installation of packages is needed.

```bash
git clone https://github.com/<your-username>/rule-based-chatbot.git
cd rule-based-chatbot
python main.py            # interactive chat
python main.py --demo     # scripted demo conversation
```

## Run the tests

```bash
python -m unittest discover -s tests -v
```

## Sample conversation

```
You: What is machine learning?
SynBot: Machine Learning is a subset of AI in which systems learn patterns from data instead of being explicitly programmed.
You: what is machien learning
SynBot: Machine Learning is a subset of AI in which systems learn patterns from data instead of being explicitly programmed.
You: what is quantum gravity
SynBot: I don't know that yet. Could you rephrase?
```

More in [`docs/sample_conversation.txt`](docs/sample_conversation.txt).

## Extending the bot

* **New intent:** add an entry (name, regex `patterns`, `responses`) to `intents.json`.
* **New knowledge:** add `"topic": "answer"` to `knowledge_base.json`.
* No code changes are needed for either.

## Author

Aaradhya Tiwari – B.Tech CSE, Galgotias University

## License

MIT
