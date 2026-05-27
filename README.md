# Проект №9: Аналитика рекламных кампаний в соцсетях

Направление: Дизайн и продвижение цифровых продуктов  
Датасет: Social Media Advertising Dataset [Посмотреть на Kaggle](https://www.kaggle.com/datasets/jsonk11/social-media-advertising-dataset)
Исследование: [Посмотреть на Buildin](https://buildin.ai/share/b2922aa3-ef3b-4449-93ff-c3503b0172b8?code=WAMT3C)

---

## Цель
Разобраться, какие платформы и сегменты работают лучше всего в рекламных кампаниях, и как связаны стоимость, CTR, конверсия и ROI.

### Вопросы:
1. Какая платформа даёт наибольший CTR?
2. Как цель кампании влияет на вовлечённость?
3. Есть ли связь между стоимостью и ROI?
4. Какой сегмент клиентов лучше конвертится?
5. Какая комбинация платформа+сегмент даёт лучший ROI?

---

## Как запустить

### Требования
- Python 3.8–3.11
- pip

### Установка библиотек
```bash
pip install pandas matplotlib seaborn numpy
```

### Данные
Скачай датасет с Kaggle: [Social Media Advertising Dataset](https://www.kaggle.com/datasets/jsonk11/social-media-advertising-dataset)  
Положи файл `social_media_ads.csv` в ту же папку, где лежит скрипт.

### Запуск
```bash
python social_ads_analysis.py
```

---

## Структура папки
```
project_folder/
├── README.md
├── social_ads_analysis.py
├── social_media_ads.csv
├── requirements.txt (опционально)
└── output_graphs/
    ├── q1_platforms.png
    ├── q2_campaign_goals.png
    ├── q3_cost_roi.png
    ├── q4_segments.png
    └── q5_roi.png
```

---

## Что будет после запуска

В консоли:
- Статистика по данным
- Ответы на 5 вопросов с цифрами
- Краткие выводы

В папке output_graphs/:
- q1_platforms.png — CTR и engagement по платформам
- q2_campaign_goals.png — вовлечённость и конверсия по целям
- q3_cost_roi.png — стоимость vs ROI (scatter + квартили)
- q4_segments.png — конверсия по сегментам + тепловая карта
- q5_roi.png — ROI по комбинациям платформа×сегмент

---

## Библиотеки

- pandas — работа с таблицами
- numpy — вычисления, корреляции
- matplotlib — базовые графики
- seaborn — статистические визуализации

---

## Частые проблемы

**ModuleNotFoundError**  
→ Выполнить: `pip install pandas matplotlib seaborn numpy`

**FileNotFoundError: social_media_ads.csv**  
→ Скачать датасет и положить его в папку со скриптом

**UnicodeDecodeError при загрузке CSV**  
→ Добавить параметр: `pd.read_csv("file.csv", encoding="utf-8")`

**Графики не сохраняются в output_graphs/**  
→ Проверить, есть ли права на запись в папку, или создать её вручную

---

## Автор
Балаян А.Э., направление «Дизайн и продвижение цифровых продуктов»  
*Проект выполнен в учебных целях*
