# Avito Autoload XML Feed Generator & Validator (Python)

Лёгкий zero-dependency инструмент на **Python 3** для автоматической генерации и строгой валидации XML-фидов **Автозагрузки Авито (`formatVersion="3"`)** из CSV/JSON каталога интернет-магазина (1С, МойСклад, WordPress/WooCommerce, OpenCart, самопис).

## Возможности
- Генерация валидного `<Ads formatVersion="3" target="Avito.ru">` по официальной структуре Авито.
- Автоматическое управление статусом объявления по остатку: `stock > 0 → Free`, `stock == 0 → Archived`.
- Поддержка прямых ссылок на несколько фотографий товара (`images` через `;`).
- Встроенный валидатор: проверка обязательных полей (`id`, `title`, `category`, `price >= 0`), валидности URL изображений (`http/https`) и дубликатов артикулов.
- Полностью покрыто юнит-тестами (`python -m unittest test_feed.py -v`).

## Быстрый запуск
```bash
python avito_feed_gen.py --input sample_catalog.csv --output avito_feed.xml
```

## Использование по расписанию (Cron)
```cron
0 */2 * * * /usr/bin/python3 /var/www/scripts/avito_feed_gen.py --input /var/www/export/catalog.csv --output /var/www/public/avito_feed.xml
```

---
Разработано в **[LabDev](https://labdev-work.github.io/)** · Связь: [@labdev_work](https://t.me/labdev_work)
