import unittest

from block_markdown import BlockType, block_to_block_type, markdown_to_blocks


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


class TestBlockToBlockType(unittest.TestCase):
    def assert_block_type(self, blocks: list[str], expected: BlockType):
        for block in blocks:
            with self.subTest(block=block):
                self.assertEqual(block_to_block_type(block), expected)

    def test_heading(self):
        self.assert_block_type(
            [f"{'#' * level} Heading" for level in range(1, 7)], BlockType.HEADING
        )

    def test_invalid_heading(self):
        self.assert_block_type(
            ["####### Seven", "#No space", "#", "Text # Heading"],
            BlockType.PARAGRAPH,
        )

    def test_code(self):
        self.assert_block_type(
            [
                "```\ncode\n```",
                "```\n# not a heading\n\n- not a list\n```",
            ],
            BlockType.CODE,
        )

    def test_invalid_code(self):
        self.assert_block_type(
            ["```", "```\nnever closed", "never opened\n```", "``\ncode\n``"],
            BlockType.PARAGRAPH,
        )

    def test_quote(self):
        self.assert_block_type(
            ["> quote", ">no space", "> one\n>two\n>\n> four"], BlockType.QUOTE
        )

    def test_invalid_quote(self):
        self.assert_block_type(["> one\ntwo\n> three"], BlockType.PARAGRAPH)

    def test_unordered_list(self):
        self.assert_block_type(["- one", "- one\n- two"], BlockType.UNORDERED_LIST)

    def test_invalid_unordered_list(self):
        self.assert_block_type(
            ["-no space", "- one\ntwo\n- three", "- one\n-two"],
            BlockType.PARAGRAPH,
        )

    def test_ordered_list(self):
        self.assert_block_type(
            [
                "1. one",
                "1. one\n2. two\n3. three",
                "\n".join(f"{i}. item" for i in range(1, 12)),
            ],
            BlockType.ORDERED_LIST,
        )

    def test_invalid_ordered_list(self):
        self.assert_block_type(
            [
                "2. starts at two",
                "1. one\n3. skips two",
                "1. one\n1. repeats",
                "1.no space",
                "1) wrong character",
                "1. one\ntwo\n3. three",
            ],
            BlockType.PARAGRAPH,
        )

    def test_paragraph(self):
        self.assert_block_type(
            ["Just text", "Two lines\nof **bold** text"], BlockType.PARAGRAPH
        )


if __name__ == "__main__":
    unittest.main()
