from __future__ import annotations

import hashlib
import json
import os
import time
from pathlib import Path
from typing import Any

import requests

ROOT = Path(__file__).resolve().parent.parent
INPUT_NEWS = ROOT / "news.json"
OUTPUT_EN = ROOT / "news_en.json"
CACHE_FILE = ROOT / "translation_cache.json"

# Eğer GitHub Secrets içine TRANSLATE_ENDPOINT girilirse onu kullanır,
# girilmezse ücretsiz ve anahtarsız MyMemory bulut API'sini kullanır.
ENDPOINT = os.getenv("TRANSLATE_ENDPOINT", "").strip()
API_KEY = os.getenv("TRANSLATE_API_KEY", "").strip()
MYMEMORY_URL = "https://api.mymemory.translated.net/get"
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


def translate_with_mymemory(text: str, source: str = "tr", target: str = "en") -> tuple[str, bool]:
    """MyMemory ücretsiz bulut API'si ile UTF-8 uyumlu çeviri yapar."""
    params = {
        "q": text,
        "langpair": f"{source}|{target}",
    }
    try:
        response = requests.get(MYMEMORY_URL, params=params, timeout=TIMEOUT)
        response.raise_for_status()
        data = response.json()

        response_data = data.get("responseData") if isinstance(data, dict) else None
        if not isinstance(response_data, dict):
            print("UYARI: MyMemory beklenen JSON nesnesini dondurmedi.")
            return text, False

        translated = response_data.get("translatedText")
        if not isinstance(translated, str) or not translated.strip():
            print("UYARI: MyMemory ceviri metni dondurmedi.")
            return text, False

        # Günlük limit aşımı uyarısını önbelleğe yazmamak için kontrol
        if "MYMEMORY WARNING" in translated.upper():
            print(f"UYARI: MyMemory limit uyarisi alindi: {translated}")
            return text, False

        return translated.strip(), True

    except requests.RequestException as error:
        print(f"MyMemory baglanti hatasi: {error}")
        return text, False
    except (ValueError, TypeError) as error:
        print(f"MyMemory yanit hatasi: {error}")
        return text, False


def translate_with_endpoint(
    text: str,
    source: str = "tr",
    target: str = "en",
) -> tuple[str, bool]:
    """Özel LibreTranslate uyumlu POST /translate endpoint'i kullanır."""
    payload: dict[str, Any] = {
        "q": text,
        "source": source,
        "target": target,
        "format": "text",
    }
    if API_KEY:
        payload["api_key"] = API_KEY

    try:
        response = requests.post(
            ENDPOINT,
            json=payload,
            headers={"Content-Type": "application/json; charset=utf-8"},
            timeout=TIMEOUT,
        )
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


def translate_text(
    text: str,
    source: str = "tr",
    target: str = "en",
) -> tuple[str, bool]:
    cleaned = (text or "").strip()

    if not cleaned:
        return text, False

    if ENDPOINT:
        return translate_with_endpoint(cleaned, source=source, target=target)

    return translate_with_mymemory(cleaned, source=source, target=target)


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
            translated_title, ok = translate_text(title, source="tr", target="en")
            if ok:
                cache[key] = translated_title
                print(f"Islendi: {title}")
            else:
                print(f"Atlandi (cache'e yazilmadi): {title}")
            # Ücretsiz API'de hız limitine takılmamak için kısa bekleme
            time.sleep(0.3)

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

    mode = f"Ozel Endpoint ({ENDPOINT})" if ENDPOINT else "MyMemory Bulut API"
    print(f"\nTamamlandi! Mod: {mode} | {len(output)} haber islendi.")
    print(f"Cikti: {OUTPUT_EN}")


if __name__ == "__main__":
    main()
