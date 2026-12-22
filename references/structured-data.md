# Разметка: JSON-LD, микроданные и фиды

Разметка помогает поисковику однозначно прочитать факты и иногда даёт красивый сниппет. Она **не повышает позиции сама по себе** (так прямо пишет и Яндекс) и **не является пропуском в ответы ИИ** (так прямо пишет Google). Сначала текст на странице, потом разметка тех же фактов.

## Правила

1. Размечай только то, что человек видит на этой странице. Цена, рейтинг, дата, автор совпадают до символа.
2. Генерируй из того же источника данных, что и страницу. Ручной JSON устаревает первым.
3. Клади в серверный HTML. Экранируй `<` как `\u003c`, чтобы текст не сломал `<script>`.
4. Один стабильный `@id` на сущность: `https://example.com/#org`. Другие блоки ссылаются на него.
5. Не заполняй поля выдумкой ради «полноты». Нет данных — нет поля.
6. Проверяй: Rich Results Test (Google), валидатор микроразметки в Вебмастере (Яндекс), validator.schema.org (общий).
7. Появление сниппета не гарантировано. Яндексу на обработку нужно до двух недель. [Д]

## Что где работает

| Тип | Google | Яндекс | Когда ставить |
|---|---|---|---|
| `Organization` | Логотип, сведения о компании | Организации и адреса (подтипы `LocalBusiness` и др.) | Главная или «О нас» |
| `WebSite` | Название сайта | — | Главная |
| `BreadcrumbList` | Да | Да, именно JSON-LD | Все вложенные страницы |
| `Article` / `BlogPosting` | Да | Общая семантика | Статьи |
| `ProfilePage` + `Person` | Да | — | Страница автора |
| `Product` + `Offer` | Да, сниппет и товарные блоки | Да: `name`, `description`, `brand`, `image`, цена, валюта, наличие | Страница одного товара |
| `Course` | Список курсов, нужно минимум 3 курса | Подборка курсов через YML-фид | Онлайн-школы |
| `Event` | Да | Мероприятия через отдельные способы | Настоящие события с датой |
| `VideoObject` | Да | Видео | Страница, где видео главное |
| `LocalBusiness` | Да | Яндекс Бизнес важнее | Физическая точка |
| `SoftwareApplication` | Да, при выполнении условий по цене и отзывам | Программы | Приложения, SaaS |
| `QAPage` | Один вопрос и ответы пользователей | Да, сниппет на телефоне | Форум, сервис вопросов |
| `FAQPage` | **Сниппет отменён в 2026 году** | Не заявлен отдельным сниппетом | Обычно не нужен; видимые вопросы и ответы полезны и без него |
| `HowTo` | **Отменён** | — | Не ставить ради сниппета |
| `Review`, `AggregateRating` | Только где разрешено | Отзывы об организации — через Яндекс Бизнес | Не размечать звёздами отзывы о самой компании на её же сайте |
| `Speakable`, «AI schema» | Нет пользы для обычного сайта | — | Не ставить |

Товары, курсы, недвижимость, услуги в особых блоках Яндекса чаще требуют **YML-фид**, а не разметку. Для Google-товаров — Merchant Center. Список поддерживаемых типов меняется: сверяй с галереей Google и справкой Яндекса.

## Примеры

### Компания и сайт (главная)

```html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "Organization",
      "@id": "https://example.com/#org",
      "name": "Бренд",
      "legalName": "ООО «Бренд»",
      "alternateName": "Brand",
      "url": "https://example.com/",
      "logo": "https://example.com/logo.png",
      "description": "Бренд — это онлайн-школа аналитики для начинающих.",
      "founder": { "@type": "Person", "@id": "https://example.com/about#founder", "name": "Имя Фамилия" },
      "foundingDate": "2021",
      "contactPoint": { "@type": "ContactPoint", "contactType": "customer support", "email": "help@example.com" },
      "sameAs": ["https://vk.com/brand", "https://www.youtube.com/@brand"]
    },
    {
      "@type": "WebSite",
      "@id": "https://example.com/#site",
      "name": "Бренд",
      "url": "https://example.com/",
      "inLanguage": "ru",
      "publisher": { "@id": "https://example.com/#org" }
    }
  ]
}
</script>
```

Логотип не меньше 112×112 px. `sameAs` — только настоящие официальные профили. Тип компании выбирай самый точный: `EducationalOrganization`, `Dentist`, `OnlineStore`.

### Статья

```json
{
  "@context": "https://schema.org",
  "@type": "BlogPosting",
  "@id": "https://example.com/blog/kak-vybrat-krm#article",
  "mainEntityOfPage": "https://example.com/blog/kak-vybrat-krm",
  "headline": "Как выбрать CRM для отдела из пяти человек",
  "description": "Критерии, цены и три частые ошибки.",
  "image": ["https://example.com/img/crm-16x9.jpg"],
  "datePublished": "2026-03-02T10:00:00+03:00",
  "dateModified": "2026-03-20T12:00:00+03:00",
  "inLanguage": "ru",
  "author": { "@type": "Person", "name": "Имя Фамилия", "url": "https://example.com/authors/imya" },
  "publisher": { "@id": "https://example.com/#org" }
}
```

`author.name` — только имя, без должности и «Автор:». `datePublished` — день публикации статьи, а не вебинара или записи. `dateModified` меняется только при существенной правке и видна на странице.

### Хлебные крошки

