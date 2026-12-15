# Credit Risk Portfolio Project Rules

## Goal
Extend the Credit Risk Model & Dashboard to demonstrate explainable Business Analyst skills in SQL, Excel, dashboards, and business communication. Keep every query, formula, chart, and recommendation explainable in an interview.

## Workflow
- Complete only one numbered stage at a time. Do not begin the next stage until the user says “next”.
- Before each stage, explain the idea plainly and give a short plan.
- After each stage, explain every added or changed file, give exact run commands and expected output, commit with a clear message, and ask exactly one question to check understanding.
- Be a pair-programming mentor: explain non-obvious queries, formulas, metrics, and chart choices in accessible language.
- Do not change existing model code, results, or methodology unless a real bug is found. Explain the evidence and tell the user before making such a change.
- Do not add or run tests unless the active stage asks for them.

## Accuracy and privacy
- Every reported number must come from code actually run. Do not invent or round results to look better.
- State weak results and limitations honestly. Do not claim real-world accuracy or causation.
- Preserve UCI dataset attribution and license information in public documentation.
- Do not add personal data or commit credentials.

## Stages
1. SQL analysis layer: reproducibly load cleaned data into SQLite; add 6–8 commented business-question queries including grouped default rates, customer feature CTE, monthly window analysis, and K-means segment default rates; script query execution and CSV export; test query outputs against pandas.
2. Excel workbook: generate a cleaned data sheet, formula-driven live summaries, and at least three charts; verify workbook results against pandas. Never call formula summaries PivotTables. If native PivotTables cannot be authored, document how the user can create one in Excel.
3. Business findings: write a one-page plain-language memo with evidence-based recommendations and limitations; align all figures to executed code.
4. Dashboard-ready export: create documented BI-ready CSV outputs.
5. Finish: complete README setup/results/limitations and screenshot placeholders; prepare three accurate resume bullets, ten interview questions with adaptable model answers, and five SQL plus five Excel practice questions.
