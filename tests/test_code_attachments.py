import unittest
from types import SimpleNamespace

from code_attachments import MAX_CODE_FILE_BYTES, prepare_code_message


def submission(code, name="example.py", text="Explain this"):
    file = SimpleNamespace(name=name, getvalue=lambda: code)
    return SimpleNamespace(text=text, files=[file])


class CodeAttachmentTests(unittest.TestCase):
    def test_text_only_is_unchanged(self):
        self.assertEqual(prepare_code_message("  What is a loop?  "), ("  What is a loop?  ", None))
        self.assertEqual(prepare_code_message(SimpleNamespace(text="Hello", files=[])), ("Hello", None))

    def test_question_and_source_are_in_the_user_message(self):
        code = 'temperature = 32\r\nprint("Freezing")\r\n'
        content, attachment = prepare_code_message(submission(code.encode(), text="Why?"))
        self.assertTrue(content.startswith("Why?\n\nAttached code file: example.py"))
        self.assertIn(code, content)
        self.assertEqual(attachment["code"], code)
        self.assertEqual(attachment["language"], "python")

    def test_file_only_has_a_default_question(self):
        content, attachment = prepare_code_message(submission(b"print(1)", text=""))
        self.assertTrue(content.startswith("Explain the code in this file."))
        self.assertEqual(attachment["question"], "Explain the code in this file.")

    def test_utf8_and_utf16_boms(self):
        code = 'print("snowman: ☃")'
        for encoding in ("utf-8-sig", "utf-16"):
            with self.subTest(encoding=encoding):
                _, attachment = prepare_code_message(submission(code.encode(encoding)))
                self.assertEqual(attachment["code"], code)

    def test_markdown_fences_do_not_cut_off_the_source(self):
        content, attachment = prepare_code_message(submission(b"```python\nprint(1)\n```", name="notes.md"))
        self.assertIn("````markdown\n```python\nprint(1)\n```\n````", content)
        self.assertEqual(attachment["code"], "```python\nprint(1)\n```")

    def test_only_the_filename_is_displayed(self):
        _, attachment = prepare_code_message(submission(b"print(1)", name="C:\\private\\example.PY"))
        self.assertEqual(attachment["name"], "example.PY")

    def test_invalid_files_have_clear_errors(self):
        cases = (
            (b"image", "picture.png", "source-code or text"),
            (b"\xff", "example.py", "UTF-8 or UTF-16"),
            (b"print(1)\x00", "example.py", "binary data"),
            (b" \n\t", "example.py", "empty"),
            (b"x" * (MAX_CODE_FILE_BYTES + 1), "example.py", "up to 1 MB"),
        )
        for raw, name, error in cases:
            with self.subTest(error=error), self.assertRaisesRegex(ValueError, error):
                prepare_code_message(submission(raw, name=name))

    def test_file_at_size_limit_is_accepted(self):
        _, attachment = prepare_code_message(submission(b"x" * MAX_CODE_FILE_BYTES))
        self.assertEqual(len(attachment["code"]), MAX_CODE_FILE_BYTES)

    def test_multiple_files_are_not_silently_ignored(self):
        value = submission(b"print(1)")
        value.files *= 2
        with self.assertRaisesRegex(ValueError, "one code file"):
            prepare_code_message(value)


if __name__ == "__main__":
    unittest.main()
