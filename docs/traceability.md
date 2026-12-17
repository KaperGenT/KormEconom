# Матрица трассируемости

| Артефакт | Где описан | Где реализован |
|---|---|---|
| A0 | A-0, IDEF0 | React, DRF, SQLite |
| A1 | A0, UC-03, ФТ-07/08 | /admin/, ProducerViewSet, FeedViewSet |
| A2, A21 | A0/A2, UC-01, ФТ-01–03 | GET /api/feeds/, GET /api/producers/, блок каталога |
| A22 | A2, UC-02, ФТ-04 | ComparisonSerializer.validate_feed_ids |
| A23 | A2, UC-02, ФТ-04 | POST /api/preview/, FeedSerializer, ComparisonTable |
| A3 | A0, UC-02, ФТ-05/06 | ComparisonViewSet, ComparisonSerializer, форма подборки |
| Producer | ER-01 | Producer, catalog_producer, 0001 |
| Feed | ER-01 | Feed, catalog_feed, 0001 |
| Comparison | ER-01 | Comparison, catalog_comparison, 0002 |
| ComparisonItem | ER-01 | ComparisonItem, catalog_comparisonitem, 0002 |
| User, D1 | ER-01, DFD-1 | Django User, auth_user, django_session |
| F1/F2 сессия | DFD-0/1, P1 | /api/session/ |
| F1/F2 каталог и выбор | DFD-0/1, P2 | /api/feeds/, /api/producers/, /api/preview/ |
| F1/F2 подборки | DFD-0/1, P3 | /api/comparisons/ |
| F3/F4 команды справочника и ответ | DFD-0/1, P2 | /admin/, CRUD /api/feeds/ и /api/producers/ |
| P1 ↔ D1; P1 → P3 | DFD-1 | authenticate/login/logout, request.user |
| P2 ↔ D2 | DFD-1 | Producer и Feed |
| P3 ↔ P2 | DFD-1 | feed_ids, выборка Feed и серверная валидация |
| P3 ↔ D3 | DFD-1 | Comparison, ComparisonItem |
| Найти корма | BPMN-01, UC-01 | Действие пользователя, фильтры React и GET /api/feeds/ |
| Отметить 2–3 корма | BPMN-01, UC-02 | Действие пользователя в карточках React |
| Проверить выбор / шлюз | BPMN-01, UC-02 | POST /api/preview/, 200 или 400 |
| Исправить выбор | BPMN-01, UC-02 | Действие пользователя после ошибки |
| Показать таблицу | BPMN-01, UC-02 | ComparisonTable |
| Сохранить подборку | BPMN-01, UC-02 | Действие пользователя, форма названия |
| Записать подборку | BPMN-01, UC-02 | POST /api/comparisons/ и атомарная запись позиций |
| Проверки прав, поиска, сравнения и демо | ФТ-02–09, НФТ-03/05 | catalog/tests.py, сценарии README |
| Импорт прайсов, заявки, история цен | Описание, допущения | Перспективное развитие |
