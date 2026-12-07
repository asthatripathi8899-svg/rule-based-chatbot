"""Core engine of the rule-based chatbot.

Pipeline for every message:
    1. Intent matching with regular expressions (rules from intents.json)
    2. Knowledge-base lookup (exact key, then fuzzy match for typos)
    3. Fallback response
Every turn is stored in the conversation history.
"""
from __future__ import annotations

import difflib
import json
import random
import re
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Optional

DATA_DIR = Path(__file__).parent / "data"

QUESTION_PREFIX = re.compile(
    r"^(?:please\s+)?(?:what\s+is|what\s+are|what's|whats|define|explain|tell\s+me\s+about|"
    r"who\s+is|describe|meaning\s+of)\s+(?:an?\s+|the\s+)?",
    re.I,
)


@dataclass
class Turn:
    """One message in the conversation."""
    time: str
    speaker: str
    text: str
    intent: Optional[str] = None


class RuleBasedChatbot:
    """Pattern-matching chatbot with intents, a knowledge base and history."""

    def __init__(self, intents_path=None, kb_path=None, seed=None, name="SynBot"):
        self.name = name
        self.rng = random.Random(seed)
        self.history: list[Turn] = []
        self.ended = False
        intents_path = Path(intents_path or DATA_DIR / "intents.json")
        kb_path = Path(kb_path or DATA_DIR / "knowledge_base.json")
        with open(intents_path, encoding="utf-8") as f:
            cfg = json.load(f)
        self.fallback = cfg["fallback"]
        self.intents = [
            {
                "name": i["name"],
                "regexes": [re.compile(p, re.I) for p in i["patterns"]],
                "responses": i["responses"],
                "ends": i.get("ends_conversation", False),
            }
            for i in cfg["intents"]
        ]
        with open(kb_path, encoding="utf-8") as f:
            self.kb = json.load(f)

    # ---- matching -------------------------------------------------
    def match_intent(self, text: str):
        for intent in self.intents:
            if any(rx.search(text) for rx in intent["regexes"]):
                return intent
        return None

    @staticmethod
    def _clean_topic(text: str) -> str:
        topic = QUESTION_PREFIX.sub("", text.strip())
        topic = re.sub(r"[?.!,]+$", "", topic).lower().strip()
        return re.sub(r"[-_]", " ", topic)

    def lookup_knowledge(self, text: str) -> Optional[str]:
        topic = self._clean_topic(text)
        if not topic:
            return None
        if topic in self.kb:                       # exact key
            return self.kb[topic]
        for key, answer in self.kb.items():        # key mentioned inside sentence
            if re.search(rf"(?<!\w){re.escape(key)}(?!\w)", topic):
                return answer
        close = difflib.get_close_matches(topic, self.kb.keys(), n=1, cutoff=0.82)
        return self.kb[close[0]] if close else None   # typo tolerant

    # ---- response -------------------------------------------------
    def _dynamic(self, reply: str) -> str:
        now = datetime.now()
        if reply == "__TIME__":
            return "The current time is " + now.strftime("%I:%M %p") + "."
        if reply == "__DATE__":
            return "Today is " + now.strftime("%A, %d %B %Y") + "."
        return reply

    def respond(self, text: str) -> str:
        text = text.strip()
        self._log("User", text)
        intent = self.match_intent(text)
        if intent:
            reply = self._dynamic(self.rng.choice(intent["responses"]))
            self.ended = intent["ends"]
            label = intent["name"]
        else:
            answer = self.lookup_knowledge(text)
            reply, label = (answer, "knowledge") if answer else (self.rng.choice(self.fallback), "fallback")
        self._log("Bot", reply, label)
        return reply

    # ---- history --------------------------------------------------
    def _log(self, speaker, text, intent=None):
        self.history.append(Turn(datetime.now().strftime("%H:%M:%S"), speaker, text, intent))

    def format_history(self) -> str:
        if not self.history:
            return "(no messages yet)"
        return "\n".join(f"[{t.time}] {t.speaker}: {t.text}" for t in self.history)

    def save_history(self, directory="logs") -> Path:
        directory = Path(directory)
        directory.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        txt = directory / f"chat_{stamp}.txt"
        txt.write_text(self.format_history() + "\n", encoding="utf-8")
        js = directory / f"chat_{stamp}.json"
        js.write_text(json.dumps([t.__dict__ for t in self.history], indent=2, ensure_ascii=False), encoding="utf-8")
        return txt
