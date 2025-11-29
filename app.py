import streamlit as st
import json
import os
from datetime import datetime
from typing import Dict, List, Any

from dotenv import load_dotenv
from openai import OpenAI

#
# ---------- App & Theme Setup ----------
#

load_dotenv()

st.set_page_config(
    page_title="Cross-Domain Prompt Engineering Toolkit",
    page_icon="✨",
    layout="wide",
)

# Simple dark-ish styling tweaks
st.markdown(
    """
    <style>
    body, .stApp {
        background-color: #0e1117;
        color: #e5e5e5;
    }
    .stMarkdown, .stTextInput, .stTextArea, .stSelectbox, .stButton, .stRadio {
        color: #e5e5e5 !important;
    }
    .prompt-card {
        border: 1px solid #31333f;
        border-radius: 0.5rem;
        padding: 1rem;
        background-color: #111827;
    }
    .section-header {
        margin-top: 0.5rem;
        margin-bottom: 0.5rem;
    }
    /* Button spacing improvements */
    .stButton > button {
        margin-top: 0.25rem;
        margin-bottom: 0.25rem;
    }
    /* Container spacing */
    .element-container {
        margin-bottom: 0.5rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


#
# ---------- Helpers ----------
#

@st.cache_resource
def get_openai_client() -> OpenAI | None:
    # Try Streamlit secrets first (for Streamlit Cloud), then environment variable
    api_key = None
    try:
        # Check Streamlit secrets (for Streamlit Cloud deployment)
        if "OPENAI_API_KEY" in st.secrets:
            api_key = st.secrets["OPENAI_API_KEY"]
    except:
        pass
    
    # Fallback to environment variable (for local development)
    if not api_key:
        api_key = os.getenv("OPENAI_API_KEY")
    
    if not api_key:
        st.error("⚠️ OPENAI_API_KEY not found. Please set it in Streamlit Secrets (Cloud) or .env file (local).")
        return None
    return OpenAI(api_key=api_key)


@st.cache_data
def load_templates() -> Dict[str, Any] | None:
    try:
        with open("templates.json", "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        st.error("❌ templates.json not found in project root.")
        return None


def load_history() -> List[Dict[str, Any]]:
    if os.path.exists("history.json"):
        try:
            with open("history.json", "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []
    return []


def append_history(entry: Dict[str, Any]) -> None:
    history = load_history()
    history.append(entry)
    with open("history.json", "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2, ensure_ascii=False)


def build_prompt(pattern: str, variables: List[str], values: Dict[str, str]) -> str:
    prompt = pattern
    for var in variables:
        prompt = prompt.replace(f"{{{{{var}}}}}", values.get(var, ""))
    return prompt


def get_prompt_snippets() -> Dict[str, str]:
    return {
        "Role Prompting": (
            "You are an expert in this domain. Provide clear, concise, and "
            "actionable insights tailored to the user's needs.\n"
        ),
        "Chain of Thought": (
            "Think through the problem step by step. Explain your reasoning "
            "clearly before giving the final answer.\n"
        ),
        "Output Format": (
            "Format your response using clear headings and bullet points. "
            "Use markdown where helpful.\n"
        ),
        "Constraints & Safety": (
            "Ensure the response is safe, unbiased, and does not provide "
            "harmful, illegal, or medical advice beyond general information.\n"
        ),
    }


def ensure_session_defaults() -> None:
    defaults = {
        "mode": "Single",
        "prompt_single": "",
        "prompt_a": "",
        "prompt_b": "",
        "last_output_single": "",
        "last_output_a": "",
        "last_output_b": "",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


#
# ---------- Sidebar ----------
#

templates = load_templates()

with st.sidebar:
    st.markdown("### ✨ Cross-Domain Prompt Engineering Toolkit")
    st.markdown("#### 🎛 Workspace Controls")

    page = st.radio("Navigation", ["🏠 Home", "📜 History"], index=0)

    st.markdown("---")
    if not templates:
        st.stop()

    domains = [d["name"] for d in templates["domains"]]
    selected_domain = st.selectbox("🎯 Domain", domains)

    # Filter selected domain
    domain_data = next(
        (d for d in templates["domains"] if d["name"] == selected_domain), None
    )

    # Model selection
    st.markdown("#### 🤖 Model")
    model_name = st.selectbox(
        "Choose model",
        ["gpt-4o-mini", "gpt-4o"],
        help="gpt-4o-mini is cheaper & faster. gpt-4o is more capable.",
    )

    # Mode selection
    st.markdown("#### 🧪 Mode")
    mode = st.radio("Mode", ["Single", "A/B Compare"], horizontal=False)
    st.session_state.mode = mode


#
# ---------- Home Page ----------
#

ensure_session_defaults()

if page == "🏠 Home":
    st.markdown("### ✨ Cross-Domain Prompt Engineering Toolkit")
    st.markdown("#### Select your domain, build prompts, and compare outputs")
    st.markdown("---")

    if not domain_data:
        st.warning("Please select a domain from the sidebar.")
        st.stop()

    # Use case selection
    use_cases = domain_data["use_cases"]
    use_case_titles = [u["title"] for u in use_cases]

    selected_use_case_title = st.selectbox("🧩 Use Case", use_case_titles)
    use_case_data = next(
        (u for u in use_cases if u["title"] == selected_use_case_title), None
    )

    if not use_case_data:
        st.stop()

    st.markdown("### 📘 Template Description")
    st.info(f"**{use_case_data['title']}** — {use_case_data['description']}")

    variables = use_case_data["variables"]
    pattern = use_case_data["pattern"]

    st.markdown("---")

    # Split layout
    col_left, col_right = st.columns(2)

    #
    # ----- Left: Variable Inputs + Advanced toggle -----
    #
    with col_left:
        st.markdown("### 🔧 Fill Required Fields", help="Update to see live preview")
        values: Dict[str, str] = {}
        for var in variables:
            label = var.replace("_", " ").title()
            if var == "code_snippet":
                values[var] = st.text_area(
                    label,
                    height=140,
                    placeholder=f"Enter {label.lower()}...",
                )
            else:
                values[var] = st.text_area(
                    label,
                    height=80,
                    placeholder=f"Enter {label.lower()}...",
                )

        enable_advanced = st.checkbox("✍️ Enable Advanced Editing", value=False)

    #
    # ----- Right: Prompt Preview / Editors -----
    #
    base_prompt = build_prompt(pattern, variables, values)

    snippets = get_prompt_snippets()

    # SINGLE MODE UI
    if mode == "Single":
        with col_right:
            st.markdown("### 👀 Prompt Preview / Edit (Single)")
            st.markdown('<div class="prompt-card">', unsafe_allow_html=True)

            if enable_advanced:
                if not st.session_state.prompt_single:
                    st.session_state.prompt_single = base_prompt

                st.session_state.prompt_single = st.text_area(
                    "📝 Edit Prompt",
                    value=st.session_state.prompt_single,
                    height=280,
                )
                effective_prompt = st.session_state.prompt_single
            else:
                st.code(base_prompt or "# Prompt will appear here as you type...", language="text")
                effective_prompt = base_prompt

            st.markdown("</div>", unsafe_allow_html=True)

            # Prompt patterns library
            with st.expander("🔧 Prompt Patterns Library"):
                st.caption("Click to append helpful prompt patterns.")
                cols_pp = st.columns(2)
                for i, (name, text) in enumerate(snippets.items()):
                    with cols_pp[i % 2]:
                        if st.button(name, key=f"pp_single_{name}"):
                            if enable_advanced:
                                st.session_state.prompt_single = (
                                    (st.session_state.prompt_single or "").rstrip()
                                    + "\n\n"
                                    + text
                                )
                            else:
                                st.info(
                                    "Enable **Advanced Editing** to insert patterns into the prompt."
                                )

            # Save & export & copy for Single
            st.markdown("### 💾 Save & Export")
            
            with st.container():
                # Save button - full width
                if st.button("📥 Save Prompt", use_container_width=True, type="primary"):
                    if not effective_prompt.strip():
                        st.warning("Cannot save an empty prompt.")
                    else:
                        entry = {
                            "timestamp": datetime.now().isoformat(),
                            "domain": selected_domain,
                            "use_case": selected_use_case_title,
                            "mode": "Single",
                            "model": model_name,
                            "prompt_a": effective_prompt,
                            "prompt_b": "",
                            "output_a": st.session_state.last_output_single,
                            "output_b": "",
                        }
                        append_history(entry)
                        st.success("✅ Prompt saved to history.")
                
                st.markdown("---")
                
                # Export buttons - horizontal layout
                st.markdown("**Export Options:**")
                txt_name = f"prompt_single_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                exp_col1, exp_col2, exp_col3 = st.columns(3)
                
                with exp_col1:
                    st.download_button(
                        "📄 Export .txt",
                        data=effective_prompt,
                        file_name=f"{txt_name}.txt",
                        mime="text/plain",
                        use_container_width=True,
                    )
                with exp_col2:
                    st.download_button(
                        "📝 Export .md",
                        data=f"```text\n{effective_prompt}\n```",
                        file_name=f"{txt_name}.md",
                        mime="text/markdown",
                        use_container_width=True,
                    )
                with exp_col3:
                    st.download_button(
                        "📋 Export .json",
                        data=json.dumps(
                            {
                                "domain": selected_domain,
                                "use_case": selected_use_case_title,
                                "prompt": effective_prompt,
                                "model": model_name,
                            },
                            indent=2,
                            ensure_ascii=False,
                        ),
                        file_name=f"{txt_name}.json",
                        mime="application/json",
                        use_container_width=True,
                    )
                
                st.markdown("---")
                
                # Copy button - full width
                if st.button("📋 Copy Prompt", use_container_width=True):
                    st.info(
                        "💡 Select the prompt above and press **Ctrl+C** (or Cmd+C on Mac) to copy."
                    )

        st.markdown("---")
        st.markdown("### 📤 Model Output (Single)")

        client = get_openai_client()
        if client is None:
            st.warning("Configure OPENAI_API_KEY in your .env file to generate outputs.")
        else:
            if st.button("🚀 Generate Output", type="primary"):
                if not effective_prompt.strip():
                    st.warning("Please fill the fields to generate a prompt first.")
                else:
                    with st.spinner("Calling OpenAI..."):
                        try:
                            resp = client.chat.completions.create(
                                model=model_name,
                                messages=[{"role": "user", "content": effective_prompt}],
                            )
                            out = resp.choices[0].message.content
                            st.session_state.last_output_single = out
                        except Exception as e:
                            st.error(f"❌ Error from OpenAI: {e}")

        st.text_area(
            "📌 Model Output",
            value=st.session_state.last_output_single,
            height=260,
        )

        col_o1, col_o2 = st.columns(2)
        with col_o1:
            if st.button("📋 Copy Output"):
                st.info("Select the text above and press **Ctrl+C / Cmd+C** to copy.")
        with col_o2:
            if st.session_state.last_output_single:
                st.download_button(
                    "💾 Download Output",
                    data=st.session_state.last_output_single,
                    file_name=f"output_single_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                    mime="text/plain",
                )

    # A/B COMPARE UI
    else:
        with col_right:
            st.markdown("### 🧪 A/B Prompt Editors")

            # Initialize from base_prompt if empty
            if not st.session_state.prompt_a:
                st.session_state.prompt_a = base_prompt
            if not st.session_state.prompt_b:
                st.session_state.prompt_b = base_prompt

            subcol_a, subcol_b = st.columns(2)
            with subcol_a:
                st.markdown("**Prompt A**")
                st.session_state.prompt_a = st.text_area(
                    "Prompt A",
                    value=st.session_state.prompt_a,
                    key="prompt_a_editor",
                    height=220,
                    label_visibility="collapsed",
                )
            with subcol_b:
                st.markdown("**Prompt B**")
                st.session_state.prompt_b = st.text_area(
                    "Prompt B",
                    value=st.session_state.prompt_b,
                    key="prompt_b_editor",
                    height=220,
                    label_visibility="collapsed",
                )

            with st.expander("🔧 Prompt Patterns Library"):
                target = st.radio(
                    "Insert into:",
                    ["Prompt A", "Prompt B"],
                    horizontal=True,
                )
                cols_pp = st.columns(2)
                for i, (name, text) in enumerate(snippets.items()):
                    with cols_pp[i % 2]:
                        if st.button(name, key=f"pp_ab_{name}"):
                            if target == "Prompt A":
                                st.session_state.prompt_a = (
                                    (st.session_state.prompt_a or "").rstrip()
                                    + "\n\n"
                                    + text
                                )
                            else:
                                st.session_state.prompt_b = (
                                    (st.session_state.prompt_b or "").rstrip()
                                    + "\n\n"
                                    + text
                                )

            st.markdown("### 💾 Save & Export (A/B)")

            with st.container():
                # Save button - full width
                if st.button("📥 Save A/B Setup", key="save_ab", use_container_width=True, type="primary"):
                    if not (
                        (st.session_state.prompt_a or "").strip()
                        or (st.session_state.prompt_b or "").strip()
                    ):
                        st.warning("Cannot save empty prompts.")
                    else:
                        entry = {
                            "timestamp": datetime.now().isoformat(),
                            "domain": selected_domain,
                            "use_case": selected_use_case_title,
                            "mode": "A/B",
                            "model": model_name,
                            "prompt_a": st.session_state.prompt_a,
                            "prompt_b": st.session_state.prompt_b,
                            "output_a": st.session_state.last_output_a,
                            "output_b": st.session_state.last_output_b,
                        }
                        append_history(entry)
                        st.success("✅ A/B prompts saved to history.")

                st.markdown("---")
                
                # Export buttons - horizontal layout
                st.markdown("**Export Options:**")
                base_name = f"ab_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                exp_col1, exp_col2 = st.columns(2)
                
                with exp_col1:
                    st.download_button(
                        "📝 Export A/B (.txt)",
                        data=(
                            "Prompt A:\n"
                            + (st.session_state.prompt_a or "")
                            + "\n\nPrompt B:\n"
                            + (st.session_state.prompt_b or "")
                        ),
                        file_name=f"{base_name}.txt",
                        mime="text/plain",
                        key="export_txt",
                        use_container_width=True,
                    )
                with exp_col2:
                    st.download_button(
                        "📄 Export A/B (.json)",
                        data=json.dumps(
                            {
                                "domain": selected_domain,
                                "use_case": selected_use_case_title,
                                "model": model_name,
                                "prompt_a": st.session_state.prompt_a,
                                "prompt_b": st.session_state.prompt_b,
                            },
                            indent=2,
                            ensure_ascii=False,
                        ),
                        file_name=f"{base_name}.json",
                        mime="application/json",
                        key="export_json",
                        use_container_width=True,
                    )

                st.markdown("---")
                
                # Copy buttons - horizontal layout
                st.markdown("**Copy Options:**")
                copy_col1, copy_col2 = st.columns(2)
                with copy_col1:
                    if st.button("📋 Copy Prompt A", key="copy_a", use_container_width=True):
                        st.info("💡 Select Prompt A text above and press **Ctrl+C / Cmd+C**.")
                with copy_col2:
                    if st.button("📋 Copy Prompt B", key="copy_b", use_container_width=True):
                        st.info("💡 Select Prompt B text above and press **Ctrl+C / Cmd+C**.")

        st.markdown("---")
        st.markdown("### 📤 A/B Model Outputs")

        client = get_openai_client()
        if client is None:
            st.warning("Configure OPENAI_API_KEY in your .env file to run comparisons.")
        else:
            if st.button("🧪 Run A/B Compare", type="primary"):
                if not (
                    (st.session_state.prompt_a or "").strip()
                    or (st.session_state.prompt_b or "").strip()
                ):
                    st.warning("Provide at least one non-empty prompt (A or B).")
                else:
                    with st.spinner("Calling OpenAI for A/B comparison..."):
                        try:
                            if (st.session_state.prompt_a or "").strip():
                                resp_a = client.chat.completions.create(
                                    model=model_name,
                                    messages=[
                                        {
                                            "role": "user",
                                            "content": st.session_state.prompt_a,
                                        }
                                    ],
                                )
                                st.session_state.last_output_a = (
                                    resp_a.choices[0].message.content
                                )
                            if (st.session_state.prompt_b or "").strip():
                                resp_b = client.chat.completions.create(
                                    model=model_name,
                                    messages=[
                                        {
                                            "role": "user",
                                            "content": st.session_state.prompt_b,
                                        }
                                    ],
                                )
                                st.session_state.last_output_b = (
                                    resp_b.choices[0].message.content
                                )
                        except Exception as e:
                            st.error(f"❌ Error from OpenAI: {e}")

        out_col_a, out_col_b = st.columns(2)
        with out_col_a:
            st.markdown("#### 🅰 Output A")
            st.text_area(
                "Output A",
                value=st.session_state.last_output_a,
                height=240,
                label_visibility="collapsed",
            )
            if st.session_state.last_output_a:
                st.download_button(
                    "💾 Download A",
                    data=st.session_state.last_output_a,
                    file_name=f"output_a_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                    mime="text/plain",
                    key="download_a",
                )

        with out_col_b:
            st.markdown("#### 🅱 Output B")
            st.text_area(
                "Output B",
                value=st.session_state.last_output_b,
                height=240,
                label_visibility="collapsed",
            )
            if st.session_state.last_output_b:
                st.download_button(
                    "💾 Download B",
                    data=st.session_state.last_output_b,
                    file_name=f"output_b_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                    mime="text/plain",
                    key="download_b",
                )


#
# ---------- History Page ----------
#

elif page == "📜 History":
    st.markdown("### 📜 Saved Prompts & Runs")
    st.markdown("View previously saved prompts, A/B setups, and outputs.")
    st.markdown("---")

    history = load_history()
    if not history:
        st.info("📭 No history yet. Use the Home page to save prompts.")
    else:
        # Most recent first
        history = list(reversed(history))

        for i, entry in enumerate(history):
            header = (
                f"📅 {entry.get('timestamp', 'Unknown')}"
                f" — {entry.get('use_case', 'Unknown')} "
                f"({entry.get('domain', 'Unknown')}) "
                f"[{entry.get('mode', 'Single')}]"
            )
            with st.expander(header, expanded=(i == 0)):
                st.markdown(f"**Domain:** {entry.get('domain', 'N/A')}")
                st.markdown(f"**Use Case:** {entry.get('use_case', 'N/A')}")
                st.markdown(f"**Mode:** {entry.get('mode', 'N/A')}")
                st.markdown(f"**Model:** {entry.get('model', 'N/A')}")

                if entry.get("prompt_a"):
                    st.markdown("**Prompt A:**")
                    st.code(entry["prompt_a"], language="text")
                if entry.get("prompt_b"):
                    st.markdown("**Prompt B:**")
                    st.code(entry["prompt_b"], language="text")

                if entry.get("output_a"):
                    st.markdown("**Output A:**")
                    st.text_area(
                        "Output A",
                        value=entry["output_a"],
                        height=180,
                        key=f"hist_out_a_{i}",
                        label_visibility="collapsed",
                    )
                if entry.get("output_b"):
                    st.markdown("**Output B:**")
                    st.text_area(
                        "Output B",
                        value=entry["output_b"],
                        height=180,
                        key=f"hist_out_b_{i}",
                        label_visibility="collapsed",
                    )

                col_h1, col_h2 = st.columns(2)
                with col_h1:
                    if st.button("📋 Copy Prompt A", key=f"hist_copy_pa_{i}"):
                        st.info("Select Prompt A above and press Ctrl+C / Cmd+C.")
                with col_h2:
                    if st.button("📋 Copy Prompt B", key=f"hist_copy_pb_{i}"):
                        st.info("Select Prompt B above and press Ctrl+C / Cmd+C.")


