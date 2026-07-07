# World AI Search — community edition

Добавлено:
- добавление своих статей через форму;
- фото статьи по URL;
- лайки;
- комментарии;
- удаление комментариев в режиме admin;
- более современный UI;
- AI summary / Ask AI сохранены.

## Backend

```powershell
cd C:\Users\UNPal\OneDrive\Desktop\world-ai-search-openai
python -m venv backend\.venv
.\backend\.venv\Scripts\activate
pip install -r backend\requirements.txt
python -m backend.app
```

Backend: http://127.0.0.1:5000

## Frontend

```powershell
cd C:\Users\UNPal\OneDrive\Desktop\world-ai-search-openai\frontend
npm install
npm run dev
```

Frontend: http://localhost:5173

## .env

Создай файл `backend/.env` и вставь свои ключи:

```env
OPENAI_API_KEY=your_openai_key
OPENAI_MODEL=gpt-4.1-mini
AI_FALLBACK_MODE=true
```

Не отправляй `.env` в GitHub и не показывай ключи в чате.


## Community upgrade

В этой версии добавлены функции для усиления дипломной работы:

- добавление собственных статей с фото по URL;
- лайки для статей;
- сохранение статей в избранное;
- рейтинг статей от 1 до 5;
- комментарии под материалами;
- лайки комментариев;
- роль `admin` для удаления статей и комментариев;
- панель статистики: статьи, комментарии, лайки, сохранения, просмотры, средний рейтинг;
- сортировка материалов по релевантности, лайкам, комментариям и рейтингу;
- AI summary / Ask AI по найденным материалам.

### Backend

```powershell
cd C:\Users\UNPal\OneDrive\Desktop\world-ai-search-community-plus
python -m venv backend\.venv
.\backend\.venv\Scripts\activate
pip install -r backend\requirements.txt
python -m backend.app
```

### Frontend

```powershell
cd C:\Users\UNPal\OneDrive\Desktop\world-ai-search-community-plus\frontend
npm install
npm run dev
```
