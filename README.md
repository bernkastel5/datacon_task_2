# Task 2 Datacon: PDF activity database

Результат: воспроизводимая CSV-БД фармакологических измерений из 8 PDF статей.

## Состав

- `extract_data.py` — скрипт сборки датасета
- `data/processed/activities.csv` — итоговая БД (530 записей)
- `README.md` — описание

## Как собрать

```bash
pip install PyMuPDF pandas
python3 extract_data.py
```

Скрипт проверяет наличие 8 PDF в текущей директории и создаёт `data/processed/activities.csv`.

## Источники

| ID | PDF | Статья |
|----|-----|--------|
| iyer_2012 | S0223523412000402 | Probes for narcotic receptor mediated phenomena. 44 |
| fulton_2008 | S0960894X08008214 | Hydrophobic esters/ethers of butorphanol at opioid receptors |
| yang_2009 | S0960894X09003679 | 3-substituted N-benzhydryl-nortropane NOP ligands |
| dolle_2009 | S0960894X09006222 | Kappa opioid antagonists from CJ-15,208 |
| kobayashi_2009 | S0960894X09006258 | Arylpyrazole ORL1 antagonists |
| li_2009 | naltrexamine-derivatives | 6α/6β-naltrexamine MOR selective antagonists |
| guerrini_2009 | neuropeptide-s-position-5 | NPS receptor peptide antagonists |
| pettersson_2009 | dibenzothiazepines | CB1 inverse agonists |

## Схема CSV (21 колонка)

| Колонка | Описание |
|---------|----------|
| `source_id` | Краткий ID статьи |
| `source_pdf` | Имя PDF файла |
| `source_title` | Полное название статьи |
| `doi` | DOI статьи |
| `table` | Таблица/фрагмент PDF |
| `compound_label` | ID соединения в статье |
| `compound_name` | Имя соединения |
| `compound_class` | Химический класс (morphinan, cyclic peptide, ...) |
| `assay_type` | Тип измерения (Ki, IC50, EC50, pKB, ...) |
| `target` | Мишень/рецептор |
| `value_raw` | Исходное значение |
| `unit_raw` | Исходная единица |
| `value_std` | Нормализованное значение |
| `unit_std` | Нормализованная единица (nM) |
| `qualifier` | Оператор: `>`, `<`, `not numeric` |
| `organism` | Вид/система |
| `cell_line` | Клеточная линия |
| `radioligand` | Радиолиганд |
| `condition` | Условия опыта |
| `conversion_rule` | Правило конвертации |
| `note` | Примечание |

## Нормализация

- Все значения связывания приведены к **nM**
- pKi/pIC50/pEC50/pKB: `nM = 10^(9 - p)`
- Неопределённые значения (`nd`, `c`, `e`) сохраняются с пустым `value_std`
- Операторы (`>`, `<`) сохраняются в `qualifier`

## Статистика

- **530 записей** из 8 статей
- **8 химических классов**: nortropane, morphinan, 2-aminobenzimidazole, cyclic peptide, arylpyrazole, naltrexamine derivative, peptide, dibenzothiazepine
- **Мишени**: MOR (122), KOR (79), DOR (63), NOP (51), ORL1 (26), hERG (10), NPSR (4), CB1 in vivo (18)
