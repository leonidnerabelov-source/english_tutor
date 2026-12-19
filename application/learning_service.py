from domain.word import Word
from domain.repository import WordRepository
from infrastructure.api_service import DictionaryApi


class LearningService:
    def __init__(self, repository: WordRepository, dictionary_api: DictionaryApi):
        self.repository = repository
        self.dictionary_api = dictionary_api

    async def find_word(self, english: str) -> dict:
        english = english.strip().lower()
        if not english or len(english) > 80:
            raise ValueError("Введите слово длиной от 1 до 80 символов.")
        return await self.dictionary_api.get_word(english)

    def save_word(self, user_id: int, data: dict) -> None:
        word = Word(
            id=0,
            english=data["english"],
            translation=data.get("translation", "Перевод не найден"),
            transcription=data.get("transcription", ""),
            example=data.get("example", ""),
            pronunciation_url=data.get("pronunciation_url", ""),
        )
        self.repository.add(user_id, word)

    def get_words(self, user_id: int) -> list[Word]:
        return self.repository.get_all(user_id)

    def delete_word(self, user_id: int, word_id: int) -> bool:
        return self.repository.remove(user_id, word_id)
