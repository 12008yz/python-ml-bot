# Анализ бэкенда Chibox (chibox-site/backend)

Документ для развития бота: что умеет приложение chibox-game.ru и с чем может работать чат-бот.

---

## 1. Общая картина

- **Стек:** Node.js, Express, Sequelize (PostgreSQL), Redis (сессии, rate-limit), Socket.io, Passport (Steam).
- **Домены:** api.chibox-game.ru, chibox-game.ru, streamer.chibox-game.ru.
- **Бот:** Python-сервис (python-ml) вызывается по `POST /api/v1/bot/chat` → прокси на `BOT_SERVICE_URL/api/chat` (тело `{ message }`). История диалога с фронта в прокси **не передаётся**.

---

## 2. Пользователи и авторизация

| Сущность | Описание |
|----------|----------|
| **User** | Регистрация (email/пароль), логин, роли: user, moderator, admin, superadmin. Email-верификация, 2FA (tfa_enabled), сброс пароля. |
| **Steam** | Passport Steam: steam_id, steam_profile, steam_avatar_url, steam_trade_url. Логин через Steam. |
| **Аватары** | Список аватаров (`/avatars`), выбор аватара (`PUT /avatar`). Загрузка своего аватара отключена — только Steam. |

**API (выдержка):**
- `POST /api/v1/register`, `POST /api/v1/login`, `POST /api/v1/logout`
- `POST /api/v1/verify-email`, `POST /api/v1/resend-verification-code`
- `GET /api/v1/profile`, `PUT /api/v1/profile` (auth)
- `GET /api/v1/users/:id` — публичный профиль

**Для бота:** объяснять вход через Steam, восстановление пароля, верификацию почты; не показывать чужие профили.

---

## 3. Валюта и пополнение

- **Валюта баланса:** ChiCoins (1 ChiCoin ≈ 1 ₽). Курсы: RUB, USD, EUR, GBP, CNY (`currencyService`).
- **Пополнение:** `POST /api/v1/balance/top-up` (auth): amount (ChiCoins), currency, payment_method (unitpay и др.), unitpay_system, promo_code. Мин. 10, макс. 100 000 ChiCoins.
- **Платёжные вебхуки:** `/api/payments`, `/api/payment` — обработка успешной оплаты.
- **История:** `GET /api/v1/balance/payment-history` (auth).

**Для бота:** рассказывать про «Профиль → Пополнение», ChiCoins, минимальную сумму (10 ChiCoins), промокоды; при проблемах с оплатой направлять в поддержку.

---

## 4. Кейсы и инвентарь

- **Кейсы:** список кейсов `GET /api/v1/cases`; покупка `POST /api/v1/cases/buy` (auth); открытие `POST /api/v1/open-case` (auth, rate limit 60/мин). Есть шаблоны кейсов (`CaseTemplate`, `CaseTemplateItem`), статус кейса по шаблону, бесплатный кейс для новичков.
- **Подписка и кейсы:** тарифы подписки (Статус, Статус+, Статус++) задают max_daily_cases, бонус к дропу; ежедневные кейсы по подписке; `claimSubscriptionCase`, `getSubscriptionCaseStatus`.
- **Инвентарь:** `GET /api/v1/inventory` (auth); продажа предмета `POST /api/v1/sell-item`; вывод `POST /api/v1/withdraw-item`. Предметы: Item (name, rarity, price, image_url и т.д.), UserInventory.

**Для бота:** объяснять, как открывать кейсы, покупать кейсы, что даёт подписка (больше кейсов в день, бонус к дропу); как продать предмет и вывести скин в Steam.

---

## 5. Вывод (withdrawals)

- **Модель:** Withdrawal (статусы, связь с User, Item и т.д.). Обработка через Steam-бота (очередь), возможен статус «предмет не в наличии».
- **API:**  
  - `POST /api/v1/withdraw-item` (auth) — создать вывод  
  - `GET /api/v1/withdraw-item/:withdrawalId` — статус  
  - `POST /api/v1/withdraw-item/:withdrawalId/cancel` — отмена  
  - `POST /api/v1/withdraw-item/:withdrawalId/resolve-no-stock` — решение при отсутствии предмета  
  - `POST /api/v1/withdrawals/check-status` — проверка статусов

**Для бота:** объяснять необходимость торговой ссылки Steam, что вывод в очереди, как проверить статус и отменить вывод; при «скин не пришёл» — проверить trade link и инвентарь, потом писать в поддержку.

---

## 6. Подписка (subscription)

- **Тарифы (getSubscriptionTiers):** Статус (1), Статус+ (2), Статус++ (3) — дни, max_daily_cases, bonus_percentage, price (10 ChiCoins в примере).
- **API:**  
  - `GET /api/v1/subscription/tiers` — тарифы (публично)  
  - `POST /api/v1/subscription/buy` (auth) — покупка  
  - `GET /api/v1/subscription` (auth) — текущая подписка  
  - `POST /api/v1/items/exchange-for-subscription` — обмен предмета на подписку

**Для бота:** рассказывать про тарифы, бонусы подписки, обмен предметов на подписку, где смотреть срок подписки.

---

## 7. Реферальная программа (стримеры)

