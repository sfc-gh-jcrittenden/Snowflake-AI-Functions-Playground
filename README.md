# Snowflake Cortex AI Functions Playground
Codebase for the Snowflake Cortex AI Functions Playground Streamlit app

---

## 🎯 Overview

This demo application provides interactive examples of 14 Cortex AI Functions plus 4 helper functions with:
- **75+ interactive examples** (3+ per function)
- **Fictitious Tasty Bytes data** (100 rows across 7 tables)
- **Live SQL execution** with result display
- **Copy-paste ready queries** for learning
- **AI function experiments**: evaluate AI functions against labeled data and let Snowflake optimize prompts and models
- **Setup & status page** that checks every object each page needs and shows the setup step that fixes anything missing
- **Complete database setup** (one script: objects, sample files, pre-run experiments, and the app)

See [CHANGELOG.md](CHANGELOG.md) for what changed in each version.

### Functions Showcased

| Category | Functions |
|----------|-----------|
| **Generative AI** | AI_COMPLETE (incl. structured outputs, images, audio, Snowflake Decision), AI_SUMMARIZE, AI_SUMMARIZE_AGG, AI_AGG |
| **Text Analysis** | AI_TRANSLATE, AI_SENTIMENT, AI_EXTRACT, AI_CLASSIFY, AI_FILTER, AI_REDACT |
| **Similarity** | AI_SIMILARITY, AI_EMBED |
| **Media** | AI_TRANSCRIBE, AI_PARSE_DOCUMENT |
| **Helper Functions** | TO_FILE, AI_COUNT_TOKENS, PROMPT, TRY_COMPLETE |
| **Experiments** | AI_FUNCTION_EVALUATION, AI_FUNCTION_OPTIMIZATION |

---

## 📦 Database Objects Created by Setup Script

### Compute Resources
| Object Type | Name | Configuration |
|-------------|------|---------------|
| Warehouse | `AI_FUNCTIONS_PLAYGROUND_WH` | XSMALL Gen2, auto-suspend 300s |
| Warehouse | `CORTEX_SEARCH_WH` | XSMALL, auto-suspend 60s |

### Data Organization
| Object Type | Name | Description |
|-------------|------|-------------|
| Database | `AI_FUNCTIONS_PLAYGROUND` | Main database for all demo objects |
| Schema | `DEMO` | Schema containing all tables, stages, and views |

### Storage Stages
| Stage Name | Purpose | Encryption |
|------------|---------|------------|
| `AUDIO_STAGE` | Audio files for AI_TRANSCRIBE demos | Snowflake SSE |
| `DOCUMENT_STAGE` | PDF files for AI_PARSE_DOCUMENT demos | Snowflake SSE |
| `IMAGE_STAGE` | Image files for AI_CLASSIFY/FILTER demos | Snowflake SSE |
| `SUPPLIER_DOCUMENTS_STAGE` | Supplier invoice PDFs for AI_EXTRACT demos | Snowflake SSE |

### Data Tables
| Table Name | Rows | Purpose |
|------------|------|---------|
| `FOOD_TRUCKS` | 10 | Food truck business information |
| `MENU_ITEMS` | 10 | Menu items with multilingual descriptions |
| `CUSTOMER_REVIEWS` | 40 | Customer reviews in English, Spanish, French |
| `SUPPORT_TICKETS` | 20 | Support tickets (NO PII) for general demos |
| `SUPPORT_TICKETS_PII` | 20 | Support tickets with embedded PII for AI_REDACT |
| `SUPPLIER_INVOICE_DETAILS` | 0 | Populated via app from AI_EXTRACT invoice processing |
| `PARSE_DOC_RAW_TEXT` | 0 | Populated via app for document parsing |
| `PARSE_DOC_CHUNKED_TEXT` | 0 | Populated via app for Cortex Search |

### Analytics Views
| View Name | Description |
|-----------|-------------|
| `REVIEW_ANALYTICS` | Aggregated review statistics by food truck |
| `POPULAR_ITEMS` | Menu item popularity rankings |

