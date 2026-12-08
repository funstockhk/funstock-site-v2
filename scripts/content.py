"""Locale bundle imported by scripts/build.py."""

from content_en import PAGES as PAGES_EN, UI as UI_EN
from content_zh_hans import PAGES as PAGES_HANS, UI as UI_HANS
from content_zh_hant import PAGES as PAGES_HANT, UI as UI_HANT
from enrich import apply

apply("zh-Hant", UI_HANT, PAGES_HANT)
apply("zh-Hans", UI_HANS, PAGES_HANS)
apply("en", UI_EN, PAGES_EN)

LOCALES = [
    {
        "id": "zh-Hant",
        "html_lang": "zh-Hant",
        "prefix": "",
        "og": "zh_HK",
        "switch": "繁體",
        "ui": UI_HANT,
        "pages": PAGES_HANT,
    },
    {
        "id": "zh-Hans",
        "html_lang": "zh-Hans",
        "prefix": "zh-hans",
        "og": "zh_CN",
        "switch": "简体",
        "ui": UI_HANS,
        "pages": PAGES_HANS,
    },
    {
        "id": "en",
        "html_lang": "en",
        "prefix": "en",
        "og": "en_US",
        "switch": "EN",
        "ui": UI_EN,
        "pages": PAGES_EN,
    },
]
