# Проект №9 — Аналитика рекламных кампаний
# Направление: Дизайн и продвижение цифровых продуктов
# Датасет: Social Media Advertising Dataset (Kaggle)

# Вопросы, которые разбираем:
# 1. Какая платформа даёт лучший CTR?
# 2. Как цель кампании влияет на вовлечённость?
# 3. Связана ли стоимость с ROI?
# 4. Какой сегмент клиентов лучше конвертится?
# 5. Какая комбинация платформа+сегмент даёт лучший ROI?

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os
import numpy as np
from matplotlib.colors import LinearSegmentedColormap

# Цвета для графиков — подобрал пару сочетающихся оттенков
my_palette = ["#7FB5FF", "#66DEB5", "#F9A870", "#FA80A4"]

# Градиент для тепловых карт
my_heatmap = LinearSegmentedColormap.from_list(
    "my_heatmap", ["#7FB5FF", "#66DEB5", "#F9A870", "#FA80A4"]
)
plt.colormaps.register(my_heatmap)

# Папка для сохранения графиков
os.makedirs("output_graphs", exist_ok=True)

# Базовый стиль для графиков
sns.set_theme(style="whitegrid")
plt.rcParams["figure.facecolor"] = "white"


# --- Загрузка данных ---
print("=== Загрузка данных ===")
df = pd.read_csv("social_media_ads.csv")

print(f"Строк: {len(df)}, Столбцов: {len(df.columns)}")
print("Пример данных:")
print(df.head(3))


# --- Предобработка ---
print("\n=== Предобработка ===")

# Убираем знак $ и конвертируем стоимость в число
df["Acquisition_Cost"] = df["Acquisition_Cost"].str.replace("$", "", regex=False)
df["Acquisition_Cost"] = pd.to_numeric(df["Acquisition_Cost"])

# Дата в правильный формат
df["Date"] = pd.to_datetime(df["Date"])

# Считаем CTR в процентах
df["CTR"] = df["Clicks"] / df["Impressions"] * 100

# Проверка на пропуски
print(f"Пропущенные значения: {df.isnull().sum().sum()}")
print(f"Итоговый размер: {df.shape}")

# Краткая статистика по ключевым метрикам
print("\nСтатистика:")
print(df[["CTR", "ROI", "Conversion_Rate", "Engagement_Score", "Acquisition_Cost"]].describe().round(2))


# --- Q1: CTR по платформам ---
print("\n=== Q1: CTR по платформам ===")

q1 = df.groupby("Channel_Used").agg(
    avg_ctr=("CTR", "mean"),
    avg_engagement=("Engagement_Score", "mean"),
    count=("Campaign_ID", "count")
).reset_index()

q1 = q1.sort_values("avg_ctr", ascending=False)
q1["avg_ctr"] = q1["avg_ctr"].round(2)

print(q1.to_string(index=False))
print(f"Лидер по CTR: {q1.iloc[0]['Channel_Used']}")

# График
fig, axes = plt.subplots(1, 2, figsize=(12, 5))
fig.suptitle("Q1: CTR и Engagement по платформам", fontsize=13, fontweight="bold")

# CTR
axes[0].bar(q1["Channel_Used"], q1["avg_ctr"], color=my_palette, edgecolor="white", width=0.55)
for bar, val in zip(axes[0].patches, q1["avg_ctr"]):
    axes[0].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1, f"{val:.1f}%", ha="center", fontweight="bold")
axes[0].set_title("Средний CTR")
axes[0].set_ylabel("CTR, %")

# Engagement
axes[1].bar(q1["Channel_Used"], q1["avg_engagement"], color=my_palette, edgecolor="white", width=0.55)
for bar, val in zip(axes[1].patches, q1["avg_engagement"]):
    axes[1].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.02, f"{val:.2f}", ha="center", fontweight="bold")
axes[1].set_title("Средний Engagement Score")
axes[1].set_ylabel("Engagement")

plt.tight_layout()
plt.savefig("output_graphs/q1_platforms.png", dpi=150, bbox_inches="tight")
plt.close()
print("График сохранён: q1_platforms.png")


# --- Q2: Влияние цели кампании на вовлечённость ---
print("\n=== Q2: Цель кампании и вовлечённость ===")

