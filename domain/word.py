from dataclasses import dataclass


@dataclass
class Word:
    id: int
    english: str
    translation: str
    transcription: str = ""
    example: str = ""
    pronunciation_url: str = ""
