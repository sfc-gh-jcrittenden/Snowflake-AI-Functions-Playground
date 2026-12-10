# =============================================================================
# Snowflake AI Functions in Action - Comprehensive Demo Application
# =============================================================================
# A Streamlit in Snowflake application showcasing all Cortex AI Functions
# with Tasty Bytes themed examples
# =============================================================================

import streamlit as st
import altair as alt
from snowflake.snowpark.context import get_active_session
import json
import os
import re
from datetime import datetime
import pypdfium2 as pdfium

# Configure page - MUST be first Streamlit command
st.set_page_config(
    page_title="Snowflake Cortex AI Functions Playground",
    page_icon="❄️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize Snowflake session (falls back to a local connection for `streamlit run` on a laptop)
@st.cache_resource
def get_local_session():
    from snowflake.snowpark import Session
    return Session.builder.config(
        "connection_name", os.getenv("SNOWFLAKE_DEFAULT_CONNECTION_NAME") or "default"
    ).create()

try:
    session = get_active_session()
except Exception:
    session = get_local_session()

# =============================================================================
# CONFIGURATION & STYLING
# =============================================================================

# Snowflake Brand Colors
SNOWFLAKE_BLUE = "#29B5E8"
SNOWFLAKE_DARK_BLUE = "#111827" 
SNOWFLAKE_AQUA = "#00D4FF"
SNOWFLAKE_WHITE = "#FFFFFF"
SNOWFLAKE_LIGHT_GRAY = "#E8EEF2"

# Global AI_COMPLETE Models List (grouped by provider, fast default first)
# Current models, each verified to respond on this account. GPT-5.6 / GPT-6
# models are listed by SHOW CORTEX BASE MODELS but not yet usable here, and
# older models (claude-sonnet-4-x, gemini-3.1-pro, openai-gpt-5 / 5-mini) were retired from the app.
AI_COMPLETE_MODELS = [
    "claude-haiku-5-5",
    "claude-sonnet-5-5",
    "claude-opus-5-5",
    "claude-sonnet-5",
    "claude-haiku-4-5",
    "gemini-4-hydrogen",
    "gemini-4-neon",
    "gemini-4-carbon",
    "gemini-4-argon",
    "gemini-3.8-flash",
    "openai-gpt-5.4",
    "openai-gpt-5.4-mini",
    "openai-gpt-5.4-nano",
    "grok-4.7",
    "kimi-k3.1-pro",
    "glm-5.3",
    "mistral-large3",
    "gemma-4-31b"
]

# Models used for multimodal (image) prompts with AI_COMPLETE (each verified with an image;
# gemini-4-argon also works but takes over a minute per image)
AI_COMPLETE_VISION_MODELS = [
    "gemini-4-hydrogen",
    "claude-haiku-5-5",
    "claude-sonnet-5-5",
    "claude-opus-5-5",
    "gemini-4-carbon",
    "gemini-3.8-flash",
    "openai-gpt-5.4-mini",
    "grok-4.7",
    "qwen3-vl-235b-a22b",
    "mistral-large3"
]

# OpenAI models return NULL for SQL TYPE-literal response formats (JSON Schema works)
TYPE_LITERAL_UNSUPPORTED_PREFIXES = ("openai-",)

# Models that accept audio files in AI_COMPLETE (each verified with a call recording)
AI_COMPLETE_AUDIO_MODELS = [
    "gemini-4-hydrogen",
    "gemini-4-neon",
    "gemini-4-carbon",
    "gemini-4-argon",
    "gemini-3.8-flash"
]

# Custom CSS for Snowflake branding
st.markdown(f"""
<style>
    /* Main app styling */
    .stApp {{
        background-color: {SNOWFLAKE_WHITE};
    }}
    
    /* Main content area - let wide layout handle width */
    .main .block-container {{
        padding-left: 2rem;
        padding-right: 2rem;
        padding-top: 1rem;
    }}
    
    /* Header styling */
    .main-header {{
        background: linear-gradient(135deg, {SNOWFLAKE_BLUE} 0%, {SNOWFLAKE_AQUA} 100%);
        padding: 25px;
        border-radius: 12px;
        margin-bottom: 30px;
        color: white;
        text-align: center;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }}
    
    .main-header h1, .main-header p, .main-header * {{
        color: white !important;
        margin: 0;
    }}
    
    .main-header h1 {{
        font-size: 2rem;
        margin-bottom: 8px;
    }}
    
    .main-header p {{
        font-size: 1.1rem;
        opacity: 0.95;
    }}
    
    /* Card styling for examples */
    .demo-card {{
        background: linear-gradient(to right, #F8FAFC 0%, #FFFFFF 100%);
        border-left: 5px solid {SNOWFLAKE_BLUE};
        padding: 24px;
        border-radius: 12px;
        margin: 20px 0;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
        transition: all 0.3s ease;
    }}
    
    .demo-card:hover {{
        box-shadow: 0 4px 12px rgba(41, 181, 232, 0.15);
        transform: translateY(-2px);
    }}
    
    /* Button styling */
    .stButton>button {{
        background: linear-gradient(135deg, {SNOWFLAKE_BLUE} 0%, {SNOWFLAKE_AQUA} 100%);
        color: white;
        border-radius: 8px;
        border: none;
        padding: 12px 28px;
        font-weight: 600;
        font-size: 16px;
        transition: all 0.3s ease;
        box-shadow: 0 2px 4px rgba(41, 181, 232, 0.3);
    }}
    
    .stButton>button:hover {{
        background: linear-gradient(135deg, {SNOWFLAKE_AQUA} 0%, {SNOWFLAKE_BLUE} 100%);
        box-shadow: 0 4px 8px rgba(41, 181, 232, 0.4);
        transform: translateY(-1px);
    }}
    
    /* Sidebar styling - Modern light gray */
    [data-testid="stSidebar"] {{
        background-color: {SNOWFLAKE_LIGHT_GRAY};
        border-right: 1px solid #D1D9E0;
    }}
    
    [data-testid="stSidebar"] > div:first-child {{
        background-color: {SNOWFLAKE_LIGHT_GRAY};
    }}
    
    /* Sidebar text colors */
    [data-testid="stSidebar"] * {{
        color: #1E293B !important;
    }}
    
    /* Sidebar radio buttons */
    [data-testid="stSidebar"] .stRadio > label {{
        background-color: white;
        padding: 10px 12px;
        border-radius: 8px;
        margin: 4px 0;
        transition: all 0.2s ease;
        border: 1px solid #D1D9E0;
        font-size: 14px;
    }}
    
    [data-testid="stSidebar"] .stRadio > label:hover {{
        background-color: #F0F7FA;
        border-color: {SNOWFLAKE_BLUE};
    }}
    
    /* Selected radio button */
    [data-testid="stSidebar"] .stRadio > label[data-baseweb="radio"] > div:first-child {{
        background-color: {SNOWFLAKE_BLUE};
    }}
    
    /* Sidebar logo container */
    .sidebar-logo {{
        text-align: center;
        padding: 20px 10px;
        margin-bottom: 10px;
        background: white;
        border-radius: 12px;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
    }}
    
    /* Code block styling */
    .stCodeBlock {{
        background-color: #1E293B;
        border-left: 4px solid {SNOWFLAKE_BLUE};
        border-radius: 8px;
    }}
    
    /* Metric styling */
    [data-testid="stMetricValue"] {{
        font-size: 28px;
        color: {SNOWFLAKE_BLUE};
        font-weight: 700;
    }}
    
    /* Expander styling */
    .streamlit-expanderHeader {{
        background-color: #F8FAFC;
        border-radius: 8px;
        border: 1px solid #E2E8F0;
    }}
    
    .streamlit-expanderHeader:hover {{
        background-color: #F0F7FA;
        border-color: {SNOWFLAKE_BLUE};
    }}
</style>
""", unsafe_allow_html=True)

# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def escape_sql_string(text):
    """Escape apostrophes in text for SQL queries"""
    if text is None:
        return ""
    return str(text).replace("'", "''")

def show_header():
    """Display the app header"""
    st.markdown('<div class="main-header"><h1>❄️ Snowflake Cortex AI Functions Playground ❄️</h1><p>Powered by Cortex AI - Explore Every Function</p></div>', unsafe_allow_html=True)

def execute_query(query):
    """Execute a Snowflake query and return results"""
    try:
        result = session.sql(query).collect()
        return result, None
    except Exception as e:
        return None, str(e)

@st.cache_data(ttl=3600, show_spinner=False)
def stage_file_bytes(stage, file_name):
    """Read a staged file through the session, so media renders without browser access to presigned S3 URLs"""
    try:
        return session.file.get_stream(f"@AI_FUNCTIONS_PLAYGROUND.DEMO.{stage}/{file_name}", decompress=False).read()
    except Exception:
        return None

def show_model_text(text):
    """Render free-form model output as Markdown, demoting # / ## headings so answers don't outsize the page title"""
    if not text:
        st.caption("_No response returned_")
        return
    st.markdown(re.sub(r"^#{1,2}(?=\s)", "####", text.strip(), flags=re.M))

def show_example_card(title, description, example_num):
    """Display a styled example card"""
    st.markdown(f"""
    <div class="demo-card">
        <h4>📌 Example {example_num}: {title}</h4>
        <p>{description}</p>
    </div>
    """, unsafe_allow_html=True)

def show_multimodal_support(text=True, images=False, documents=False, audio=False):
    """Display multi-modal capability indicators as inline badges"""
    capabilities = []
    if text:
        capabilities.append("📝 Text")
    if images:
        capabilities.append("🖼️ Images")
    if documents:
        capabilities.append("📄 Documents")
    if audio:
        capabilities.append("🎵 Audio")
    
    caps_str = " · ".join(capabilities)
    return f"""<span style='background: linear-gradient(135deg, #E8F4F8 0%, #D6EEF7 100%); 
                           padding: 6px 14px; 
                           border-radius: 6px; 
                           font-size: 13px;
                           font-weight: 500;
                           color: #1E293B;
                           border: 1px solid #B8DCEA;'>
        🎯 {caps_str}
    </span>"""

def display_pdf_page():
    """Display the current PDF page as an image"""
    pdf = st.session_state['pdf_doc']
    page_index = st.session_state['pdf_page']
    
    # Render the page to an image
    page = pdf[page_index]
    pil_image = page.render(scale=2).to_pil()
    
    # Display the image
    st.image(pil_image, width="stretch")

# =============================================================================
# PAGE NAVIGATION
# =============================================================================

# Sidebar with logo
st.sidebar.markdown("""
<div class="sidebar-logo">
    <img src="https://www.snowflake.com/wp-content/themes/snowflake/assets/img/brand-guidelines/logo-sno-blue-example.svg" width="140"/>
</div>
""", unsafe_allow_html=True)

st.sidebar.markdown("---")

# Define all pages - organized by category
pages = {
    "🏠 Home": "home",
    "🧰 Setup & status": "setup_status",
    "💬 AI_COMPLETE": "ai_complete",
    "🌍 AI_TRANSLATE": "ai_translate",
    "😊 AI_SENTIMENT": "ai_sentiment",
    "🔍 AI_EXTRACT": "ai_extract",
    "🏷️ AI_CLASSIFY": "ai_classify",
    "🎯 AI_FILTER": "ai_filter",
    "🔗 AI_SIMILARITY": "ai_similarity",
    "🧭 AI_EMBED": "ai_embed",
    "🛡️ AI_REDACT": "ai_redact",
    "🎙️ AI_TRANSCRIBE": "ai_transcribe",
    "📄 AI_PARSE_DOCUMENT": "ai_parse_document",
    "🧾 AI_SUMMARIZE": "ai_summarize",
    "📝 AI_SUMMARIZE_AGG": "ai_summarize_agg",
    "📈 AI_AGG": "ai_agg",
    "🧩 Helper Functions": "helper_functions",
    "💰 Pricing Calculator": "pricing_calculator",
    "🧪 Evaluate & Optimize": "ai_eval_optimize"
}

# Page selection
selected_page = st.sidebar.radio("**Select a Function:**", list(pages.keys()), label_visibility="visible")
current_page = pages[selected_page]

# Sidebar info
st.sidebar.markdown("---")
st.sidebar.markdown("""
<div style='background: white; padding: 16px; border-radius: 8px; border-left: 4px solid #29B5E8;'>
    <h4 style='color: #1E293B; margin-top: 0;'>🍔 About Tasty Bytes</h4>
    <p style='color: #475569; font-size: 14px; margin-bottom: 0;'>
        A fictitious food truck company serving delicious street food across major cities. 
        This demo uses Tasty Bytes data to showcase AI Functions capabilities.
    </p>
</div>
""", unsafe_allow_html=True)

# =============================================================================
# PAGE: HOME
# =============================================================================

def page_home():
    show_header()
    
    st.markdown("""
    ## Welcome to the Cortex AI Functions Interactive Demo!
    
    This application demonstrates **14 Snowflake Cortex AI Functions** plus **4 Helper Functions** using real-world scenarios 
    from the Tasty Bytes food truck business. It also includes a **Pricing Calculator** and **AI function experiments** 
    that measure and automatically optimize your AI functions.
    
    ### What are Cortex AI Functions?
    
    Use Cortex AI Functions in Snowflake to run unstructured analytics on text, images, documents, and audio with industry-leading LLMs 
    from Anthropic, OpenAI, Google, Mistral AI, and more. 
    
    All models are fully hosted in Snowflake, ensuring **performance**, **scalability**, and **governance** 
    while keeping your data secure and in place.
    """)
    
    st.success("👈 **Select a function from the sidebar to explore interactive examples!**")
    st.info(f"🧰 **New account?** Run `{SETUP_SCRIPT}` once, then check the **Setup & status** page "
            "to confirm every page has its sample data, files, and demo objects.")
    
    st.markdown("""
    ### ✨ What's New in This Version
    
    - **🧭 AI_EMBED** — text and image embeddings, stored vectors, semantic search over reviews, and text-to-photo search with multimodal embeddings
    - **🧩 Helper Functions** — TO_FILE, AI_COUNT_TOKENS, PROMPT, and TRY_COMPLETE
    - **💰 Pricing Calculator** — estimate AI Function costs from current Credit Consumption Table rates
    - **💬 Snowflake Decision** — typed answers (choice, rubric score, true/false) with probabilities and confidence for routing, through AI_COMPLETE
    - **🎙️ Audio analysis with AI_COMPLETE** — Gemini listens to call recordings directly and returns structured sentiment and escalation signals
    - **📄 AI_PARSE_DOCUMENT AGENTIC mode** — describes charts and images with structured details, plus page filtering for fast LAYOUT parsing
    - **🧪 CoCoEvolve optimizer** — choose GEPA or CoCoEvolve when optimizing AI functions
    - **🧾 AI_SUMMARIZE** — summarize long text, images, and entire documents (even 100+ page PDFs) with one managed function
    - **💬 AI_COMPLETE structured outputs** — guarantee JSON that matches your schema (JSON Schema or SQL `TYPE` literal)
    - **💬 AI_COMPLETE multimodal** — analyze food photos with `PROMPT()` + `TO_FILE()`, including a batch photo catalog
    - **🏷️ AI_CLASSIFY documents & few-shot** — classify PDFs directly, and steer labels with `task_description` and `examples`
    - **🧪 Evaluate & Optimize** — score AI functions against labeled data and let Snowflake optimize prompts and models (`AI_FUNCTION_EVALUATION` / `AI_FUNCTION_OPTIMIZATION` experiments)
    - **Latest models** — Claude Opus / Sonnet / Haiku 5.5, Gemini 4, GPT-5.4, Grok 4.7, Kimi K3.1 Pro, GLM 5.3, Gemma 4, Mistral Large 3
    """)
    
    # Model availability disclaimer
    st.info("""
    ⚠️ **Model Availability Note:** Not all AI models are available by default in every Snowflake region. 
    Some models may require enabling **cross-region inference** to access models hosted in different regions. 
    
    📖 Learn more: [Cross-Region Inference Documentation](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cross-region-inference#label-use-cross-region-inference)
    """)
    
    # Pricing disclaimer
    st.warning("""
    💰 **Pricing Information:** Credit costs displayed throughout this app are for reference purposes only. 
    Always consult the official **[Snowflake Credit Consumption Table (Table 6a)](https://www.snowflake.com/legal-files/CreditConsumptionTable.pdf)** 
    for the most current and accurate pricing information.
    """)
    
    # Function overview with documentation links
    st.markdown("### 📚 Available Cortex AI Functions")
    
    st.markdown("""
    **[AI_COMPLETE](https://docs.snowflake.com/en/sql-reference/functions/ai_complete)**  
    Generates a completion for a given text string, image, audio, or video file using a selected LLM. Also hosts **Snowflake Decision** for typed answers with probabilities. Use this function for most generative AI tasks.
    
    **[AI_TRANSLATE](https://docs.snowflake.com/en/sql-reference/functions/ai_translate)**  
    Translates text between supported languages.
    
    **[AI_SENTIMENT](https://docs.snowflake.com/en/sql-reference/functions/ai_sentiment)**  
    Extracts sentiment from text.
    
    **[AI_EXTRACT](https://docs.snowflake.com/en/sql-reference/functions/ai_extract)**  
    Extracts information from an input string or file, for example, text, images, and documents. Supports multiple languages.
    
    **[AI_CLASSIFY](https://docs.snowflake.com/en/sql-reference/functions/ai_classify)**  
    Classifies text or images into user-defined categories.
    
    **[AI_FILTER](https://docs.snowflake.com/en/sql-reference/functions/ai_filter)**  
    Returns True or False for a given text or image input, allowing you to filter results in SELECT, WHERE, or JOIN ... ON clauses.
    
    **[AI_SIMILARITY](https://docs.snowflake.com/en/sql-reference/functions/ai_similarity)**  
    Calculates the embedding similarity between two inputs.
    
    **[AI_EMBED](https://docs.snowflake.com/en/sql-reference/functions/ai_embed)**  
    Creates an embedding vector from text or an image for semantic search, clustering, and classification.

    
    **[AI_REDACT](https://docs.snowflake.com/en/sql-reference/functions/ai_redact)**  
    Redacts personally identifiable information (PII) from text.
    
    **[AI_TRANSCRIBE](https://docs.snowflake.com/en/sql-reference/functions/ai_transcribe)**  
    Transcribes audio and video files stored in a stage, extracting text, timestamps, and speaker information.
    
    **[AI_PARSE_DOCUMENT](https://docs.snowflake.com/en/sql-reference/functions/ai_parse_document)**  
    Extracts text (OCR mode), text with layout (LAYOUT mode), or text plus descriptions of charts and images (AGENTIC mode) from documents in an internal or external stage.
    
    **[AI_SUMMARIZE](https://docs.snowflake.com/en/sql-reference/functions/ai_summarize)** *(Preview)*  
    Summarizes a single text value, image, or document file into a concise summary.
    
    **[AI_SUMMARIZE_AGG](https://docs.snowflake.com/en/sql-reference/functions/ai_summarize_agg)**  
    Aggregates a text column and returns a summary across multiple rows. This function isn't subject to context window limitations.
    
    **[AI_AGG](https://docs.snowflake.com/en/sql-reference/functions/ai_agg)**  
    Aggregates a text column and returns insights across multiple rows based on a user-defined prompt. This function isn't subject to context window limitations.
    
    **[AI Function Evaluation & Optimization](https://docs.snowflake.com/en/user-guide/snowflake-cortex/ai-function-studio)** *(Preview)*  
    Evaluate any AI function call against a labeled DATASET, then optimize custom AI functions across multiple models and deploy the winner with `CREATE AI FUNCTION ... FROM EXPERIMENT`.
    """)
    
    st.markdown("### 🧩 Helper Functions")
    
    st.markdown("""
    Helper functions reduce failures when running Cortex AI Functions by helping you prepare inputs and handle errors.
    
    **[TO_FILE](https://docs.snowflake.com/en/sql-reference/functions/to_file)**  
    Creates a reference to a file in an internal or external stage for use with AI_COMPLETE and other functions that accept files.
    
    **[AI_COUNT_TOKENS](https://docs.snowflake.com/en/sql-reference/functions/ai_count_tokens)**  
    Returns the token count based on the model or Cortex function specified. Use to estimate costs and avoid exceeding model limits.
    
    **[PROMPT](https://docs.snowflake.com/en/sql-reference/functions/prompt)**  
    Constructs structured prompt objects for use with AI_COMPLETE and other functions. Efficiently handles files in templates.
    
    **[TRY_COMPLETE](https://docs.snowflake.com/en/sql-reference/functions/try_complete)**  
    Works like COMPLETE but returns NULL when the function could not execute instead of an error code.
    """)
    
    st.markdown("### 💰 Pricing Calculator")
    
    st.markdown("""
    Use the **Pricing Calculator** to estimate your Cortex AI Functions costs based on your usage patterns:
    - Select functions and models
    - Configure input/output tokens and row counts
    - Get daily and monthly cost estimates
    - Compare costs across different AI_COMPLETE models
    """)
    
    st.markdown("---")
    
    # Quick stats
    st.markdown("### 📊 Demo Database Statistics")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        result, _ = execute_query("SELECT COUNT(*) as cnt FROM AI_FUNCTIONS_PLAYGROUND.DEMO.FOOD_TRUCKS")
        if result:
            st.metric("Food Trucks", result[0]['CNT'])
    
    with col2:
        result, _ = execute_query("SELECT COUNT(*) as cnt FROM AI_FUNCTIONS_PLAYGROUND.DEMO.CUSTOMER_REVIEWS")
        if result:
            st.metric("Customer Reviews", result[0]['CNT'])
    
    with col3:
        result, _ = execute_query("SELECT COUNT(*) as cnt FROM AI_FUNCTIONS_PLAYGROUND.DEMO.MENU_ITEMS")
        if result:
            st.metric("Menu Items", result[0]['CNT'])
    
    with col4:
        result, _ = execute_query("SELECT COUNT(*) as cnt FROM AI_FUNCTIONS_PLAYGROUND.DEMO.SUPPORT_TICKETS")
        if result:
            st.metric("Support Tickets", result[0]['CNT'])

# =============================================================================
# PAGE: SETUP & STATUS
# =============================================================================

SETUP_SCRIPT = "setup_database.sql"
SETUP_STEPS = {
    1: "Cross-region inference, warehouses, database, and schema",
    2: "Git integration and repository",
    3: "Stages for media files",
    4: "Load the sample files from the Git repository",
    5: "Tables, sample data, and views",
    6: "Evaluate & Optimize objects",
    7: "Pre-run experiments",
}
# {requirement: (kind, setup step, minimum rows/files)}
SETUP_REQUIREMENTS = {
    "Cross-region inference": ("cross_region", 1, None),
    "CORTEX_SEARCH_WH": ("warehouse", 1, None),
    "FOOD_TRUCKS": ("table", 5, 10), "MENU_ITEMS": ("table", 5, 10), "CUSTOMER_REVIEWS": ("table", 5, 40),
    "SUPPORT_TICKETS": ("table", 5, 20), "SUPPORT_TICKETS_PII": ("table", 5, 20),
    "SUPPLIER_INVOICE_DETAILS": ("table", 5, None), "PARSE_DOC_RAW_TEXT": ("table", 5, None), "PARSE_DOC_CHUNKED_TEXT": ("table", 5, None),
    "AUDIO_STAGE": ("stage", 4, 10), "DOCUMENT_STAGE": ("stage", 4, 2), "IMAGE_STAGE": ("stage", 4, 10), "SUPPLIER_DOCUMENTS_STAGE": ("stage", 4, 10),
    "TRIAGE_TICKET_URGENCY": ("ai_function", 6, None), "TICKET_URGENCY_DS": ("dataset", 6, None), "EVAL_DETAIL_JSON_FMT": ("file_format", 6, None),
    "Pre-run experiments": ("experiments", 7, None),
}
# Prerequisites of each page, from the objects its examples query
PAGE_REQUIREMENTS = {
    "💬 AI_COMPLETE": ["Cross-region inference", "MENU_ITEMS", "SUPPORT_TICKETS", "IMAGE_STAGE"],
    "🌍 AI_TRANSLATE": ["CUSTOMER_REVIEWS", "MENU_ITEMS"],
    "😊 AI_SENTIMENT": ["CUSTOMER_REVIEWS", "SUPPORT_TICKETS"],
    "🔍 AI_EXTRACT": ["CUSTOMER_REVIEWS", "SUPPORT_TICKETS", "SUPPLIER_DOCUMENTS_STAGE", "SUPPLIER_INVOICE_DETAILS"],
    "🏷️ AI_CLASSIFY": ["CUSTOMER_REVIEWS", "SUPPORT_TICKETS", "IMAGE_STAGE", "DOCUMENT_STAGE", "SUPPLIER_DOCUMENTS_STAGE"],
    "🎯 AI_FILTER": ["CUSTOMER_REVIEWS", "SUPPORT_TICKETS", "IMAGE_STAGE"],
    "🔗 AI_SIMILARITY": ["CUSTOMER_REVIEWS", "SUPPORT_TICKETS", "IMAGE_STAGE"],
    "🧭 AI_EMBED": ["CUSTOMER_REVIEWS", "MENU_ITEMS", "IMAGE_STAGE"],
    "🛡️ AI_REDACT": ["SUPPORT_TICKETS_PII"],
    "🎙️ AI_TRANSCRIBE": ["Cross-region inference", "AUDIO_STAGE"],
    "📄 AI_PARSE_DOCUMENT": ["DOCUMENT_STAGE", "PARSE_DOC_RAW_TEXT", "PARSE_DOC_CHUNKED_TEXT", "CORTEX_SEARCH_WH"],
    "🧾 AI_SUMMARIZE": ["Cross-region inference", "DOCUMENT_STAGE", "IMAGE_STAGE", "SUPPLIER_DOCUMENTS_STAGE"],
    "📝 AI_SUMMARIZE_AGG": ["CUSTOMER_REVIEWS", "SUPPORT_TICKETS"],
    "📈 AI_AGG": ["CUSTOMER_REVIEWS", "SUPPORT_TICKETS"],
    "🧩 Helper Functions": ["CUSTOMER_REVIEWS", "IMAGE_STAGE"],
    "🧪 Evaluate & Optimize": ["Cross-region inference", "SUPPORT_TICKETS", "TRIAGE_TICKET_URGENCY", "TICKET_URGENCY_DS",
                              "EVAL_DETAIL_JSON_FMT", "Pre-run experiments"],
}

def show_names(command):
    """Names returned by a SHOW command, or None when it fails (missing schema, no privilege)"""
    try:
        return {row['name']: row.as_dict() for row in session.sql(command).collect()}
    except Exception:
        return None

@st.cache_data(ttl=60, show_spinner=False)
def check_setup():
    """Check every object the app needs; returns {requirement: (ok, detail)}"""
    schema = "AI_FUNCTIONS_PLAYGROUND.DEMO"
    tables = show_names(f"SHOW TABLES IN SCHEMA {schema}") or {}
    stages = show_names(f"SHOW STAGES IN SCHEMA {schema}") or {}
    functions = show_names(f"SHOW USER AI FUNCTIONS IN SCHEMA {schema}") or {}
    datasets = show_names(f"SHOW DATASETS IN SCHEMA {schema}") or {}
    file_formats = show_names(f"SHOW FILE FORMATS IN SCHEMA {schema}") or {}
    warehouses = show_names("SHOW WAREHOUSES LIKE 'CORTEX_SEARCH_WH'") or {}
    experiments = show_names(f"SHOW EXPERIMENTS IN SCHEMA {schema}") or {}
    status = {}
    for name, (kind, _, expected) in SETUP_REQUIREMENTS.items():
        if kind == "table":
            rows = tables.get(name, {}).get('rows')
            ok = name in tables and (expected is None or (rows or 0) >= expected)
            status[name] = (ok, f"{rows} rows" if name in tables else "missing")
        elif kind == "stage":
            if name not in stages:
                status[name] = (False, "missing")
                continue
            try:
                files = session.sql(f"SELECT COUNT(*) AS n FROM DIRECTORY(@{schema}.{name})").collect()[0]['N']
            except Exception:
                files = None
            status[name] = (files is not None and files >= expected, f"{files} files" if files is not None else "directory unreadable")
        elif kind == "ai_function":
            status[name] = (name in functions, "present" if name in functions else "missing")
        elif kind == "dataset":
            versions = json.loads(datasets.get(name, {}).get('versions') or "[]") if name in datasets else []
            status[name] = ("v1" in versions, f"versions: {', '.join(versions)}" if name in datasets else "missing")
        elif kind == "file_format":
            status[name] = (name in file_formats, "present" if name in file_formats else "missing")
        elif kind == "warehouse":
            status[name] = (name in warehouses, "present" if name in warehouses else "missing")
        elif kind == "cross_region":
            try:
                value = session.sql("SHOW PARAMETERS LIKE 'CORTEX_ENABLED_CROSS_REGION' IN ACCOUNT").collect()[0]['value']
                status[name] = (value not in ("", "DISABLED"), value)
            except Exception:
                status[name] = (None, "can't read (needs a role that can see account parameters)")
        elif kind == "experiments":
            evals = sum(1 for e in experiments.values() if e.get('type') == 'AI_FUNCTION_EVALUATION')
            opts = sum(1 for e in experiments.values() if e.get('type') == 'AI_FUNCTION_OPTIMIZATION')
            # Optional: the app can launch these too, so missing results don't block the page
            status[name] = (evals > 0 and opts > 0, f"{evals} evaluation(s), {opts} optimization(s)")
    return status

@st.cache_data(show_spinner=False)
def setup_script_steps():
    """Split the bundled setup script into {step number: SQL} for the fix snippets"""
    try:
        text = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), SETUP_SCRIPT)).read()
    except OSError:
        return {}
    parts = re.split(r"^-- =+\n-- STEP (\d+):[^\n]*\n-- =+\n", text, flags=re.M)
    return {int(parts[i]): parts[i + 1].strip() for i in range(1, len(parts) - 1, 2)}

def page_setup_status():
    show_header()
    
    st.title("🧰 Setup & status")
    st.markdown(f"""
    Every page reads sample tables, staged files, or demo objects in `AI_FUNCTIONS_PLAYGROUND.DEMO`. On a new account, run
    **`{SETUP_SCRIPT}`** (in the repo root) once in a Snowsight worksheet as ACCOUNTADMIN: it builds everything below, loads the 32 sample files from the
    [playground repo](https://github.com/sfc-gh-jcrittenden/Snowflake-AI-Functions-Playground), pre-runs the experiments, and deploys this app.
    This page only checks; it doesn't create anything.
    """)
    
    if st.button("Re-check", key="setup_recheck_btn", icon=":material/refresh:"):
        check_setup.clear()
    
    with st.spinner("Checking objects..."):
        status = check_setup()
    
    required = [name for name in SETUP_REQUIREMENTS if name != "Pre-run experiments"]
    missing = [name for name in required if status[name][0] is False]
    page_rows = []
    for page, needs in PAGE_REQUIREMENTS.items():
        blocking = [n for n in needs if status[n][0] is False and n != "Pre-run experiments"]
        unknown = [n for n in needs if status[n][0] is None]
        no_results = "Pre-run experiments" in needs and status["Pre-run experiments"][0] is False
        state = "❌ Missing" if blocking else ("⚠️ Check" if unknown or no_results else "✅ Ready")
        notes = (", ".join(blocking) if blocking else
                 "No experiment results yet; launch them on the page or run step 7" if no_results else
                 ", ".join(unknown) + " not verifiable" if unknown else "")
        page_rows.append({"Page": page, "Status": state, "Needs attention": notes})
    
    ready = sum(1 for row in page_rows if row["Status"] == "✅ Ready")
    col1, col2, col3 = st.columns(3)
    col1.metric("Pages ready", f"{ready}/{len(page_rows)}")
    col2.metric("Missing objects", len(missing))
    col3.metric("Experiments", status["Pre-run experiments"][1])
    
    if missing:
        st.error("Some objects are missing. Run the setup steps listed below, then press **Re-check**.")
    else:
        st.success("All required objects are in place.")
    
    st.markdown("#### Pages")
    st.dataframe(page_rows, hide_index=True)
    
    st.markdown("#### Objects")
    object_rows = [{"Object": name, "Type": kind.replace("_", " "),
                    "Status": "✅" if status[name][0] else ("❌" if status[name][0] is False else "⚠️"),
                    "Detail": status[name][1], "Setup step": f"{step} · {SETUP_STEPS[step]}"}
                   for name, (kind, step, _) in SETUP_REQUIREMENTS.items()]
    st.dataframe(object_rows, hide_index=True)
    
    steps_needed = {SETUP_REQUIREMENTS[name][1] for name in SETUP_REQUIREMENTS if status[name][0] is False}
    # A stage that doesn't exist yet also needs steps 2 and 3, which create the Git repository and the stages
    if any(SETUP_REQUIREMENTS[name][0] == "stage" and status[name][1] == "missing" for name in SETUP_REQUIREMENTS):
        steps_needed.update({2, 3})
    steps_needed = sorted(steps_needed)
    if steps_needed:
        st.markdown("#### How to fix")
        st.caption(f"Each snippet is a step of `{SETUP_SCRIPT}`; the whole script is safe to re-run. Run snippets after "
                   "`USE ROLE SYSADMIN; USE SCHEMA AI_FUNCTIONS_PLAYGROUND.DEMO; USE WAREHOUSE AI_FUNCTIONS_PLAYGROUND_WH;` "
                   "(step 1 and the integration in step 2 need ACCOUNTADMIN). Step 4 needs the repository from step 2, "
                   "and step 6 needs the tables from step 5.")
        script_steps = setup_script_steps()
        for step in steps_needed:
            with st.expander(f"Step {step}: {SETUP_STEPS[step]}"):
                if step in script_steps:
                    st.code(script_steps[step], language="sql")
                else:
                    st.caption(f"Open {SETUP_SCRIPT} in the app's source folder and run step {step}.")
    
    st.caption("💡 The Cortex Search service on AI_PARSE_DOCUMENT and the optimized AI functions are created from inside the app, "
               "so they aren't listed here.")

# =============================================================================
# PAGE: AI_COMPLETE
# =============================================================================

