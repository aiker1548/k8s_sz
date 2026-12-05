# Sentiment Analysis API — Kubernetes

REST API для анализа тональности текстовых сообщений с использованием Python, FastAPI и VADER. Приложение контейнеризировано с помощью Docker и развёрнуто в Kubernetes (Minikube).

Проект демонстрирует работу Kubernetes Deployment, Service, Ingress, Horizontal Pod Autoscaler (HPA), а также мониторинг приложения с помощью Prometheus и Grafana.

## 1. Архитектура проекта

В проект входят следующие компоненты:

- **FastAPI** — REST API для анализа тональности текста.
- **VADER Sentiment** — лексиконный алгоритм анализа тональности.
- **Docker** — контейнеризация приложения.
- **Minikube** — локальный Kubernetes-кластер с двумя узлами.
- **Deployment** — управление репликами приложения.
- **Service (LoadBalancer)** — распределение входящих запросов между репликами.
- **NGINX Ingress Controller** — маршрутизация HTTP-запросов.
- **HPA** — автоматическое масштабирование по загрузке CPU.
- **Prometheus** — сбор и хранение метрик.
- **Grafana** — визуализация показателей приложения и Kubernetes.

### Схема взаимодействия

Пользователь отправляет HTTP-запрос через Ingress или LoadBalancer. Kubernetes Service распределяет запрос между доступными репликами FastAPI. Приложение анализирует текст и возвращает результат в формате JSON.

Prometheus собирает метрики с реплик приложения, Grafana отображает показатели производительности, а HPA отслеживает загрузку CPU и изменяет количество реплик в зависимости от нагрузки.

## 2. Структура проекта

```text
sz_or/
├── app/
│   ├── app.py
│   ├── Dockerfile
│   └── requirements.txt
├── k8s/
│   ├── deployment.yaml
│   ├── service.yaml
│   ├── ingress.yaml
│   ├── hpa.yaml
│   ├── servicemonitor.yaml
│   └── monitoring-values.yaml
└── README.md
```

## 3. Требования

Для запуска проекта необходимы:

- Windows 10/11, Linux или macOS.
- Docker Desktop или Docker Engine.
- Minikube.
- kubectl.
- Helm.

Для создания кластера используются 4 CPU и 6 ГБ оперативной памяти.

## 4. Запуск проекта

Все команды ниже приведены для Windows PowerShell. Команды сборки и развёртывания выполняются из корневой директории проекта.

### 4.1. Запуск Kubernetes-кластера

Создание двухузлового кластера Minikube:

```powershell
minikube start --cpus=4 --memory=6144mb --nodes=2 --driver=docker
```

Включение необходимых дополнений:

```powershell
minikube addons enable ingress
minikube addons enable metrics-server
minikube addons enable storage-provisioner
minikube addons enable default-storageclass
```

Проверка состояния узлов:

```powershell
kubectl get nodes
```

Оба узла должны находиться в состоянии `Ready`.

### 4.2. Сборка Docker-образа

Сборка образа:

```powershell
docker build -t sentiment:1.0 .\app
```

Проверка созданного образа:

```powershell
docker images sentiment:1.0
```

Загрузка образа в Minikube:

```powershell
minikube image load sentiment:1.0
```

### 4.3. Развёртывание приложения

Применение Kubernetes-манифестов:

```powershell
kubectl apply -f k8s\
```

Проверка развёртывания:

```powershell
kubectl rollout status deployment/sentiment
kubectl get deployment,svc,ingress,hpa
kubectl get pods -o wide
```

После успешного развёртывания приложение должно работать в трёх репликах.

### 4.4. Настройка внешнего доступа

Для предоставления внешнего доступа через LoadBalancer запустите туннель Minikube в отдельном терминале:

```powershell
minikube tunnel
```

Терминал с туннелем должен оставаться открытым.

Проверка сервиса:

```powershell
kubectl get svc sentiment
```

Приложение доступно по следующим адресам:

- **LoadBalancer:** http://127.0.0.1:8080
- **Ingress:** http://127.0.0.1

## 5. REST API

Приложение предоставляет следующие эндпоинты:

| Метод | Endpoint | Назначение |
|---|---|---|
| GET | `/health` | Проверка состояния приложения |
| GET | `/api/sentiment` | Анализ тональности текста |
| GET | `/api/load` | Генерация CPU-нагрузки для тестирования HPA |
| GET | `/metrics` | Метрики для Prometheus |

### Примеры запросов

Положительная тональность:

```powershell
curl.exe "http://127.0.0.1/api/sentiment?text=I%20love%20this%20product"
```

Отрицательная тональность:

```powershell
curl.exe "http://127.0.0.1/api/sentiment?text=terrible%20and%20awful"
```

Проверка состояния приложения:

```powershell
curl.exe "http://127.0.0.1/health"
```

Пример ответа:

```json
{
  "sentiment": "positive",
  "score": 0.6369
}
```

Значение `score` находится в диапазоне от -1 до 1 и отражает оценку тональности текста:

- Значение выше 0.05 — положительная тональность.
- Значение ниже -0.05 — отрицательная тональность.
- Значение от -0.05 до 0.05 — нейтральная тональность.

## 6. Автоматическое масштабирование

Для автоматического масштабирования используется Horizontal Pod Autoscaler.

Основные параметры:

| Параметр | Значение |
|---|---|
| Минимальное количество реплик | 3 |
| Максимальное количество реплик | 6 |
| Целевая загрузка CPU | 50% |
| CPU request | 100m |
| CPU limit | 500m |

Проверка состояния HPA:

```powershell
kubectl get hpa
```

Мониторинг изменения количества реплик в реальном времени:

```powershell
kubectl get hpa -w
```

### Тестирование масштабирования

Для демонстрации работы HPA можно создать параллельную CPU-нагрузку:

```powershell
1..8 | ForEach-Object {
    Start-Job {
        while ($true) {
            curl.exe -s "http://127.0.0.1/api/load?n=2000000" | Out-Null
        }
    }
}
```

Остановка фоновых задач:

```powershell
Get-Job | Stop-Job
Get-Job | Remove-Job
```

После снижения нагрузки HPA постепенно возвращает количество реплик к минимальному значению. Масштабирование вниз может занять несколько минут.

## 7. Мониторинг Prometheus и Grafana

Для мониторинга используется Helm-чарт `kube-prometheus-stack`.

### 7.1. Установка Prometheus и Grafana

Добавление репозитория Helm:

```powershell
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update
```

Установка компонентов мониторинга:

```powershell
helm install prometheus prometheus-community/kube-prometheus-stack -n monitoring --create-namespace -f k8s\monitoring-values.yaml
```

Применение ServiceMonitor:

```powershell
kubectl apply -f k8s\servicemonitor.yaml
```

Проверка подов мониторинга:

```powershell
kubectl get pods -n monitoring
```

### 7.2. Доступ к Prometheus

В отдельном терминале выполните:

```powershell
kubectl port-forward -n monitoring svc/prometheus-kube-prometheus-prometheus 9090:9090
```

Адрес интерфейса:

http://localhost:9090

### 7.3. Доступ к Grafana

В другом терминале выполните:

```powershell
kubectl port-forward -n monitoring svc/prometheus-grafana 3000:80
```

Адрес интерфейса:

http://localhost:3000

Учётные данные:

- **Login:** `admin`
- **Password:** `admin`

В Grafana настроен Dashboard `Sentiment API`, содержащий следующие показатели:

1. Количество запросов в секунду (RPS).
2. 95-й перцентиль времени ответа (p95).
3. Использование CPU отдельными репликами.
4. Количество доступных реплик приложения.

### 7.4. Проверка сбора метрик

Для проверки получения метрик приложения выполните:

```powershell
curl.exe "http://localhost:9090/api/v1/query?query=up%7Bjob%3D%22sentiment%22%7D"
```

Значение `1` для каждой реплики означает, что Prometheus успешно получает от неё метрики.

## 8. Проверка работоспособности

В ходе тестирования проекта были проверены:

- Запуск двухузлового Kubernetes-кластера.
- Сборка Docker-образа и его загрузка в Minikube.
- Развёртывание приложения в трёх репликах.
- Распределение подов между двумя узлами.
- Доступность приложения через LoadBalancer и Ingress.
- Корректность анализа положительных и отрицательных текстов.
- Сбор метрик Prometheus с трёх реплик приложения.
- Отображение показателей в Grafana.
- Автоматическое масштабирование с трёх до шести реплик при повышенной CPU-нагрузке.

В ходе нагрузочного тестирования HPA увеличил количество реплик до установленного максимума — шести.

## 9. Используемые технологии

- Python 3.12
- FastAPI
- VADER Sentiment
- Docker
- Kubernetes
- Minikube
- Helm
- NGINX Ingress Controller
- Prometheus
- Grafana
- Horizontal Pod Autoscaler

## 10. Особенности реализации

В качестве инструмента анализа тональности используется VADER — лексиконный алгоритм анализа тональности, ориентированный на текстовые сообщения. Он определяет тональность на основе словаря и правил обработки текста, а не с помощью обученной нейронной сети.

Эндпоинт `/api/load` предназначен исключительно для имитации повышенной CPU-нагрузки и демонстрации работы механизма автоматического масштабирования Kubernetes.

Проект демонстрирует практическое применение контейнеризации, оркестрации приложений, мониторинга и автоматического масштабирования в Kubernetes.