### Evaluate & Optimize Objects
| Object Type | Name | Description |
|-------------|------|-------------|
| AI Function | `TRIAGE_TICKET_URGENCY` | Seed support-ticket triage function the optimizer rewrites |
| Dataset | `TICKET_URGENCY_DS` (version `v1`) | Labeled snapshot of `SUPPORT_TICKETS` used as ground truth |
| File Format | `EVAL_DETAIL_JSON_FMT` | Reads per-row evaluation results |
| Experiments | `TRIAGE_URGENCY_EVAL_SEED`, `..._BUILTIN_CLASSIFY`, `..._BUILTIN_CLASSIFY_GUIDED`, `TRIAGE_URGENCY_OPT_INITIAL` | Pre-run evaluations (~2 min) and an ultra-light optimization (~10-15 min) |

### App
| Object Type | Name | Description |
|-------------|------|-------------|
| Git Repository | `AI_FUNCTIONS_PLAYGROUND_REPO` | This repository, source of the sample files and app |
| Streamlit | `AI_FUNCTIONS_PLAYGROUND_APP` | Container runtime (`SYSTEM_COMPUTE_POOL_CPU`), packages from `SNOWFLAKE.SNOWPARK.PYPI_SHARED_REPOSITORY` |

**Total Objects:** 2 warehouses, 1 database, 1 schema, 4 stages, 8 tables, 2 views, 1 AI function, 1 dataset, 1 file format, 4 experiments, 1 Git repository, 1 Streamlit app

The app creates a few more objects from its buttons during a demo: `DOCUMENT_SEARCH_SERVICE` (AI_PARSE_DOCUMENT), `MENU_EMBEDDINGS` (AI_EMBED), optimized AI functions deployed from optimization runs, and any experiments you launch.

---

## 🤖 Cortex AI Functions Demonstrated

| # | Function | Category | Use Cases |
|---|----------|----------|-----------|
| 1 | **AI_COMPLETE** | Generative AI | Content generation, Q&A, data enrichment |
| 2 | **AI_TRANSLATE** | Text Analysis | Language translation (24 languages) |
| 3 | **AI_SENTIMENT** | Text Analysis | Sentiment scoring and categorization |
| 4 | **AI_EXTRACT** | Text Analysis | Entity extraction, structured data parsing |
| 5 | **AI_CLASSIFY** | Text Analysis | Text/image categorization |
| 6 | **AI_FILTER** | Text Analysis | Boolean filtering with natural language |
| 7 | **AI_SIMILARITY** | Similarity | Semantic similarity comparison |
| 8 | **AI_EMBED** | Similarity | Vector embeddings for text and images |
| 9 | **AI_REDACT** | Text Analysis | PII redaction and data anonymization |
| 10 | **AI_TRANSCRIBE** | Media | Audio/video transcription |
| 11 | **AI_PARSE_DOCUMENT** | Media | OCR, layout-aware, and AGENTIC (charts and images) document parsing |
| 12 | **AI_SUMMARIZE** | Generative AI | Summaries of text, images, and whole documents |
| 13 | **AI_SUMMARIZE_AGG** | Generative AI | Multi-row text summarization |
| 14 | **AI_AGG** | Generative AI | Custom aggregation with prompts |

**At least 3 examples per function = 75+ interactive demos**, plus the **Evaluate & Optimize** page for AI function experiments (`AI_FUNCTION_EVALUATION` / `AI_FUNCTION_OPTIMIZATION`).

---

## 📋 Prerequisites

- **Snowflake Account** with Cortex AI enabled
- **Cross-region inference** (`CORTEX_ENABLED_CROSS_REGION = 'ANY_REGION'`): the setup script turns it on, because many current models (Claude 5.5, Gemini 4, GPT-5.4) are served only cross-region
- **Streamlit container runtime**: the app runs on `SYSTEM_COMPUTE_POOL_CPU` and installs packages from Snowflake's PyPI mirror; the setup script grants SYSADMIN `USAGE` on the compute pool and the `SNOWFLAKE.PYPI_REPOSITORY_USER` database role
- **Role Privileges**:
  - ACCOUNTADMIN (for the account parameter, compute pool and PyPI grants, and the Git API Integration)
  - SYSADMIN (for database/schema/table creation)
  - CREATE DATABASE, CREATE SCHEMA
  - CREATE TABLE, CREATE STAGE, CREATE VIEW  
  - CREATE STREAMLIT
  - SNOWFLAKE.CORTEX_USER database role
- **Warehouse**: XSMALL

---

## 🚀 Installation Options

Choose your preferred installation method:

| Method | Time | Complexity | Best For |
|--------|------|------------|----------|
| **Option A: Automated (Recommended)** | ~5 min | Easy | Quick setup, one-click deployment |
| **Option B: Manual** | ~15 min | Moderate | Learning, customization, restricted environments |