def page_ai_complete():
    show_header()
    
    st.title("💬 AI_COMPLETE")
    
    # Multi-modal support and documentation links inline
    multimodal_badge = show_multimodal_support(text=True, images=True, documents=False, audio=False)
    st.markdown(f"""
    **AI_COMPLETE** generates intelligent completions using state-of-the-art LLMs like Claude, GPT, Gemini, and Mistral. 
    Use it for content generation, question answering, data enrichment, and creative tasks. 
    It also supports **structured outputs** (guaranteed JSON schemas) and **image inputs** via `PROMPT()` + `TO_FILE()`.
    
    {multimodal_badge} &nbsp;&nbsp; 📖 [View Documentation](https://docs.snowflake.com/en/sql-reference/functions/ai_complete) | [Structured Outputs](https://docs.snowflake.com/en/sql-reference/functions/ai_complete-structured-outputs)
    
    **💰 Cost (per 1M tokens):** Varies by model — smaller models (Haiku, GPT-5-mini, Gemini Flash) cost a fraction of frontier models (Opus, Sonnet, GPT-5.4).
    
    [View full pricing](https://www.snowflake.com/legal-files/CreditConsumptionTable.pdf)
    """, unsafe_allow_html=True)
    
    # Model availability disclaimer
    st.info("""
    ⚠️ **Model Availability Note:** Not all AI models are available by default in every Snowflake region. 
    Some models may require enabling **cross-region inference** to access models hosted in different regions. 
    
    📖 Learn more: [Cross-Region Inference Documentation](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cross-region-inference#label-use-cross-region-inference)
    """)
    
    # Example 1: Menu Description Generation
    show_example_card(
        "Generate Creative Menu Descriptions",
        "Use AI_COMPLETE to create appealing menu item descriptions for marketing",
        1
    )
    
    col1, col2 = st.columns([3, 1])
    with col1:
        menu_item = st.selectbox("Select a menu item:", 
                                 ["Carne Asada Taco", "Tonkotsu Ramen", "Lamb Gyro", "Classic Poutine"])
    with col2:
        model_ex1 = st.selectbox("Model:", AI_COMPLETE_MODELS, key="model_ex1")
    
    if st.button("Generate Description", key="gen_desc"):
        with st.spinner("Generating..."):
            escaped_item = escape_sql_string(menu_item)
            query = f"""
            SELECT AI_COMPLETE(
                '{model_ex1}',
                'Write a mouth-watering, creative menu description for a {escaped_item}. 
                Keep it under 50 words and make it appealing to food lovers.',
                {{'temperature': 0.7}}
            )::STRING as description
            """
            result, error = execute_query(query)
            if result:
                st.success("**Generated Description:**")
                show_model_text(result[0]['DESCRIPTION'])
                st.code(query, language="sql")
            elif error:
                st.error(f"Error: {error}")
    
    st.markdown("---")
    
    # Example 2: Bulk Processing - Enrich All Menu Items
    show_example_card(
        "Bulk Processing: Generate Marketing Descriptions for All Menu Items",
        "Process entire tables with AI_COMPLETE to enrich data at scale",
        2
    )
    
    col1, col2 = st.columns([3, 1])
    with col1:
        st.write("Generate marketing copy for all menu items in the database")
    with col2:
        model_ex2 = st.selectbox("Model:", AI_COMPLETE_MODELS, key="model_ex2")
    
    if st.button("Enrich All Menu Items", key="bulk_menu"):
        with st.spinner("Processing all menu items..."):
            query = f"""
            SELECT 
                item_name,
                category,
                price,
                description_english as original_description,
                AI_COMPLETE(
                    '{model_ex2}',
                    'Create a compelling 30-word marketing description for this menu item: ' || item_name || 
                    '. Category: ' || category || '. Make it appetizing and highlight unique flavors.',
                    {{'temperature': 0.7}}
                )::STRING as ai_marketing_copy
            FROM AI_FUNCTIONS_PLAYGROUND.DEMO.MENU_ITEMS
            LIMIT 10
            """
            result, error = execute_query(query)
            if result:
                st.success(f"**Generated marketing copy for {len(result)} menu items:**")
                st.dataframe(result, width="stretch")
                st.code(query, language="sql")
            elif error:
                st.error(f"Error: {error}")
    
    st.markdown("---")
    
    # Example 3: Bulk Processing - Categorize Support Tickets
    show_example_card(
        "Bulk Processing: Auto-Categorize All Support Tickets",
        "Use AI to classify and prioritize large volumes of support tickets",
        3
    )
    
    col1, col2 = st.columns([3, 1])
    with col1:
        st.write("Automatically categorize and suggest actions for support tickets")
    with col2:
        model_ex3 = st.selectbox("Model:", AI_COMPLETE_MODELS, key="model_ex3")
    
    if st.button("Categorize Tickets", key="bulk_tickets"):
        with st.spinner("Processing support tickets..."):
            query = f"""
            WITH ai_analysis AS (
                SELECT 
                    ticket_id,
                    customer_name,
                    issue_description,
                    urgency,
                    AI_COMPLETE(
                        '{model_ex3}',
                        'Analyze this support ticket and respond in JSON (do not generate ```json\n) format with: category (Food Quality/Service/Payment/Location/Other), priority (High/Medium/Low), and suggested_action (one sentence). Ticket: ' || issue_description,
                        {{'temperature': 0.3}}
                    )::STRING as ai_analysis_json
                FROM AI_FUNCTIONS_PLAYGROUND.DEMO.SUPPORT_TICKETS
            )
            SELECT 
                ticket_id,
                customer_name,
                issue_description,
                urgency,
                TRY_PARSE_JSON(ai_analysis_json):category::STRING as category,
                TRY_PARSE_JSON(ai_analysis_json):priority::STRING as priority,
                TRY_PARSE_JSON(ai_analysis_json):suggested_action::STRING as suggested_action
            FROM ai_analysis;
            """
            result, error = execute_query(query)
            if result:
                st.success(f"**✅ Analyzed {len(result)} support tickets (full dataset):**")
                st.dataframe(result, width="stretch")
                
                # Show summary statistics
                col1, col2, col3 = st.columns(3)
                with col1:
                    high_priority = sum(1 for row in result if row['PRIORITY'] == 'High')
                    st.metric("High Priority", high_priority)
                with col2:
                    medium_priority = sum(1 for row in result if row['PRIORITY'] == 'Medium')
                    st.metric("Medium Priority", medium_priority)
                with col3:
                    low_priority = sum(1 for row in result if row['PRIORITY'] == 'Low')
                    st.metric("Low Priority", low_priority)
                
                st.code(query, language="sql")
    
    st.markdown("---")
    
    # Example 4: Custom Prompt Playground
    show_example_card(
        "Custom Prompt Playground",
        "Try your own prompts with AI_COMPLETE and different models",
        4
    )
    
    custom_prompt = st.text_area("Enter your custom prompt:", 
                                 "What are 3 creative food truck name ideas for a sushi business?")
    
    col1, col2 = st.columns(2)
    with col1:
        model = st.selectbox("Select model:", AI_COMPLETE_MODELS, key="model_ex4")
        
        # Model guidance
        model_info = {
            "claude-opus-5-5": "🌟 Frontier Claude - Deepest reasoning",
            "claude-sonnet-5-5": "🚀 Latest Sonnet - Best quality/speed balance",
            "claude-haiku-5-5": "💰 Latest Haiku - Fast, 1M-token context",
            "claude-haiku-4-5": "💰 Previous Haiku - Fast and cost-effective",
            "gemini-4-argon": "🔷 Gemini 4 Argon - Google's most capable, multimodal",
            "gemini-4-carbon": "🔷 Gemini 4 Carbon - Advanced reasoning, multimodal",
            "gemini-4-hydrogen": "⚡ Gemini 4 Hydrogen - Fast, low-cost Gemini 4",
            "gemini-3.8-flash": "⚡ Gemini Flash - High-volume, low latency",
            "openai-gpt-5.4": "🧠 OpenAI GPT-5.4 - Strong general reasoning",
            "openai-gpt-5.4-mini": "💰 OpenAI mini - Great performance/price",
            "openai-gpt-5.4-nano": "💰 OpenAI nano - Smallest, fastest GPT",
            "grok-4.7": "🛠️ xAI Grok - Reasoning and agentic tasks",
            "kimi-k3.1-pro": "🧭 Moonshot Kimi - Multimodal reasoning and coding",
            "mistral-large3": "🎯 Mistral - Strong multilingual"
        }
        st.caption(model_info.get(model, ""))
        
    with col2:
        temperature = st.slider("Temperature:", 0.0, 1.0, 0.7, 0.1)
        st.caption("Higher = more creative, Lower = more focused")
    
    if st.button("Run Custom Prompt", key="custom_prompt"):
        with st.spinner("Processing..."):
            escaped_prompt = escape_sql_string(custom_prompt)
            query = f"""
            SELECT AI_COMPLETE(
                '{model}',
                '{escaped_prompt}',
                {{'temperature': {temperature}}}
            )::STRING as result
            """
            result, error = execute_query(query)
            if result:
                st.success("**Result:**")
                show_model_text(result[0]['RESULT'])
                st.code(query, language="sql")
            elif error:
                st.error(f"Error: {error}")
    
    st.markdown("---")
    
    # Example 5: Structured Outputs
    show_example_card(
        "Structured Outputs: Schema-Guaranteed JSON for Every Ticket",
        "Pass a JSON schema (or a SQL TYPE literal) to <code>response_format</code> and AI_COMPLETE guarantees every response conforms to it &mdash; "
        "no \"respond in JSON\" prompting or TRY_PARSE_JSON cleanup like Example 3",
        5
    )
    
    col1, col2 = st.columns([3, 1])
    with col1:
        schema_style = st.radio("Schema style:", ["JSON Schema", "SQL TYPE literal"], horizontal=True, key="struct_style",
                                help="JSON Schema supports enums, descriptions and nested objects. TYPE literals map SQL types to JSON and work with single-string prompts.")
    with col2:
        struct_models = AI_COMPLETE_MODELS if schema_style == "JSON Schema" else \
            [m for m in AI_COMPLETE_MODELS if not m.startswith(TYPE_LITERAL_UNSUPPORTED_PREFIXES)]
        model_ex5 = st.selectbox("Model:", struct_models, key="model_ex5",
                                 help="OpenAI models support JSON Schema but not SQL TYPE literals")
    
    if schema_style == "JSON Schema":
        response_format = """{
                    'type': 'json',
                    'schema': {
                        'type': 'object',
                        'properties': {
                            'category': {'type': 'string', 'enum': ['Food Quality', 'Service', 'Payment', 'Location', 'Catering', 'Compliment', 'Other']},
                            'priority': {'type': 'string', 'enum': ['High', 'Medium', 'Low']},
                            'refund_requested': {'type': 'boolean'},
                            'menu_item': {'type': 'string', 'description': 'Menu item mentioned in the ticket, or none'},
                            'suggested_action': {'type': 'string', 'description': 'One-sentence next step for the support agent'}
                        },
                        'required': ['category', 'priority', 'refund_requested', 'menu_item', 'suggested_action'],
                        'additionalProperties': false
                    }
                }"""
    else:
        response_format = "TYPE OBJECT(category STRING, priority STRING, refund_requested BOOLEAN, menu_item STRING, suggested_action STRING)"
    
    if st.button("Triage Tickets with Structured Output", key="struct_tickets"):
        with st.spinner("Generating schema-validated output for every ticket..."):
            query = f"""
            WITH triage AS (
                SELECT 
                    ticket_id,
                    customer_name,
                    urgency,
                    issue_description,
                    AI_COMPLETE(
                        model => '{model_ex5}',
                        prompt => 'Triage this food truck support ticket. Use exactly High, Medium, or Low for priority, and one of '
                                  || 'Food Quality, Service, Payment, Location, Catering, Compliment, Other for category: ' || issue_description,
                        model_parameters => {{'temperature': 0}},
                        response_format => {response_format}
                    ) AS triage_json
                FROM AI_FUNCTIONS_PLAYGROUND.DEMO.SUPPORT_TICKETS
            )
            SELECT 
                ticket_id,
                customer_name,
                urgency AS human_urgency,
                triage_json:priority::STRING AS ai_priority,
                triage_json:category::STRING AS category,
                triage_json:refund_requested::BOOLEAN AS refund_requested,
                triage_json:menu_item::STRING AS menu_item,
                triage_json:suggested_action::STRING AS suggested_action,
                issue_description
            FROM triage
            ORDER BY ticket_id
            """
            result, error = execute_query(query)
            if result:
                st.success(f"**✅ {len(result)} tickets triaged — every row matches the schema:**")
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Refund Requests", sum(1 for row in result if row['REFUND_REQUESTED']))
                with col2:
                    st.metric("AI Priority = High", sum(1 for row in result if row['AI_PRIORITY'] == 'High'))
                with col3:
                    agree = sum(1 for row in result if row['AI_PRIORITY'] == row['HUMAN_URGENCY'])
                    st.metric("Agrees with Human Urgency", f"{agree}/{len(result)}",
                              help="Want to measure and improve this systematically? See the 🧪 Evaluate & Optimize page.")
                
                st.dataframe(result, width="stretch")
                st.code(query, language="sql")
            elif error:
                st.error(f"Error: {error}")
    
    st.markdown("---")
    
    # Example 6: Multimodal image prompt
    show_example_card(
        "Multimodal: Analyze a Food Photo",
        "Combine instructions and a staged image with <code>PROMPT('... {0}', TO_FILE(...))</code> &mdash; vision models can describe, critique, or write marketing copy from photos",
        6
    )
    
    images_result, images_error = execute_query("SELECT RELATIVE_PATH FROM DIRECTORY(@AI_FUNCTIONS_PLAYGROUND.DEMO.IMAGE_STAGE) ORDER BY RELATIVE_PATH")
    image_files = [row['RELATIVE_PATH'] for row in images_result] if images_result else []
    
    if images_error:
        st.error(f"Could not list IMAGE_STAGE: {images_error}")
    elif not image_files:
        st.warning("⚠️ No images found in IMAGE_STAGE. Upload food photos to @AI_FUNCTIONS_PLAYGROUND.DEMO.IMAGE_STAGE to use this example.")
    else:
        image_tasks = {
            "Write an Instagram post": "Write an upbeat Instagram post (under 60 words, with 3 hashtags) promoting the dish in this photo from our food truck: {0}",
            "Quality inspection": "Act as a food truck quality inspector. Review the plating, freshness cues, and portion size in this photo. List any concerns, then give 2 improvement tips: {0}",
            "Ingredients & allergens": "List the likely ingredients in this dish, then flag common allergens (gluten, dairy, nuts, shellfish, soy, egg) that may be present: {0}",
            "Custom prompt": None
        }
        
        col1, col2 = st.columns([1, 2])
        with col1:
            selected_image = st.selectbox("Select a food photo:", image_files, key="complete_img_select")
            image_bytes = stage_file_bytes("IMAGE_STAGE", selected_image)
            if image_bytes:
                st.image(image_bytes, width="stretch")
        with col2:
            vision_model = st.selectbox("Vision model:", AI_COMPLETE_VISION_MODELS, key="model_ex6")
            image_task = st.radio("Task:", list(image_tasks.keys()), key="complete_img_task")
            if image_task == "Custom prompt":
                prompt_template = st.text_area("Your prompt (use {0} where the image goes):",
                                               "Which city in the US would this dish sell best in, and why? {0}",
                                               key="complete_img_custom")
                if "{0}" not in prompt_template:
                    prompt_template = prompt_template + " {0}"
            else:
                prompt_template = image_tasks[image_task]
                st.caption(f"Prompt: {prompt_template}")
            
            if st.button("Analyze Photo", key="complete_img_btn"):
                with st.spinner("Analyzing image..."):
                    query = f"""
                    SELECT AI_COMPLETE(
                        '{vision_model}',
                        PROMPT(
                            '{escape_sql_string(prompt_template)}',
                            TO_FILE('@AI_FUNCTIONS_PLAYGROUND.DEMO.IMAGE_STAGE', '{escape_sql_string(selected_image)}')
                        )
                    )::STRING AS response
                    """
                    result, error = execute_query(query)
                    if result:
                        st.success("**Model Response:**")
                        show_model_text(result[0]['RESPONSE'])
                        st.code(query, language="sql")
                    elif error:
                        st.error(f"Error: {error}")
    
    st.markdown("---")
    
    # Example 7: Batch multimodal + structured output
    show_example_card(
        "Batch Photo Catalog: Images + Structured Output",
        "Run a vision model over every photo in a stage and get typed, schema-validated fields back &mdash; ready to load into a menu catalog table",
        7
    )
    
    col1, col2 = st.columns([3, 1])
    with col1:
        st.write("Catalog every dish photo: name, cuisine, visible ingredients, presentation score, and a menu caption")
    with col2:
        catalog_model = st.selectbox("Vision model:", AI_COMPLETE_VISION_MODELS, key="model_ex7")
    
    if st.button("Build Photo Catalog", key="complete_catalog_btn"):
        with st.spinner("Analyzing all photos in the stage..."):
            query = f"""
            WITH analyzed AS (
                SELECT 
                    RELATIVE_PATH AS file_name,
                    AI_COMPLETE(
                        model => '{catalog_model}',
                        prompt => PROMPT('You are a food truck menu photographer reviewing a dish photo. Analyze this image: {{0}}',
                                         TO_FILE('@AI_FUNCTIONS_PLAYGROUND.DEMO.IMAGE_STAGE', RELATIVE_PATH)),
                        response_format => {{
                            'type': 'json',
                            'schema': {{
                                'type': 'object',
                                'properties': {{
                                    'dish_name': {{'type': 'string'}},
                                    'cuisine': {{'type': 'string', 'enum': ['Mexican', 'Asian', 'American', 'Middle Eastern', 'European', 'Dessert']}},
                                    'visible_ingredients': {{'type': 'array', 'items': {{'type': 'string'}}}},
                                    'presentation_score': {{'type': 'integer', 'description': 'Plating quality from 1 (poor) to 10 (excellent)'}},
                                    'menu_caption': {{'type': 'string', 'description': 'Appetizing caption under 15 words'}}
                                }},
                                'required': ['dish_name', 'cuisine', 'visible_ingredients', 'presentation_score', 'menu_caption'],
                                'additionalProperties': false
                            }}
                        }}
                    ) AS analysis
                FROM DIRECTORY(@AI_FUNCTIONS_PLAYGROUND.DEMO.IMAGE_STAGE)
            )
            SELECT 
                file_name,
                analysis:dish_name::STRING AS dish_name,
                analysis:cuisine::STRING AS cuisine,
                ARRAY_TO_STRING(analysis:visible_ingredients::ARRAY, ', ') AS visible_ingredients,
                analysis:presentation_score::INT AS presentation_score,
                analysis:menu_caption::STRING AS menu_caption
            FROM analyzed
            ORDER BY file_name
            """
            result, error = execute_query(query)
            if result:
                st.success(f"**✅ Cataloged {len(result)} photos:**")
                cols = st.columns(5)
                for idx, row in enumerate(result):
                    with cols[idx % 5]:
                        if row['FILE_NAME']:
                            st.image(stage_file_bytes("IMAGE_STAGE", row['FILE_NAME']), width="stretch")
                        st.markdown(f"**{row['DISH_NAME']}**")
                        st.caption(f"{row['CUISINE']} · Presentation {row['PRESENTATION_SCORE']}/10")
                        st.markdown(f"_{row['MENU_CAPTION']}_")
                
                st.markdown("**📋 Catalog Table:**")
                st.dataframe([{k: v for k, v in row.as_dict().items() } for row in result],
                             width="stretch")
                with st.expander("🔍 View SQL Query"):
                    st.code(query, language="sql")
            elif error:
                st.error(f"Error: {error}")
    
    st.markdown("---")
    
    # Example 8: Snowflake Decision
    show_example_card(
        "Snowflake Decision: Typed Answers with Confidence",
        "<code>model =&gt; 'snowflake-decision'</code> answers typed questions &mdash; a <b>choice</b>, a <b>score</b> on an ordered rubric, and a "
        "<b>true/false</b> probability &mdash; in one call, with probabilities your SQL can route on. "
        "<a href='https://docs.snowflake.com/en/user-guide/snowflake-cortex/snowflake-decision' target='_blank'>Docs</a>",
        8
    )
    
    confidence_threshold = st.slider("Auto-route tickets when topic confidence is at least:", 0.0, 1.0, 0.6, 0.05, key="decision_threshold",
                                     help="Confidence = 1 − normalized entropy of the probabilities. Below the threshold, a human reviews the ticket.")
    
    if st.button("Assess Tickets with Snowflake Decision", key="decision_btn"):
        with st.spinner("Assessing every ticket..."):
            query = """
            WITH decisions AS (
                SELECT 
                    ticket_id,
                    customer_name,
                    urgency AS human_urgency,
                    issue_description,
                    PARSE_JSON(AI_COMPLETE(
                        model => 'snowflake-decision',
                        prompt => TO_JSON({
                            'state': issue_description,
                            'questions': {
                                'topic': {'type': 'choice', 'instructions': 'What is the primary topic of this food truck support ticket?',
                                          'criteria': {'food_quality': 'Cold, undercooked, wrong, or unsafe food',
                                                       'service': 'Staff behavior, wait times, or order handling',
                                                       'payment': 'Charges, refunds, or billing errors',
                                                       'location': 'Truck location, hours, or availability',
                                                       'catering': 'Event or catering requests',
                                                       'compliment': 'Positive feedback'}},
                                'urgency': {'type': 'score', 'instructions': 'How urgently should support respond?',
                                            'criteria': ['Low', 'Medium', 'High']},
                                'refund': {'type': 'noul', 'instructions': 'The customer is asking for a refund or credit'}
                            }
                        })
                    )):answers AS a
                FROM AI_FUNCTIONS_PLAYGROUND.DEMO.SUPPORT_TICKETS
            )
            SELECT 
                ticket_id,
                customer_name,
                a:topic:choice::STRING AS topic,
                ROUND(a:topic:confidence::FLOAT, 3) AS topic_confidence,
                ROUND(a:urgency:score::FLOAT, 2) AS urgency_score,
                ['Low', 'Medium', 'High'][ROUND(a:urgency:score::FLOAT)::INT]::STRING AS ai_urgency,
                human_urgency,
                ROUND(a:refund:noul::FLOAT, 3) AS refund_probability,
                issue_description
            FROM decisions
            ORDER BY ticket_id
            """
            result, error = execute_query(query)
            if result:
                rows = [row.as_dict() for row in result]
                for row in rows:
                    row['ROUTE'] = "Auto-route" if row['TOPIC_CONFIDENCE'] >= confidence_threshold else "Human review"
                
                st.success(f"**✅ {len(rows)} tickets assessed with one call per ticket:**")
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Auto-routed", sum(1 for r in rows if r['ROUTE'] == "Auto-route"))
                with col2:
                    st.metric("Human Review", sum(1 for r in rows if r['ROUTE'] == "Human review"))
                with col3:
                    st.metric("Likely Refund Requests", sum(1 for r in rows if r['REFUND_PROBABILITY'] >= 0.5),
                              help="Refund probability ≥ 0.5")
                with col4:
                    agree = sum(1 for r in rows if r['AI_URGENCY'] == r['HUMAN_URGENCY'])
                    st.metric("Urgency Agrees with Human", f"{agree}/{len(rows)}",
                              help="The urgency score is probability-weighted (0 = Low, 2 = High) and rounded to a label here")
                
                st.dataframe(rows, width="stretch", column_config={
                    "TOPIC_CONFIDENCE": st.column_config.ProgressColumn("Topic confidence", min_value=0, max_value=1, format="%.2f"),
                    "REFUND_PROBABILITY": st.column_config.ProgressColumn("Refund probability", min_value=0, max_value=1, format="%.2f")
                })
                with st.expander("🔍 View SQL Query"):
                    st.code(query, language="sql")
            elif error:
                st.error(f"Error: {error}")

# =============================================================================
# PAGE: AI_TRANSLATE
# =============================================================================

def page_ai_translate():
    show_header()
    
    st.title("🌍 AI_TRANSLATE")
    
    multimodal_badge = show_multimodal_support(text=True, images=False, documents=False, audio=False)
    st.markdown(f"""
    **AI_TRANSLATE** provides industry-leading translation quality across 24 languages.
    Perfect for internationalizing menus, translating reviews, and creating multilingual content.
    
    {multimodal_badge} &nbsp;&nbsp; 📖 [View Documentation](https://docs.snowflake.com/en/sql-reference/functions/ai_translate)
    
    **💰 Cost:** 1.50 credits per 1M tokens (Table 6a)  
    [View pricing details](https://www.snowflake.com/legal-files/CreditConsumptionTable.pdf)
    
    **Supported Languages (24):** English, Spanish, French, German, Japanese, Chinese, Portuguese, Italian, 
    Dutch, Russian, Korean, Arabic, Hindi, Turkish, Polish, Ukrainian, Romanian, Czech, Swedish, 
    Danish, Finnish, Norwegian, Greek, Hebrew
    """, unsafe_allow_html=True)
    
    # Comprehensive language mapping: Display name -> ISO code (all 24 supported languages)
    ALL_LANGUAGES = {
        "English": "en",
        "Spanish": "es",
        "French": "fr",
        "German": "de",
        "Japanese": "ja",
        "Chinese": "zh",
        "Portuguese": "pt",
        "Italian": "it",
        "Dutch": "nl",
        "Russian": "ru",
        "Korean": "ko",
        "Arabic": "ar",
        "Hindi": "hi",
        "Turkish": "tr",
        "Polish": "pl",
        "Ukrainian": "uk",
        "Romanian": "ro",
        "Czech": "cs",
        "Swedish": "sv",
        "Danish": "da",
        "Finnish": "fi",
        "Norwegian": "no",
        "Greek": "el",
        "Hebrew": "he"
    }
    
    # Example 1: Menu Translation
    show_example_card(
        "Translate Menu Descriptions",
        "Translate menu items to any of the 24 supported languages",
        1
    )
    
    result, _ = execute_query("SELECT item_name, description_english FROM AI_FUNCTIONS_PLAYGROUND.DEMO.MENU_ITEMS")
    if result:
        menu_options = {r['ITEM_NAME']: r['DESCRIPTION_ENGLISH'] for r in result}
        
        col1, col2 = st.columns(2)
        with col1:
            selected_item = st.selectbox("Select menu item:", list(menu_options.keys()))
        with col2:
            target_lang_display = st.selectbox("Translate to:", list(ALL_LANGUAGES.keys()))
        
        if st.button("Translate", key="translate_menu"):
            with st.spinner("Translating..."):
                description = escape_sql_string(menu_options[selected_item])
                target_lang_code = ALL_LANGUAGES[target_lang_display]
                query = f"""
                SELECT AI_TRANSLATE(
                    '{description}',
                    'en',
                    '{target_lang_code}'
                ) as translation
                """
                result, error = execute_query(query)
                if result:
                    col1, col2 = st.columns(2)
                    with col1:
                        st.markdown("**Original (English):**")
                        st.write(menu_options[selected_item])
                    with col2:
                        st.markdown(f"**Translation ({target_lang_display}):**")
                        st.write(result[0]['TRANSLATION'])
                    st.code(query, language="sql")
    
    st.markdown("---")
    
    # Example 2: Batch Translation
    show_example_card(
        "Batch Translate All Customer Reviews",
        "Translate all reviews at once to any supported language",
        2
    )
    
    batch_target_lang = st.selectbox(
        "Translate all reviews to:",
        list(ALL_LANGUAGES.keys()),
        index=list(ALL_LANGUAGES.keys()).index("Spanish"),
        key="batch_lang"
    )
    
    if st.button("Translate All Reviews", key="batch_translate"):
        with st.spinner(f"Translating all reviews to {batch_target_lang}..."):
            target_code = ALL_LANGUAGES[batch_target_lang]
            query = f"""
            SELECT 
                customer_name,
                food_truck_name,
                review_text as original,
                AI_TRANSLATE(review_text, 'en', '{target_code}') as translation
            FROM AI_FUNCTIONS_PLAYGROUND.DEMO.CUSTOMER_REVIEWS
            WHERE language = 'English'
            """
            result, error = execute_query(query)
            if result:
                st.success(f"**✅ Translated {len(result)} reviews to {batch_target_lang}:**")
                st.dataframe(result, width="stretch")
                st.code(query, language="sql")
    
    st.markdown("---")
    
    # Example 3: Auto-detect Source Language
    show_example_card(
        "Auto-Detect and Translate",
        "AI_TRANSLATE can automatically detect the source language and translate to any target",
        3
    )
    
    custom_text = st.text_area("Enter text in any language:", 
                               "Bonjour! Comment allez-vous aujourd'hui?")
    auto_target_display = st.selectbox("Translate to:", list(ALL_LANGUAGES.keys()), key="auto_target")
    
    if st.button("Auto-Translate", key="auto_translate"):
        with st.spinner("Translating..."):
            escaped_text = escape_sql_string(custom_text)
            auto_target_code = ALL_LANGUAGES[auto_target_display]
            query = f"""
            SELECT AI_TRANSLATE(
                '{escaped_text}',
                '',
                '{auto_target_code}'
            ) as translation
            """
            result, error = execute_query(query)
            if result:
                st.success(f"**Translation ({auto_target_display}):**")
                st.write(result[0]['TRANSLATION'])
                st.code(query, language="sql")

# =============================================================================
# PAGE: AI_SENTIMENT
# =============================================================================

def page_ai_sentiment():
    show_header()
    
    st.title("😊 AI_SENTIMENT")
    
    multimodal_badge = show_multimodal_support(text=True, images=False, documents=False, audio=False)
    st.markdown(f"""
    **AI_SENTIMENT** analyzes sentiment in text with category-specific scores.  
    **SNOWFLAKE.CORTEX.SENTIMENT** returns a simple numerical score from -1 to 1.
    
    Essential for understanding customer feedback, social media, and support tickets.
    
    {multimodal_badge} &nbsp;&nbsp; 📖 [AI_SENTIMENT Docs](https://docs.snowflake.com/en/sql-reference/functions/ai_sentiment) | [SENTIMENT Docs](https://docs.snowflake.com/en/sql-reference/functions/sentiment)
    
    **💰 Cost:** 
    - **AI_SENTIMENT:** 1.60 credits per 1M tokens
    - **SENTIMENT (legacy):** 0.08 credits per 1M tokens
    
    [View pricing details](https://www.snowflake.com/legal-files/CreditConsumptionTable.pdf)
    """, unsafe_allow_html=True)
    
    # Example 1: Review Sentiment Analysis
    show_example_card(
        "Analyze All Customer Review Sentiments",
        "Extract numerical sentiment scores and category-specific sentiment for all reviews",
        1
    )
    
    if st.button("Analyze All Reviews", key="analyze_sentiment"):
        with st.spinner("Analyzing all customer reviews..."):
            query = """
            WITH sentiment_analysis AS (
                    SELECT distinct
                        review_id,
                        customer_name,
                        food_truck_name,
                        review_text,
                        rating,
                        SNOWFLAKE.CORTEX.SENTIMENT(review_text) as overall_sentiment,
                        AI_SENTIMENT(review_text, ['Food Quality', 'Service', 'Value', 'Atmosphere']) as category_sentiment_json
                    FROM AI_FUNCTIONS_PLAYGROUND.DEMO.CUSTOMER_REVIEWS
                )
                SELECT 
                    review_id,
                    customer_name,
                    food_truck_name,
                    rating,
                    overall_sentiment,
                    MAX(CASE WHEN f.value:name::STRING = 'overall' THEN f.value:sentiment::STRING END) as overall,
                    MAX(CASE WHEN f.value:name::STRING = 'Atmosphere' THEN f.value:sentiment::STRING END) as atmosphere,
                    MAX(CASE WHEN f.value:name::STRING = 'Food Quality' THEN f.value:sentiment::STRING END) as food_quality,
                    MAX(CASE WHEN f.value:name::STRING = 'Service' THEN f.value:sentiment::STRING END) as service,
                    MAX(CASE WHEN f.value:name::STRING = 'Value' THEN f.value:sentiment::STRING END) as value,
                    review_text
                FROM sentiment_analysis,
                LATERAL FLATTEN(input => category_sentiment_json:categories) f
                GROUP BY review_id, customer_name, food_truck_name, rating, overall_sentiment, category_sentiment_json, review_text
                ORDER BY overall_sentiment DESC;
            """
            result, error = execute_query(query)
            if result:
                st.success(f"**✅ Analyzed {len(result)} customer reviews:**")
                
                # Show summary statistics
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    avg_sentiment = sum(row['OVERALL_SENTIMENT'] for row in result) / len(result)
                    st.metric("Average Sentiment", f"{avg_sentiment:.3f}")
                with col2:
                    positive_count = sum(1 for row in result if row['OVERALL_SENTIMENT'] > 0.3)
                    st.metric("Positive Reviews", positive_count)
                with col3:
                    neutral_count = sum(1 for row in result if -0.3 <= row['OVERALL_SENTIMENT'] <= 0.3)
                    st.metric("Neutral Reviews", neutral_count)
                with col4:
                    negative_count = sum(1 for row in result if row['OVERALL_SENTIMENT'] < -0.3)
                    st.metric("Negative Reviews", negative_count)
                
                # Display full results
                st.markdown("**📊 Detailed Sentiment Analysis:**")
                
                # Create display dataframe without review_text for the main view
                display_df = []
                for row in result:
                    display_df.append({
                        'Review ID': row['REVIEW_ID'],
                        'Customer': row['CUSTOMER_NAME'],
                        'Food Truck': row['FOOD_TRUCK_NAME'],
                        'Rating': '⭐' * row['RATING'],
                        'Overall': f"{row['OVERALL_SENTIMENT']:.3f}",
                        'Food Quality': row['FOOD_QUALITY'] or 'N/A',
                        'Service': row['SERVICE'] or 'N/A',
                        'Value': row['VALUE'] or 'N/A',
                        'Atmosphere': row['ATMOSPHERE'] or 'N/A',
                        'Review': row['REVIEW_TEXT'] or 'N/A'
                    })
                
                st.dataframe(display_df, width="stretch")
                
                
                st.code(query, language="sql")
    
    st.markdown("---")
    
    # Example 2: Aggregate Sentiment Analysis
    show_example_card(
        "Food Truck Sentiment Comparison",
        "Compare average sentiment across different food trucks using SENTIMENT function",
        2
    )
    
    if st.button("Compare Trucks", key="compare_sentiment"):
        with st.spinner("Analyzing..."):
            query = """
            SELECT 
                food_truck_name,
                AVG(rating) as avg_rating,
                COUNT(*) as review_count,
                AVG(SNOWFLAKE.CORTEX.SENTIMENT(review_text)) as avg_sentiment
            FROM AI_FUNCTIONS_PLAYGROUND.DEMO.CUSTOMER_REVIEWS
            GROUP BY food_truck_name
            ORDER BY avg_sentiment DESC
            """
            result, error = execute_query(query)
            if result:
                st.dataframe(result, width="stretch")
                st.code(query, language="sql")
    
    st.markdown("---")
    
    # Example 3: Support Ticket Sentiment
    show_example_card(
        "Prioritize Support Tickets by Sentiment",
        "Use SENTIMENT function to identify negative sentiment for priority handling",
        3
    )
    
    if st.button("Analyze Tickets", key="ticket_sentiment"):
        with st.spinner("Analyzing tickets..."):
            query = """
            SELECT 
                ticket_id,
                customer_name,
                issue_description,
                urgency,
                SNOWFLAKE.CORTEX.SENTIMENT(issue_description) as sentiment_score,
                CASE 
                    WHEN SNOWFLAKE.CORTEX.SENTIMENT(issue_description) < -0.3 THEN 'Urgent - Negative'
                    WHEN SNOWFLAKE.CORTEX.SENTIMENT(issue_description) < 0 THEN 'Needs Attention'
                    ELSE 'Positive/Neutral'
                END as priority_level
            FROM AI_FUNCTIONS_PLAYGROUND.DEMO.SUPPORT_TICKETS
            ORDER BY sentiment_score ASC
            LIMIT 10
            """
            result, error = execute_query(query)
            if result:
                st.dataframe(result, width="stretch")
                st.code(query, language="sql")

# =============================================================================
# PAGE: AI_EXTRACT
# =============================================================================

