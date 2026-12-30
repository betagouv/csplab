import pytest

from presentation.editorial.templatetags.editorial_tags import paragraph_html

EVERY_ALLOWED_TAG = (
    "<p>a<br><strong>b</strong><b>c</b><em>d</em><i>e</i><sup>f</sup></p>"
    '<ul><li><a href="https://www.example.com/a?b=1&amp;c=2">g</a></li></ul>'
    '<ol><li><a href="http://www.example.com">h</a></li>'
    '<li><a href="mailto:contact@example.com">i</a></li></ol>'
)


@pytest.mark.parametrize(
    ("html", "expected"),
    [
        (EVERY_ALLOWED_TAG, EVERY_ALLOWED_TAG),
        ('<p title="t" lang="en">a</p>', "<p>a</p>"),
        ('<p class="c" style="color:red" onclick="x()">a</p>', "<p>a</p>"),
        ('<a href="/page">a</a>', "<a>a</a>"),
        ('<a href="//www.example.com">a</a>', "<a>a</a>"),
        ('<a href="JavaScript:x()" target="_blank" rel="me">a</a>', "<a>a</a>"),
        ('<a href="tel:0102030405">a</a>', "<a>a</a>"),
        ("<p>a</p><script>x()</script><style>p{}</style>", "<p>a</p>"),
        ('<h2>a</h2><img src="x" onerror="x()"><!-- b -->', "a"),
    ],
    ids=[
        "allowed",
        "title-lang",
        "class-style-onclick",
        "relative-link",
        "protocol-relative-link",
        "javascript-link",
        "phone-link",
        "script-style",
        "heading-image-comment",
    ],
)
def test_paragraph_html(html, expected):
    assert paragraph_html(html) == expected
