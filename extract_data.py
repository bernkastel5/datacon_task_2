from __future__ import annotations

import csv
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PDF_DIR = ROOT
OUT = ROOT / "data" / "processed" / "activities.csv"


SOURCES = {
    "iyer_2012": {
        "pdf": "1-s2.0-S0223523412000402-main.pdf",
        "title": "Probes for narcotic receptor mediated phenomena. 44.",
        "doi": "10.1016/j.ejmech.2012.01.025",
    },
    "fulton_2008": {
        "pdf": "1-s2.0-S0960894X08008214-main.pdf",
        "title": "Synthesis and pharmacological evaluation of hydrophobic esters and ethers of butorphanol at opioid receptors",
        "doi": "10.1016/j.bmcl.2008.07.054",
    },
    "yang_2009": {
        "pdf": "1-s2.0-S0960894X09003679-main.pdf",
        "title": "Identification of 3-substituted N-benzhydryl-nortropane analogs as nociceptin receptor ligands",
        "doi": "10.1016/j.bmcl.2009.03.057",
    },
    "dolle_2009": {
        "pdf": "1-s2.0-S0960894X09006222-main.pdf",
        "title": "Nascent SAR study of kappa opioid receptor antagonists derived from CJ-15,208",
        "doi": "10.1016/j.bmcl.2009.04.105",
    },
    "kobayashi_2009": {
        "pdf": "1-s2.0-S0960894X09006258-main.pdf",
        "title": "Discovery of novel arylpyrazole series as potent and selective ORL1 antagonists",
        "doi": "10.1016/j.bmcl.2009.04.116",
    },
    "li_2009": {
        "pdf": "design-synthesis-and-biological-evaluation-of-6α-and-6β-n-heterocyclic-substituted-naltrexamine-derivatives-as-μ-opioid.pdf",
        "title": "Design, synthesis, and biological evaluation of naltrexamine derivatives as MOR selective antagonists",
        "doi": "10.1021/jm801272c",
    },
    "guerrini_2009": {
        "pdf": "further-studies-at-neuropeptide-s-position-5-discovery-of-novel-neuropeptide-s-receptor-antagonists.pdf",
        "title": "Further studies at Neuropeptide S position 5",
        "doi": "10.1021/jm900604g",
    },
    "pettersson_2009": {
        "pdf": "synthesis-and-evaluation-of-dibenzothiazepines-a-novel-class-of-selective-cannabinoid-1-receptor-inverse-agonists.pdf",
        "title": "Synthesis and evaluation of dibenzothiazepines as selective CB1 inverse agonists",
        "doi": "10.1021/jm801534c",
    },
}


METADATA = {
    "iyer_2012": {
        "compound_class": "nortropane",
        "organism": "human",
        "cell_line": "CHO",
        "radioligand": "[3H]DAMGO (MOR), [3H]DPDPE (DOR), [3H]U69,593 (KOR)",
    },
    "fulton_2008": {
        "compound_class": "morphinan",
        "organism": "human",
        "cell_line": "CHO",
        "radioligand": "[3H]DAMGO (MOR), [3H]Naltindole (DOR), [3H]U69,593 (KOR)",
    },
    "yang_2009": {
        "compound_class": "2-aminobenzimidazole",
        "organism": "human",
        "cell_line": "HEK293",
        "radioligand": "[3H]nociceptin (NOP), [3H]DAMGO (MOP)",
    },
    "dolle_2009": {
        "compound_class": "cyclic peptide",
        "organism": "human",
        "cell_line": "CHO",
        "radioligand": "[3H]U69,593 (KOR), [3H]DAMGO (MOR), [3H]DPDPE (DOR)",
    },
    "kobayashi_2009": {
        "compound_class": "arylpyrazole",
        "organism": "human",
        "cell_line": "HEK293",
        "radioligand": "[3H]nociceptin (ORL1), [3H]diprenorphin (MOR), [3H]U69,593 (KOR)",
    },
    "li_2009": {
        "compound_class": "naltrexamine derivative",
        "organism": "human / mouse",
        "cell_line": "CHO",
        "radioligand": "[3H]DAMGO (MOR), [3H]DPDPE (DOR), [3H]U69,593 (KOR)",
    },
    "guerrini_2009": {
        "compound_class": "peptide",
        "organism": "mouse",
        "cell_line": "HEK293mNPSR",
        "radioligand": "",
    },
    "pettersson_2009": {
        "compound_class": "dibenzothiazepine",
        "organism": "human / mouse / rat",
        "cell_line": "HEK293 / R-SAT",
        "radioligand": "[3H]SR141716A (CB1)",
    },
}


