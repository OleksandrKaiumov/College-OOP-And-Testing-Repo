[![Python application](https://github.com/OleksandrKaiumov/College-OOP-And-Testing-Repo/actions/workflows/testing-08-python.yml/badge.svg)](https://github.com/OleksandrKaiumov/College-OOP-And-Testing-Repo/actions/workflows/testing-08-python.yml) [![Manual workflow](https://github.com/OleksandrKaiumov/College-OOP-And-Testing-Repo/actions/workflows/testing-08-manual.yml/badge.svg)](https://github.com/OleksandrKaiumov/College-OOP-And-Testing-Repo/actions/workflows/testing-08-manual.yml)

# Звіт до роботи

## Тема: _Автоматизація за допомогою GitHub Actions_

### Мета роботи: _Ознайомитись з GitHub Actions, навчитись створювати workflow, запускати Python-програми та тести, передавати параметри, налаштовувати розклад і використовувати умови виконання._

---

### Виконання роботи

Опрацював завдання зі :star: з [матеріалів лабораторної роботи](https://github.com/BobasB/it_college/tree/main/notes/08_github_actions). У версії матеріалів, переглянутій 14.12.2026, позначок :fire: та окремого переліку контрольних питань немає. Додатково підготував необов'язкове завантаження покриття в Codecov.

Перед оформленням переглянув головний README, усі сім звітів з ООП та наявні звіти з тестування. Під час фінальної перевірки також переглянув новий звіт з інтеграційного тестування. Зберіг структуру звіту, нумерований опис виконання, приклади команд та висновок від першої особи.

Локально перевірив Python-команди та конфігурації workflow. Зміни ще не відправлені на GitHub, тому віддалені запуски, скріншоти вкладки `Actions` та здача у Google Classroom залишаються невиконаними. Баджі зверху показуватимуть статус після публікації й запуску відповідних workflow.

1. :star: Ознайомився з [шаблоном Python application](https://github.com/actions/starter-workflows/blob/main/ci/python-app.yml) та підготував на його основі [testing-08-python.yml](../../.github/workflows/testing-08-python.yml). Файл створив локально; через кнопку `Configure` у вебінтерфейсі шаблон не додавав.

   Розібрав основні кроки шаблону:

   | Крок | Призначення |
   | --- | --- |
   | `actions/checkout` | Отримує файли репозиторію на runner |
   | `actions/setup-python` | Налаштовує потрібну версію Python |
   | `Install dependencies` | Встановлює бібліотеки для перевірки |
   | `Lint with flake8` | Шукає помилки в Python-коді |
   | `Test with pytest` | Виконує автоматичні тести |

   Власний workflow використовує Python `3.14`, `checkout@v7`, `setup-python@v7` та `upload-artifact@v7`. Коментарями пояснив отримання коду, вибір інтерпретатора, залежності та lint. Актуальні приклади перевірив у документації [checkout](https://github.com/actions/checkout), [setup-python](https://github.com/actions/setup-python) та [upload-artifact](https://github.com/actions/upload-artifact).

   На відміну від загального шаблону, вказав конкретні файли попередньої лабораторної, щоб pytest не збирав тести з усіх папок репозиторію. Для flake8 залишив блокувальні перевірки `E9,F63,F7,F82`: синтаксис і невизначені імена. Ненульовий код завершення зупиняє перевірку.

2. :star: Додав крок запуску програми з попереднього заняття:

   ```yaml
   - name: Run Python
     run: python Testing/03_coverage/app.py
   ```

   Програма створює трикутник та виводить кількість його кутів:

   ```text
   3
   ```

   Результат фактичного локального запуску зберіг у [previous_program.txt](results/previous_program.txt).

3. :star: Створив [testing-08-manual.yml](../../.github/workflows/testing-08-manual.yml) з ручним запуском `workflow_dispatch`. Додав рядковий параметр `name`:

   ```yaml
   workflow_dispatch:
     inputs:
       name:
         description: 'Student name for the greeting'
         required: true
         default: 'Oleksandr'
         type: string
   ```

   Передав значення у [workflow_demo.py](workflow_demo.py) через змінну середовища:

   ```yaml
   - name: Send greeting
     env:
       STUDENT_NAME: ${{ inputs.name || 'Oleksandr' }}
     run: python Testing/08_github_actions/workflow_demo.py
   ```

   Для `name=Oleksandr` локально отримав `Hello, Oleksandr!`. Окремо передав рядок з лапками, `;` та `$(whoami)` і перевірив, що він надрукувався як текст. Значення параметра не підставляється у текст shell-команди. Журнали: [greeting.txt](results/greeting.txt) та [greeting_literal_input.txt](results/greeting_literal_input.txt).

4. :star: Налаштував виконання у середу о `14:17 UTC`:

   ```yaml
   schedule:
     - cron: '17 14 * * 3'
   ```

   Поля означають: `17` — хвилина, `14` — година, `*` — будь-який день місяця, `*` — будь-який місяць, `3` — середа. Узимку це `16:17` за Києвом; при UTC+3 це `17:17`. Розклад заданий у UTC, тому місцева година залежить від сезонного зміщення.

   Щоб обмежити дослід одним запуском за розкладом, додав job `disable_schedule`. Після першої спроби з подією `schedule` він виконує:

   ```bash
   gh workflow disable testing-08-manual.yml
   ```

   Цей job має `if: always() && github.event_name == 'schedule'`, тому запускається також після помилки або пропуску залежних jobs. Лише йому надав `actions: write`; інші jobs мають `contents: read`. Для команди використовується стандартний `GITHUB_TOKEN`, переданий як `GH_TOKEN`, та `GH_REPO` з назвою поточного репозиторію. [Документація вимкнення workflow](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/disable-and-enable-workflows), [дозвіл Actions write](https://docs.github.com/en/rest/actions/workflows#disable-a-workflow).

   Після успішного самовимкнення припиняться і ручні запуски цього workflow. Для подальших ручних дослідів потрібно прибрати блок `schedule`, завантажити зміну та натиснути `Enable workflow`. Якщо job самовимкнення завершиться помилкою, потрібно вимкнути workflow через меню `Actions`, щоб розклад не повторювався.

   Запуск за розкладом ще не відбувався. GitHub виконує його для workflow у типовій гілці репозиторію, час старту може затримуватись. Сам `cron` задає повторення щотижня; обмеження однією спробою забезпечує job самовимкнення. [Документація розкладу](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#onschedule).

5. :star: Створив два файли з різними значеннями `name`:

   | Файл | Назва у вкладці Actions |
   | --- | --- |
   | `testing-08-python.yml` | `Testing 08 - Python application` |
   | `testing-08-manual.yml` | `Testing 08 - Manual and scheduled workflow` |

   Обидва файли знаходяться у кореневій `.github/workflows`, тому що [GitHub шукає workflow саме там](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax). Решту файлів створив у `Testing/08_github_actions`. Наявний workflow попередньої роботи не змінював.

6. :star: Додав власні jobs. У першому workflow `previous_program` запускає програму, а `tests` встановлює залежності, перевіряє код та формує покриття. Між ними немає `needs`, тому GitHub може виконувати їх паралельно.

   У другому workflow `greeting` друкує привітання, а `extra_job` залежить від нього через `needs: greeting`. Окремі jobs призначені для необов'язкового Codecov та самовимкнення розкладу.

7. :star: Додав логічний параметр `run_extra` та використав його і для кроку, і для цілого job:

   ```yaml
   - name: Optional step
     if: ${{ inputs.run_extra == true }}
     run: echo 'The optional step was executed.'
   ```

   Очікувана поведінка GitHub після ручного запуску:

   | `run_extra` | `greeting` | `Optional step` | `extra_job` |
   | --- | --- | --- | --- |
   | `true` | Виконується | Виконується | Виконується після `greeting` |
   | `false` | Виконується | `Skipped` | `Skipped` |

   Для події `schedule` ручні параметри не передаються, тому привітання використовує запасне ім'я, а додаткові крок і job пропускаються. Це опис налаштованих умов, а не результати віддалених запусків. [Документація параметрів та умов](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax).

8. Додав баджі обох workflow у перший рядок README. Посилання містять назву мого репозиторію та відповідні YAML-файли. Статус баджа отримується з GitHub і не замінює журнал перевірки.

9. Додатково підготував інтеграцію з Codecov. Параметр `upload_codecov` за замовчуванням має значення `false`. Якщо увімкнути його вручну, окремий job перевірить наявність секрету `CODECOV_TOKEN`, виконає тести, створить XML та передасть його через `codecov/codecov-action@v5`.

   У кроці задав конкретний файл `Testing/08_github_actions/results/ci-coverage.xml`, `disable_search: true` та `fail_ci_if_error: true`. Перед використанням потрібно підключити репозиторій у Codecov і додати токен у GitHub: `Settings → Secrets and variables → Actions → New repository secret`. Секрет не потрібно записувати у файли або звіт. [Документація Codecov Action](https://github.com/codecov/codecov-action).

   Вхід у Codecov та відправлення звіту не виконував. Після першого успішного завантаження можна використати [бадж покриття](https://codecov.io/gh/OleksandrKaiumov/College-OOP-And-Testing-Repo/branch/main/graph/badge.svg) і [сторінку репозиторію у Codecov](https://codecov.io/gh/OleksandrKaiumov/College-OOP-And-Testing-Repo).

---

### Відповіді на питання

Окремих контрольних питань за посиланням немає. Нижче записав пояснення до використаних налаштувань.

1. **Чим відрізняються workflow, job та step?**

   Workflow описує автоматизацію у YAML-файлі. Job — окреме завдання на runner, а step — дія або команда всередині нього. Кроки одного job виконуються послідовно; незалежні jobs можуть виконуватись паралельно.

2. **Для чого потрібні `on`, `name` та `runs-on`?**

   `on` визначає події запуску, `name` задає назву workflow або кроку, а `runs-on` вибирає середовище job. У цій роботі використав `ubuntu-latest`; локальні команди перевірив у Windows.

3. **Як передати параметр під час ручного запуску?**

   Потрібно оголосити його у `workflow_dispatch.inputs` та звертатись через `inputs.name`. Значення `run_extra` має тип `boolean`, тому порівнюю його з `true`, без лапок.

4. **Для чого потрібні `if` та `needs`?**

   `if` дозволяє виконати або пропустити крок чи job. `needs` задає залежність між jobs. У моєму workflow `extra_job` залежить від `greeting` та додатково перевіряє `run_extra`.

5. **Чому потрібні окремі checkout і налаштування Python?**

   Кожен job на GitHub-hosted runner отримує окреме середовище. Файли та встановлені бібліотеки з іншого job автоматично не переносяться, тому потрібні кроки повторюються.

6. **Що станеться, якщо тести не пройдуть або покриття буде нижчим за `95%`?**

   Команда поверне ненульовий код, і job отримає невдалий статус. `continue-on-error` не використав. Крок з `if: !cancelled()` спробує зберегти наявні звіти також після помилки, якщо запуск не скасовано.

7. **Чим відрізняються артефакт та бадж?**

   Артефакт містить файли результатів — у моєму випадку HTML та XML покриття зі строком зберігання сім днів. Бадж показує короткий поточний статус та посилається на workflow.

8. **Чи доводять локальні перевірки, що GitHub Actions уже виконав завдання?**

   Ні. Локально перевірив Python-команди та YAML через actionlint. Тригери, розподіл jobs, пропуски умов, права токена, завантаження артефакту та самовимкнення потрібно підтвердити справжнім запуском у GitHub.

---

### Команди запуску

З кореневої папки репозиторію:

```powershell
cd Testing\08_github_actions
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe run_local_checks.py
```

Якщо `python` у Windows посилається на псевдонім Microsoft Store, можна вказати встановлений інтерпретатор. Під час виконання роботи використав:

```powershell
& 'C:\Users\Redpaw\AppData\Local\Python\pythoncore-3.14-64\python.exe' -m venv .venv
```

Скрипт [run_local_checks.py](run_local_checks.py) перевіряє код завершення кожної команди, зберігає журнали та завершується помилкою, якщо перевірка не пройшла. Дані coverage, HTML і XML записуються у папку цієї роботи. Скрипт не запускає GitHub Actions і не імітує його scheduler.

Для перевірки YAML використав офіційний [actionlint 1.7.12](https://github.com/rhysd/actionlint/releases/tag/v1.7.12). Перед запуском перевірив SHA256 архіву за контрольними сумами релізу. Команда з кореня репозиторію:

```powershell
.\Testing\08_github_actions\.tools\actionlint.exe .github/workflows/testing-08-python.yml .github/workflows/testing-08-manual.yml
```

Папка `.tools` локальна та не входить до Git; після клонування actionlint потрібно отримати окремо з офіційного релізу.

---

### Результат виконання перевірок

Перевірив роботу з `Python 3.14.7`, `pytest 9.2.0`, `coverage 7.18.0`, `pytest-cov 7.1.0`, `flake8 7.5.0` та `actionlint 1.7.12`.

| Перевірка | Фактичний локальний результат |
| --- | --- |
| Програма попередньої роботи | `3`, код завершення `0` |
| Переданий параметр | `Hello, Oleksandr!`, код `0` |
| Параметр зі спеціальними символами | Збережений і надрукований як текст, код `0` |
| Обрані перевірки flake8 | `0` знайдених помилок, код `0` |
| Pytest та unittest через pytest | `18 passed, 7 subtests passed`, код `0` |
| Покриття | `100%`, поріг `95%` досягнутий |
| Обидва YAML через actionlint | Без повідомлень про помилки, код `0` |

Фрагмент результату тестування:

```text
Name     Stmts   Miss Branch BrPart    Cover   Missing
------------------------------------------------------
app.py      14      0      4      0  100.00%
------------------------------------------------------
TOTAL       14      0      4      0  100.00%
Required test coverage of 95% reached. Total coverage: 100.00%
18 passed, 7 subtests passed in 0.23s
Exit code: 0
```

Повний вивід знаходиться у [pytest_coverage.txt](results/pytest_coverage.txt), [flake8.txt](results/flake8.txt), [actionlint.txt](results/actionlint.txt) та [environment.txt](results/environment.txt). XML зберіг у [ci-coverage.xml](results/ci-coverage.xml), HTML можна відкрити локально у `htmlcov/index.html` після виконання скрипта.

---

### Перевірка у GitHub та здача роботи

Ці дії ще потрібно виконати після відправлення підготовлених файлів у `main`:

1. Відкрити [Actions мого репозиторію](https://github.com/OleksandrKaiumov/College-OOP-And-Testing-Repo/actions) та перевірити появу обох назв. Зберегти скріншот списку workflow у папку цієї роботи.
2. Дочекатись виконання `Testing 08 - Python application`, відкрити jobs `previous_program` і `tests`, перевірити журнали та артефакт `testing-08-coverage`. Зберегти скріншот графа jobs і результатів.
3. Запустити ручний workflow з `name=Oleksandr`, `run_extra=true`, `upload_codecov=false`. Потім повторити з `run_extra=false` та зберегти скріншоти виконаних і пропущених кроків/jobs. В обох ручних запусках `disable_schedule` має бути пропущений.
4. Після першої події `schedule` перевірити виконання `disable_schedule` та вимкнений стан workflow. Якщо самовимкнення не спрацювало, вимкнути його вручну. Для поновлення лише ручного запуску спочатку видалити блок `schedule`.
5. Додати отримані скріншоти до README та завантажити їх у репозиторій. На момент локальної підготовки скріншотів GitHub немає, тому не підставляв замість них інші зображення.
6. :star: Скопіювати [посилання на папку роботи](https://github.com/OleksandrKaiumov/College-OOP-And-Testing-Repo/tree/main/Testing/08_github_actions), перевірити його доступність та надіслати у відповідне завдання Google Classroom. Поки зміни не опубліковані, посилання ще не веде на нові файли.
7. :star: Після перевірки викладачем переглянути оцінку у Google Classroom. Цей пункт залежить від викладача.

Створення файлів, локальний запуск та перевірку YAML виконав. Віддалені запуски, скріншоти, завантаження у Codecov та здачу роботи не позначав як виконані.

---

### Структура роботи

```text
08_github_actions/
├── .gitignore
├── requirements-dev.txt
├── workflow_demo.py
├── run_local_checks.py
├── README.md
└── results/
    ├── environment.txt
    ├── previous_program.txt
    ├── greeting.txt
    ├── greeting_literal_input.txt
    ├── flake8.txt
    ├── pytest_coverage.txt
    ├── actionlint.txt
    └── ci-coverage.xml

../../.github/workflows/
├── testing-08-python.yml
└── testing-08-manual.yml
```

Віртуальне середовище, actionlint, кеші, `.coverage` та HTML-звіт виключив з відстеження через локальний `.gitignore`. Текстові результати та XML залишив для перевірки виконаної роботи.

---

### Висновок:

- Ознайомився зі структурою workflow, jobs та steps у GitHub Actions.
- Підготував автоматичний запуск програми з попередньої роботи та тестів з порогом покриття `95%`.
- Додав ручні параметри, залежність між jobs та умови виконання кроку й завдання.
- Налаштував розклад і самовимкнення після першої спроби за розкладом.
- Локально перевірив Python-команди та обидва workflow через actionlint. Для завершення роботи залишилось підтвердити результати у GitHub, додати скріншоти та здати посилання.
---
