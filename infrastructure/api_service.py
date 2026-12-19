import os
import os

os.environ["ARGOS_PACKAGES_DIR"] = r"D:\argos-packages"
os.environ["ARGOS_CHUNK_TYPE"] = "MINISBD"

import aiohttp
import asyncio
import time
import argostranslate.translate

class DictionaryApi:
    DICTIONARY_URL = (
        "https://api.dictionaryapi.dev/api/v2/entries/en/{word}"
    )

    translation_cache = {}
    CACHE_TTL = 24 * 60 * 60

    def init(self):
        self.translation_lock = asyncio.Lock()

    async def get_translation(self, session, word: str) -> str:
        word = word.strip().lower()

        cached = self.translation_cache.get(word)

        if cached:
            translation, saved_time = cached

            if time.time() - saved_time < self.CACHE_TTL:
                return translation

        try:
            translation = await asyncio.to_thread(
                argostranslate.translate.translate,
                word,
                "en",
                "ru"
            )

            translation = translation.strip()

            if translation:
                self.translation_cache[word] = (
                    translation,
                    time.time()
                )

                print("Перевод получен через Argos Translate")
                return translation

        except Exception as error:
            print("Argos Translate error:", repr(error))

        return "Перевод временно недоступен"

    async def get_word(self, word: str) -> dict:
        word = word.strip().lower()

        if not word or len(word) > 80:
            raise ValueError(
                "Введите слово длиной от 1 до 80 символов."
            )

        timeout = aiohttp.ClientTimeout(total=20)

        async with aiohttp.ClientSession(
            timeout=timeout
        ) as session:

            async with session.get(
                self.DICTIONARY_URL.format(word=word)
            ) as response:

                if response.status == 404:
                    raise LookupError(
                        "Такое слово не найдено в словаре."
                    )

                response.raise_for_status()
                dictionary_data = await response.json()

            if not dictionary_data:
                raise LookupError(
                    "Словарь не вернул данные для этого слова."
                )

            entry = dictionary_data[0]

            phonetic = entry.get("phonetic", "")
            audio = ""
            example = ""

            for item in entry.get("phonetics", []):
                if not audio and item.get("audio"):
                    audio = item["audio"]

                if not phonetic and item.get("text"):
                    phonetic = item["text"]

            for meaning in entry.get("meanings", []):
                for definition in meaning.get("definitions", []):
                    if definition.get("example"):
                        example = definition["example"]
                        break

                if example:
                    break

            translation = await self.get_translation(
                session, word
            )

        return {
            "english": word,
            "translation": translation,
            "transcription": phonetic,
            "example": example,
            "pronunciation_url": audio
        }