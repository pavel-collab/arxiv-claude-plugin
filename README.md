# arxiv-claude-plugin

[![Python](https://img.shields.io/badge/python-3.10+-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Claude Code](https://img.shields.io/badge/Claude%20Code-plugin-D97706?logo=anthropic&logoColor=white)](https://claude.ai/code)
[![SQLite](https://img.shields.io/badge/SQLite-local%20db-003B57?logo=sqlite&logoColor=white)](https://sqlite.org/)
[![Telegram](https://img.shields.io/badge/Telegram-notifications-2CA5E0?logo=telegram&logoColor=white)](https://core.telegram.org/bots)
[![ArXiv](https://img.shields.io/badge/ArXiv-RSS-B31B1B?logo=arxiv&logoColor=white)](https://arxiv.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Last Commit](https://img.shields.io/github/last-commit/YOUR_USERNAME/arxiv-claude-plugin)](https://github.com/YOUR_USERNAME/arxiv-claude-plugin/commits)
[![Stars](https://img.shields.io/github/stars/YOUR_USERNAME/arxiv-claude-plugin?style=social)](https://github.com/YOUR_USERNAME/arxiv-claude-plugin/stargazers)

Claude Code plugin для мониторинга ArXiv-статей: автоматический импорт через RSS, классификация и оценка через Claude, Telegram-уведомления.

```
ArXiv RSS ──► fetch_articles.py ──► Claude (classify + score) ──► SQLite
                                                                      │
Telegram ◄── send_telegram.py ◄── Claude (translate) ◄── get_pending.py
```

## Архитектура

Python-скрипты (`tools/`) владеют credentials и сетевой логикой. Claude выполняет только ML-логику: классификацию статей, оценку интереса и перевод аннотаций. Credentials никогда не попадают в контекст Claude.

```
/arxiv-import:
  fetch_articles.py (ArXiv RSS) → JSON → Claude классифицирует + оценивает → save_articles.py → SQLite

/arxiv-notify:
  get_pending.py (SQLite) → JSON → Claude переводит → send_telegram.py (Telegram API)
```

ArXiv RSS публичный — API-ключ не нужен. Нужны только Telegram-credentials.

## Требования

- Python 3.10+
- Claude Code CLI
- Telegram Bot: создать через @BotFather, узнать chat_id через @userinfobot

## Установка

### 1. Клонировать репозиторий

```bash
git clone <repo-url> ~/arxiv-claude-plugin
cd ~/arxiv-claude-plugin
```

### 2. Запустить установщик

```bash
bash install.sh
```

Скрипт выполняет 4 шага автоматически:
1. Создаёт `.venv` и устанавливает зависимости (`feedparser`, `python-dotenv`, `requests`)
2. Создаёт `tools/.credentials` из шаблона
3. Копирует 5 скилов в `~/.claude/skills/`
4. Добавляет `SessionStart` хук в `~/.claude/settings.json` — без перезаписи существующих хуков

### 3. Заполнить credentials

```bash
nano tools/.credentials
```

```env
TELEGRAM_BOT_TOKEN=123456789:AAxxxxx
TELEGRAM_CHAT_ID=-1001234567890
```

**Где взять:**
- `TELEGRAM_BOT_TOKEN` → @BotFather → `/newbot`
- `TELEGRAM_CHAT_ID` → добавить бота в чат → написать сообщение → открыть `https://api.telegram.org/bot<TOKEN>/getUpdates`, найти `"chat": {"id": ...}`

### 4. Перезапустить Claude Code

Хуки загружаются при старте. После перезапуска плагин готов к работе.

### Проверка установки

```bash
.venv/bin/python tools/status.py
# {"total": 0, "pending_notify": 0, "shown": 0, ...}

.venv/bin/python tools/check_schedule.py
# {"should_import": true, "hours_since_last": null, ...}

.venv/bin/python tools/fetch_articles.py --max-per-feed 3 --categories cs.AI
# [...] — массив статей из RSS
```

## Использование

Все команды работают в любом проекте — скилы установлены глобально.

### `/arxiv-import` — загрузить, классифицировать и оценить

Читает RSS-фиды ArXiv, Claude классифицирует каждую статью и оценивает её интерес по шкале 1–10, затем сохраняет не-Other в базу.

```
Загружено 87 статей из 5 фидов (cs.AI, cs.LG, cs.CL, cs.CV, cs.RO).
Классифицировано: LLM/NLP — 31, AI_RESEARCH — 24, CV — 18, RL/AGENTS — 8, Other — 6.
Сохранено новых: 72 | Обновлено: 9 | Пропущено (Other): 6
```

**Метки классификации:**

| Метка | Описание |
|---|---|
| `LLM/NLP` | Языковые модели, NLP, RAG, fine-tuning, токенизация, transformers |
| `CV` | Компьютерное зрение, изображения/видео, детекция, сегментация, диффузионные модели |
| `RL/AGENTS` | Обучение с подкреплением, AI-агенты, мультиагентные системы, робототехника |
| `AI_RESEARCH` | Другие AI/ML: архитектуры, методы обучения, оптимизация, бенчмарки, безопасность |
| `Other` | Не связано с AI — не сохраняется |

**Шкала оценки интереса (score 1–10):**

| Диапазон | Критерии |
|---|---|
| 1–3 | Тривиальные применения AI, мелкие оптимизации, узкие домены |
| 4–6 | Солидные исследования: RAG, безопасность, агенты, промышленные применения |
| 7–8 | Новые архитектуры, SOTA-результаты, значимые методологические прорывы |
| 9–10 | Прорывные методы, новые парадигмы обучения, крупные advances в LLM |

### `/arxiv-notify` — отправить уведомления в Telegram

Берёт `pending_notify` статьи в порядке убывания оценки (самые интересные первыми), Claude переводит аннотации на русский, отправляет форматированные HTML-сообщения в Telegram и помечает как `shown`.

Пример сообщения:
```
ArXiv статья:

Заголовок: Attention Is All You Need: Revisited
Авторы: Alice Smith, Bob Lee
Дата: 2026-04-24
Тема: LLM/NLP | Оценка: 9/10

Краткое содержание:
Статья предлагает новый механизм внимания, который снижает вычислительную сложность
с O(n²) до O(n log n) при сохранении качества на уровне SOTA. Метод протестирован на
задачах машинного перевода и резюмирования.

Ссылка: https://arxiv.org/abs/2604.12345
```

### `/arxiv-status` — статус пайплайна

```
📊 ArXiv Assistant Status
──────────────────────────
Всего сохранено:    87
  Ожидают отправки: 12
  Отправлено:       75

По категориям:
  LLM/NLP:    38
  AI_RESEARCH: 24
  CV:          18
  RL/AGENTS:   7

Последний импорт: 2026-04-24 14:30 (3.2ч назад)
  Загружено: 87 | Новых сохранено: 72
```

### `/arxiv-review` — интерактивный просмотр

Показывает список `pending_notify` статей (по score DESC). По каждой:
- `s <n>` — перевести и отправить статью N в Telegram сейчас
- `k` — оставить все в очереди
- `r <n>` — переклассифицировать статью N
- `score <n> <1-10>` — изменить оценку
- `x` — выйти

### `/arxiv-classify` — исправить классификацию или оценку

```
/arxiv-classify "Tool-Overuse Illusion"
```

Исправляет тип и/или оценку статьи без повторного импорта. Статус уведомления не меняется.

## SessionStart хук

При каждом запуске Claude Code хук проверяет время последнего импорта. Если прошло более 24 часов — в начало сессии добавляется напоминание:

```
[arxiv-assistant] Последний импорт был 26.3ч назад. В базе 3 ожидают отправки.
Рекомендую выполнить /arxiv-import для обновления списка статей.
```

## RSS-источники

По умолчанию фетчатся 5 категорий ArXiv:

| Категория | Описание |
|---|---|
| `cs.AI` | Artificial Intelligence |
| `cs.LG` | Machine Learning |
| `cs.CL` | Computation and Language (NLP) |
| `cs.CV` | Computer Vision and Pattern Recognition |
| `cs.RO` | Robotics |

Настройка через аргумент:
```bash
python tools/fetch_articles.py --categories cs.AI cs.LG --max-per-feed 50
```

## Структура проекта

```
arxiv-claude-plugin/
├── install.sh                  # Установщик
├── install_hook.py             # Добавляет хук в ~/.claude/settings.json
├── requirements.txt            # feedparser, python-dotenv, requests
├── manifest.json               # Метаданные плагина
├── skills/
│   ├── arxiv-import/SKILL.md
│   ├── arxiv-classify/SKILL.md
│   ├── arxiv-notify/SKILL.md
│   ├── arxiv-status/SKILL.md
│   └── arxiv-review/SKILL.md
├── hooks/
│   ├── session_start.py        # Проверяет расписание, инжектирует контекст
│   └── hooks.json              # Шаблон конфигурации хука
└── tools/
    ├── db.py                   # SQLite схема и хелперы
    ├── fetch_articles.py       # ArXiv RSS → JSON stdout
    ├── save_articles.py        # Классифицированный JSON → SQLite
    ├── get_pending.py          # pending_notify статьи → JSON stdout
    ├── mark_shown.py           # Пометить статью как shown
    ├── send_telegram.py        # Отправка HTML-сообщения в Telegram
    ├── check_schedule.py       # Проверка расписания импорта
    ├── status.py               # Агрегированная статистика
    └── .credentials.example   # Шаблон credentials
```

## Удаление

```bash
# Скилы
rm -rf ~/.claude/skills/arxiv-{import,classify,notify,review,status}

# Хук — удалить вручную из ~/.claude/settings.json:
# найти блок с "session_start.py" и пути к arxiv-claude-plugin, удалить его из массива SessionStart
```

## Безопасность

Файл `tools/.credentials` добавлен в `.gitignore` и никогда не попадает в git. Claude получает только структурированный JSON из stdout скриптов — credentials не видны ни в контексте, ни в логах.
