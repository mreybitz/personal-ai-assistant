"""Check empty-chat lifecycle and explanation downloads without real API calls."""

from contextlib import ExitStack
from html.parser import HTMLParser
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
        self.assertEqual(self.app.code[0].value, "# Say hello\nprint('Hello')")

    def test_fenced_code_has_syntax_highlighting_line_numbers_and_exact_indentation(self):
        code = '# Check the temperature\ntemperature = 32\nif temperature <= 32:\n    print("Freezing")'
        self.submit(f"```python\n{code}\n```")
        self.assertEqual(len(self.app.code), 1)
        self.assertEqual(self.app.code[0].value, code)
        self.assertEqual(self.app.code[0].proto.language, "python")
        self.assertTrue(self.app.code[0].proto.show_line_numbers)
        self.assertEqual(self.app.session_state.messages[-1]["content"], f"```python\n{code}\n```")

    def test_unfenced_stage_format_is_code_and_can_be_downloaded(self):
        answer = '#-------------Stage: Greeting--------------\n# Show a greeting\nprint("Hello")'
        self.submit(answer)
        self.assertEqual(self.app.code[0].value, answer)
        self.download.assert_called()
        self.assertFalse(any(element.value.startswith('# Show') for element in self.app.markdown))

    def test_other_languages_and_prose_around_code_keep_their_format(self):
        self.submit('A JavaScript example.\n\n~~~javascript\nconst x = 1;\n~~~\n\nThat sets x.')
        self.assertEqual(self.app.code[0].proto.language, "javascript")
        self.assertEqual(self.app.code[0].value, 'const x = 1;')
        prose = '\n'.join(element.value for element in self.app.markdown)
        self.assertIn('A JavaScript example.', prose)
        self.assertIn('That sets x.', prose)

    def test_unclosed_fence_still_shows_code(self):
        self.submit('```python\nprint(1)')
        self.assertEqual(self.app.code[0].value, 'print(1)')

    def test_plain_replies_remain_normal_chat_text(self):
        self.submit('A plain reply.')
        self.assertEqual(len(self.app.code), 0)
        self.assertIn('A plain reply.', [element.value for element in self.app.markdown])

    def test_question_keeps_whitespace_and_literal_markdown_and_html(self):
        question = '\n  # My question\n\n    if x < 2:\n\tprint("<tag> & `code`")\n\n'
        self.app.chat_input[0].set_value(question).run()
        self.assertFalse(self.app.exception)
        body = self.app.chat_message[0].get("html")[0].proto.body
        text = []
        parser = HTMLParser()
        parser.handle_data = text.append
        parser.feed(body)
        self.assertEqual(''.join(text), question)
        self.assertNotIn('<tag>', body)
        self.assertEqual(self.api.call_args.kwargs["messages"][-1]["content"], question)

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