def value_parts(raw: str) -> tuple[str, str, str]:
    raw = str(raw).strip()
    if raw.lower() in {"nd", "na", "inactive", "c", "e", "-"}:
        return raw, "", "not numeric"
    operator = ""
    if raw.startswith(">"):
        operator = ">"
    if raw.startswith("<"):
        operator = "<"
    match = re.search(r"[-+]?\d+(?:,\d{3})*(?:\.\d+)?", raw)
    if not match:
        return raw, "", "not parsed"
    return raw, str(float(match.group(0).replace(",", ""))), operator


def maybe_p_to_nm(raw: str) -> tuple[str, str, str]:
    raw_value, parsed, qualifier = value_parts(raw)
    if not parsed:
        return raw_value, "", qualifier
    nm = 10 ** (9 - float(parsed))
    return raw_value, f"{nm:.6g}", qualifier


def add_row(rows, source, table, compound, assay, target, raw, unit, **extra):
    value_raw, value_std, qualifier = value_parts(raw)
    meta = METADATA.get(source, {})
    conversion = ""
    if extra.get("note") == "converted from p-scale: nM = 10^(9 - p)":
        conversion = "p-scale -> nM: 10^(9-p)"
    elif unit == "nM" and value_std:
        conversion = "already in nM"
    rows.append(
        {
            "source_id": source,
            "source_pdf": SOURCES[source]["pdf"],
            "source_title": SOURCES[source]["title"],
            "doi": SOURCES[source]["doi"],
            "table": table,
            "compound_label": compound,
            "compound_name": extra.get("compound_name", ""),
            "compound_class": meta.get("compound_class", ""),
            "assay_type": assay,
            "target": target,
            "value_raw": value_raw,
            "unit_raw": unit,
            "value_std": value_std,
            "unit_std": unit,
            "qualifier": qualifier,
            "organism": meta.get("organism", ""),
            "cell_line": meta.get("cell_line", ""),
            "radioligand": meta.get("radioligand", ""),
            "condition": extra.get("condition", ""),
            "conversion_rule": conversion,
            "note": extra.get("note", ""),
        }
    )


def add_p_row(rows, source, table, compound, assay, target, raw, **extra):
    value_raw, value_std, qualifier = maybe_p_to_nm(raw)
    meta = METADATA.get(source, {})
    rows.append(
        {
            "source_id": source,
            "source_pdf": SOURCES[source]["pdf"],
            "source_title": SOURCES[source]["title"],
            "doi": SOURCES[source]["doi"],
            "table": table,
            "compound_label": compound,
            "compound_name": extra.get("compound_name", ""),
            "compound_class": meta.get("compound_class", ""),
            "assay_type": assay,
            "target": target,
            "value_raw": value_raw,
            "unit_raw": extra.get("p_unit", "p-value"),
            "value_std": value_std,
            "unit_std": "nM",
            "qualifier": qualifier,
            "organism": meta.get("organism", ""),
            "cell_line": meta.get("cell_line", ""),
            "radioligand": meta.get("radioligand", ""),
            "condition": extra.get("condition", ""),
            "conversion_rule": "p-scale -> nM: 10^(9-p)",
            "note": "converted from p-scale: nM = 10^(9 - p)",
        }
    )


def add_binding_set(rows, source, table, compound, values, unit="nM", assay="Ki"):
    for target, raw in values.items():
        add_row(rows, source, table, compound, assay, target, raw, unit)


