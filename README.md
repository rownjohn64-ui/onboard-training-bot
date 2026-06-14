# 🚀 Onboard Training Bot

> **AI-driven Telegram-бот для обучения сотрудников и автоматического тестирования**

Бот проводит обучение по заданному материалу, отвечает на вопросы сотрудников, автоматически генерирует тесты, проверяет ответы и сохраняет результаты в PostgreSQL.

---

## ✨ Возможности

- ✅ Обучение по любому материалу (тема и текст задаются через `.env`)
- ✅ Ответы на вопросы сотрудника с помощью LLM
- ✅ Автоматическая генерация теста
- ✅ Настраиваемое количество вопросов
- ✅ Проверка ответов и подсчёт результатов
- ✅ Итоговая оценка прохождения обучения
- ✅ Сохранение результатов в PostgreSQL
- ✅ Запуск через Docker Compose
- ✅ Асинхронная работа с базой данных
- ✅ Поддержка OpenAI API

---

## 🛠 Технологии

- Python 3.11
- python-telegram-bot
- OpenAI API
- PostgreSQL
- SQLAlchemy Async
- Docker
- Docker Compose
- AsyncPG
- Pydantic

---

## ⚡ Быстрый запуск

### 1. Клонируйте репозиторий

```bash
git clone https://github.com/rownjohn64-ui/onboard-training-bot.git
cd onboard-training-bot
```

---

### 2. Настройте окружение

Скопируйте файл `.env.example` в `.env`:

```bash
cp .env.example .env
```

Заполните переменные окружения:

```env
BOT_TOKEN=ваш_токен_от_BotFather

OPENAI_API_KEY=ваш_api_ключ
OPENAI_MODEL=gpt-4o-mini

DATABASE_URL=postgresql+asyncpg://postgres:postgres@db:5432/onboarding

TRAINING_TOPIC=Регламент работы команды
TRAINING_MATERIAL=Ваш учебный материал...

QUIZ_QUESTION_COUNT=5
```

---

### 3. Запустите проект через Docker Compose

```bash
cd docker
docker-compose up --build
```

После запуска будут подняты:

- 🤖 Telegram Bot
- 🗄 PostgreSQL Database

---

### 4. Пройдите обучение

Откройте Telegram и напишите боту:

```text
/start
```

Далее:

1. Введите имя и фамилию
2. Изучите материал
3. Задайте вопросы по теме
4. Напишите «готов»
5. Пройдите тестирование
6. Получите результат

---

## 📁 Структура проекта

```text
onboard/
├── bot/                 # Telegram обработчики
│   ├── handlers/
│   └── utils/
│
├── core/                # Конфигурация и схемы
│
├── services/
│   ├── assistant/       # Работа с LLM
│   ├── database/        # PostgreSQL
│   └── storage/         # Сессии пользователей
│
├── docker/              # Dockerfile и docker-compose
│
├── .env.example
├── requirements.txt
├── main.py
└── README.md
```

---

## 📊 Результаты тестов

После прохождения обучения результаты сохраняются в таблицу:

### `training_results`

| Поле | Описание |
|--------|----------|
| employee_name | Имя сотрудника |
| telegram_user_id | Telegram ID |
| topic | Тема обучения |
| total_questions | Всего вопросов |
| correct_answers | Правильных ответов |
| score_percent | Процент правильных ответов |
| final_summary | Итоговый комментарий AI |

---

## ⚙️ Переменные окружения

| Переменная | Описание |
|------------|----------|
| BOT_TOKEN | Токен Telegram бота |
| OPENAI_API_KEY | API-ключ OpenAI |
| OPENAI_MODEL | Используемая модель |
| DATABASE_URL | Подключение к PostgreSQL |
| TRAINING_TOPIC | Тема обучения |
| TRAINING_MATERIAL | Учебный материал |
| QUIZ_QUESTION_COUNT | Количество вопросов в тесте |

---

## 🐳 Docker

Запуск:

```bash
docker-compose up --build
```

Остановка:

```bash
docker-compose down
```

Просмотр логов:

```bash
docker-compose logs -f
```

---

## 📜 Лицензия

MIT License

---

## 👩‍💻 Автор

**Ксения Никулина**

GitHub: https://github.com/rownjohn64-ui