---

## ⚡ Option A: Automated Installation (Recommended)

The `setup_database.sql` script handles **everything automatically** using Snowflake's Git API Integration:

✅ Turns on cross-region inference  
✅ Creates database, schema, and warehouses  
✅ Sets up Git API Integration to this repository  
✅ Loads all sample files (audio, images, documents) directly from Git  
✅ Creates all demo tables with sample data  
✅ Creates the Evaluate & Optimize objects and pre-runs the experiments  
✅ Deploys the Streamlit app directly from Git on the container runtime  

### Steps

1. **Open a Snowflake Worksheet** in Snowsight

2. **Copy and execute the entire `setup_database.sql` script**
   - The script uses ACCOUNTADMIN for the account parameter, grants, and Git API Integration
   - Then switches to SYSADMIN for all other operations

3. **Wait for completion** (~3-5 minutes)
   - The script creates the Git integration
   - Fetches files from the repository
   - Copies sample files to internal stages
   - Launches the evaluations and the optimization (they keep running in the background)
   - Deploys the Streamlit app

4. **Launch the app**
   - Navigate to **Projects** → **Streamlit** in Snowsight
   - Click on `AI_FUNCTIONS_PLAYGROUND_APP` (the first start takes a minute or two while the container installs packages)
   - Or run: `SHOW STREAMLITS IN SCHEMA AI_FUNCTIONS_PLAYGROUND.DEMO;`

5. **Open the 🧰 Setup & status page** to confirm every page is ready. When the optimization finishes (~10-15 minutes), use **🧪 Evaluate & Optimize → 3 · Optimize** to inspect the candidates and deploy a winner.

**That's it!** 🎉 The app is ready to use.

### Verify Installation

```sql
-- Check file counts in stages
SELECT 'AUDIO_STAGE' as stage, COUNT(*) as files FROM DIRECTORY(@AI_FUNCTIONS_PLAYGROUND.DEMO.AUDIO_STAGE)
UNION ALL SELECT 'DOCUMENT_STAGE', COUNT(*) FROM DIRECTORY(@AI_FUNCTIONS_PLAYGROUND.DEMO.DOCUMENT_STAGE)
UNION ALL SELECT 'IMAGE_STAGE', COUNT(*) FROM DIRECTORY(@AI_FUNCTIONS_PLAYGROUND.DEMO.IMAGE_STAGE)
UNION ALL SELECT 'SUPPLIER_DOCUMENTS_STAGE', COUNT(*) FROM DIRECTORY(@AI_FUNCTIONS_PLAYGROUND.DEMO.SUPPLIER_DOCUMENTS_STAGE);

-- Check tables
SELECT 'CUSTOMER_REVIEWS' as table_name, COUNT(*) as rows FROM AI_FUNCTIONS_PLAYGROUND.DEMO.CUSTOMER_REVIEWS
UNION ALL SELECT 'FOOD_TRUCKS', COUNT(*) FROM AI_FUNCTIONS_PLAYGROUND.DEMO.FOOD_TRUCKS
UNION ALL SELECT 'MENU_ITEMS', COUNT(*) FROM AI_FUNCTIONS_PLAYGROUND.DEMO.MENU_ITEMS;
```

---

## 📖 Option B: Manual Installation

For detailed step-by-step manual installation instructions, follow the blog post:

