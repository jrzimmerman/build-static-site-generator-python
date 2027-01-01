import unittest

from inline_markdown import (
    extract_markdown_images,
    extract_markdown_links,
    split_nodes_delimiter,
    split_nodes_image,
    split_nodes_link,
    text_to_textnodes,
)
from textnode import TextNode, TextType


class TestInlineMarkdown(unittest.TestCase):
    def test_delim_bold(self):
        node = TextNode("This is text with a **bolded** word", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "**", TextType.BOLD)
        self.assertListEqual(
            [
                TextNode("This is text with a ", TextType.TEXT),
                TextNode("bolded", TextType.BOLD),
                TextNode(" word", TextType.TEXT),
            ],
            new_nodes,
        )

    def test_delim_bold_double(self):
        node = TextNode(
            "This is text with a **bolded** word and **another**", TextType.TEXT
        )
        new_nodes = split_nodes_delimiter([node], "**", TextType.BOLD)
        self.assertListEqual(
            [
                TextNode("This is text with a ", TextType.TEXT),
                TextNode("bolded", TextType.BOLD),
                TextNode(" word and ", TextType.TEXT),
                TextNode("another", TextType.BOLD),
            ],
            new_nodes,
        )

    def test_delim_bold_multiword(self):
        node = TextNode(
            "This is text with a **bolded word** and **another**", TextType.TEXT
        )
        new_nodes = split_nodes_delimiter([node], "**", TextType.BOLD)
        self.assertListEqual(
            [
                TextNode("This is text with a ", TextType.TEXT),
                TextNode("bolded word", TextType.BOLD),
                TextNode(" and ", TextType.TEXT),
                TextNode("another", TextType.BOLD),
            ],
            new_nodes,
        )

    def test_delim_italic(self):
        node = TextNode("This is text with an _italic_ word", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "_", TextType.ITALIC)
        self.assertListEqual(
            [
                TextNode("This is text with an ", TextType.TEXT),
                TextNode("italic", TextType.ITALIC),
                TextNode(" word", TextType.TEXT),
            ],
            new_nodes,
        )

    def test_delim_bold_and_italic(self):
        node = TextNode("**bold** and _italic_", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "**", TextType.BOLD)
        new_nodes = split_nodes_delimiter(new_nodes, "_", TextType.ITALIC)
        self.assertListEqual(
            [
                TextNode("bold", TextType.BOLD),
                TextNode(" and ", TextType.TEXT),
                TextNode("italic", TextType.ITALIC),
            ],
            new_nodes,
        )

    def test_delim_code(self):
        node = TextNode("This is text with a `code block` word", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "`", TextType.CODE)
        self.assertListEqual(
            [
                TextNode("This is text with a ", TextType.TEXT),
                TextNode("code block", TextType.CODE),
                TextNode(" word", TextType.TEXT),
            ],
            new_nodes,
        )

    def test_extract_markdown_image(self):
        matches = extract_markdown_images(
            "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png)"
        )
        self.assertListEqual([("image", "https://i.imgur.com/zjjcJKZ.png")], matches)

    def test_extract_markdown_link(self):
        self.assertListEqual(
            [("to boot dev", "https://www.boot.dev")],
            extract_markdown_links("This is a link [to boot dev](https://www.boot.dev)"),
        )

    def test_extract_images_and_links_in_order(self):
        text = (
            "[first link](/one) ![first image](/one.png) "
            "![second image](/two.png)[second link](/two?x=1#section)"
        )
        self.assertListEqual(
            [("first image", "/one.png"), ("second image", "/two.png")],
            extract_markdown_images(text),
        )
        self.assertListEqual(
            [("first link", "/one"), ("second link", "/two?x=1#section")],
            extract_markdown_links(text),
        )

    def test_extract_empty_labels(self):
        text = "![](/image.png) [](/page)"
        self.assertListEqual([("", "/image.png")], extract_markdown_images(text))
        self.assertListEqual([("", "/page")], extract_markdown_links(text))

    def test_extract_no_matches(self):
        for text in ("", "plain text", "[reference][id]", "![unclosed](/path"):
            with self.subTest(text=text):
                self.assertListEqual([], extract_markdown_images(text))
                self.assertListEqual([], extract_markdown_links(text))

    def test_split_images(self):
        node = TextNode(
            "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png) and another ![second image](https://i.imgur.com/3elNhQu.png)",
            TextType.TEXT,
        )
        self.assertListEqual(
            [
                TextNode("This is text with an ", TextType.TEXT),
                TextNode("image", TextType.IMAGE, "https://i.imgur.com/zjjcJKZ.png"),
                TextNode(" and another ", TextType.TEXT),
                TextNode(
                    "second image", TextType.IMAGE, "https://i.imgur.com/3elNhQu.png"
                ),
            ],
            split_nodes_image([node]),
        )

    def test_split_image_none(self):
        node = TextNode("just plain text", TextType.TEXT)
        self.assertListEqual(
            [
                TextNode("just plain text", TextType.TEXT),
            ],
            split_nodes_image([node]),
        )

    def test_split_image_non_text_unchanged(self):
        node = TextNode("![one](/1)", TextType.CODE)
        self.assertListEqual([node], split_nodes_image([node]))

    def test_split_image_only(self):
        node = TextNode("![one](/1)", TextType.TEXT)
        self.assertListEqual(
            [
                TextNode("one", TextType.IMAGE, "/1"),
            ],
            split_nodes_image([node]),
        )

    def test_split_image_at_start(self):
        node = TextNode("![one](/1) after", TextType.TEXT)
        self.assertListEqual(
            [
                TextNode("one", TextType.IMAGE, "/1"),
                TextNode(" after", TextType.TEXT),
            ],
            split_nodes_image([node]),
        )

    def test_split_image_at_end(self):
        node = TextNode("before ![one](/1)", TextType.TEXT)
        self.assertListEqual(
            [
                TextNode("before ", TextType.TEXT),
                TextNode("one", TextType.IMAGE, "/1"),
            ],
            split_nodes_image([node]),
        )

    def test_split_image_multiple(self):
        node = TextNode("A ![one](/1) B ![two](/2) C", TextType.TEXT)
        self.assertListEqual(
            [
                TextNode("A ", TextType.TEXT),
                TextNode("one", TextType.IMAGE, "/1"),
                TextNode(" B ", TextType.TEXT),
                TextNode("two", TextType.IMAGE, "/2"),
                TextNode(" C", TextType.TEXT),
            ],
            split_nodes_image([node]),
        )

    def test_split_image_adjacent(self):
        node = TextNode("![one](/1)![two](/2)", TextType.TEXT)
        self.assertListEqual(
            [
                TextNode("one", TextType.IMAGE, "/1"),
                TextNode("two", TextType.IMAGE, "/2"),
            ],
            split_nodes_image([node]),
        )

    def test_split_image_repeated(self):
        node = TextNode("![one](/1) and ![one](/1) end", TextType.TEXT)
        self.assertListEqual(
            [
                TextNode("one", TextType.IMAGE, "/1"),
                TextNode(" and ", TextType.TEXT),
                TextNode("one", TextType.IMAGE, "/1"),
                TextNode(" end", TextType.TEXT),
            ],
            split_nodes_image([node]),
        )

    def test_split_image_ignores_link(self):
        node = TextNode("[other](/o) and ![one](/1)", TextType.TEXT)
        self.assertListEqual(
            [
                TextNode("[other](/o) and ", TextType.TEXT),
                TextNode("one", TextType.IMAGE, "/1"),
            ],
            split_nodes_image([node]),
        )

    def test_split_image_several_nodes(self):
        nodes = [
            TextNode("A ![one](/1)", TextType.TEXT),
            TextNode("bold", TextType.BOLD),
            TextNode("plain", TextType.TEXT),
            TextNode("![two](/2) B", TextType.TEXT),
        ]
        self.assertListEqual(
            [
                TextNode("A ", TextType.TEXT),
                TextNode("one", TextType.IMAGE, "/1"),
                TextNode("bold", TextType.BOLD),
                TextNode("plain", TextType.TEXT),
                TextNode("two", TextType.IMAGE, "/2"),
                TextNode(" B", TextType.TEXT),
            ],
            split_nodes_image(nodes),
        )

    def test_split_links(self):
        node = TextNode(
            "This is text with a link [to boot dev](https://www.boot.dev) and [to youtube](https://www.youtube.com/@bootdotdev)",
            TextType.TEXT,
        )
        self.assertListEqual(
            [
                TextNode("This is text with a link ", TextType.TEXT),
                TextNode("to boot dev", TextType.LINK, "https://www.boot.dev"),
                TextNode(" and ", TextType.TEXT),
                TextNode(
                    "to youtube", TextType.LINK, "https://www.youtube.com/@bootdotdev"
                ),
            ],
            split_nodes_link([node]),
        )

    def test_split_link_none(self):
        node = TextNode("just plain text", TextType.TEXT)
        self.assertListEqual(
            [
                TextNode("just plain text", TextType.TEXT),
            ],
            split_nodes_link([node]),
        )

    def test_split_link_non_text_unchanged(self):
        node = TextNode("[one](/1)", TextType.CODE)
        self.assertListEqual([node], split_nodes_link([node]))

    def test_split_link_only(self):
        node = TextNode("[one](/1)", TextType.TEXT)
        self.assertListEqual(
            [
                TextNode("one", TextType.LINK, "/1"),
            ],
            split_nodes_link([node]),
        )

    def test_split_link_at_start(self):
        node = TextNode("[one](/1) after", TextType.TEXT)
        self.assertListEqual(
            [
                TextNode("one", TextType.LINK, "/1"),
                TextNode(" after", TextType.TEXT),
            ],
            split_nodes_link([node]),
        )

    def test_split_link_at_end(self):
        node = TextNode("before [one](/1)", TextType.TEXT)
        self.assertListEqual(
            [
                TextNode("before ", TextType.TEXT),
                TextNode("one", TextType.LINK, "/1"),
            ],
            split_nodes_link([node]),
        )

    def test_split_link_multiple(self):
        node = TextNode("A [one](/1) B [two](/2) C", TextType.TEXT)
        self.assertListEqual(
            [
                TextNode("A ", TextType.TEXT),
                TextNode("one", TextType.LINK, "/1"),
                TextNode(" B ", TextType.TEXT),
                TextNode("two", TextType.LINK, "/2"),
                TextNode(" C", TextType.TEXT),
            ],
            split_nodes_link([node]),
        )

    def test_split_link_adjacent(self):
        node = TextNode("[one](/1)[two](/2)", TextType.TEXT)
        self.assertListEqual(
            [
                TextNode("one", TextType.LINK, "/1"),
                TextNode("two", TextType.LINK, "/2"),
            ],
            split_nodes_link([node]),
        )

    def test_split_link_repeated(self):
        node = TextNode("[one](/1) and [one](/1) end", TextType.TEXT)
        self.assertListEqual(
            [
                TextNode("one", TextType.LINK, "/1"),
                TextNode(" and ", TextType.TEXT),
                TextNode("one", TextType.LINK, "/1"),
                TextNode(" end", TextType.TEXT),
            ],
            split_nodes_link([node]),
        )

    def test_split_link_ignores_image(self):
        node = TextNode("![other](/o) and [one](/1)", TextType.TEXT)
        self.assertListEqual(
            [
                TextNode("![other](/o) and ", TextType.TEXT),
                TextNode("one", TextType.LINK, "/1"),
            ],
            split_nodes_link([node]),
        )

    def test_split_link_several_nodes(self):
        nodes = [
            TextNode("A [one](/1)", TextType.TEXT),
            TextNode("bold", TextType.BOLD),
            TextNode("plain", TextType.TEXT),
            TextNode("[two](/2) B", TextType.TEXT),
        ]
        self.assertListEqual(
            [
                TextNode("A ", TextType.TEXT),
                TextNode("one", TextType.LINK, "/1"),
                TextNode("bold", TextType.BOLD),
                TextNode("plain", TextType.TEXT),
                TextNode("two", TextType.LINK, "/2"),
                TextNode(" B", TextType.TEXT),
            ],
            split_nodes_link(nodes),
        )

    def test_text_to_textnodes(self):
        text = (
            "This is **text** with an _italic_ word and a `code block` and an "
            "![obi wan image](https://i.imgur.com/fJRm4Vk.jpeg) and a "
            "[link](https://boot.dev)"
        )
        self.assertListEqual(
            [
                TextNode("This is ", TextType.TEXT),
                TextNode("text", TextType.BOLD),
                TextNode(" with an ", TextType.TEXT),
                TextNode("italic", TextType.ITALIC),
                TextNode(" word and a ", TextType.TEXT),
                TextNode("code block", TextType.CODE),
                TextNode(" and an ", TextType.TEXT),
                TextNode(
                    "obi wan image",
                    TextType.IMAGE,
                    "https://i.imgur.com/fJRm4Vk.jpeg",
                ),
                TextNode(" and a ", TextType.TEXT),
                TextNode("link", TextType.LINK, "https://boot.dev"),
            ],
            text_to_textnodes(text),
        )

    def test_text_to_textnodes_plain_text(self):
        self.assertListEqual(
            [TextNode("just plain text", TextType.TEXT)],
            text_to_textnodes("just plain text"),
        )

    def test_text_to_textnodes_empty(self):
        self.assertListEqual([], text_to_textnodes(""))

    def test_text_to_textnodes_code_keeps_markdown_literal(self):
        for code in ("my_var_name", "2 ** 3", "[one](/1)", "![one](/1)"):
            with self.subTest(code=code):
                self.assertListEqual(
                    [
                        TextNode("Use ", TextType.TEXT),
                        TextNode(code, TextType.CODE),
                        TextNode(" here", TextType.TEXT),
                    ],
                    text_to_textnodes(f"Use `{code}` here"),
                )

    def test_text_to_textnodes_underscores_in_urls(self):
        self.assertListEqual(
            [
                TextNode("A ", TextType.TEXT),
                TextNode("link", TextType.LINK, "https://example.com/some_page_name"),
                TextNode(" and ", TextType.TEXT),
                TextNode("image", TextType.IMAGE, "/my_cat_photo.png"),
            ],
            text_to_textnodes(
                "A [link](https://example.com/some_page_name)"
                " and ![image](/my_cat_photo.png)"
            ),
        )

    def test_text_to_textnodes_image_and_link_same_label_and_url(self):
        self.assertListEqual(
            [
                TextNode("one", TextType.IMAGE, "/1"),
                TextNode(" and ", TextType.TEXT),
                TextNode("one", TextType.LINK, "/1"),
            ],
            text_to_textnodes("![one](/1) and [one](/1)"),
        )

    def test_text_to_textnodes_unclosed_delimiter(self):
        for text in ("**oops", "_oops", "`oops"):
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    text_to_textnodes(text)


if __name__ == "__main__":
    unittest.main()