- **Сущности:** Streamer, ReferralLink (code, streamer_id), привязка пользователя к стримеру при первом входе (referred_by_streamer_id, referred_by_link_id).
- **Логика:** trackClick(code), bindReferrer(userId, referralCode), начисление стримеру (fixed_registration, процент с депозита и т.д.).
- **API:**  
  - `GET /api/v1/referral/redirect/:code` — переход по ссылке, редирект на фронт с ?ref=  
  - `GET /api/v1/referral/click?code=XXX` — учёт клика  
  - `GET /api/v1/referral/info?code=XXX` — публичная инфа по коду (кто пригласил, бонусы)

**Для бота:** объяснять, что рефералка привязана к стримерам и ссылкам с кодом; как приглашать друзей и что они получают; не путать с «личной» рефералкой пользователя, если её нет в API.

---

## 8. Промокоды

- **Модели:** PromoCode, PromoCodeUsage, PromoCodeUser.
- **API:** `POST /api/v1/promo` (auth) — применить промокод.

**Для бота:** подсказывать, где ввести промокод (например при пополнении или в профиле), что один промокод может иметь ограничения по использованию.

---

## 9. Достижения, миссии, статистика, лидерборд

- **API:**  
  - `GET /api/v1/achievements`, `GET /api/v1/achievements/progress` (auth)  
  - `GET /api/v1/missions` (auth)  
  - `GET /api/v1/statistics`, `GET /api/v1/statistics/global`  
  - `GET /api/v1/leaderboard` (публично)  
  - `GET /api/v1/bonus-info`, `GET /api/v1/bonus/status`, `POST /api/v1/bonus/reset-cooldown`

**Для бота:** кратко объяснять, что есть достижения, миссии, бонусы по времени и лидерборд; детали — «в профиле» / «в разделе достижений».

---

## 10. Игры на сайте

- **Safe Cracker:** `POST /api/v1/games/play-safe-cracker`, `GET /api/v1/games/safe-cracker-status` (auth).
- **Крестики-нолики:** `POST /api/v1/tic-tac-toe/new-game`, `GET /api/v1/tic-tac-toe/current-game`, `POST /api/v1/tic-tac-toe/move` (auth).
- **Tower Defense:** `GET /api/v1/tower-defense/status`, `POST /api/v1/tower-defense/new-game`, `POST /api/v1/tower-defense/complete`, `GET /api/v1/tower-defense/statistics` (auth).

**Для бота:** упоминать, что есть мини-игры (Safe Cracker, крестики-нолики, Tower Defense); ограничения по подписке/дням — «смотри в интерфейсе игр».

---

## 11. Steam: торговая ссылка и бот

- **Trade URL:** `POST /api/v1/steam/fetch-trade-url` (auth), `GET /api/v1/steam/trade-url-status` (auth) — получение/проверка торговой ссылки Steam.
- **Сервис:** steamBotService, steamBotController — логин бота, отправка трейда, инвентарь.

**Для бота:** чётко объяснять, где взять торговую ссылку (Steam → Профиль → Инвентарь → Обмен → «Кто может мне отправлять обмены») и что её нужно указать в настройках профиля на сайте для вывода.

---

## 12. Уведомления и прочее

- **Уведомления:** `GET /api/v1/notifications`, unread-count, mark as read, mark all read, delete (auth).
- **Апгрейд предметов:** `GET /api/v1/upgrade/items`, `GET /api/v1/upgrade/options`, `POST /api/v1/upgrade/perform` (auth).
- **Live drops:** `GET /api/v1/live-drops` — публичное API «живого» дропа.
- **Free case:** `GET /api/v1/free-case/status` (auth) — бесплатный кейс для новых пользователей.

---

## 13. Что имеет смысл развивать в боте

1. **Расширить FAQ** под все разделы выше: пополнение (ChiCoins, минимум, промокод), вывод (trade link, очередь, отмена), подписка (тарифы, обмен предмета на подписку), рефералы (ссылки стримеров), кейсы (открытие, покупка, лимиты), достижения/миссии/бонусы, мини-игры, торговая ссылка Steam, уведомления.
2. **Передавать history в прокси:** в `botRoutes.js` принимать от фронта `history` и отправлять в Python `{ message, history }`, чтобы при включённой нейросети был контекст диалога.
3. **Intent-ответы по контексту:** при вопросе «мой баланс» / «мои кейсы» бот может отвечать «Проверить баланс и кейсы можно в Профиле» (без доступа к API пользователя из бота) или в будущем — отдельный внутренний вызов backend с токеном пользователя (осторожно с безопасностью).
4. **Единый справочник фраз:** вынести в константы/файл все формулировки (как пополнить, как вывести, где trade link и т.д.) и использовать и в FAQ, и в системном промпте LLM.
5. **Логирование и метрики:** логировать в бэкенде (или в Python) тип ответа (faq/llm/fallback) и при необходимости агрегировать для улучшения FAQ и промпта.

---

## 14. Связка с backend (текущая и возможная)

- Сейчас: фронт → `POST /api/v1/bot/chat` (body: `{ message }`) → Node проксирует на Python `POST {BOT_SERVICE_URL}/api/chat` с тем же телом. Ответ: `{ success, reply }`.
- Рекомендация: в прокси добавить передачу `history`, в Python уже есть приём `history` в схеме и в `get_reply`; на фронте при включённом чате хранить последние N сообщений и отправлять их в `history`.

Файлы для правок:
- **Backend:** `chibox-site/backend/routes/botRoutes.js` — добавить в тело прокси-запроса `history: req.body.history`.
- **Python:** уже готово в `app/api/schemas.py` и `app/services/bot_service.py`.