def build_rows():
    rows = []

    # === Paper 1: iyer_2012 — nortropane opioid ligands ===
    for compound, values in {
        "2a [2]": {"MOR": "45 +/- 4", "DOR": "720 +/- 40", "KOR": "690 +/- 30"},
        "2b [2]": {"MOR": "0.19 +/- 0.01", "DOR": "13 +/- 1", "KOR": "184 +/- 9"},
        "3a": {"MOR": "138 +/- 8", "DOR": "7200 +/- 481", "KOR": "3800 +/- 150"},
        "3b": {"MOR": "74 +/- 6", "DOR": "5800 +/- 424", "KOR": "751 +/- 60"},
        "4a": {"MOR": "346 +/- 33", "DOR": ">15000", "KOR": "8300 +/- 662"},
        "4b": {"MOR": "4.6 +/- 0.42", "DOR": "1000 +/- 113", "KOR": "604 +/- 28"},
        "5": {"MOR": "315 +/- 20", "DOR": ">10000", "KOR": "483 +/- 24"},
        "20": {"MOR": "22 +/- 2.4", "DOR": ">7800", "KOR": "140 +/- 7"},
        "Morphine": {"MOR": "2.6 +/- 0.01", "DOR": "605 +/- 36", "KOR": "299 +/- 49"},
        "DAMGO": {"MOR": "1.2 +/- 0.1", "DOR": "1500 +/- 170"},
        "U69,593": {"MOR": "2370 +/- 94", "DOR": "12540 +/- 1075", "KOR": "3.5 +/- 0.3"},
    }.items():
        add_binding_set(rows, "iyer_2012", "Table 2", compound, values)
    for compound, raw in {"20": "154 +/- 0.09", "4b": "12 +/- 2", "Naloxone": "2.3 +/- 0.3"}.items():
        add_row(rows, "iyer_2012", "Table 3", compound, "Ke", "MOR", raw, "nM")

    # === Paper 2: fulton_2008 — butorphanol esters/ethers ===
    fulton_rows = [
        ("15a (levorphanol)", "0.21 +/- 0.017", "4.2 +/- 0.45", "2.3 +/- 0.26", "3.5"),
        ("24", "6.7 +/- 1.7", "12 +/- 2.4", "11 +/- 0.44", "7.0"),
        ("3a5a (MCL-101)", "0.23 +/- 0.01", "5.9 +/- 0.55", "0.079 +/- 0.003", "4.9"),
        ("3b (butorphanol)", "0.22 +/- 0.012", "12 +/- 1.1", "0.12 +/- 0.12", "3.7"),
        ("4a (MCL-474)", "2.7 +/- 0.36", "190 +/- 12", "0.87 +/- 0.042", "7.5"),
        ("4b (MCL-488)", "0.32 +/- 0.019", "63 +/- 1.4", "0.48 +/- 0.10", "5.6"),
        ("4c (MCL-489)", "2.3 +/- 0.12", "96 +/- 10", "1.3 +/- 0.21", "6.4"),
        ("4d (MCL-603)", "0.061 +/- 0.006", "22 +/- 1.8", "0.048 +/- 0.003", "5.2"),
        ("4e (MCL-601)", "15 +/- 1.6", "690 +/- 16", "18 +/- 1.2", "7.8"),
        ("4f (MCL-602)", "0.22 +/- 0.003", "23 +/- 1.7", "0.21 +/- 0.009", "5.5"),
        ("5a (MCL-486)", "55 +/- 3.4", "760 +/- 5.3", "67 +/- 7.7", "4.0"),
        ("5b (MCL-485)", "18 +/- 1.6", "490 +/- 13", "8.6 +/- 1.2", "3.8"),
        ("5c (MCL-499)", "21", "670", "28", "6.1"),
        ("5d (MCL-600)", "10 +/- 1.1", "500 +/- 27", "9.0 +/- 0.76", "5.5"),
        ("5e (MCL-604)", "16", "1500", "28", "6.23"),
        ("5f (MCL-605)", "3.9", "930", "5.2", "5.26"),
    ]
    for compound, mor, dor, kor, clogp in fulton_rows:
        add_binding_set(rows, "fulton_2008", "Table 1", compound, {"MOR": mor, "DOR": dor, "KOR": kor})
        add_row(rows, "fulton_2008", "Table 1", compound, "CLogP", "compound", clogp, "logP")

    # === Paper 3: yang_2009 — NOP receptor ligands ===
    yang_sets = {
        "Table 1": [
            ("14", "4", "52"), ("15", "7", "123"), ("16", "15", "143"), ("17", "29", "153"),
            ("18", "6", "26"), ("19", "22", "133"), ("20", "31", "205"), ("21", "72", "nd"),
            ("22", "75", "481"), ("23", "122", "nd"), ("24", "401", "1315"), ("25", ">1000", "nd"),
        ],
        "Table 2": [
            ("26", "10", "348"), ("27", "15", "468"), ("28", "16", "nd"), ("29", "47", "nd"),
            ("30", "9", "74"), ("31", "19", "367"), ("32", ">1000", "nd"),
        ],
        "Table 3": [
            ("33", "10", "343"), ("34", "7", "209"), ("35", "6", "312"), ("36", "10", "601"),
            ("37", "10", "741"), ("38", "12", "887"), ("39", "12", "961"), ("40", "42", "840"),
        ],
        "Table 4": [
            ("41", "3", "85"), ("42", "10", "284"), ("43", "3", "190"),
            ("44", "18", "nd"), ("45", "36", "nd"), ("46", "56", "nd"),
        ],
    }
    for table, items in yang_sets.items():
        for compound, nop, mop in items:
            add_binding_set(rows, "yang_2009", table, compound, {"NOP": nop, "MOP": mop})
    for compound, nop_ec50, nop_stim, mop_ec50, mop_stim in [
        ("15", "20", "95", "733", "89"), ("16", "44", "145", "368", "97"),
        ("17", "63", "75", "421", "89"), ("41", "11", "108", "540", "107"),
        ("46", "14", "85", "1563", "59"), ("35", "19", "84", "1933", "68"),
        ("37", "87", "92", "3777", "52"),
    ]:
        add_row(rows, "yang_2009", "Table 6", compound, "GTPgammaS EC50", "NOP", nop_ec50, "nM")
        add_row(rows, "yang_2009", "Table 6", compound, "GTPgammaS stimulation", "NOP", nop_stim, "%")
        add_row(rows, "yang_2009", "Table 6", compound, "GTPgammaS EC50", "MOP", mop_ec50, "nM")
        add_row(rows, "yang_2009", "Table 6", compound, "GTPgammaS stimulation", "MOP", mop_stim, "%")

    # === Paper 4: dolle_2009 — cyclic peptide opioid antagonists ===
    for compound, kappa, mu, delta, ratio, ic50_k, ic50_m in [
        ("1", "29", "130", "2000", "4.5", "440", "25"),
        ("2", "3.8", "30", "c", "7.9", "140", "21"),
        ("3", "220", "670", "c", "3.0", "e", "e"),
        ("4", "140", "120", "c", "0.85", "e", "e"),
        ("5", "78", "37", "670", "0.47", "e", "e"),
        ("6", "20", "40", "3400", "2.0", "e", "e"),
        ("7", "66", "170", "c", "2.6", "e", "e"),
        ("8", "14", "43", "c", "3.1", "e", "e"),
        ("9", "28", "210", "c", "7.5", "e", "e"),
        ("10", "21", "48", "c", "2.3", "e", "e"),
        ("11", "1300", "2200", "c", "1.7", "e", "e"),
        ("12", "5.2", "22", "c", "4.2", "5.0", "48"),
        ("13", "270", "770", "c", "2.8", "e", "e"),
        ("14", "c", "c", "c", "-", "e", "e"),
        ("15", "c", "c", "c", "-", "e", "e"),
        ("16", "c", "340", "c", "-", "e", "e"),
        ("17", "c", "360", "c", "-", "e", "e"),
    ]:
        add_binding_set(rows, "dolle_2009", "Table 1", compound, {"KOR": kappa, "MOR": mu, "DOR": delta})
        add_row(rows, "dolle_2009", "Table 1", compound, "selectivity ratio", "MOR/KOR", ratio, "ratio")
        add_row(rows, "dolle_2009", "Table 1", compound, "GTPgammaS IC50", "KOR", ic50_k, "nM")
        add_row(rows, "dolle_2009", "Table 1", compound, "GTPgammaS IC50", "MOR", ic50_m, "nM")

    # === Paper 5: kobayashi_2009 — arylpyrazole ORL1 antagonists ===
    for compound, orl1, herg, logd in [
        ("1", "350", "", ""), ("7", "150", "", ""), ("8", "150", "", ""), ("9", "75", "", ""),
        ("10", ">1000", "", ""), ("11", ">1000", "", ""), ("12", "560", "", ""), ("13", "28", "23", ">4"),
        ("14", "530", "", ""), ("15", "37", "2900", "2.9"), ("16", ">1000", "", ""), ("17", "61", "23000", "1.3"),
        ("18", "11", "2700", "2.1"), ("19", "4.0", "16000", "1.7"), ("20", "67", "", "2.0"),
        ("21", "480", "", ""), ("22", "70", "", ""), ("23", "92", "", ""), ("24", "35", "", ""),
        ("25", "120", "", ""), ("26", "14", "", ""), ("27", "11", "30000", "2.0"), ("28", "2.5", "29000", "1.3"),
        ("29", "9.3", "21000", "2.1"), ("30", "1.1", "23000", "2.1"), ("31", "0.52", "41000", "1.8"),
    ]:
        add_row(rows, "kobayashi_2009", "Tables 1-3", compound, "binding IC50", "ORL1", orl1, "nM")
        if herg:
            add_row(rows, "kobayashi_2009", "Tables 2-3", compound, "binding IC50", "hERG", herg, "nM")
        if logd:
            add_row(rows, "kobayashi_2009", "Tables 2-3", compound, "LogD7.4", "compound", logd, "logD")

    # === Paper 6: li_2009 — naltrexamine derivatives ===
    for compound, mor, dor, kor, dmu, kmu in [
        ("NTX", "0.26 +/- 0.02", "117.06 +/- 8.94", "5.15 +/- 0.26", "450", "20"),
        ("beta-FNA", "0.41 +/- 0.04", "27.78 +/- 4.60", "0.94 +/- 0.05", "68", "2"),
        ("CTAP", "2.02 +/- 0.71", "1441.0 +/- 106.1", "1012.7 +/- 174.8", "713", "501"),
        ("1", "2.65 +/- 0.42", "64.46 +/- 15.97", "222.58 +/- 11.97", "24", "84"),
        ("2", "5.85 +/- 1.41", "215.18 +/- 21.02", "277.96 +/- 67.77", "37", "47"),
        ("3", "0.15 +/- 0.07", "40.78 +/- 8.39", "77.23 +/- 22.43", "265", "501"),
        ("4", "0.14 +/- 0.04", "191.98 +/- 15.58", "5.42 +/- 1.18", "1413", "40"),
        ("5", "0.48 +/- 0.12", "186.64 +/- 32.07", "19.56 +/- 9.06", "389", "41"),
        ("6 (NAP)", "0.37 +/- 0.07", "277.51 +/- 7.97", "60.72 +/- 5.58", "747", "163"),
        ("7", "1.41 +/- 0.62", "385.84 +/- 83.99", "41.69 +/- 6.06", "274", "30"),
        ("8", "0.92 +/- 0.30", "478.82 +/- 19.94", "7.79 +/- 1.53", "522", "8"),
        ("9 (NAQ)", "0.55 +/- 0.15", "132.50 +/- 27.01", "26.45 +/- 5.22", "241", "48"),
        ("10", "0.10 +/- 0.06", "15.42 +/- 9.74", "1.58 +/- 0.68", "156", "16"),
        ("11", "0.21 +/- 0.11", "148.20 +/- 64.80", "9.84 +/- 0.96", "693", "46"),
        ("12", "0.11 +/- 0.03", "3.86 +/- 1.21", "5.04 +/- 1.30", "36", "47"),
        ("13", "0.12 +/- 0.03", "32.19 +/- 1.01", "1.81 +/- 0.11", "277", "16"),
        ("14", "0.07 +/- 0.02", "11.61 +/- 2.99", "0.57 +/- 0.20", "157", "8"),
        ("15", "8.36 +/- 1.71", "518.32 +/- 14.06", "608.76 +/- 15.77", "62", "73"),
        ("16", "55.6 +/- 3.6", "29.26 +/- 4.74", "65.26 +/- 17.26", "0.5", "1"),
    ]:
        add_binding_set(rows, "li_2009", "Table 2", compound, {"MOR": mor, "DOR": dor, "KOR": kor})
        add_row(rows, "li_2009", "Table 2", compound, "selectivity ratio", "DOR/MOR", dmu, "ratio")
        add_row(rows, "li_2009", "Table 2", compound, "selectivity ratio", "KOR/MOR", kmu, "ratio")
    for compound, ec50, emax, damgo in [
        ("DAMGO", "45.06 +/- 6.63", "366.5 +/- 23.0", "100.0 +/- 6.2"),
        ("1", "23.90 +/- 4.66", "133.5 +/- 9.8", "37.79 +/- 2.68"),
        ("2", "26.28 +/- 8.05", "150.6 +/- 15.8", "41.09 +/- 4.32"),
        ("3", "1.01 +/- 0.40", "164.3 +/- 16.5", "44.82 +/- 4.50"),
        ("4", "0.33 +/- 0.14", "106.7 +/- 18.3", "29.11 +/- 5.00"),
        ("5", "1.26 +/- 0.67", "136.8 +/- 17.8", "37.32 +/- 4.87"),
        ("6 (NAP)", "1.14 +/- 0.38", "83.3 +/- 3.1", "22.72 +/- 0.84"),
        ("9 (NAQ)", "4.36 +/- 0.72", "58.00 +/- 9.30", "15.83 +/- 2.53"),
        ("10", "0.27 +/- 0.06", "120.9 +/- 9.0", "32.99 +/- 2.46"),
        ("11", "0.09 +/- 0.04", "239.6 +/- 22.5", "65.38 +/- 6.13"),
        ("12", "0.69 +/- 0.19", "149.8 +/- 26.1", "40.87 +/- 7.20"),
        ("13", "2.29 +/- 0.72", "164.3 +/- 14.5", "44.83 +/- 3.96"),
        ("14", "0.29 +/- 0.02", "195.8 +/- 32.0", "53.41 +/- 8.74"),
    ]:
        add_row(rows, "li_2009", "Table 3", compound, "GTPgammaS EC50", "MOR", ec50, "nM")
        add_row(rows, "li_2009", "Table 3", compound, "GTPgammaS Emax", "MOR", emax, "% stimulation")
        add_row(rows, "li_2009", "Table 3", compound, "GTPgammaS max of DAMGO", "MOR", damgo, "%")

    # === Paper 7: guerrini_2009 — NPSR peptide antagonists ===
    add_p_row(rows, "guerrini_2009", "Text/Table 1", "NPS", "calcium mobilization EC50", "NPSR", "8.32", p_unit="pEC50")
    add_p_row(rows, "guerrini_2009", "Text/Table 1", "[D-Val5]NPS", "antagonist potency", "NPSR", "6.54", p_unit="pKB")
    add_p_row(rows, "guerrini_2009", "Text/Table 1", "[tBu-D-Gly5]NPS", "antagonist potency", "NPSR", "7.06", p_unit="pKB")
    add_p_row(rows, "guerrini_2009", "Text", "[tBu-D-Gly5]NPS", "Schild antagonist potency", "NPSR", "6.78", p_unit="pKB")
    for receptor, agonist, p1, e1, p2, e2 in [
        ("NK-1", "substance P", "10.24", "122 +/- 15", "10.31", "113 +/- 11"),
        ("B2", "bradykinin", "10.31", "125 +/- 2", "10.47", "115 +/- 11"),
        ("UT", "urotensin-II", "8.39", "224 +/- 21", "8.46", "234 +/- 19"),
        ("MOP", "dermorphin", "7.98", "186 +/- 11", "7.96", "186 +/- 15"),
        ("DOP", "DPDPE", "8.53", "169 +/- 26", "8.71", "177 +/- 11"),
        ("KOP", "dynorphin A", "8.20", "143 +/- 12", "8.63", "139 +/- 13"),
        ("NOP", "N/OFQ", "9.41", "231 +/- 12", "9.55", "207 +/- 30"),
        ("PAR2", "SLIGKV-NH2", "4.55", "449 +/- 25", "4.50", "445 +/- 30"),
    ]:
        add_p_row(rows, "guerrini_2009", "Table 2", agonist, "control agonist pEC50", receptor, p1, p_unit="pEC50")
        add_row(rows, "guerrini_2009", "Table 2", agonist, "control agonist Emax", receptor, e1, "%")
        add_p_row(rows, "guerrini_2009", "Table 2", agonist, "agonist pEC50 with 10 uM [tBu-D-Gly5]NPS", receptor, p2, p_unit="pEC50")
        add_row(rows, "guerrini_2009", "Table 2", agonist, "agonist Emax with 10 uM [tBu-D-Gly5]NPS", receptor, e2, "%")

    # === Paper 8: pettersson_2009 — dibenzothiazepines CB1 ===
    for compound, hyp3, hyp1, food in [
        ("1", "nd", "70", "55"), ("2", "82", "51", "nd"), ("12e", "82", "71", "69"),
        ("12h", "94", "70", "59"), ("12i", "58", "nd", "nd"), ("12j", "73", "nd", "54"),
    ]:
        add_row(rows, "pettersson_2009", "Table 3", compound, "hypothermia inhibition", "CB1 in vivo", hyp3, "%", condition="3 mg/kg ip")
        add_row(rows, "pettersson_2009", "Table 3", compound, "hypothermia inhibition", "CB1 in vivo", hyp1, "%", condition="1 mg/kg ip")
        add_row(rows, "pettersson_2009", "Table 3", compound, "food intake inhibition", "CB1 in vivo", food, "%", condition="10 mg/kg po")

    return rows


