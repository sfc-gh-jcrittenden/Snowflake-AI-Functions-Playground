# Changelog

All notable changes to the Snowflake Cortex AI Functions Playground.

## [3.0.1] - December 2026

### Fixes
- **🧪 Evaluate & Optimize: Pareto frontier marked again.** Optimization runs no longer carry an `is_frontier` metric; the frontier is now listed only in the `pareto_frontier_runs` field of the `DESCRIBE EXPERIMENT` summary. The run table reads it from there (cached for 60 seconds; Refresh clears it), so the ⭐ shows on frontier runs again.
- **💰 Pricing Calculator: $2.00 default credit price.** AI functions bill in AI Credits, which are $2.00 On Demand (Global) or $2.20 (Regional) in Table 2(b) of the [Credit Consumption Table](https://www.snowflake.com/legal-files/CreditConsumptionTable.pdf), whatever the cloud, region, or edition. The default was $3.00, a Platform Credit price, which overstated estimates by 50%. Enter your contracted rate if it's different.

## [3.0] - December 2026

Brings the playground up to date with the current Cortex AI Functions, models, and Streamlit runtime, and adds AI function experiments. Every model list and example was run against a live account in December 2026.

### Runtime and setup
- **Container runtime.** The app now runs on the Streamlit container runtime (`SYSTEM$ST_CONTAINER_RUNTIME_PY3_11` on `SYSTEM_COMPUTE_POOL_CPU`). `pyproject.toml` replaces `environment.yml`, and packages install from Snowflake's PyPI mirror (`SNOWFLAKE.SNOWPARK.PYPI_SHARED_REPOSITORY`).
- **Light theme pinned.** `.streamlit/config.toml` keeps the white custom CSS readable when the browser or OS is in dark mode.
- **`setup_database.sql` now also:**
  - turns on cross-region inference (`CORTEX_ENABLED_CROSS_REGION = 'ANY_REGION'`), which many current models need
  - grants SYSADMIN `USAGE` on the compute pool and the `SNOWFLAKE.PYPI_REPOSITORY_USER` database role
  - creates the Evaluate & Optimize objects: seed AI function `TRIAGE_TICKET_URGENCY`, labeled dataset `TICKET_URGENCY_DS` (v1), and file format `EVAL_DETAIL_JSON_FMT`
  - pre-runs three evaluations (~2 minutes) and an ultra-light optimization (~10-15 minutes), so results are ready at demo time
  - deploys the app from Git on the container runtime, attaches the artifact repository, and adds a live version
  - numbers its steps (1-9); the Setup & status page reads them to show the fix for anything missing
- **Local runs.** `streamlit run app.py` on a laptop now falls back to a local Snowflake connection.

### Models
- **AI_COMPLETE list** is now: Claude Haiku / Sonnet / Opus 5.5, Claude Sonnet 5, Claude Haiku 4.5, Gemini 4 (Hydrogen, Neon, Carbon, Argon), Gemini 3.8 Flash, GPT-5.4 (standard, mini, nano), Grok 4.7, Kimi K3.1 Pro, GLM 5.3, Mistral Large 3, and Gemma 4 31B.
- **Retired models removed:** claude-3-5-sonnet, claude-4-sonnet, claude-sonnet-4-5, llama3.1 / llama4, mistral-large2, openai-gpt-5, and others.
- **Separate verified lists** for vision (image) prompts, audio prompts, AI_COUNT_TOKENS, TRY_COMPLETE, the optimizer's candidate-model allowlist, judge models, and reflection models.
- **Structured outputs with OpenAI.** The SQL `TYPE` literal option hides OpenAI models, which return NULL for `TYPE` literals; they still work with JSON Schema.

### New pages
- **🧾 AI_SUMMARIZE.** Long-form text, an image, an entire document (100+ page PDFs), and a whole library of files in one query.
- **🧪 Evaluate & Optimize** (AI function experiments, `AI_FUNCTION_EVALUATION` / `AI_FUNCTION_OPTIMIZATION`). Four tabs:
  1. **Build.** The seed AI function and labeled DATASET.
  2. **Evaluate.** Launch evaluations: custom AI functions or built-in expressions, with exact match or an LLM judge.
  3. **Optimize.** Launch optimizations with GEPA or CoCoEvolve, a budget, and a strategy. Inspect candidates on a cost-vs-score Pareto chart, then deploy the winner with `CREATE AI FUNCTION ... FROM EXPERIMENT`.
  4. **Compare.** Compare evaluations side by side, with per-row results.
  - The page opens on step 1, and failed experiments show the reason from `DESCRIBE EXPERIMENT`.
- **🧰 Setup & status.** Checks every table, stage, warehouse, AI function, dataset, and experiment each page needs. Shows which pages are ready and the exact setup step that fixes anything missing.

### Page upgrades
- **💬 AI_COMPLETE.** Structured outputs (schema-guaranteed JSON, JSON Schema or SQL `TYPE` literal). Multimodal food-photo analysis with `PROMPT()` + `TO_FILE()`. A batch photo catalog combining images and structured output. **Snowflake Decision** for typed answers (choice, rubric score, true/false) with probabilities and confidence.
- **🏷️ AI_CLASSIFY.** Classify PDF documents by type. Improve accuracy with `task_description` and few-shot `examples`.
- **🎙️ AI_TRANSCRIBE.** Audio analysis with AI_COMPLETE: Gemini listens to call recordings directly and returns structured sentiment and escalation signals.
- **📄 AI_PARSE_DOCUMENT.**
  - AGENTIC mode describes charts, infographics, and images, highlighting them on the rendered page.
  - Page filters make LAYOUT parsing much faster (about 240 s down to about 30 s on the sample annual report).
- **🧭 AI_EMBED.** Keeps the four examples (text embeddings, menu search, image embeddings, stored embeddings) and adds semantic search over customer reviews and text-to-photo search with `voyage-multimodal-3`.
- **🛡️ AI_REDACT.** Uses the current PII categories (NATIONAL_ID, PAYMENT_CARD_DATA, PASSPORT, DRIVERS_LICENSE, TAX_IDENTIFIER, GENDER, AGE, and others). The old `SSN` and `CREDIT_CARD` categories now return NULL.
- **🧩 Helper Functions.**
  - Current models throughout.
  - The dataset token estimate now passes categories for AI_CLASSIFY. It covers AI_SUMMARIZE and AI_TRANSLATE in place of AI_EXTRACT, which AI_COUNT_TOKENS doesn't support.
  - Batch TRY_COMPLETE calls the model once per row instead of twice.
- **💰 Pricing Calculator.** Rates updated to the Credit Consumption Table effective December 7, 2026, for every model in the app. Snowflake Decision and AI_SUMMARIZE added, and promotional pricing flagged.
- **🏠 Home.** Updated function list, a "What's New" section, and a pointer to Setup & status.

### Fixes
- **VARIANT output.** AI_COMPLETE and AI_REDACT return VARIANT, so their output is cast `::STRING`. Results no longer show quotes or literal `\n`.
- **Model text.** Free-form model answers render as Markdown with headings demoted, so they don't outsize the page title.
- **Media from stages.** Images, audio, and PDFs are read from stages through the session instead of presigned URLs, which the browser can't always reach inside Snowsight.
- **Stage errors.** Real stage errors are shown instead of a generic "no files" message.
- **Header text.** Header text stays white on the gradient banner.
- **Widths.** Deprecated `use_container_width` replaced with `width="stretch"`.

### Known limits
- **GPT-5.6 / GPT-6.** These models appear in `SHOW CORTEX BASE MODELS` but don't return completions yet, so they're not in the lists.
- **AI_COUNT_TOKENS** doesn't support Gemini 4, Grok, Kimi, or GLM models.
- **TRY_COMPLETE** returns NULL for Claude 5.5, Grok, Kimi, GLM, and Gemma models.
- **Optimizer scores.** The optimizer's `val_score` can overfit on the 20-row sample dataset. Re-evaluate a candidate before you trust it; the Evaluate tab does this.
- **Pricing.** Pricing Calculator rates are a snapshot; check the [Credit Consumption Table](https://www.snowflake.com/legal-files/CreditConsumptionTable.pdf) for current rates.

## [2.0] - December 2025

- **Rename.** AISQL renamed to Cortex AI Functions across the app, database (`AI_FUNCTIONS_PLAYGROUND`), and docs.
- **New pages:** AI_EMBED, Helper Functions (TO_FILE, AI_COUNT_TOKENS, PROMPT, TRY_COMPLETE), and the Pricing Calculator.
- **One-click setup.** `setup_database.sql` loads the sample files from Git and deploys the app from the Git repository.
