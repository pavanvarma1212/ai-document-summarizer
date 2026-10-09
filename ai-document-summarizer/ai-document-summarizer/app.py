import streamlit as st
from dotenv import load_dotenv
from ocr_service import extract_text_from_image
from ai_service import summarize_text
from export_service import (
    create_export_bundle,
    create_summary_image,
    create_summary_pdf,
)
from history_service import get_recent_history, initialize_history, save_history
from image_service import prepare_image

load_dotenv()

st.set_page_config(
    page_title="AI Document Summarizer",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="collapsed",
)
initialize_history()

# -------------------- CSS DESIGN --------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
    --bg: #050d27;
    --panel: #07152f;
    --line: #173b82;
    --cyan: #08d7ff;
    --purple: #803cff;
    --white: #f5f7ff;
    --muted: #b3c9f5;
}

html, body, [class*="css"] {
    font-family: Inter, sans-serif;
}

.stApp {
    background:
      radial-gradient(ellipse at 0% 0%, #5526c5 0%, transparent 13%),
      radial-gradient(ellipse at 100% 16%, #102f88 0%, transparent 18%),
      radial-gradient(ellipse at 2% 80%, #102f85 0%, transparent 17%),
      radial-gradient(ellipse at 98% 100%, #342080 0%, transparent 17%),
      linear-gradient(120deg, #07132f, #030a20 72%, #07122e);
    color: var(--white);
}

header[data-testid="stHeader"] {
    background: transparent;
}
#MainMenu, footer {visibility: hidden;}

.block-container {
    max-width: 100%;
    padding: 18px 24px 28px;
}

h1, h2, h3, p, label, span {
    color: var(--white);
}

.brand {
    display:flex;
    align-items:center;
    gap:13px;
}
.brand-icon {
    width:49px;
    height:49px;
    display:flex;
    justify-content:center;
    align-items:center;
    border-radius:14px;
    font-size:29px;
    background:linear-gradient(135deg,#09d9ff,#813aff);
    box-shadow:0 0 25px #5a45ff50;
}
.brand-name {font-size:21px;font-weight:800;}
.brand-sub {font-size:13px;color:#b5ccff;margin-top:4px;}

.pill {
    display:inline-block;
    background:#101f4a;
    border:1px solid #294b9b;
    border-radius:24px;
    padding:8px 13px;
    font-size:11px;
    white-space:nowrap;
}

.hero-title {
    text-align:center;
    font-size:clamp(25px,2.3vw,38px);
    font-weight:800;
    line-height:1.2;
    letter-spacing:-1px;
    margin:0;
}
.gradient {
    background:linear-gradient(90deg,#13d8ff,#6f91ff,#c065ff);
    -webkit-background-clip:text;
    -webkit-text-fill-color:transparent;
}
.hero-sub {
    text-align:center;
    color:#c4d6ff;
    font-size:14px;
    margin-top:12px;
}
.hero-symbol {
    margin:0 auto 12px;
    display:flex;
    align-items:center;
    justify-content:center;
    width:66px;
    height:66px;
    border-radius:50%;
    background:linear-gradient(135deg,#154080,#4522a6);
    border:1px solid #244b91;
    font-size:32px;
    box-shadow:0 0 30px #395cff30;
}
.feature {
    display:flex;
    align-items:center;
    gap:12px;
    margin:20px 0;
}
.feature-icon {
    min-width:49px;
    height:49px;
    display:flex;
    align-items:center;
    justify-content:center;
    border-radius:50%;
    font-size:23px;
    background:linear-gradient(135deg,#5525f3,#1644a3);
    border:1px solid #425be4;
}
.feature-title {font-size:13px;font-weight:700;color:#a8ddff;}
.feature-desc {font-size:12px;line-height:1.65;color:#bdd0f5;margin-top:3px;}

.upload-box {
    text-align:center;
    border:2px dashed #7548ff;
    border-radius:17px;
    padding:21px 10px;
    margin-top:12px;
    background:linear-gradient(135deg,#10204acc,#091735dd);
}
.upload-icon {font-size:36px;color:#12d7ff;}
.upload-title {font-size:15px;font-weight:700;margin-top:5px;}
.upload-sub {font-size:13px;color:#7bdcff;margin-top:7px;}
.file-tags {font-size:11px;color:#d3dfff;margin-top:14px;}

.artwork {
    text-align:center;
    padding-top:50px;
}
.artwork-doc {
    font-size:88px;
    filter:drop-shadow(0 0 25px #305dff);
}
.artwork-label {color:#c7b7ff;font-size:13px;}

.workspace-title {
    display:flex;
    align-items:center;
    gap:8px;
    font-weight:700;
    font-size:12px;
    margin-bottom:13px;
}
.workspace-icon {
    display:inline-flex;
    align-items:center;
    justify-content:center;
    background:linear-gradient(135deg,#a44aff,#4b27f4);
    border-radius:7px;
    width:27px;
    height:27px;
    font-size:17px;
}
.mini-pill {
    margin-left:auto;
    font-size:8px;
    white-space:nowrap;
    color:#e2eaff;
    background:#102253;
    border:1px solid #25468c;
    border-radius:15px;
    padding:5px 7px;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    background:linear-gradient(145deg,#071630f5,#040d22f5);
    border:1px solid #173b82;
    border-radius:17px;
    padding:15px;
    box-shadow:0 0 22px #00000020;
}

div[data-testid="stFileUploader"] {
    background:#0a1940;
    border:1px dashed #6652ff;
    border-radius:11px;
    padding:8px;
}
div[data-testid="stFileUploader"] section {
    background:transparent;
}
div[data-testid="stFileUploader"] button {
    background:linear-gradient(100deg,#783aff,#00bfe9);
    border:0;
    color:white;
    border-radius:8px;
}

div[data-testid="stRadio"] > div {
    gap:5px;
}
div[data-testid="stRadio"] label {
    background:#10234d;
    border:1px solid #243f83;
    border-radius:9px;
    padding:8px;
}
div[data-testid="stRadio"] label p {
    font-size:12px;
}

.stButton > button {
    width:100%;
    min-height:43px;
    border:0;
    border-radius:9px;
    background:linear-gradient(100deg,#8138ff,#4262ff,#00c7f1);
    color:white;
    font-weight:700;
}
.stButton > button:hover {
    color:white;
    border:1px solid #6ceaff;
    box-shadow:0 0 20px #00cfff35;
}
div[data-testid="stDownloadButton"] button {
    width:100%;
    background:linear-gradient(100deg,#803cff,#00c6ee);
    color:white;
    border:0;
    border-radius:9px;
    font-weight:700;
}

.section-label {
    font-size:12px;
    font-weight:700;
    color:#dce7ff;
    margin:10px 0;
}
.muted {font-size:11px;color:#a8c4f5;}
.success {
    background:#063b3b;
    color:#73ffda;
    padding:10px;
    border:1px solid #08796d;
    border-radius:9px;
    font-size:12px;
    margin-bottom:12px;
}
.summary-card {
    background:linear-gradient(145deg,#2c197f,#101b4e);
    border:1px solid #9149ff;
    border-radius:12px;
    padding:15px;
    margin:5px 0 12px;
}
.summary-heading {font-size:16px;font-weight:700;margin-bottom:12px;}
.summary-text {
    font-size:13px;
    line-height:1.7;
    overflow-wrap:anywhere;
    white-space:pre-wrap;
}
.step-card {
    background:#0c1b40;
    border:1px solid #23488c;
    border-radius:12px;
    padding:17px;
    margin:12px 0;
}
div[data-testid="stTextArea"] textarea {
    background:#081735;
    color:white;
    border:1px solid #294b91;
}
hr {border-color:#20376c;}

@media(max-width:950px) {
    .block-container {padding:12px;}
    .artwork {padding-top:10px;}
    .feature {margin:10px 0;}
}
</style>
""", unsafe_allow_html=True)


def panel_heading():
    st.markdown("""
    <div class="workspace-title">
      <span class="workspace-icon">▤</span>
      <span>AI Document Summarizer</span>
      <span class="mini-pill">✦ OCR + Groq AI</span>
    </div>
    """, unsafe_allow_html=True)


def clear_results():
    st.session_state.pop("summary", None)
    st.session_state.pop("extracted_text", None)


# -------------------- HEADER --------------------
head_left, head_right = st.columns([3, 1])

with head_left:
    st.markdown("""
    <div class="brand">
      <div class="brand-icon">▤</div>
      <div>
        <div class="brand-name">AI Document Summarizer</div>
        <div class="brand-sub">Extract · Summarize · Get Insights</div>
      </div>
    </div>
    """, unsafe_allow_html=True)

with head_right:
    st.markdown(
        '<div style="text-align:right;padding-top:9px">'
        '<span class="pill">✦ Powered by OCR + Groq AI</span></div>',
        unsafe_allow_html=True
    )


# -------------------- HERO ROW --------------------
feature_col, hero_col, artwork_col = st.columns(
    [1.05, 3.4, 1.05],
    gap="medium"
)

with feature_col:
    st.markdown("""
    <div style="padding-top:20px">
      <div class="feature">
        <div class="feature-icon">ϟ</div>
        <div><div class="feature-title">Fast & Accurate</div>
        <div class="feature-desc">Get reliable results<br>in seconds</div></div>
      </div>
      <div class="feature">
        <div class="feature-icon" style="background:linear-gradient(135deg,#00a7ef,#1450b5)">⬟</div>
        <div><div class="feature-title">Secure</div>
        <div class="feature-desc">Your data stays<br>protected</div></div>
      </div>
      <div class="feature">
        <div class="feature-icon" style="background:linear-gradient(135deg,#00bba8,#086b91)">✦</div>
        <div><div class="feature-title">Multiple Options</div>
        <div class="feature-desc">Short, Medium &<br>Detailed summaries</div></div>
      </div>
    </div>
    """, unsafe_allow_html=True)

with hero_col:
    st.markdown("""
    <div style="text-align:center;padding-top:8px">
      <div class="hero-symbol">📄</div>
      <h1 class="hero-title">Turn Document Images into<br>
      <span class="gradient">Clear & Useful Summaries</span></h1>
      <div class="hero-sub">
        Upload an image of your document, and let AI do the rest.
      </div>
    </div>
    <div class="upload-box">
      <div class="upload-icon">☁</div>
      <div class="upload-title">Drag & Drop your image here</div>
      <div class="upload-sub">or click Browse files</div>
      <div class="file-tags">JPG &nbsp;&nbsp; JPEG &nbsp;&nbsp; PNG</div>
    </div>
    """, unsafe_allow_html=True)

    uploaded_file = st.file_uploader(
        "Browse files",
        type=["jpg", "jpeg", "png"],
        key="document_uploader",
        label_visibility="collapsed"
    )

with artwork_col:
    st.markdown("""
    <div class="artwork">
      <div class="artwork-doc">📑</div>
      <div class="artwork-label">↘ AI Summary ✨</div>
    </div>
    """, unsafe_allow_html=True)


st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)


# -------------------- THREE DASHBOARD PANELS --------------------
left, middle, right = st.columns([1.05, 0.95, 1.05], gap="small")

with left:
    with st.container(border=True):
        panel_heading()

        st.markdown('<div class="section-label">↥ Upload your document</div>',
                    unsafe_allow_html=True)

        if uploaded_file:
            st.markdown('<div class="section-label">Document preview</div>',
                        unsafe_allow_html=True)
            # Compact preview; aspect ratio is preserved.
            st.image(uploaded_file, width=300)
            st.caption(
                f"📄 {uploaded_file.name} · {uploaded_file.size / 1024:.1f} KB"
            )

        st.markdown('<div class="section-label">✦ Choose summary length</div>',
                    unsafe_allow_html=True)

        summary_length = st.radio(
            "Summary length",
            ["Short", "Medium", "Detailed"],
            index=1,
            horizontal=True,
            label_visibility="collapsed"
        )

        st.caption({
            "Short": "2–3 sentences",
            "Medium": "1 paragraph with key points",
            "Detailed": "Headings and key points"
        }[summary_length])

        summary_language = st.selectbox(
            "Indian language (22 scheduled languages)",
            [
                "English",
                "Assamese",
                "Bengali",
                "Bodo",
                "Dogri",
                "Gujarati",
                "Hindi",
                "Kannada",
                "Kashmiri",
                "Konkani",
                "Maithili",
                "Malayalam",
                "Manipuri (Meitei)",
                "Marathi",
                "Nepali",
                "Odia",
                "Punjabi",
                "Sanskrit",
                "Santali",
                "Sindhi",
                "Tamil",
                "Telugu",
                "Urdu",
            ],
            index=6,
            key="summary_language",
            help=(
                "India has no constitutionally designated national language. "
                "These are the 22 languages listed in the Eighth Schedule "
                "of the Constitution."
            ),
        )

        process_clicked = st.button(
            "✦  Extract Text & Summarize",
            disabled=uploaded_file is None,
            use_container_width=True
        )


with middle:
    with st.container(border=True):
        panel_heading()

        if process_clicked and uploaded_file:
            clear_results()

            try:
                with st.status(
                    "Processing your document...",
                    expanded=True
                ) as status:
                    st.write("Step 1: Extracting text with OCR.space...")
                    prepared_image = prepare_image(uploaded_file)
                    extracted_text = extract_text_from_image(prepared_image)

                    if not extracted_text or not extracted_text.strip():
                        status.update(
                            label="No readable text found",
                            state="error"
                        )
                        st.error("Try uploading a clearer image.")
                    else:
                        st.session_state["extracted_text"] = extracted_text

                        st.write(
                            "Step 2: Generating your summary with Groq AI..."
                        )
                        summary = summarize_text(
                            extracted_text,
                            summary_length,
                            summary_language,
                        )

                        save_history(
                            uploaded_file.name,
                            summary_length,
                            extracted_text,
                            summary,
                            summary_language,
                        )
                        st.session_state["summary"] = summary
                        status.update(
                            label="Summary generated successfully!",
                            state="complete"
                        )
                        st.rerun()

            except Exception as error:
                st.error(f"Processing failed: {error}")
        else:
            st.markdown("""
            <div style="text-align:center;padding:45px 8px">
              <div style="font-size:50px">✨</div>
              <h3>Ready to summarize?</h3>
              <div class="muted">Your processing status will appear here.</div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("""
        <div class="step-card">
          💡 <b>For best results</b>
          <div class="muted" style="line-height:1.9;margin-top:8px">
          • Use a clear, readable image<br>
          • Avoid blurry photos<br>
          • Keep the document fully visible
          </div>
        </div>
        """, unsafe_allow_html=True)


with right:
    with st.container(border=True):
        panel_heading()

        summary = st.session_state.get("summary")
        extracted_text = st.session_state.get("extracted_text")

        if summary:
            st.markdown(
                '<div class="success">✓ &nbsp; Summary generated successfully!</div>',
                unsafe_allow_html=True
            )

            st.markdown("""
            <div class="summary-card">
              <div class="summary-heading">✦ AI-Generated Summary</div>
            """, unsafe_allow_html=True)

            st.markdown(
                '<div class="summary-text">' +
                # Escape HTML-sensitive characters in generated content.
                summary.replace("&", "&amp;")
                       .replace("<", "&lt;")
                       .replace(">", "&gt;") +
                '</div></div>',
                unsafe_allow_html=True
            )

            download_format = st.selectbox(
                "Choose download format",
                ["PDF", "JPG", "PNG", "TXT", "ZIP (summary + extracted text)"],
                key="download_format",
            )
            if download_format == "PDF":
                download_data = create_summary_pdf(summary)
                download_name = "ai_document_summary.pdf"
                download_mime = "application/pdf"
            elif download_format == "JPG":
                download_data = create_summary_image(summary, "JPEG")
                download_name = "ai_document_summary.jpg"
                download_mime = "image/jpeg"
            elif download_format == "PNG":
                download_data = create_summary_image(summary, "PNG")
                download_name = "ai_document_summary.png"
                download_mime = "image/png"
            elif download_format == "TXT":
                download_data = summary
                download_name = "ai_document_summary.txt"
                download_mime = "text/plain"
            else:
                download_data = create_export_bundle(
                    summary,
                    extracted_text or "",
                )
                download_name = "ai_document_summary.zip"
                download_mime = "application/zip"

            st.download_button(
                f"⬇ Download {download_format}",
                data=download_data,
                file_name=download_name,
                mime=download_mime,
                use_container_width=True
            )

            with st.expander("📄 View Extracted Text"):
                st.text_area(
                    "Extracted text",
                    value=extracted_text or "",
                    height=220,
                    label_visibility="collapsed"
                )
                st.download_button(
                    "Download Extracted Text",
                    data=extracted_text or "",
                    file_name="extracted_text.txt",
                    mime="text/plain",
                    use_container_width=True
                )
        else:
            st.markdown("""
            <div style="text-align:center;padding:45px 8px">
              <div style="font-size:50px">🪄</div>
              <h3>Your summary appears here</h3>
              <div class="muted" style="line-height:1.8">
              Upload a document and click Extract Text & Summarize.
              Your summary and extracted text will appear here.
              </div>
            </div>
            """, unsafe_allow_html=True)


with st.expander("🕘 Recent summaries"):
    recent_summaries = get_recent_history()
    if recent_summaries:
        for record in recent_summaries:
            title = (
                f"{record['filename']} · "
                f"{str(record['created_at'])[:16].replace('T', ' ')}"
            )
            with st.container(border=True):
                st.markdown(f"**{title}**")
                st.caption(
                    f"Length: {record['summary_length']} · "
                    f"Language: {record['summary_language']}"
                )
                st.write(record["summary"])
                st.download_button(
                    "Download saved summary",
                    data=record["summary"],
                    file_name="ai_document_summary.txt",
                    mime="text/plain",
                    key=f"history_download_{record['id']}",
                )
    else:
        st.caption("Completed summaries will appear here.")


st.markdown("""
<div style="text-align:center;padding:18px 0 0;color:#829bd0;font-size:11px">
AI Document Summarizer · OCR.space + Groq AI
</div>
""", unsafe_allow_html=True)