import streamlit as st
import pandas as pd

from src.model import MODEL_PATH, model_status, predict
from src.preprocessing import normalize_brand, normalize_component, MODEL_FEATURES
from src.decision_engine import assess_decision
from src.evidence_engine import load_vendor_evidence, lookup_evidence, survey_summary
from src.economic import economic_analysis
from src.lifecycle import lifecycle_analysis
from src.environmental import environmental_analysis
from src.llm import explain_with_claude, fallback_explanation
from src.report import build_html_report

st.set_page_config(
    page_title="Smart Laptop Repair vs Replacement",
    page_icon="💻",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
.block-container {max-width: 1180px; padding-top: 2rem; padding-bottom: 3rem;}
.hero {padding: 2rem 2.2rem; border: 1px solid rgba(128,128,128,.25);
       border-radius: 22px; background: linear-gradient(135deg, rgba(49,51,63,.08), rgba(255,255,255,.02));
       margin-bottom: 1.2rem;}
.hero h1 {margin-bottom:.25rem; font-size:2.35rem;}
.hero p {font-size:1.08rem; opacity:.82;}
.card {padding:1.2rem 1.3rem; border:1px solid rgba(128,128,128,.22);
       border-radius:16px; height:100%; background:rgba(128,128,128,.035);}
.result {padding:1.8rem; border-radius:20px; border:2px solid rgba(128,128,128,.25);
         text-align:center; margin:1rem 0;}
.small {font-size:.88rem; opacity:.72;}
.badge {display:inline-block; padding:.25rem .65rem; border-radius:999px;
        background:rgba(128,128,128,.12); margin:.15rem;}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
  <h1>💻 Smart Laptop Repair vs Replacement Decision Support System</h1>
  <p>Evidence-Based Economic, Lifecycle and Environmental Decision Support</p>
  <p class="small">A frozen research model provides the ML prediction. Research evidence is shown separately and is never silently used to replace the ML result.</p>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.header("Navigation")
    page = st.radio(
        "Go to",
        ["Home", "Laptop Assessment", "Decision Result", "Economic Analysis",
         "Lifecycle Analysis", "Environmental Impact", "Research Evidence", "About the Model"],
    )
    st.divider()
    st.caption("Research configuration")
    st.metric("ML threshold", "0.53")
    st.caption("Final validated model: Logistic Regression")
    st.caption("Primary ML features: brand, component, vendor")

vendor_df = load_vendor_evidence()
status = model_status()

if "assessment" not in st.session_state:
    st.session_state.assessment = None
if "explanation" not in st.session_state:
    st.session_state.explanation = None

if page == "Home":
    st.subheader("What this system does")
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown('<div class="card"><h3>🤖 ML prediction</h3><p>Uses the frozen Logistic Regression pipeline and threshold 0.53.</p></div>', unsafe_allow_html=True)
    with c2:
        st.markdown('<div class="card"><h3>💰 Economic evidence</h3><p>Compares the actual repair and replacement costs you provide. Missing costs remain missing.</p></div>', unsafe_allow_html=True)
    with c3:
        st.markdown('<div class="card"><h3>🌱 Sustainability evidence</h3><p>Uses the notebook’s qualitative lifecycle/environmental framework. No invented CO₂ values are produced.</p></div>', unsafe_allow_html=True)
    st.markdown("### How to use")
    st.write("1. Enter your laptop information.  2. Click **Assess Laptop**.  3. Review ML, economic, lifecycle and environmental evidence.  4. Optionally generate a Claude explanation or download an HTML report.")
    if not status["exists"]:
        st.warning("The final fitted model artifact is not included yet. Complete the one-time Colab export and place `final_model.joblib` in `models/` before using the assessment.")
    else:
        st.success("Model artifact found. Verification must still pass before the app is treated as production-ready.")

elif page == "Laptop Assessment":
    st.subheader("Laptop Assessment")
    st.info("Only brand, problem/component, and evidence-source vendor are ML inputs. Laptop model/name, age, years used, daily usage, costs and budget are collected for context/reporting; they do not become extra ML features.")

    with st.form("assessment_form"):
        a, b = st.columns(2)
        with a:
            brand = st.text_input("Laptop brand *", placeholder="e.g., Dell")
            laptop_name = st.text_input("Laptop model / name", placeholder="e.g., Inspiron 15")
            age = st.number_input("Laptop age / years used *", min_value=0.0, max_value=50.0, value=3.0, step=0.5)
            usage = st.number_input("Daily usage (hours/day)", min_value=0.0, max_value=24.0, value=4.0, step=0.5)
        with b:
            component_label = st.selectbox(
                "Problem / component *",
                ["Battery", "SSD/HDD", "RAM", "Display", "Keyboard",
                 "Charging Port", "Motherboard", "Cooling/Fan",
                 "General performance / Other"],
            )
            vendor_choice = st.selectbox(
                "Research evidence source",
                ["Unknown", "Vendor 1", "Vendor 2"],
                help="This is optional. If Unknown is selected, vendor evidence is not used for the profile.",
            )
            repair_cost_text = st.text_input("Repair cost (BDT, optional)", placeholder="e.g., 2500 or Don't know")
            replacement_cost_text = st.text_input("Comparable replacement cost (BDT, optional)", placeholder="e.g., 50000 or Don't know")
            budget_text = st.text_input("Replacement budget (BDT, optional)", placeholder="e.g., 40000 or Don't know")

        submitted = st.form_submit_button("🔍 Assess Laptop", type="primary", use_container_width=True)

    if submitted:
        errors = []
        if not str(brand).strip():
            errors.append("Please enter the laptop brand.")
        if age < 0:
            errors.append("Laptop age cannot be negative.")
        if usage < 0 or usage > 24:
            errors.append("Daily usage must be between 0 and 24 hours.")
        def parse_optional_cost(text, label):
            text = str(text).strip().lower()
            if text in {"", "no", "none", "na", "n/a", "unknown", "don't know", "dont know", "not sure", "-"}:
                return None
            try:
                value = float(text.replace(",", "").replace("bdt", "").strip())
            except ValueError:
                errors.append(f"{label}: enter a number or 'Don't know'.")
                return None
            if value < 0:
                errors.append(f"{label} cannot be negative.")
                return None
            return value

        repair_cost = parse_optional_cost(repair_cost_text, "Repair cost")
        replacement_cost = parse_optional_cost(replacement_cost_text, "Replacement cost")
        budget = parse_optional_cost(budget_text, "Replacement budget")

        if errors:
            for e in errors:
                st.error(e)
        elif not status["exists"]:
            st.error("The fitted model artifact is missing. Run the one-time Colab export first. The deployed app never trains the model.")
        else:
            vendor = {"Unknown": "unknown", "Vendor 1": "vendor_1", "Vendor 2": "vendor_2"}[vendor_choice]
            component = normalize_component(component_label)
            profile = {
                "brand": normalize_brand(brand),
                "laptop_name": laptop_name.strip() or "Not provided",
                "component": component,
                "component_display": component_label,
                "vendor": vendor,
                "laptop_age_years": float(age),
                "daily_usage_hours": float(usage),
                "repair_cost_bdt": None if repair_cost is None else float(repair_cost),
                "replacement_cost_bdt": None if replacement_cost is None else float(replacement_cost),
                "budget_bdt": None if budget is None else float(budget),
            }
            ml = predict(profile)
            economic = economic_analysis(profile["repair_cost_bdt"], profile["replacement_cost_bdt"])
            evidence = lookup_evidence(vendor_df, component, vendor)
            lifecycle = lifecycle_analysis(evidence, profile["laptop_age_years"])
            environmental = environmental_analysis(lifecycle)
            decision = assess_decision(ml, economic)
            result = {
                "profile": profile,
                "ml": ml,
                "economic": economic,
                "evidence": evidence,
                "lifecycle": lifecycle,
                "environmental": environmental,
                "decision": decision,
            }
            st.session_state.assessment = result
            st.session_state.explanation = None
            st.success("Assessment completed. Open **Decision Result** from the sidebar.")

elif page == "Decision Result":
    result = st.session_state.assessment
    if not result:
        st.info("Complete the Laptop Assessment first.")
    else:
        d = result["decision"]
        final = d["final_decision"]
        icon = "🔧" if final == "REPAIR" else "💻" if final == "REPLACE" else "⚠️"
        st.markdown(f'<div class="result"><div style="font-size:3rem">{icon}</div><h1>{final.replace("_", " ")}</h1><p>Decision confidence: <b>{result["ml"]["confidence"]:.2%}</b></p></div>', unsafe_allow_html=True)

        p = result["ml"]
        m1, m2, m3 = st.columns(3)
        m1.metric("P(REPAIR)", f'{p["p_repair"]:.2%}')
        m2.metric("P(REPLACE)", f'{p["p_replace"]:.2%}')
        m3.metric("Threshold", "0.53")

        st.progress(min(max(p["p_repair"], 0.0), 1.0), text=f'Repair probability: {p["p_repair"]:.2%}')
        st.write(f'**ML Decision:** {p["decision"]}')
        st.write(f'**Decision Source:** {d["decision_source"]}')
        st.write(f'**Reason:** {d["reason"]}')

        c1, c2, c3 = st.columns(3)
        c1.info(f'**Economic:** {result["economic"]["signal"]}')
        c2.info(f'**Lifecycle:** {result["lifecycle"]["signal"]}')
        c3.info(f'**Environmental:** {result["environmental"]["status"]}')

        if result["environmental"]["explanation"]:
            st.success("🌱 " + result["environmental"]["explanation"])

        if result["evidence"]["available"]:
            st.caption("Research evidence is available for the selected vendor/component.")
        else:
            st.caption("Research evidence: Not verified / insufficient for this profile.")

        if st.button("🤖 Generate Explanation"):
            st.session_state.explanation = explain_with_claude(result)

        if st.session_state.explanation:
            st.markdown("### Human-friendly explanation")
            st.write(st.session_state.explanation)

        html = build_html_report(result, st.session_state.explanation)
        st.download_button(
            "📄 Download Report",
            data=html,
            file_name="laptop_decision_report.html",
            mime="text/html",
            use_container_width=True,
        )

elif page == "Economic Analysis":
    result = st.session_state.assessment
    if not result:
        st.info("Complete the Laptop Assessment first.")
    else:
        e = result["economic"]
        st.subheader("Economic Analysis")
        c1, c2, c3 = st.columns(3)
        c1.metric("Repair cost", "Not provided" if e["repair_cost"] is None else f'{e["repair_cost"]:,.0f} BDT')
        c2.metric("Replacement cost", "Not provided" if e["replacement_cost"] is None else f'{e["replacement_cost"]:,.0f} BDT')
        c3.metric("Cost ratio", "Not available" if e["ratio"] is None else f'{e["ratio"]:.2%}')
        st.write(f'**Economic preference:** {e["signal"]}')
        st.write(e["explanation"])

elif page == "Lifecycle Analysis":
    result = st.session_state.assessment
    if not result:
        st.info("Complete the Laptop Assessment first.")
    else:
        l = result["lifecycle"]
        st.subheader("Lifecycle Analysis")
        st.write("The notebook preserves a 3 / 5 / 7-year repair-lifetime framework.")
        c1, c2, c3 = st.columns(3)
        for col, years in zip([c1,c2,c3],[3,5,7]):
            col.metric(f"{years}-year horizon", "SUPPORTED" if l["support"][years] else "NOT SUPPORTED")
        st.write(f'**Additional lifetime evidence:** {l["additional_lifetime"] if l["additional_lifetime"] is not None else "Not verified"}')
        st.write(f'**Expected total life after repair:** {l["expected_total_life"] if l["expected_total_life"] is not None else "Not verified"}')
        if l["additional_lifetime"] is None:
            st.warning("Lifecycle evidence not available for this profile.")

elif page == "Environmental Impact":
    result = st.session_state.assessment
    if not result:
        st.info("Complete the Laptop Assessment first.")
    else:
        env = result["environmental"]
        st.subheader("Environmental Impact")
        st.write(f'**Status:** {env["status"]}')
        st.write(env["explanation"])
        st.caption("No wattage, carbon factor, battery capacity, embodied carbon, operational carbon, transport carbon, or lifecycle carbon is invented by this application.")

elif page == "Research Evidence":
    st.subheader("Research Evidence")
    st.write("These are the uploaded research sources used by the notebook: the student survey and two vendor interview files.")
    st.dataframe(vendor_df, use_container_width=True, hide_index=True)
    st.markdown("### Student survey summary")
    st.dataframe(survey_summary(), use_container_width=True, hide_index=True)

elif page == "About the Model":
    st.subheader("About the Model")
    st.write("Final validated ML layer from the notebook:")
    st.code("LogisticRegression(max_iter=5000, class_weight='balanced', random_state=42)")
    st.write(f"Primary feature order: `{MODEL_FEATURES}`")
    st.write("Target mapping: 0 = Replace, 1 = Repair")
    st.write("Frozen threshold: 0.53")
    st.write("The final Cell 51 evaluation reported Accuracy 0.9231, Precision 1.0000, Recall 0.8000, F1 0.8889 and ROC-AUC 1.0000.")
    st.warning("This project is NOT production-ready until the exported model passes the verification script against those Cell 51 metrics.")
    st.write("Laptop age and daily usage are collected for context/reporting only because the final validated ML feature list excludes them.")
