import unittest

from agent import extract_final_text, run_agent


class Message:
    def __init__(self, content):
        self.content = content


class FakeAgent:
    def __init__(self, result):
        self.result = result
        self.payload = None

    def invoke(self, payload):
        self.payload = payload
        return self.result


class AgentTests(unittest.TestCase):
    def test_extracts_plain_text(self):
        result = {"messages": [Message("  Start with issue #12.  ")]}
        self.assertEqual("Start with issue #12.", extract_final_text(result))

    def test_extracts_structured_text_blocks(self):
        result = {"messages": [Message([{"type": "text", "text": "First"}, {"text": "Second"}])]}
        self.assertEqual("First\nSecond", extract_final_text(result))

    def test_rejects_an_empty_agent_result(self):
        with self.assertRaises(RuntimeError):
            extract_final_text({"messages": []})

    def test_run_agent_normalizes_repository_and_builds_message(self):
        fake_agent = FakeAgent({"messages": [Message("Recommendation")]})

        output = run_agent("https://github.com/acme/demo", agent=fake_agent)

        self.assertEqual("Recommendation", output)
        content = fake_agent.payload["messages"][0]["content"]
        self.assertIn("acme/demo", content)


if __name__ == "__main__":
    unittest.main()
