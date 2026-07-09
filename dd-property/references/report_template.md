# Report template

Use this as the exact structure of every DD report. Placeholders in `{curly}`
are filled at runtime.

---

# DD доклад: {short_address}

**Идентификатор:** `{identifier}`
**Дата на доклада:** {report_date}
**Използвани данни от КАИС:** актуални към {kais_data_date}

---

## Общ score

**{score}/100** {color_band_emoji} — {band_label}

| Компонент | Score | Тегло |
|---|---|---|
| Ownership churn | {churn_score} | 30% |
| Current owner risk | {owner_risk_score} | 20% |
| Building health | {building_score} | 25% |
| Neighbourhood context | {neighbourhood_score} | 15% |
| Data quality | {data_quality_score} | 10% |

---

## 1. Профил

- **Тип:** {kind_bg}
- **Площ:** {area_m2} м²
- **Етаж:** {floor_no} от {building_total_floors}
- **Начин на трайно ползване:** {use_type_bg}
- **Официален адрес:** {address}
- **Родителска сграда:** `{building_identifier}` (постр. {year_built})

## 2. История на собствеността

Регистрирани {ownership_transitions} прехвърляния за наблюдавания период.

{ownership_timeline_table}

**Percentile spread на churn:**
- В рамките на сградата: {churn_percentile_building}%
- В рамките на 500m квартал: {churn_percentile_district}%

## 3. Текущ собственик

- **Тип:** {current_owner_type_bg}
- **Портфолио размер:** {current_owner_portfolio_size} имота
- **Интерпретация:** {current_owner_interpretation}

{current_owner_portfolio_breakdown_if_relevant}

## 4. Здраве на сградата

- Апартаменти в сградата: **{building_unit_count}**
- Апартаменти с 2+ прехвърляния за последните 5г.: **{pct_flipped_5yr}%**
- Юридически лица като собственици: **{pct_legal_owners}%**
- Държавни/общински дялове: **{pct_state_municipal}%**
- Хетерогенност на площите: **{size_heterogeneity}** (0=uniform, 1=extreme)

{building_notes}

## 5. Квартал (радиус 200м)

- Съседни имоти: **{nearby_count}**
- Индустриални/търговски дял: **{pct_nearby_commercial}%**
- Държавни/общински дял: **{pct_nearby_state}%**
- Owner diversity (Shannon entropy): **{owner_diversity}**

{neighbourhood_notes}

## 6. Красни флагове

{red_flags_bulleted_or_none_detected}

## 7. Картографски приложение

{map_annex_or_note_if_qgis_unavailable}

---

## Как да четете този доклад

Този доклад е **анализ, не препоръка.** Данните идват изключително от КАИС OpenData
(публикувано от АГКК) и не отчитат:
- Съдебни спорове (търси в отделен регистър)
- Ипотеки и тежести (търси в Имотния регистър)
- Реално състояние на имота (нужно е физическо посещение)
- Задължения за такси, консумативи, ремонти

**За реално решение за покупка задължително се консултирайте с адвокат.**