q2 = df.groupby("Campaign_Goal").agg(
    engagement=("Engagement_Score", "mean"),
    conversion=("Conversion_Rate", "mean"),
    roi=("ROI", "mean"),
    count=("Campaign_ID", "count")
).reset_index()

q2["conversion_pct"] = (q2["conversion"] * 100).round(2)
q2 = q2.sort_values("engagement", ascending=False)

print(q2[["Campaign_Goal", "engagement", "conversion_pct", "roi"]].round(3).to_string(index=False))

# График
fig, axes = plt.subplots(1, 2, figsize=(13, 5))
fig.suptitle("Q2: Вовлечённость и конверсия по целям", fontsize=13, fontweight="bold")

# Bar chart по engagement
axes[0].barh(q2["Campaign_Goal"], q2["engagement"], color=my_palette, edgecolor="white", height=0.55)
axes[0].set_title("Engagement по целям")
axes[0].set_xlabel("Engagement Score")
axes[0].invert_yaxis()

# Violin plot по конверсии
sns.violinplot(data=df, x="Campaign_Goal", y="Conversion_Rate", palette=my_palette, ax=axes[1], cut=0)
axes[1].set_title("Распределение конверсии")
axes[1].set_xlabel("Цель кампании")
axes[1].tick_params(axis="x", rotation=15)

plt.tight_layout()
plt.savefig("output_graphs/q2_campaign_goals.png", dpi=150, bbox_inches="tight")
plt.close()
print("График сохранён: q2_campaign_goals.png")


# --- Q3: Стоимость vs ROI ---
print("\n=== Q3: Стоимость и ROI ===")

r = df["Acquisition_Cost"].corr(df["ROI"])
print(f"Корреляция Cost → ROI: r = {r:.4f}")

# Группируем по квартилям стоимости
df["cost_quartile"] = pd.qcut(df["Acquisition_Cost"], q=4, labels=["Low", "Med-Low", "Med-High", "High"])

q3_agg = df.groupby("cost_quartile", observed=True)["ROI"].mean().reset_index()
print("\nСредний ROI по группам стоимости:")
print(q3_agg.round(3).to_string(index=False))

# График
fig, axes = plt.subplots(1, 2, figsize=(13, 5))
fig.suptitle("Q3: Стоимость кампании и ROI", fontsize=13, fontweight="bold")

# Scatter с трендом
sample = df.sample(2000, random_state=42)
plat_colors = dict(zip(df["Channel_Used"].unique(), my_palette))
point_colors = sample["Channel_Used"].map(plat_colors)

axes[0].scatter(sample["Acquisition_Cost"], sample["ROI"], alpha=0.3, s=15, c=point_colors)
m, b = np.polyfit(df["Acquisition_Cost"], df["ROI"], 1)
x_line = [df["Acquisition_Cost"].min(), df["Acquisition_Cost"].max()]
axes[0].plot(x_line, [m*x + b for x in x_line], color="red", linewidth=2, label=f"Тренд (r={r:.2f})")
for plat, clr in plat_colors.items():
    axes[0].scatter([], [], color=clr, s=40, label=plat)
axes[0].set_xlabel("Acquisition Cost, $")
axes[0].set_ylabel("ROI")
axes[0].set_title(f"Cost vs ROI")
axes[0].legend(fontsize=8)

# ROI по квартилям
axes[1].bar(q3_agg["cost_quartile"].astype(str), q3_agg["ROI"], color=my_palette, edgecolor="white", width=0.55)
axes[1].set_title("Средний ROI по группам стоимости")
axes[1].set_xlabel("Группа стоимости")
axes[1].set_ylabel("ROI")
axes[1].tick_params(axis="x", rotation=10)

plt.tight_layout()
plt.savefig("output_graphs/q3_cost_roi.png", dpi=150, bbox_inches="tight")
plt.close()
print("График сохранён: q3_cost_roi.png")


# --- Q4: Конверсия по сегментам клиентов ---
print("\n=== Q4: Сегменты и конверсия ===")

q4 = df.groupby("Customer_Segment").agg(
    conversion=("Conversion_Rate", "mean"),
    roi=("ROI", "mean"),
    count=("Campaign_ID", "count")
).reset_index()

q4["conversion_pct"] = (q4["conversion"] * 100).round(2)
q4 = q4.sort_values("conversion_pct", ascending=False)

