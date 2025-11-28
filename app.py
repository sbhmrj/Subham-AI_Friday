import streamlit as st
import yaml
import json
import markdown
import base64
import requests


# ----------------------------
# Streamlit Page Setup
# ----------------------------
st.set_page_config(
    page_title="Data Pipeline Documentation Generator (Ollama)",
    layout="wide",
    page_icon="🛠️"
)

st.title("📘 Data Pipeline Documentation Generator (Ollama)")
st.write(
    "Generate pipeline documentation using a local LLM via Ollama."
)


# ----------------------------
# Sidebar – Model select
# ----------------------------
st.sidebar.header("🧠 LLM Configuration (Ollama)")

# Fetch installed models
def get_ollama_models():
    try:
        res = requests.get("http://localhost:11434/api/tags").json()
        return [m["name"] for m in res["models"]]
    except:
        return ["llama3", "llama2", "qwen2", "mistral"]

model_name = st.sidebar.selectbox(
    "Choose Ollama Model",
    get_ollama_models()
)

st.sidebar.info("Make sure Ollama is running:\n\n`ollama serve`")


# ----------------------------
# File Upload UI
# ----------------------------
st.header("📄 Upload Pipeline Files")

metadata_file = st.file_uploader(
    "Upload Metadata (YAML or JSON)",
    type=["yaml", "yml", "json"],
    accept_multiple_files=False
)

code_files = st.file_uploader(
    "Upload Code Files",
    type=["py", "sql", "scala", "java"],
    accept_multiple_files=True
)


# ----------------------------
# Helper Functions
# ----------------------------
def load_metadata(file):
    if file.name.endswith((".yaml", ".yml")):
        return yaml.safe_load(file.read().decode("utf-8"))
    elif file.name.endswith(".json"):
        return json.loads(file.read().decode("utf-8"))
    return None


def read_code_files(files):
    combined = ""
    for f in files:
        combined += f"\n\n# ---- FILE: {f.name} ----\n"
        combined += f.read().decode("utf-8")
    return combined


def build_prompt(metadata, code):
    return f"""
You are a senior data engineer and technical writer.

Generate complete, clean, production-quality documentation for a data pipeline.

Use the pipeline metadata and code comments provided.

Metadata:
{metadata}

Code:
{code}

Output the documentation in **Markdown**, including:
- Executive summary
- Schedule / Owners
- Pipeline diagram (ASCII)
- Stage descriptions (Input, Output, Logic)
- Data quality rules (infer if needed)
- Example SQL queries
- Table dictionary (infer from metadata)
- Assumptions & limitations
"""


# ----------------------------
# LLM via Ollama
# ----------------------------
def generate_docs_ollama(model, prompt):
    url = "http://localhost:11434/api/chat"

    payload = {
        "model": model,
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "stream": False
    }

    try:
        response = requests.post(url, json=payload)
        data = response.json()
        return data["message"]["content"]
    except Exception as e:
        return f"Error: {e}"


# ----------------------------
# Download Button Helper
# ----------------------------
def download_button(label, content, filename):
    b64 = base64.b64encode(content.encode()).decode()
    href = f'<a href="data:file/text;base64,{b64}" download="{filename}">{label}</a>'
    st.markdown(href, unsafe_allow_html=True)


# ----------------------------
# Generate Documentation Button
# ----------------------------
if st.button("🚀 Generate Documentation"):
    if not metadata_file:
        st.error("Please upload metadata before generating documentation.")
    else:
        with st.spinner("🧠 Generating documentation using Ollama..."):

            metadata = load_metadata(metadata_file)
            code_text = read_code_files(code_files) if code_files else ""
            prompt = build_prompt(metadata, code_text)

            # Run via Ollama
            docs_md = generate_docs_ollama(model_name, prompt)
            docs_html = markdown.markdown(docs_md)

            st.success("Documentation generated successfully!")

            tab_md, tab_html = st.tabs(["📝 Markdown Output", "🌐 HTML Output"])

            with tab_md:
                st.code(docs_md, language="markdown")

            with tab_html:
                st.markdown(docs_html, unsafe_allow_html=True)

            st.divider()

            st.markdown("### 📥 Download")
            download_button("⬇ Download Markdown", docs_md, "documentation.md")
            download_button("⬇ Download HTML", docs_html, "documentation.html")