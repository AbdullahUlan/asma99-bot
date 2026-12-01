# Asma99RuBot
Русскоязычный Telegram-бот для изучения имён Аллаха.

Начальная версия: 5 имён, сохранение прогресса в PostgreSQL, команды /start, /next, /help. Полный список и богословская редактура ещё необходимы.

## Northflank
Создайте combined service из этого репозитория, ветка main, сборка Dockerfile. В runtime environment variables задайте BOT_TOKEN и DATABASE_URL (внутренний URI PostgreSQL с TLS). Запускайте один экземпляр; публичный порт не нужен, бот использует polling. Не сохраняйте секреты в GitHub.
