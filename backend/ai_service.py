from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

import requests

from backend.config import Config


class AIServiceError(RuntimeError):
    pass


@dataclass
class AIResponse:
    text: str
    model: str
    provider: str
    fallback: bool


class OpenAIService:
    def __init__(self) -> None:
        self.api_key = Config.OPENAI_API_KEY
        self.model = Config.OPENAI_MODEL
        self.base_url = Config.OPENAI_BASE_URL.rstrip("/")
        self.fallback_mode = Config.AI_FALLBACK_MODE

    @property
    def configured(self) -> bool:
        return bool(self.api_key)

    def ask(
        self,
        *,
        question: str,
        results: Iterable[dict],
        language: str = "ru",
        task: str = "answer",
    ) -> AIResponse:
        results_list = list(results)

        context_lines = []
        for item in results_list:
            context_lines.append(
                f"- [{item.get('id')}] {item.get('title')} | {item.get('category')} | {item.get('language')}\n"
                f"  {item.get('text')}"
            )

        context_block = (
            "\n".join(context_lines)
            if context_lines
            else "No search results were provided."
        )

        system = (
            "You are an AI analyst inside a multilingual search application. "
            "Answer only using the provided search results when possible. "
            "If data is insufficient, say so clearly. "
            "Be concise, practical, and structured."
        )

        user = (
            f"Task type: {task}.\n"
            f"Response language: {language}.\n"
            f"User request: {question}\n\n"
            f"Search results context:\n{context_block}"
        )

        if not self.configured:
            if self.fallback_mode:
                return self._fallback_answer(
                    question=question,
                    results=results_list,
                    language=language,
                    task=task,
                )
            raise AIServiceError("OPENAI_API_KEY is not configured in backend/.env")

        payload = {
            "model": self.model,
            "input": [
                {
                    "role": "system",
                    "content": [
                        {
                            "type": "input_text",
                            "text": system,
                        }
                    ],
                },
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "input_text",
                            "text": user,
                        }
                    ],
                },
            ],
            "store": False,
        }

        try:
            response = requests.post(
                f"{self.base_url}/responses",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                },
                json=payload,
                timeout=60,
            )
        except requests.RequestException as exc:
            if self.fallback_mode:
                return self._fallback_answer(
                    question=question,
                    results=results_list,
                    language=language,
                    task=task,
                )
            raise AIServiceError(f"Failed to connect to OpenAI API: {exc}") from exc

        if response.status_code >= 400:
            print("OPENAI ERROR:", response.status_code, response.text)
            if self.fallback_mode:
                return self._fallback_answer(
                    question=question,
                    results=results_list,
                    language=language,
                    task=task,
                )
            raise AIServiceError(
                f"OpenAI API error {response.status_code}: {response.text[:500]}"
            )

        data = response.json()

        text = data.get("output_text", "").strip()
        if not text:
            text = self._extract_text_from_output(data)

        if not text:
            if self.fallback_mode:
                return self._fallback_answer(
                    question=question,
                    results=results_list,
                    language=language,
                    task=task,
                )
            raise AIServiceError("OpenAI returned an empty response")

        return AIResponse(
            text=text,
            model=self.model,
            provider="openai",
            fallback=False,
        )

    def _extract_text_from_output(self, payload: dict) -> str:
        chunks: list[str] = []

        for output in payload.get("output", []):
            for content in output.get("content", []):
                if isinstance(content, dict):
                    text = content.get("text")
                    if text:
                        chunks.append(text)

        return "\n".join(chunks).strip()

    def _fallback_answer(
        self,
        *,
        question: str,
        results: list[dict],
        language: str,
        task: str,
    ) -> AIResponse:
        if not results:
            text = {
                "ru": "Нет результатов поиска. Сначала выполни поиск, потом задавай вопрос AI.",
                "uk": "Немає результатів пошуку. Спочатку виконай пошук, а потім став питання AI.",
                "en": "No search results available. Run search first, then ask AI.",
                "cs": "Nejsou k dispozici žádné výsledky. Nejprve spusť vyhledávání a pak se zeptej AI.",
            }.get(language, "No search results available. Run search first, then ask AI.")
            return AIResponse(
                text=text,
                model="local-fallback",
                provider="local",
                fallback=True,
            )

        top = results[:3]

        if task == "summary":
            joined = " ".join(item.get("text", "") for item in top)
            text = self._format_summary(top=top, joined=joined, language=language)
        elif task == "translate":
            joined = " ".join(item.get("title", "") for item in top)
            text = self._format_translate(joined=joined, language=language)
        else:
            text = self._format_answer(question=question, top=top, language=language)

        return AIResponse(
            text=text,
            model="local-fallback",
            provider="local",
            fallback=True,
        )

    def _format_summary(self, *, top: list[dict], joined: str, language: str) -> str:
        if language == "uk":
            return (
                "Короткий AI-підсумок (fallback): "
                f"знайдено {len(top)} релевантні матеріали. Основна тема — {top[0].get('title')}. "
                f"Ключова ідея: {joined[:240]}"
            )
        if language == "en":
            return (
                "Short AI summary (fallback): "
                f"{len(top)} relevant items found. Main topic: {top[0].get('title')}. "
                f"Key idea: {joined[:240]}"
            )
        if language == "cs":
            return (
                "Krátké AI shrnutí (fallback): "
                f"nalezeny {len(top)} relevantní položky. Hlavní téma: {top[0].get('title')}. "
                f"Hlavní myšlenka: {joined[:240]}"
            )
        return (
            "Краткий AI-итог (fallback): "
            f"найдено {len(top)} релевантных материалов. Главная тема: {top[0].get('title')}. "
            f"Ключевая идея: {joined[:240]}"
        )

    def _format_translate(self, *, joined: str, language: str) -> str:
        if language == "uk":
            return f"Fallback-переклад заголовків: {joined}"
        if language == "en":
            return f"Fallback translation of titles: {joined}"
        if language == "cs":
            return f"Fallback překlad názvů: {joined}"
        return f"Fallback-перевод заголовков: {joined}"

    def _format_answer(self, *, question: str, top: list[dict], language: str) -> str:
        bullet_lines = "\n".join(
            f"- {item.get('title')}: {item.get('text')}" for item in top
        )

        if language == "uk":
            return (
                f"Питання: {question}\n\n"
                "Відповідь на основі знайдених матеріалів:\n"
                f"{bullet_lines}\n\n"
                "Примітка: це локальний fallback без OpenAI API ключа."
            )
        if language == "en":
            return (
                f"Question: {question}\n\n"
                "Answer based on the retrieved materials:\n"
                f"{bullet_lines}\n\n"
                "Note: this is a local fallback because no OpenAI API key is configured."
            )
        if language == "cs":
            return (
                f"Dotaz: {question}\n\n"
                "Odpověď na základě nalezených materiálů:\n"
                f"{bullet_lines}\n\n"
                "Poznámka: jde o lokální fallback bez OpenAI API klíče."
            )
        return (
            f"Вопрос: {question}\n\n"
            "Ответ на основе найденных материалов:\n"
            f"{bullet_lines}\n\n"
            "Примечание: это локальный fallback без OpenAI API ключа."
        )