import unittest
from unittest.mock import Mock, AsyncMock

from application.learning_service import LearningService


class LearningServiceTests(unittest.IsolatedAsyncioTestCase):
    async def test_find_word_normalizes_input(self):
        repository = Mock()
        api = Mock()
        api.get_word = AsyncMock(return_value={"english": "hello"})
        service = LearningService(repository, api)

        result = await service.find_word(" HELLO ")

        api.get_word.assert_awaited_once_with("hello")
        self.assertEqual(result["english"], "hello")

    async def test_find_word_rejects_empty_input(self):
        service = LearningService(Mock(), Mock())
        with self.assertRaises(ValueError):
            await service.find_word("   ")


if __name__ == "__main__":
    unittest.main()
