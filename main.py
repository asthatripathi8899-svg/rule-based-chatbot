"""Console interface for the rule-based chatbot.

Run:   python main.py            (interactive)
       python main.py --demo     (scripted demo conversation)
"""
import argparse

from chatbot import RuleBasedChatbot

BANNER = """==============================================
  SynBot - Simple Rule-Based Chatbot
  Commands: /history  /clear  /help  /exit
=============================================="""

DEMO_INPUTS = [
    "Hello", "How are you?", "What can you do?", "What is machine learning?",
    "explain neural networks", "tell me about A*", "what is regex", "whats NLP",
    "what is machien learning", "tell me a joke", "what time is it",
    "what is quantum gravity", "thanks", "bye",
]


def run(bot: RuleBasedChatbot, scripted=None, log_dir="logs"):
    print(BANNER)
    print(f"{bot.name}: Hello! Ask me about AI or just say hi.")
    feed = iter(scripted) if scripted is not None else None
    while not bot.ended:
        try:
            user = next(feed) if feed else input("You: ")
        except (StopIteration, EOFError, KeyboardInterrupt):
            print()
            break
        if feed:
            print("You:", user)
        cmd = user.strip().lower()
        if not cmd:
            continue
        if cmd == "/exit":
            break
        if cmd == "/history":
            print(bot.format_history()); continue
        if cmd == "/clear":
            bot.history.clear(); print("History cleared."); continue
        if cmd == "/help":
            user = "help"
        print(f"{bot.name}:", bot.respond(user))
    path = bot.save_history(log_dir)
    print(f"\n[Conversation saved to {path}]")


def main():
    parser = argparse.ArgumentParser(description="Simple rule-based chatbot")
    parser.add_argument("--demo", action="store_true", help="run a scripted demo")
    parser.add_argument("--log-dir", default="logs", help="folder for conversation logs")
    args = parser.parse_args()
    bot = RuleBasedChatbot(seed=1 if args.demo else None)
    run(bot, DEMO_INPUTS if args.demo else None, args.log_dir)


if __name__ == "__main__":
    main()
