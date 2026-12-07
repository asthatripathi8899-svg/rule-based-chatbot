import tempfile
import unittest
from pathlib import Path

from chatbot import RuleBasedChatbot


class ChatbotTests(unittest.TestCase):
    def setUp(self):
        self.bot = RuleBasedChatbot(seed=0)

    def test_greeting(self):
        self.assertIn(self.bot.match_intent("Hello there")["name"], {"greeting"})

    def test_help_intent(self):
        self.assertEqual(self.bot.match_intent("what can you do")["name"], "help")

    def test_small_talk(self):
        self.assertEqual(self.bot.match_intent("how are you?")["name"], "how_are_you")

    def test_knowledge_exact(self):
        self.assertIn("subset of AI", self.bot.respond("What is machine learning?"))

    def test_knowledge_sentence(self):
        self.assertIn("A*", self.bot.respond("tell me about A*"))

    def test_knowledge_typo(self):
        self.assertIn("subset of AI", self.bot.respond("what is machien learning"))

    def test_fallback(self):
        self.assertIn(self.bot.respond("what is quantum gravity"), self.bot.fallback)

    def test_farewell_ends(self):
        self.bot.respond("bye")
        self.assertTrue(self.bot.ended)

    def test_time_reply(self):
        self.assertTrue(self.bot.respond("what time is it").startswith("The current time"))

    def test_history_logged_and_saved(self):
        self.bot.respond("hi"); self.bot.respond("thanks")
        self.assertEqual(len(self.bot.history), 4)
        with tempfile.TemporaryDirectory() as d:
            path = self.bot.save_history(d)
            self.assertTrue(Path(path).read_text().count("User:") == 2)


if __name__ == "__main__":
    unittest.main()
