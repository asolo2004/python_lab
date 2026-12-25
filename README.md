Вариант 3. Десять тысяч до пятницы

Сервис принимает заявки на расходы, согласовывает или отклоняет их
и отслеживает доступный бюджет каждого отдела.


Установка

Windows (cmd)

git clone https://github.com/asolo2004/python_lab.git

cd python_lab

python -m venv .venv

.venv\Scripts\activate

pip install -r requirements-dev.txt

Linux / macOS

git clone https://github.com/asolo2004/python_lab.git

cd python_lab

python3 -m venv .venv

source .venv/bin/activate

pip install -r requirements-dev.txt

Запуск

Из корня репозитория:

python -m uvicorn app:app (или python3)

Сервис поднимется на http://127.0.0.1:8000. Документация — http://127.0.0.1:8000/docs.

По умолчанию читается examples/config.json. Чтобы передать свой файл нужно задать переменную окружения APP_CONFIG:
bash

Linux/macOS
APP_CONFIG=my_config.json python -m uvicorn app:app

Windows (cmd)
set APP_CONFIG=my_config.json && python -m uvicorn app:app

Демонстрационный сценарий, проверять в другой консоли, на предыдущей запущен сервер

1 вариант - bash, 2 - cmd

Все запросы выполняются на начальных данных из examples/config.json 
({"budgets": {"sales": 10000}}). Сервер должен быть запущен.

1. Начальное состояние

curl http://127.0.0.1:8000/state
_______________________________________
curl.exe http://127.0.0.1:8000/state

Ответ: {"remaining": {"sales": 10000}, "statuses": {}}

2. Создать заявку на 7 000
   
curl -X POST http://127.0.0.1:8000/expense-requests \
  -H "Content-Type: application/json" \
  -d '{"id": "e1", "department": "sales", "amount": 7000}'
_______________________________________
curl.exe -X POST http://127.0.0.1:8000/expense-requests -H "Content-Type: application/json" -d "{\"id\": \"e1\", \"department\": \"sales\", \"amount\": 7000}"

201: {"id": "e1", "status": "pending"}

3. Создать заявку на 4 000

curl -X POST http://127.0.0.1:8000/expense-requests \
  -H "Content-Type: application/json" \
  -d '{"id": "e2", "department": "sales", "amount": 4000}'
_______________________________________
curl.exe -X POST http://127.0.0.1:8000/expense-requests -H "Content-Type: application/json" -d "{\"id\": \"e2\", \"department\": \"sales\", \"amount\": 4000}"

201: {"id": "e2", "status": "pending"}

4. Согласовать первую заявку

curl -X PATCH http://127.0.0.1:8000/expense-requests/e1 \
  -H "Content-Type: application/json" \
  -d '{"status": "approved"}'
_______________________________________
curl.exe -X PATCH http://127.0.0.1:8000/expense-requests/e1 -H "Content-Type: application/json" -d "{\"status\": \"approved\"}"

200: {"id": "e1", "status": "approved"}

5. Попробовать согласовать вторую — не хватит бюджета

curl -X PATCH http://127.0.0.1:8000/expense-requests/e2 \
  -H "Content-Type: application/json" \
  -d '{"status": "approved"}'
_______________________________________
curl.exe -X PATCH http://127.0.0.1:8000/expense-requests/e2 -H "Content-Type: application/json" -d "{\"status\": \"approved\"}"

409: {"detail": "insufficient_budget"}

Проверка:

curl http://127.0.0.1:8000/state
_______________________________________
curl.exe http://127.0.0.1:8000/state

Ответ: {"remaining": {"sales": 3000}, "statuses": {"e1": "approved", "e2": "pending"}}

6. Отклонить вторую заявку

curl -X PATCH http://127.0.0.1:8000/expense-requests/e2 \
  -H "Content-Type: application/json" \
  -d '{"status": "rejected"}'
_______________________________________
curl.exe -X PATCH http://127.0.0.1:8000/expense-requests/e2 -H "Content-Type: application/json" -d "{\"status\": \"rejected\"}"

200: {"id": "e2", "status": "rejected"}

7. Новая заявка ровно на 3 000 и её согласование

curl -X POST http://127.0.0.1:8000/expense-requests \
  -H "Content-Type: application/json" \
  -d '{"id": "e3", "department": "sales", "amount": 3000}'

curl -X PATCH http://127.0.0.1:8000/expense-requests/e3 \
  -H "Content-Type: application/json" \
  -d '{"status": "approved"}'
_______________________________________
curl.exe -X POST http://127.0.0.1:8000/expense-requests -H "Content-Type: application/json" -d "{\"id\": \"e3\", \"department\": \"sales\", \"amount\": 3000}"

curl.exe -X PATCH http://127.0.0.1:8000/expense-requests/e3 -H "Content-Type: application/json" -d "{\"status\": \"approved\"}"

Ответы: 201 {"id": "e3", "status": "pending"} и 200 {"id": "e3", "status": "approved"}.
8. Финальное состояние

curl http://127.0.0.1:8000/state
_______________________________________
curl.exe http://127.0.0.1:8000/state

Ответ: {"remaining": {"sales": 0}, "statuses": {"e1": "approved", "e2": "rejected", "e3": "approved"}}


Два запуска из одного PR (падение и починка): Падение (линтер): https://github.com/asolo2004/python_lab/actions/runs/51811376337 ; успех после исправления: https://github.com/asolo2004/python_lab/actions/runs/51812310884
