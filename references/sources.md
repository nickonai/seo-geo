# Источники

Правила платформ и поведение моделей меняются. Перед решением, которое зависит от конкретного правила, открой страницу и убедись, что оно действует. Если источник говорит иное, верь ему, а не этому скиллу.

## Google
- [Оптимизация под ИИ-функции](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide) — главный документ; что нужно и что не нужно
- [Как строятся и подтверждаются ответы](https://developers.google.com/search/docs/fundamentals/gen-ai-attribution-factuality)
- [Управление показом в ИИ](https://developers.google.com/search/docs/fundamentals/gen-ai-controls)
- [Полезное содержание](https://developers.google.com/search/docs/fundamentals/creating-helpful-content)
- [Спам-политики](https://developers.google.com/search/docs/essentials/spam-policies)
- [Галерея разметки](https://developers.google.com/search/docs/appearance/structured-data/search-gallery), [Article](https://developers.google.com/search/docs/appearance/structured-data/article), [товары](https://developers.google.com/search/docs/appearance/structured-data/merchant-listing), [курсы](https://developers.google.com/search/docs/appearance/structured-data/course), [организация](https://developers.google.com/search/docs/appearance/structured-data/organization)
- [JavaScript](https://developers.google.com/search/docs/crawling-indexing/javascript/javascript-seo-basics), [canonical](https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls), [sitemap](https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap), [языки](https://developers.google.com/search/docs/specialty/international/localized-versions), [Core Web Vitals](https://developers.google.com/search/docs/appearance/core-web-vitals)
- [Файл robots.txt и коды ответа](https://developers.google.com/crawling/docs/robots-txt/robots-txt-spec), [загрузчики по действию человека](https://developers.google.com/crawling/docs/crawlers-fetchers/google-user-triggered-fetchers), [переезд сайта](https://developers.google.com/search/docs/crawling-indexing/site-move-with-url-changes), [избранные источники](https://developers.google.com/search/docs/appearance/preferred-sources)
- [Настройка генеративных функций в Search Console](https://support.google.com/webmasters/answer/16908024)
- [Отчёты о генеративных функциях](https://developers.google.com/search/blog/2026/06/gen-ai-performance-reports)

## Яндекс
- [Индекс справки для агентов (llms.txt)](https://yandex.ru/support/webmaster/ru/llms.txt); у страниц есть версия `.md`
- [Как формируются ответы ИИ](https://yandex.ru/support/webmaster/ru/alice.html), [видимость в Алисе](https://yandex.ru/support/webmaster/ru/service/alice-answers)
- [ЭПОС](https://yandex.ru/support/webmaster/ru/epos), [качество сайта](https://yandex.ru/support/webmaster/ru/yandex-indexing/webmaster-advice.html), [добросовестность](https://yandex.ru/support/webmaster/ru/yandex-indexing/service-quality)
- [Роботы](https://yandex.ru/support/webmaster/ru/robot-workings/check-yandex-robots), [robots.txt](https://yandex.ru/support/webmaster/ru/controlling-robot/robots-txt), [Clean-param](https://yandex.ru/support/webmaster/ru/robot-workings/clean-param), [JavaScript](https://yandex.ru/support/webmaster/ru/yandex-indexing/rendering), [языковые версии](https://yandex.ru/support/webmaster/ru/yandex-indexing/locale-pages)
- [Товарная разметка](https://yandex.ru/support/webmaster/ru/supported-schemas/goods-prices), [хлебные крошки](https://yandex.ru/support/webmaster/ru/supported-schemas/navigation-links), [курсы](https://yandex.ru/support/webmaster/ru/search-appearance/education), [переезд](https://yandex.ru/support/webmaster/ru/yandex-indexing/moving-site)

## Другие системы
- OpenAI: [роботы](https://developers.openai.com/api/docs/bots), [Business Hub](https://help.openai.com/en/articles/20001635)
- Anthropic: [роботы](https://support.claude.com/en/articles/8896518)
- Perplexity: [роботы](https://docs.perplexity.ai/docs/resources/perplexity-crawlers)
- Microsoft: [AI Performance](https://blogs.bing.com/webmaster/2026/2/Introducing-AI-Performance-in-Bing-Webmaster-Tools-Public-Preview/), [новые отчёты](https://blogs.bing.com/webmaster/2026/06/New-AI-Visibility-Insights-in-Bing-Webmaster-Tools-Intents-Topics-Citation-Share-Compare), [советы по содержанию](https://about.ads.microsoft.com/en/blog/post/october-2025/optimizing-your-content-for-inclusion-in-ai-search-answers)
- Meta: [роботы](https://developers.facebook.com/docs/sharing/webmasters/web-crawlers/)
- [Стандарт robots.txt, RFC 9309](https://www.rfc-editor.org/rfc/rfc9309.html)
- [IndexNow](https://www.indexnow.org/documentation), [Schema.org](https://schema.org/), [валидатор](https://validator.schema.org/)

## Исследования
Это замеры и связи, а не правила. Смотри дату, рынок и кто автор.

| Источник | Что показал | Осторожно |
|---|---|---|
| [GEO, KDD 2024](https://arxiv.org/abs/2311.09735) | Источники, цитаты, статистика повышают видимость | Лабораторная установка, 2023–2024 |
| [Цитирование в ChatGPT](https://arxiv.org/abs/2610.15382) | Чаще цитируют то, что стабильно находится, стоит выше, совпадает с вопросом | Быстро меняется с моделями |
| [Бренд в пути поиска](https://arxiv.org/abs/2609.23162) | Без присутствия в найденном бренд называют в 3–4 % случаев; с цитатой своего сайта 49–58 % | Связь |
| [Стартапы и роботы](https://arxiv.org/abs/2611.36714) | Поисковых ИИ-роботов закрывают редко | Только стартапы |
| [Ahrefs, 75 тысяч брендов](https://ahrefs.com/blog/ai-brand-visibility-correlations/) | Упоминания и YouTube связаны с видимостью сильнее ссылочного веса | Корреляция, продавец инструмента |
| [Ahrefs, llms.txt](https://ahrefs.com/blog/llmstxt-study/) | 97 % файлов никто не запросил за месяц | Один месяц |
| [Vercel, роботы ИИ](https://vercel.com/blog/the-rise-of-the-ai-crawler), [Search Engine Land, JS](https://searchengineland.com/javascript-links-pages-invisible-ai-search-485228) | Роботы ИИ не исполняют JS | Проверять заново |
| [Самореклама в рейтингах](https://searchengineland.com/google-ai-overviews-cite-self-serving-listicles-recommend-competitors-480573), [разбор Lily Ray](https://lilyraynyc.substack.com/p/is-google-finally-cracking-down-on) | Цитируют список, советуют других; часть сайтов просела | Наблюдения |
| [Ahrefs, AI Mode и AI Overviews](https://ahrefs.com/blog/ai-overviews-vs-ai-mode/) | Общих ссылок 13,7 %, а выводы похожи | Меняется с обновлениями |
| [Peec AI, типы страниц](https://docs.peec.ai/research/content-types-cited-most-by-engine), [Seer, списки](https://www.seerinteractive.com/insights/the-listicle-window-is-closing-in-ai-search-30-decline-mom) | Доля списков в ссылках ChatGPT снижается, предпочтения систем различаются | Продавцы мониторинга и услуг; точные цифры по версиям модели известны в пересказах |
| [Claude и Brave](https://techcrunch.com/2025/03/21/anthropic-appears-to-be-using-brave-to-power-web-searches-for-its-claude-chatbot/) | Поиск Claude опирался на Brave | 2025 год, не подтверждено Anthropic напрямую для 2026 |
| [PromoPult, рунет](https://blog.promopult.ru/seo/issledovanie-kak-ii-v-poiske-otvechayut-v-raznyh-biznes-nishah.html) | Доля и источники ответов Алисы и Google | Агентство, свой набор запросов |
| [Датасет цитирований Алисы и Google](https://costeels.github.io/ai-citations/) | Совпадение источников 16 % | 5 тысяч запросов |
| [visiobrand, 317 тысяч цитат](https://visiobrand.io/ru/issledovaniya/kak-neyroseti-vybirayut-istochniki-317045-citat) | 20 доменов дают 42 % цитат | Продавец мониторинга |

## Как обновлять скилл
1. Раз в квартал или при заметной новости открой официальные документы из первых трёх разделов.
2. Правь факт в профильном справочнике; если сменился источник, обнови и ссылку здесь.
3. Новый приём записывай с меткой [Д], [И], [О] или [Г]. Числа из исследований — с названием источника, а не как общий закон.
4. Не добавляй данные конкретных проектов и клиентов, ключи и внутренние адреса.
