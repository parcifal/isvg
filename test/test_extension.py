"""
Test case for the Latex2MathML markdown extension.
"""

from typing import Union
from unittest import TestCase
from xml.etree.ElementTree import fromstring

from markdown import Markdown
from isvg import InlineSVGExtension

EQUALITY_ATTR = ["tag", "text", "tail", "attrib"]


class TestExtension(TestCase):
    """
    Tests for the Latex2MathML markdown extension.
    """

    def setUp(self):
        self.markdown = Markdown(extensions=[InlineSVGExtension(
            root="./svg/"
        )])

    # pylint: disable=invalid-name
    def assertHTMLEqualsMarkdown(self, html, markdown):
        """
        Assert that the specified Markdown coverts to HTML identical to the
        specified HTML. Whitespace surrounding newlines in the specified
        HTML are discarded.
        """

        t = self.markdown.convert(markdown)

        a = [fromstring(html)]
        b = [fromstring(t)]

        index = 0

        def normalize(value) -> Union[str, None]:
            if not isinstance(value, str):
                return value

            if value.isspace():
                return None

            return value.strip()

        while index < len(a) and index < len(b):
            element_a = a[index]
            element_b = b[index]

            self.assertEqual(
                len(element_a),
                len(element_b),
                f"{element_a} (a) and {element_b} (b) do not have the same "
                f"number of children"
            )

            for attr in ["tag", "text", "tail", "attrib"]:
                attribute_a = normalize(getattr(element_a, attr))
                attribute_b = normalize(getattr(element_b, attr))

                self.assertEqual(
                    attribute_a,
                    attribute_b,
                    f"{attr} of {element_a} (a) and {element_b} (b) are not "
                    f"equal"
                )

            for child_a, child_b in zip(element_a, element_b):
                a.append(child_a)
                b.append(child_b)

            index += 1

    def test_no_image(self):
        """
        Assert that markdown conversion still works as expected.
        """
        self.assertHTMLEqualsMarkdown(
            "<p>Spam, bacon, eggs.</p>",
            "Spam, bacon, eggs."
        )

    def test_no_svg(self):
        """
        Assert that non-SVG images still work as expected.
        """
        self.assertHTMLEqualsMarkdown(
            """
            <p>
                <img alt=\"spam\" src=\"bacon.png\" />
            </p>
            """,
            "![spam](bacon.png)"
        )

    def test_svg_not_found(self):
        """
        Assert that non-existent SVG images are loaded as normal images.
        """
        self.assertHTMLEqualsMarkdown(
            """
            <p>
                <img alt=\"spam\" src=\"bacon.svg\" />
            </p>
            """,
            "![spam](bacon.svg)"
        )

    def test_svg_remote(self):
        """
        Assert that remote SVG images are loaded as normal images.
        """
        self.assertHTMLEqualsMarkdown(
            """
            <p>
                <img alt=\"spam\" src=\"https://example.com/bacon.svg\" />
            </p>
            """,
            "![spam](https://example.com/bacon.svg)"
        )

    def test_svg_no_caption(self):
        """
        Assert that SVG-images without caption are loaded inline.
        """
        self.assertHTMLEqualsMarkdown(
            """
            <p>
                <svg xmlns="http://www.w3.org/2000/svg" width="10" height="10">
                    <circle cx="5" cy="5" r="3" fill="blue" stroke="red"/>
                </svg>
            </p>
            """,
            "!(test.svg)"
        )

    def test_svg_caption(self):
        """
        Assert that SVG-image with caption are loaded inline as a figure.
        """
        self.assertHTMLEqualsMarkdown(
            """
            <p>
                <figure>
                    <svg xmlns="http://www.w3.org/2000/svg" width="10" height="10">
                        <circle cx="5" cy="5" r="3" fill="blue" stroke="red"/>
                    </svg>
                    <figcaption>
                        spam, bacon, eggs
                    </figcaption>
                </figure>
            </p>
            """,
            "![spam, bacon, eggs](test.svg)"
        )
