import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.agents.research_agent import (
    ResearchAgent,
    is_calculation,
    looks_like_followup,
    needs_web_search,
)


class TestResearchAgent(unittest.TestCase):

    def test_live_query_detection_heuristics(self):
        self.assertTrue(needs_web_search("Who won the latest FIFA World Cup?"))
        self.assertTrue(needs_web_search("What is the current price of Bitcoin?"))
        self.assertTrue(needs_web_search("Who is the current CEO of Microsoft?"))

    def test_static_query_detection_heuristics(self):
        self.assertFalse(needs_web_search("What is supervised learning?"))
        self.assertFalse(needs_web_search("What is the difference between REST and SOAP?"))
        self.assertFalse(needs_web_search("What is 25 * 18?"))

    def test_math_query_detection(self):
        self.assertTrue(is_calculation("What is 25 * 18?"))
        self.assertTrue(is_calculation("calculate 15 * 2400"))
        self.assertFalse(is_calculation("What is quantum computing?"))

    def test_followup_detection(self):
        self.assertFalse(looks_like_followup("What is Python?"))
        self.assertTrue(looks_like_followup("When did he become CEO?"))
        self.assertTrue(looks_like_followup("What did he study?"))
        self.assertTrue(looks_like_followup("Is he married?"))

    @patch("app.agents.research_agent.ChatGroq")
    def test_agent_initialization(self, mock_groq):
        agent = ResearchAgent()
        self.assertIsNotNone(agent)
        self.assertTrue(hasattr(agent, "run"))
        self.assertTrue(hasattr(agent, "_sanitize_response"))

    @patch("app.agents.research_agent.ChatGroq")
    def test_sanitization_removes_xml_tags(self, mock_groq):
        agent = ResearchAgent()
        raw = "<web_search>query</web_search>\nHere is the clean response."
        clean = agent._sanitize_response(raw)
        self.assertNotIn("<web_search>", clean)
        self.assertIn("Here is the clean response.", clean)


if __name__ == "__main__":
    unittest.main()