def page_ai_extract():
    show_header()
    
    st.title("🔍 AI_EXTRACT")
    
    multimodal_badge = show_multimodal_support(text=True, images=True, documents=True, audio=False)
    st.markdown(f"""
    **AI_EXTRACT** extracts specific information from text, documents, and images based on your questions.
    Perfect for parsing invoices, extracting entities, and structured data extraction from PDFs.
    
    {multimodal_badge} &nbsp;&nbsp; 📖 [View Documentation](https://docs.snowflake.com/en/sql-reference/functions/ai_extract)
    
    **💰 Cost:** 5.00 credits per 1M tokens (Table 6a)  
    [View pricing details](https://www.snowflake.com/legal-files/CreditConsumptionTable.pdf)
    """, unsafe_allow_html=True)
    
    # Example 1: Extract Entities from Reviews
    show_example_card(
        "Extract Menu Items Mentioned in All Reviews",
        "Automatically identify which menu items customers are talking about across all reviews",
        1
    )
    
    if st.button("Extract from All Reviews", key="extract_items"):
        with st.spinner("Extracting information from all reviews..."):
            query = """
            WITH extracted_data AS (
                SELECT 
                    review_id,
                    customer_name,
                    food_truck_name,
                    rating,
                    review_text,
                    AI_EXTRACT(review_text,
                        {
                            'foods_mentioned': 'What food items are mentioned?', 
                            'customer_favorite': 'What did the customer like most?',
                            'customer_complaint': 'What did the customer complain about?'
                         }
                    ) as extracted_details
                FROM AI_FUNCTIONS_PLAYGROUND.DEMO.CUSTOMER_REVIEWS
            )
            SELECT 
                review_id,
                customer_name,
                food_truck_name,
                rating,
                extracted_details:response:foods_mentioned::STRING as foods_mentioned,
                extracted_details:response:customer_favorite::STRING as customer_favorite,
                extracted_details:response:customer_complaint::STRING as customer_complaint,
                review_text
            FROM extracted_data
            ORDER BY rating DESC
            """
            result, error = execute_query(query)
            if result:
                st.success(f"**✅ Extracted information from {len(result)} reviews:**")
                
                # Create display dataframe
                display_df = []
                for row in result:
                    display_df.append({
                        'Review ID': row['REVIEW_ID'],
                        'Customer': row['CUSTOMER_NAME'],
                        'Food Truck': row['FOOD_TRUCK_NAME'],
                        'Rating': '⭐' * row['RATING'],
                        'Food Items': row['FOODS_MENTIONED'] or 'N/A',
                        'Liked Most': row['CUSTOMER_FAVORITE'] or 'N/A',
                        'Complaints': row['CUSTOMER_COMPLAINT'] or 'N/A',
                        'Review': row['REVIEW_TEXT']
                    })
                
                st.dataframe(display_df, width="stretch")
                st.code(query, language="sql")
    
    st.markdown("---")
    
    # Example 2: Extract Structured Data from Support Tickets
    show_example_card(
        "Extract Issue Details from All Support Tickets",
        "Parse all support tickets to extract key information",
        2
    )
    
    if st.button("Analyze All Tickets", key="extract_tickets"):
        with st.spinner("Extracting details from all support tickets..."):
            query = """
            WITH extracted_data AS (
                SELECT 
                    ticket_id,
                    customer_name,
                    urgency,
                    status,
                    issue_description,
                    AI_EXTRACT(issue_description, 
                        {
                            'issue_type': 'What type of issue is this? (Food Quality, Service, Payment, Location, Suggestion, Compliment)',
                            'requires_refund': 'Does the customer want a refund? (Yes/No)',
                            'food_item_mentioned': 'What food item is mentioned, if any?'
                        }
                    ) as extracted_details
                FROM AI_FUNCTIONS_PLAYGROUND.DEMO.SUPPORT_TICKETS
            )
            SELECT 
                ticket_id,
                customer_name,
                urgency,
                status,
                extracted_details:response:issue_type::STRING as issue_type,
                extracted_details:response:requires_refund::STRING as requires_refund,
                extracted_details:response:food_item_mentioned::STRING as food_item_mentioned,
                issue_description
            FROM extracted_data
            ORDER BY 
                ticket_id;
            """
            result, error = execute_query(query)
            if result:
                st.success(f"**✅ Extracted information from {len(result)} support tickets:**")
                
                # Show summary statistics
                col1, col2, col3 = st.columns(3)
                with col1:
                    refund_count = sum(1 for row in result if row['REQUIRES_REFUND'] and 'yes' in row['REQUIRES_REFUND'].lower())
                    st.metric("Refund Requests", refund_count)
                with col2:
                    high_urgency = sum(1 for row in result if row['URGENCY'] == 'High')
                    st.metric("High Urgency", high_urgency)
                with col3:
                    open_tickets = sum(1 for row in result if row['STATUS'] == 'Open')
                    st.metric("Open Tickets", open_tickets)
                
                # Create display dataframe
                display_df = []
                for row in result:
                    display_df.append({
                        'Ticket ID': row['TICKET_ID'],
                        'Customer': row['CUSTOMER_NAME'],
                        'Urgency': row['URGENCY'],
                        'Status': row['STATUS'],
                        'Issue Type': row['ISSUE_TYPE'] or 'N/A',
                        'Refund?': row['REQUIRES_REFUND'] or 'N/A',
                        'Food Item': row['FOOD_ITEM_MENTIONED'] or 'N/A',
                        'Description': row['ISSUE_DESCRIPTION']
                    })
                
                st.dataframe(display_df, width="stretch")
                st.code(query, language="sql")
    
    st.markdown("---")
    
    # Example 3: Custom Extraction
    show_example_card(
        "Custom Extraction Query",
        "Define your own extraction questions",
        3
    )
    
    custom_text = st.text_area("Enter text to analyze:", 
        "I visited the Guac n Roll truck yesterday and ordered 3 carne asada tacos for $13.50. The food was amazing but I had to wait 25 minutes!")
    
    questions = st.text_area("Enter questions (one per line):", 
        "What food items were ordered?\nWhat was the total cost?\nHow long was the wait time?\nWhat was the sentiment?")
    
    if st.button("Extract Information", key="custom_extract"):
        with st.spinner("Extracting..."):
            escaped_text = escape_sql_string(custom_text)
            question_list = [q.strip() for q in questions.split('\n') if q.strip()]
            question_array = str(question_list).replace("[", '').replace("]", '')
            query = f"""
            SELECT AI_EXTRACT(
                '{escaped_text}',
                ARRAY_CONSTRUCT({question_array})
            ) as extraction_result
            """
            result, error = execute_query(query)
            if result:
                st.json(json.loads(result[0]['EXTRACTION_RESULT']))
                st.code(query, language="sql")
    
    st.markdown("---")
    
    # Example 4: Extract from Single Supplier Invoice
    show_example_card(
        "Extract Structured Data from a Supplier Invoice PDF",
        "Use AI_EXTRACT to pull key invoice fields from a PDF document",
        4
    )
    
    # Check if invoices exist in the stage
    stage_check_query = """
        SELECT COUNT(*) as cnt 
        FROM DIRECTORY(@AI_FUNCTIONS_PLAYGROUND.DEMO.SUPPLIER_DOCUMENTS_STAGE) 
        WHERE RELATIVE_PATH LIKE '%supplier_invoice%'
    """
    stage_result, _ = execute_query(stage_check_query)
    invoice_count = stage_result[0]['CNT'] if stage_result else 0
    
    if invoice_count == 0:
        st.warning("""
        ⚠️ **No supplier invoices found in SUPPLIER_DOCUMENTS_STAGE**
        
        To use this demo:
        1. Generate invoices: `python generate_supplier_invoices.py`
        2. Upload to Snowflake: `PUT file://supplier_invoice_*.pdf @SUPPLIER_DOCUMENTS_STAGE AUTO_COMPRESS=FALSE;`
        """)
    else:
        st.success(f"✅ Found {invoice_count} supplier invoice(s) in the stage")
        
        # Get list of available invoices
        invoices_query = """
            SELECT RELATIVE_PATH 
            FROM DIRECTORY(@AI_FUNCTIONS_PLAYGROUND.DEMO.SUPPLIER_DOCUMENTS_STAGE) 
            WHERE RELATIVE_PATH LIKE '%supplier_invoice%'
            ORDER BY RELATIVE_PATH
        """
        invoices_result, _ = execute_query(invoices_query)
        
        if invoices_result:
            invoice_files = [row['RELATIVE_PATH'] for row in invoices_result]
            
            selected_invoice = st.selectbox(
                "Select an invoice to extract:",
                invoice_files,
                index=0,
                key="single_invoice_select"
            )
            
            if st.button("🔍 Extract Invoice Data", key="extract_single_invoice"):
                with st.spinner("Extracting data from invoice PDF..."):
                    query = f"""
                    WITH extracted_json AS (
                        SELECT 
                            '{selected_invoice}' as file_name,
                            BUILD_SCOPED_FILE_URL(@AI_FUNCTIONS_PLAYGROUND.DEMO.SUPPLIER_DOCUMENTS_STAGE, '{selected_invoice}') as file_url,
                            AI_EXTRACT(
                                file => TO_FILE('@AI_FUNCTIONS_PLAYGROUND.DEMO.SUPPLIER_DOCUMENTS_STAGE', '{selected_invoice}'),
                                responseFormat => {{
                                    'invoice_number': 'The invoice number (e.g., INV-1001)',
                                    'invoice_date': 'The invoice date in YYYY-MM-DD format',
                                    'supplier_name': 'The supplier/vendor company name',
                                    'supplier_address': 'The complete supplier address',
                                    'supplier_phone': 'The supplier phone number',
                                    'customer_name': 'The customer company name (should be Guac n Roll)',
                                    'customer_address': 'The complete customer address',
                                    'customer_phone': 'The customer phone number',
                                    'subtotal': 'The subtotal amount before tax as a number',
                                    'tax_amount': 'The tax amount as a number',
                                    'total_amount': 'The total invoice amount as a number',
                                    'payment_terms': 'The payment terms (e.g., Net 30 Days)',
                                    'item_count': 'The number of line items in the invoice'
                                }}
                            ) AS extracted_json
                    )
                    SELECT
                        file_name,
                        file_url,
                        extracted_json:response:invoice_number::string as invoice_number,
                        extracted_json:response:invoice_date::date as invoice_date,
                        extracted_json:response:supplier_name::string as supplier_name,
                        extracted_json:response:supplier_address::string as supplier_address,
                        extracted_json:response:supplier_phone::string as supplier_phone,
                        extracted_json:response:customer_name::string as customer_name,
                        extracted_json:response:customer_address::string as customer_address,
                        extracted_json:response:customer_phone::string as customer_phone,
                        REPLACE(extracted_json:response:subtotal, '$', '')::float as subtotal,
                        REPLACE(extracted_json:response:tax_amount, '$', '')::float as tax_amount,
                        REPLACE(extracted_json:response:total_amount, '$', '')::float as total_amount,
                        extracted_json:response:payment_terms::string as payment_terms,
                        extracted_json:response:item_count::integer as item_count,
                        extracted_json as raw_json
                    FROM extracted_json
                    """
                    
                    result, error = execute_query(query)
                    if result and not error:
                        row = result[0]
                        
                        st.success("✅ Data extracted and parsed successfully!")
                        
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            st.markdown("#### 📋 Extracted JSON")
                            st.json(row['RAW_JSON'])
                        
                        with col2:
                            st.markdown("#### 📄 Invoice PDF")
                            # Display PDF
                            try:
                                # Initialize session state for PDF viewing
                                if 'pdf_page' not in st.session_state:
                                    st.session_state['pdf_page'] = 0
                                
                                if 'pdf_url' not in st.session_state:
                                    st.session_state['pdf_url'] = selected_invoice
                                
                                if 'pdf_doc' not in st.session_state or st.session_state['pdf_url'] != selected_invoice:
                                    pdf_stream = session.file.get_stream(f"@AI_FUNCTIONS_PLAYGROUND.DEMO.SUPPLIER_DOCUMENTS_STAGE/{selected_invoice}", decompress=False)
                                    pdf = pdfium.PdfDocument(pdf_stream)
                                    st.session_state['pdf_doc'] = pdf
                                    st.session_state['pdf_url'] = selected_invoice
                                    st.session_state['pdf_page'] = 0
                                
                                # Display current page
                                display_pdf_page()
                                
                                # Download button
                                pdf_stream_download = session.file.get_stream(f"@AI_FUNCTIONS_PLAYGROUND.DEMO.SUPPLIER_DOCUMENTS_STAGE/{selected_invoice}", decompress=False)
                                pdf_binary_data = pdf_stream_download.read()
                                st.download_button(
                                    label="📥 Download Invoice PDF",
                                    data=pdf_binary_data,
                                    file_name=selected_invoice,
                                    mime="application/pdf",
                                    width="stretch"
                                )
                                
                            except Exception as e:
                                st.error(f"Error retrieving PDF from Snowflake stage: {e}")
                                st.info("Please ensure the stage path and file name are correct and you have necessary permissions.")
                        
                        with st.expander("🔍 View SQL Query"):
                            st.code(query, language="sql")
                    elif error:
                        st.error(f"Error: {error}")
    
    st.markdown("---")
    
    # Example 5: Extract All Invoices and Load into Table
    show_example_card(
        "Batch Extract All Supplier Invoices & Load into Table",
        "Process all invoices at once, extract structured data, and insert into SUPPLIER_INVOICE_DETAILS table",
        5
    )
    
    if invoice_count == 0:
        st.warning("⚠️ No supplier invoices found. Please upload invoices to the stage first.")
    else:
        st.info(f"📄 **Ready to process {invoice_count} invoice(s)**")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("🔍 Extract All Invoices", key="extract_all_invoices"):
                with st.spinner(f"Extracting data from {invoice_count} invoice(s)..."):
                    query = """
                    WITH extracted_json AS (
                        SELECT 
                            RELATIVE_PATH as file_name,
                            BUILD_SCOPED_FILE_URL(@AI_FUNCTIONS_PLAYGROUND.DEMO.SUPPLIER_DOCUMENTS_STAGE, RELATIVE_PATH) as file_url,
                            AI_EXTRACT(
                                file => TO_FILE('@AI_FUNCTIONS_PLAYGROUND.DEMO.SUPPLIER_DOCUMENTS_STAGE', RELATIVE_PATH),
                                responseFormat => {
                                    'invoice_number': 'The invoice number (e.g., INV-1001)',
                                    'invoice_date': 'The invoice date in YYYY-MM-DD format',
                                    'supplier_name': 'The supplier/vendor company name',
                                    'supplier_address': 'The complete supplier address',
                                    'supplier_phone': 'The supplier phone number',
                                    'customer_name': 'The customer company name (should be Guac n Roll)',
                                    'customer_address': 'The complete customer address',
                                    'customer_phone': 'The customer phone number',
                                    'subtotal': 'The subtotal amount before tax as a number',
                                    'tax_amount': 'The tax amount as a number',
                                    'total_amount': 'The total invoice amount as a number',
                                    'payment_terms': 'The payment terms (e.g., Net 30 Days)',
                                    'item_count': 'The number of line items in the invoice'
                                }
                            ) AS extracted_json
                        FROM DIRECTORY(@AI_FUNCTIONS_PLAYGROUND.DEMO.SUPPLIER_DOCUMENTS_STAGE)
                        WHERE RELATIVE_PATH LIKE '%supplier_invoice%'
                    )
                    SELECT
                        file_name,
                        file_url,
                        extracted_json:response:invoice_number::string as invoice_number,
                        extracted_json:response:invoice_date::date as invoice_date,
                        extracted_json:response:supplier_name::string as supplier_name,
                        extracted_json:response:supplier_address::string as supplier_address,
                        extracted_json:response:supplier_phone::string as supplier_phone,
                        extracted_json:response:customer_name::string as customer_name,
                        extracted_json:response:customer_address::string as customer_address,
                        extracted_json:response:customer_phone::string as customer_phone,
                        REPLACE(extracted_json:response:subtotal, '$', '')::float as subtotal,
                        REPLACE(extracted_json:response:tax_amount, '$', '')::float as tax_amount,
                        REPLACE(extracted_json:response:total_amount, '$', '')::float as total_amount,
                        extracted_json:response:payment_terms::string as payment_terms,
                        extracted_json:response:item_count::integer as item_count,
                        extracted_json as raw_json
                    FROM extracted_json
                    ORDER BY file_name
                    """
                    
                    result, error = execute_query(query)
                    if result and not error:
                        st.success(f"**✅ Extracted and parsed data from {len(result)} invoice(s)!**")
                        
                        # Display the extracted data
                        display_data = []
                        for row in result:
                            display_data.append({
                                'File': row['FILE_NAME'],
                                'Invoice #': row['INVOICE_NUMBER'] or 'N/A',
                                'Date': row['INVOICE_DATE'] or 'N/A',
                                'Supplier': row['SUPPLIER_NAME'] or 'N/A',
                                'Subtotal': f"${row['SUBTOTAL']:.2f}" if row['SUBTOTAL'] else 'N/A',
                                'Tax': f"${row['TAX_AMOUNT']:.2f}" if row['TAX_AMOUNT'] else 'N/A',
                                'Total': f"${row['TOTAL_AMOUNT']:.2f}" if row['TOTAL_AMOUNT'] else 'N/A',
                                'Items': row['ITEM_COUNT'] or 'N/A'
                            })
                        
                        st.dataframe(display_data, width="stretch")
                        
                        with st.expander("🔍 View SQL Query"):
                            st.code(query, language="sql")
                    elif error:
                        st.error(f"Error: {error}")
        
        with col2:
            if st.button("💾 Extract & Load into Table", key="load_invoices_table"):
                with st.spinner("Extracting and loading data into SUPPLIER_INVOICE_DETAILS table..."):
                    # Truncate table first
                    truncate_query = "TRUNCATE TABLE AI_FUNCTIONS_PLAYGROUND.DEMO.SUPPLIER_INVOICE_DETAILS"
                    session.sql(truncate_query).collect()
                    st.info("🗑️ Table truncated, now extracting and loading...")
                    
                    # Extract and insert
                    insert_query = """
                    INSERT INTO AI_FUNCTIONS_PLAYGROUND.DEMO.SUPPLIER_INVOICE_DETAILS (
                        file_name,
                        file_url,
                        invoice_number,
                        invoice_date,
                        supplier_name,
                        supplier_address,
                        supplier_phone,
                        customer_name,
                        customer_address,
                        customer_phone,
                        subtotal,
                        tax_amount,
                        total_amount,
                        payment_terms,
                        item_count,
                        extraction_date,
                        raw_json
                    )
                    WITH extracted_json AS (
                        SELECT 
                            RELATIVE_PATH as file_name,
                            BUILD_SCOPED_FILE_URL(@AI_FUNCTIONS_PLAYGROUND.DEMO.SUPPLIER_DOCUMENTS_STAGE, RELATIVE_PATH) as file_url,
                            AI_EXTRACT(
                                file => TO_FILE('@AI_FUNCTIONS_PLAYGROUND.DEMO.SUPPLIER_DOCUMENTS_STAGE', RELATIVE_PATH),
                                responseFormat => {
                                    'invoice_number': 'The invoice number (e.g., INV-1001)',
                                    'invoice_date': 'The invoice date in YYYY-MM-DD format',
                                    'supplier_name': 'The supplier/vendor company name',
                                    'supplier_address': 'The complete supplier address',
                                    'supplier_phone': 'The supplier phone number',
                                    'customer_name': 'The customer company name (should be Guac n Roll)',
                                    'customer_address': 'The complete customer address',
                                    'customer_phone': 'The customer phone number',
                                    'subtotal': 'The subtotal amount before tax as a number',
                                    'tax_amount': 'The tax amount as a number',
                                    'total_amount': 'The total invoice amount as a number',
                                    'payment_terms': 'The payment terms (e.g., Net 30 Days)',
                                    'item_count': 'The number of line items in the invoice'
                                }
                            ) AS extracted_json
                        FROM DIRECTORY(@AI_FUNCTIONS_PLAYGROUND.DEMO.SUPPLIER_DOCUMENTS_STAGE)
                        WHERE RELATIVE_PATH LIKE '%supplier_invoice%'
                    )
                    SELECT
                        file_name,
                        file_url,
                        extracted_json:response:invoice_number::string,
                        extracted_json:response:invoice_date::date,
                        extracted_json:response:supplier_name::string,
                        extracted_json:response:supplier_address::string,
                        extracted_json:response:supplier_phone::string,
                        extracted_json:response:customer_name::string,
                        extracted_json:response:customer_address::string,
                        extracted_json:response:customer_phone::string,
                        REPLACE(extracted_json:response:subtotal, '$', '')::float,
                        REPLACE(extracted_json:response:tax_amount, '$', '')::float,
                        REPLACE(extracted_json:response:total_amount, '$', '')::float,
                        extracted_json:response:payment_terms::string,
                        extracted_json:response:item_count::integer,
                        CURRENT_DATE as extraction_date,
                        extracted_json as raw_json
                    FROM extracted_json
                    """
                    
                    try:
                        result, error = execute_query(insert_query)
                        
                        if not error:
                            st.success("✅ Data loaded successfully into SUPPLIER_INVOICE_DETAILS table!")
                            
                            # Show row count
                            count_query = "SELECT COUNT(*) as cnt FROM AI_FUNCTIONS_PLAYGROUND.DEMO.SUPPLIER_INVOICE_DETAILS"
                            count_result, _ = execute_query(count_query)
                            if count_result:
                                st.info(f"📊 Total records loaded: {count_result[0]['CNT']}")
                            
                            # Show loaded data
                            display_query = """
                            SELECT 
                                invoice_number,
                                invoice_date,
                                supplier_name,
                                subtotal,
                                tax_amount,
                                total_amount,
                                payment_terms,
                                item_count
                            FROM AI_FUNCTIONS_PLAYGROUND.DEMO.SUPPLIER_INVOICE_DETAILS
                            ORDER BY invoice_date DESC
                            """
                            display_result, _ = execute_query(display_query)
                            if display_result:
                                st.markdown("**📊 Loaded Invoice Data:**")
                                st.dataframe(display_result, width="stretch")
                            
                            with st.expander("🔍 View INSERT SQL Query"):
                                st.code(insert_query, language="sql")
                        else:
                            st.error(f"Error loading data: {error}")
                    except Exception as e:
                        st.error(f"Error: {str(e)}")
    
    st.markdown("---")
    
    # Example 6: Invoice Analytics
    show_example_card(
        "Analyze Extracted Invoice Data",
        "Query the SUPPLIER_INVOICE_DETAILS table to gain business insights",
        6
    )
    
    # Check if table has data
    count_query = "SELECT COUNT(*) as cnt FROM AI_FUNCTIONS_PLAYGROUND.DEMO.SUPPLIER_INVOICE_DETAILS"
    count_result, _ = execute_query(count_query)
    table_count = count_result[0]['CNT'] if count_result else 0
    
    if table_count == 0:
        st.warning("⚠️ No data in SUPPLIER_INVOICE_DETAILS table. Please run Example 5 to extract and load invoices first.")
    else:
        st.success(f"✅ Analyzing {table_count} invoice(s) from the database")
        
        # Monthly Spending Trends
        st.markdown("#### 📅 Monthly Spending Trends")
        query2 = """
        SELECT 
            DATE_TRUNC('MONTH', invoice_date) as invoice_month,
            COUNT(*) as invoice_count,
            SUM(total_amount) as total_spent,
            AVG(total_amount) as avg_invoice,
            SUM(tax_amount) as total_tax
        FROM AI_FUNCTIONS_PLAYGROUND.DEMO.SUPPLIER_INVOICE_DETAILS
        GROUP BY DATE_TRUNC('MONTH', invoice_date)
        ORDER BY invoice_month DESC
        """
        result2, _ = execute_query(query2)
        if result2:
            st.dataframe(result2, width="stretch")
            with st.expander("🔍 View SQL"):
                st.code(query2, language="sql")
        
        st.markdown("---")
        st.markdown("#### 📋 All Invoice Details")
        query4 = """
        SELECT 
            invoice_number,
            invoice_date,
            supplier_name,
            supplier_phone,
            subtotal,
            tax_amount,
            total_amount,
            payment_terms,
            item_count,
            extraction_date
        FROM AI_FUNCTIONS_PLAYGROUND.DEMO.SUPPLIER_INVOICE_DETAILS
        ORDER BY invoice_date DESC
        """
        result4, _ = execute_query(query4)
        if result4:
            st.dataframe(result4, width="stretch")
            with st.expander("🔍 View SQL"):
                st.code(query4, language="sql")

# =============================================================================
# PAGE: AI_CLASSIFY
# =============================================================================

def page_ai_classify():
    show_header()
    
    st.title("🏷️ AI_CLASSIFY")
    
    multimodal_badge = show_multimodal_support(text=True, images=True, documents=False, audio=False)
    st.markdown(f"""
    **AI_CLASSIFY** classifies text and images into user-defined categories.
    Ideal for content categorization, ticket routing, and content moderation.
    
    {multimodal_badge} &nbsp;&nbsp; 📖 [View Documentation](https://docs.snowflake.com/en/sql-reference/functions/ai_classify)
    
    **💰 Cost (Table 6a):**
    - **Text:** 1.39 credits per 1M tokens
    - **Images:** 1.20 credits per 1K images (estimated)
    
    [View pricing details](https://www.snowflake.com/legal-files/CreditConsumptionTable.pdf)
    """, unsafe_allow_html=True)
    
    # Example 1: Classify Support Tickets
    show_example_card(
        "Auto-Classify Support Tickets",
        "Automatically categorize support tickets for routing",
        1
    )
    
    if st.button("Classify Tickets", key="classify_tickets"):
        with st.spinner("Classifying..."):
            query = """
                WITH classified_data
                AS
                (
                    SELECT 
                        ticket_id,
                        customer_name,
                        issue_description,
                        urgency,
                        AI_CLASSIFY(
                            issue_description,
                            [
                                {'label': 'Food Quality Issue', 'description': 'Complaints about food taste, temperature, freshness, or foreign objects'},
                                {'label': 'Service Issue', 'description': 'Problems with staff, wait times, or order accuracy'},
                                {'label': 'Payment Issue', 'description': 'Billing errors, overcharges, or payment system problems'},
                                {'label': 'Location Issue', 'description': 'Truck not at expected location or incorrect location information'},
                                {'label': 'Positive Feedback', 'description': 'Compliments, praise, or positive experiences'},
                                {'label': 'Feature Request', 'description': 'Suggestions for new menu items, services, or improvements'}
                            ]
                        ) as classification_json
                    FROM AI_FUNCTIONS_PLAYGROUND.DEMO.SUPPORT_TICKETS
                )
                    SELECT 
                        ticket_id,
                        customer_name,
                        issue_description,
                        urgency,
                        REPLACE(REPLACE(classification_json:labels::string, '["', ''), '"]', '') as ticket_classification
                    FROM classified_data;
            """
            result, error = execute_query(query)
            if result:
                st.dataframe(result, width="stretch")
                st.code(query, language="sql")
    
    st.markdown("---")
    
    # Example 2: Classify Reviews by Topic
    show_example_card(
        "Classify All Reviews by Topic",
        "Categorize all reviews to understand what customers talk about most",
        2
    )
    
    if st.button("Classify All Reviews", key="classify_reviews"):
        with st.spinner("Classifying all reviews..."):
            query = """
            WITH classified_reviews AS (
                SELECT 
                    review_id,
                    food_truck_name,
                    customer_name,
                    review_text,
                    rating,
                    AI_CLASSIFY(
                        review_text,
                        [
                            {'label': 'Food Quality'},
                            {'label': 'Portion Size'},
                            {'label': 'Customer Service'},
                            {'label': 'Value for Money'},
                            {'label': 'Wait Time'},
                            {'label': 'Atmosphere'}
                        ],
                        {'output_mode': 'multi'}
                    ) as topics_json
                FROM AI_FUNCTIONS_PLAYGROUND.DEMO.CUSTOMER_REVIEWS
            )
            SELECT 
                review_id,
                food_truck_name,
                customer_name,
                rating,
                REPLACE(REPLACE(REPLACE(topics_json:labels::string, '[', ''), ']', ''), '"', '') as topics,
                review_text
            FROM classified_reviews
            ORDER BY rating DESC
            """
            result, error = execute_query(query)
            if result:
                st.success(f"**✅ Classified {len(result)} reviews:**")
                
                # Create display dataframe
                display_df = []
                for row in result:
                    display_df.append({
                        'Review ID': row['REVIEW_ID'],
                        'Customer': row['CUSTOMER_NAME'],
                        'Food Truck': row['FOOD_TRUCK_NAME'],
                        'Rating': '⭐' * row['RATING'],
                        'Topics': row['TOPICS'] or 'N/A',
                        'Review': row['REVIEW_TEXT']
                    })
                
                st.dataframe(display_df, width="stretch")
                st.code(query, language="sql")
    
    st.markdown("---")
    
    # Example 3: Batch Classify All Food Images
    show_example_card(
        "Batch Classify All Menu Item Images",
        "Process all images at once using DIRECTORY to categorize by cuisine type",
        3
    )
    
    st.info("📸 **Batch Processing:** Classify all images in the stage with a single query")
    
    if st.button("Classify All Images", key="classify_all_images_btn"):
        with st.spinner("Analyzing all images in stage..."):
            query = """
                 WITH pictures AS (
                     SELECT
                         TO_FILE('@AI_FUNCTIONS_PLAYGROUND.DEMO.IMAGE_STAGE/' || RELATIVE_PATH) AS img,
                         RELATIVE_PATH as FILE_NAME
                     FROM DIRECTORY('@AI_FUNCTIONS_PLAYGROUND.DEMO.IMAGE_STAGE')
                 )
                 SELECT
                     p.FILE_NAME,
                     AI_CLASSIFY(
                         p.img,
                         [
                             {'label': 'Asian Cuisine', 'description': 'Japanese, Chinese, Korean, Thai, Vietnamese food'},
                             {'label': 'Mexican Cuisine', 'description': 'Tacos, burritos, quesadillas, nachos'},
                             {'label': 'American Cuisine', 'description': 'Burgers, hot dogs, fries, BBQ'},
                             {'label': 'Middle Eastern Cuisine', 'description': 'Gyros, falafel, shawarma, kebabs'},
                             {'label': 'European Cuisine', 'description': 'French, Italian, German, British food'},
                             {'label': 'Dessert', 'description': 'Sweet treats, cakes, ice cream, pastries'}
                         ]
                     ) as cuisine_classification_json,
                     REPLACE(REPLACE(REPLACE(
                         AI_CLASSIFY(
                             p.img,
                             [
                                 {'label': 'Asian Cuisine', 'description': 'Japanese, Chinese, Korean, Thai, Vietnamese food'},
                                 {'label': 'Mexican Cuisine', 'description': 'Tacos, burritos, quesadillas, nachos'},
                                 {'label': 'American Cuisine', 'description': 'Burgers, hot dogs, fries, BBQ'},
                                 {'label': 'Middle Eastern Cuisine', 'description': 'Gyros, falafel, shawarma, kebabs'},
                                 {'label': 'European Cuisine', 'description': 'French, Italian, German, British food'},
                                 {'label': 'Dessert', 'description': 'Sweet treats, cakes, ice cream, pastries'}
                             ]
                         ):labels::string, '[', ''), ']', ''), '"', '') as cuisine_label
                 FROM pictures p
                 ORDER BY p.FILE_NAME;
             """
            result, error = execute_query(query)
            
            if result and len(result) > 0:
                st.success(f"**✅ Successfully classified {len(result)} images:**")
                
                # Display images in a grid with classifications
                cols = st.columns(5)
                for idx, row in enumerate(result):
                    with cols[idx % 5]:
                        # Display image
                        try:
                            if row['FILE_NAME']:
                                st.image(stage_file_bytes("IMAGE_STAGE", row['FILE_NAME']), width="stretch")
                            else:
                                st.info("📁 " + row['FILE_NAME'])
                        except:
                            st.info("📁 " + row['FILE_NAME'])
                        
                        # Display filename and classification
                        st.markdown(f"**{row['FILE_NAME']}**")
                        
                        # Get cleaned label
                        label = row['CUISINE_LABEL'] if 'CUISINE_LABEL' in row.as_dict() and row['CUISINE_LABEL'] else 'Unknown'
                        
                        # Color-coded badge based on cuisine type
                        if 'Asian Cuisine' in label:
                            badge_color = "#FF6B6B"
                        elif 'Mexican Cuisine' in label:
                            badge_color = "#4ECDC4"
                        elif 'American Cuisine' in label:
                            badge_color = "#45B7D1"
                        elif 'Middle Eastern Cuisine' in label:
                            badge_color = "#FFA07A"
                        elif 'European Cuisine' in label:
                            badge_color = "#98D8C8"
                        elif 'Dessert' in label:
                            badge_color = "#F7B731"
                        else:
                            badge_color = "#95A5A6"
                        
                        st.markdown(f"""
                        <div style='background-color: {badge_color}; 
                                    padding: 8px; 
                                    border-radius: 6px; 
                                    text-align: center;
                                    color: white;
                                    font-weight: 600;
                                    margin: 5px 0;'>
                            {label}
                        </div>
                        """, unsafe_allow_html=True)
                
                # Show query in expandable section
                with st.expander("🔍 View SQL Query"):
                    st.code(query, language="sql")
                    
            elif error:
                st.error(f"Error: {error}")
    
    st.markdown("---")
    
    # Example 4: Custom Text Classification
    show_example_card(
        "Custom Text Classification",
        "Try classifying your own text with custom categories",
        4
    )
    
    custom_text = st.text_area("Enter text to classify:", 
        "The vegan burger was incredibly delicious! I can't believe it's not real meat. Best plant-based option in the city!")
    
    categories = st.text_area("Enter categories (one per line):", 
        "Very Positive\nPositive\nNeutral\nNegative\nVery Negative")
    
    if st.button("Classify Text", key="custom_classify"):
        with st.spinner("Classifying..."):
            escaped_text = escape_sql_string(custom_text)
            cat_list = [{"label": c.strip()} for c in categories.split('\n') if c.strip()]
            query = f"""
            SELECT AI_CLASSIFY(
                '{escaped_text}',
                {str(cat_list)}
            ) as classification
            """
            result, error = execute_query(query)
            if result:
                st.success("**Classification Result:**")
                st.json(json.loads(result[0]['CLASSIFICATION']))
                st.code(query, language="sql")
    
    st.markdown("---")
    
    # Example 5: Document classification
    show_example_card(
        "Classify PDF Documents by Type",
        "AI_CLASSIFY now accepts documents (PDF, DOCX, XLSX, HTML, CSV, TXT) directly from a stage &mdash; route incoming files without parsing them first. "
        "<code>return_error_details => TRUE</code> surfaces per-row errors instead of NULLs.",
        5
    )
    
    docs_result, _ = execute_query("""
        SELECT 'DOCUMENT_STAGE' AS stage_name, RELATIVE_PATH FROM DIRECTORY(@AI_FUNCTIONS_PLAYGROUND.DEMO.DOCUMENT_STAGE)
        UNION ALL
        SELECT 'SUPPLIER_DOCUMENTS_STAGE', RELATIVE_PATH FROM DIRECTORY(@AI_FUNCTIONS_PLAYGROUND.DEMO.SUPPLIER_DOCUMENTS_STAGE)
        ORDER BY 1, 2
    """)
    doc_options = [f"{row['STAGE_NAME']}/{row['RELATIVE_PATH']}" for row in docs_result] if docs_result else []
    
    if not doc_options:
        st.warning("⚠️ No documents found in DOCUMENT_STAGE or SUPPLIER_DOCUMENTS_STAGE.")
    else:
        # The 2025 annual report is longer than the 100-page document limit, so leave it out by default
        default_docs = [d for d in doc_options if 'Annual-Report' not in d][:6]
        selected_docs = st.multiselect("Documents to classify:", doc_options, default=default_docs, key="classify_docs_select")
        st.caption("📏 Document limits: 100 pages, 22 MB, English only. An oversized file can fail the other rows processed in the same batch — "
                   "add the annual report to see how `return_error_details` reports it.")
        
        if st.button("Classify Documents", key="classify_docs_btn") and selected_docs:
            with st.spinner("Classifying documents..."):
                doc_rows = ",\n                    ".join(
                    f"('{escape_sql_string(d.split('/', 1)[0])}', '{escape_sql_string(d.split('/', 1)[1])}')" for d in selected_docs
                )
                query = f"""
                WITH selected_docs (stage_name, file_name) AS (
                    SELECT * FROM VALUES
                    {doc_rows}
                ),
                docs AS (
                    SELECT stage_name, file_name,
                        CASE stage_name
                            WHEN 'DOCUMENT_STAGE' THEN TO_FILE('@AI_FUNCTIONS_PLAYGROUND.DEMO.DOCUMENT_STAGE', file_name)
                            ELSE TO_FILE('@AI_FUNCTIONS_PLAYGROUND.DEMO.SUPPLIER_DOCUMENTS_STAGE', file_name)
                        END AS doc
                    FROM selected_docs
                )
                SELECT 
                    stage_name,
                    file_name,
                    AI_CLASSIFY(
                        doc,
                        [
                            {{'label': 'Supplier Invoice', 'description': 'Bill from a vendor listing items, quantities, prices and payment terms'}},
                            {{'label': 'Annual Report', 'description': 'Yearly company report or 10-K with business overview and audited financials'}},
                            {{'label': 'Quarterly Earnings Release', 'description': 'Press release summarizing quarterly revenue, guidance and results'}},
                            {{'label': 'Contract', 'description': 'Legal agreement with terms, obligations and signatures'}}
                        ],
                        {{'task_description': 'Identify the business document type'}},
                        TRUE
                    ) AS result
                FROM docs
                ORDER BY stage_name, file_name
                """
                result, error = execute_query(query)
                if result:
                    display_rows = []
                    for row in result:
                        parsed = json.loads(row['RESULT']) if row['RESULT'] else {}
                        value = parsed.get('value') or {}
                        display_rows.append({
                            'Stage': row['STAGE_NAME'],
                            'File': row['FILE_NAME'],
                            'Document Type': ', '.join(value.get('labels', [])) or '—',
                            'Error': parsed.get('error') or ''
                        })
                    ok_count = sum(1 for r in display_rows if not r['Error'])
                    st.success(f"**✅ Classified {ok_count} of {len(display_rows)} documents**")
                    st.dataframe(display_rows, width="stretch")
                    st.code(query, language="sql")
                elif error:
                    st.error(f"Error: {error}")
    
    st.markdown("---")
    
    # Example 6: task_description + few-shot examples
    show_example_card(
        "Improve Accuracy with a Task Description and Few-Shot Examples",
        "Compare plain multi-label classification against the same labels guided by a <code>task_description</code> and labeled <code>examples</code> "
        "(input, labels, explanation) in the config object",
        6
    )
    
    st.markdown("""
    **Labels:** Refund Request · Health & Safety · Catering & Events · Praise · Business Inquiry · Order Problem  
    **Few-shot examples teach two edge cases:** a compliment that also asks for catering is *both* Praise and Catering & Events; 
    a cold or wrong order is an Order Problem — only a Refund Request if the customer explicitly asks for money back.
    """)
    
    if st.button("Compare Plain vs Guided", key="classify_fewshot_btn"):
        with st.spinner("Classifying all tickets twice..."):
            query = """
            SELECT 
                ticket_id,
                issue_description,
                AI_CLASSIFY(
                    issue_description,
                    ['Refund Request', 'Health & Safety', 'Catering & Events', 'Praise', 'Business Inquiry', 'Order Problem'],
                    {'output_mode': 'multi'}
                ):labels AS plain_labels,
                AI_CLASSIFY(
                    issue_description,
                    ['Refund Request', 'Health & Safety', 'Catering & Events', 'Praise', 'Business Inquiry', 'Order Problem'],
                    {
                        'task_description': 'Tag every topic in a food truck support ticket so it can be routed to the right teams',
                        'output_mode': 'multi',
                        'examples': [
                            {
                                'input': 'Your tacos were amazing! Can you cater our office party next Friday?',
                                'labels': ['Praise', 'Catering & Events'],
                                'explanation': 'The customer compliments the food and also requests catering, so both teams need to see it'
                            },
                            {
                                'input': 'My burrito arrived cold and was missing the salsa I ordered.',
                                'labels': ['Order Problem'],
                                'explanation': 'The order was wrong but the customer did not explicitly ask for money back, so it is not a refund request'
                            },
                            {
                                'input': 'I got sick after eating your fish tacos and want my money back.',
                                'labels': ['Health & Safety', 'Refund Request'],
                                'explanation': 'Illness is a health and safety issue and the customer explicitly asks for a refund'
                            }
                        ]
                    }
                ):labels AS guided_labels
            FROM AI_FUNCTIONS_PLAYGROUND.DEMO.SUPPORT_TICKETS
            ORDER BY ticket_id
            """
            result, error = execute_query(query)
            if result:
                display_rows = []
                changed = 0
                for row in result:
                    plain = json.loads(row['PLAIN_LABELS']) if row['PLAIN_LABELS'] else []
                    guided = json.loads(row['GUIDED_LABELS']) if row['GUIDED_LABELS'] else []
                    differs = sorted(plain) != sorted(guided)
                    changed += differs
                    display_rows.append({
                        'Ticket': row['TICKET_ID'],
                        'Plain': ', '.join(plain),
                        'Guided (task + few-shot)': ', '.join(guided),
                        'Changed': '🔄' if differs else '',
                        'Ticket Text': row['ISSUE_DESCRIPTION']
                    })
                st.success(f"**✅ Guidance changed the labels on {changed} of {len(result)} tickets**")
                st.dataframe(display_rows, width="stretch")
                st.caption("💡 Each description and example adds input tokens to every call. Need to prove the guided version is better? "
                           "Measure it against labeled data on the 🧪 Evaluate & Optimize page.")
                st.code(query, language="sql")
            elif error:
                st.error(f"Error: {error}")

