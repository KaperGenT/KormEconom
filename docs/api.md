# API КормЭконом

Корень API – `/api/`. Все операции принимают и возвращают JSON. Сессионный cookie передаётся браузером в пределах того же origin. Для изменяющих запросов авторизованного пользователя и для входа передаётся `X-CSRFToken`. Токен берётся из GET session и обновляется ответами POST/DELETE session.

| Метод и путь | Доступ | Запрос и результат |
|---|---|---|
| GET /api/session/ | Все | username, is_staff, csrf |
| POST /api/session/ | Все, с CSRF | username и password → состояние сессии, 200 |
| DELETE /api/session/ | Все, с CSRF | Завершение сессии, 200 |
| GET /api/producers/ и /api/producers/{id}/ | Все | Список и карточка производителя |
| POST /api/producers/ | Сотрудник | name, region, site, description → 201 |
| PUT/PATCH/DELETE /api/producers/{id}/ | Сотрудник | Обновление 200 или удаление 204 |
| GET /api/feeds/ и /api/feeds/{id}/ | Все | Список и карточка корма |
| POST /api/feeds/ | Сотрудник | producer, name, animal, composition, protein, price → 201 |
| PUT/PATCH/DELETE /api/feeds/{id}/ | Сотрудник | Обновление 200 или удаление 204 |
| POST /api/preview/ | Все | feed_ids → 2–3 развёрнутые записи корма, 200 |
| GET /api/comparisons/ и /api/comparisons/{id}/ | Владелец | Собственные подборки |
| POST /api/comparisons/ | Авторизованный | title, feed_ids → созданная подборка, 201 |
| PUT/PATCH/DELETE /api/comparisons/{id}/ | Владелец | Обновление 200 или удаление 204 |

Для `GET /api/feeds/` доступны `q` (имя, состав, производитель, регион), `animal` (cattle, poultry, pigs, sheep), `region`, `max_price` и `sort` (cheap, protein). Ответ корма содержит также `producer_name`, `region`, `animal_label`. При сохранении подборки владелец определяется по сессии. Ответ содержит `id`, `title`, `feeds` и `updated_at`. Позиции ComparisonItem создаются через список feed_ids и не управляются по отдельности.

```json
{"title":"Корма для птицы","feed_ids":[3,5]}
```

Список должен содержать 2–3 разных существующих корма одной группы. Актуальные ID берутся из каталога, пример зависит от порядка наполнения базы. Ошибки валидации и защищённого удаления возвращают 400 с сообщением в поле или `detail`. Запрет доступа или ошибка CSRF даёт 403, а неизвестная запись или чужая подборка – 404. DELETE при успехе возвращает 204, кроме завершения сессии.
