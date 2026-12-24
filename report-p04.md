# Отчёт по практической работе №4: Исследование HTTP-запросов CloudTasks

- **Студент:** Диас Жумагулов (`masamunek26-gif`)
- **Репозиторий:** https://github.com/masamunek26-gif/cloudtasks-dias
- **Проект:** CloudTasks, версия `0.2.0`

## 1. Цель работы

Изучить формирование и разбор HTTP-запросов и ответов в приложении CloudTasks на FastAPI: проверить методы `GET`, `POST`, `PUT`, `DELETE`, параметры пути (`path`), строку запроса (`query`), тело запроса в формате `JSON`, заголовки, а также различить HTTP-ошибки (`404`, `405`, `422`) и отсутствие соединения при остановленном сервере.

## 2. Выполненные изменения

- Добавлен модуль `app/api/http_lab.py` с группой учебных маршрутов `APIRouter(prefix="/lab", tags=["HTTP laboratory"])`:
  - `GET /lab/message` (query-параметр `text`, по умолчанию `"hello"`)
  - `GET /lab/messages/{message_id}` (параметр пути `message_id: int`)
  - `POST /lab/message` (тело `MessageIn` с обязательным полем `text: str`)
  - `PUT /lab/message` (тело `MessageIn`)
  - `DELETE /lab/message`
- В `app/main.py` подключён `http_lab_router` через `app.include_router(http_lab_router)`. Прежний `router` из `app/api/routes.py` сохранён.
- В Swagger UI (`/docs`) отображаются все **9 операций**: 4 прежние (`default`) и 5 учебных (`HTTP laboratory`).

## 3. Таблица проверок HTTP-запросов

| № | Запрос / проверка | Способ передачи данных | HTTP-код | Фактический ответ (основная часть) | Вывод |
|---|---|---|---|---|---|
| 1 | `GET /lab/message` | Без параметров (значение по умолчанию) | `200` | `{"method":"GET","text":"hello"}` | Возвращено значение по умолчанию `hello`. |
| 2 | `GET /lab/message?text=masamunek26-gif` | Query-параметр (`?text=...`) | `200` | `{"method":"GET","text":"masamunek26-gif"}` | Строка запроса успешно прочитана сервером. |
| 3 | `GET /lab/message` (`--get --data-urlencode 'text=hello world'`) | Query-параметр с URL-кодированием пробела | `200` | `{"method":"GET","text":"hello world"}` | Кодирование URL корректно передало пробел в значении. |
| 4 | `GET /lab/messages/7` | Параметр пути (`{message_id}`) | `200` | `{"method":"GET","message_id":7}` | Идентификатор пути принят и возвращён как число (`int`). |
| 5 | `POST /lab/message` (`{"text":"hello"}` / `{"text":"dias test"}`) | JSON в теле запроса, `Content-Type: application/json` | `200` | `{"method":"POST","text":"hello","saved":false}` (в `/docs`: `{"method":"POST","text":"dias test","saved":false}`) | Сервер принял JSON; `saved: false` означает отсутствие сохранения. |
| 6 | `PUT /lab/message` (`{"text":"updated"}`) | JSON в теле запроса, `Content-Type: application/json` | `200` | `{"method":"PUT","text":"updated","saved":false}` | Метод `PUT` обработан, но данные в хранилище не сохраняются. |
| 7 | `DELETE /lab/message` | Без тела | `200` | `{"method":"DELETE","deleted":false}` | Метод `DELETE` выполнен; `deleted: false` подтверждает отсутствие удаления. |
| 8 | `GET /missing` | Несуществующий путь | `404` | `{"detail":"Not Found"}` | Сервер работает, но запрошенный маршрут не зарегистрирован. |
| 9 | `POST /health` | Неподдерживаемый метод для существующего пути | `405` | `{"detail":"Method Not Allowed"}` (заголовок `Allow: GET`) | Путь `/health` существует, но разрешён только метод `GET`. |
| 10 | `POST /lab/message` (`{}`) | Пустой JSON без обязательного поля `text` | `422` | `{"detail":[{"type":"missing","loc":["body","text"],"msg":"Field required","input":{}}]}` | Ошибка валидации FastAPI: отсутствует обязательное поле в теле. |
| 11 | `GET /lab/messages/abc` | Нечисловое значение параметра пути | `422` | `{"detail":[{"type":"int_parsing","loc":["path","message_id"],"msg":"Input should be a valid integer, unable to parse string as an integer","input":"abc"}]}` | Ошибка валидации FastAPI: строку `abc` нельзя преобразовать в `int`. |
| 12 | `curl -i --max-time 5 http://127.0.0.1:8000/health` (сервер остановлен) | Остановленный процесс Uvicorn | ответ не получен | `curl: (7) Failed to connect to 127.0.0.1 port 8000 after 0 ms: Couldn't connect to server` | Это ошибка соединения, а не код `404`: запрос не дошёл до сервера. |

## 4. Наблюдения и ответы на вопросы

1. **Разница между параметром пути и query-параметром:** в `/lab/messages/7` число `7` является частью самого маршрута (`{message_id}`), а в `/lab/message?text=masamunek26-gif` параметр передаётся после знака `?` в строке запроса.
2. **Отсутствие сохранения данных:** после выполнения `POST /lab/message`, `PUT /lab/message` и `DELETE /lab/message` повторный запрос `GET /lab/message` по-прежнему возвращает `{"method":"GET","text":"hello"}`. Учебные обработчики `/lab` не работают с базой данных и не хранят состояние.
3. **HTTP-ошибка vs остановка сервера:** коды `404`, `405` и `422` приходят от работающего сервера. При остановке Uvicorn через `Ctrl+C` клиент вообще не получает HTTP-ответ (`curl: (7) Failed to connect...`). После повторного запуска `python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload` работа `/health`, `/info` и `/lab` полностью восстановлена.
4. **Дополнительная проверка (некорректный JSON):** при отправке в `POST /lab/message` синтаксически неверного JSON (двойные фигурные скобки) FastAPI возвращает `422` с типом `json_invalid` и сообщением `JSON decode error`, тогда как при валидном пустом объекте `{}` возвращается `type: "missing"` (`Field required`).
5. **Сохранение прежних маршрутов:** четыре базовых маршрута (`/`, `/health`, `/about`, `/info`) работают без изменений и возвращают прежние коды `200` и структуры JSON.

## 5. Подтверждения

- Успешный `POST /lab/message` в `/docs` (код `200`, `content-type: application/json`, тело `{"method":"POST","text":"dias test","saved":false}`).
- Ошибка `422` при `POST /lab/message` с `{}` (видно `detail`, `"loc": ["body", "text"]`, `"msg": "Field required"`).