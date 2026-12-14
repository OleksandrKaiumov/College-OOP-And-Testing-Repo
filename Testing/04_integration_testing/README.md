# Звіт до роботи

## Тема: _Інтеграційне тестування_

### Мета роботи: _Навчитись перевіряти взаємодію Flask-застосунку, бази даних SQLite та файлової системи за допомогою інтеграційних тестів з бібліотекою pytest._

---

### Виконання роботи

Виконав завдання з позначками :star: та :fire: з [матеріалів лабораторної роботи](https://github.com/BobasB/it_college/tree/main/notes/07_testing/04_integration_testing). За основу взяв [навчальний приклад](https://github.com/BobasB/it_college/tree/main/example/testing/04_integration_testing).

1. Створив окреме віртуальне середовище та встановив `Flask` і `pytest`. Роботу перевірив з `Python 3.14.7`, `Flask 3.1.3`, `pytest 9.2.0` та `SQLite 3.50.4`. Версії бібліотек записав у [requirements-dev.txt](requirements-dev.txt), а інформацію про середовище — у [environment.txt](results/environment.txt).

2. Створив [app.py](app.py). Функція `create_app` отримує шляхи до бази й JSON-файла та повертає Flask-застосунок. `init_db` створює таблицю `tasks` з полями `id` і `title`. Функція `read_tasks` читає записи з `ORDER BY id`, а `export_tasks` записує їх у файл:

   ```python
   def export_tasks(db_path: Path, export_path: Path) -> None:
       export_path.write_text(
           json.dumps(read_tasks(db_path), ensure_ascii=False, indent=2),
           encoding="utf-8",
       )
   ```

   `ensure_ascii=False` залишає українські літери у читабельному вигляді. SQLite є джерелом даних, а JSON — їх експортованою копією. Після успішного створення або видалення завдання застосунок повторно формує експорт.

3. Створив fixture `resources` у [conftest.py](conftest.py):

   ```python
   @pytest.fixture
   def resources(tmp_path):
       db_path = tmp_path / "tasks.db"
       export_path = tmp_path / "tasks.json"
       app = create_app(db_path, export_path)
       app.config["TESTING"] = True
       with app.test_client() as client:
           yield client, db_path, export_path
   ```

   Кожен тест отримує окремі шляхи та нову базу. `TESTING=True` дозволяє побачити необроблені помилки застосунку під час тестування. Базу даних і файлову систему mock-об'єктами не замінював. З'єднання SQLite закриваються через `closing`, а запис додатково виконується у контексті транзакції `connection`.

4. Перевірив створення та отримання завдань. У `test_create_task` виконав POST-запит і перевірив усі три результати:

   ```python
   response = client.post("/tasks", json={"title": "Вивчити pytest"})

   expected = {"id": 1, "title": "Вивчити pytest"}
   assert response.status_code == 201
   assert response.is_json
   assert response.get_json() == expected
   assert database_rows(db_path) == [(1, "Вивчити pytest")]
   assert exported_tasks(export_path) == [expected]
   ```

   Допоміжна функція `database_rows` відкриває окреме з'єднання та виконує SQL-запит без виклику `read_tasks`. Тому тест перевіряє фактичний запис у базі після завершення HTTP-запиту. `exported_tasks` читає файл з диска та розбирає його через `json.loads`. У `test_get_tasks` перевірив статус `200` і повний список двох завдань у відповіді, базі та файлі.

5. :star: Додав тест порожнього списку `test_export_empty_tasks`. Викликав `export_tasks` для нової бази та перевірив, що файл існує й містить JSON-масив `[]`. У таблиці немає записів, а `GET /tasks` повертає `200` та `[]`.

6. :star: Додав тест пошкодженого файла `test_export_tasks_overwrites_corrupted_json`. Спочатку створив завдання через POST, після чого навмисно записав у файл неправильний JSON:

   ```python
   export_path.write_text('{"tasks": [broken', encoding="utf-8")
   with pytest.raises(json.JSONDecodeError):
       exported_tasks(export_path)

   export_tasks(db_path, export_path)

   assert exported_tasks(export_path) == [
       {"id": 1, "title": "Відновити експорт"}
   ]
   assert database_rows(db_path) == [(1, "Відновити експорт")]
   ```

   Помилка виникає саме під час читання пошкодженого JSON. Функція експорту читає SQLite та перезаписує файл, тому після її виконання JSON знову правильний. Також перевірив відповідь GET. Пошкодження експорту не видалило завдання з бази.

7. :star: Створив тест `test_two_tasks_keep_insertion_order`. Додав завдання `Я створений першим` та `А я другим`, після чого перевірив записи:

   ```python
   assert database_rows(db_path) == [
       (1, "Я створений першим"), (2, "А я другим")
   ]
   ```

   Назви вибрав у зворотному алфавітному порядку, щоб перевірка відрізняла порядок створення від сортування за назвою. Порівняв також `id` у відповідях POST, порядок у GET та JSON-файлі. Для SQL явно використав `ORDER BY id`, тому не покладався на випадковий порядок повернення рядків.

8. :star: Додав параметризований тест `test_create_task_requires_title`. Надіслав `{}` та `{"description": "Без назви"}`. В обох випадках застосунок повернув статус `400` і повідомлення:

   ```json
   {"error": "Поле title є обов'язковим"}
   ```

   Перевірив, що таблиця залишилась порожньою, а файл експорту не створився. Додатково перевірив порожню назву, пробіли, `null`, число, логічне значення, список і словник. Ці випадки перевіряв за наявності вже створеного завдання: записи SQLite та байти JSON-файла залишились без змін.

   Для неправильного тіла POST перевірив JSON-масив, рядок, `null`, пошкоджений JSON і порожнє тіло. Усі вони повернули `400`. Перед викликом `.get()` та `.strip()` застосунок перевіряє типи даних. Окремим тестом перевірив видалення пробілів навколо правильної назви та збереження тексту з лапками й SQL-командою як звичайного рядка завдяки SQL-параметру `?`.

9. :fire: Додав маршрут `DELETE /tasks/<int:task_id>`:

   ```python
   @app.delete("/tasks/<int:task_id>")
   def delete_task(task_id: int):
       with closing(sqlite3.connect(db_path)) as connection, connection:
           cursor = connection.execute(
               "DELETE FROM tasks WHERE id = ?", (task_id,)
           )
           deleted = cursor.rowcount
       if not deleted:
           return jsonify({"error": "Завдання не знайдено"}), 404
       export_tasks(db_path, export_path)
       return jsonify({"deleted": task_id}), 200
   ```

   У тесті `test_delete_task_removes_database_row_and_export` спочатку створив два завдання та перевірив їх наявність у базі й файлі. Потім видалив перше:

   ```python
   response = client.delete("/tasks/1")

   assert response.status_code == 200
   assert response.get_json() == {"deleted": 1}
   assert database_rows(db_path) == [(2, "Залишити")]
   assert exported_tasks(export_path) == [{"id": 2, "title": "Залишити"}]
   ```

   Перевірив також GET після видалення. Друге завдання зберегло свій `id = 2`. У `test_delete_last_task_exports_empty_list` перевірив видалення останнього завдання: база стає порожньою, файл залишається та містить `[]`. Для неіснуючого `id = 999` отримав `404`, а наявні дані SQLite й байти JSON залишились без змін.

---

### Відповіді на питання

1. **Чим відрізняються юніт-тест, інтеграційний та системний тест?**

   Юніт-тест перевіряє невелику частину програми ізольовано. Інтеграційний перевіряє взаємодію компонентів. У цій роботі POST проходить через Flask-маршрут, перевірку даних, SQLite та експорт JSON. Системний тест перевіряв би застосунок у середовищі, наближеному до використання користувачем, наприклад через запущений сервер і справжній HTTP-клієнт.

2. **Чому недостатньо перевірити лише HTTP-статус?**

   Статус `201` сам по собі не доводить, що запис збережено або файл оновлено. Тому перевірив повну JSON-відповідь, окремо прочитав SQLite та завантажив JSON з диска. Під час видалення перевірив також збереження іншого завдання.

3. **Для чого потрібні `tmp_path` та окрема база?**

   Вони ізолюють тести від робочих даних і один від одного. Кожен параметризований випадок теж отримує нову папку. Тимчасовими папками керує pytest; типово він зберігає їх для останніх трьох запусків, тому вони можуть залишатися на диску після завершення тесту. Вручну видаляти робочу базу для підготовки тестів не потрібно.

4. **Чи запускає Flask test client справжній сервер?**

   Ні. Він передає запит застосунку через WSGI всередині процесу. При цьому виконуються справжні маршрути, SQL-запити та операції з файлами. Перевірку мережі, порту й розгортання ці тести не охоплюють.

5. **Що відбувається з порожнім або пошкодженим JSON?**

   Порожній список завдань експортується як `[]` — це правильний JSON. Порожній файл або неправильний JSON спричинив би `JSONDecodeError` під час `json.loads`. У тесті навмисно пошкодив вміст та перевірив цей виняток. Повторний експорт відновлює файл з SQLite, оскільки застосунок не читає завдання з JSON.

6. **Чому використав `ORDER BY id`, параметри SQL та `rowcount`?**

   `ORDER BY id` явно задає порядок завдань за їх створенням. Параметр `?` передає значення окремо від SQL-команди. `rowcount` після DELETE показує кількість видалених записів та дозволяє повернути `404`, якщо такого завдання немає.

---

### Взаємодія компонентів у тестах

| Тест | Компоненти та перевірки |
| --- | --- |
| `test_create_task` | POST → Flask → SQLite → JSON; статус `201`, тіло відповіді, запис і експорт |
| `test_get_tasks` | Два POST та GET → SQLite; статус `200`, повний список, відповідність файлу |
| `test_export_empty_tasks` | Експорт → порожня SQLite → JSON `[]`; GET повертає той самий список |
| `test_export_tasks_overwrites_corrupted_json` | POST → SQLite → файл; пошкодження, `JSONDecodeError`, повторний експорт та GET |
| `test_two_tasks_keep_insertion_order` | Два POST → SQLite з `ORDER BY id` → JSON та GET; порядок і номери записів |
| `test_create_task_requires_title` — 2 випадки | POST → валідація → `400`; порожня SQLite, відсутність експорту |
| `test_invalid_title_preserves_existing_data` — 7 випадків | Створення правильного запису, неправильний POST → `400`; незмінні SQLite та файл |
| `test_invalid_json_body` — 5 випадків | POST → розбір JSON і валідація → `400`; відсутність побічного запису |
| `test_title_is_trimmed_and_stored_as_text` | POST → обробка назви → параметризований INSERT → SQLite та JSON |
| `test_delete_task_removes_database_row_and_export` | Два POST → DELETE → SQLite → JSON та GET; видалення лише потрібного запису |
| `test_delete_last_task_exports_empty_list` | POST → DELETE → порожня SQLite → JSON `[]` та GET |
| `test_delete_missing_task_preserves_data` | POST → DELETE неіснуючого запису → `404`; незмінні SQLite та файл |

Тести експорту перевіряють взаємодію SQLite та файлової системи без окремого HTTP-маршруту експорту. Тести неправильних запитів перевіряють, що відмова Flask-маршруту не змінює сховища.

---

### Команди запуску

З кореневої папки репозиторію:

```powershell
cd Testing\04_integration_testing
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -v
.\.venv\Scripts\python.exe -m pytest test_app.py::test_create_task -v
```

Якщо `python` у Windows посилається на недоступний псевдонім Microsoft Store, можна використати шлях до встановленого інтерпретатора. Під час виконання роботи середовище створив так:

```powershell
& 'C:\Users\Redpaw\AppData\Local\Python\pythoncore-3.14-64\python.exe' -m venv .venv
```

Щоб повторити обидва запуски та зберегти журнали у `results/`:

```powershell
.\.venv\Scripts\python.exe run_tests.py
```

Скрипт [run_tests.py](run_tests.py) використовує поточний Python, записує фактичний вивід pytest і перевіряє код завершення. Для відтворюваного запуску вимикає автоматичне завантаження сторонніх pytest-плагінів.

Для ручного запуску застосунку:

```powershell
.\.venv\Scripts\python.exe app.py
```

Сервер працюватиме на `http://127.0.0.1:5000`, а дані зберігатимуться в локальній папці `data/`. Для тестів запускати сервер не потрібно. JSON-файл створюється після першої успішної зміни або явного виклику `export_tasks`.

---

### Результат виконання тестів

| Запуск | Результат | Код завершення |
| --- | --- | ---: |
| Повний набір `pytest -v` | `23 passed in 0.59s` | `0` |
| Окремо `test_create_task` | `1 passed in 0.07s` | `0` |

Фрагмент фактичного виводу:

```text
collecting ... collected 23 items

test_app.py::test_create_task PASSED
test_app.py::test_get_tasks PASSED
test_app.py::test_export_empty_tasks PASSED
test_app.py::test_export_tasks_overwrites_corrupted_json PASSED
test_app.py::test_two_tasks_keep_insertion_order PASSED
...
test_app.py::test_delete_task_removes_database_row_and_export PASSED
test_app.py::test_delete_last_task_exports_empty_list PASSED
test_app.py::test_delete_missing_task_preserves_data PASSED

============================= 23 passed in 0.59s ==============================

Exit code: 0
```

Усі 23 випадки пройшли без попереджень. Повний вивід знаходиться у [pytest_verbose.txt](results/pytest_verbose.txt), а окремий запуск — у [pytest_create_task.txt](results/pytest_create_task.txt). Час виконання під час повторного запуску може відрізнятись.

Перевірено звичайні сценарії й неправильні запити. Збій запису JSON після успішної транзакції SQLite окремо не моделював: база та файл не утворюють спільної транзакції. У такому випадку файл потрібно повторно сформувати з бази через `export_tasks`.

---

### Структура роботи

```text
04_integration_testing/
├── .gitignore
├── app.py
├── conftest.py
├── test_app.py
├── pyproject.toml
├── requirements-dev.txt
├── run_tests.py
├── README.md
└── results/
    ├── environment.txt
    ├── pytest_verbose.txt
    └── pytest_create_task.txt
```

Результат виконання коду знаходиться у [app.py](app.py) та [test_app.py](test_app.py). Віртуальне середовище, кеші та локальні робочі дані `data/` виключив з відстеження Git через `.gitignore`.

---

### Висновок:

- Ознайомився з інтеграційним тестуванням Flask-застосунку, SQLite та файлової системи.
- Навчився використовувати `tmp_path` для ізоляції ресурсів кожного тесту.
- Перевірив порожній експорт, відновлення пошкодженого JSON, порядок записів та відмову при відсутньому `title`.
- Додав видалення завдань і перевірив його результат у HTTP-відповіді, базі та JSON-файлі.
- Виконав 23 тестові випадки та зберіг фактичні результати запуску.

---