```json
{
  "@context": "https://schema.org",
  "@type": "BreadcrumbList",
  "itemListElement": [
    { "@type": "ListItem", "position": 1, "name": "Блог", "item": "https://example.com/blog" },
    { "@type": "ListItem", "position": 2, "name": "Как выбрать CRM" }
  ]
}
```

### Товар

```json
{
  "@context": "https://schema.org",
  "@type": "Product",
  "@id": "https://example.com/p/lampa#product",
  "name": "Лампа настольная L1",
  "description": "Лампа с тёплым светом 2700K для чтения.",
  "image": ["https://example.com/img/l1.jpg"],
  "sku": "L1",
  "brand": { "@type": "Brand", "name": "Бренд" },
  "offers": {
    "@type": "Offer",
    "url": "https://example.com/p/lampa",
    "price": "4990",
    "priceCurrency": "RUB",
    "availability": "https://schema.org/InStock",
    "itemCondition": "https://schema.org/NewCondition",
    "shippingDetails": {
      "@type": "OfferShippingDetails",
      "shippingRate": { "@type": "MonetaryAmount", "value": "300", "currency": "RUB" },
      "shippingDestination": { "@type": "DefinedRegion", "addressCountry": "RU" },
      "deliveryTime": {
        "@type": "ShippingDeliveryTime",
        "handlingTime": { "@type": "QuantitativeValue", "minValue": 0, "maxValue": 1, "unitCode": "DAY" },
        "transitTime": { "@type": "QuantitativeValue", "minValue": 2, "maxValue": 5, "unitCode": "DAY" }
      }
    },
    "hasMerchantReturnPolicy": {
      "@type": "MerchantReturnPolicy",
      "applicableCountry": "RU",
      "returnPolicyCategory": "https://schema.org/MerchantReturnFiniteReturnWindow",
      "merchantReturnDays": 14,
      "returnMethod": "https://schema.org/ReturnByMail",
      "returnFees": "https://schema.org/ReturnFeesCustomerResponsibility"
    }
  }
}
```

- Google для товарного блока требует название, картинку и предложение с ценой и валютой; доставка и возврат рекомендуются и снимают предупреждения. [Д]
- Цена и валюта — те, что видит покупатель этой страны.
- Если цена «от», для Яндекса есть `AggregateOffer` с `lowPrice`: в сниппете будет «от N». [Д]
- `aggregateRating` — только из настоящих отзывов об этом товаре, видимых на странице.

### Курс

```json
{
  "@context": "https://schema.org",
  "@type": "Course",
  "name": "SQL для аналитиков",
  "description": "Запросы, соединения и отчёты на реальных данных.",
  "url": "https://example.com/courses/sql",
  "provider": { "@id": "https://example.com/#org" },
  "offers": { "@type": "Offer", "category": "Paid", "price": "24900", "priceCurrency": "RUB" },
  "hasCourseInstance": {
    "@type": "CourseInstance",
    "courseMode": "Online",
    "courseWorkload": "PT40H"
  }
}
```

Для списка курсов Google нужно не меньше трёх курсов и `ItemList` с их адресами. Вебинары и мотивационные встречи курсами не размечай.

### Мероприятие, которое потом станет статьёй

До события: `Event` с `startDate`, `eventAttendanceMode`, `location` (`VirtualLocation`), `organizer`. После: на том же адресе — статья с записью; `Event` убери или оставь только с прошедшей датой, главным сделай `Article` и `VideoObject`.

### Видео

```json
{
  "@context": "https://schema.org",
  "@type": "VideoObject",
  "name": "Как настроить отчёт за 10 минут",
  "description": "Пошагово: источник данных, фильтры, отправка по почте.",
  "thumbnailUrl": ["https://example.com/video/otchet.jpg"],
  "uploadDate": "2026-03-10T12:00:00+03:00",
  "duration": "PT10M12S",
  "embedUrl": "https://www.youtube.com/embed/ID"
}
```

### Автор

```json
{
  "@context": "https://schema.org",
  "@type": "ProfilePage",
  "mainEntity": {
    "@type": "Person",
    "@id": "https://example.com/authors/imya#person",
    "name": "Имя Фамилия",
    "jobTitle": "Руководитель аналитики",
    "worksFor": { "@id": "https://example.com/#org" },
    "knowsAbout": ["SQL", "продуктовая аналитика"],
    "sameAs": ["https://www.linkedin.com/in/imya"]
  }
}
```

### Локальный бизнес

`LocalBusiness` (точный подтип): `name`, `address` (`PostalAddress`), `telephone`, `openingHoursSpecification`, `geo`, `priceRange`, `url`, `image`. Должно совпадать с Google Business Profile, Яндекс Бизнесом, 2ГИС и Bing Places.

### React / Next.js

```tsx
export function JsonLd({ data }: { data: object }) {
  return (
    <script
      type="application/ld+json"
      dangerouslySetInnerHTML={{ __html: JSON.stringify(data).replace(/</g, "\\u003c") }}
    />
  );
}
```

Используй в серверном компоненте, чтобы блок попал в исходный HTML.

## Частые ошибки

- `url`, `logo`, `@id` ведут на старый или тестовый домен.
- Цена в разметке из базы, а на странице — со скидкой.
- `datePublished` = дата сборки сайта.
- Один и тот же `Product` на странице списка и на всех карточках.
- Два противоречивых блока: один от темы CMS, другой от плагина.
- `Organization` разный на каждой странице, без общего `@id`.
- Рейтинг «4,9 из 5» без отзывов.
