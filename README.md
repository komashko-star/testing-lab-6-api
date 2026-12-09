# Сервис расчета стоимости доставки

Этот репозиторий - это практическая работа по дисциплине "Тестирование ПО" в университете ИТМО

## Как оно работает?

Объект тестирования - API-сервис, который по информации о заказе вычисляет стоимость доставки. Стоимость доставки зависит от зоны доставки, стоимости заказа и веса товаров. API-сервис принимает адрес, который затем передается внешнему сервису "Geo Service", который возвращает зону

Тесты разделены на 4 уровня:

* `tests/unit_test.py` - юнит-тесты для проверки бизнес-правил
* `tests/api_test.py` - API-тесты для проверки API-сервиса
* `tests/contract_test.py` - контрактные тесты для проверки клиента для взаимодействия со внешним Geo Service
* `tests/system_test.py` - системные тесты для проверки API-сервис с клиентом Geo Service

## Запуск

Для запуска нужны:

* Python версии 3.11 и выше

Подготовка окружения:

*   Для Windows:

    ```ps1
    python -m venv .venv
    .venv/Scripts/Activate.ps1
    pip install -e ".[dev]"
    $env:PYTHONPATH="src"
    ```

*   Для Linux:

    ```bash
    python -m venv .venv
    source .venv/bin/activate
    pip install -e ".[dev]"
    export PYTHONPATH="src"
    ```

Запуск тестов:

```bash
pytest
```

## Ченджлог

Разработка была разделена на 2 этапа:

* Создание тестов - ([\*пулл реквест\*](https://github.com/komashko-star/testing-lab-6-api/pull/1))
* Реализация сервиса - ([\*пулл реквест\*](https://github.com/komashko-star/testing-lab-6-api/pull/2))

Последний коммит - [7e4254c3c6f605f255419f90d7fda6456fac5ca4](https://github.com/komashko-star/testing-lab-6-api/commit/7e4254c3c6f605f255419f90d7fda6456fac5ca4)