# =============================================================================
# PAGE: AI_FILTER
# =============================================================================

def page_ai_filter():
    show_header()
    
    st.title("🎯 AI_FILTER")
    
    multimodal_badge = show_multimodal_support(text=True, images=True, documents=False, audio=False)
    st.markdown(f"""
    **AI_FILTER** returns True/False for yes-or-no questions about text or images.
    Perfect for filtering data in WHERE clauses using natural language.
    
    {multimodal_badge} &nbsp;&nbsp; 📖 [View Documentation](https://docs.snowflake.com/en/sql-reference/functions/ai_filter)
    
    **💰 Cost (Table 6a):**
    - **Text:** 1.39 credits per 1M tokens
    - **Images:** 1.20 credits per 1K images (estimated)
    
    [View pricing details](https://www.snowflake.com/legal-files/CreditConsumptionTable.pdf)
    """, unsafe_allow_html=True)
    
    # Example 1: Filter Reviews
    show_example_card(
        "Filter Reviews Using Natural Language",
        "Use AI_FILTER to find reviews matching specific criteria",
        1
    )
    
    # Pre-defined filter options that will return results
    review_filters = [
        "Does this review mention specific food items?",
        "Does this review express positive sentiment?",
        "Does this review mention the customer will return or recommend?",
        "Does this review mention price or value?",
        "Does this review mention wait time or service speed?"
    ]
    
    filter_question = st.selectbox("Select filter question:", review_filters)
    
    if st.button("Apply Filter", key="filter_reviews"):
        with st.spinner("Filtering reviews..."):
            escaped_question = escape_sql_string(filter_question)
            query = f"""
            SELECT 
                review_id,
                customer_name,
                food_truck_name,
                rating,
                review_text
            FROM AI_FUNCTIONS_PLAYGROUND.DEMO.CUSTOMER_REVIEWS
            WHERE AI_FILTER(CONCAT('{escaped_question}', review_text)) = TRUE
            """
            result, error = execute_query(query)
            if result and len(result) > 0:
                st.success(f"**✅ Found {len(result)} matching reviews:**")
                
                # Create display dataframe
                display_df = []
                for row in result:
                    display_df.append({
                        'Review ID': row['REVIEW_ID'],
                        'Customer': row['CUSTOMER_NAME'],
                        'Food Truck': row['FOOD_TRUCK_NAME'],
                        'Rating': '⭐' * row['RATING'],
                        'Review': row['REVIEW_TEXT']
                    })
                
                st.dataframe(display_df, width="stretch")
                st.code(query, language="sql")
            else:
                st.info("No reviews matched the filter criteria")
    
    st.markdown("---")
    
    # Example 2: Filter Support Tickets
    show_example_card(
        "Filter Support Tickets Using Natural Language",
        "Find tickets matching specific criteria or issues",
        2
    )
    
    ticket_filters = [
        "Does this mention food or menu items?",
        "Does this mention payment or pricing?",
        "Is this a complaint or negative feedback?",
        "Does this mention location or finding the truck?",
        "Is this positive feedback or a compliment?"
    ]
    
    selected_filter = st.selectbox("Select filter:", ticket_filters)
    
    if st.button("Filter Tickets", key="filter_tickets"):
        with st.spinner("Filtering tickets..."):
            escaped_filter = escape_sql_string(selected_filter)
            query = f"""
            SELECT 
                ticket_id,
                customer_name,
                urgency,
                status,
                issue_description
            FROM AI_FUNCTIONS_PLAYGROUND.DEMO.SUPPORT_TICKETS
            WHERE AI_FILTER(CONCAT('{escaped_filter}', issue_description)) = TRUE
            """
            result, error = execute_query(query)
            if result and len(result) > 0:
                st.success(f"**✅ Found {len(result)} matching tickets:**")
                
                # Create display dataframe
                display_df = []
                for row in result:
                    display_df.append({
                        'Ticket ID': row['TICKET_ID'],
                        'Customer': row['CUSTOMER_NAME'],
                        'Urgency': row['URGENCY'],
                        'Status': row['STATUS'],
                        'Issue': row['ISSUE_DESCRIPTION']
                    })
                
                st.dataframe(display_df, width="stretch")
                st.code(query, language="sql")
            else:
                st.info("No tickets matched the filter criteria")
    
    st.markdown("---")
    
    # Example 3: Filter Food Images
    show_example_card(
        "Filter Food Images by Visual Criteria",
        "Use AI_FILTER with DIRECTORY to find images matching specific visual characteristics",
        3
    )
    
    st.info("📸 **Working with Images:** Uses DIRECTORY() to scan all images in the stage and filter with natural language")
    
    # Pre-defined filter options
    filter_options = [
        "Does this image show a dish served in a bowl?",
        "Does this image contain meat?",
        "Is this a dessert or sweet item?",
        "Does this image show a wrapped or handheld food item?",
        "Does this food appear to have vegetables?"
    ]
    
    # Allow custom or predefined question
    filter_type = st.radio("Filter type:", ["Predefined", "Custom"], horizontal=True, key="filter_type")
    
    if filter_type == "Predefined":
        image_filter_question = st.selectbox("Select filter question:", filter_options, key="img_filter_q")
    else:
        image_filter_question = st.text_input("Enter your custom filter question:", 
                                               "Does this image show food with sauce?", 
                                               key="custom_filter_q")
    
    if st.button("Filter Images", key="filter_images"):
        with st.spinner("Scanning and filtering all images in stage..."):
            escaped_question = escape_sql_string(image_filter_question)
            
            # Use DIRECTORY syntax as provided by user
            query = f"""
            WITH pictures AS (
                SELECT
                    TO_FILE('@AI_FUNCTIONS_PLAYGROUND.DEMO.IMAGE_STAGE/' || RELATIVE_PATH) AS img,
                    RELATIVE_PATH as file_name
                FROM DIRECTORY('@AI_FUNCTIONS_PLAYGROUND.DEMO.IMAGE_STAGE')
            )
            SELECT
                file_name
            FROM pictures
            WHERE AI_FILTER('{escaped_question}', img)
            """
            
            result, error = execute_query(query)
            
            if result and len(result) > 0:
                st.success(f"**✅ Found {len(result)} matching images:**")
                
                # Display images in a grid (4 columns for smaller images)
                cols = st.columns(4)
                for idx, row in enumerate(result):
                    with cols[idx % 4]:
                        st.markdown(f"**{row['FILE_NAME']}**")
                        try:
                            if row['FILE_NAME']:
                                st.image(stage_file_bytes("IMAGE_STAGE", row['FILE_NAME']), width="stretch")
                            else:
                                st.info("📁 " + row['FILE_NAME'])
                        except Exception as e:
                            st.info("📁 " + row['FILE_NAME'])
                
                st.markdown("**🔍 SQL Query Used:**")
                st.code(query, language="sql")
                
            elif result:
                st.warning("❌ No images matched the filter criteria")
                st.markdown("**🔍 SQL Query Used:**")
                st.code(query, language="sql")
            elif error:
                st.error(f"Error: {error}")

# =============================================================================
# PAGE: AI_SIMILARITY
# =============================================================================

def page_ai_similarity():
    show_header()
    
    st.title("🔗 AI_SIMILARITY")
    
    multimodal_badge = show_multimodal_support(text=True, images=True, documents=False, audio=False)
    st.markdown(f"""
    **AI_SIMILARITY** calculates cosine similarity between two texts and images without explicitly creating embeddings.
    Perfect for finding similar content, duplicate detection, and recommendation systems.
    
    {multimodal_badge} &nbsp;&nbsp; 📖 [View Documentation](https://docs.snowflake.com/en/sql-reference/functions/ai_similarity)
    
    **💰 Cost:** Computed from embeddings (see AI_EMBED pricing in Table 6a)
    - Text embedding models: 0.03-0.07 credits per 1M tokens
    - Image embeddings: 0.004 credits per image
    
    [View pricing details](https://www.snowflake.com/legal-files/CreditConsumptionTable.pdf)
    """, unsafe_allow_html=True)
    
    # Example 1: Find Similar Reviews
    show_example_card(
        "Find Similar Customer Reviews",
        "Compare reviews to find similar customer experiences across entire dataset",
        1
    )
    
    result, _ = execute_query("SELECT review_id, customer_name, review_text FROM AI_FUNCTIONS_PLAYGROUND.DEMO.CUSTOMER_REVIEWS")
    if result:
        review_options = {f"{r['CUSTOMER_NAME']}: {r['REVIEW_TEXT'][:50]}...": r['REVIEW_TEXT'] 
                         for r in result}
        selected_review = st.selectbox("Select a reference review:", list(review_options.keys()))
        
        if st.button("Find Similar Reviews", key="similar_reviews"):
            with st.spinner("Calculating similarity across all reviews..."):
                reference_text = escape_sql_string(review_options[selected_review])
                query = f"""
                SELECT 
                    review_id,
                    customer_name,
                    food_truck_name,
                    rating,
                    AI_SIMILARITY(
                        '{reference_text}',
                        review_text
                    ) as similarity_score,
                    review_text
                FROM AI_FUNCTIONS_PLAYGROUND.DEMO.CUSTOMER_REVIEWS
                WHERE review_text != '{reference_text}'
                ORDER BY similarity_score DESC
                """
                result, error = execute_query(query)
                if result:
                    st.success(f"**✅ Found {len(result)} reviews ranked by similarity:**")
                    
                    st.markdown("**📝 Reference Review:**")
                    st.info(review_options[selected_review])
                    
                    st.markdown("**🔍 Similar Reviews:**")
                    
                    # Create display dataframe
                    display_df = []
                    for row in result:
                        display_df.append({
                            'Review ID': row['REVIEW_ID'],
                            'Similarity': f"{row['SIMILARITY_SCORE']:.4f}",
                            'Customer': row['CUSTOMER_NAME'],
                            'Food Truck': row['FOOD_TRUCK_NAME'],
                            'Rating': '⭐' * row['RATING'],
                            'Review': row['REVIEW_TEXT']
                        })
                    
                    st.dataframe(display_df, width="stretch")
                    st.code(query, language="sql")
    
    st.markdown("---")
    
    # Example 2: Duplicate Support Ticket Detection
    show_example_card(
        "Detect Duplicate Support Tickets",
        "Find similar support tickets to identify recurring issues across entire dataset",
        2
    )
    
    if st.button("Find Similar Tickets", key="similar_tickets"):
        with st.spinner("Analyzing all ticket pairs..."):
            query = """
            WITH ticket_pairs AS (
                SELECT 
                    t1.ticket_id as ticket1_id,
                    t1.customer_name as customer1,
                    t1.issue_description as issue1,
                    t2.ticket_id as ticket2_id,
                    t2.customer_name as customer2,
                    t2.issue_description as issue2,
                    AI_SIMILARITY(t1.issue_description, t2.issue_description) as similarity
                FROM AI_FUNCTIONS_PLAYGROUND.DEMO.SUPPORT_TICKETS t1
                JOIN AI_FUNCTIONS_PLAYGROUND.DEMO.SUPPORT_TICKETS t2 
                    ON t1.ticket_id < t2.ticket_id
            )
            SELECT 
                ticket1_id,
                customer1,
                ticket2_id,
                customer2,
                similarity,
                issue1,
                issue2
            FROM ticket_pairs
            WHERE similarity > 0.7
            ORDER BY similarity DESC
            """
            result, error = execute_query(query)
            if result:
                st.success(f"**✅ Found {len(result)} similar ticket pairs:**")
                for row in result:
                    with st.expander(f"Similarity: {row['SIMILARITY']:.3f} - Ticket #{row['TICKET1_ID']} & #{row['TICKET2_ID']}"):
                        col1, col2 = st.columns(2)
                        with col1:
                            st.markdown(f"**Ticket #{row['TICKET1_ID']} ({row['CUSTOMER1']})**")
                            st.write(row['ISSUE1'])
                        with col2:
                            st.markdown(f"**Ticket #{row['TICKET2_ID']} ({row['CUSTOMER2']})**")
                            st.write(row['ISSUE2'])
                st.code(query, language="sql")
    
    st.markdown("---")
    
    # Example 3: Find Similar Food Images
    show_example_card(
        "Find Similar Food Images",
        "Use visual similarity to find similar-looking menu items",
        3
    )
    
    st.info("📸 **Working with Images:** Compare food images to find visually similar items")
    
    # Get list of available images from stage
    images_query = "SELECT RELATIVE_PATH FROM DIRECTORY('@AI_FUNCTIONS_PLAYGROUND.DEMO.IMAGE_STAGE') ORDER BY RELATIVE_PATH"
    images_result, _ = execute_query(images_query)
    
    if images_result:
        available_images = [row['RELATIVE_PATH'] for row in images_result]
        reference_img = st.selectbox("Select reference image:", available_images, key="ref_img")
        
        # Display reference image thumbnail
        st.markdown("**🖼️ Reference Image:**")
        col1, col2, col3 = st.columns([1, 1, 1])
        with col1:
            st.write("")  # Spacer
        with col2:
            try:
                ref_bytes = stage_file_bytes("IMAGE_STAGE", reference_img)
                if ref_bytes:
                    st.image(ref_bytes, caption=f"Reference: {reference_img}", width="stretch")
                else:
                    st.info(f"📁 {reference_img}")
            except Exception as e:
                st.info(f"📁 {reference_img}")
        with col3:
            st.write("")  # Spacer
        
        if st.button("Find Similar Images", key="similar_images"):
            with st.spinner("Analyzing images..."):
                query = f"""
                WITH all_images AS (
                    SELECT
                        RELATIVE_PATH as file_name,
                        TO_FILE('@AI_FUNCTIONS_PLAYGROUND.DEMO.IMAGE_STAGE/' || RELATIVE_PATH) AS img
                    FROM DIRECTORY('@AI_FUNCTIONS_PLAYGROUND.DEMO.IMAGE_STAGE')
                    WHERE RELATIVE_PATH != '{reference_img}'
                )
                SELECT 
                    file_name,
                    AI_SIMILARITY(
                        TO_FILE('@AI_FUNCTIONS_PLAYGROUND.DEMO.IMAGE_STAGE/{reference_img}'),
                        img
                    ) as similarity_score
                FROM all_images
                ORDER BY similarity_score DESC
                LIMIT 3
                """
                result, error = execute_query(query)
                
                if result and len(result) > 0:
                    st.success(f"**🎯 Top 3 most similar images to {reference_img}:**")
                    
                    # Display top 3 in columns with thumbnails
                    col_spacer1, col1, col2, col3, col_spacer2 = st.columns([0.5, 1, 1, 1, 0.5])
                    cols = [col1, col2, col3]
                    for i, row in enumerate(result):
                        with cols[i]:
                            st.markdown(f"**#{i+1}: Similarity {row['SIMILARITY_SCORE']:.4f}**")
                            try:
                                if row['FILE_NAME']:
                                    st.image(stage_file_bytes("IMAGE_STAGE", row['FILE_NAME']), caption=row['FILE_NAME'], width="stretch")
                                else:
                                    st.info(f"📁 {row['FILE_NAME']}")
                            except Exception as e:
                                st.info(f"📁 {row['FILE_NAME']}")
                    
                    st.code(query, language="sql")
                elif error:
                    st.error(f"Error: {error}")
    
    st.markdown("---")
    
    # Example 4: Custom Text Similarity Comparison
    show_example_card(
        "Custom Text Similarity Comparison",
        "Compare any two texts to see how similar they are",
        4
    )
    
    text1 = st.text_area("Text 1:", "The food was cold and tasted terrible. Very disappointed.")
    text2 = st.text_area("Text 2:", "My meal arrived cold and the taste was awful. Won't return.")
    
    if st.button("Calculate Similarity", key="custom_similarity"):
        with st.spinner("Calculating..."):
            escaped_text1 = escape_sql_string(text1)
            escaped_text2 = escape_sql_string(text2)
            query = f"""
            SELECT AI_SIMILARITY(
                '{escaped_text1}',
                '{escaped_text2}'
            ) as similarity_score
            """
            result, error = execute_query(query)
            if result:
                score = result[0]['SIMILARITY_SCORE']
                st.metric("Similarity Score", f"{score:.4f}")
                
                if score > 0.8:
                    st.success("✅ Very similar texts!")
                elif score > 0.6:
                    st.info("🔵 Moderately similar texts")
                elif score > 0.4:
                    st.warning("⚠️ Somewhat similar texts")
                else:
                    st.error("❌ Very different texts")
                
                st.code(query, language="sql")

# =============================================================================
# PAGE: AI_EMBED
# =============================================================================

TEXT_EMBED_MODELS = [
    "snowflake-arctic-embed-l-v2.0",
    "snowflake-arctic-embed-l-v2.0-8k",
    "snowflake-arctic-embed-m-v1.5",
    "multilingual-e5-large",
    "voyage-multilingual-2",
    "nv-embed-qa-4",
    "e5-base-v2"
]

