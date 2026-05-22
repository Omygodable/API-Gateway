# Домашнее задание к занятию «Микросервисы: подходы»

## Задача 1: Обеспечить разработку (CI/CD)

### Предлагаемое решение: **GitLab** (единое приложение) или **GitHub + GitHub Actions + ArgoCD**

Я предлагаю использовать связку **GitLab** (Self-managed или SaaS), так как она закрывает все требования «из коробки» без необходимости стыковки разных систем.

### Архитектура решения:

1. **Хранение кода** → GitLab Repository (отдельный репозиторий на сервис).
2. **CI/CD** → GitLab CI/CD:
   - Запуск по событию (push, merge request).
   - Ручной запуск с параметрами (используя `when: manual` + `variables`).
   - Несколько конфигураций из одного репозитория (через `include` или `parent/child pipelines`).
   - Кастомные шаги (любые shell-команды).
   - Собственные Docker-образы для сборки (`image: my-custom-builder`).
   - Параллельный запуск нескольких сборок (благодаря раннерам).
   - Параллельный запуск тестов (`parallel: matrix`).
3. **Безопасное хранение секретов** → **GitLab CI/CD Variables** (защищённые, маскируемые в логах) + интеграция с **HashiCorp Vault**.
4. **Агенты сборки** → **GitLab Runners**:
   - Можно развернуть на своих серверах (Docker, Kubernetes, shell).
   - Поддержка автопротокола (autoscaling) в Kubernetes.

### Как взаимодействуют компоненты:

1. Разработчик пушит код в GitLab.
2. GitLab CI/CD триггерит пайплайн.
3. GitLab Runner (агент) подхватывает задачу.
4. В пайплайне:
   - Сборка приложения (в кастомном Docker-образе).
   - Прогон тестов (unit, integration, e2e).
   - Сборка Docker-образа сервиса.
   - Пуш образа в GitLab Container Registry.
   - Деплой (через ArgoCD в Kubernetes или через скрипт).
5. Секреты (пароли, ключи) подтягиваются из защищённых переменных или Vault.

### Обоснование выбора GitLab:

| Требование | Как выполняется в GitLab |
|------------|--------------------------|
| Облачная система | GitLab SaaS или Self-managed в облаке |
| Система контроля версий Git | Встроенный Git-репозиторий |
| Репозиторий на каждый сервис | Отдельный проект/репозиторий |
| Запуск сборки по событию из VCS | По push, merge request, schedule |
| Запуск сборки по кнопке с параметрами | `when: manual` + `variables` |
| Привязать настройки к каждой сборке | `variables`, `tags`, `rules` |
| Шаблоны для разных конфигураций | `include` (шаблоны), `extends` |
| Безопасное хранение секретов | Protected variables + Vault |
| Несколько конфигураций из одного репозитория | Parent/child pipelines, `rules`, `only` |
| Кастомные шаги при сборке | Любые shell-скрипты |
| Собственные Docker-образы для сборки | `image: my-builder` |
| Развернуть агентов сборки на своих серверах | GitLab Runner (helm, docker, binary) |
| Параллельный запуск нескольких сборок | Несколько runner'ов, concurrent |
| Параллельный запуск тестов | `parallel: matrix`, `needs` |

---

## Задача 2: Логи

### Предлагаемое решение: **ELK Stack** (Elasticsearch + Logstash + Kibana) + **Filebeat**

### Архитектура решения:

1. **Сбор логов** → **Filebeat** (устанавливается на каждом хосте).
   - Читает логи из `stdout` контейнеров (демон Docker).
   - Минимальное влияние на приложения.
2. **Обработка и буферизация** → **Kafka** (опционально, для гарантированной доставки) или прямо в Logstash.
3. **Парсинг и обогащение** → **Logstash** (фильтры: grok, json, mutate).
4. **Хранение и поиск** → **Elasticsearch** (кластер из 3+ нод).
5. **UI и доступ разработчикам** → **Kibana**:
   - Поиск, фильтрация, дашборды.
   - Сохранённые поиски (ссылки можно шарить).
   - Контроль доступа по ролям (RBAC).

### Как взаимодействуют компоненты:

- **Filebeat** → читает логи из `/var/lib/docker/containers/*/*.log` или из journald.
- **Kafka** → гарантирует доставку, если Logstash временно недоступен.
- **Logstash** → парсит логи, обогащает метаданными (теги, поля), отправляет в Elasticsearch.
- **Elasticsearch** → индексирует, хранит (по умолчанию 30 дней, ротация по индексам).
- **Kibana** → разработчик делает поиск, сохраняет запрос, копирует ссылку `http://kibana/app/discover#/saved-view-id`.

