# Updated Streamlit app with robust import handling and user-friendly messages
# Save this as app.py (replace your existing file). This version will show a clear
# message in Streamlit when dependencies are missing (instead of raising a raw
# ImportError), and it avoids any incorrect use of Python import lines in
# requirements.txt.

# NOTE: Do NOT put Python code (e.g. `from foo import Bar`) inside
# requirements.txt — requirements.txt should contain package names only.

import sys
import traceback

try:
    import streamlit as st
except Exception:
    # If Streamlit is missing, we can't show the UI; print a clear message and exit
    print("Missing dependency: streamlit. Run: pip install streamlit")
    raise

# Defer heavy/optional imports until after we initialize Streamlit so the user
# sees clear guidance inside the app UI if something is missing.

st.set_page_config(page_title="SIWS College FAQ Chatbot", page_icon="🎓", layout="centered")

st.title("🎓 SIWS College FAQ Chatbot")
st.markdown("Ask anything about **courses, fees, timings, placements, or facilities** at SIWS College.")

# Helper to attempt imports and report missing packages
def try_import(module_name, package_hint=None):
    try:
        module = __import__(module_name)
        return module, None
    except Exception as e:
        pkg = package_hint or module_name
        return None, pkg

# Some imports use submodules or different package names; handle them explicitly
missing_pkgs = []

# langchain and community
try:
    from langchain_community.embeddings import HuggingFaceEmbeddings
    from langchain_community.vectorstores import FAISS
    from langchain.docstore.document import Document
    from langchain.chains import RetrievalQA
    from langchain_community.llms import HuggingFacePipeline
except Exception:
    missing_pkgs.append("langchain-community")

# langchain core (sometimes separate package)
try:
    import langchain
except Exception:
    missing_pkgs.append("langchain")

# Hugging Face / transformers / sentence-transformers / faiss / torch
try:
    from transformers import pipeline
except Exception:
    missing_pkgs.append("transformers")

try:
    # sentence-transformers provides the sentence-transformers models used by
    # HuggingFaceEmbeddings under the hood
    import sentence_transformers  # noqa: F401
except Exception:
    # If HuggingFaceEmbeddings is available this may not be strictly required,
    # but in many environments it's needed.
    missing_pkgs.append("sentence-transformers")

try:
    import faiss  # noqa: F401
except Exception:
    # faiss-cpu is the usual package name for CPU builds
    missing_pkgs.append("faiss-cpu")

try:
    import torch  # noqa: F401
except Exception:
    missing_pkgs.append("torch")

# If any package is missing, show a clear Streamlit message and stop
if missing_pkgs:
    st.error("Some Python packages required by this app are not installed.")
    st.write(
        "Missing packages detected: `" + "`, `".join(missing_pkgs) + "`"
    )
    st.write("\nTo install them, run (in your environment):")
    st.code("pip install " + " ".join(missing_pkgs))
    st.markdown(
        "**Important:** Make sure your `requirements.txt` contains *package names* only,\n"
        "for example `langchain-community`, `transformers`, `sentence-transformers`,\n"
        "and **not** Python import statements like `from pkg import Class`."
    )
    st.stop()

# If we reach here, all imports succeeded (or at least the above checks didn't
# add to missing_pkgs). Re-import the modules for actual use to ensure names are present.
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.docstore.document import Document
from langchain.chains import RetrievalQA
from langchain_community.llms import HuggingFacePipeline
from transformers import pipeline

