# Источники и как всё проверить

Все ссылки открывались через Playwright (обычный сетевой доступ к рунету из окружения закрыт).
Дата сбора: **2026-12-16**. Живые страницы могут меняться — для «неизменяемых» доказательств
используйте снимки **Wayback Machine** (ссылки ниже).

## A. Официальный сайт CloudCore
| Что | Ссылка |
|---|---|
| Главная + таблица тарифов IaaS Lite (59/99/299/599/699/1299 ₽, «1 ТБ за 100 ₽») | https://cloudcore.ru/ |
| Новости (след «RocketCloud», повышение цен 24.03.2025, запуск 10.03.2024) | https://cloudcore.ru/news |
| Контакты / реквизиты (ООО «АйТи Аутсорсинг») | https://cloudcore.ru/contacts |
| О нас | https://cloudcore.ru/about-us |
| Ключевые технологии | https://cloudcore.ru/key-tech |
| Частное облако | https://cloudcore.ru/private-cloud |
| Регистрация (галочки оферты/ПДн) | https://cloudcore.ru/sign-up |
| **Договор-оферта (PDF)** | https://cloudcore.ru/off.pdf |
| Политика обработки ПДн (PDF) | https://cloudcore.ru/privacy.pdf |
| robots.txt (Disallow: /control/) | https://cloudcore.ru/robots.txt |

Локальные копии: `off.pdf`, `privacy.pdf`; лендинг договора — `render/page_01..13.png`;
политика — `render_privacy/page_01..08.png`.

## B. Дубликат-бренд RocketCloud (тот же юрлицо)
| Что | Ссылка |
|---|---|
| Контакты RocketCloud — **те же реквизиты** (ИНН 7602077973, тот же офис) | https://rocketcloud.ru/contacts |
| Новости RocketCloud (идентичны, но с «РокетКлауд») | https://rocketcloud.ru/news |
| Сведения об ИТ-деятельности (вид 1.06) | https://rocketcloud.ru/it-activity |
| Главная RocketCloud | https://rocketcloud.ru/ |

Скриншоты: `shot_cloudcore_news_rocketcloud_leftover.png`, `shot_rocketcloud_requisites_same_company.png`.

## C. Реестры / юрлицо
| Что | Ссылка |
|---|---|
| Карточка ООО «АйТи Аутсорсинг» (ЕГРЮЛ-данные, риск, финансы, лицензии, арбитраж) | https://www.list-org.com/company/6075508 |
| Поиск по ИНН | https://www.list-org.com/search?type=inn&val=7602077973 |
| WHOIS cloudcore.ru | https://whois.ru/cloudcore.ru |
| WHOIS rocketcloud.ru | https://whois.ru/rocketcloud.ru |

## D. История домена (Wayback Machine) — «неизменяемые» доказательства
| Что | Ссылка |
|---|---|
| Список снимков cloudcore.ru (2013,2016 = 200; 2021-2022 = 302; сайт снова с 2025) | https://web.archive.org/cdx/search/cdx?url=cloudcore.ru&fl=timestamp,statuscode&collapse=timestamp:6&limit=50 |
| Снимок 2016: **старый** хостинг «CloudCore © 2013-2016» | https://web.archive.org/web/20160306004529/http://cloudcore.ru/ |
| Снимок 2022-10-05: домен **продавался** (302 → reg.ru/domain/shop) | https://web.archive.org/web/20221005115925/http://cloudcore.ru/ |

Прямой редирект из снимка 2022: `https://www.reg.ru/domain/shop/lot/cloudcore.ru?rlink=reflink-5095625`

## E. Прочее
| Что | Ссылка |
|---|---|
| Поиск «RocketCloud» (подтверждает существование двойника-бренда и те же цены) | https://html.duckduckgo.com/html/?q=%22RocketCloud%22 |

---

## Таблица «утверждение → где именно проверить»

| Утверждение в отчёте | Источник | Что смотреть |
|---|---|---|
| Тариф 99 ₽: 1 vCPU/2 ГБ/20 ГБ NVMe/1000 Мбит/с/1 ТБ; сверх — +1 ТБ за 100 ₽ | cloudcore.ru | Главная, блок «Тарифы» → IaaS Lite |
| Реквизиты: ООО «АйТи Аутсорсинг», ИНН 7602077973, ОГРН 1107602002221 | cloudcore.ru/contacts + off.pdf (разд.11) | раздел «Реквизиты» |
| п.4.1.14 — запрет Java-приложений и «ресурсоёмких», отключение без уведомления | cloudcore.ru/off.pdf | стр.4 (render/page_04.png) |
| п.5.13 — доплаты сверх тарифа; п.5.14 — цены не твёрдые | cloudcore.ru/off.pdf | стр.7 (render/page_07.png) |
| п.7.5 — отказ от всех гарантий (vs «Гарантированный SLA» на главной) | off.pdf / cloudcore.ru | стр.8 (render/page_08.png) / главная |
| п.8.3.1/8.4/8.5 — деньги не возвращаются, баланс обнуляется | cloudcore.ru/off.pdf | стр.9 (render/page_09.png) |
| SLA 99,9 %, исключения, компенсация только >1 ч и только сроком | cloudcore.ru/off.pdf (Приложение) | стр.11-13 (render/page_11..13.png) |
| Лимиты IaaS Lite: IOPS=100, макс. нагрузка на ядро 25 % (VPS-2) | cloudcore.ru/off.pdf (Приложение, п.3) | **стр.12 (render/page_12.png)** |
| УК 10 тыс.₽, 3 сотрудника, массовый адрес, «средний риск» | list-org.com | карточка компании |
| Лицензии связи просрочены; арбитраж А82-3070/2024 | list-org.com | разделы «Лицензии» и «Арбитраж» |
| RocketCloud и CloudCore — одно юрлицо, сайты-клоны | rocketcloud.ru/contacts + /news + cloudcore.ru/news | сравнить реквизиты и текст новостей |
| Домен создан 2018-10-24, владелец скрыт | whois.ru | WHOIS cloudcore.ru |
| Домен продавался в 2022; старый CloudCore 2013-2016 | web.archive.org | снимки 2016 и 2022 |
