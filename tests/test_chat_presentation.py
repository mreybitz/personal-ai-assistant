"""Check empty-chat lifecycle and explanation downloads without real API calls."""

from contextlib import ExitStack
import os
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from code_downloads import python_download


APP = Path(__file__).resolve().parents[1] / "streamlit_app.py"


class ChatPresentationTests(unittest.TestCase):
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
            choices=[SimpleNamespace(message=SimpleNamespace(content="A plain reply."))]
        )
        self.download = self.stack.enter_context(patch("streamlit.download_button", return_value=False))
        self.app = AppTest.from_file(str(APP)).run()
        self.assertFalse(self.app.exception)

    def html(self):
        return [element.proto.body for element in self.app.get("html")]

    def submit(self, reply):
        self.api.return_value.choices[0].message.content = reply
        self.app.chat_input[0].set_value("Explain this code").run()
        self.assertFalse(self.app.exception)

    def test_empty_icon_is_cleared_by_the_first_question_and_never_sent_to_api(self):
        self.assertTrue(any('class="grinch-empty-state"' in body for body in self.html()))
        self.assertEqual(len(self.app.chat_message), 0)
        self.assertEqual(self.app.session_state.messages, [])
        self.api.assert_not_called()
        self.download.assert_not_called()
        self.submit("A plain reply.")
        self.assertFalse(any('class="grinch-empty-state"' in body for body in self.html()))
        self.assertEqual(len(self.app.chat_message), 2)
        self.assertEqual([m["role"] for m in self.api.call_args.kwargs["messages"]], ["system", "user"])
        self.assertEqual(self.app.button[0].label, "Try again")
        self.download.assert_not_called()

    def test_code_download_is_python_with_explanation_comments_and_unicode(self):
        answer = 'It prints a snowman.\n\n```python\nprint("☃")\n```\n\nEven the Whos can read this.'
        self.submit(answer)
        options = self.download.call_args.kwargs
        self.assertEqual(options["data"].decode("utf-8"), python_download(answer))
        self.assertEqual(options["mime"], "text/x-python")
        self.assertEqual(options["file_name"], "coding-grinch-explanation.py")
        self.assertEqual(options["icon"], ":material/download:")
        self.assertEqual(options["on_click"], "ignore")
        self.assertEqual(self.api.call_count, 1)

    def test_line_explanation_format_without_code_fences_has_a_download(self):
        self.submit("## Overall Explanation\nPrint a greeting.\n\n## Line Explanations\n# Say hello\nprint('Hello')")
        self.download.assert_called()

    def test_copy_icon_keeps_an_accessible_name_and_escaped_reply(self):
        self.submit('<img src=x onerror=alert(1)> & "test"')
        button = next(body for body in self.html() if 'class="grinch-copy-answer"' in body)
        self.assertIn('aria-label="Copy reply"', button)
        self.assertIn('class="grinch-copy-icon"', button)
        self.assertIn('&lt;img', button)
        self.assertIn('&quot;', button)
        self.assertNotIn('<img', button)


if __name__ == "__main__":
    unittest.main()