print(q4[["Customer_Segment", "conversion_pct", "roi"]].to_string(index=False))
print(f"Лучший сегмент: {q4.iloc[0]['Customer_Segment']}")

# Тепловая карта: платформа × сегмент
pivot = df.groupby(["Channel_Used", "Customer_Segment"])["Conversion_Rate"].mean().unstack()

fig, axes = plt.subplots(1, 2, figsize=(14, 5))
fig.suptitle("Q4: Конверсия по сегментам", fontsize=13, fontweight="bold")

# Bar chart
axes[0].bar(q4["Customer_Segment"], q4["conversion_pct"], color=my_palette, edgecolor="white", width=0.55)
for bar, val in zip(axes[0].patches, q4["conversion_pct"]):
    axes[0].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.01, f"{val:.2f}%", ha="center", fontweight="bold")
axes[0].set_title("Конверсия по сегменту")
axes[0].set_ylabel("Conversion Rate, %")
axes[0].tick_params(axis="x", rotation=10)

# Heatmap
sns.heatmap(pivot * 100, ax=axes[1], annot=True, fmt=".2f", cmap="my_heatmap", linewidths=0.5, cbar_kws={"label": "Conversion Rate, %"})
axes[1].set_title("Платформа × Сегмент")
axes[1].set_xlabel("Сегмент")
axes[1].set_ylabel("Платформа")
axes[1].tick_params(axis="x", rotation=15)

plt.tight_layout()
plt.savefig("output_graphs/q4_segments.png", dpi=150, bbox_inches="tight")
plt.close()
print("График сохранён: q4_segments.png")


# --- Q5: Лучшее сочетание платформа + сегмент по ROI ---
print("\n=== Q5: ROI по платформе и сегменту ===")

roi_pivot = df.pivot_table(values="ROI", index="Channel_Used", columns="Customer_Segment", aggfunc="median")

print("Медианный ROI:")
print(roi_pivot.round(2).to_string())

# Находим лучшее сочетание
best_platform = roi_pivot.max(axis=1).idxmax()
best_segment = roi_pivot.loc[best_platform].idxmax()
print(f"\nЛучшая комбинация: {best_platform} + {best_segment}")
print(f"ROI: {roi_pivot.loc[best_platform, best_segment]:.2f}x")

# График
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
fig.suptitle("Q5: ROI по платформе и сегменту", fontsize=13, fontweight="bold")

# Heatmap ROI
sns.heatmap(roi_pivot, ax=axes[0], annot=True, fmt=".2f", cmap="my_heatmap", linewidths=0.5, cbar_kws={"label": "Median ROI"})
axes[0].set_title("ROI: платформа × сегмент")
axes[0].set_xlabel("Сегмент")
axes[0].set_ylabel("Платформа")
axes[0].tick_params(axis="x", rotation=15)

# Барчат по платформам
roi_by_platform = df.groupby("Channel_Used")["ROI"].median().sort_values(ascending=False)
axes[1].bar(roi_by_platform.index.tolist(), roi_by_platform.values, color=my_palette, edgecolor="white", width=0.55)
for bar, val in zip(axes[1].patches, roi_by_platform.values):
    axes[1].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.02, f"{val:.2f}x", ha="center", fontweight="bold")
axes[1].set_title("Медианный ROI по платформам")
axes[1].set_ylabel("ROI")
axes[1].tick_params(axis="x", rotation=10)

plt.tight_layout()
plt.savefig("output_graphs/q5_roi.png", dpi=150, bbox_inches="tight")
plt.close()
print("График сохранён: q5_roi.png")


# --- Итоговые выводы ---
print("\n" + "="*50)
print("ВЫВОДЫ:")
print("="*50)
print(f"1. Лучший CTR: {q1.iloc[0]['Channel_Used']} ({q1.iloc[0]['avg_ctr']:.1f}%)")
print(f"2. Лучшая вовлечённость: {q2.iloc[0]['Campaign_Goal']}")
print(f"3. Связь стоимость→ROI: r = {r:.2f} (слабая)")
print(f"4. Лучший сегмент: {q4.iloc[0]['Customer_Segment']} ({q4.iloc[0]['conversion_pct']:.2f}%)")
print(f"5. Топ-комбинация: {best_platform} + {best_segment}")
print("\nГотово! Графики в папке output_graphs/")