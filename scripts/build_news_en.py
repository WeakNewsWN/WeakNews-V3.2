from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
from typing import Any

import requests

ROOT = Path(__file__).resolve().parent.parent
INPUT_NEWS = ROOT / "news.json"
OUTPUT_EN = ROOT / "news_en.json"
CACHE_FILE = ROOT / "translation_cache.json"

ENDPOINT = os.getenv("TRANSLATE_ENDPOINT", "").strip()
API_KEY = os.getenv("TRANSLATE_API_KEY", "").strip()
TIMEOUT = 15


def make_key(item: dict[str, Any]) -> str:
    raw = json.dumps(
        {
            "id": item.get("id"),
            "link": item.get("link") or item.get("url"),
            "title": str(item.get("title") or "").strip(),
        },
        ensure_ascii=False,
        sort_keys=True,
    )
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def load_json(path: Path, default: Any) -> Any:
    if not path.exists():
        return default

    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        print(f"JSON hatasi ({path.name}): {error}")
        return default


def translate_text(
    text: str,
    source: str = "auto",
    target: str = "en",
) -> tuple[str, bool]:
    cleaned = (text or "").strip()

    if not cleaned:
        return text, False

    if not ENDPOINT:
        print("UYARI: TRANSLATE_ENDPOINT tanimlanmamis!")
        return text, False

    payload: dict[str, Any] = {
        "q": cleaned,
        "source": source,
        "target": target,
        "format": "text",
    }
    if API_KEY:
        payload["api_key"] = API_KEY

    try:
        response = requests.post(ENDPOINT, json=payload, timeout=TIMEOUT)
        response.raise_for_status()
        data = response.json()

        if not isinstance(data, dict):
            print("UYARI: API beklenen JSON nesnesini dondurmedi.")
            return text, False

        translated = data.get("translatedText")
        if not isinstance(translated, str) or not translated.strip():
            print("UYARI: API ceviri metni dondurmedi.")
            return text, False

        return translated.strip(), True

    except requests.RequestException as error:
        print(f"Baglanti hatasi: {error}")
        return text, False

    except (ValueError, TypeError) as error:
        print(f"API yanit hatasi: {error}")
        return text, False


def main() -> None:
    raw_items = load_json(INPUT_NEWS, [])

    if isinstance(raw_items, dict):
        items = raw_items.get("items", [])
    elif isinstance(raw_items, list):
        items = raw_items
    else:
        print("HATA: news.json formati gecersiz.")
        return

    if not isinstance(items, list):
        print("HATA: items alani liste degil.")
        return

    cache = load_json(CACHE_FILE, {})
    if not isinstance(cache, dict):
        cache = {}

    output: list[dict[str, Any]] = []

    for item in items:
        if not isinstance(item, dict):
            continue

        key = make_key(item)
        title = str(item.get("title") or "")

        cached_value = cache.get(key)
        if isinstance(cached_value, str) and cached_value.strip():
            translated_title = cached_value
            print(f"Onbellekten alindi: {title}")
        else:
            translated_title, ok = translate_text(title)
            if ok:
                cache[key] = translated_title
                print(f"Islendi: {title}")
            else:
                print(f"Atlandi (cache'e yazilmadi): {title}")

        copy_item = dict(item)
        copy_item["title_en"] = translated_title
        output.append(copy_item)

    CACHE_FILE.write_text(
        json.dumps(cache, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    OUTPUT_EN.write_text(
        json.dumps(output, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print(f"\nTamamlandi! {len(output)} haber islendi.")
    print(f"Cikti: {OUTPUT_EN}")


if __name__ == "__main__":
    main()