def validate_sources():
    missing = []
    for source in SOURCES.values():
        if not (PDF_DIR / source["pdf"]).exists():
            missing.append(source["pdf"])
    if missing:
        raise FileNotFoundError("Missing source PDFs: " + ", ".join(missing))


def main():
    validate_sources()
    rows = build_rows()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fields = [
        "source_id", "source_pdf", "source_title", "doi", "table",
        "compound_label", "compound_name", "compound_class",
        "assay_type", "target", "value_raw", "unit_raw",
        "value_std", "unit_std", "qualifier",
        "organism", "cell_line", "radioligand",
        "condition", "conversion_rule", "note",
    ]
    with OUT.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} rows to {OUT}")

    # Stats
    from collections import Counter
    sources = Counter(r["source_id"] for r in rows)
    targets = Counter(r["target"] for r in rows)
    assays = Counter(r["assay_type"] for r in rows)
    classes = Counter(r["compound_class"] for r in rows if r["compound_class"])

    print(f"\nBy source:")
    for s, c in sources.most_common():
        print(f"  {s}: {c}")
    print(f"\nBy target:")
    for t, c in targets.most_common():
        print(f"  {t}: {c}")
    print(f"\nBy compound class:")
    for cl, c in classes.most_common():
        print(f"  {cl}: {c}")


if __name__ == "__main__":
    main()
