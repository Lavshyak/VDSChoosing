Добавил явные ссылки. Вот полный перечень источников — по каждой находке можно проверить самому.

## Ссылки на источники (дата сбора: 2026-12-16)

**Официальный сайт CloudCore**
- Главная + тарифы IaaS Lite: https://cloudcore.ru/
- Новости (след «RocketCloud» + рост цен 24.03.2025): https://cloudcore.ru/news
- Реквизиты: https://cloudcore.ru/contacts
- **Договор-оферта:** https://cloudcore.ru/off.pdf · Политика ПДн: https://cloudcore.ru/privacy.pdf

**Двойник-бренд RocketCloud (то же юрлицо и те же реквизиты)**
- Реквизиты: https://rocketcloud.ru/contacts
- Новости (идентичны, но с «РокетКлауд»): https://rocketcloud.ru/news

**Юрлицо / реестры**
- ЕГРЮЛ-карточка (риск, УК 10 тыс.₽, 3 сотрудника, лицензии, арбитраж): https://www.list-org.com/company/6075508
- WHOIS: https://whois.ru/cloudcore.ru · https://whois.ru/rocketcloud.ru

**История домена (Wayback — «неизменяемые» снимки)**
- Список снимков cloudcore.ru: https://web.archive.org/cdx/search/cdx?url=cloudcore.ru&fl=timestamp,statuscode&collapse=timestamp:6&limit=50
- 2016 (старый CloudCore © 2013-2016): https://web.archive.org/web/20160306004529/http://cloudcore.ru/
- 2022 (домен продавался, 302 → reg.ru/domain/shop): https://web.archive.org/web/20221005115925/http://cloudcore.ru/

## Где проверить ключевые пункты оферты (локальные рендеры `render\`)
- **п.4.1.14 (запрет Java-приложений)** → `render\page_04.png`
- п.5.13 / 5.14 (доплаты сверх тарифа, «не твёрдые» цены) → `render\page_07.png`
- п.7.5 (отказ от всех гарантий) → `render\page_08.png`
- п.8.3–8.5 (невозврат, обнуление баланса) → `render\page_09.png`
- **Лимиты IaaS Lite (IOPS=100, нагрузка на ядро 25 %)** → `render\page_12.png`
- SLA (99,9 %, исключения, компенсации) → `render\page_11.png`–`page_13.png`

## Что я добавил сейчас
- **`evidence\04_sources_and_verification.md`** — новый файл: перечень всех URL + таблица «утверждение → источник → где именно смотреть» + прямые ссылки на конкретные пункты договора.
- В **`REPORT.md`** добавлен раздел «§7 Источники и как проверить (ссылки)».
- В **`summary.md`** (вы его сохранили) добавлен раздел «Источники (ссылки для проверки)».

Причина, почему ссылки не были в первом ответе — я собрал их, но вынес только в приложения; теперь они и в самом отчёте, и в summary, и отдельным файлом с таблицей соответствий, так что любую строку можно проследить до источника.