import re
from pathlib import Path

import pytest
import wagtail
from django.contrib.staticfiles import finders
from django.urls import reverse

from tests.test_news import ADD_URL, LIST_URL

WAGTAIL_JS = Path(wagtail.__file__).parent / "admin/static/wagtailadmin/js"


@pytest.fixture
def script():
    return Path(finders.find("news/admin-defaults.js")).read_text()


def test_editor_loads_the_site_colors_and_the_default_settings(admin_client):
    html = admin_client.get(ADD_URL).content.decode()

    assert 'href="/static/news/admin.css"' in html
    assert 'src="/static/news/admin-defaults.js"' in html
    assert "w-theme-system" in html
    assert 'name="color-scheme"' in html
    assert 'data-side-panel-toggle="preview"' in html


def test_preview_opens_by_itself_on_the_news_forms_only(script):
    [pattern] = re.findall(r"!/(.+)/\.test\(location\.pathname\)", script)
    news_id = "5a1c2f7e-0000-4000-8000-000000000000"
    forms = [
        ADD_URL,
        reverse("wagtailsnippets_news_news:edit", args=[news_id]),
        reverse("wagtailsnippets_news_news:copy", args=[news_id]),
    ]

    assert all(re.search(pattern, url) for url in forms)
    assert not re.search(pattern, LIST_URL)


@pytest.mark.parametrize("key", ["wagtail:side-panel-open", "wagtail:side-panel-width"])
def test_wagtail_still_reads_the_settings_written_by_the_script(script, key):
    assert key in script
    assert any(key in path.read_text() for path in WAGTAIL_JS.glob("*.js"))
