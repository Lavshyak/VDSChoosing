# play2go.cloud — утверждение → источник → где проверить

Дата сбора: **2026-12-17**. Всё, что помечено «локально», лежит в `play2go.cloud/evidence/`.

| Утверждение | Источник | Где именно проверить |
|---|---|---|
| Тариф LC-1: 1 vCPU / 2 GB / 30 GB NVMe / up to 5 Gbit/s / **189 ₽ (1.89 €)/мес**, доступен в DE/FI/PL/SE/NL | play2go.cloud, Virtual servers → LOW-COST | https://play2go.cloud/ (переключить валюту €→₽ в шапке; локация Germany/Finland/Poland/Sweden/Netherlands) |
| PROMO/DE-PROMO 119 ₽ (1 vCPU/2 GB/20 GB) — **«Not available»** | play2go.cloud, Virtual servers → PROMO | там же, вкладка PROMO |
| Локации: Germany, Finland, Sweden, Netherlands, Poland; USA — отключена | play2go.cloud, Virtual servers → LOCATION | https://play2go.cloud/ |
| Локация РФ отсутствует | play2go.cloud + hosting101 | https://play2go.cloud/ · https://hosting101.ru/play2go («Размещение серверов: Германия Финляндия») |
| User Agreement: «as is», односторонние изменения без уведомления (2.3), цены по e-mail (2.9) | User Agreement | https://play2go.cloud/user-agreement |
| Java не запрещена; разрешено любое законное ПО в рамках линии тарифа (3.4) | User Agreement | https://play2go.cloud/user-agreement, п. 3.4; поиск по «Java» — 0 совпадений |
| Запрещены майнинг (5.7), сканеры (5.5/5.8), (D)DoS (5.8), массовые рассылки (5.6), GRE/IPIP-туннели без согласия (5.9) | User Agreement | https://play2go.cloud/user-agreement, раздел 5 |
| PROMO и LC **невозвратны**, считаются оказанными с момента активации (4.12); возвратов по ним нет (9.4) | User Agreement | https://play2go.cloud/user-agreement, п. 4.12, 9.4 |
| Возврат — тикет + **письменное заявление на адрес Компании** (9.12); комиссии удерживаются (9.10) | User Agreement | https://play2go.cloud/user-agreement, раздел 9 |
| Нет возврата, если сервер работает, но «неработоспособен в конкретном регионе» (9.8) | User Agreement | https://play2go.cloud/user-agreement, п. 9.8 |
| SLA 99.9 %, компенсация только днями (x2 за полные сутки) | User Agreement | https://play2go.cloud/user-agreement, раздел 11 |
| Платёж по карте (номер/срок/CVV), физлица — только электронные способы | User Agreement | https://play2go.cloud/user-agreement, п. 4.5, 4.10 |
| Исполнитель в `offer.pdf` — **ИП Малюшенко Станислав Сергеевич**, ИНН 245803222635, ОГРНИП 324246800095530 | offer.pdf, стр. 6 | https://play2go.cloud/offer.pdf · локально `evidence/offer.pdf`, `evidence/offer.txt`, `evidence/render_offer/page_06.png` |
| Оферта `offer.pdf` — по **праву РФ** (ГК РФ, 152-ФЗ, 149-ФЗ, подсудность РФ) | offer.pdf | локально `evidence/offer.txt` (разделы «Общие положения», «Конфиденциальность», «Дополнительные условия») |
| ИП зарегистрирован 15.07.2024, микропредприятие, УСН, ОКВЭД 63.11, без лицензий | rusprofile | https://www.rusprofile.ru/ip/324246800095530 |
| На сайте/в ToS/в платежах — **PLAY2GO - FZCO**, License 87075, Dubai Silicon Oasis | футер сайта, ToS, Privacy | https://play2go.cloud/ · https://play2go.cloud/user-agreement · https://play2go.cloud/privacy-policy |
| Владелец сети/IP — **PLAY2GO INTERNATIONAL LIMITED** (UK 15985545), AS215439 | ipwho.is, Companies House | https://ipwho.is/212.80.7.230 · https://find-and-update.company-information.service.gov.uk/company/15985545 |
| `p2g.one` (ссылка «Основной сайт» из вики) — битый SSL | визуальная проверка | локально `evidence/shot_play2go_p2g_one_ssl_error.png` |
| Поддержка требует **бумажное письмо в Дубай** для возврата; чарджбэк одобрен банком | отзыв otzovik 02.07.2026 | https://otzovik.com/review_18477332.html · локально `evidence/shot_play2go_otzovik_refund_dubai.png` |
| Рейтинг/жалобы: 3.6/5 (69 отзывов, 50 негативных); low-cost «очень низкая скорость» 24 %; «пополнил — нет свободных узлов» 10 %; «выдали IP, заблокированный в РФ» | hosting101 | https://hosting101.ru/play2go · локально `evidence/shot_play2go_hosting101_reviews.png`, `evidence/05_reviews.md` |
| Почасовых/подневных тарифов нет; аккаунт удалить нельзя (только блокировка) | вики play2go | https://play2go.wiki/host/faq |
| **LC-1 реально арендован 2026-12-17**, оплата прошла **через СБП** | опыт пользователя | `evidence/06_user_experience.md` |
| **На баланс зачислили больше, чем переведено**; в ToS есть невозвратный «bonus balance» (9.5) | опыт пользователя + User Agreement | `evidence/06_user_experience.md` · `evidence/user_agreement.txt`, п. 9.5 · https://play2go.cloud/user-agreement |
| **Свой образ ОС поставить нельзя**: только шаблоны провайдера, автоустановка, выбор только пароля root; образы не скачиваются | опыт пользователя | `evidence/06_user_experience.md` |
| IP игровых нод во Франкфурте (DE), ISP PLAY2GO INTERNATIONAL LIMITED | ipwho.is | https://ipwho.is/212.80.7.230 |

## Артефакты

- `offer.pdf`, `offer.txt`, `play2go_offer.b64.json` (исходный base64 из браузера), `render_offer/` — оферта.
- `user_agreement.txt` — полный текст User Agreement (сохранён 2026-12-17, ред. 10.12.2026).
- `06_user_experience.md` — фактический опыт аренды LC-1 (СБП, зачисление «с плюсом», ограничения по образам ОС).
- `shot_play2go_home_wide.png` — главная страница (Virtual servers, DE, PROMO/LC, футер FZCO).
- `shot_play2go_hosting101_reviews.png` — отзывы/недостатки hosting101.
- `shot_play2go_otzovik_refund_dubai.png` — отзыв про возврат «письмом в Дубай».
- `shot_play2go_p2g_one_ssl_error.png` — битый SSL `p2g.one`.

## Ограничения проверки

- Заказ и оплата **выполнены пользователем 2026-12-17**: LC-1 арендован, оплата через **СБП** — наличие тарифа
  подтверждено на практике. Детали и ограничения (образы ОС, «плюс» на балансе) — `evidence/06_user_experience.md`.
  Биллинг/скриншоты ЛК в репозитории отсутствуют — при возможности добавить.
- В процессе сбора сайт `play2go.cloud` после серии запросов начал отдавать `NS_ERROR_NET_RESET` /
  `SSL_ERROR_UNKNOWN` (причина не установлена — возможен WAF/сеть), из-за чего не удалось повторно
  снять скриншоты ToS.
