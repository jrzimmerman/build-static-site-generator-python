import unittest

from block_markdown import markdown_to_blocks


class TestBlockMarkdown(unittest.TestCase):
    def test_markdown_to_blocks(self):
        md = """
This is **bolded** paragraph

This is another paragraph with _italic_ text and `code` here
This is the same paragraph on a new line

- This is a list
- with items
"""
        blocks = markdown_to_blocks(md)
        self.assertEqual(
            blocks,
            [
                "This is **bolded** paragraph",
                "This is another paragraph with _italic_ text and `code` here\nThis is the same paragraph on a new line",
                "- This is a list\n- with items",
            ],
        )

    def test_markdown_to_blocks_excessive_newlines(self):
        # Both even and odd runs of newlines
        md = "\n\n\n# Heading\n\n\n\nParagraph\n\n\n\n\n- item\n\n\n"
        self.assertEqual(
            markdown_to_blocks(md),
            ["# Heading", "Paragraph", "- item"],
        )

    def test_markdown_to_blocks_strips_whitespace(self):
        self.assertEqual(
            markdown_to_blocks("  # Heading  \n\n\tParagraph\t"),
            ["# Heading", "Paragraph"],
        )

    def test_markdown_to_blocks_single_block(self):
        self.assertEqual(markdown_to_blocks("Just one"), ["Just one"])

    def test_markdown_to_blocks_empty(self):
        for md in ("", "\n\n\n", "  \n\n  "):
            with self.subTest(md=md):
                self.assertEqual(markdown_to_blocks(md), [])


if __name__ == "__main__":
    unittest.main()