### Обоснование выбора ELK + Filebeat:

| Требование | Как выполняется |
|------------|----------------|
| Сбор логов со всех хостов | Filebeat на каждом хосте |
| Минимальные требования к приложениям | Логи в stdout/stderr (стандарт Docker) |
| Гарантированная доставка | Kafka (брокер) между Filebeat и Logstash |
| Поиск и фильтрация | Elasticsearch + Kibana (KQL, Lucene) |
| Пользовательский UI для разработчиков | Kibana (роли, доступ по проектам) |
| Ссылка на сохранённый поиск | Сохранённый `discover` view в Kibana (share → permalink) |

---

## Задача 3: Мониторинг

### Предлагаемое решение: **Prometheus + Grafana + Node Exporter + cAdvisor + Pushgateway** (сборщики) и **Alertmanager** (оповещения).

### Архитектура решения:

1. **Сбор метрик с хостов** → **Node Exporter** (на каждом хосте).
   - Метрики: CPU, RAM, HDD, Network.
2. **Сбор метрик контейнеров** → **cAdvisor** (на каждом хосте, или через Docker API).
   - Метрики на каждый сервис: CPU, RAM, HDD, Network.
3. **Сбор специфичных метрик приложений** → **Prometheus client libraries** (для каждого микросервиса: `/metrics` endpoint) или **Pushgateway** (для batch-задач).
4. **Хранение и агрегация** → **Prometheus** (Pull-модель).
5. **Визуализация и панели** → **Grafana**:
   - Дашборды для хостов, сервисов, бизнес-метрик.
   - Возможность создавать свои запросы (PromQL) и панели.
6. **Оповещения** → **Alertmanager** (Slack, Email, Webhook).

### Как взаимодействуют компоненты:

- **Node Exporter / cAdvisor** → отдают метрики в HTTP endpoint.
- **Prometheus** → опрашивает (scrape) все эндпоинты (pull).
- **Микросервис** → выставляет `/metrics` (например, количество запросов, ошибок, длительность).
- **Grafana** → подключается к Prometheus как DataSource.
- Разработчик строит дашборды в Grafana, делает запросы через **Explore**.

### Обоснование выбора Prometheus + Grafana:

| Требование | Как выполняется |
|------------|----------------|
| Сбор метрик со всех хостов | Node Exporter + cAdvisor (на каждом) |
| Метрики ресурсов хоста (CPU, RAM, HDD, Network) | Node Exporter (metrics: `node_cpu_seconds_total`, `node_memory_MemAvailable_bytes`, `node_filesystem_avail_bytes`, `node_network_receive_bytes_total`) |
| Метрики ресурсов на сервис (контейнер) | cAdvisor (`container_cpu_usage_seconds_total`, `container_memory_working_set_bytes`) |
| Специфичные метрики сервиса | Prometheus client в коде приложения (HTTP request rate, errors, latency) |
| Пользовательский UI с запросами и агрегацией | Grafana Explore (PromQL) + Aggregation (`sum`, `avg`, `rate`) |
| Пользовательский UI с панелями для отслеживания состояния | Grafana Dashboards (+ переменные, templating, аннотации) |

### Пример PromQL-запросов для панелей:

- **CPU хоста**: `100 - (avg(rate(node_cpu_seconds_total{mode="idle"}[5m])) * 100)`
- **RAM потребление контейнера**: `container_memory_working_set_bytes{container!=""}`
- **Сетевой трафик сервиса**: `rate(container_network_receive_bytes_total[5m])`

---

## Итоговая таблица выбранных решений

| Задача | Продукты |
|--------|----------|
| **CI/CD (разработка)** | GitLab (или GitHub + Actions + ArgoCD) |
| **Логи** | ELK Stack (Elasticsearch, Logstash, Kibana) + Filebeat + Kafka |
| **Мониторинг** | Prometheus + Grafana + Node Exporter + cAdvisor + Alertmanager |

## Почему именно эти решения?

- **GitLab** — всё в одном, нет боли интеграции, есть собственный Registry, раннеры, защищённые переменные.
- **ELK** — де-факто стандарт для логов, гибкий парсинг, удобный поиск, бесплатный tier.
- **Prometheus + Grafana** — стандарт для метрик в облаках и Kubernetes, мощный язык запросов (PromQL), активное сообщество.