import os
import json
from datetime import date
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
from groq import Groq

st.set_page_config(page_title="Customer Segment Persona Builder", page_icon="🎯", layout="wide")
st.title("🎯 Customer Segment Persona Builder")
st.caption("Understand purchase behaviour. Discover customer segments. Create smarter campaigns.")

REQUIRED = ["customer_id", "city_tier", "last_purchase_date", "orders_12m", "spend_12m", "top_category"]
SEGMENTS = ["Champions", "Loyal", "At Risk", "Lost"]

def validate_data(df):
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(missing))
    if df.empty:
        raise ValueError("The uploaded CSV has no rows.")
    df = df.copy()
    df["last_purchase_date"] = pd.to_datetime(df["last_purchase_date"], errors="coerce")
    df["orders_12m"] = pd.to_numeric(df["orders_12m"], errors="coerce")
    df["spend_12m"] = pd.to_numeric(df["spend_12m"], errors="coerce")
    if df[["last_purchase_date", "orders_12m", "spend_12m"]].isna().any().any():
        raise ValueError("Dates, orders_12m and spend_12m must contain valid values.")
    if (df["orders_12m"] < 0).any() or (df["spend_12m"] < 0).any():
        raise ValueError("Orders and spend cannot be negative.")
    return df

def score_rfm(df, today=None):
    today = pd.Timestamp(today or date.today())
    out = df.copy()
    out["recency_days"] = (today - out["last_purchase_date"]).dt.days.clip(lower=0)
    r = out["recency_days"]
    f = out["orders_12m"]
    m = out["spend_12m"]
    out["R"] = pd.cut(r, [-1, 30, 60, 90, 180, float("inf")], labels=[5,4,3,2,1]).astype(int)
    out["F"] = pd.cut(f, [-1, 0, 2, 5, 9, float("inf")], labels=[1,2,3,4,5]).astype(int)
    out["M"] = pd.cut(m, [-1, 1000, 3000, 7000, 15000, float("inf")], labels=[1,2,3,4,5]).astype(int)
    def segment(row):
        if row.R >= 4 and row.F >= 4: return "Champions"
        if row.R >= 3 and row.F >= 3: return "Loyal"
        if row.R <= 2 and row.F >= 2: return "At Risk"
        return "Lost"
    out["segment"] = out.apply(segment, axis=1)
    return out

def segment_summary(scored):
    return (scored.groupby("segment", observed=False)
            .agg(customers=("customer_id", "count"),
                 revenue=("spend_12m", "sum"),
                 average_spend=("spend_12m", "mean"),
                 average_orders=("orders_12m", "mean"))
            .reindex(SEGMENTS, fill_value=0).reset_index())

def build_prompt(segment, metrics):
    return f"""Create a useful customer persona and campaign ideas for this customer segment.
Use only the supplied aggregate metrics. Do not invent brand names, promo codes, dates,
deadlines, validity periods, stock limits, product claims, or facts not provided.
Return valid JSON only, with keys: persona_name, summary, motivations, needs, tone,
offers, sms. motivations and needs must be arrays of short strings. offers must contain
exactly 2 strings. sms must be no more than 160 characters.
Segment: {segment}
Aggregate metrics: {json.dumps(metrics, ensure_ascii=False)}
"""

def generate_persona(segment, metrics, model):
    api_key = st.secrets.get("GROQ_API_KEY", os.getenv("GROQ_API_KEY", ""))
    if not api_key:
        raise RuntimeError("Add GROQ_API_KEY in Streamlit Secrets or your environment.")
    client = Groq(api_key=api_key)
    response = client.chat.completions.create(
        model=model,
        messages=[{"role":"user", "content":build_prompt(segment, metrics)}],
        temperature=0.4,
        response_format={"type":"json_object"},
    )
    data = json.loads(response.choices[0].message.content)
    if len(data.get("offers", [])) != 2:
        raise ValueError("The AI response did not contain exactly two offers.")
    if len(data.get("sms", "")) > 160:
        raise ValueError("The AI-generated SMS exceeds 160 characters.")
    return data

uploaded = st.file_uploader("Upload customer purchase data (CSV)", type=["csv"])
with st.sidebar:
    st.subheader("AI settings")
    model_name = st.text_input("Groq model", "openai/gpt-oss-120b")
    st.caption("Pandas calculates all metrics. Groq generates campaign text only.")
    st.caption("Only segment-level aggregates are sent to Groq.")

if uploaded:
    try:
        raw = pd.read_csv(uploaded)
        df = validate_data(raw)
        st.success(f"Validated: {len(df):,} customers")
        with st.expander("CSV preview"):
            st.dataframe(df.head(10), use_container_width=True)
        scored = score_rfm(df)
        summary = segment_summary(scored)
        a, b, c = st.columns(3)
        a.metric("Customers", f"{len(scored):,}")
        b.metric("12-month revenue", f"₹{scored.spend_12m.sum():,.0f}")
        c.metric("Average spend", f"₹{scored.spend_12m.mean():,.2f}")
        left, right = st.columns(2)
        with left:
            st.plotly_chart(px.bar(summary, x="segment", y="customers", title="Customer count by segment"), use_container_width=True)
        with right:
            st.plotly_chart(px.bar(summary, x="segment", y="revenue", title="Revenue by segment"), use_container_width=True)
        st.subheader("Segment summary")
        st.dataframe(summary, use_container_width=True)
        if st.button("Generate all four personas", type="primary"):
            for _, row in summary.iterrows():
                metrics = {k: (int(v) if pd.notna(v) and k == "customers" else float(v) if pd.notna(v) else 0)
                           for k, v in row.drop(labels=["segment"]).to_dict().items()}
                with st.spinner(f"Generating {row['segment']} persona..."):
                    try:
                        persona = generate_persona(row["segment"], metrics, model_name)
                        with st.container(border=True):
                            st.subheader(f"{row['segment']}: {persona.get('persona_name','Persona')}")
                            st.write(persona.get("summary", ""))
                            for key in ["motivations", "needs"]:
                                st.markdown(f"**{key.title()}**")
                                st.write(" • ".join(persona.get(key, [])))
                            st.markdown(f"**Tone:** {persona.get('tone','')}")
                            st.markdown("**Campaign offers**")
                            for offer in persona["offers"]:
                                st.write(f"- {offer}")
                            st.markdown(f"**SMS ({len(persona['sms'])}/160 characters)**")
                            st.code(persona["sms"])
                    except Exception as exc:
                        st.error(f"{row['segment']} persona failed: {exc}")
    except Exception as exc:
        st.error(str(exc))
else:
    st.info("Upload a CSV with the required columns to begin.")
    st.markdown("Required columns: " + ", ".join(f"`{c}`" for c in REQUIRED))
