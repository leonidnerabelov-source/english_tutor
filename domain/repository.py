from abc import ABC, abstractmethod
from domain.word import Word


class WordRepository(ABC):
    @abstractmethod
    def add(self, user_id: int, word: Word) -> None:
        pass

    @abstractmethod
    def get_all(self, user_id: int) -> list[Word]:
        pass

    @abstractmethod
    def remove(self, user_id: int, word_id: int) -> bool:
        pass
