"""Check downloaded source, including Markdown and unfenced tutor answers."""

import ast
import unittest

from code_downloads import python_download


class PythonDownloadTests(unittest.TestCase):
    def test_prose_becomes_comments_and_python_preserves_indentation_and_unicode(self):
        code = 'temperature = 32\nif temperature <= 32:\n    print("Freezing ☃")'
        answer = f'## Overall Explanation\nThis prints a snowman.\n\n```python\n{code}\n```\n\nEven the Whos can read it.'
        source = python_download(answer)
        self.assertIn('# Overall Explanation\n# This prints a snowman.', source)
        self.assertIn(code, source)
        self.assertIn('# Even the Whos can read it.', source)
        self.assertNotIn('```', source)
        ast.parse(source)

    def test_unfenced_line_explanations_keep_source(self):
        answer = "## Overall Explanation\nPrint a greeting.\n\n## Line Explanations\n# Say hello\nprint('Hello')"
        source = python_download(answer)
        self.assertIn("# Say hello\nprint('Hello')", source)
        self.assertIn("# Print a greeting.", source)
        ast.parse(source)

    def test_raw_python_and_multiline_strings_are_preserved(self):
        code = 'poem = """No singing\n\n# No Christmas either\n"""\nprint(poem)\n'
        self.assertEqual(python_download(code), code)

    def test_multiple_fences_keep_their_order_and_matching_delimiters(self):
        answer = "First example.\n~~~~python\nx = 1\n~~~~\nNext example.\n````py\nprint(x)\n````"
        source = python_download(answer)
        self.assertLess(source.index('x = 1'), source.index('print(x)'))
        self.assertIn('# Next example.', source)
        ast.parse(source)

    def test_unlabelled_and_unclosed_python_blocks_are_preserved(self):
        for answer in ("```\nprint(1)\n```", "```python\nprint(1)"):
            with self.subTest(answer=answer):
                self.assertEqual(python_download(answer), "print(1)\n")

    def test_other_languages_and_inline_code_stay_in_comments(self):
        answer = 'Use `x` here.\n```javascript\nconst x = 1;\nconsole.log(x);\n```'
        source = python_download(answer)
        self.assertIn('# Use `x` here.', source)
        self.assertIn('# const x = 1;\n# console.log(x);', source)
        ast.parse(source)


if __name__ == "__main__":
    unittest.main()
