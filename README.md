# Курсовая работа: каталог фильмов и сериалов

**Вариант:** 1
**Python:** 3.13
**Django:** 5.2.20
**Django REST framework:** 3.16.1

## Установка и запуск локально в Windows

Установите Python 3.13 и откройте папку проекта в VS Code. В терминале PowerShell из корня проекта выполните:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Если PowerShell блокирует активацию окружения, выполните команду ниже и повторите активацию:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

После запуска откройте каталог: <http://127.0.0.1:8000/api/movies/>. Админка доступна по адресу <http://127.0.0.1:8000/admin/>.

### Подготовка данных для демонстрации

После создания администратора войдите в `/admin/` и добавьте:

1. Жанр «Драма».
2. Фильм «Орбита»: год выпуска `2020`, продолжительность `124` минуты, сериал — нет, в архиве — нет; выберите жанр «Драма».
3. В разделе пользователей создайте обычных пользователей `anna` и `boris`. Задайте им пароли при создании.

Для входа в browsable API откройте <http://127.0.0.1:8000/api-auth/login/> и войдите под созданным пользователем.

### Примеры API

Войдите как `anna` и отправьте:

```http
POST /api/reviews/
Content-Type: application/json

{"movie": 1, "rating": 10, "text": "Точный финал"}
```

При существующем фильме с `id=1` ожидаемый ответ — `201 Created`.

Для проверки ошибки отправьте оценку `11`:

```http
POST /api/reviews/
Content-Type: application/json

{"movie": 1, "rating": 11, "text": "Оценка выше максимальной"}
```

Ожидаемый ответ — `400 Bad Request`; отзыв не должен появиться в базе.

## Автоматические тесты

Из активированного виртуального окружения выполните:

```powershell
python manage.py test films
```

## Проверка качества кода

Установите Pylint и плагин для Django:

```powershell
python -m pip install pylint pylint-django
```

Запустите проверку из корня проекта:

```powershell
python -m pylint config films
```

Команда проверяет собственный код в папках `config/` и `films/`. Служебный `manage.py` и автоматически созданные миграции исключены настройками `.pylintrc`. Требуемая оценка — не ниже `9/10`; последний зафиксированный результат проекта — `10.00/10`.

## Запуск в Docker

Установите Docker Desktop для Windows и запустите его. Docker Desktop должен работать через WSL 2; если Windows сообщает, что аппаратная виртуализация отключена, включите её в UEFI/BIOS.

Из корня проекта выполните:

```powershell
docker compose -f docker-compose.yml up --build
```

При запуске контейнер применяет миграции и запускает сервер. Откройте <http://127.0.0.1:8000/api/movies/>. Для создания администратора откройте второй терминал в папке проекта и выполните:

```powershell
docker compose -f docker-compose.yml exec web python manage.py createsuperuser
```

Затем войдите в админку по адресу <http://127.0.0.1:8000/admin/> и добавьте демонстрационные данные так, как описано выше. Данные Docker хранятся в постоянном томе `django_data`. Остановить контейнер можно сочетанием `Ctrl+C`.