def page_ai_embed():
    show_header()
    
    st.title("🧭 AI_EMBED")
    
    multimodal_badge = show_multimodal_support(text=True, images=True, documents=False, audio=False)
    st.markdown(f"""
    **AI_EMBED** turns text or an image into a vector. Store the vectors in a `VECTOR` column and rank with 
    `VECTOR_COSINE_SIMILARITY` for semantic search, recommendations, and clustering.
    
    {multimodal_badge} &nbsp;&nbsp; 📖 [AI_EMBED](https://docs.snowflake.com/en/sql-reference/functions/ai_embed) · 
    [Multimodal guide](https://docs.snowflake.com/en/user-guide/snowflake-cortex/ai-multimodal)
    
    **💰 Cost:** Embedding models are billed per token (text) or per image, and rates differ by model (Table 6a).  
    [View pricing details](https://www.snowflake.com/legal-files/CreditConsumptionTable.pdf)
    """, unsafe_allow_html=True)
    
    st.info("💡 **AI_SIMILARITY vs. embeddings:** AI_SIMILARITY compares two inputs on the fly. Embedding functions let you compute "
            "vectors once, store them, and search millions of rows with a single vector comparison.")
    
    # Available embedding models
    st.markdown("### 🧠 Available Embedding Models")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        **Text Embedding Models (1024 dimensions):**
        - `snowflake-arctic-embed-l-v2.0`
        - `snowflake-arctic-embed-l-v2.0-8k`
        - `nv-embed-qa-4`
        - `multilingual-e5-large`
        - `voyage-multilingual-2`
        
        **Text Embedding Models (768 dimensions):**
        - `snowflake-arctic-embed-m-v1.5`
        - `snowflake-arctic-embed-m`
        - `e5-base-v2`
        """)
    
    with col2:
        st.markdown("""
        **Image Embedding Model:**
        - `voyage-multimodal-3` (1024 dimensions; embeds text into the same space)
        
        **Model Selection Tips:**
        - Use `snowflake-arctic-embed-l-v2.0` for best quality
        - Use `e5-base-v2` for fastest/cheapest embeddings
        - Use `voyage-multilingual-2` for multilingual text
        - Use `voyage-multimodal-3` for images
        """)
    
    st.markdown("---")
    
    # Example 1: Generate Text Embeddings
    show_example_card(
        "Generate Text Embeddings",
        "Create vector embeddings for text that capture semantic meaning",
        1
    )
    
    gen_model = st.selectbox("Select embedding model:", TEXT_EMBED_MODELS, key="embed_model")
    
    sample_text = st.text_area(
        "Enter text to embed:",
        "The Tasty Bytes food truck serves delicious gourmet burgers with fresh ingredients and unique flavor combinations.",
        key="embed_text"
    )
    
    if st.button("Generate Embedding", key="gen_embed"):
        with st.spinner("Generating embedding..."):
            query = f"""
            WITH e AS (
                SELECT AI_EMBED('{gen_model}', '{escape_sql_string(sample_text)}') AS embedding
            )
            SELECT 
                embedding,
                VECTOR_INNER_PRODUCT(embedding, embedding) AS self_similarity
            FROM e
            """
            result, error = execute_query(query)
            if result:
                embedding = result[0]['EMBEDDING']
                st.success("**✅ Embedding generated successfully!**")
                
                col1, col2 = st.columns([2, 1])
                with col1:
                    st.markdown("**📐 Embedding Vector (truncated):**")
                    st.code(str(embedding)[:200] + "...", language="text")
                with col2:
                    st.metric("Self-Similarity", f"{result[0]['SELF_SIMILARITY']:.4f}")
                    st.caption("Should be ~1.0 (normalized)")
                
                st.code(query, language="sql")
            elif error:
                st.error(f"Error: {error}")
    
    st.markdown("---")
    
    # Example 2: Compare Embeddings for Menu Items
    show_example_card(
        "Semantic Search with Menu Items",
        "Find menu items semantically similar to a search query using embeddings",
        2
    )
    
    search_query = st.text_input("Enter search query:", "spicy Asian noodles", key="menu_search")
    
    if st.button("Search Menu Items", key="search_menu"):
        with st.spinner("Searching menu items..."):
            query = f"""
            WITH q AS (
                SELECT AI_EMBED('snowflake-arctic-embed-m-v1.5', '{escape_sql_string(search_query)}') AS query_vec
            )
            SELECT 
                m.item_name,
                m.description_english,
                m.price,
                m.category,
                VECTOR_COSINE_SIMILARITY(
                    AI_EMBED('snowflake-arctic-embed-m-v1.5', m.description_english),
                    q.query_vec
                ) AS similarity_score
            FROM AI_FUNCTIONS_PLAYGROUND.DEMO.MENU_ITEMS m, q
            ORDER BY similarity_score DESC
            LIMIT 10
            """
            result, error = execute_query(query)
            if result:
                st.success(f"**✅ Found {len(result)} matching menu items:**")
                
                display_df = []
                for row in result:
                    display_df.append({
                        'Item': row['ITEM_NAME'],
                        'Category': row['CATEGORY'],
                        'Similarity': f"{row['SIMILARITY_SCORE']:.4f}",
                        'Price': f"${row['PRICE']:.2f}",
                        'Description': row['DESCRIPTION_ENGLISH']
                    })
                
                st.dataframe(display_df, width="stretch")
                st.code(query, language="sql")
            elif error:
                st.error(f"Error: {error}")
    
    st.markdown("---")
    
    # Example 3: Image Embeddings
    show_example_card(
        "Generate Image Embeddings",
        "Create vector embeddings from food images for visual similarity search",
        3
    )
    
    st.info("📸 **Image Embeddings:** Using `voyage-multimodal-3` model to embed food images from the stage")
    
    images_result, images_error = execute_query(
        "SELECT RELATIVE_PATH FROM DIRECTORY('@AI_FUNCTIONS_PLAYGROUND.DEMO.IMAGE_STAGE') ORDER BY RELATIVE_PATH")
    
    if images_result:
        available_images = [row['RELATIVE_PATH'] for row in images_result]
        selected_image = st.selectbox("Select an image:", available_images, key="embed_image")
        
        col1, col2 = st.columns([1, 2])
        with col1:
            image_bytes = stage_file_bytes("IMAGE_STAGE", selected_image)
            if image_bytes:
                st.image(image_bytes, caption=selected_image, width=200)
        
        with col2:
            if st.button("Generate Image Embedding", key="gen_img_embed"):
                with st.spinner("Generating image embedding..."):
                    query = f"""
                    SELECT 
                        AI_EMBED('voyage-multimodal-3', 
                            TO_FILE('@AI_FUNCTIONS_PLAYGROUND.DEMO.IMAGE_STAGE', '{escape_sql_string(selected_image)}')
                        ) as embedding
                    """
                    result, error = execute_query(query)
                    if result:
                        st.success("**✅ Image embedding generated!**")
                        st.markdown("**📐 Embedding Vector (truncated):**")
                        st.code(str(result[0]['EMBEDDING'])[:200] + "...", language="text")
                        st.code(query, language="sql")
                    elif error:
                        st.error(f"Error: {error}")
    elif images_error:
        st.error(f"Couldn't list IMAGE_STAGE: {images_error}")
    else:
        st.warning("⚠️ No images found in IMAGE_STAGE.")
    
    st.markdown("---")
    
    # Example 4: Store Embeddings in a Table
    show_example_card(
        "Store Embeddings for Production Use",
        "Create a table with pre-computed embeddings for efficient similarity search",
        4
    )
    
    st.markdown("""
    **💡 Best Practice:** Pre-compute and store embeddings in a table with a VECTOR column for efficient similarity search.
    This avoids recomputing embeddings on every query, saving both time and credits.
    """)
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("Step 1: Create Embeddings Table", key="create_embed_table"):
            with st.spinner("Creating embeddings table and populating with menu item embeddings..."):
                create_query = """
                CREATE OR REPLACE TABLE AI_FUNCTIONS_PLAYGROUND.DEMO.MENU_EMBEDDINGS (
                    menu_id INT,
                    item_name VARCHAR,
                    description_english VARCHAR,
                    embedding VECTOR(FLOAT, 768)
                )
                """
                result, error = execute_query(create_query)
                if error:
                    st.error(f"Error creating table: {error}")
                else:
                    st.success("**✅ Table created!**")
                    st.code(create_query, language="sql")
                    
                    insert_query = """
                    INSERT INTO AI_FUNCTIONS_PLAYGROUND.DEMO.MENU_EMBEDDINGS
                    SELECT 
                        menu_id,
                        item_name,
                        description_english,
                        AI_EMBED('snowflake-arctic-embed-m-v1.5', description_english)
                    FROM AI_FUNCTIONS_PLAYGROUND.DEMO.MENU_ITEMS
                    """
                    result, error = execute_query(insert_query)
                    if error:
                        st.error(f"Error inserting embeddings: {error}")
                    else:
                        count_result, _ = execute_query("SELECT COUNT(*) as cnt FROM AI_FUNCTIONS_PLAYGROUND.DEMO.MENU_EMBEDDINGS")
                        if count_result:
                            st.success(f"**✅ Inserted {count_result[0]['CNT']} embeddings!**")
                        st.code(insert_query, language="sql")
    
    with col2:
        embed_search_query = st.text_input("Search query for stored embeddings:", "spicy food", key="embed_table_search")
        
        if st.button("Step 2: Search Using Stored Embeddings", key="search_embed_table"):
            with st.spinner("Searching using pre-computed embeddings..."):
                search_query = f"""
                SELECT 
                    item_name,
                    description_english,
                    VECTOR_COSINE_SIMILARITY(
                        embedding,
                        AI_EMBED('snowflake-arctic-embed-m-v1.5', '{escape_sql_string(embed_search_query)}')
                    ) as similarity
                FROM AI_FUNCTIONS_PLAYGROUND.DEMO.MENU_EMBEDDINGS
                ORDER BY similarity DESC
                LIMIT 5
                """
                result, error = execute_query(search_query)
                if result:
                    st.success(f"**✅ Found {len(result)} matching items:**")
                    
                    display_df = []
                    for row in result:
                        display_df.append({
                            'Item': row['ITEM_NAME'],
                            'Similarity': f"{row['SIMILARITY']:.4f}",
                            'Description': row['DESCRIPTION_ENGLISH']
                        })
                    
                    st.dataframe(display_df, width="stretch")
                    st.code(search_query, language="sql")
                elif error:
                    st.error(f"Error: {error}")
                    st.info("💡 **Tip:** Run Step 1 first to create the embeddings table.")
    
    st.markdown("---")
    
    # Example 5: Semantic text search
    show_example_card(
        "Semantic Search over Customer Reviews",
        "Embed a natural-language query and every review with the same model, then rank by cosine similarity &mdash; "
        "matches on meaning, not keywords",
        5
    )
    
    col1, col2 = st.columns([2, 1])
    with col1:
        text_query = st.text_input("Search reviews for:", "slow service and long wait", key="embed_text_query")
    with col2:
        text_model = st.selectbox("Embedding model:", TEXT_EMBED_MODELS, key="embed_text_model")
    
    if st.button("Search Reviews", key="embed_text_btn"):
        with st.spinner("Embedding query and reviews..."):
            query = f"""
            WITH q AS (
                SELECT AI_EMBED('{text_model}', '{escape_sql_string(text_query)}') AS query_vec
            )
            SELECT 
                r.customer_name,
                r.food_truck_name,
                r.rating,
                ROUND(VECTOR_COSINE_SIMILARITY(AI_EMBED('{text_model}', r.review_text), q.query_vec), 4) AS similarity,
                r.review_text
            FROM AI_FUNCTIONS_PLAYGROUND.DEMO.CUSTOMER_REVIEWS r, q
            ORDER BY similarity DESC
            LIMIT 5
            """
            result, error = execute_query(query)
            if result:
                st.success(f"**✅ Top {len(result)} reviews for \"{text_query}\":**")
                st.dataframe(result, width="stretch")
                st.code(query, language="sql")
            elif error:
                st.error(f"Error: {error}")
    
    st.markdown("---")
    
    # Example 6: Text-to-image search with AI_EMBED
    show_example_card(
        "Search Food Photos by Description",
        "<code>voyage-multimodal-3</code> embeds images and text into the same space, so a text query can rank photos in a stage",
        6
    )
    
    image_query = st.text_input("Describe the dish you're looking for:", "something sweet and cold", key="embed_image_query")
    
    if st.button("Search Photos", key="embed_image_btn"):
        with st.spinner("Embedding photos and query..."):
            query = f"""
            WITH q AS (
                SELECT AI_EMBED('voyage-multimodal-3', '{escape_sql_string(image_query)}') AS query_vec
            )
            SELECT 
                relative_path AS file_name,
                ROUND(VECTOR_COSINE_SIMILARITY(
                    AI_EMBED('voyage-multimodal-3', TO_FILE('@AI_FUNCTIONS_PLAYGROUND.DEMO.IMAGE_STAGE', relative_path)),
                    q.query_vec), 4) AS similarity
            FROM DIRECTORY(@AI_FUNCTIONS_PLAYGROUND.DEMO.IMAGE_STAGE), q
            ORDER BY similarity DESC
            LIMIT 3
            """
            result, error = execute_query(query)
            if result:
                st.success(f"**✅ Best matches for \"{image_query}\":**")
                cols = st.columns(len(result))
                for col, row in zip(cols, result):
                    with col:
                        image_bytes = stage_file_bytes("IMAGE_STAGE", row['FILE_NAME'])
                        if image_bytes:
                            st.image(image_bytes, width="stretch")
                        st.markdown(f"**{row['FILE_NAME']}**")
                        st.caption(f"Similarity {row['SIMILARITY']}")
                st.code(query, language="sql")
            elif error:
                st.error(f"Error: {error}")
    
    st.markdown("---")
    
    st.markdown("""
    ### 📊 Use Cases for Embeddings
    
    | Use Case | Description |
    |----------|-------------|
    | **Semantic Search** | Find items by meaning, not keywords |
    | **Duplicate Detection** | Find similar content across datasets |
    | **Clustering** | Group similar items together |
    | **Classification** | Use embeddings as features for ML models |
    | **Recommendation** | Suggest similar products or content |
    | **Anomaly Detection** | Find outliers in embedded space |
    """)

# =============================================================================
# PAGE: AI_REDACT
# =============================================================================

def page_ai_redact():
    show_header()
    
    st.title("🛡️ AI_REDACT")
    
    multimodal_badge = show_multimodal_support(text=True, images=False, documents=False, audio=False)
    st.markdown(f"""
    **AI_REDACT** redacts personally identifiable information (PII) from unstructured text data.
    Perfect for data privacy compliance, anonymization, and secure data sharing.
    
    {multimodal_badge} &nbsp;&nbsp; 📖 [View Documentation](https://docs.snowflake.com/en/sql-reference/functions/ai_redact)
    
    **💰 Cost:** 0.63 credits per 1M tokens (Table 6a)  
    [View pricing details](https://www.snowflake.com/legal-files/CreditConsumptionTable.pdf)
    
    **🔍 Detected PII Categories:**  
    NAME, EMAIL, PHONE_NUMBER, DATE_OF_BIRTH, GENDER, AGE, ADDRESS, NATIONAL_ID, PASSPORT, TAX_IDENTIFIER, PAYMENT_CARD_DATA, DRIVERS_LICENSE, IP_ADDRESS
    """, unsafe_allow_html=True)
    
    # Example 1: Redact All PII from Support Tickets
    show_example_card(
        "Redact All PII from Support Tickets",
        "Automatically redact all types of PII from customer support communications",
        1
    )
    
    if st.button("Redact All PII", key="redact_all"):
        with st.spinner("Redacting PII from support tickets..."):
            query = """
            SELECT 
                ticket_id,
                customer_name,
                food_truck_name,
                issue_description as original_text,
                AI_REDACT(issue_description)::STRING as redacted_text
            FROM AI_FUNCTIONS_PLAYGROUND.DEMO.SUPPORT_TICKETS_PII
            LIMIT 5
            """
            result, error = execute_query(query)
            if result:
                st.success(f"**✅ Redacted PII from {len(result)} support tickets:**")
                
                for row in result:
                    with st.expander(f"Ticket #{row['TICKET_ID']} - {row['CUSTOMER_NAME']} ({row['FOOD_TRUCK_NAME']})"):
                        col1, col2 = st.columns(2)
                        with col1:
                            st.markdown("**Original:**")
                            st.write(row['ORIGINAL_TEXT'])
                        with col2:
                            st.markdown("**Redacted:**")
                            st.write(row['REDACTED_TEXT'])
                
                st.code(query, language="sql")
            elif error:
                st.error(f"Error: {error}")
    
    st.markdown("---")
    
    # Example 2: Redact Specific PII Categories
    show_example_card(
        "Redact Specific PII Categories",
        "Choose which types of PII to redact using category filters",
        2
    )
    
    st.info("Select specific PII categories to redact while preserving other information")
    
    # Multi-select for PII categories
    pii_categories = st.multiselect(
        "Select PII categories to redact:",
        ["NAME", "EMAIL", "PHONE_NUMBER", "DATE_OF_BIRTH", "GENDER", "AGE", "ADDRESS", "NATIONAL_ID", "PASSPORT", "TAX_IDENTIFIER", "PAYMENT_CARD_DATA", "DRIVERS_LICENSE", "IP_ADDRESS"],
        default=["NAME", "EMAIL"],
        key="pii_categories"
    )
    
    if st.button("Redact Selected Categories", key="redact_specific"):
        if pii_categories:
            with st.spinner(f"Redacting {', '.join(pii_categories)} from support tickets..."):
                categories_array = str(pii_categories).replace("'", "''")
                query = f"""
                SELECT 
                    ticket_id,
                    customer_name,
                    food_truck_name,
                    issue_description as original_text,
                    AI_REDACT(issue_description, {pii_categories})::STRING as redacted_text
                FROM AI_FUNCTIONS_PLAYGROUND.DEMO.SUPPORT_TICKETS_PII
                LIMIT 5
                """
                result, error = execute_query(query)
                if result:
                    st.success(f"**✅ Redacted {', '.join(pii_categories)} from {len(result)} support tickets:**")
                    
                    for row in result:
                        with st.expander(f"Ticket #{row['TICKET_ID']} - {row['CUSTOMER_NAME']} ({row['FOOD_TRUCK_NAME']})"):
                            col1, col2 = st.columns(2)
                            with col1:
                                st.markdown("**Original:**")
                                st.write(row['ORIGINAL_TEXT'])
                            with col2:
                                st.markdown("**Redacted:**")
                                st.write(row['REDACTED_TEXT'])
                    
                    st.code(query, language="sql")
                elif error:
                    st.error(f"Error: {error}")
        else:
            st.warning("Please select at least one PII category to redact")
    
    st.markdown("---")
    
    # Example 3: Custom Text Redaction
    show_example_card(
        "Custom Text Redaction",
        "Test AI_REDACT on your own text",
        3
    )
    
    custom_text = st.text_area(
        "Enter text containing PII:",
        "My name is John Smith and my email is john.smith@example.com. You can reach me at 555-123-4567. My SSN is 123-45-6789.",
        height=100
    )
    
    col1, col2 = st.columns(2)
    with col1:
        redact_all_categories = st.checkbox("Redact all PII categories", value=True, key="custom_redact_all")
    
    with col2:
        if not redact_all_categories:
            custom_categories = st.multiselect(
                "Select categories:",
                ["NAME", "EMAIL", "PHONE_NUMBER", "NATIONAL_ID"],
                default=["EMAIL"],
                key="custom_categories"
            )
    
    if st.button("Redact Custom Text", key="redact_custom"):
        with st.spinner("Redacting PII..."):
            escaped_text = escape_sql_string(custom_text)
            
            if redact_all_categories:
                query = f"""
                SELECT AI_REDACT('{escaped_text}')::STRING as redacted_text
                """
            else:
                query = f"""
                SELECT AI_REDACT('{escaped_text}', {custom_categories})::STRING as redacted_text
                """
            
            result, error = execute_query(query)
            if result:
                st.success("**Redaction Result:**")
                col1, col2 = st.columns(2)
                with col1:
                    st.markdown("**Original:**")
                    st.info(custom_text)
                with col2:
                    st.markdown("**Redacted:**")
                    st.success(result[0]['REDACTED_TEXT'])
                
                st.code(query, language="sql")
            elif error:
                st.error(f"Error: {error}")
    
    st.markdown("---")
    
    st.markdown("""
    ### 🎯 Key Use Cases
    
    1. **Data Privacy Compliance**: Redact PII before sharing data with partners or analysts
    2. **Secure Analytics**: Anonymize customer data for ML training or testing
    3. **Audit & Logging**: Remove sensitive information from logs and audit trails
    4. **Public Datasets**: Create shareable datasets without exposing personal information
    5. **Cross-Border Data**: Redact PII to comply with regional data protection laws
    
    ### 📋 Supported PII Categories
    
    AI_REDACT automatically detects and redacts:
    - **NAME**: Person names (also identifies FIRST_NAME, MIDDLE_NAME, LAST_NAME)
    - **EMAIL**: Email addresses
    - **PHONE_NUMBER**: Phone numbers in various formats
    - **DATE_OF_BIRTH**: Birth dates
    - **GENDER**: Gender identifiers (MALE, FEMALE, NONBINARY)
    - **AGE**: Age values
    - **ADDRESS**: Physical addresses (includes STREET_ADDRESS, POSTAL_CODE, CITY, etc.)
    - **NATIONAL_ID**: National ID numbers (US Social Security Numbers)
    - **PASSPORT**: Passport numbers (US, UK, CA)
    - **TAX_IDENTIFIER**: Tax identification numbers (ITNs)
    - **PAYMENT_CARD_DATA**: Payment card information (includes PAYMENT_CARD_NUMBER, EXPIRATION_DATE, CVV)
    - **DRIVERS_LICENSE**: Driver's license numbers (US, UK, CA)
    - **IP_ADDRESS**: IP addresses
    
    ### 💡 Pro Tips
    
    - Use category-specific redaction when you need to preserve some types of information
    - Combine with other AI Functions for advanced workflows (e.g., sentiment analysis on redacted text)
    - Consider using AI_REDACT as part of your ETL pipeline for automatic PII removal
    """)

# =============================================================================
# PAGE: AI_TRANSCRIBE
# =============================================================================

def page_ai_transcribe():
    show_header()
    
    st.title("🎙️ AI_TRANSCRIBE")
    
    multimodal_badge = show_multimodal_support(text=False, images=False, documents=False, audio=True)
    st.markdown(f"""
    **AI_TRANSCRIBE** converts audio and video files to text with timestamps and speaker identification.
    Supports 31 languages and processes files up to 2 hours long.
    
    {multimodal_badge} &nbsp;&nbsp; 📖 [View Documentation](https://docs.snowflake.com/en/sql-reference/functions/ai_transcribe)
    
    **💰 Cost:** 1.30 credits per 1M tokens (Table 6a)  
    [View pricing details](https://www.snowflake.com/legal-files/CreditConsumptionTable.pdf)
    """, unsafe_allow_html=True)
    
    # Available audio files
    audio_files = {
        "call_001_order_issue.wav": "Order Issue - Customer reporting wrong items received",
        "call_002_food_quality.wav": "Food Quality - Complaint about cold food",
        "call_003_allergy_concern.wav": "Allergy Concern - Customer asking about ingredients",
        "call_004_location_issue.wav": "Location Issue - Truck not at expected location",
        "call_005_payment_error.wav": "Payment Error - Billing problem",
        "call_006_positive_feedback.wav": "Positive Feedback - Customer compliment",
        "call_007_catering_inquiry.wav": "Catering Inquiry - Event catering question",
        "call_008_delivery_delay.wav": "Delivery Delay - Order running late",
        "call_009_menu_question.wav": "Menu Question - Asking about ingredients",
        "call_010_refund_request.wav": "Refund Request - Customer requesting refund"
    }
    
    # Example 1: Basic Transcription with Audio Player
    show_example_card(
        "Transcribe Customer Service Call",
        "Convert audio to text and listen to the recording",
        1
    )
    
    selected_audio = st.selectbox(
        "Select a call recording:",
        list(audio_files.keys()),
        format_func=lambda x: f"{x.replace('.wav', '').replace('call_', 'Call #').replace('_', ' ').title()} - {audio_files[x]}"
    )
    
    st.info(f"📞 **Selected Call:** {audio_files[selected_audio]}")
    
    # Audio player - bytes read through the session play inside Snowsight
    audio_bytes = stage_file_bytes("AUDIO_STAGE", selected_audio)
    if audio_bytes:
        st.audio(audio_bytes, format='audio/wav')
    else:
        st.caption("🎵 Audio player unavailable")
    
    if st.button("Transcribe Audio", key="transcribe_basic"):
        with st.spinner("Transcribing audio..."):
            query = f"""
            SELECT 
                '{selected_audio}' as audio_file,
                AI_TRANSCRIBE(
                    TO_FILE('@AI_FUNCTIONS_PLAYGROUND.DEMO.AUDIO_STAGE/{selected_audio}')
                ) as transcription
            """
            result, error = execute_query(query)
            if result:
                transcription_data = json.loads(result[0]['TRANSCRIPTION'])
                st.success("**Transcription Complete!**")
                st.markdown("**Transcribed Text:**")
                st.info(transcription_data.get('text', 'No text found'))
                st.caption(f"Language: {transcription_data.get('language', 'unknown').upper()}")
                st.code(query, language="sql")
            elif error:
                st.error(f"Error: {error}")
    
    st.markdown("---")
    
    # Example 2: Transcription + Sentiment Analysis
    show_example_card(
        "Post-Processing: Transcribe + Sentiment Analysis",
        "Transcribe call and immediately analyze sentiment",
        2
    )
    
    selected_audio2 = st.selectbox(
        "Select a call recording:",
        list(audio_files.keys()),
        format_func=lambda x: f"{x.replace('.wav', '').replace('call_', 'Call #').replace('_', ' ').title()}",
        key="audio2"
    )
    
    if st.button("Transcribe & Analyze Sentiment", key="transcribe_sentiment"):
        with st.spinner("Transcribing and analyzing..."):
            query = f"""
            WITH transcription AS (
                SELECT 
                    '{selected_audio2}' as audio_file,
                    AI_TRANSCRIBE(
                        TO_FILE('@AI_FUNCTIONS_PLAYGROUND.DEMO.AUDIO_STAGE/{selected_audio2}')
                    ) as transcript_json
            )
            SELECT 
                audio_file,
                transcript_json:text::STRING as transcribed_text,
                SNOWFLAKE.CORTEX.SENTIMENT(transcript_json:text::STRING) as sentiment_score,
                CASE 
                    WHEN SNOWFLAKE.CORTEX.SENTIMENT(transcript_json:text::STRING) > 0.3 THEN 'Positive 😊'
                    WHEN SNOWFLAKE.CORTEX.SENTIMENT(transcript_json:text::STRING) < -0.3 THEN 'Negative 😟'
                    ELSE 'Neutral 😐'
                END as sentiment_category
            FROM transcription
            """
            result, error = execute_query(query)
            if result:
                st.success("**Analysis Complete!**")
                st.markdown("**Transcribed Text:**")
                st.write(result[0]['TRANSCRIBED_TEXT'])
                
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Sentiment Score", f"{result[0]['SENTIMENT_SCORE']:.3f}")
                with col2:
                    st.metric("Category", result[0]['SENTIMENT_CATEGORY'])
                
                st.code(query, language="sql")
            elif error:
                st.error(f"Error: {error}")
    
    st.markdown("---")
    
    # Example 3: Transcription + AI_COMPLETE Response
    show_example_card(
        "Post-Processing: Transcribe + Generate Response",
        "Transcribe call and generate an appropriate customer service response",
        3
    )
    
    col1, col2 = st.columns([3, 1])
    with col1:
        selected_audio3 = st.selectbox(
            "Select a call recording:",
            list(audio_files.keys()),
            format_func=lambda x: f"{x.replace('.wav', '').replace('call_', 'Call #').replace('_', ' ').title()}",
            key="audio3"
        )
    with col2:
        model_ex3_transcribe = st.selectbox("Model:", AI_COMPLETE_MODELS, key="model_transcribe_ex3")
    
    if st.button("Transcribe & Generate Response", key="transcribe_complete"):
        with st.spinner("Transcribing and generating response..."):
            query = f"""
            WITH transcription AS (
                SELECT 
                    AI_TRANSCRIBE(
                        TO_FILE('@AI_FUNCTIONS_PLAYGROUND.DEMO.AUDIO_STAGE/{selected_audio3}')
                    ) as transcript_json
            )
            SELECT 
                transcript_json:text::STRING as transcribed_text,
                AI_COMPLETE(
                    '{model_ex3_transcribe}',
                    'You are a professional customer service agent for Tasty Bytes food trucks. Based on this transcribed customer call, write a brief, empathetic response addressing their concerns: ' || transcript_json:text::STRING,
                    {{'temperature': 0.5}}
                )::STRING as suggested_response
            FROM transcription
            """
            result, error = execute_query(query)
            if result:
                st.success("**Response Generated!**")
                
                with st.expander("📝 View Transcription"):
                    st.write(result[0]['TRANSCRIBED_TEXT'])
                
                st.markdown("**💬 Suggested Response:**")
                show_model_text(result[0]['SUGGESTED_RESPONSE'])
                
                st.code(query, language="sql")
            elif error:
                st.error(f"Error: {error}")
    
    st.markdown("---")
    
    # Example 4: Comprehensive Call Analysis Dashboard
    show_example_card(
        "Comprehensive Call Analysis Dashboard",
        "Batch process calls with transcription, summary, sentiment, and action recommendations",
        4
    )
    
    st.info("🎯 **Complete Analysis Pipeline:** Transcribe → Summarize → Analyze Sentiment → Generate Actions")
    
    # Select number of calls and model
    col1, col2 = st.columns([3, 1])
    with col1:
        num_calls = st.slider("Number of calls to analyze:", min_value=2, max_value=5, value=3, key="num_calls_dashboard")
    with col2:
        model_ex4_transcribe = st.selectbox("Model:", AI_COMPLETE_MODELS, key="model_transcribe_ex4")
    
    if st.button("Analyze Calls", key="analyze_calls_dashboard"):
        with st.spinner(f"Processing {num_calls} call recordings..."):
            # Get subset of audio files
            audio_list = list(audio_files.keys())[:num_calls]
            
            # Build comprehensive analysis query
            union_parts = []
            for audio in audio_list:
                union_parts.append(f"""
                SELECT 
                    '{audio}' as filename,
                    '{audio_files[audio]}' as call_type,
                    AI_TRANSCRIBE(TO_FILE('@AI_FUNCTIONS_PLAYGROUND.DEMO.AUDIO_STAGE/{audio}')) as transcript_json
                """)
            
            union_query = " UNION ALL ".join(union_parts)
            
            query = f"""
            WITH transcriptions AS (
                {union_query}
            ),
            analyzed_calls AS (
                SELECT 
                    filename,
                    call_type,
                    transcript_json:text::STRING as transcribed_text,
                    AI_COMPLETE(
                        '{model_ex4_transcribe}',
                        'Summarize this customer service call in 2-3 sentences: ' || transcript_json:text::STRING,
                        {{'temperature': 0.3}}
                    )::STRING as call_summary,
                    SNOWFLAKE.CORTEX.SENTIMENT(transcript_json:text::STRING) as sentiment_score,
                    CASE 
                        WHEN SNOWFLAKE.CORTEX.SENTIMENT(transcript_json:text::STRING) > 0.3 THEN 'Positive 😊'
                        WHEN SNOWFLAKE.CORTEX.SENTIMENT(transcript_json:text::STRING) < -0.3 THEN 'Negative 😟'
                        ELSE 'Neutral 😐'
                    END as sentiment_category,
                    AI_COMPLETE(
                        '{model_ex4_transcribe}',
                        'Based on this customer service call transcription, provide exactly 3 specific recommended actions. Format as a numbered list (1., 2., 3.): ' || transcript_json:text::STRING,
                        {{'temperature': 0.4}}
                    )::STRING as recommended_actions
                FROM transcriptions
            )
            SELECT * FROM analyzed_calls
            """
            
            result, error = execute_query(query)
            
            if result:
                st.success(f"**✅ Successfully analyzed {len(result)} calls!**")
                
                # Display each call in a card layout
                for idx, row in enumerate(result, 1):
                    st.markdown(f"### 📞 Call {idx}: {row['CALL_TYPE']}")
                    
                    # Create 3-column layout for key metrics
                    col1, col2, col3 = st.columns([2, 1, 1])
                    with col1:
                        st.markdown(f"**📁 File:** `{row['FILENAME']}`")
                    with col2:
                        st.metric("Sentiment Score", f"{row['SENTIMENT_SCORE']:.3f}")
                    with col3:
                        st.markdown(f"**Category:** {row['SENTIMENT_CATEGORY']}")
                    
                    # Expandable sections for detailed info
                    with st.expander("📝 Transcribed Text", expanded=False):
                        st.text_area("Full Transcription", row['TRANSCRIBED_TEXT'], height=150, key=f"trans_{idx}")
                    
                    # Native containers render the model's Markdown (bold, numbered lists) instead of raw HTML boxes
                    with st.container(border=True):
                        st.markdown("**📋 Summary**")
                        show_model_text(row['CALL_SUMMARY'])
                    
                    with st.container(border=True):
                        st.markdown("**✅ Recommended actions**")
                        show_model_text(row['RECOMMENDED_ACTIONS'])
                    
                    if idx < len(result):
                        st.markdown("---")
                
                # Show the query
                with st.expander("🔍 View SQL Query"):
                    st.code(query, language="sql")
                    
            elif error:
                st.error(f"Error: {error}")
    
    st.markdown("---")
    
    # Example 5: Audio understanding with AI_COMPLETE
    show_example_card(
        "Listen Directly: Audio Analysis with AI_COMPLETE",
        "Gemini models accept audio files in AI_COMPLETE, so they judge <b>how</b> something was said (tone, pace, frustration) as well as "
        "<b>what</b> was said &mdash; returned as schema-validated JSON",
        5
    )
    
    col1, col2 = st.columns([2, 1])
    with col1:
        audio_scope = st.radio("Analyze:", ["One call", "All 10 calls"], horizontal=True, key="audio_complete_scope")
        if audio_scope == "One call":
            selected_audio5 = st.selectbox(
                "Select a call recording:",
                list(audio_files.keys()),
                format_func=lambda x: f"{x.replace('.wav', '').replace('call_', 'Call #').replace('_', ' ').title()} - {audio_files[x]}",
                key="audio5"
            )
    with col2:
        audio_model = st.selectbox("Audio model:", AI_COMPLETE_AUDIO_MODELS, key="audio_complete_model")
    
    if audio_scope == "One call":
        audio_bytes = stage_file_bytes("AUDIO_STAGE", selected_audio5)
        if audio_bytes:
            st.audio(audio_bytes, format='audio/wav')
    
    if st.button("Analyze Audio with AI_COMPLETE", key="audio_complete_btn"):
        with st.spinner("Listening to the recording(s)..."):
            where_clause = f"WHERE relative_path = '{escape_sql_string(selected_audio5)}'" if audio_scope == "One call" else ""
            query = f"""
            WITH analyzed AS (
                SELECT 
                    relative_path AS call_file,
                    AI_COMPLETE(
                        '{audio_model}',
                        'You are a call-center quality analyst for a food truck company. Listen to this call and assess both the words '
                        || 'and the vocal delivery (tone, pace, volume, pauses) of the CUSTOMER and the AGENT.',
                        TO_FILE('@AI_FUNCTIONS_PLAYGROUND.DEMO.AUDIO_STAGE', relative_path),
                        {{'temperature': 0}},
                        {{
                            'type': 'json',
                            'schema': {{
                                'type': 'object',
                                'properties': {{
                                    'call_reason': {{'type': 'string'}},
                                    'customer_sentiment': {{'type': 'string', 'enum': ['positive', 'neutral', 'negative']}},
                                    'customer_frustration': {{'type': 'string', 'enum': ['calm', 'mild', 'moderate', 'high']}},
                                    'agent_professionalism': {{'type': 'string', 'enum': ['poor', 'fair', 'good', 'excellent']}},
                                    'escalation_risk': {{'type': 'boolean'}},
                                    'resolved': {{'type': 'boolean'}},
                                    'vocal_cues': {{'type': 'array', 'items': {{'type': 'string'}}}}
                                }},
                                'required': ['call_reason', 'customer_sentiment', 'customer_frustration', 'agent_professionalism',
                                             'escalation_risk', 'resolved', 'vocal_cues'],
                                'additionalProperties': false
                            }}
                        }}
                    ) AS analysis
                FROM DIRECTORY(@AI_FUNCTIONS_PLAYGROUND.DEMO.AUDIO_STAGE)
                {where_clause}
            )
            SELECT 
                call_file,
                analysis:call_reason::STRING AS call_reason,
                analysis:customer_sentiment::STRING AS customer_sentiment,
                analysis:customer_frustration::STRING AS customer_frustration,
                analysis:agent_professionalism::STRING AS agent_professionalism,
                analysis:escalation_risk::BOOLEAN AS escalation_risk,
                analysis:resolved::BOOLEAN AS resolved,
                ARRAY_TO_STRING(analysis:vocal_cues::ARRAY, '; ') AS vocal_cues
            FROM analyzed
            ORDER BY call_file
            """
            result, error = execute_query(query)
            if result:
                rows = [row.as_dict() for row in result]
                if audio_scope == "One call":
                    row = rows[0]
                    st.success(f"**✅ {row['CALL_REASON']}**")
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric("Customer Sentiment", str(row['CUSTOMER_SENTIMENT']).title())
                    with col2:
                        st.metric("Frustration", str(row['CUSTOMER_FRUSTRATION']).title())
                    with col3:
                        st.metric("Agent Professionalism", str(row['AGENT_PROFESSIONALISM']).title())
                    with col4:
                        st.metric("Escalation Risk", "Yes" if row['ESCALATION_RISK'] else "No",
                                  delta="Resolved" if row['RESOLVED'] else "Unresolved",
                                  delta_color="normal" if row['RESOLVED'] else "inverse")
                    st.markdown(f"**🎧 Vocal cues:** {row['VOCAL_CUES']}")
                else:
                    st.success(f"**✅ Analyzed {len(rows)} calls from audio alone — no transcript step:**")
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Negative Calls", sum(1 for r in rows if r['CUSTOMER_SENTIMENT'] == 'negative'))
                    with col2:
                        st.metric("Escalation Risk", sum(1 for r in rows if r['ESCALATION_RISK']))
                    with col3:
                        st.metric("Resolved", f"{sum(1 for r in rows if r['RESOLVED'])}/{len(rows)}")
                    st.dataframe(rows, width="stretch")
                with st.expander("🔍 View SQL Query"):
                    st.code(query, language="sql")
            elif error:
                st.error(f"Error: {error}")
    
    st.markdown("---")
    
    st.markdown("""
    ### 🎯 Key Capabilities Demonstrated
    
    1. **Basic Transcription**: Convert audio to text with language detection
    2. **Sentiment Analysis**: Understand customer emotions from transcribed calls
    3. **AI Response Generation**: Auto-generate customer service responses
    4. **Batch Processing**: Transcribe and summarize multiple calls at once
    5. **Audio Understanding**: AI_COMPLETE with Gemini listens to calls directly for tone and escalation signals
    
    ### 📋 Supported Formats
    - **Audio**: FLAC, MP3, MP4, OGG, WAV, WEBM
    - **Video**: MKV, MP4, OGV, WEBM
    - **Max Duration**: 120 minutes (60 min with timestamps)
    - **Max File Size**: 700 MB
    - **Languages**: 31 languages with auto-detection
    """)

# =============================================================================
# PAGE: AI_PARSE_DOCUMENT
# =============================================================================

def page_ai_parse_document():
    show_header()
    
    st.title("📄 AI_PARSE_DOCUMENT")
    
    multimodal_badge = show_multimodal_support(text=False, images=False, documents=True, audio=False)
    st.markdown(f"""
    **AI_PARSE_DOCUMENT** extracts text and layout from documents with high fidelity.
    Supports OCR mode (text only) and LAYOUT mode (preserves tables and structure).
    
    {multimodal_badge} &nbsp;&nbsp; 📖 [View Documentation](https://docs.snowflake.com/en/sql-reference/functions/ai_parse_document)
    
    **💰 Cost (per 1,000 pages - Table 6e):**
    - **OCR Mode:** 0.5 credits per 1K pages
    - **Layout Mode:** 3.33 credits per 1K pages
    
    [View pricing details](https://www.snowflake.com/legal-files/CreditConsumptionTable.pdf)
    """, unsafe_allow_html=True)
    
    # Get available PDF documents from stage
    docs_query = "SELECT RELATIVE_PATH FROM DIRECTORY(@AI_FUNCTIONS_PLAYGROUND.DEMO.DOCUMENT_STAGE) ORDER BY RELATIVE_PATH"
    docs_result, docs_error = execute_query(docs_query)
    
    if docs_error or not docs_result:
        st.warning("⚠️ No documents found in DOCUMENT_STAGE. Please upload PDF documents to the stage first.")
        st.info("""
        **To upload documents:**
        1. Use `PUT file://your_document.pdf @AI_FUNCTIONS_PLAYGROUND.DEMO.DOCUMENT_STAGE AUTO_COMPRESS=FALSE;`
        2. Or upload via Snowsight UI to the DOCUMENT_STAGE
        """)
        return
    
    available_docs = [row['RELATIVE_PATH'] for row in docs_result]
    doc_count = len(available_docs)
    
    st.success(f"✅ Found {doc_count} document(s) in DOCUMENT_STAGE")
    
    # Show available documents
    with st.expander("📄 Available Documents", expanded=False):
        for doc in available_docs:
            st.markdown(f"- {doc}")
    
    # Example 1: Parse and Store Documents
    show_example_card(
        "Parse Documents and Store Raw Text",
        "Extract text from all PDFs and store in PARSE_DOC_RAW_TEXT table",
        1
    )
    
    st.info("📄 **Step 1:** Parse documents and extract raw text for downstream processing")
    
    parse_mode = st.radio(
        "Select parsing mode:",
        ["OCR", "LAYOUT", "AGENTIC"],
        format_func=lambda x: {"OCR": "OCR Mode - Fast, plain text only",
                               "LAYOUT": "LAYOUT Mode - Preserves tables and formatting (recommended)",
                               "AGENTIC": "AGENTIC Mode - Also describes charts and images"}[x],
        key="parse_mode",
        horizontal=True
    )
    
    st.caption({
        "OCR": "**⚡ OCR Mode:** Faster processing, extracts plain text only (0.5 credits/1K pages)",
        "LAYOUT": "**📋 LAYOUT Mode:** Preserves document structure, tables, and formatting - slower processing but more accurate (3.33 credits/1K pages)",
        "AGENTIC": "**🤖 AGENTIC Mode:** Snowflake orchestrates layout parsing plus visual understanding — charts, diagrams, forms, and images "
                   "get summaries and structured details (see Example 4). Billed per page; see the consumption table for the current rate."
    }[parse_mode])
    
    # LAYOUT runs ~1-2 s/page (the 250-page annual report takes ~4 min in full), so cap pages by default
    page_limit = None
    if parse_mode in ("LAYOUT", "AGENTIC"):
        page_choice = st.radio(
            "Pages to parse per document:",
            ["First 10 pages", "First 25 pages", "All pages"],
            key="parse_page_limit",
            horizontal=True,
            help="Uses FL_FILTER_PAGES so only the selected pages are processed and billed. "
                 "LAYOUT parses roughly 1-2 seconds per page (the 250-page annual report takes ~4 minutes in full); "
                 "AGENTIC measured ~1 second per page here."
        )
        page_limit = {"First 10 pages": 10, "First 25 pages": 25}.get(page_choice)
    
    stage = "@AI_FUNCTIONS_PLAYGROUND.DEMO.DOCUMENT_STAGE"
    file_expr = f"TO_FILE('{stage}', relative_path)"
    if page_limit:
        file_expr = f"FL_FILTER_PAGES({file_expr}, [{{'end': {page_limit}}}])"
    parse_options = f"{{'mode': '{parse_mode}', 'page_split': TRUE}}" if parse_mode == "AGENTIC" else f"{{'mode': '{parse_mode}'}}"
    
    # One statement over the whole stage so documents parse in parallel instead of one after another.
    # Page-filtered results come back as a pages array rather than a single content field.
    parse_query = f"""
INSERT INTO AI_FUNCTIONS_PLAYGROUND.DEMO.PARSE_DOC_RAW_TEXT (file_name, file_url, raw_text)
SELECT
    relative_path AS file_name,
    TO_VARCHAR(GET_PRESIGNED_URL({stage}, relative_path, 3600)) AS file_url,
    COALESCE(
        parsed_json:content::STRING,
        ARRAY_TO_STRING(TRANSFORM(parsed_json:pages, p -> p:content::STRING), '\\n\\n')
    ) AS raw_text
FROM (
    SELECT
        relative_path,
        AI_PARSE_DOCUMENT(
            {file_expr},
            {parse_options}
        ) AS parsed_json
    FROM DIRECTORY({stage})
)"""
    
    if st.button("Parse All Documents", key="parse_all_docs"):
        scope = f"first {page_limit} pages of " if page_limit else ""
        with st.spinner(f"Parsing {scope}{doc_count} document(s) in {parse_mode} mode..."):
            # First, truncate existing table
            truncate_query = "TRUNCATE TABLE AI_FUNCTIONS_PLAYGROUND.DEMO.PARSE_DOC_RAW_TEXT;"
            execute_query(truncate_query)
            
            started = datetime.now()
            result, error = execute_query(parse_query)
            elapsed = (datetime.now() - started).total_seconds()
            
            total_docs = 0
            if error:
                st.error(f"❌ Error parsing documents: {error}")
            else:
                count_result, _ = execute_query("SELECT COUNT(*) AS N FROM AI_FUNCTIONS_PLAYGROUND.DEMO.PARSE_DOC_RAW_TEXT")
                total_docs = count_result[0]['N'] if count_result else 0
            
            if total_docs > 0:
                st.success(f"**🎉 Successfully parsed {total_docs} document(s) in {parse_mode} mode in {elapsed:.1f}s!**")
                
                # Show sample data from table
                sample_query = """
                SELECT 
                    file_name, 
                    LEFT(raw_text, 500) as preview,
                    LENGTH(raw_text) as text_length,
                    parsed_date
                FROM AI_FUNCTIONS_PLAYGROUND.DEMO.PARSE_DOC_RAW_TEXT
                ORDER BY parsed_date DESC
                """
                sample_result, _ = execute_query(sample_query)
                if sample_result:
                    st.markdown("**📊 Stored Documents:**")
                    for row in sample_result:
                        with st.expander(f"📄 {row['FILE_NAME']} ({row['TEXT_LENGTH']:,} characters)"):
                            st.caption(f"Parsed: {row['PARSED_DATE']}")
                            st.text_area("Text Preview", row['PREVIEW'] + "...", height=150, key=f"preview_{row['FILE_NAME']}")
                
                with st.expander("🔍 View SQL Query"):
                    st.code(parse_query.strip(), language="sql")
    
    st.markdown("---")
    
    # Example 2: Chunk Documents
    show_example_card(
        "Chunk Parsed Documents",
        "Split documents into chunks and store in PARSE_DOC_CHUNKED_TEXT table",
        2
    )
    
    st.info("✂️ **Step 2:** Chunk parsed documents for semantic search and RAG using `SPLIT_TEXT_RECURSIVE_CHARACTER` with markdown format")
    
    col1, col2 = st.columns(2)
    with col1:
        chunk_size = st.number_input("Chunk size (characters):", min_value=500, max_value=5000, value=1512, step=500, key="chunk_size")
        st.caption("Larger chunks retain more context but may be less precise")
    with col2:
        chunk_overlap = st.number_input("Chunk overlap:", min_value=0, max_value=500, value=200, step=50, key="chunk_overlap")
        st.caption("Overlap helps maintain context between chunks")
    
    if st.button("Chunk Documents", key="chunk_docs"):
        with st.spinner("Chunking documents..."):
            # First check if there are documents to chunk
            check_query = "SELECT COUNT(*) as doc_count FROM AI_FUNCTIONS_PLAYGROUND.DEMO.PARSE_DOC_RAW_TEXT"
            check_result, _ = execute_query(check_query)
            
            if check_result and check_result[0]['DOC_COUNT'] == 0:
                st.warning("⚠️ No documents found in PARSE_DOC_RAW_TEXT table. Please run Example 1 first!")
            else:
                # Truncate chunked text table
                truncate_query = "TRUNCATE TABLE AI_FUNCTIONS_PLAYGROUND.DEMO.PARSE_DOC_CHUNKED_TEXT;"
                execute_query(truncate_query)
                
                # Chunk all documents from PARSE_DOC_RAW_TEXT
                chunk_query = f"""
                INSERT INTO AI_FUNCTIONS_PLAYGROUND.DEMO.PARSE_DOC_CHUNKED_TEXT (file_name, file_url, chunk_index, chunk_text, chunk_length)
                SELECT 
                    file_name,
                    file_url,
                    c.INDEX as chunk_index,
                    c.VALUE as chunk_text,
                    LENGTH(c.VALUE) as chunk_length
                FROM AI_FUNCTIONS_PLAYGROUND.DEMO.PARSE_DOC_RAW_TEXT,
                    LATERAL FLATTEN(input => SNOWFLAKE.CORTEX.SPLIT_TEXT_RECURSIVE_CHARACTER(
                        raw_text,
                        'markdown',
                        {chunk_size},
                        {chunk_overlap}
                    )) as c
                """
                result, error = execute_query(chunk_query)
                
                if not error:
                    # Count total chunks created
                    count_query = """
                    SELECT 
                        file_name,
                        COUNT(*) as chunk_count,
                        AVG(chunk_length) as avg_chunk_size
                    FROM AI_FUNCTIONS_PLAYGROUND.DEMO.PARSE_DOC_CHUNKED_TEXT
                    GROUP BY file_name
                    ORDER BY file_name
                    """
                    count_result, _ = execute_query(count_query)
                    
                    if count_result:
                        total_chunks = sum(row['CHUNK_COUNT'] for row in count_result)
                        st.success(f"**🎉 Successfully created {total_chunks} chunks!**")
                        
                        # Show stats per document
                        st.markdown("**📊 Chunking Summary:**")
                        for row in count_result:
                            st.markdown(f"- **{row['FILE_NAME']}**: {row['CHUNK_COUNT']} chunks (avg size: {row['AVG_CHUNK_SIZE']:.0f} chars)")
                        
                        # Show all chunks in a table
                        sample_query = """
                        SELECT 
                            file_name,
                            chunk_index,
                            LEFT(chunk_text, 200) || '...' as chunk_preview,
                            chunk_length
                        FROM AI_FUNCTIONS_PLAYGROUND.DEMO.PARSE_DOC_CHUNKED_TEXT
                        ORDER BY file_name, chunk_index
                        """
                        sample_result, _ = execute_query(sample_query)
                        if sample_result:
                            st.markdown("**📋 All Document Chunks:**")
                            st.dataframe(
                                sample_result,
                                width="stretch",
                                column_config={
                                    "FILE_NAME": st.column_config.TextColumn("File Name", width="medium"),
                                    "CHUNK_INDEX": st.column_config.NumberColumn("Chunk #", width="small"),
                                    "CHUNK_PREVIEW": st.column_config.TextColumn("Preview", width="large"),
                                    "CHUNK_LENGTH": st.column_config.NumberColumn("Length (chars)", width="small")
                                }
                            )
                        
                        with st.expander("🔍 View SQL Query"):
                            st.code(f"""
INSERT INTO AI_FUNCTIONS_PLAYGROUND.DEMO.PARSE_DOC_CHUNKED_TEXT 
    (file_name, file_url, chunk_index, chunk_text, chunk_length)
SELECT 
    file_name,
    file_url,
    c.INDEX as chunk_index,
    c.VALUE as chunk_text,
    LENGTH(c.VALUE) as chunk_length
FROM AI_FUNCTIONS_PLAYGROUND.DEMO.PARSE_DOC_RAW_TEXT,
    LATERAL FLATTEN(input => SNOWFLAKE.CORTEX.SPLIT_TEXT_RECURSIVE_CHARACTER(
        raw_text,
        'markdown',
        {chunk_size},
        {chunk_overlap}
    )) as c
                            """, language="sql")
                else:
                    st.error(f"Error chunking documents: {error}")
    
    st.markdown("---")
    
    # Example 3: Create Cortex Search Service
    show_example_card(
        "Create Cortex Search Service",
        "Build a semantic search index over document chunks",
        3
    )
    
    st.info("🔍 **Step 3:** Create a Cortex Search Service over chunked documents (requires Example 2 to be completed)")
    
    st.markdown("""
    This will create a search service that:
    - Automatically generates embeddings for all document chunks
    - Enables semantic (meaning-based) search, not just keyword matching
    - Updates with a 9999-day lag (effectively manual refresh for this demo)
    - Uses the `PARSE_DOC_CHUNKED_TEXT` table as the data source
    """)
    
    if st.button("Create Search Service", key="create_search_service"):
        with st.spinner("Creating Cortex Search Service..."):
            # First check if there are chunks to index
            check_query = "SELECT COUNT(*) as chunk_count FROM AI_FUNCTIONS_PLAYGROUND.DEMO.PARSE_DOC_CHUNKED_TEXT"
            check_result, _ = execute_query(check_query)
            
            if check_result and check_result[0]['CHUNK_COUNT'] == 0:
                st.warning("⚠️ No document chunks found in PARSE_DOC_CHUNKED_TEXT table. Please run Examples 1 and 2 first!")
            else:
                # Drop existing service if exists
                drop_query = """
                DROP CORTEX SEARCH SERVICE IF EXISTS AI_FUNCTIONS_PLAYGROUND.DEMO.DOCUMENT_SEARCH_SERVICE
                """
                execute_query(drop_query)
                
                # Create the search service
                create_service_query = """
                CREATE CORTEX SEARCH SERVICE AI_FUNCTIONS_PLAYGROUND.DEMO.DOCUMENT_SEARCH_SERVICE
                ON chunk_text
                ATTRIBUTES file_name, chunk_index
                WAREHOUSE = CORTEX_SEARCH_WH
                TARGET_LAG = '9999 days'
                AS (
                    SELECT 
                        chunk_text,
                        file_name,
                        chunk_index
                    FROM AI_FUNCTIONS_PLAYGROUND.DEMO.PARSE_DOC_CHUNKED_TEXT
                )
                """
                result, error = execute_query(create_service_query)
                
                if not error:
                    st.success("**✅ Cortex Search Service created successfully!**")
                    st.markdown("""
                    **Service Details:**
                    - **Name:** `AI_FUNCTIONS_PLAYGROUND.DEMO.DOCUMENT_SEARCH_SERVICE`
                    - **Search Column:** `chunk_text`
                    - **Attributes:** `file_name`, `chunk_index`
                    - **Warehouse:** `CORTEX_SEARCH_WH`
                    - **Target Lag:** 9999 days (manual refresh)
                    """)
                    
                    # Test the search service
                    st.markdown("**Test Search:**")
                    test_query = """
                    SELECT 
                        file_name,
                        chunk_index,
                        LEFT(chunk_text, 200) as preview
                    FROM TABLE(
                        AI_FUNCTIONS_PLAYGROUND.DEMO.DOCUMENT_SEARCH_SERVICE!SEARCH(
                            'revenue growth',
                            {'limit': 3}
                        )
                    )
                    """
                    test_result, test_error = execute_query(test_query)
                    if test_result:
                        st.success(f"Found {len(test_result)} relevant chunks for 'revenue growth'")
                        for idx, row in enumerate(test_result, 1):
                            st.caption(f"**{idx}. {row['FILE_NAME']}** (Chunk {row['CHUNK_INDEX']})")
                            st.text(row['PREVIEW'] + "...")
                    
                    with st.expander("🔍 View SQL"):
                        st.code(create_service_query, language="sql")
                else:
                    st.error(f"Error creating search service: {error}")
    
    st.markdown("---")
    
    # Next Steps Section
    st.markdown("""
    ### 🚀 Next Steps: Build an Intelligent Agent
    
    Now that you have a Cortex Search Service, you can create a **Cortex Agent** that references it to build powerful conversational AI experiences!
    
    **What to do next:**
    1. Navigate to **Snowsight** → **AI & ML** → **Cortex Agents**
    2. Create a new Cortex Agent and add your `DOCUMENT_SEARCH_SERVICE` as a tool
    3. Test your agent by asking natural language questions in **[Snowflake Intelligence](https://ai.snowflake.com)**
    
    Your agent will be able to:
    - ✅ Answer "What?" questions (e.g., "What were the Q2 revenue figures?")
    - ✅ Answer "Why?" questions (e.g., "Why did revenue grow in Q2?")
    - ✅ Search across all your parsed documents automatically
    - ✅ Provide citations and source references
    
    📖 **Learn More:** Read about how Snowflake Intelligence excels at answering "Why?" questions in this blog post:  
    [Snowflake Intelligence: Tell Me Why!](https://medium.com/snowflake/snowflake-intelligence-tell-me-why-3e79644b4733)
    """)
    
    st.markdown("---")
    
    # Example 4: AGENTIC visual understanding
    show_example_card(
        "AGENTIC Mode: Describe Charts, Infographics, and Images",
        "AGENTIC mode finds every visual on a page, classifies it (chart, infographic, diagram, form, photo...), and returns a summary plus "
        "structured details such as key values and chart series &mdash; alongside the page text",
        4
    )
    
    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        agentic_doc = st.selectbox("Document:", available_docs, key="agentic_doc",
                                   index=next((i for i, d in enumerate(available_docs) if "Annual" in d), 0))
    with col2:
        agentic_start = st.number_input("From page:", min_value=1, max_value=2000, value=1, key="agentic_start")
    with col3:
        agentic_end = st.number_input("To page:", min_value=1, max_value=2000, value=15, key="agentic_end",
                                      help="Up to 25 pages per run. In the annual report, pages 5, 7, and 35-51 contain visuals.")
    
    if st.button("Find and Describe Visuals", key="agentic_btn"):
        if agentic_end < agentic_start or agentic_end - agentic_start >= 25:
            st.error("Choose a range of 1 to 25 pages.")
        else:
            with st.spinner(f"Running AGENTIC mode on pages {agentic_start}-{agentic_end}..."):
                # FL_FILTER_PAGES ranges are 0-based with an exclusive end
                query = f"""
                SELECT AI_PARSE_DOCUMENT(
                    FL_FILTER_PAGES(
                        TO_FILE('@AI_FUNCTIONS_PLAYGROUND.DEMO.DOCUMENT_STAGE', '{escape_sql_string(agentic_doc)}'),
                        [{{'start': {agentic_start - 1}, 'end': {agentic_end}}}]
                    ),
                    {{'mode': 'AGENTIC', 'page_split': TRUE}}
                )::STRING AS parsed
                """
                started = datetime.now()
                result, error = execute_query(query)
                elapsed = (datetime.now() - started).total_seconds()
            
            if error:
                st.error(f"Error: {error}")
            elif result:
                parsed = json.loads(result[0]['PARSED'])
                pages_with_visuals = [p for p in parsed.get('pages', []) if p.get('images')]
                visual_count = sum(len(p['images']) for p in pages_with_visuals)
                meta = parsed.get('metadata', {})
                st.success(f"**✅ Processed {meta.get('processedPageCount')} of {meta.get('pageCount')} pages in {elapsed:.1f}s — "
                           f"found {visual_count} visual(s) on {len(pages_with_visuals)} page(s)**")
                
                if pages_with_visuals:
                    pdf = None
                    try:
                        pdf = pdfium.PdfDocument(session.file.get_stream(
                            f"@AI_FUNCTIONS_PLAYGROUND.DEMO.DOCUMENT_STAGE/{agentic_doc}", decompress=False).read())
                    except Exception:
                        st.caption("Page preview unavailable; showing descriptions only.")
                    
                    for page in pages_with_visuals:
                        st.markdown(f"#### Page {page['index'] + 1}")
                        page_image = None
                        if pdf is not None:
                            # Visual coordinates are in the page's pixel space reported under dimensions
                            pdf_page = pdf[page['index']]
                            scale = page['dimensions']['width'] / pdf_page.get_width()
                            page_image = pdf_page.render(scale=scale).to_pil()
                        for visual in page['images']:
                            details = visual.get('results') or {}
                            col_img, col_txt = st.columns([1, 2])
                            with col_img:
                                if page_image is not None:
                                    st.image(page_image.crop((visual['top_left_x'], visual['top_left_y'],
                                                              visual['bottom_right_x'], visual['bottom_right_y'])), width="stretch")
                            with col_txt:
                                st.markdown(f"**Type:** `{details.get('image_type', 'unknown')}`")
                                description = details.get('summary') or details.get('description') or details.get('title')
                                if description:
                                    st.markdown(description)
                                if details.get('key_values'):
                                    st.markdown("**Key values:** " + " · ".join(str(v) for v in details['key_values']))
                                with st.expander("Structured details (JSON)"):
                                    st.json(details)
                else:
                    st.info("No charts or images on these pages. Try pages 35-51 of the annual report.")
                
                with st.expander("🔍 View SQL Query"):
                    st.code(query, language="sql")

# =============================================================================
# PAGE: AI_SUMMARIZE
# =============================================================================

def parse_error_details(raw):
    """Split a return_error_details => TRUE result into (value, error)"""
    if raw is None:
        return None, "No result returned"
    try:
        parsed = json.loads(raw)
    except (TypeError, ValueError):
        return raw, None
    if isinstance(parsed, dict) and ('value' in parsed or 'error' in parsed):
        return parsed.get('value'), parsed.get('error')
    return parsed, None

def page_ai_summarize():
    show_header()
    
    st.title("🧾 AI_SUMMARIZE")
    
    multimodal_badge = show_multimodal_support(text=True, images=True, documents=True, audio=False)
    st.markdown(f"""
    **AI_SUMMARIZE** is a managed function that condenses a single input &mdash; long-form **text**, an **image**, 
    or an entire **document** (PDF, DOCX, XLSX, CSV, TXT, MD, ...) &mdash; into a concise summary that keeps key facts, figures, and relationships. 
    No model choice or prompt engineering required.
    
    {multimodal_badge} &nbsp;&nbsp; 📖 [View Documentation](https://docs.snowflake.com/en/sql-reference/functions/ai_summarize)
    
    **💰 Cost:** Billed per token processed (all input tokens are billed, even for short inputs returned unchanged).  
    [View pricing details](https://www.snowflake.com/legal-files/CreditConsumptionTable.pdf)
    """, unsafe_allow_html=True)
    
    st.info("""
    🧪 **Preview Feature.** Supported modalities, context windows, and file limits vary by region — with cross-region inference 
    (`ANY_REGION`), documents up to 1,000 pages / 37.5 MB are supported. Inputs of 110 characters or fewer are returned unchanged.
    """)
    
    # Example 1: Long-form text
    show_example_card(
        "Summarize Long-Form Text",
        "Condense a long customer email into the key facts a support agent needs",
        1
    )
    
    long_text = st.text_area(
        "Text to summarize:",
        "Hi Tasty Bytes team, I'm the operations manager at Brightline Logistics and I'm writing about the catering order we placed "
        "with your Smoky BBQ truck for our company picnic last Saturday at Zilker Park. We ordered brisket, pulled pork, and mac and cheese "
        "for 150 people, with delivery confirmed for 11:30am. The truck didn't arrive until 12:45pm, which meant we had to push back our "
        "awards ceremony and about 40 employees had to leave before eating. When the food did arrive, the brisket and pulled pork were "
        "honestly fantastic - several people asked for your card - but the mac and cheese was lukewarm and there were only enough plates "
        "for about 100 people, so we had to send someone to a store. Your staff, especially a team member named Carla, were apologetic and "
        "worked hard to get everyone served quickly once they were set up. We paid a $750 deposit and the remaining $2,250 is due this week. "
        "Given the delay and the missing supplies, we'd like to discuss a partial credit before we pay the balance. We were also planning "
        "to book you for our holiday party in December for about 200 people, so we'd like to understand what you'll do differently to make "
        "sure deliveries are on time. Please call me at your earliest convenience. Thanks, Jordan Reyes",
        height=220,
        key="summarize_text_input"
    )
    st.caption(f"{len(long_text):,} characters")
    
    if st.button("Summarize Text", key="summarize_text_btn"):
        with st.spinner("Summarizing..."):
            query = f"""
            SELECT AI_SUMMARIZE('{escape_sql_string(long_text)}') AS summary
            """
            result, error = execute_query(query)
            if result:
                summary = result[0]['SUMMARY']
                st.success(f"**Summary** ({len(summary):,} characters, {len(summary) / max(len(long_text), 1):.0%} of original):")
                st.markdown(summary)
                st.code(query, language="sql")
            elif error:
                st.error(f"Error: {error}")
    
    st.markdown("---")
    
    # Example 2: Image
    show_example_card(
        "Summarize an Image",
        "Pass a staged image with <code>TO_FILE()</code> &mdash; AI_SUMMARIZE describes the key visual content",
        2
    )
    
    images_result, _ = execute_query("SELECT RELATIVE_PATH FROM DIRECTORY(@AI_FUNCTIONS_PLAYGROUND.DEMO.IMAGE_STAGE) ORDER BY RELATIVE_PATH")
    image_files = [row['RELATIVE_PATH'] for row in images_result] if images_result else []
    
    if not image_files:
        st.warning("⚠️ No images found in IMAGE_STAGE.")
    else:
        col1, col2 = st.columns([1, 2])
        with col1:
            selected_image = st.selectbox("Select an image:", image_files, key="summarize_img_select")
            image_bytes = stage_file_bytes("IMAGE_STAGE", selected_image)
            if image_bytes:
                st.image(image_bytes, width="stretch")
        with col2:
            if st.button("Summarize Image", key="summarize_img_btn"):
                with st.spinner("Summarizing image..."):
                    query = f"""
                    SELECT AI_SUMMARIZE(
                        TO_FILE('@AI_FUNCTIONS_PLAYGROUND.DEMO.IMAGE_STAGE', '{escape_sql_string(selected_image)}')
                    ) AS image_summary
                    """
                    result, error = execute_query(query)
                    if result:
                        st.success("**Image Summary:**")
                        show_model_text(result[0]['IMAGE_SUMMARY'])
                        st.code(query, language="sql")
                    elif error:
                        st.error(f"Error: {error}")
    
    st.markdown("---")
    
    # Example 3: Single document
    show_example_card(
        "Summarize an Entire Document",
        "Summarize a multi-page PDF straight from a stage &mdash; no parsing or chunking. Even the 100+ page annual report works.",
        3
    )
    
    docs_result, _ = execute_query("""
        SELECT 'DOCUMENT_STAGE' AS stage_name, RELATIVE_PATH, SIZE FROM DIRECTORY(@AI_FUNCTIONS_PLAYGROUND.DEMO.DOCUMENT_STAGE)
        UNION ALL
        SELECT 'SUPPLIER_DOCUMENTS_STAGE', RELATIVE_PATH, SIZE FROM DIRECTORY(@AI_FUNCTIONS_PLAYGROUND.DEMO.SUPPLIER_DOCUMENTS_STAGE)
        ORDER BY 1, 2
    """)
    doc_options = [f"{row['STAGE_NAME']}/{row['RELATIVE_PATH']}" for row in docs_result] if docs_result else []
    
    if not doc_options:
        st.warning("⚠️ No documents found in DOCUMENT_STAGE or SUPPLIER_DOCUMENTS_STAGE.")
    else:
        default_doc = next((i for i, d in enumerate(doc_options) if 'Earnings' in d), 0)
        selected_doc = st.selectbox("Select a document:", doc_options, index=default_doc, key="summarize_doc_select")
        stage_name, file_name = selected_doc.split('/', 1)
        
        if st.button("Summarize Document", key="summarize_doc_btn"):
            with st.spinner(f"Summarizing {file_name}... (large documents can take a minute)"):
                query = f"""
                SELECT AI_SUMMARIZE(
                    TO_FILE('@AI_FUNCTIONS_PLAYGROUND.DEMO.{stage_name}', '{escape_sql_string(file_name)}'),
                    return_error_details => TRUE
                ) AS doc_summary
                """
                result, error = execute_query(query)
                if result:
                    summary, row_error = parse_error_details(result[0]['DOC_SUMMARY'])
                    if row_error:
                        st.error(f"Row-level error: {row_error}")
                    else:
                        st.success(f"**Summary of {file_name}:**")
                        st.markdown(summary)
                    st.code(query, language="sql")
                elif error:
                    st.error(f"Error: {error}")
    
    st.markdown("---")
    
    # Example 4: Batch over a document library
    show_example_card(
        "Summarize a Whole Library of Files in One Query",
        "Build FILE references from a stage directory and summarize every document &mdash; one row per file",
        4
    )
    
    st.write("Summarize every supplier invoice in `SUPPLIER_DOCUMENTS_STAGE` and inspect file metadata with `FL_GET_*` functions")
    
    if st.button("Summarize All Invoices", key="summarize_library_btn"):
        with st.spinner("Summarizing every invoice..."):
            query = """
            WITH doc_files AS (
                SELECT TO_FILE('@AI_FUNCTIONS_PLAYGROUND.DEMO.SUPPLIER_DOCUMENTS_STAGE', RELATIVE_PATH) AS doc
                FROM DIRECTORY(@AI_FUNCTIONS_PLAYGROUND.DEMO.SUPPLIER_DOCUMENTS_STAGE)
            )
            SELECT 
                FL_GET_RELATIVE_PATH(doc) AS file_name,
                FL_GET_CONTENT_TYPE(doc) AS content_type,
                FL_GET_SIZE(doc) AS size_bytes,
                AI_SUMMARIZE(doc) AS doc_summary
            FROM doc_files
            ORDER BY file_name
            """
            result, error = execute_query(query)
            if result:
                st.success(f"**✅ Summarized {len(result)} documents:**")
                for row in result:
                    with st.expander(f"📄 {row['FILE_NAME']} ({row['SIZE_BYTES']:,} bytes, {row['CONTENT_TYPE']})"):
                        show_model_text(row['DOC_SUMMARY'])
                st.code(query, language="sql")
            elif error:
                st.error(f"Error: {error}")
    
    st.markdown("---")
    
    st.markdown("""
    ### 💡 Which Summarization Function Should I Use?
    
    | | AI_SUMMARIZE | AI_SUMMARIZE_AGG | AI_AGG |
    |---|---|---|---|
    | Input | One value: text, image, or document | A column of text across many rows | A column of text across many rows |
    | Type | Scalar (one summary per row) | Aggregate (one summary per group) | Aggregate (one result per group) |
    | Instructions | Fixed | Fixed | Your own prompt |
    | Best for | Long docs, images, individual records | "What are customers saying?" | Targeted insights across rows |
    
    **Tip:** To summarize *across* rows, use AI_SUMMARIZE_AGG or AI_AGG rather than `LISTAGG` + AI_SUMMARIZE.
    """)

# =============================================================================
# PAGE: AI_SUMMARIZE_AGG
# =============================================================================

def page_ai_summarize_agg():
    show_header()
    
    st.title("📝 AI_SUMMARIZE_AGG")
    
    multimodal_badge = show_multimodal_support(text=True, images=False, documents=False, audio=False)
    st.markdown(f"""
    **AI_SUMMARIZE_AGG** is an aggregate function that summarizes multiple rows of text.
    Unlike regular LLMs, it's not limited by context windows - perfect for large datasets!
    
    {multimodal_badge} &nbsp;&nbsp; 📖 [View Documentation](https://docs.snowflake.com/en/sql-reference/functions/ai_summarize_agg)
    
    **💰 Cost:** 1.60 credits per 1M tokens (Table 6a)  
    [View pricing details](https://www.snowflake.com/legal-files/CreditConsumptionTable.pdf)
    """, unsafe_allow_html=True)
    
    # Example 1: Summarize All Reviews for a Food Truck
    show_example_card(
        "Summarize All Reviews for a Food Truck",
        "Get a comprehensive summary across all customer feedback",
        1
    )
    
    result, _ = execute_query("SELECT DISTINCT food_truck_name FROM AI_FUNCTIONS_PLAYGROUND.DEMO.CUSTOMER_REVIEWS ORDER BY food_truck_name")
    if result:
        truck_options = [r['FOOD_TRUCK_NAME'] for r in result]
        selected_truck = st.selectbox("Select food truck:", truck_options)
        
        if st.button("Summarize Reviews", key="summarize_truck"):
            with st.spinner("Summarizing all reviews..."):
                query = f"""
                SELECT 
                    '{selected_truck}' as food_truck,
                    COUNT(*) as total_reviews,
                    AVG(rating) as avg_rating,
                    AI_SUMMARIZE_AGG(review_text) as review_summary
                FROM AI_FUNCTIONS_PLAYGROUND.DEMO.CUSTOMER_REVIEWS
                WHERE food_truck_name = '{selected_truck}'
                GROUP BY food_truck_name
                """
                result, error = execute_query(query)
                if result:
                    st.markdown(f"### {result[0]['FOOD_TRUCK']}")
                    col1, col2 = st.columns(2)
                    with col1:
                        st.metric("Total Reviews", result[0]['TOTAL_REVIEWS'])
                    with col2:
                        st.metric("Average Rating", f"{'⭐' * int(result[0]['AVG_RATING'])} ({result[0]['AVG_RATING']:.1f}/5)")
                    
                    st.markdown("**Summary of All Reviews:**")
                    st.markdown(f"_{result[0]['REVIEW_SUMMARY']}_")
                    st.code(query, language="sql")
    
    st.markdown("---")
    
    # Example 2: Summarize Support Tickets by Status
    show_example_card(
        "Summarize Open Support Tickets",
        "Get insights into common issues from support tickets",
        2
    )
    
    ticket_status = st.selectbox("Select ticket status:", ["Open", "In Progress", "Closed"])
    
    if st.button("Summarize Tickets", key="summarize_tickets"):
        with st.spinner("Summarizing tickets..."):
            query = f"""
            SELECT 
                status,
                COUNT(*) as ticket_count,
                AI_SUMMARIZE_AGG(issue_description) as issues_summary
            FROM AI_FUNCTIONS_PLAYGROUND.DEMO.SUPPORT_TICKETS
            WHERE status = '{ticket_status}'
            GROUP BY status
            """
            result, error = execute_query(query)
            if result and len(result) > 0:
                st.markdown(f"### {result[0]['STATUS']} Tickets")
                st.metric("Total Tickets", result[0]['TICKET_COUNT'])
                st.markdown("**Summary of Issues:**")
                st.markdown(f"_{result[0]['ISSUES_SUMMARY']}_")
                st.code(query, language="sql")
            else:
                st.warning(f"No {ticket_status} tickets found")
    
    st.markdown("---")
    
    # Example 3: Monthly Review Summaries
    show_example_card(
        "Monthly Review Trends",
        "Summarize reviews by month to identify trends",
        3
    )
    
    if st.button("Generate Monthly Summaries", key="monthly_summaries"):
        with st.spinner("Generating monthly summaries..."):
            query = """
            SELECT 
                DATE_TRUNC('MONTH', review_date) as month,
                COUNT(*) as review_count,
                AVG(rating) as avg_rating,
                AI_SUMMARIZE_AGG(review_text) as monthly_summary
            FROM AI_FUNCTIONS_PLAYGROUND.DEMO.CUSTOMER_REVIEWS
            GROUP BY DATE_TRUNC('MONTH', review_date)
            ORDER BY month DESC
            LIMIT 3
            """
            result, error = execute_query(query)
            if result:
                for row in result:
                    with st.expander(f"{row['MONTH'].strftime('%B %Y')} - {row['REVIEW_COUNT']} reviews (Avg: {'⭐' * int(row['AVG_RATING'])})"):
                        show_model_text(row['MONTHLY_SUMMARY'])
                st.code(query, language="sql")

# =============================================================================
# PAGE: AI_AGG
# =============================================================================

def page_ai_agg():
    show_header()
    
    st.title("📈 AI_AGG")
    
    multimodal_badge = show_multimodal_support(text=True, images=False, documents=False, audio=False)
    st.markdown(f"""
    **AI_AGG** is like AI_SUMMARIZE_AGG but with custom instructions.
    Aggregate and analyze text data with your own specific prompts - not limited by context windows!
    
    {multimodal_badge} &nbsp;&nbsp; 📖 [View Documentation](https://docs.snowflake.com/en/sql-reference/functions/ai_agg)
    
    **💰 Cost:** 1.60 credits per 1M tokens (Table 6a)  
    [View pricing details](https://www.snowflake.com/legal-files/CreditConsumptionTable.pdf)
    """, unsafe_allow_html=True)
    
    # Example 1: Extract Common Complaints
    show_example_card(
        "Identify Common Complaints Across Reviews",
        "Use a custom prompt to find specific patterns",
        1
    )
    
    if st.button("Find Common Complaints", key="find_complaints"):
        with st.spinner("Analyzing reviews..."):
            query = """
            SELECT 
                AI_AGG(
                    review_text,
                    'Identify the 5 most common complaints or issues mentioned in these reviews. 
                    For each issue, provide a brief description and estimate how many reviews mention it.'
                ) as common_complaints
            FROM AI_FUNCTIONS_PLAYGROUND.DEMO.CUSTOMER_REVIEWS
            WHERE rating <= 3
            """
            result, error = execute_query(query)
            if result:
                st.markdown("**Common Complaints Analysis:**")
                show_model_text(result[0]['COMMON_COMPLAINTS'])
                st.code(query, language="sql")
    
    st.markdown("---")
    
    # Example 2: Extract Popular Menu Items
    show_example_card(
        "Identify Most Praised Menu Items",
        "Find which menu items customers love the most",
        2
    )
    
    if st.button("Find Popular Items", key="popular_items"):
        with st.spinner("Analyzing positive reviews..."):
            query = """
            SELECT 
                food_truck_name,
                AI_AGG(
                    review_text,
                    'List the specific menu items that customers mentioned positively. 
                    For each item, explain what customers liked about it.'
                ) as popular_items
            FROM AI_FUNCTIONS_PLAYGROUND.DEMO.CUSTOMER_REVIEWS
            WHERE rating >= 4
            GROUP BY food_truck_name
            LIMIT 5
            """
            result, error = execute_query(query)
            if result:
                for row in result:
                    with st.expander(f"🍽️ {row['FOOD_TRUCK_NAME']}"):
                        show_model_text(row['POPULAR_ITEMS'])
                st.code(query, language="sql")
    
    st.markdown("---")
    
    # Example 3: Custom Analysis Prompt
    show_example_card(
        "Custom Analysis with Your Own Prompt",
        "Try your own custom aggregation analysis",
        3
    )
    
    custom_instruction = st.text_area(
        "Enter your custom analysis instruction:",
        "Analyze the customer service quality based on these support tickets. "
        "Identify areas where we excel and areas that need improvement. "
        "Provide specific recommendations."
    )
    
    data_source = st.radio("Analyze:", ["Customer Reviews", "Support Tickets"])
    
    if st.button("Run Custom Analysis", key="custom_agg"):
        with st.spinner("Running custom analysis..."):
            escaped_instruction = escape_sql_string(custom_instruction)
            if data_source == "Customer Reviews":
                query = f"""
                SELECT AI_AGG(
                    review_text,
                    '{escaped_instruction}'
                ) as analysis_result
                FROM AI_FUNCTIONS_PLAYGROUND.DEMO.CUSTOMER_REVIEWS
                """
            else:
                query = f"""
                SELECT AI_AGG(
                    issue_description,
                    '{escaped_instruction}'
                ) as analysis_result
                FROM AI_FUNCTIONS_PLAYGROUND.DEMO.SUPPORT_TICKETS
                """
            
            result, error = execute_query(query)
            if result:
                st.markdown("**Analysis Result:**")
                show_model_text(result[0]['ANALYSIS_RESULT'])
                st.code(query, language="sql")
            elif error:
                st.error(f"Error: {error}")
    
    st.markdown("---")
    
    st.markdown("""
    ### 💡 AI_AGG vs AI_SUMMARIZE_AGG
    
    | Feature | AI_SUMMARIZE_AGG | AI_AGG |
    |---------|------------------|--------|
    | Purpose | General summary | Custom analysis |
    | Prompt | Fixed (summarize) | Custom instruction |
    | Use Case | Quick summaries | Specific insights |
    | Flexibility | Low | High |
    
    **Use AI_AGG when you need:**
    - Specific insights (not just summaries)
    - Custom analysis with your own instructions
    - Extraction of particular patterns
    - Comparative analysis
    - Actionable recommendations
    """)

# =============================================================================
# PAGE: HELPER FUNCTIONS
# =============================================================================

# AI_COUNT_TOKENS accepts these AI_COMPLETE models (each verified; Gemini 4, Grok, Kimi, and GLM return "unknown model")
AI_COUNT_TOKENS_MODELS = [
    "claude-haiku-5-5",
    "claude-sonnet-5-5",
    "claude-opus-5-5",
    "claude-sonnet-5",
    "claude-haiku-4-5",
    "gemini-3.8-flash",
    "openai-gpt-5.4",
    "openai-gpt-5.4-mini",
    "openai-gpt-5.4-nano",
    "mistral-large3",
    "gemma-4-31b"
]

# TRY_COMPLETE returns a completion for these models (each verified; Claude 5.5, Grok, Kimi, GLM, and Gemma return NULL)
TRY_COMPLETE_MODELS = [
    "claude-haiku-4-5",
    "claude-sonnet-5",
    "gemini-3.8-flash",
    "gemini-4-hydrogen",
    "gemini-4-neon",
    "gemini-4-carbon",
    "gemini-4-argon",
    "openai-gpt-5.4",
    "openai-gpt-5.4-mini",
    "openai-gpt-5.4-nano",
    "mistral-large3"
]

def page_helper_functions():
    show_header()
    
    st.title("🧩 Helper Functions")
    
    st.markdown("""
    **Helper functions** are purpose-built managed functions that reduce failures when running Cortex AI Functions.
    They help you prepare inputs, count tokens, and handle errors gracefully.
    
    📖 [View Documentation](https://docs.snowflake.com/en/user-guide/snowflake-cortex/aisql#helper-functions)
    """)
    
    # Create tabs for each helper function
    tab1, tab2, tab3, tab4 = st.tabs(["📁 TO_FILE", "🔢 AI_COUNT_TOKENS", "📝 PROMPT", "🛡️ TRY_COMPLETE"])
    
    images_result, images_error = execute_query(
        "SELECT RELATIVE_PATH FROM DIRECTORY('@AI_FUNCTIONS_PLAYGROUND.DEMO.IMAGE_STAGE') ORDER BY RELATIVE_PATH")
    available_images = [row['RELATIVE_PATH'] for row in images_result] if images_result else []
    
    # =========================================================================
    # TAB 1: TO_FILE
    # =========================================================================
    with tab1:
        st.markdown("## 📁 TO_FILE")
        st.markdown("""
        **TO_FILE** creates a reference to a file in an internal or external stage for use with AI_COMPLETE and 
        other functions that accept files. Essential for processing images, documents, and audio files.
        
        📖 [View Documentation](https://docs.snowflake.com/en/sql-reference/functions/to_file)
        """)
        
        st.markdown("### Syntax")
        st.code("""
-- Using stage name and relative path
TO_FILE( '<stage_name>', '<relative_path>' )

-- Using file URL
TO_FILE( '<file_url>' )

-- Using metadata object
TO_FILE( <metadata> )
        """, language="sql")
        
        st.markdown("---")
        
        # Example 1: Basic TO_FILE usage
        show_example_card(
            "Create File Reference from Stage",
            "Create a FILE object from a staged file for use with AI functions",
            1
        )
        
        if available_images:
            selected_file = st.selectbox("Select a file:", available_images, key="tofile_select")
            
            if st.button("Create File Reference", key="create_file_ref"):
                with st.spinner("Creating file reference..."):
                    query = f"""
                    SELECT TO_FILE('@AI_FUNCTIONS_PLAYGROUND.DEMO.IMAGE_STAGE', '{escape_sql_string(selected_file)}') as file_info
                    """
                    result, error = execute_query(query)
                    if result:
                        st.success("**✅ File reference created!**")
                        st.json(result[0]['FILE_INFO'])
                        st.code(query, language="sql")
                    elif error:
                        st.error(f"Error: {error}")
        elif images_error:
            st.error(f"Couldn't list IMAGE_STAGE: {images_error}")
        
        st.markdown("---")
        
        # Example 2: TO_FILE with AI_COMPLETE
        show_example_card(
            "Use TO_FILE with AI_COMPLETE",
            "Pass image files to AI_COMPLETE for vision analysis",
            2
        )
        
        if available_images:
            col1, col2 = st.columns([3, 1])
            with col1:
                img_for_analysis = st.selectbox("Select image for AI analysis:", available_images, key="tofile_ai")
            with col2:
                tofile_model = st.selectbox("Model:", AI_COMPLETE_VISION_MODELS, key="tofile_model")
            
            image_bytes = stage_file_bytes("IMAGE_STAGE", img_for_analysis)
            if image_bytes:
                st.image(image_bytes, caption=img_for_analysis, width=200)
            
            if st.button("Analyze Image with AI_COMPLETE", key="tofile_analyze"):
                with st.spinner("Analyzing image..."):
                    query = f"""
                    SELECT AI_COMPLETE(
                        '{tofile_model}',
                        'Describe this food image in 2-3 sentences. What dish is it and what are its main ingredients?',
                        TO_FILE('@AI_FUNCTIONS_PLAYGROUND.DEMO.IMAGE_STAGE', '{escape_sql_string(img_for_analysis)}')
                    )::STRING as description
                    """
                    result, error = execute_query(query)
                    if result:
                        st.success("**✅ Image analyzed!**")
                        st.markdown("**AI Description:**")
                        with st.container(border=True):
                            show_model_text(result[0]['DESCRIPTION'])
                        st.code(query, language="sql")
                    elif error:
                        st.error(f"Error: {error}")
    
    # =========================================================================
    # TAB 2: AI_COUNT_TOKENS
    # =========================================================================
    with tab2:
        st.markdown("## 🔢 AI_COUNT_TOKENS")
        st.markdown("""
        **AI_COUNT_TOKENS** returns the number of tokens in a prompt for the specified LLM or task-specific function.
        Use this to size your AI workloads and estimate costs before running expensive operations.
        
        📖 [View Documentation](https://docs.snowflake.com/en/sql-reference/functions/ai_count_tokens)
        
        **💰 Why Count Tokens?**
        - Avoid exceeding model context limits
        - Estimate costs before running queries
        - Optimize prompts for efficiency
        """)
        
        st.warning("""
        ⚠️ **Model Limitations:** AI_COUNT_TOKENS does not support every model, and it counts **input** tokens only.
        
        **Not supported for AI_COMPLETE (returns "unknown model"):**
        `gemini-4-hydrogen`, `gemini-4-neon`, `gemini-4-carbon`, `gemini-4-argon`, `grok-4.7`, `kimi-k3.1-pro`, `glm-5.3`
        
        **Not supported for:** AI_EXTRACT, AI_FILTER, AI_AGG, AI_SUMMARIZE_AGG, and image, audio, or document inputs.
        """)
        
        st.markdown("### Syntax")
        st.code("""
-- For AI_COMPLETE and AI_EMBED (requires model name)
AI_COUNT_TOKENS('ai_complete', '<model_name>', '<input_text>')

-- For task-specific functions (no model needed)
AI_COUNT_TOKENS('ai_sentiment', '<input_text>')
AI_COUNT_TOKENS('ai_classify', '<input_text>', <categories>)
AI_COUNT_TOKENS('ai_translate', '<input_text>', '<source_language>', '<target_language>')
        """, language="sql")
        
        st.markdown("---")
        
        # Example 1: Count tokens for AI_COMPLETE
        show_example_card(
            "Count Tokens for AI_COMPLETE",
            "See how many tokens your prompt will use with a specific model",
            1
        )
        
        token_model = st.selectbox("Select model:", AI_COUNT_TOKENS_MODELS, key="token_model")
        
        token_text = st.text_area(
            "Enter text to count tokens:",
            "Write a detailed menu description for a gourmet burger with truffle aioli, aged cheddar, caramelized onions, and premium wagyu beef patty.",
            key="token_text"
        )
        
        if st.button("Count Tokens", key="count_tokens"):
            with st.spinner("Counting tokens..."):
                escaped_text = escape_sql_string(token_text)
                query = f"""
                SELECT 
                    AI_COUNT_TOKENS('ai_complete', '{token_model}', '{escaped_text}') as token_count,
                    LENGTH('{escaped_text}') as char_count
                """
                result, error = execute_query(query)
                if result and result[0]['TOKEN_COUNT'] is not None:
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Token Count", result[0]['TOKEN_COUNT'])
                    with col2:
                        st.metric("Character Count", result[0]['CHAR_COUNT'])
                    with col3:
                        ratio = result[0]['CHAR_COUNT'] / result[0]['TOKEN_COUNT'] if result[0]['TOKEN_COUNT'] > 0 else 0
                        st.metric("Chars per Token", f"{ratio:.1f}")
                    
                    st.code(query, language="sql")
                elif result:
                    st.warning(f"AI_COUNT_TOKENS returned NULL for `{token_model}`.")
                elif error:
                    st.error(f"Error: {error}")
        
        st.markdown("---")
        
        # Example 2: Count tokens for AI_COMPLETE with different models
        show_example_card(
            "Compare Token Counts Across Models",
            "See how different AI_COMPLETE models tokenize the same text",
            2
        )
        
        comparison_text = st.text_area(
            "Text for comparison:",
            "The truffle pizza was absolutely divine! Crispy crust, perfect amount of cheese, and the truffle oil elevated it to another level.",
            key="comparison_text"
        )
        
        if st.button("Compare Token Counts", key="compare_tokens"):
            with st.spinner("Comparing token counts across models..."):
                escaped_text = escape_sql_string(comparison_text)
                query = "\n                UNION ALL\n".join(
                    f"""                SELECT 
                    '{m}' as model,
                    AI_COUNT_TOKENS('ai_complete', '{m}', '{escaped_text}') as token_count"""
                    for m in ["claude-sonnet-5-5", "openai-gpt-5.4", "gemini-3.8-flash", "mistral-large3", "gemma-4-31b"]
                )
                result, error = execute_query(query)
                if result:
                    st.success("**✅ Token counts by model:**")
                    st.dataframe(result, width="stretch")
                    st.caption("💡 Different models use different tokenizers, resulting in different token counts for the same text.")
                    st.code(query, language="sql")
                elif error:
                    st.error(f"Error: {error}")
        
        st.markdown("---")
        
        # Example 3: Token count for table data
        show_example_card(
            "Estimate Total Tokens for a Dataset",
            "Calculate total token count across all rows before running AI functions",
            3
        )
        
        # Each function's AI_COUNT_TOKENS call over review_text, and its rate in AI Credits per 1M tokens (Table 6a)
        function_token_calls = {
            "AI_SENTIMENT": ("AI_COUNT_TOKENS('ai_sentiment', review_text)", 1.60),
            "AI_CLASSIFY": ("AI_COUNT_TOKENS('ai_classify', review_text, ['Food quality', 'Service', 'Price', 'Wait time'])", 1.62),
            "AI_REDACT": ("AI_COUNT_TOKENS('ai_redact', review_text)", 0.69),
            "AI_SUMMARIZE": ("AI_COUNT_TOKENS('ai_summarize', review_text)", 1.60),
            "AI_TRANSLATE": ("AI_COUNT_TOKENS('ai_translate', review_text, 'en', 'es')", 1.63),
        }
        
        cost_function = st.selectbox("Select AI Function to estimate:", list(function_token_calls.keys()), key="cost_function")
        token_call, function_rate = function_token_calls[cost_function]
        
        st.caption(f"💰 {cost_function} costs {function_rate} credits per 1M tokens. AI_REDACT, AI_SUMMARIZE, and AI_TRANSLATE "
                   "also bill the tokens they generate, so their real cost is higher than this input-only estimate.")
        
        if st.button("Calculate Dataset Tokens", key="dataset_tokens"):
            with st.spinner(f"Calculating tokens for customer reviews using {cost_function}..."):
                query = f"""
                SELECT 
                    COUNT(*) as total_rows,
                    SUM(tokens) as total_tokens,
                    AVG(tokens) as avg_tokens_per_row,
                    MAX(tokens) as max_tokens
                FROM (
                    SELECT {token_call} as tokens
                    FROM AI_FUNCTIONS_PLAYGROUND.DEMO.CUSTOMER_REVIEWS
                )
                """
                result, error = execute_query(query)
                if result and result[0]['TOTAL_TOKENS'] is not None:
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric("Total Rows", f"{result[0]['TOTAL_ROWS']:,}")
                    with col2:
                        st.metric("Total Tokens", f"{result[0]['TOTAL_TOKENS']:,}")
                    with col3:
                        st.metric("Avg Tokens/Row", f"{result[0]['AVG_TOKENS_PER_ROW']:.0f}")
                    with col4:
                        st.metric("Max Tokens", f"{result[0]['MAX_TOKENS']:,}")
                    
                    estimated_cost = result[0]['TOTAL_TOKENS'] / 1000000 * function_rate
                    st.info(f"💰 **Estimated {cost_function} Cost:** {estimated_cost:.4f} credits")
                    st.code(query, language="sql")
                elif result:
                    st.warning(f"AI_COUNT_TOKENS returned NULL for {cost_function}.")
                elif error:
                    st.error(f"Error: {error}")
    
    # =========================================================================
    # TAB 3: PROMPT
    # =========================================================================
    with tab3:
        st.markdown("## 📝 PROMPT")
        st.markdown("""
        **PROMPT** constructs a structured object containing a template string and arguments. 
        It's designed to efficiently format prompts that include files (images, documents) for AI functions.
        
        📖 [View Documentation](https://docs.snowflake.com/en/sql-reference/functions/prompt)
        
        **Key Benefits:**
        - Efficiently handles multiple files in a single prompt
        - Cleaner syntax for dynamic prompts
        - Better performance when processing many rows with files
        """)
        
        st.markdown("### Syntax")
        st.code("""
-- Basic usage with placeholders
PROMPT('<template_string>', <expr_1>, <expr_2>, ...)

-- Example output structure
{
  'template': 'Hello, {0}! Today is {1}.',
  'args': ['Alice', 'Monday']
}
        """, language="sql")
        
        st.markdown("---")
        
        # Example 1: Basic PROMPT usage
        show_example_card(
            "Basic PROMPT Construction",
            "Create a prompt object with template placeholders",
            1
        )
        
        name_input = st.text_input("Enter a name:", "Chef Marco", key="prompt_name")
        day_input = st.selectbox("Select a day:", ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], key="prompt_day")
        
        if st.button("Create Prompt Object", key="create_prompt"):
            with st.spinner("Creating prompt object..."):
                query = f"""
                SELECT PROMPT('Hello, {{0}}! Today is {{1}} and we have special menu items for you.', 
                    '{escape_sql_string(name_input)}', 
                    '{day_input}'
                ) as prompt_object
                """
                result, error = execute_query(query)
                if result:
                    st.success("**✅ Prompt object created!**")
                    st.json(result[0]['PROMPT_OBJECT'])
                    st.code(query, language="sql")
                elif error:
                    st.error(f"Error: {error}")
        
        st.markdown("---")
        
        # Example 2: PROMPT with files
        show_example_card(
            "PROMPT with Image Files",
            "Use PROMPT with TO_FILE to analyze multiple images efficiently",
            2
        )
        
        if available_images:
            col1, col2, col3 = st.columns([2, 2, 1])
            with col1:
                image1 = st.selectbox("Select first image:", available_images, key="prompt_img1")
            with col2:
                image2 = st.selectbox("Select second image:", available_images, index=min(1, len(available_images)-1), key="prompt_img2")
            with col3:
                prompt_model_ex2 = st.selectbox("Model:", AI_COMPLETE_VISION_MODELS, key="prompt_model_ex2")
            
            col1, col2 = st.columns(2)
            for col, image in ((col1, image1), (col2, image2)):
                with col:
                    image_bytes = stage_file_bytes("IMAGE_STAGE", image)
                    if image_bytes:
                        st.image(image_bytes, caption=image, width=150)
            
            if st.button("Compare Images with PROMPT", key="prompt_compare"):
                with st.spinner("Comparing images..."):
                    query = f"""
                    SELECT AI_COMPLETE(
                        '{prompt_model_ex2}',
                        PROMPT(
                            'Compare these two food images: {{0}} and {{1}}. Which looks more appetizing and why? Answer in 2-3 sentences.',
                            TO_FILE('@AI_FUNCTIONS_PLAYGROUND.DEMO.IMAGE_STAGE', '{escape_sql_string(image1)}'),
                            TO_FILE('@AI_FUNCTIONS_PLAYGROUND.DEMO.IMAGE_STAGE', '{escape_sql_string(image2)}')
                        )
                    )::STRING as comparison
                    """
                    result, error = execute_query(query)
                    if result:
                        st.success("**✅ Comparison complete!**")
                        st.markdown("**AI Comparison:**")
                        with st.container(border=True):
                            show_model_text(result[0]['COMPARISON'])
                        st.code(query, language="sql")
                    elif error:
                        st.error(f"Error: {error}")
        
        st.markdown("---")
        
        # Example 3: PROMPT with table data
        show_example_card(
            "Dynamic Prompts from Table Data",
            "Use PROMPT to create personalized responses from customer data",
            3
        )
        
        prompt_model_ex3 = st.selectbox("Model:", AI_COMPLETE_MODELS, key="prompt_model_ex3")
        
        if st.button("Generate Personalized Responses", key="prompt_table"):
            with st.spinner("Generating personalized responses..."):
                query = f"""
                SELECT 
                    customer_name,
                    food_truck_name,
                    AI_COMPLETE(
                        '{prompt_model_ex3}',
                        PROMPT(
                            'Write a brief thank you note to {{0}} for visiting {{1}}. Be warm and friendly in 1-2 sentences.',
                            customer_name,
                            food_truck_name
                        )
                    )::STRING as thank_you_note
                FROM AI_FUNCTIONS_PLAYGROUND.DEMO.CUSTOMER_REVIEWS
                WHERE rating >= 4
                LIMIT 5
                """
                result, error = execute_query(query)
                if result:
                    st.success(f"**✅ Generated {len(result)} personalized responses:**")
                    for row in result:
                        with st.expander(f"📝 Thank you note for {row['CUSTOMER_NAME']}"):
                            st.markdown(f"**Food Truck:** {row['FOOD_TRUCK_NAME']}")
                            show_model_text(row['THANK_YOU_NOTE'])
                    st.code(query, language="sql")
                elif error:
                    st.error(f"Error: {error}")
    
    # =========================================================================
    # TAB 4: TRY_COMPLETE
    # =========================================================================
    with tab4:
        st.markdown("## 🛡️ TRY_COMPLETE")
        st.markdown("""
        **TRY_COMPLETE** performs the same operation as COMPLETE but returns NULL instead of raising an error 
        when the operation cannot be performed. Perfect for handling edge cases gracefully in batch operations.
        
        📖 [View Documentation](https://docs.snowflake.com/en/sql-reference/functions/try_complete)
        
        **When to Use TRY_COMPLETE:**
        - Processing large datasets where some rows might fail
        - Handling potentially problematic input gracefully
        - Avoiding query failures from individual row errors
        """)
        
        st.caption("TRY_COMPLETE is in the `SNOWFLAKE.CORTEX` namespace and doesn't serve every AI_COMPLETE model; "
                   "the model lists below include only models that return completions.")
        
        st.markdown("### Syntax")
        st.code("""
-- Same syntax as COMPLETE, but returns NULL on error
SNOWFLAKE.CORTEX.TRY_COMPLETE( '<model>', '<prompt_or_history>' [, <options>] )
        """, language="sql")
        
        st.markdown("---")
        
        # Example 1: Basic TRY_COMPLETE
        show_example_card(
            "Basic TRY_COMPLETE Usage",
            "Generate completions that return NULL on failure instead of errors",
            1
        )
        
        try_model = st.selectbox("Select model:", TRY_COMPLETE_MODELS, key="try_model")
        
        try_prompt = st.text_area(
            "Enter prompt:",
            "Describe the perfect street food experience in one paragraph.",
            key="try_prompt"
        )
        
        if st.button("Run TRY_COMPLETE", key="run_try"):
            with st.spinner("Generating completion..."):
                query = f"""
                SELECT SNOWFLAKE.CORTEX.TRY_COMPLETE('{try_model}', '{escape_sql_string(try_prompt)}') as completion
                """
                result, error = execute_query(query)
                if result:
                    if result[0]['COMPLETION']:
                        st.success("**✅ Completion generated!**")
                        st.markdown("**Response:**")
                        with st.container(border=True):
                            show_model_text(result[0]['COMPLETION'])
                    else:
                        st.warning("**⚠️ TRY_COMPLETE returned NULL** - the operation could not be completed")
                    st.code(query, language="sql")
                elif error:
                    st.error(f"Error: {error}")
        
        st.markdown("---")
        
        # Example 2: TRY_COMPLETE with options
        show_example_card(
            "TRY_COMPLETE with Options",
            "Control temperature and max tokens while handling errors gracefully",
            2
        )
        
        try_model_ex2 = st.selectbox("Select model:", TRY_COMPLETE_MODELS, key="try_model_ex2")
        
        col1, col2 = st.columns(2)
        with col1:
            temperature = st.slider("Temperature:", 0.0, 1.0, 0.7, key="try_temp")
        with col2:
            max_tokens = st.slider("Max Tokens:", 10, 500, 100, key="try_tokens")
        
        if st.button("Run with Options", key="run_try_options"):
            with st.spinner("Generating completion with options..."):
                query = f"""
                SELECT SNOWFLAKE.CORTEX.TRY_COMPLETE(
                    '{try_model_ex2}',
                    [
                        {{'role': 'user', 'content': 'Write a creative food truck slogan in 10 words or less.'}}
                    ],
                    {{
                        'temperature': {temperature},
                        'max_tokens': {max_tokens}
                    }}
                ) as completion
                """
                result, error = execute_query(query)
                if result:
                    completion = result[0]['COMPLETION']
                    if completion:
                        try:
                            completion_json = json.loads(completion)
                            st.success("**✅ Completion generated!**")
                            st.markdown("**Response:**")
                            if completion_json.get('choices'):
                                with st.container(border=True):
                                    show_model_text(completion_json['choices'][0].get('messages', completion))
                            else:
                                st.info(completion)
                            
                            # Show usage stats
                            if 'usage' in completion_json:
                                col1, col2, col3 = st.columns(3)
                                with col1:
                                    st.metric("Prompt Tokens", completion_json['usage'].get('prompt_tokens', 'N/A'))
                                with col2:
                                    st.metric("Completion Tokens", completion_json['usage'].get('completion_tokens', 'N/A'))
                                with col3:
                                    st.metric("Total Tokens", completion_json['usage'].get('total_tokens', 'N/A'))
                        except json.JSONDecodeError:
                            st.info(completion)
                    else:
                        st.warning("**⚠️ TRY_COMPLETE returned NULL**")
                    st.code(query, language="sql")
                elif error:
                    st.error(f"Error: {error}")
        
        st.markdown("---")
        
        # Example 3: Batch processing with TRY_COMPLETE
        show_example_card(
            "Batch Processing with Error Handling",
            "Process multiple rows safely - failures don't stop the entire query",
            3
        )
        
        st.markdown("""
        **💡 Use Case:** When processing thousands of rows, TRY_COMPLETE ensures that one problematic row 
        doesn't cause the entire query to fail.
        """)
        
        try_model_ex3 = st.selectbox("Select model:", TRY_COMPLETE_MODELS, key="try_model_ex3")
        
        if st.button("Process Reviews with TRY_COMPLETE", key="batch_try"):
            with st.spinner("Processing reviews..."):
                query = f"""
                SELECT 
                    review_id,
                    customer_name,
                    summary,
                    IFF(summary IS NULL, 'Failed', 'Success') as status
                FROM (
                    SELECT 
                        review_id,
                        customer_name,
                        SNOWFLAKE.CORTEX.TRY_COMPLETE(
                            '{try_model_ex3}', 
                            'Summarize this review in 5 words: ' || review_text
                        ) as summary
                    FROM AI_FUNCTIONS_PLAYGROUND.DEMO.CUSTOMER_REVIEWS
                    LIMIT 5
                )
                """
                result, error = execute_query(query)
                if result:
                    st.success(f"**✅ Processed {len(result)} reviews:**")
                    
                    success_count = sum(1 for r in result if r['STATUS'] == 'Success')
                    fail_count = len(result) - success_count
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        st.metric("Successful", success_count)
                    with col2:
                        st.metric("Failed (NULL)", fail_count)
                    
                    st.dataframe(result, width="stretch")
                    st.code(query, language="sql")
                elif error:
                    st.error(f"Error: {error}")
        
        st.markdown("---")
        
        st.markdown("""
        ### 🔄 COMPLETE vs TRY_COMPLETE
        
        | Aspect | COMPLETE | TRY_COMPLETE |
        |--------|----------|--------------|
        | On Error | Raises exception | Returns NULL |
        | Best For | Single queries | Batch processing |
        | Failure Handling | Stops query | Continues processing |
        | Use Case | Interactive | ETL/Data pipelines |
        """)

# =============================================================================
# PAGE: PRICING CALCULATOR
# =============================================================================

# Rates from Table 6(a) of the Snowflake Credit Consumption Table, in AI Credits per 1M tokens
PRICING_EFFECTIVE_DATE = "December 7, 2026"
PRICING_DATA = {
    # AI_COMPLETE: separate input/output rates
    "AI_COMPLETE": {
        "claude-haiku-5-5": {"input": 0.06, "output": 0.30, "separate_rates": True},
        "claude-sonnet-5-5": {"input": 1.20, "output": 6.00, "separate_rates": True},
        "claude-opus-5-5": {"input": 2.40, "output": 12.00, "separate_rates": True},
        "claude-sonnet-5": {"input": 1.20, "output": 6.00, "separate_rates": True},
        "claude-haiku-4-5": {"input": 0.60, "output": 3.00, "separate_rates": True},
        "gemini-4-hydrogen": {"input": 0.90, "output": 4.50, "separate_rates": True},
        "gemini-4-neon": {"input": 1.80, "output": 9.00, "separate_rates": True},
        "gemini-4-carbon": {"input": 2.40, "output": 12.00, "separate_rates": True},
        "gemini-4-argon": {"input": 2.40, "output": 12.00, "separate_rates": True},
        "gemini-3.8-flash": {"input": 0.45, "output": 2.25, "separate_rates": True},
        "openai-gpt-5.4": {"input": 1.50, "output": 9.00, "separate_rates": True},
        "openai-gpt-5.4-mini": {"input": 0.45, "output": 2.70, "separate_rates": True},
        "openai-gpt-5.4-nano": {"input": 0.12, "output": 0.75, "separate_rates": True},
        "grok-4.7": {"input": 1.20, "output": 3.60, "separate_rates": True},
        "kimi-k3.1-pro": {"input": 1.38, "output": 6.90, "separate_rates": True},
        "glm-5.3": {"input": 1.008, "output": 3.168, "separate_rates": True},
        "mistral-large3": {"input": 0.30, "output": 0.90, "separate_rates": True},
        "gemma-4-31b": {"input": 0.084, "output": 0.24, "separate_rates": True},
        "qwen3-vl-235b-a22b": {"input": 0.32, "output": 1.60, "separate_rates": True},
        "snowflake-decision": {"input": 0.021, "output": 0.0, "separate_rates": True},
    },
    "AI_EMBED": {
        "snowflake-arctic-embed-l-v2.0": {"rate": 0.05, "separate_rates": False},
        "voyage-multimodal-3 (image)": {"rate": 0.06, "separate_rates": False},
        "multilingual-e5-large": {"rate": 0.05, "separate_rates": False},
        "nv-embed-qa-4": {"rate": 0.05, "separate_rates": False},
        "voyage-multilingual-2": {"rate": 0.07, "separate_rates": False},
        "e5-base-v2": {"rate": 0.03, "separate_rates": False},
        "snowflake-arctic-embed-m": {"rate": 0.03, "separate_rates": False},
        "snowflake-arctic-embed-m-v1.5": {"rate": 0.03, "separate_rates": False},
    },
    "AI_SIMILARITY": {
        "snowflake-arctic-embed-l-v2.0": {"rate": 0.05, "separate_rates": False},
        "voyage-multimodal-3 (image)": {"rate": 0.06, "separate_rates": False},
        "multilingual-e5-large": {"rate": 0.05, "separate_rates": False},
        "nv-embed-qa-4": {"rate": 0.05, "separate_rates": False},
        "voyage-multilingual-2": {"rate": 0.07, "separate_rates": False},
        "e5-base-v2": {"rate": 0.03, "separate_rates": False},
        "snowflake-arctic-embed-m": {"rate": 0.03, "separate_rates": False},
        "snowflake-arctic-embed-m-v1.5": {"rate": 0.03, "separate_rates": False},
    },
    "AI_SENTIMENT": {"default": {"rate": 1.60, "separate_rates": False}},
    "AI_AGG": {"default": {"rate": 1.85, "separate_rates": False}},
    "AI_CLASSIFY": {"default": {"rate": 1.62, "separate_rates": False}},
    "AI_EXTRACT": {"default": {"rate": 5.55, "separate_rates": False}},
    "AI_FILTER": {"default": {"rate": 1.62, "separate_rates": False}},
    "AI_REDACT": {"default": {"rate": 0.69, "separate_rates": False}},
    "AI_SUMMARIZE": {"default": {"rate": 1.60, "separate_rates": False}},
    "AI_SUMMARIZE_AGG": {"default": {"rate": 1.85, "separate_rates": False}},
    "AI_TRANSCRIBE": {"default": {"rate": 0.97, "separate_rates": False}},
    "AI_TRANSLATE": {"default": {"rate": 1.63, "separate_rates": False}},
}
# Models whose rates are promotional and rise on January 1, 2027 (footnote 23 of the table)
PROMOTIONAL_PRICING_MODELS = {"gemini-3.8-flash"}

def page_pricing_calculator():
    show_header()
    
    st.title("💰 Pricing Calculator")
    
    st.markdown(f"""
    Estimate your Snowflake Cortex AI Functions costs based on your usage patterns.
    Build a comprehensive estimate by adding multiple functions to your cost summary.
    
    ⚠️ **Disclaimer:** This calculator provides estimates only. Rates are from the Credit Consumption Table effective 
    {PRICING_EFFECTIVE_DATE}. Always refer to the official 
    **[Snowflake Credit Consumption Table (Table 6a)](https://www.snowflake.com/legal-files/CreditConsumptionTable.pdf)** 
    for accurate and current pricing information.
    """)
    
    st.markdown("---")
    
    # Initialize session state for saved estimates
    if 'saved_estimates' not in st.session_state:
        st.session_state.saved_estimates = []
    
    # Initialize session state for tracking function/model changes
    if 'prev_pricing_function' not in st.session_state:
        st.session_state.prev_pricing_function = None
    if 'prev_pricing_model' not in st.session_state:
        st.session_state.prev_pricing_model = None
    
    # Input section
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.markdown("### ⚙️ Configuration")
        
        credit_price = st.number_input(
            "💵 Price per Credit (USD)",
            min_value=0.01,
            max_value=100.0,
            value=2.00,
            step=0.10,
            help="Price per AI Credit. On Demand is $2.00 (Global) or $2.20 (Regional) per the Credit Consumption Table; enter your contracted rate if different."
        )
        
        selected_function = st.selectbox(
            "📋 Select AI Function",
            list(PRICING_DATA.keys()),
            key="pricing_function"
        )
        
        # Model selection (if applicable)
        models = list(PRICING_DATA[selected_function].keys())
        if len(models) > 1 or models[0] != "default":
            selected_model = st.selectbox(
                "🤖 Select Model",
                models,
                key="pricing_model"
            )
        else:
            selected_model = "default"
        
        # Update estimate name when function or model changes
        if (st.session_state.prev_pricing_function != selected_function or 
            st.session_state.prev_pricing_model != selected_model):
            new_name = f"{selected_function}" + (f" - {selected_model}" if selected_model != "default" else "")
            st.session_state.estimate_name = new_name
            st.session_state.prev_pricing_function = selected_function
            st.session_state.prev_pricing_model = selected_model
        
        model_pricing = PRICING_DATA[selected_function][selected_model]
        is_ai_complete = model_pricing.get('separate_rates', False)
        
        st.markdown("---")
        
        st.markdown("### 📊 Current Pricing")
        st.markdown(f"**Function:** {selected_function}")
        if selected_model != "default":
            st.markdown(f"**Model:** {selected_model}")
        
        if is_ai_complete:
            st.markdown(f"**Input:** {model_pricing['input']} credits/1M tokens")
            st.markdown(f"**Output:** {model_pricing['output']} credits/1M tokens")
        else:
            st.markdown(f"**Rate:** {model_pricing['rate']} credits/1M tokens")
            st.caption("Applied to total tokens (input + output)")
        
        if selected_model in PROMOTIONAL_PRICING_MODELS:
            st.info("ℹ️ **Promotional rate:** prices for this model increase by 100% on January 1, 2027.")
        if selected_model == "snowflake-decision":
            st.info("ℹ️ **Snowflake Decision** bills input tokens only.")
        if selected_function == "AI_SIMILARITY":
            st.info("ℹ️ **Note:** AI_SIMILARITY is priced using AI_EMBED model rates, as it uses embeddings internally to calculate similarity.")
    
    with col2:
        st.markdown("### 📈 Usage Parameters")
        
        col2a, col2b = st.columns(2)
        
        with col2a:
            input_tokens_per_row = st.number_input(
                "Input tokens per row",
                min_value=1,
                max_value=100000,
                value=100,
                step=10,
                help="Average number of input tokens per row"
            )
            
            frequency = st.selectbox(
                "Frequency",
                ["Daily", "Weekly", "Monthly", "One-time"],
                key="frequency"
            )
        
        with col2b:
            # Default output tokens to 20% of input
            default_output = int(input_tokens_per_row * 0.2)
            
            output_tokens_per_row = st.number_input(
                "Output tokens per row",
                min_value=0,
                max_value=100000,
                value=default_output,
                step=10,
                help="Average output tokens per row (default: ~20% of input tokens)"
            )
            
            rows_label = {
                "Daily": "Rows per day",
                "Weekly": "Rows per week", 
                "Monthly": "Rows per month",
                "One-time": "Total rows"
            }
            
            rows_per_period = st.number_input(
                rows_label[frequency],
                min_value=1,
                max_value=100000000,
                value=100000,
                step=1000,
                help=f"Number of rows to process {frequency.lower()}"
            )
        
        st.markdown("---")
        
        # Calculate costs per period
        total_input_tokens_per_period = input_tokens_per_row * rows_per_period
        total_output_tokens_per_period = output_tokens_per_row * rows_per_period
        total_tokens_per_period = total_input_tokens_per_period + total_output_tokens_per_period
        
        # Credits calculation - different logic for AI_COMPLETE vs other functions
        if is_ai_complete:
            input_credits_per_period = (total_input_tokens_per_period / 1_000_000) * model_pricing['input']
            output_credits_per_period = (total_output_tokens_per_period / 1_000_000) * model_pricing['output']
            total_credits_per_period = input_credits_per_period + output_credits_per_period
        else:
            total_credits_per_period = (total_tokens_per_period / 1_000_000) * model_pricing['rate']
        
        token_cost_per_period = total_credits_per_period * credit_price
        
        # Monthly calculations based on frequency
        months_per_period = {"Daily": 30, "Weekly": 4.33, "Monthly": 1, "One-time": 1}[frequency]
        token_cost_per_month = token_cost_per_period * months_per_period
        total_credits_per_month = total_credits_per_period * months_per_period
        
        period_label = {
            "Daily": "Day",
            "Weekly": "Week",
            "Monthly": "Month",
            "One-time": "Total"
        }[frequency]
        
        st.markdown("### 💵 Cost Estimate")
        
        col3a, col3b, col3c, col3d = st.columns(4)
        
        with col3a:
            st.metric(f"Input Tokens/{period_label}", f"{total_input_tokens_per_period:,.0f}")
        with col3b:
            st.metric(f"Output Tokens/{period_label}", f"{total_output_tokens_per_period:,.0f}")
        with col3c:
            st.metric(f"Credits/{period_label}", f"{total_credits_per_period:,.2f}")
        with col3d:
            st.metric(f"{period_label} Cost", f"${token_cost_per_period:,.2f}")
        
        st.markdown("---")
        
        st.markdown("### 📅 Monthly Summary")
        
        col4a, col4b = st.columns(2)
        
        with col4a:
            st.metric("Total Credits/Month", f"{total_credits_per_month:,.2f}")
        with col4b:
            st.metric("**Total Monthly Cost**", f"${token_cost_per_month:,.2f}", 
                     delta=f"{frequency}" if frequency == "One-time" else None)
    
    st.markdown("---")
    
    st.markdown("### 💾 Save This Estimate")
    
    col_save1, col_save2 = st.columns([3, 1])
    
    if 'estimate_name' not in st.session_state:
        st.session_state.estimate_name = f"{selected_function}" + (f" - {selected_model}" if selected_model != "default" else "")
    
    with col_save1:
        estimate_name = st.text_input(
            "Estimate Name (optional)",
            key="estimate_name",
            help="Give this estimate a descriptive name"
        )
    
    with col_save2:
        st.write("")  # Spacer
        st.write("")  # Spacer
        if st.button("➕ Save Estimate", key="save_estimate", type="primary"):
            estimate = {
                "name": estimate_name,
                "function": selected_function,
                "model": selected_model if selected_model != "default" else "N/A",
                "input_tokens_row": input_tokens_per_row,
                "output_tokens_row": output_tokens_per_row,
                "rows_per_period": rows_per_period,
                "frequency": frequency,
                "credits_per_month": total_credits_per_month,
                "cost_per_month": token_cost_per_month,
                "credit_price": credit_price
            }
            st.session_state.saved_estimates.append(estimate)
            st.success(f"✅ Saved: {estimate_name}")
            st.rerun()
    
    if st.session_state.saved_estimates:
        st.markdown("---")
        st.markdown("### 📊 Saved Estimates Summary")
        
        total_monthly_credits = sum(e['credits_per_month'] for e in st.session_state.saved_estimates)
        total_monthly_cost = sum(e['cost_per_month'] for e in st.session_state.saved_estimates)
        
        col_sum1, col_sum2, col_sum3 = st.columns(3)
        with col_sum1:
            st.metric("Saved Estimates", len(st.session_state.saved_estimates))
        with col_sum2:
            st.metric("Total Monthly Credits", f"{total_monthly_credits:,.2f}")
        with col_sum3:
            st.metric("**Total Monthly Cost**", f"${total_monthly_cost:,.2f}")
        
        st.markdown("#### Estimate Details")
        
        estimate_table = []
        for i, est in enumerate(st.session_state.saved_estimates):
            estimate_table.append({
                "#": i + 1,
                "Name": est['name'],
                "Function": est['function'],
                "Model": est['model'],
                "Input/Row": f"{est['input_tokens_row']:,}",
                "Output/Row": f"{est['output_tokens_row']:,}",
                "Rows": f"{est['rows_per_period']:,}",
                "Frequency": est['frequency'],
                "Credits/Mo": f"{est['credits_per_month']:,.2f}",
                "Cost/Mo": f"${est['cost_per_month']:,.2f}"
            })
        
        st.dataframe(estimate_table, width="stretch", hide_index=True)
        
        # Generate CSV data for download
        csv_header = "Name,Function,Model,Input Tokens/Row,Output Tokens/Row,Rows,Frequency,Credits/Month,Cost/Month,Credit Price\n"
        csv_rows = []
        for est in st.session_state.saved_estimates:
            csv_rows.append(
                f'"{est["name"]}","{est["function"]}","{est["model"]}",{est["input_tokens_row"]},{est["output_tokens_row"]},{est["rows_per_period"]},"{est["frequency"]}",{est["credits_per_month"]:.4f},{est["cost_per_month"]:.2f},{est["credit_price"]}'
            )
        
        csv_rows.append(f'"TOTAL","","","","","","",{total_monthly_credits:.4f},{total_monthly_cost:.2f},""')
        csv_data = csv_header + "\n".join(csv_rows)
        
        col_btn1, col_btn2, col_btn3, col_btn4 = st.columns([1.5, 1, 1, 1.5])
        with col_btn2:
            st.download_button(
                label="📥 Download CSV",
                data=csv_data,
                file_name="cortex_ai_cost_estimate.csv",
                mime="text/csv",
                key="download_csv"
            )
        with col_btn3:
            if st.button("🗑️ Clear All", key="clear_estimates"):
                st.session_state.saved_estimates = []
                st.rerun()
    
    st.markdown("---")
    
    st.markdown("""
    ### 💡 Cost Optimization Tips
    
    1. **Choose the right model:** Smaller models (claude-haiku-5-5, openai-gpt-5.4-nano, gemma-4-31b) are much cheaper for simple tasks
    2. **Optimize prompts:** Shorter, focused prompts reduce input token costs
    3. **Batch processing:** Process multiple rows in a single query for efficiency
    4. **Use task-specific functions:** AI_SENTIMENT, AI_CLASSIFY are often cheaper than AI_COMPLETE for specific tasks
    5. **Pre-compute embeddings:** Store AI_EMBED results to avoid recomputing
    6. **Filter first:** Apply WHERE clauses before AI functions to reduce rows processed
    7. **Let Snowflake optimize:** The Evaluate & Optimize page finds cheaper model/prompt combinations that keep your quality bar
    """)

# =============================================================================
# PAGE: EVALUATE & OPTIMIZE (AI FUNCTION EXPERIMENTS)
# =============================================================================

EXPERIMENT_SCHEMA = "AI_FUNCTIONS_PLAYGROUND.DEMO"
TRIAGE_DATASET = "AI_FUNCTIONS_PLAYGROUND.DEMO.TICKET_URGENCY_DS"
TRIAGE_SEED_FUNCTION = "AI_FUNCTIONS_PLAYGROUND.DEMO.TRIAGE_TICKET_URGENCY"
TRIAGE_OPTIMIZED_FUNCTION = "AI_FUNCTIONS_PLAYGROUND.DEMO.TRIAGE_TICKET_URGENCY_OPTIMIZED"
# Winner of the second optimization (claude-haiku-5-5 / openai-gpt-5.4-mini / claude-sonnet-5-5, claude-opus-5-5 reflection)
TRIAGE_OPTIMIZED_V2_FUNCTION = "AI_FUNCTIONS_PLAYGROUND.DEMO.TRIAGE_TICKET_URGENCY_OPTIMIZED_V2"
EVAL_DETAIL_FILE_FORMAT = "AI_FUNCTIONS_PLAYGROUND.DEMO.EVAL_DETAIL_JSON_FMT"

# Candidate models on the optimizer allowlist that also respond on this account. The allowlist is enforced when the
# experiment runs, not at CREATE: gemini-4-carbon/hydrogen/neon, grok-4.7, and kimi-k3.1-pro aren't on it, and the
# GPT-5.6 / GPT-6 models are listed but don't respond here.
OPTIMIZER_MODELS = [
    "claude-haiku-5-5",
    "claude-haiku-4-5",
    "claude-sonnet-5-5",
    "claude-sonnet-5",
    "claude-opus-5-5",
    "gemini-3.8-flash",
    "gemini-4-argon",
    "openai-gpt-5.4",
    "openai-gpt-5.4-mini",
    "openai-gpt-5.4-nano",
    "mistral-large3",
    "glm-5.3",
    "gemma-4-31b"
]
OPTIMIZER_DEFAULT_MODELS = ["claude-haiku-5-5", "openai-gpt-5.4-mini", "claude-sonnet-5-5"]
JUDGE_MODELS = ["claude-sonnet-5-5", "claude-opus-5-5", "claude-sonnet-5", "openai-gpt-5.4", "gemini-3.8-flash"]
# Reflection models per algorithm: CoCoEvolve proposes through Cortex Agents, which accepts a narrower list
REFLECTION_MODELS = {
    "gepa": ["claude-opus-5-5", "claude-opus-5", "claude-opus-4-8", "claude-sonnet-5-5"],
    "cocoevolve": ["claude-opus-5", "claude-opus-4-8", "claude-sonnet-5", "openai-gpt-5.4"]
}
OPTIMIZER_ALGORITHMS = {
    "gepa": "GEPA (default) — shows the reflection model one candidate's failures and asks for a fix. Best for straightforward classification, formatting, or extraction.",
    "cocoevolve": "CoCoEvolve — an agent that keeps a strategy ledger, queries search history, and self-tests drafts. Best for harder tasks or when GEPA stops improving."
}
EXPERIMENT_METRICS = {
    "exact_match": "Strict equality of outputs (best for fixed labels)",
    "fuzzy_match": "Token-level overlap — moderate flexibility",
    "contains_match": "Expected answer appears in the output",
    "llm_judge": "An LLM judges correctness (open-ended tasks)"
}
# Approximate proposal iterations per candidate model (per the AI_FUNCTION_OPTIMIZATION docs)
OPTIMIZATION_BUDGETS = {
    "ultra-light": "4–6 iterations per model — quick end-to-end validation",
    "light": "10–15 iterations per model — standard search",
    "medium": "18–27 iterations per model — broader search",
    "heavy": "27–40 iterations per model — broadest search, highest cost",
    "auto": "Snowflake picks (currently resolves to light)"
}

def is_valid_identifier(name):
    """Unquoted Snowflake identifier check for user-entered object names"""
    return bool(re.fullmatch(r"[A-Za-z_][A-Za-z0-9_$]{0,254}", name or ""))

def show_rows(query):
    """Run a SHOW/DESCRIBE command and return plain dicts (raises on error)"""
    return [row.as_dict() for row in session.sql(query).collect()]

@st.cache_data(ttl=60, show_spinner=False)
def list_experiments(experiment_type):
    rows = show_rows(f"SHOW EXPERIMENTS IN SCHEMA {EXPERIMENT_SCHEMA}")
    return sorted([r for r in rows if r.get('type') == experiment_type],
                  key=lambda r: str(r.get('created_on')), reverse=True)

@st.cache_data(ttl=60, show_spinner=False)
def list_runs(experiment_name):
    runs = []
    for r in show_rows(f"SHOW RUNS IN EXPERIMENT {EXPERIMENT_SCHEMA}.{experiment_name}"):
        meta = json.loads(r.get('metadata') or '{}')
        metrics = {k: v.get('value') for k, v in (meta.get('metrics') or {}).items()}
        runs.append({'run': r['name'], 'status': meta.get('status'), 'metrics': metrics,
                     'committed_on': meta.get('committed_on')})
    return runs

@st.cache_data(ttl=300, show_spinner=False)
def run_parameters(experiment_name, run_name):
    rows = show_rows(f"SHOW RUN PARAMETERS IN EXPERIMENT {EXPERIMENT_SCHEMA}.{experiment_name} RUN {run_name}")
    return {r['name']: r['value'] for r in rows}

@st.cache_data(ttl=300, show_spinner=False)
def experiment_spec(experiment_name):
    rows = show_rows(f"DESCRIBE EXPERIMENT {EXPERIMENT_SCHEMA}.{experiment_name}")
    return rows[0].get('spec') if rows else None

@st.cache_data(ttl=60, show_spinner=False)
def experiment_error(experiment_name):
    """Job-level error from DESCRIBE EXPERIMENT's summary (set when the whole experiment fails, even with no runs)"""
    rows = show_rows(f"DESCRIBE EXPERIMENT {EXPERIMENT_SCHEMA}.{experiment_name}")
    try:
        return json.loads(rows[0].get('summary') or '{}').get('error_message') if rows else None
    except (TypeError, ValueError):
        return None

@st.cache_data(ttl=60, show_spinner=False)
def experiment_frontier(experiment_name):
    """Runs on the cost/quality Pareto frontier, from DESCRIBE EXPERIMENT's summary (pareto_frontier_runs)"""
    rows = show_rows(f"DESCRIBE EXPERIMENT {EXPERIMENT_SCHEMA}.{experiment_name}")
    try:
        return set(json.loads(rows[0].get('summary') or '{}').get('pareto_frontier_runs') or []) if rows else set()
    except (TypeError, ValueError):
        return set()

@st.cache_data(ttl=60, show_spinner=False)
def dataset_versions(dataset_name):
    return [r['version'] for r in show_rows(f"SHOW VERSIONS IN DATASET {dataset_name}")]

@st.cache_data(ttl=60, show_spinner=False)
def user_ai_functions():
    return show_rows(f"SHOW USER AI FUNCTIONS IN SCHEMA {EXPERIMENT_SCHEMA}")

def run_sort_key(run_name):
    """SEED first, then ITER_1, ITER_2, ... / EVAL_1, EVAL_2, ... in numeric order"""
    match = re.search(r"(\d+)$", run_name)
    return (0 if run_name == 'SEED' else 1, int(match.group(1)) if match else 0)

def launch_experiment(create_sql, experiment_name):
    """CREATE EXPERIMENT + EXECUTE EXPERIMENT (dispatches async, returns immediately)"""
    session.sql(create_sql).collect()
    session.sql(f"EXECUTE EXPERIMENT {EXPERIMENT_SCHEMA}.{experiment_name}").collect()
    list_experiments.clear()

def describe_ai_function(fq_name):
    """Return (argument signature, return type, body) for a user AI function"""
    short_name = fq_name.split('.')[-1]
    match = next((f for f in user_ai_functions() if f['name'] == short_name), None)
    if not match:
        return None, None, None
    arg_types = re.match(r"[^(]+(\([^)]*\))", match['arguments']).group(1)
    props = {r['property']: r['value'] for r in show_rows(f"DESCRIBE FUNCTION {fq_name}{arg_types}")}
    return props.get('signature'), props.get('returns'), props.get('body')

def experiment_setup_missing():
    """Demo objects the experiment tabs need that don't exist yet"""
    status = check_setup()
    return [name for name in ("SUPPORT_TICKETS", "TRIAGE_TICKET_URGENCY", "TICKET_URGENCY_DS", "EVAL_DETAIL_JSON_FMT")
            if status[name][0] is False]

def show_setup_needed(missing):
    st.warning(f"Missing demo objects: {', '.join(missing)}. Run step 5 of `{SETUP_SCRIPT}` "
               "(or the whole script), then check the **🧰 Setup & status** page.")

def page_ai_eval_optimize():
    show_header()
    
    st.title("🧪 Evaluate & Optimize AI Functions")
    
    st.markdown("""
    Prompts that look good on three examples often fail in production. **AI function experiments** let you measure an AI function 
    against labeled data and then let Snowflake **automatically optimize** it — rewriting prompts, model choice, and pre/post-processing — 
    and report a cost/quality **Pareto frontier**. Everything runs as native SQL `EXPERIMENT` objects.
    
    📖 [AI Function Evaluation & Optimization guide](https://docs.snowflake.com/en/user-guide/snowflake-cortex/ai-function-studio) | 
    [AI_FUNCTION_EVALUATION](https://docs.snowflake.com/en/sql-reference/functions/ai_function_evaluation) | 
    [AI_FUNCTION_OPTIMIZATION](https://docs.snowflake.com/en/sql-reference/functions/ai_function_optimization) | 
    [EXPERIMENT commands](https://docs.snowflake.com/en/sql-reference/sql/experiment)  
    
    *Preview feature. Experiments run on serverless compute (`SERVERLESS_EXPERIMENTS`); the AI calls they make are billed as Cortex tokens.*
    """)
    
    st.markdown("""
    | Step | SQL | What happens |
    |---|---|---|
    | 1. Build | `CREATE AI FUNCTION` + `CREATE DATASET` | A custom AI function wraps an `AI_COMPLETE` prompt; a versioned DATASET snapshots labeled rows |
    | 2. Evaluate | `CREATE EXPERIMENT ... TYPE = 'AI_FUNCTION_EVALUATION'` | Scores any function call or built-in AI expression against ground truth |
    | 3. Optimize | `CREATE EXPERIMENT ... TYPE = 'AI_FUNCTION_OPTIMIZATION'` | Reflective search over prompt/body variants for every model you list, in parallel |
    | 4. Deploy | `CREATE AI FUNCTION ... FROM EXPERIMENT ... RUN ...` | Materializes any optimized candidate as a callable function |
    """)
    
    st.info("""
    **Demo task — ticket urgency triage:** `TRIAGE_TICKET_URGENCY(issue_description)` returns **High / Medium / Low**. 
    Ground truth is the human-assigned `URGENCY` column on the 20 rows of `SUPPORT_TICKETS`, snapshotted as `TICKET_URGENCY_DS` version `v1`.
    """)
    
    section = st.segmented_control(
        "Section",
        ["1 · Build", "2 · Evaluate", "3 · Optimize", "4 · Compare results"],
        default="1 · Build",
        key="eval_opt_section",
        label_visibility="collapsed"
    )
    
    st.markdown("---")
    
    if section == "1 · Build":
        render_eval_build()
    elif section == "2 · Evaluate":
        render_eval_launch()
    elif section == "3 · Optimize":
        render_optimize()
    else:
        render_eval_compare()

def render_eval_build():
    missing = experiment_setup_missing()
    if missing:
        show_setup_needed(missing)
    
    show_example_card(
        "The Seed AI Function",
        "A deliberately simple first-draft prompt. <code>CREATE AI FUNCTION</code> marks it as an AI function so the optimizer can rewrite its body.",
        1
    )
    
    try:
        signature, returns, body = describe_ai_function(TRIAGE_SEED_FUNCTION)
    except Exception as e:
        signature, returns, body = None, None, None
        st.error(f"Error: {e}")
    
    if body:
        st.code(f"CREATE AI FUNCTION {TRIAGE_SEED_FUNCTION}{signature}\nRETURNS {returns}\nAS\n$$\n{body.strip()}\n$$;", language="sql")
    else:
        st.caption(f"Step 5 of `{SETUP_SCRIPT}` creates this function.")
    
    test_ticket = None if not body else st.text_input("Try the function on a ticket:",
                                "Your soup dumplings were incredible! I would love to book your truck for a corporate event.",
                                key="eval_try_ticket")
    if test_ticket is not None and st.button("Run Seed Function", key="eval_try_btn"):
        with st.spinner("Calling AI function..."):
            query = f"SELECT {TRIAGE_SEED_FUNCTION}('{escape_sql_string(test_ticket)}') AS urgency"
            result, error = execute_query(query)
            if result:
                st.metric("Predicted urgency", result[0]['URGENCY'])
                st.code(query, language="sql")
            elif error:
                st.error(f"Error: {error}")
    
    st.markdown("---")
    
    show_example_card(
        "The Labeled DATASET",
        "Experiments read from a versioned <code>DATASET</code> &mdash; an immutable snapshot, so every evaluation and optimization scores against exactly the same rows",
        2
    )
    
    st.code(f"""CREATE DATASET IF NOT EXISTS {TRIAGE_DATASET};

ALTER DATASET {TRIAGE_DATASET}
  ADD VERSION 'v1' FROM (
    SELECT ticket_id, issue_description, urgency
    FROM AI_FUNCTIONS_PLAYGROUND.DEMO.SUPPORT_TICKETS
  );""", language="sql")
    
    if "SUPPORT_TICKETS" in missing:
        return
    
    col1, col2 = st.columns([2, 1])
    with col1:
        rows, error = execute_query(
            "SELECT ticket_id, urgency, issue_description FROM AI_FUNCTIONS_PLAYGROUND.DEMO.SUPPORT_TICKETS ORDER BY ticket_id"
        )
        if rows:
            st.dataframe(rows, hide_index=True)
        elif error:
            st.error(f"Error: {error}")
    with col2:
        dist, _ = execute_query(
            "SELECT urgency, COUNT(*) AS tickets FROM AI_FUNCTIONS_PLAYGROUND.DEMO.SUPPORT_TICKETS GROUP BY urgency ORDER BY urgency"
        )
        if dist:
            st.bar_chart([r.as_dict() for r in dist], x="URGENCY", y="TICKETS", height=250)
        try:
            st.caption(f"Dataset versions: {', '.join(dataset_versions(TRIAGE_DATASET))}")
        except Exception as e:
            st.caption(f"Could not list dataset versions: {e}")
    
    st.caption("💡 Experiments are limited to 1,000 dataset rows; 20–50 labeled rows are enough for fast iteration.")

def render_eval_launch():
    show_example_card(
        "Launch an Evaluation Experiment",
        "<code>query_text</code> is any expression you'd write in a SELECT &mdash; a custom AI function <em>or</em> a built-in AI function call &mdash; "
        "referencing dataset columns by name",
        1
    )
    
    missing = experiment_setup_missing()
    if missing:
        show_setup_needed(missing)
        return
    
    try:
        existing_functions = {f['name'] for f in user_ai_functions()}
    except Exception:
        existing_functions = set()
    
    targets = {"Seed AI function (TRIAGE_TICKET_URGENCY)": f"{TRIAGE_SEED_FUNCTION}(ISSUE_DESCRIPTION)"}
    if TRIAGE_OPTIMIZED_V2_FUNCTION.split('.')[-1] in existing_functions:
        targets["Optimized AI function V2 (TRIAGE_TICKET_URGENCY_OPTIMIZED_V2)"] = f"{TRIAGE_OPTIMIZED_V2_FUNCTION}(ISSUE_DESCRIPTION)"
    if TRIAGE_OPTIMIZED_FUNCTION.split('.')[-1] in existing_functions:
        targets["Optimized AI function (TRIAGE_TICKET_URGENCY_OPTIMIZED)"] = f"{TRIAGE_OPTIMIZED_FUNCTION}(ISSUE_DESCRIPTION)"
    targets["Built-in AI_CLASSIFY (bare labels)"] = "AI_CLASSIFY(ISSUE_DESCRIPTION, ['High', 'Medium', 'Low']):labels[0]::STRING"
    targets["Built-in AI_CLASSIFY (label descriptions + task)"] = (
        "AI_CLASSIFY(ISSUE_DESCRIPTION, ["
        "{'label': 'High', 'description': 'Food safety, illness, allergies, legal threats, double charges, or wrong orders needing immediate action'}, "
        "{'label': 'Medium', 'description': 'Food quality complaints, missing paid extras, or catering and event requests'}, "
        "{'label': 'Low', 'description': 'Compliments, job or franchise inquiries, receipts, and other non-urgent questions'}], "
        "{'task_description': 'Assign the support urgency of a food truck customer ticket'}):labels[0]::STRING"
    )
    targets["Built-in AI_COMPLETE (choose a model)"] = None
    
    col1, col2 = st.columns(2)
    with col1:
        target_label = st.selectbox("What to evaluate:", list(targets.keys()), key="eval_target")
        if targets[target_label] is None:
            eval_model = st.selectbox("Model:", AI_COMPLETE_MODELS, key="eval_complete_model")
            query_text = (f"TRIM(AI_COMPLETE('{eval_model}', 'Classify the urgency of this food truck support ticket as exactly one word: "
                          f"High, Medium, or Low. Ticket: ' || ISSUE_DESCRIPTION, {{'temperature': 0}})::STRING)")
        else:
            query_text = targets[target_label]
    with col2:
        metric = st.selectbox("Metric:", list(EXPERIMENT_METRICS.keys()), key="eval_metric",
                              format_func=lambda m: f"{m} — {EXPERIMENT_METRICS[m]}")
        judge_model = None
        if metric == "llm_judge":
            judge_model = st.selectbox("Judge model:", JUDGE_MODELS,
                                       key="eval_judge_model")
        try:
            versions = dataset_versions(TRIAGE_DATASET)
        except Exception:
            versions = ["v1"]
        version = st.selectbox("Dataset version:", versions, key="eval_dataset_version")
    
    default_name = f"TRIAGE_URGENCY_EVAL_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    experiment_name = st.text_input("Experiment name:", default_name, key="eval_exp_name").strip().upper()
    
    judge_line = f"\n    judge_model: {judge_model}" if judge_model else ""
    indented_query = "\n  ".join(query_text.splitlines())
    create_sql = f"""CREATE EXPERIMENT {EXPERIMENT_SCHEMA}.{experiment_name}
  TYPE = 'AI_FUNCTION_EVALUATION'
  FROM SPECIFICATION $$
query_text: |-
  {indented_query}
metrics:
  - name: {metric}{judge_line}
dataset:
  name: {TRIAGE_DATASET}
  version: {version}
  ground_truth: URGENCY
evaluation:
  num_eval_runs: 1
$$;"""
    
    st.code(create_sql + f"\n\nEXECUTE EXPERIMENT {EXPERIMENT_SCHEMA}.{experiment_name};", language="sql")
    
    if st.button("Launch Evaluation", key="eval_launch_btn", icon=":material/play_arrow:"):
        if not is_valid_identifier(experiment_name):
            st.error("Experiment name must start with a letter or underscore and contain only letters, digits, _ or $.")
        else:
            try:
                with st.spinner("Creating and dispatching experiment..."):
                    launch_experiment(create_sql, experiment_name)
                st.success(f"Evaluation **{experiment_name}** dispatched. It runs in the background (usually 1–3 minutes) — "
                           "open **4 · Compare results** and press Refresh to see the score.")
            except Exception as e:
                st.error(f"Error: {e}")
    
    st.caption("💡 `EXECUTE EXPERIMENT` returns immediately; the work continues in the background. The 20-row dataset keeps each evaluation small.")

def render_optimize():
    show_example_card(
        "Launch an Optimization Experiment",
        "List every model you want to compare in one experiment &mdash; they're optimized concurrently. A reflection model proposes body rewrites; "
        "candidates on the cost/quality Pareto frontier are flagged.",
        1
    )
    
    missing = experiment_setup_missing()
    if missing:
        show_setup_needed(missing)
        return
    
    col1, col2 = st.columns(2)
    with col1:
        models = st.multiselect("Models to optimize for:", OPTIMIZER_MODELS,
                                default=OPTIMIZER_DEFAULT_MODELS, key="opt_models")
        budget = st.segmented_control("Budget:", list(OPTIMIZATION_BUDGETS.keys()), default="ultra-light", key="opt_budget")
        if budget:
            st.caption(OPTIMIZATION_BUDGETS[budget] + ". The budget applies to each selected model separately.")
    with col2:
        strategy = st.selectbox("Strategy:", ["quality_first", "balanced", "cost_first"], key="opt_strategy",
                                help="quality_first: full reflection instructions · balanced: alternates full/compact · cost_first: compact reflection to minimize tokens")
        try:
            versions = dataset_versions(TRIAGE_DATASET)
        except Exception:
            versions = ["v1"]
        version = st.selectbox("Dataset version:", versions, key="opt_dataset_version")
    
    col1, col2 = st.columns(2)
    with col1:
        algorithm = st.segmented_control("Algorithm:", list(OPTIMIZER_ALGORITHMS.keys()), default="gepa", key="opt_algorithm",
                                         format_func=lambda a: {"gepa": "GEPA", "cocoevolve": "CoCoEvolve"}[a]) or "gepa"
        st.caption(OPTIMIZER_ALGORITHMS[algorithm])
    with col2:
        reflection_model = st.selectbox("Reflection model:", REFLECTION_MODELS[algorithm], key=f"opt_reflection_{algorithm}",
                                        help="Drives the search by proposing rewrites — use the most capable model available. "
                                             "CoCoEvolve runs through Cortex Agents, which supports a narrower set of reflection models.")
    
    default_name = f"TRIAGE_URGENCY_OPT_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    experiment_name = st.text_input("Experiment name:", default_name, key="opt_exp_name").strip().upper()
    
    create_sql = f"""CREATE EXPERIMENT {EXPERIMENT_SCHEMA}.{experiment_name}
  TYPE = 'AI_FUNCTION_OPTIMIZATION'
  FROM SPECIFICATION $$
function:
  function_name: {TRIAGE_SEED_FUNCTION}
metrics:
  - name: exact_match
dataset:
  name: {TRIAGE_DATASET}
  version: {version}
  column_mapping:
    argument_mapping:
      ISSUE_DESCRIPTION: ISSUE_DESCRIPTION
    ground_truth: URGENCY
optimization:
  models: [{', '.join(models)}]
  reflection_model: {reflection_model}
  algorithm: {algorithm}
  strategy: {strategy}
  budget: {budget or 'auto'}
$$;"""
    
    st.code(create_sql + f"\n\nEXECUTE EXPERIMENT {EXPERIMENT_SCHEMA}.{experiment_name};", language="sql")
    
    st.warning("Optimization runs many AI_COMPLETE calls per iteration across every selected model, plus the reflection model — "
               "it consumes noticeably more Cortex credits than an evaluation. Start with **ultra-light**.")
    
    if st.button("Launch Optimization", key="opt_launch_btn", icon=":material/rocket_launch:"):
        if not models:
            st.error("Select at least one model.")
        elif not is_valid_identifier(experiment_name):
            st.error("Experiment name must start with a letter or underscore and contain only letters, digits, _ or $.")
        else:
            try:
                with st.spinner("Creating and dispatching experiment..."):
                    launch_experiment(create_sql, experiment_name)
                st.success(f"Optimization **{experiment_name}** dispatched ({budget or 'auto'} budget). "
                           "Runs stay RUNNING until the whole search finishes, then commit together — pick it below and press Refresh in a few minutes.")
            except Exception as e:
                st.error(f"Error: {e}")
    
    st.markdown("---")
    
    show_example_card(
        "Inspect Results and Deploy the Winner",
        "Every candidate is a run: <code>SEED</code> is the original body, <code>ITER_N</code> are rewrites. Scores, relative cost, and the producing model "
        "come from <code>SHOW RUNS</code> / <code>SHOW RUN PARAMETERS</code>.",
        2
    )
    
    try:
        opt_experiments = list_experiments("AI_FUNCTION_OPTIMIZATION")
    except Exception as e:
        st.error(f"Error listing experiments: {e}")
        return
    
    if not opt_experiments:
        st.info("No optimization experiments yet — launch one above.")
        return
    
    col1, col2 = st.columns([4, 1], vertical_alignment="bottom")
    with col1:
        selected_exp = st.selectbox("Optimization experiment:", [e['name'] for e in opt_experiments], key="opt_inspect_exp")
    with col2:
        if st.button("Refresh", key="opt_refresh_btn", icon=":material/refresh:", width="stretch"):
            list_runs.clear()
            list_experiments.clear()
            experiment_error.clear()
            experiment_frontier.clear()
    
    try:
        opt_spec = experiment_spec(selected_exp) or ""
    except Exception:
        opt_spec = ""
    spec_fields = {key: (re.search(rf"^\s*{key}:\s*(.+)$", opt_spec, re.M) or [None, None])[1] for key in ("models", "reflection_model", "algorithm", "budget")}
    if opt_spec:
        st.caption(f"Algorithm: **{spec_fields['algorithm'] or 'gepa (default)'}** · Reflection model: **{spec_fields['reflection_model']}** · "
                   f"Budget: **{spec_fields['budget'] or 'auto'}** · Models: {spec_fields['models'] or 'see spec'}")
    
    try:
        runs = sorted(list_runs(selected_exp), key=lambda r: run_sort_key(r['run']))
    except Exception as e:
        st.error(f"Error reading runs: {e}")
        return
    
    job_error = experiment_error(selected_exp)
    if job_error:
        st.error(f"This optimization failed: {job_error}")
    
    if not runs:
        if not job_error:
            st.info("No runs yet — the optimization is starting. Check back in a minute.")
        return
    
    candidates = []
    frontier_runs = experiment_frontier(selected_exp)
    for r in runs:
        params = run_parameters(selected_exp, r['run']) if r['status'] != 'RUNNING' else {}
        m = r['metrics']
        score = m.get('test_score', m.get('val_score'))
        candidates.append({
            'Run': r['run'],
            'Model': params.get('model', ''),
            'Status': r['status'],
            'Type': params.get('run_type', ''),
            'Parent': params.get('parent_candidate', ''),
            'Score': float(score) if score is not None else None,
            'Relative cost': float(m['cost_compared_to_seed']) if m.get('cost_compared_to_seed') is not None else None,
            'Frontier': '⭐' if r['run'] in frontier_runs or m.get('is_frontier') == 1 else '',
            'function_impl': params.get('function_impl', ''),
            'function_name': params.get('function_name', '')
        })
    
    finished = [c for c in candidates if c['Status'] == 'FINISHED']
    running = [c for c in candidates if c['Status'] == 'RUNNING']
    failed = [c for c in candidates if c['Status'] == 'FAILED']
    scored = [c for c in finished if c['Score'] is not None]
    seed = next((c for c in candidates if c['Run'] == 'SEED'), None)
    best = max(scored, key=lambda c: (c['Score'], -(c['Relative cost'] or 0))) if scored else None
    
    if running:
        st.info(f"⏳ {len(running)} run(s) still running. Press Refresh to update — runs finish in the background.")
    if failed:
        st.warning(f"{len(failed)} run(s) failed: {', '.join(c['Run'] for c in failed)}")
    
    if seed and best and seed['Score'] is not None:
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Seed score", f"{seed['Score']:.0%}", help=f"Seed model: {seed['Model']}")
        col2.metric("Best score", f"{best['Score']:.0%}", delta=f"{(best['Score'] - seed['Score']) * 100:+.0f} pts")
        col3.metric("Best run cost vs seed", f"{best['Relative cost']:.2f}×" if best['Relative cost'] is not None else "—")
        col4.metric("Candidates", len(candidates))
    
    score_label = "test_score" if any('test_score' in r['metrics'] for r in runs) else "val_score"
    st.markdown(f"**Pareto view** — score (`{score_label}`) vs cost relative to the seed (dashed line). Up and to the left is better; ◆ = frontier.")
    chart_rows = [{'Run': c['Run'], 'Relative cost': c['Relative cost'], 'Score': c['Score'], 'Model': c['Model'] or 'seed',
                   'Frontier': 'Pareto frontier' if c['Frontier'] else 'Candidate'}
                  for c in scored if c['Relative cost'] is not None]
    if chart_rows:
        base = alt.Chart(alt.Data(values=chart_rows)).encode(
            x=alt.X('Relative cost:Q', title='Relative cost (seed = 1.0×)'),
            y=alt.Y('Score:Q', title=score_label, scale=alt.Scale(domain=[0, 1.05])),
            color=alt.Color('Model:N'),
            tooltip=['Run:N', 'Model:N', 'Frontier:N', alt.Tooltip('Score:Q', format='.0%'), alt.Tooltip('Relative cost:Q', format='.2f')]
        )
        candidates_layer = base.mark_circle(size=120, opacity=0.8)
        # Frontier runs drawn last, larger and outlined, so near-identical candidates can't hide them
        frontier_layer = base.transform_filter(alt.datum.Frontier == 'Pareto frontier').mark_point(
            shape='diamond', filled=True, size=320, stroke='#111827', strokeWidth=1.5
        )
        seed_rule = alt.Chart(alt.Data(values=[{'x': 1.0}])).mark_rule(strokeDash=[4, 4], color='#94A3B8').encode(x='x:Q')
        st.altair_chart((candidates_layer + frontier_layer + seed_rule).properties(height=320))
    
    st.dataframe([{k: v for k, v in c.items() if k not in ('function_impl', 'function_name')} for c in candidates],
                 hide_index=True,
                 column_config={
                     'Score': st.column_config.ProgressColumn('Score', min_value=0.0, max_value=1.0, format="percent"),
                     'Relative cost': st.column_config.NumberColumn('Relative cost', format="%.2f×")
                 })
    
    if score_label == "val_score":
        st.caption("⚠️ Scores are on the optimizer's validation split of this 20-row dataset — with no held-out test set, "
                   "treat improvements as optimistic and confirm with a fresh evaluation on new labeled tickets.")
    
    deployable = [c for c in finished if c['function_impl']]
    if not deployable:
        return
    
    default_idx = next((i for i, c in enumerate(deployable) if best and c['Run'] == best['Run']), 0)
    selected_run = st.selectbox(
        "Inspect a candidate:",
        [c['Run'] for c in deployable],
        index=default_idx,
        key="opt_inspect_run",
        format_func=lambda run: next(
            f"{c['Run']} · {c['Model']} · {c['Score']:.0%} · {c['Relative cost']:.2f}× cost {c['Frontier']}"
            if c['Score'] is not None and c['Relative cost'] is not None else c['Run']
            for c in deployable if c['Run'] == run
        )
    )
    candidate = next(c for c in deployable if c['Run'] == selected_run)
    
    with st.expander(f"Function body for {selected_run} ({candidate['Model']})", expanded=False):
        st.code(candidate['function_impl'], language="sql")
    
    source_function = candidate['function_name'] or TRIAGE_SEED_FUNCTION
    try:
        signature, returns, _ = describe_ai_function(source_function)
    except Exception:
        signature, returns = None, None
    
    if not signature:
        st.caption(f"Could not read the signature of {source_function}; deploy is unavailable.")
        return
    
    col1, col2 = st.columns([3, 1], vertical_alignment="bottom")
    with col1:
        new_name = st.text_input("Deploy as function:", f"{source_function.split('.')[-1]}_OPTIMIZED", key="opt_deploy_name").strip().upper()
    deploy_sql = (f"CREATE OR REPLACE AI FUNCTION {EXPERIMENT_SCHEMA}.{new_name}{signature}\n"
                  f"  RETURNS {returns}\n"
                  f"  FROM EXPERIMENT {EXPERIMENT_SCHEMA}.{selected_exp} RUN {selected_run};")
    st.code(deploy_sql, language="sql")
    
    confirm = st.checkbox(f"I understand this replaces {EXPERIMENT_SCHEMA}.{new_name} if it already exists", key="opt_deploy_confirm")
    with col2:
        deploy_clicked = st.button("Deploy", key="opt_deploy_btn", icon=":material/publish:", width="stretch", disabled=not confirm)
    
    if deploy_clicked:
        if not is_valid_identifier(new_name):
            st.error("Function name must start with a letter or underscore and contain only letters, digits, _ or $.")
        elif new_name == source_function.split('.')[-1]:
            st.error("Choose a new name — deploying over the seed function would change the baseline of future optimizations.")
        else:
            try:
                session.sql(deploy_sql).collect()
                user_ai_functions.clear()
                st.success(f"Deployed **{EXPERIMENT_SCHEMA}.{new_name}** from {selected_exp} / {selected_run}. "
                           "Evaluate it in **2 · Evaluate** to confirm the improvement.")
            except Exception as e:
                st.error(f"Error: {e}")

def render_eval_compare():
    show_example_card(
        "Compare Evaluation Experiments",
        "Each evaluation is its own experiment; its score lives in <code>SHOW RUNS</code> metadata and its configuration in <code>DESCRIBE EXPERIMENT</code>",
        1
    )
    
    if st.button("Refresh", key="eval_refresh_btn", icon=":material/refresh:"):
        list_runs.clear()
        list_experiments.clear()
        experiment_error.clear()
    
    try:
        eval_experiments = list_experiments("AI_FUNCTION_EVALUATION")
    except Exception as e:
        st.error(f"Error listing experiments: {e}")
        return
    
    if not eval_experiments:
        st.info("No evaluation experiments yet — launch one in **2 · Evaluate**.")
        return
    
    summary = []
    for exp in eval_experiments:
        try:
            runs = sorted(list_runs(exp['name']), key=lambda r: run_sort_key(r['run']))
            spec = experiment_spec(exp['name']) or ""
        except Exception as e:
            summary.append({'Experiment': exp['name'], 'Status': f"error: {e}"})
            continue
        query_match = re.search(r"query_text:\s*(?:\|-?\s*\n\s*)?(.+)", spec)
        metric_match = re.search(r"-\s*name:\s*(\S+)", spec)
        scores = [float(r['metrics']['score']) for r in runs if r['status'] == 'FINISHED' and 'score' in r['metrics']]
        statuses = {r['status'] for r in runs}
        summary.append({
            'Experiment': exp['name'],
            'Evaluated': query_match.group(1).strip() if query_match else '',
            'Metric': metric_match.group(1) if metric_match else '',
            'Status': ', '.join(sorted(s for s in statuses if s)) or ('FAILED' if experiment_error(exp['name']) else 'PENDING'),
            'Score': sum(scores) / len(scores) if scores else None,
            # Repeated runs (num_eval_runs > 1) show the run-to-run spread of non-deterministic model output
            'Score range': f"{min(scores):.0%}–{max(scores):.0%}" if len(scores) > 1 else '',
            'Runs': ', '.join(r['run'] for r in runs),
            'Created': str(exp.get('created_on', ''))[:19]
        })
    
    scored = [s for s in summary if s.get('Score') is not None]
    if scored:
        # Strip the shared name prefix (e.g. TRIAGE_URGENCY_EVAL_) so bar labels stay readable
        common = os.path.commonprefix([s['Experiment'] for s in scored]) if len(scored) > 1 else ''
        common = common[:common.rfind('_') + 1] if '_' in common else ''
        st.bar_chart(
            [{'Experiment': s['Experiment'][len(common):] or s['Experiment'], 'Score': s['Score']} for s in scored],
            x='Experiment', y='Score', horizontal=True, height=max(160, 45 * len(scored))
        )
    st.dataframe(summary, hide_index=True,
                 column_config={'Score': st.column_config.ProgressColumn('Score', min_value=0.0, max_value=1.0, format="percent")})
    
    if any(s.get('Status') in ('RUNNING', 'PENDING') for s in summary):
        st.info("⏳ Some evaluations are still running — press Refresh in a minute.")
    
    st.markdown("---")
    
    show_example_card(
        "Per-Row Results: Where Did It Go Wrong?",
        "Each run writes an <code>eval_detail.json</code> artifact, read with a quoted <code>snow://experiment/...</code> path and a named JSON file format",
        2
    )
    
    finished_exps = [s['Experiment'] for s in summary if s.get('Score') is not None]
    if not finished_exps:
        st.caption("Per-row details appear once an evaluation finishes.")
        return
    
    col1, col2 = st.columns([3, 1], vertical_alignment="bottom")
    with col1:
        detail_exp = st.selectbox("Evaluation experiment:", finished_exps, key="eval_detail_exp")
    with col2:
        failures_only = st.toggle("Misses only", value=True, key="eval_detail_failures")
    
    detail_run = next((r['run'] for r in sorted(list_runs(detail_exp), key=lambda r: run_sort_key(r['run']))
                       if r['status'] == 'FINISHED'), None)
    if not detail_run:
        return
    
    where_clause = "WHERE $1:metric_score::FLOAT < 1" if failures_only else ""
    detail_query = f"""SELECT 
    $1:row_id::INT AS row_id,
    REPLACE($1:input_text::STRING, 'ISSUE_DESCRIPTION: ', '') AS ticket,
    $1:expected::STRING AS expected,
    $1:predicted::STRING AS predicted,
    $1:metric_score::FLOAT AS score
FROM 'snow://experiment/{detail_exp}/versions/{detail_run}/eval_detail.json'
    (FILE_FORMAT => '{EVAL_DETAIL_FILE_FORMAT}')
{where_clause}
ORDER BY row_id"""
    
    try:
        # SnowURL paths take the unqualified experiment name and resolve it against the session schema
        session.sql(f"USE SCHEMA {EXPERIMENT_SCHEMA}").collect()
        detail_rows = [row.as_dict() for row in session.sql(detail_query).collect()]
        if detail_rows:
            st.dataframe(detail_rows, hide_index=True)
        else:
            st.success("No misses — every row matched the ground truth.")
        st.code(f"USE SCHEMA {EXPERIMENT_SCHEMA};\n\n{detail_query};", language="sql")
    except Exception as e:
        st.error(f"Could not read per-row details: {e}")

# =============================================================================
# MAIN APP ROUTING
# =============================================================================

def main():
    # Route to the appropriate page
    if current_page == "home":
        page_home()
    elif current_page == "setup_status":
        page_setup_status()
    elif current_page == "ai_complete":
        page_ai_complete()
    elif current_page == "ai_translate":
        page_ai_translate()
    elif current_page == "ai_sentiment":
        page_ai_sentiment()
    elif current_page == "ai_extract":
        page_ai_extract()
    elif current_page == "ai_classify":
        page_ai_classify()
    elif current_page == "ai_filter":
        page_ai_filter()
    elif current_page == "ai_similarity":
        page_ai_similarity()
    elif current_page == "ai_embed":
        page_ai_embed()
    elif current_page == "ai_redact":
        page_ai_redact()
    elif current_page == "ai_transcribe":
        page_ai_transcribe()
    elif current_page == "ai_parse_document":
        page_ai_parse_document()
    elif current_page == "ai_summarize":
        page_ai_summarize()
    elif current_page == "ai_summarize_agg":
        page_ai_summarize_agg()
    elif current_page == "ai_agg":
        page_ai_agg()
    elif current_page == "helper_functions":
        page_helper_functions()
    elif current_page == "pricing_calculator":
        page_pricing_calculator()
    elif current_page == "ai_eval_optimize":
        page_ai_eval_optimize()
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; padding: 30px; background: linear-gradient(135deg, #F8FAFC 0%, #E8EEF2 100%); border-radius: 12px; margin-top: 40px;'>
        <p style='font-size: 18px; font-weight: 600; color: #1E293B; margin-bottom: 8px;'>
            ❄️ Snowflake Cortex AI Functions Playground ❄️
        </p>
        <p style='color: #64748b; font-size: 14px; margin-bottom: 0;'>
            Built with Snowflake Cortex AI | Powered by Streamlit in Snowflake
        </p>
        <p style='color: #64748b; font-size: 12px; margin-top: 8px;'>
            🍔 Tasty Bytes Demo Data | 14 Cortex AI Functions + 4 Helper Functions + Pricing Calculator + AI Function Experiments
        </p>
    </div>
    """, unsafe_allow_html=True)

# Run the app
if __name__ == "__main__":
    main()
