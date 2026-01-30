 # Inventor Automatization — монорепозиторий
 
 Репозиторий содержит 3 проекта, которые вместе образуют связку для интеграции с Autodesk Inventor:
 
 - **`inventor-backend/`** — FastAPI backend для загрузки/чтения файлов, запросов BOM/Extended BOM, экспорта в Excel и интеграции с Inventor WebSocket сервером.
 - **`simple-frontend-for-tests/`** — простой Flask UI для ручного тестирования backend.
 - **`inventor-wrapper/`** — Python-библиотека `inventor_client` для работы с Inventor WebSocket сервером (удобный API, команды, таймауты, обработка ошибок).
 
 ## 🧩 Архитектура (как взаимодействуют компоненты)
 
 - **Browser** → `simple-frontend-for-tests` (Flask, порт **5000**)
 - `simple-frontend-for-tests` → `inventor-backend` (HTTP API, порт **5001**)
 - `inventor-backend` → **Inventor WebSocket Server** (обычно `ws://localhost:9006/Test`)
 
 Важно: для «полной» функциональности, связанной с Autodesk Inventor (BOM/характеристики/экспорт и т.п.), должен быть доступен **WebSocket сервер**, который непосредственно управляет Inventor.
 
 ## ✅ Предварительные требования
 
 - **Windows**
 - **Python 3.8+**
 - (Опционально) **Autodesk Inventor** и WebSocket сервер (если вы тестируете команды, требующие Inventor)
 
 ## 🚀 Быстрый старт
 
 ### 1) Backend (`inventor-backend`)
 
 Установка (рекомендуется автоматическая):
 
 ```bash
 cd inventor-backend
 python install_dependencies.py
 python force_install_openpyxl.py
 python check_installation.py
 ```
 
 Запуск:
 
 ```bash
 cd inventor-backend
 python main-backend.py
 ```
 
 Backend API по умолчанию: `http://127.0.0.1:5001`
 
 ### 2) Frontend для тестов (`simple-frontend-for-tests`)
 
 Установка:
 
 ```bash
 cd simple-frontend-for-tests
 pip install -r requirements.txt
 ```
 
 Запуск:
 
 ```bash
 cd simple-frontend-for-tests
 python main-frontend.py
 ```
 
 Открыть в браузере: `http://127.0.0.1:5000`
 
 ### 3) Inventor WebSocket Server
 
 Backend ожидает сервер по адресу `ws://localhost:9006/Test`.
 
 Если сервер не запущен/недоступен, часть методов backend будет возвращать ошибки (например, `500`), а на фронте статус Inventor будет `disconnected`.
 
 ## 🧪 Проверка работоспособности
 
 - **Backend статус**: `http://127.0.0.1:5001/status`
 - **UI**: `http://127.0.0.1:5000`
 - **Тестовые страницы на фронте**:
   - `http://127.0.0.1:5000/test/status`
   - `http://127.0.0.1:5000/test/mock-data`
   - `http://127.0.0.1:5000/test/excel-export`
 
 ## 📦 `inventor-wrapper` (Python клиент для WebSocket сервера)
 
 Этот подпроект можно использовать независимо — как библиотеку для подключения к Inventor WebSocket серверу.
 
 Установка зависимостей:
 
 ```bash
 cd inventor-wrapper
 pip install -r requirements.txt
 ```
 
 Установка библиотеки в режиме разработки:
 
 ```bash
 cd inventor-wrapper
 pip install -e .
 ```
 
 Запуск примеров:
 
 ```bash
 cd inventor-wrapper
 py.exe .\examples\test_offline.py
 py.exe .\examples\interactive_cli.py
 py.exe .\examples\basic_usage.py
 py.exe .\examples\advanced_usage.py
 ```
 
 ## 📁 Структура репозитория
 
 ```
 inventor-automatization/
 ├── inventor-backend/
 │   ├── main-backend.py
 │   ├── inventor_integration/
 │   ├── extended_bom_handler.py
 │   ├── file_manager.py
 │   ├── install_dependencies.py
 │   ├── force_install_openpyxl.py
 │   ├── check_installation.py
 │   └── requirements.txt
 ├── simple-frontend-for-tests/
 │   ├── main-frontend.py
 │   ├── templates/
 │   └── requirements.txt
 └── inventor-wrapper/
     ├── inventor_client/
     ├── examples/
     ├── pyproject.toml
     └── requirements.txt
 ```
 
 ## 🐛 Типовые проблемы
 
 - **`500 Server Error` / Inventor недоступен**
   - Проверьте, что запущен WebSocket сервер и адрес совпадает с ожидаемым (`ws://localhost:9006/Test`).
 - **Excel export не работает**
   - В `inventor-backend` требуется `openpyxl`. Запустите:
     - `python force_install_openpyxl.py`
     - `python check_installation.py`
 - **Проблемы с файлами в `data/`**
   - Проверьте права доступа и наличие директории `inventor-backend/data`.
