import unittest

from htmlnode import HTMLNode, LeafNode, ParentNode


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


class TestLeafNode(unittest.TestCase):
    def test_leaf_to_html_p(self):
        node = LeafNode("p", "Hello, world!")
        self.assertEqual(node.to_html(), "<p>Hello, world!</p>")

    def test_leaf_to_html_no_value(self):
        node = LeafNode("p", None)
        with self.assertRaises(ValueError):
            node.to_html()

    def test_lead_to_html_props(self):
        node = LeafNode("a", "Click me!", {"href": "https://www.google.com"})
        self.assertEqual(
            node.to_html(), '<a href="https://www.google.com">Click me!</a>'
        )

    def test_leaf_to_html_no_tag(self):
        node = LeafNode(None, "Hello, world!")
        self.assertEqual(node.to_html(), "Hello, world!")


class TestParentNode(unittest.TestCase):
    def test_to_html_with_children(self):
        child_node = LeafNode("span", "child")
        parent_node = ParentNode("div", [child_node])
        self.assertEqual(parent_node.to_html(), "<div><span>child</span></div>")

    def test_to_html_with_grandchildren(self):
        grandchild_node = LeafNode("b", "grandchild")
        child_node = ParentNode("span", [grandchild_node])
        parent_node = ParentNode("div", [child_node])
        self.assertEqual(
            parent_node.to_html(),
            "<div><span><b>grandchild</b></span></div>",
        )

    def test_to_html_multiple_children(self):
        node = ParentNode(
            "p",
            [
                LeafNode("b", "Bold text"),
                LeafNode(None, "Normal text"),
                LeafNode("i", "italic text"),
                LeafNode(None, "Normal text"),
            ],
        )
        self.assertEqual(
            node.to_html(),
            "<p><b>Bold text</b>Normal text<i>italic text</i>Normal text</p>",
        )

    def test_to_html_mixed_siblings(self):
        node = ParentNode(
            "div",
            [
                ParentNode("p", [LeafNode("b", "one")]),
                LeafNode(None, "two"),
                ParentNode("p", [LeafNode("i", "three")]),
            ],
        )
        self.assertEqual(
            node.to_html(),
            "<div><p><b>one</b></p>two<p><i>three</i></p></div>",
        )

    def test_to_html_parent_props(self):
        node = ParentNode("div", [LeafNode("span", "child")], {"class": "box"})
        self.assertEqual(
            node.to_html(), '<div class="box"><span>child</span></div>'
        )

    def test_to_html_no_tag(self):
        node = ParentNode(None, [LeafNode("span", "child")])
        with self.assertRaisesRegex(ValueError, "invalid HTML: no tag"):
            node.to_html()

    def test_to_html_children_none(self):
        node = ParentNode("div", None)
        with self.assertRaisesRegex(ValueError, "invalid HTML: no children"):
            node.to_html()

    def test_to_html_children_empty(self):
        node = ParentNode("div", [])
        self.assertEqual(node.to_html(), "<div></div>")


if __name__ == "__main__":
    unittest.main()