**📝 [Snowflake Cortex AISQL Playground - Medium Blog Post](https://medium.com/snowflake/snowflake-cortex-aisql-playground-a8065f472a58)**

The manual installation involves:
1. Running the SQL setup script (without Git integration)
2. Manually uploading sample files to stages via Snowsight UI
3. Creating a container-runtime Streamlit app and adding `app.py`, `pyproject.toml`, and `.streamlit/config.toml`

### Manual Quick Reference

#### Step 1: Create Database Objects

Execute the table creation and data insertion portions of `setup_database.sql` (skip the Git integration sections), plus steps 6-7 for the Evaluate & Optimize page.

#### Step 2: Upload Sample Files Manually

| Folder in `sample_files/` | Files | Target Stage | Used By |
|---------------------------|-------|--------------|---------|
| `audio/` | 10 .wav files | `AUDIO_STAGE` | AI_TRANSCRIBE examples |
| `documents/` | 2 .pdf files | `DOCUMENT_STAGE` | AI_PARSE_DOCUMENT examples |
| `images/` | 10 .jpg files | `IMAGE_STAGE` | AI_CLASSIFY, AI_FILTER, AI_SIMILARITY examples |
| `supplier_invoice_documents/` | 10 .pdf files | `SUPPLIER_DOCUMENTS_STAGE` | AI_EXTRACT examples |

Upload via Snowsight: **Data** → **Databases** → **AI_FUNCTIONS_PLAYGROUND** → **DEMO** → **Stages** → Select stage → **+ Files**

#### Step 3: Deploy Streamlit App Manually

1. Navigate to **Projects** → **Streamlit** in Snowsight
2. Click **+ Streamlit App**
3. Settings:
   - Name: `AI_FUNCTIONS_PLAYGROUND_APP`
   - Location: `AI_FUNCTIONS_PLAYGROUND.DEMO`
   - Run on: **container**, compute pool `SYSTEM_COMPUTE_POOL_CPU`
   - Query warehouse: `AI_FUNCTIONS_PLAYGROUND_WH`
4. Replace the default code with the entire `app.py` content, and add `pyproject.toml`, `.streamlit/config.toml`, and `setup_database.sql` (read by the Setup & status page)
5. Attach the artifact repository: `ALTER STREAMLIT AI_FUNCTIONS_PLAYGROUND.DEMO.AI_FUNCTIONS_PLAYGROUND_APP SET ARTIFACT_REPOSITORIES = (SNOWFLAKE.SNOWPARK.PYPI_SHARED_REPOSITORY);`
6. Click **Run**

---

## 🔐 Grant Access to Other Users

After installation (either method), grant access to other roles:

```sql
-- Replace YOUR_ROLE with actual role name
GRANT USAGE ON DATABASE AI_FUNCTIONS_PLAYGROUND TO ROLE YOUR_ROLE;
GRANT USAGE ON SCHEMA AI_FUNCTIONS_PLAYGROUND.DEMO TO ROLE YOUR_ROLE;
GRANT SELECT ON ALL TABLES IN SCHEMA AI_FUNCTIONS_PLAYGROUND.DEMO TO ROLE YOUR_ROLE;
GRANT DATABASE ROLE SNOWFLAKE.CORTEX_USER TO ROLE YOUR_ROLE;
GRANT USAGE ON STREAMLIT AI_FUNCTIONS_PLAYGROUND.DEMO.AI_FUNCTIONS_PLAYGROUND_APP TO ROLE YOUR_ROLE;
```

---

## 🎨 Features

### Modern UI
- **Snowflake Branding**: Official colors (#29B5E8) and logo
- **Wide Layout**: 1600px max width for less scrolling
- **Gradient Buttons**: Smooth hover effects
- **Responsive Cards**: Hover animations and shadows

### Data Quality
- **Fictitious Examples**: 100 rows of Tasty Bytes themed data
- **10 Food Trucks**: Guac n Roll, Kitakata Ramen, Freezing Point, etc.
- **Multilingual Content**: Menu descriptions in 5 languages
- **Diverse Reviews**: 40 reviews with ratings from 1-5 stars
- **Support Tickets**: 20 clean tickets + 20 PII-embedded tickets
- **Realistic Scenarios**: Payment issues, complaints, compliments, inquiries

### Educational
- **SQL Displayed**: Every query shown for learning
- **Cost Transparency**: Pricing on each function page
- **Best Practices**: Proper function usage demonstrated
- **Error Handling**: SQL escaping for apostrophes
- **Pricing Calculator**: Interactive cost estimation tool

---

## 🐛 Troubleshooting

### "Function AI_XXX does not exist"
**Solution:** Grant CORTEX_USER role:
```sql
GRANT DATABASE ROLE SNOWFLAKE.CORTEX_USER TO ROLE YOUR_ROLE;
```

### "Insufficient privileges"
**Solution:** Grant all required permissions (see Grant Access section above)

### "Stage does not exist"
**Solution:** Open the **🧰 Setup & status** page to see which step is missing, or re-run `setup_database.sql`

### A model returns NULL or "model unavailable"
**Solution:** Make sure cross-region inference is on (`SHOW PARAMETERS LIKE 'CORTEX_ENABLED_CROSS_REGION' IN ACCOUNT`). Model availability changes over time; the app's lists were verified in December 2026.

### Git API Integration Fails
**Solution:** Ensure you have ACCOUNTADMIN privileges for creating API integrations:
```sql
USE ROLE ACCOUNTADMIN;
-- Then re-run the API integration creation
```

### Streamlit Won't Load
**Check:**
- Warehouse is running
- App has AI_FUNCTIONS_PLAYGROUND database access
- The app owner has `USAGE` on `SYSTEM_COMPUTE_POOL_CPU` and the `SNOWFLAKE.PYPI_REPOSITORY_USER` database role
- `SHOW STREAMLITS` lists `SNOWFLAKE.SNOWPARK.PYPI_SHARED_REPOSITORY` under artifact repositories (needed to install `pypdfium2`)

### An experiment shows no results
**Check:** `DESCRIBE EXPERIMENT <name>`; the summary's `error_message` explains failed runs (for example, an optimizer model that isn't on the allowlist). The Evaluate & Optimize page shows the same message.

---

## 📖 Additional Resources

- **Cortex AI Functions Docs**: https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-ai-functions
- **Streamlit Docs**: https://docs.snowflake.com/en/developer-guide/streamlit/about-streamlit
- **Tasty Bytes**: https://www.snowflake.com/en/developers/guides/tasty-bytes-introduction/
- **Pricing**: https://www.snowflake.com/legal-files/CreditConsumptionTable.pdf
- **Blog Post**: https://medium.com/snowflake/snowflake-cortex-aisql-playground-a8065f472a58

---

## 🔐 Security & Governance

- ✅ **Data Never Leaves Snowflake**: All AI processing in your account
- ✅ **RBAC Compliant**: Respects Snowflake role-based access control
- ✅ **Audit Trail**: Query history tracked in Snowflake
- ✅ **No External APIs**: Fully managed Snowflake service

---

## 📝 Files in This Project

| File | Purpose | Details |
|------|---------|---------|
| `app.py` | Main Streamlit application | 6,800+ lines, 14 AI functions + 4 helper functions, Pricing Calculator, Evaluate & Optimize, Setup & status |
| `setup_database.sql` | Database setup script | Creates all objects, Git integration, pre-run experiments, auto-deploys app |
| `pyproject.toml` | Python dependencies | Container runtime packages (`pypdfium2`), installed from Snowflake's PyPI mirror |
| `.streamlit/config.toml` | Streamlit config | Pins the light theme |
| `sample_files/` | Unstructured data files | 10 audio, 10 images, 12 PDFs for stages |
| `CHANGELOG.md` | Change log | What changed in each version |
| `README.md` | Complete documentation | Setup, troubleshooting, customization |


---

## 🚀 Customization

### Change Branding
Edit `app.py` lines 43-47:
```python
SNOWFLAKE_BLUE = "#29B5E8"  # Change to your brand color
```

### Add Your Data
1. Modify `setup_database.sql` with your schema
2. Update table references in `app.py`
3. Adjust SQL queries for your use cases

### Add More Examples
In `app.py`, find the function page (e.g., `page_ai_translate()`) and add:
```python
show_example_card("New Example Title", "Description", 4)
# Add your SQL query and result display
```

---

## ✅ Success Criteria

Your deployment is successful when:

- ✅ Database has all objects created (2 warehouses, 4 stages, 8 tables, 2 views, plus the Evaluate & Optimize objects)
- ✅ Tables contain 100 rows of sample data (80 in core tables + 20 PII tickets)
- ✅ Streamlit app loads without errors and **🧰 Setup & status** shows every page ready
- ✅ All 19 pages accessible via sidebar
- ✅ SQL queries execute and return results
- ✅ Sample files present in all 4 internal stages
- ✅ `SHOW EXPERIMENTS IN SCHEMA AI_FUNCTIONS_PLAYGROUND.DEMO` lists the 4 pre-run experiments

---

## 🆘 Support

**For Snowflake Cortex AI Functions questions:**
- Check [official documentation](https://docs.snowflake.com/en/user-guide/snowflake-cortex/aisql)
- Contact your Snowflake account team or Snowflake Support

**For this demo application:**
- Review code comments in `app.py`
- Check troubleshooting section above
- Follow the [blog post](https://medium.com/snowflake/snowflake-cortex-aisql-playground-a8065f472a58) for detailed walkthrough

---

## 📄 License

This demo application is provided as-is for educational and demonstration purposes.

---

**Built with ❄️ Snowflake + Cursor | Powered by Cortex AI**

**Version 3.0** | Last Updated: December 2026