# ---------------- FAQ Data ----------------
faq_data = [
    {"question": "Tell me about B.Com at SIWS",
     "answer": "Eligibility: Passed Std. XII (HSC) from any recognized board. Fees: ₹10,265/year. Duration: 3 years. Timings: 9 AM – 12 PM."},

    {"question": "Tell me about BMS at SIWS",
     "answer": "Eligibility: Std. XII with 45% (Open) or 40% (Reserved), first attempt. Admission via MAH-CET. Fees: ₹47,765/year. Duration: 3 years. Timings: 12 PM – 3 PM."},

    {"question": "Tell me about B.Sc IT at SIWS",
     "answer": "Eligibility: Std. XII Science with Mathematics, 45% (Open) or 40% (Reserved). Fees: ₹33,765/year. Duration: 3 years. Timings: 1 PM – 4 PM."},

    {"question": "Tell me about BA at SIWS",
     "answer": "Eligibility: Std. XII (HSC) from any recognized board. Fees: ₹10,000/year. Duration: 3 years. Timings: 9 AM – 12 PM."},

    {"question": "Tell me about M.Com at SIWS",
     "answer": "Eligibility: Passed B.Com, BMS, BBI, or BAF with 50% aggregate. Fees: ₹16,050/year. Duration: 2 years. Timings: 3 PM – 6 PM."},

    {"question": "Tell me about M.Sc IT at SIWS",
     "answer": "Eligibility: Passed B.Sc in IT, CS, Data Science, or AI. Fees: ₹41,150/year. Duration: 2 years. Timings: 1 PM – 4 PM."},

    {"question": "How can I apply for admission?",
     "answer": "Apply online via the SIWS College website. Admission is merit-based or via entrance exams. Forms release in May, merit list in June, classes begin in July."},

    {"question": "What documents are required for admission?",
     "answer": "Required documents: Std. XII marksheet, leaving certificate, caste certificate (if applicable), passport-size photos, and Aadhaar card."},

    {"question": "What facilities does SIWS College provide?",
     "answer": "Facilities include library (15,000+ books, 80,000+ e-resources), computer labs, gymkhana, canteen, smart classrooms, and Wi-Fi campus."},

    {"question": "Does SIWS College have hostels?",
     "answer": "No, SIWS does not offer on-campus hostels. Students can find PGs and private accommodations nearby."},

    {"question": "How is the placement at SIWS College?",
     "answer": "Placement rate ~70%. Average package ₹2 LPA, highest ₹7 LPA. Recruiters include TCS, L&T, Capgemini, Oracle, and media.net."},

    {"question": "Are internships available at SIWS?",
     "answer": "Yes, the placement cell helps students find internships in IT, finance, media, and biotech sectors."},

    {"question": "What clubs and events are at SIWS?",
     "answer": "SIWS has NSS, cultural club, tech club, sports teams, and annual fests like 'Synergy'. Seminars and workshops are held regularly."},

    {"question": "Where is SIWS College located?",
     "answer": "SIWS is located at Plot No. 337, Sewree-Wadala Estate, Major R. Parameshwaran Marg, Wadala, Mumbai – 400031."},

    {"question": "What are the college timings?",
     "answer": "College runs Monday to Saturday, 9 AM to 5 PM. Each department has specific lecture slots."}
]

# ---------------- Prepare Documents ----------------
docs = [Document(page_content=f["answer"], metadata={"question": f["question"]}) for f in faq_data]

# ---------------- Embeddings with device fix ----------------
# Force CPU usage by model kwargs to avoid GPU-related errors in some hosts
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2",
    model_kwargs={"device": "cpu"}
)

# ---------------- FAISS Vector Store ----------------
# Wrap creation in try/except to provide helpful message if faiss installation failed
try:
    vectorstore = FAISS.from_documents(docs, embeddings)
except Exception as e:
    st.error("Failed to create FAISS vectorstore. This usually means faiss is not installed or incompatible with the host.")
    st.write("Detailed error:")
    st.code(traceback.format_exc())
    st.stop()

# ---------------- QA Model (FLAN-T5 Small) ----------------
# Use CPU pipeline explicitly (device=-1)
try:
    qa_pipeline = pipeline("text2text-generation", model="google/flan-t5-small", device=-1)
    llm = HuggingFacePipeline(pipeline=qa_pipeline)
except Exception:
    st.error("Failed to initialize HuggingFace pipeline. Make sure 'transformers' and 'torch' are installed and compatible.")
    st.write("Detailed error:")
    st.code(traceback.format_exc())
    st.stop()

# ---------------- QA Chain ----------------
try:
    qa_chain = RetrievalQA.from_chain_type(
        llm=llm,
        retriever=vectorstore.as_retriever(search_kwargs={"k": 3}),
        chain_type="stuff",
        return_source_documents=True
    )
except Exception:
    st.error("Failed to build the RetrievalQA chain. See traceback below.")
    st.code(traceback.format_exc())
    st.stop()

# ---------------- Streamlit UI ----------------
# Sidebar Quick Links
st.sidebar.title("📌 Quick FAQs")
quick_links = [
    "B.Com course details",
    "M.Sc IT eligibility",
    "Placement stats",
    "Hostel info",
    "Admission process",
    "Campus clubs and events"
]
for item in quick_links:
    st.sidebar.markdown(f"- {item}")

# Main Input Box
query = st.text_input("💬 Type your question here:")

if st.button("Get Answer") and query:
    with st.spinner("Finding the best answer..."):
        try:
            result = qa_chain(query)
        except Exception:
            st.error("Error while running the QA chain. See traceback below.")
            st.code(traceback.format_exc())
            st.stop()

        answer = result.get("result", "")
        source_docs = result.get("source_documents", [])

    if source_docs:
        matched_question = source_docs[0].metadata.get("question", "")
        st.success(f"**Answer:** {answer}")
        st.info(f"📌 Based on: *{matched_question}*")
    else:
        st.warning("Sorry, I couldn't find an answer to that. Try rephrasing your question.")

# End of app
