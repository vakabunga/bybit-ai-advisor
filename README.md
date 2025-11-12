# README: Гибридная модель Агент-советник

Это телеграм-бот — гибридный агент-советник для торговли на бирже Bybit через API, использующий Python и `python-telegram-bot`.

## Структура проекта

- `main.py` — запуск и инициализация
- `config.py` — конфигурация
- `requirements.txt` — зависимости
- Модули:
  - `modules/bybitapi.py` — работа с Bybit API
  - `modules/telegrambot.py` — обработка событий Telegram
  - `modules/analyzer.py` — анализатор рынка
  - `modules/scorer.py` — скоринг оппортюнити
  - `modules/executor.py` — исполнение торговых операций
  - `database/dbmanager.py`, `models.py` — БД и ORM
  - `strategies/pumpdetector.py`, `volumeanalyzer.py`, `riskmanager.py` — стратегии и риск
  - `utils/logger.py`, `notifications.py`, `helpers.py` — служебные функции

## Готовый функционал

- Интеграция с Bybit API (Read-Only)
- Мониторинг рынка, поиск exit-оппортюнити, алерты в Telegram
- Команды Telegram: `start`, `status`, `positions`, `PnL`, настройки, история, статистика
- Алгоритмы exit: Pump Detection, Volume Spike, Technical Reversal, Time-based
- SQLite база данных для позиций
- Все модули работают в тестовом SIMULATIONMODE

## TODO / План

- Расширить API до Trade-режима, добавить исполнение ордеров и переводы
- Реализовать расширенные настройки через Telegram
- Добавить стратегии/индикаторы в анализатор
- Улучшить команды истории, статистики, performance
- Отладить ошибки и логирование
- Перевести на Spot+Futures
- Улучшить документацию — добавить пошаговое руководство по запуску

## Быстрый старт

1. Установите зависимости:
`pip install -r requirements.txt`
2. Создайте `.env` с ключами и настройками (см. env.example)
3. Запустите проект:
`python main.py`

Проект в активной разработке, смотрите TODO и roadmap внутри файла!
