def format_quiz_result(correct: int, total: int, score_percent: float) -> str:
    """Форматирование результата теста"""
    if score_percent >= 80:
        emoji = "🏆 Отлично!"
    elif score_percent >= 60:
        emoji = "👍 Хорошо!"
    elif score_percent >= 40:
        emoji = "📚 Неплохо, но есть над чем работать!"
    else:
        emoji = "📖 Рекомендуем повторить материал!"

    return f"""{emoji}

✅ Правильных ответов: {correct}/{total}
📊 Процент: {score_percent}%"""


def validate_name(name: str) -> bool:
    """Проверка имени (не пустое и не слишком длинное)"""
    if not name or len(name.strip()) == 0:
        return False
    if len(name) > 100:
        return False
    return True


def extract_ready_for_quiz(response: str) -> bool:
    """Извлечение признака готовности к тесту из ответа AI"""
    import json
    try:
        # Пытаемся найти JSON в ответе
        if "ready_for_quiz" in response.lower():
            # Ищем JSON блок
            start = response.find("{")
            end = response.rfind("}") + 1
            if start != -1 and end != 0:
                json_str = response[start:end]
                data = json.loads(json_str)
                return data.get("ready_for_quiz", False)
    except:
        pass
    return False