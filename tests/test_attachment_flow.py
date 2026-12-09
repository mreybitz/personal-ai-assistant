"""Exercise file submissions and retry/error history without real API calls."""

from contextlib import ExitStack
from html.parser import HTMLParser
import os
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import httpx
import openai
from streamlit.testing.v1 import AppTest


APP = Path(__file__).resolve().parents[1] / "streamlit_app.py"
SOURCE = b'temperature = 32\nprint("Freezing")\n'


def value(text="Explain this", source=SOURCE):
    file = SimpleNamespace(name="temperature.py", getvalue=lambda: source)
    return SimpleNamespace(text=text, files=[file])


class AttachmentFlowTests(unittest.TestCase):
    def setUp(self):
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)
        self.stack.enter_context(patch.dict(os.environ, {
            "LLM_API_KEY": "test-only",
            "LLM_BASE_URL": "https://api.openai.com/v1",
            "LLM_MODEL": "gpt-4.1-mini",
        }))
        factory = self.stack.enter_context(patch("openai.OpenAI"))
        self.api = factory.return_value.chat.completions.create
        self.api.return_value = SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content="Test explanation."))]
        )
        self.input = self.stack.enter_context(patch("streamlit.chat_input", return_value=None))
        self.app = AppTest.from_file(str(APP)).run()
        self.assertFalse(self.app.exception)

    def submit(self, submission):
        self.input.side_effect = [submission, None]
        self.app.run()
        self.input.side_effect = None
        self.input.return_value = None
        self.assertFalse(self.app.exception)

    def test_file_contents_reach_api_and_remain_in_follow_up_history(self):
        self.submit(value())
        self.assertEqual(len(self.app.session_state.messages), 2)
        sent = self.api.call_args.kwargs["messages"][-1]
        self.assertEqual(set(sent), {"role", "content"})
        self.assertEqual(sent["role"], "user")
        self.assertIn(SOURCE.decode(), sent["content"])
        self.assertEqual(self.app.expander[0].label, "📎 temperature.py")
        self.submit(SimpleNamespace(text="And at 33?", files=[]))
        self.assertEqual(len(self.app.session_state.messages), 4)
        sent_history = self.api.call_args.kwargs["messages"]
        self.assertIn(SOURCE.decode(), sent_history[1]["content"])
        self.assertEqual(sent_history[-1], {"role": "user", "content": "And at 33?"})
        self.assertEqual(list(self.app.session_state.code_attachments), [0])

    def test_file_only_submission_asks_for_an_explanation(self):
        self.submit(value(text=""))
        self.assertTrue(self.api.call_args.kwargs["messages"][-1]["content"].startswith("Explain the code in this file."))

    def test_question_with_an_attachment_keeps_its_line_breaks_and_indentation(self):
        question = 'Explain this:\n\n    Why does this print 32?\n  Keep the spacing.'
        self.submit(value(text=question))
        body = self.app.chat_message[0].get("html")[0].proto.body
        text = []
        parser = HTMLParser()
        parser.handle_data = text.append
        parser.feed(body)
        self.assertEqual(''.join(text), question)

    def test_unfenced_reply_uses_the_attached_files_language(self):
        self.api.return_value.choices[0].message.content = '## Line Explanations\n// Print one\nconsole.log(1);'
        file = SimpleNamespace(name="example.js", getvalue=lambda: b"console.log(1);")
        self.submit(SimpleNamespace(text="Explain this", files=[file]))
        answer = self.app.chat_message[1].code[0]
        self.assertEqual(answer.value, '// Print one\nconsole.log(1);')
        self.assertEqual(answer.proto.language, 'javascript')

    def test_retry_keeps_the_attached_question(self):
        self.submit(value())
        self.app.run()
        self.app.button[0].click().run()
        self.assertFalse(self.app.exception)
        self.assertEqual(len(self.app.session_state.messages), 2)
        self.assertEqual(self.api.call_count, 2)
        self.assertIn(SOURCE.decode(), self.api.call_args.kwargs["messages"][-1]["content"])
        self.assertIn(0, self.app.session_state.code_attachments)

    def test_api_error_rolls_back_both_question_and_attachment_metadata(self):
        self.api.side_effect = openai.APIError(
            "Test outage", request=httpx.Request("POST", "https://example.invalid"), body=None
        )
        self.submit(value())
        self.assertEqual(self.app.session_state.messages, [])
        self.assertEqual(self.app.session_state.code_attachments, {})
        self.assertEqual(len(self.app.error), 1)

    def test_invalid_file_is_not_sent(self):
        self.submit(value(source=b"binary\x00data"))
        self.api.assert_not_called()
        self.assertEqual(self.app.session_state.messages, [])
        self.assertEqual(self.app.session_state.code_attachments, {})
        self.assertEqual(len(self.app.error), 1)


if __name__ == "__main__":
    unittest.main()
