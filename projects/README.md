 # Портфолио проектов
 
 Репозиторий содержит 4 проекта. Ниже — коротко, что сделано, и схема структуры.
 
 ## Проекты
 
 ### 1) Inventor Automatization — интеграция с Autodesk Inventor
 Папка: `inventor-automatization_forTests/`
 
 Состав:
 
 - `inventor-backend/` — backend на FastAPI для:
   - загрузки/чтения файлов,
   - запросов BOM/Extended BOM,
   - экспорта в Excel,
   - интеграции с Inventor WebSocket сервером.
 - `simple-frontend-for-tests/` — простой Flask UI для ручного тестирования backend.
 - `inventor-wrapper/` — библиотека `inventor_client` для работы с Inventor WebSocket сервером (команды, таймауты, обработка ошибок) + примеры.
 
 ### 2) n8n-local — demo окружение автоматизации
 Папка: `n8n-local/`
 
 Демонстрация инфраструктурного подхода к автоматизации через Docker Compose:
 
 - n8n как инструмент автоматизации/оркестрации.
 - PostgreSQL + pgVector как основная БД (задел под сценарии с эмбеддингами/RAG).
 - pgAdmin для администрирования.
 - (опционально) MySQL + phpMyAdmin через Docker profiles.
 
 ### 3) telegram_nlp_bot — Telegram-бот с NLP и контекстом
 Папка: `telegram_nlp_bot/`
 
 Что реализовано:
 
 - Telegram-бот (python-telegram-bot).
 - NLP-анализ текста (spaCy + Transformers): ключевые слова/сущности/эмоции и контекст.
 - Память диалога в `memory.json`.
 - Режимы:
   - обычный чат,
   - приём “пачки сообщений”,
   - вопросы по пачке.
 - Интеграция с OpenAI API.
 
 Зависимости (по `requirements.txt`):
 
 - `python-telegram-bot==21.4`
 - `openai>=1.0.0`
 - `python-dotenv`, `spacy`, `transformers`, `torch`
 
 ### 4) web_site — TechShop (мини интернет-магазин, демо)
 Папка: `web_site/`
 
 Что реализовано:
 
 - Каталог товаров (демо-данные), категории, фильтрация, поиск.
 - Корзина: добавление/удаление/количество/сумма.
 - Клиентское хранение корзины в `localStorage`.
 - Серверная точка входа `index.php`:
   - отдаёт `index.html`,
   - содержит JSON API и хранит корзину в `$_SESSION`.
 - Публикация локального проекта через ngrok.
 
 ---
 
 ## Схема репозитория (фактическая структура)
 
 ```
 projects/
   README.md
   inventor-automatization_forTests/
     README.md
     inventor-backend/
       DIAGNOSTICS.md
       INSTALLATION.md
       README.md
       check_installation.py
       data/
       extended_bom_handler.py
       file_manager.py
       force_install_openpyxl.py
       install_dependencies.py
       inventor_integration/
       main-backend.py
       requirements.txt
       trigger.txt
       uuid_manager.py
       websocket_manager.py
     inventor-wrapper/
       README.md
       USAGE.md
       examples/
       inventor_client/
       pyproject.toml
       requirements.txt
       setup.py
     simple-frontend-for-tests/
       README.md
       frontend.log
       main-frontend.py
       requirements.txt
       templates/
   n8n-local/
     README.md
     docker-compose.yml
     data/
     data_test/
     mysql/
     n8n/
     pgadmin/
     postgres/
   telegram_nlp_bot/
     .env
     README.md
     bot.py
     memory.json
     nlp_utils.py
     requirements.txt
   web_site/
     README.MD
     Photo/
     index.css
     index.html
     index.php
     main.js
 ```
