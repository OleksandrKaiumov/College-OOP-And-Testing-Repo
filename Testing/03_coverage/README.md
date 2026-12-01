# Звіт до роботи

## Тема: _Покриття коду тестами_

### Мета роботи: _Ознайомитись з бібліотеками coverage та pytest-cov, навчитись вимірювати покриття рядків і розгалужень, формувати звіти та перевіряти мінімальний поріг покриття._

---

### Виконання роботи

Виконав завдання з позначками :star: та :fire: з [матеріалів лабораторної роботи](https://github.com/BobasB/it_college/tree/main/notes/07_testing/03_coverage). Також виконав дослід з тестом без `assert`.

1. Створив окреме віртуальне середовище та встановив `pytest`, `coverage` і `pytest-cov`. Роботу перевірив з `Python 3.14.7`, `pytest 9.2.0`, `coverage 7.18.0` та `pytest-cov 7.1.0`. Версії бібліотек записав у [requirements-dev.txt](requirements-dev.txt), а інформацію про середовище — у [environment.txt](results/environment.txt).

2. Створив [app.py](app.py) на основі [навчального прикладу Figure](https://github.com/BobasB/it_college/blob/main/example/testing/03_coverage/app.py). Клас підтримує квадрат, прямокутник та трикутник. Властивість `get_angles` повертає `4` для квадрата і прямокутника, `3` для трикутника та `0`, якщо тип створеного об'єкта змінили на невідомий.

3. :star: Спочатку запустив лише тест трикутника з [test_baseline.py](experiments/test_baseline.py):

   ```powershell
   .\.venv\Scripts\python.exe -m coverage erase
   .\.venv\Scripts\python.exe -m coverage run -m pytest experiments/test_baseline.py -v
   .\.venv\Scripts\python.exe -m coverage report -m --fail-under=0
   ```

   Для початкового вимірювання використав `--fail-under=0`, щоб отримати звіт навіть при покритті нижче встановленого порога. Результат:

   ```text
   Name     Stmts   Miss Branch BrPart   Cover   Missing
   -----------------------------------------------------
   app.py      14      2      4      2  77.78%   13, 16
   -----------------------------------------------------
   TOTAL       14      2      4      2  77.78%
   ```

   До доповнення тестів не виконувались рядок `13` з `return 4` та рядок `16` з `return 0`. Не були пройдені переходи `12 → 13` та `14 → 16`. Тест трикутника проходив лише хибну гілку першої умови та істинну гілку другої. Повний результат зберіг у [baseline.txt](results/baseline.txt).

4. :star: Додав параметризований тест для всіх трьох фігур у [test_app.py](test_app.py):

   ```python
   @pytest.mark.parametrize(
       ("figure_type", "expected_angles"),
       [("квадрат", 4), ("прямокутник", 4), ("трикутник", 3)],
       ids=["square", "rectangle", "triangle"],
   )
   def test_get_angles(figure_type, expected_angles):
       assert Figure(figure_type, 1).get_angles == expected_angles
   ```

   Окремо перевірив збереження атрибутів для довжин `1`, `5`, `100`, помилку для довжин `0`, `-1` та невідомих типів `"коло"`, `""`. Для винятків перевірив і клас `AssertionError`, і повідомлення.

   Щоб виконати резервний `return 0`, створив правильну фігуру, після чого змінив її відкритий атрибут `type`:

   ```python
   def test_unknown_type_uses_fallback():
       figure = Figure("квадрат", 1)
       figure.type = "коло"
       assert figure.get_angles == 0
   ```

   Створити `Figure("коло", 1)` одразу не можна, тому що конструктор перевіряє тип фігури. Після доповнення набору всі рядки та переходи властивості покриті тестами.

5. :star: Налаштував межі вимірювання у [.coveragerc](.coveragerc). Параметр `source = app` охоплює модуль `app.py`, `branch = true` вмикає вимірювання розгалужень, а `omit` виключає тести, експерименти та віртуальне середовище.

   Перевірив текстові, JSON та XML-звіти: у них є лише `app.py`. Файли `test_app.py`, `test_unittest.py` і `run_experiments.py` до відсотка покриття не входять. Налаштування pytest зберіг окремо у [pyproject.toml](pyproject.toml), а налаштування coverage — в одному файлі `.coveragerc`.

6. :star: :fire: Додав точку входу скрипта та позначив її через `pragma: no cover`:

   ```python
   if __name__ == "__main__":  # pragma: no cover
       print(Figure("трикутник", 5).get_angles)
   ```

   Це приклад коректного виключення: блок лише показує результат у консолі при прямому запуску файла. Розрахунок кількості кутів залишається у `get_angles`, яку перевіряють тести. Для порівняння вимкнув обробку позначок через тимчасову конфігурацію з порожнім `exclude_lines`, зберігши той самий повний набір pytest.

   | Вимірювання | Stmts | Miss | Branch | BrPart | Cover | Missing |
   | --- | ---: | ---: | ---: | ---: | ---: | --- |
   | Без врахування `pragma: no cover` | 16 | 1 | 6 | 1 | 90.91% | 20 |
   | З врахуванням `pragma: no cover` | 14 | 0 | 4 | 0 | 100.00% | немає |

   Без виключення не виконувався рядок `20` з `print` та перехід `19 → 20`, тому що тести імпортують модуль. Позначка виключила з розрахунку весь блок `if`, тобто рядки `19–20`. Логіку класу не виключав. Окремий прямий запуск `python app.py` повернув `3`.

   Результат порівняння зберіг у [before_pragma.txt](results/before_pragma.txt). Позначка на початку блоку виключає весь блок зі звіту, але не заважає його звичайному виконанню. [Документація виключень coverage](https://coverage.readthedocs.io/en/latest/excluding.html).

7. :fire: Встановив власний мінімальний поріг `95%` через `fail_under = 95`. Перевірив його командою:

   ```powershell
   .\.venv\Scripts\python.exe -m pytest test_app.py test_unittest.py -v --cov=app --cov-branch --cov-fail-under=95 --cov-report=term-missing
   ```

   Повний набір досягнув `100%`, команда повернула код `0`. Потім запустив з тим самим порогом лише початковий тест:

   ```powershell
   .\.venv\Scripts\python.exe -m pytest experiments/test_baseline.py --cov=app --cov-branch --cov-fail-under=95 --cov-report=term-missing
   ```

   ```text
   ERROR: Coverage failure: total of 77.78 is less than fail-under=95.00
   FAIL Required test coverage of 95% not reached. Total coverage: 77.78%
   1 passed
   Exit code: 1
   ```

   Сам тест пройшов, але команда завершилась невдало через недостатнє покриття. Результат зберіг у [threshold_failure.txt](results/threshold_failure.txt). Після досліду повторно виконав повний набір, тому підсумкові звіти містять результат `100%`.

8. :star: Згенерував HTML та XML-звіти. HTML знаходиться у `htmlcov/index.html` і призначений для перегляду людиною: у ньому можна відкрити файл та побачити виконані, пропущені й виключені рядки. XML зберіг у [coverage.xml](results/coverage.xml). Цей формат можуть читати CI-системи та сервіси аналізу покриття.

   XML містить `lines-covered="14"`, `lines-valid="14"`, `branches-covered="4"`, `branches-valid="4"`. Це підтверджує `100%` покриття рядків та розгалужень. Додатково зберіг [coverage.json](results/coverage.json), де можна перевірити номери рядків, переходи та окремі відсотки.

   Для повторної генерації після запуску тестів:

   ```powershell
   .\.venv\Scripts\python.exe -m coverage html
   .\.venv\Scripts\python.exe -m coverage xml
   Start-Process .\htmlcov\index.html
   ```

9. :fire: Додав перевірку в GitHub Actions у [coverage.yml](../../.github/workflows/coverage.yml). Workflow встановлює Python і залежності, запускає тести з `--cov-fail-under=95`, формує HTML/XML та завантажує їх як артефакт `testing-03-coverage`. Крок завантаження має `if: always()`, щоб спробувати зберегти звіти також після невдалої перевірки.

   Перевірка запускається для `push` та `pull_request`, якщо змінені файли цієї роботи або сам workflow. Також передбачив ручний запуск `workflow_dispatch`. Якщо поріг не досягнуто, команда повертає ненульовий код і job отримує невдалий статус. `continue-on-error` не використовував.

   Файл workflow розмістив у кореневій папці `.github/workflows`, оскільки [GitHub Actions шукає конфігурації саме там](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax). Решту файлів роботи створив у `Testing/03_coverage`.

   Віддалений запуск GitHub Actions у межах цієї роботи не виконував: зміни ще не відправляв на GitHub. Локально перевірив успішне досягнення порога та відмову при `77.78%`. Після відправлення змін можна порівняти артефакт CI з локальним XML: очікувані значення — `14/14` рядків та `4/4` переходів. Шляхи, час створення й тривалість запуску можуть відрізнятись.

10. Дослідив, чого coverage не доводить. У [test_without_assert.py](experiments/test_without_assert.py) написав тест, який лише викликає властивість:

    ```python
    def test_angles_without_assert():
        Figure("трикутник", 1).get_angles
    ```

    У [test_with_assert.py](experiments/test_with_assert.py) додав перевірку `assert Figure("трикутник", 1).get_angles == 3`. Запустив їх окремо з очищенням попередніх даних.

    | Тест | Покриття рядків | Покриття розгалужень | Загальний Cover |
    | --- | ---: | ---: | ---: |
    | Лише виклик | 85.71% | 50.00% | 77.78% |
    | Виклик з `assert` | 85.71% | 50.00% | 77.78% |

    Відсотки однакові, тому що виконались ті самі рядки `app.py`. Перший тест не перевіряє повернуте число: неправильний результат без винятку теж дозволив би йому пройти. Другий тест перевіряє, що для трикутника повертається саме `3`. Результати зберіг у [without_assert.txt](results/without_assert.txt) та [with_assert.txt](results/with_assert.txt). Ці навчальні приклади запускаються явно й не входять у звичайний набір тестів.

---

### Відповіді на питання

1. **Чим відрізняються line coverage та branch coverage?**

   Line coverage показує, які виконувані рядки були пройдені хоча б один раз. Branch coverage враховує напрямки умовних переходів. У початковому наборі виконано `12/14` операторів, тобто `85.71%`, та `2/4` переходів, тобто `50%`. При ввімкнених розгалуженнях колонка `Cover` враховує обидві величини: `(12 + 2) / (14 + 4) × 100 = 77.78%`.

2. **Що означають колонки звіту?**

   `Stmts` — кількість виконуваних операторів, `Miss` — кількість невиконаних, `Branch` — кількість переходів, `BrPart` — кількість частково покритих розгалужень. `Missing` показує пропущені рядки або переходи. У фінальному звіті `Miss = 0`, `BrPart = 0`, а перелік `Missing` порожній.

3. **Навіщо виконувати `coverage run`, `coverage report` та `coverage erase`?**

   `coverage run` запускає код і збирає дані у `.coverage`, а `coverage report` читає їх та показує результат. `coverage erase` очищає попередні дані. Використав його перед кожним окремим вимірюванням, щоб порівнювати незалежні запуски. Звичайний `coverage run` без `--append` замінює дані; додавання вмикається через `--append`, а у pytest-cov — через `--cov-append`.

4. **Для чого потрібні `source`, `omit` та `.coveragerc`?**

   `source` визначає програмний код, який потрібно вимірювати, `omit` прибирає задані файли з аналізу, а `.coveragerc` зберігає налаштування для повторних запусків. У цій роботі вимірюється тільки `app.py`, тому виконання самих тестів не збільшує відсоток покриття програми. [Документація налаштувань coverage](https://coverage.readthedocs.io/en/latest/config.html).

5. **Чому використав `pragma: no cover`?**

   Використав її тільки для демонстраційної точки входу з `print`. Метод `get_angles`, перевірки конструктора та резервне повернення `0` залишив у вимірюванні. Якщо точка входу матиме важливу логіку, її потрібно буде тестувати й переглянути доцільність виключення.

6. **Чому `100%` покриття не означає відсутності помилок?**

   Покриття фіксує виконання коду, але не перевіряє якість очікувань у тестах. Тести можуть не містити `assert`, очікувати неправильне значення або не перевіряти важливі вхідні дані. Навіть `100%` рядків не гарантує виконання всіх напрямків умов, їх комбінацій та всіх можливих сценаріїв.

7. **Для кого призначені HTML та XML-звіти?**

   HTML зручний розробнику для перегляду коду й підсвічених рядків у браузері. XML потрібен інструментам для автоматичного читання результатів, зокрема в CI. Текстовий звіт використав для швидкого порівняння запусків у терміналі.

---

### Команди запуску

З кореневої папки репозиторію:

```powershell
cd Testing\03_coverage
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -v --cov=app --cov-branch --cov-fail-under=95 --cov-report=term-missing --cov-report=html --cov-report=xml:results/coverage.xml
```

Якщо команда `python` у Windows посилається на недоступний псевдонім Microsoft Store, можна вказати шлях до встановленого інтерпретатора. Під час виконання роботи середовище створив так:

```powershell
& 'C:\Users\Redpaw\AppData\Local\Python\pythoncore-3.14-64\python.exe' -m venv .venv
```

Для окремого вимірювання unittest:

```powershell
.\.venv\Scripts\python.exe -m coverage erase
.\.venv\Scripts\python.exe -m coverage run -m unittest discover -p test_unittest.py -v
.\.venv\Scripts\python.exe -m coverage report -m
```

Для окремого вимірювання pytest:

```powershell
.\.venv\Scripts\python.exe -m coverage erase
.\.venv\Scripts\python.exe -m coverage run -m pytest test_app.py -v
.\.venv\Scripts\python.exe -m coverage report -m
```

Усі вимірювання, журнали, тимчасову конфігурацію для порівняння виключень і фінальні звіти можна відтворити однією командою:

```powershell
.\.venv\Scripts\python.exe run_experiments.py
```

Скрипт [run_experiments.py](run_experiments.py) перевіряє коди завершення команд, зокрема очікуваний код `1` для недостатнього покриття. Перед кожним вимірюванням очищає дані. Для ізоляції вимикає автоматичне підключення сторонніх pytest-плагінів та явно завантажує pytest-cov у відповідних запусках.

---

### Результат виконання тестів

| Набір | Результат | Покриття рядків | Покриття розгалужень | Cover | Непокриті рядки |
| --- | --- | ---: | ---: | ---: | --- |
| До доповнення: лише трикутник | 1 passed | 85.71% | 50.00% | 77.78% | 13, 16 |
| Окремо unittest | 7 tests, OK | 100.00% | 100.00% | 100.00% | немає |
| Окремо pytest | 11 passed | 100.00% | 100.00% | 100.00% | немає |
| Повний набір через pytest | 18 passed, 7 subtests passed | 100.00% | 100.00% | 100.00% | немає |

У unittest використав `subTest` для кількох значень усередині одного методу. Тому кількість тестових методів відрізняється від кількості окремих параметризованих випадків pytest, хоча набори перевіряють однакову поведінку.

Фрагмент фінального результату:

```text
Name     Stmts   Miss Branch BrPart    Cover   Missing
------------------------------------------------------
app.py      14      0      4      0  100.00%
------------------------------------------------------
TOTAL       14      0      4      0  100.00%
Coverage HTML written to dir htmlcov
Coverage XML written to file results/coverage.xml
Required test coverage of 95% reached. Total coverage: 100.00%
18 passed, 7 subtests passed
Exit code: 0
```

Повний вивід окремих запусків знаходиться у [unittest.txt](results/unittest.txt) та [pytest.txt](results/pytest.txt), а спільного запуску — у [final.txt](results/final.txt).

---

### Структура роботи

```text
03_coverage/
├── .coveragerc
├── .gitignore
├── app.py
├── test_app.py
├── test_unittest.py
├── pyproject.toml
├── requirements-dev.txt
├── run_experiments.py
├── README.md
├── experiments/
│   ├── test_baseline.py
│   ├── test_without_assert.py
│   └── test_with_assert.py
└── results/
    ├── environment.txt
    ├── baseline.txt / baseline.json
    ├── before_pragma.txt / before_pragma.json
    ├── unittest.txt / unittest.json
    ├── pytest.txt / pytest.json
    ├── without_assert.txt / without_assert.json
    ├── with_assert.txt / with_assert.json
    ├── threshold_failure.txt
    ├── final.txt
    ├── coverage.json
    └── coverage.xml
```

Файл CI знаходиться у `../../.github/workflows/coverage.yml`. Віртуальне середовище, `__pycache__/`, `.coverage`, `htmlcov/`, `.pytest_cache/` та тимчасову конфігурацію виключив з відстеження через локальний `.gitignore`. HTML можна згенерувати локально або завантажити з артефакту майбутнього запуску CI; до репозиторію його додавати не потрібно.

---

### Висновок:

- Ознайомився з вимірюванням покриття рядків та розгалужень за допомогою `coverage` і `pytest-cov`.
- Додав тести для всіх фігур, неправильних даних та резервної гілки й отримав `100%` покриття вимірюваного коду.
- Попрактикувався у формуванні текстових, HTML, XML та JSON-звітів.
- Перевірив мінімальний поріг `95%` для повного та неповного наборів тестів і додав workflow для CI.
- Дослідив коректне виключення точки входу та переконався, що однаковий відсоток покриття не означає однакову якість тестів.
---
