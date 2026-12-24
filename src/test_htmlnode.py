import unittest

from htmlnode import HTMLNode


class TestHTMLNode(unittest.TestCase):
    def test_props_to_html_multiple(self):
        node = HTMLNode(
            props={
                "href": "https://www.google.com",
                "target": "_blank",
            }
        )
        s = node.props_to_html()

        self.assertEqual(s, ' href="https://www.google.com" target="_blank"')

    def test_props_to_html_none(self):
        node = HTMLNode()
        s = node.props_to_html()
        self.assertEqual(s, "")

    def test_props_to_html_empty(self):
        node = HTMLNode(props={})
        s = node.props_to_html()
        self.assertEqual(s, "")


if __name__ == "__main__":
    unittest.main()
