# Notification Service

Сервис уведомлений на Django REST Framework с поддержкой Email, SMS (smsc.ru) и Telegram.  
Поддерживается fallback — если один канал не сработал, пробуем следующий.

## Установка и запуск

```bash
git clone <repo-url>
cd notify
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
