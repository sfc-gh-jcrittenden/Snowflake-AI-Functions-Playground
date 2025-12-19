# Snowflake Cortex AI Functions Playground
Codebase for the Snowflake Cortex AI Functions Playground Streamlit app

---

## 🎯 Overview

This demo application provides interactive examples of 12 core Cortex AI Functions with:
- **36+ interactive examples** (3+ per function)
- **Fictitious Tasty Bytes data** (100 rows across 7 tables)
- **Live SQL execution** with result display
- **Copy-paste ready queries** for learning
- **Complete database setup** (16 objects + sample files in 15 minutes)

### Functions Showcased

| Category | Functions |
|----------|-----------|
| **Generative AI** | AI_COMPLETE, AI_SUMMARIZE_AGG, AI_AGG |
| **Text Analysis** | AI_TRANSLATE, AI_SENTIMENT, AI_EXTRACT, AI_CLASSIFY, AI_FILTER, AI_REDACT |
| **Similarity** | AI_SIMILARITY, AI_EMBED |
| **Media** | AI_TRANSCRIBE, AI_PARSE_DOCUMENT |
| **Helper Functions** | TO_FILE, AI_COUNT_TOKENS, PROMPT, TRY_COMPLETE |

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

**Total Objects:** 2 warehouses, 1 database, 1 schema, 4 stages, 8 tables, 2 views = **18 database objects**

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
| 11 | **AI_PARSE_DOCUMENT** | Media | OCR and layout-aware document parsing |
| 12 | **AI_SUMMARIZE_AGG** | Generative AI | Multi-row text summarization |
| 13 | **AI_AGG** | Generative AI | Custom aggregation with prompts |

**At least 3 examples per function = 36+ interactive demos**

---

## 📋 Prerequisites

- **Snowflake Account** with Cortex AI enabled
- **Role Privileges**:
  - ACCOUNTADMIN (for Git API Integration setup)
  - SYSADMIN (for database/schema/table creation)
  - CREATE DATABASE, CREATE SCHEMA
  - CREATE TABLE, CREATE STAGE, CREATE VIEW  
  - CREATE STREAMLIT
  - SNOWFLAKE.CORTEX_USER database role
- **Warehouse**: XSMALL Gen2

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

✅ Creates database, schema, and warehouses  
✅ Sets up Git API Integration to this repository  
✅ Loads all sample files (audio, images, documents) directly from Git  
✅ Creates all demo tables with sample data  
✅ Deploys the Streamlit app directly from Git  

### Steps

1. **Open a Snowflake Worksheet** in Snowsight

2. **Copy and execute the entire `setup_database.sql` script**
   - The script will use ACCOUNTADMIN for the Git API Integration setup
   - Then switches to SYSADMIN for all other operations

3. **Wait for completion** (~3-5 minutes)
   - The script creates the Git integration
   - Fetches files from the repository
   - Copies sample files to internal stages
   - Deploys the Streamlit app

4. **Launch the app**
   - Navigate to **Projects** → **Streamlit** in Snowsight
   - Click on `AI_FUNCTIONS_PLAYGROUND_APP`
   - Or run: `SHOW STREAMLITS IN SCHEMA AI_FUNCTIONS_PLAYGROUND.DEMO;`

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
3. Creating the Streamlit app and copy/pasting the `app.py` code
4. Adding the `pypdfium2` package via the Packages menu

### Manual Quick Reference

#### Step 1: Create Database Objects

Execute the table creation and data insertion portions of `setup_database.sql` (skip the Git integration sections).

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
   - Warehouse: `AI_FUNCTIONS_PLAYGROUND_WH`
4. Delete default code and paste entire `app.py` content
5. Add `pypdfium2` package via the **Packages** menu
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
**Solution:** Re-run `setup_database.sql`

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
- No syntax errors in app.py
- `pypdfium2` package is installed (via environment.yml or Packages menu)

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
| `app.py` | Main Streamlit application | 4,800+ lines, 13 AI functions + 4 helper functions, 40+ examples |
| `setup_database.sql` | Database setup script | Creates all objects, Git integration, auto-deploys app |
| `environment.yml` | Python dependencies | Specifies pypdfium2 package for Streamlit |
| `sample_files/` | Unstructured data files | 10 audio, 10 images, 12 PDFs for stages |
| `README.md` | Complete documentation | Setup, troubleshooting, customization |


---

## 🚀 Customization

### Change Branding
Edit `app.py` lines 29-33:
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

- ✅ Database has 18+ objects created (2 warehouses, 4 stages, 8 tables, 2 views)
- ✅ Tables contain 100 rows of sample data (80 in core tables + 20 PII tickets)
- ✅ Streamlit app loads without errors
- ✅ All 13+ function pages accessible via sidebar
- ✅ SQL queries execute and return results
- ✅ Sample files present in all 4 internal stages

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

**Version 2.0** | Last Updated: December 2025
