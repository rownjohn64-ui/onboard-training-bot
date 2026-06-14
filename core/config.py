import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    BOT_TOKEN = os.getenv("BOT_TOKEN")
    DATABASE_URL = os.getenv("DATABASE_URL")
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
    TRAINING_TOPIC = os.getenv("TRAINING_TOPIC", "Обучение")
    TRAINING_MATERIAL = os.getenv("TRAINING_MATERIAL", "")
    TRAINING_MATERIAL_FILE = os.getenv("TRAINING_MATERIAL_FILE", "")
    QUIZ_QUESTION_COUNT = int(os.getenv("QUIZ_QUESTION_COUNT", "5"))
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

    @property
    def training_material(self) -> str:
        if self.TRAINING_MATERIAL_FILE and os.path.exists(self.TRAINING_MATERIAL_FILE):
            with open(self.TRAINING_MATERIAL_FILE, "r", encoding="utf-8") as f:
                return f.read()
        return self.TRAINING_MATERIAL


config = Config()