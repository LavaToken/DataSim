"""
Flowdesk Growth Analytics Dashboard

Reads simulated event data and surfaces funnel, acquisition, retention,
and A/B test insights for growth team decision-making.
"""

from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from scipy.stats import chi2_contingency

# --- Flowdesk design tokens ---
BG = "#0D0D0D"
TEXT = "#F0EDE6"
MUTED = "#6B6560"
ACCENT = "#C8872A"
BORDER = "#2A2826"
SURFACE = "#161514"

FUNNEL_STAGES = [
    "page_view",
    "cta_click",
    "signup_attempt",
    "signup_complete",
    "onboarding_complete",
    "feature_used",
    "upgraded_to_pro",
]

PLOTLY_TEMPLATE = go.layout.Template(
    layout=go.Layout(
        paper_bgcolor=BG,
        plot_bgcolor=SURFACE,
        font=dict(family="IBM Plex Mono, monospace", color=TEXT, size=12),
        colorway=[ACCENT, MUTED, "#8B6914", "#E8A838", "#4A4540"],
        xaxis=dict(gridcolor=BORDER, linecolor=BORDER, zerolinecolor=BORDER),
        yaxis=dict(gridcolor=BORDER, linecolor=BORDER, zerolinecolor=BORDER),
        margin=dict(l=40, r=40, t=40, b=40),
    )
)


def load_data():
    csv_path = Path(__file__).parent.parent / "data" / "events.csv"
    df = pd.read_csv(csv_path, parse_dates=["timestamp"])
    return df


def apply_page_style():
    st.set_page_config(
        page_title="Flowdesk Analytics",
        page_icon="📊",
        layout="wide",
    )
    st.markdown(
        f"""
        <style>
            @import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display&family=IBM+Plex+Mono:wght@400;500&display=swap');

            .stApp {{
                background-color: {BG};
                color: {TEXT};
                font-family: 'IBM Plex Mono', monospace;
            }}
            h1, h2, h3 {{
                font-family: 'DM Serif Display', serif !important;
                color: {TEXT} !important;
            }}
            p, label, .stMarkdown {{
                color: {MUTED};
            }}
            hr {{
                border-color: {BORDER};
            }}
            div[data-testid="stMetric"] {{
                background: {SURFACE};
                border: 1px solid {BORDER};
                padding: 16px;
            }}
            div[data-testid="stMetric"] label {{
                color: {MUTED} !important;
                font-size: 11px;
                text-transform: uppercase;
                letter-spacing: 0.15em;
            }}
            div[data-testid="stMetric"] div[data-testid="stMetricValue"] {{
                color: {TEXT} !important;
                font-family: 'DM Serif Display', serif;
            }}
            .section-label {{
                font-family: 'IBM Plex Mono', monospace;
                font-size: 11px;
                letter-spacing: 0.35em;
                text-transform: uppercase;
                color: {MUTED};
                margin-bottom: 8px;
            }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def funnel_analysis(df):
    """
    Funnel Analysis — measures how many unique users reach each stage and
    the conversion rate between consecutive steps. Critical for identifying
    where acquisition spend is leaking value before activation.
    """
    st.markdown('<p class="section-label">— Funnel Analysis</p>', unsafe_allow_html=True)
    st.header("Acquisition Funnel")

    # Count unique users at each stage (a user counts if they ever fired the event)
    stage_users = []
    for stage in FUNNEL_STAGES:
        count = df[df["event_name"] == stage]["user_id"].nunique()
        stage_users.append({"stage": stage, "users": count})

    funnel_df = pd.DataFrame(stage_users)

    fig = px.bar(
        funnel_df,
        x="stage",
        y="users",
        color_discrete_sequence=[ACCENT],
        labels={"stage": "Funnel Stage", "users": "Unique Users"},
    )
    fig.update_layout(template=PLOTLY_TEMPLATE, showlegend=False)
    fig.update_xaxes(tickangle=-30)
    st.plotly_chart(fig, use_container_width=True)

    # Step-to-step conversion rates
    st.subheader("Step Conversion Rates")
    conversions = []
    for i in range(1, len(FUNNEL_STAGES)):
        prev = funnel_df.iloc[i - 1]["users"]
        curr = funnel_df.iloc[i]["users"]
        rate = (curr / prev * 100) if prev > 0 else 0
        conversions.append(
            {
                "from": FUNNEL_STAGES[i - 1],
                "to": FUNNEL_STAGES[i],
                "conversion_rate": round(rate, 1),
            }
        )
    conv_df = pd.DataFrame(conversions)
    st.dataframe(conv_df, hide_index=True, use_container_width=True)

    # Top-of-funnel to activation (feature_used)
    top = funnel_df.iloc[0]["users"]
    activated = funnel_df[funnel_df["stage"] == "feature_used"]["users"].values[0]
    activation_rate = (activated / top * 100) if top > 0 else 0

    col1, col2, col3 = st.columns(3)
    col1.metric("Top of Funnel", f"{top:,}")
    col2.metric("Activated Users", f"{activated:,}")
    col3.metric("Activation Rate", f"{activation_rate:.1f}%")


def acquisition_breakdown(df):
    """
    Acquisition Channel Breakdown — compares volume vs. quality by channel.
    High signup volume from a low-converting channel is a common growth trap;
    this section separates traffic from intent.
    """
    st.markdown('<hr/>', unsafe_allow_html=True)
    st.markdown('<p class="section-label">— Acquisition</p>', unsafe_allow_html=True)
    st.header("Channel Performance")

    # Users who viewed the page per channel
    page_views = (
        df[df["event_name"] == "page_view"]
        .groupby("acquisition_channel")["user_id"]
        .nunique()
        .reset_index(name="visitors")
    )

    # Users who completed signup per channel
    signups = (
        df[df["event_name"] == "signup_complete"]
        .groupby("acquisition_channel")["user_id"]
        .nunique()
        .reset_index(name="signups")
    )

    channel_df = page_views.merge(signups, on="acquisition_channel", how="left").fillna(0)
    channel_df["conversion_rate"] = (
        channel_df["signups"] / channel_df["visitors"] * 100
    ).round(1)

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Signup Volume by Channel")
        fig_vol = px.bar(
            channel_df.sort_values("signups", ascending=True),
            x="signups",
            y="acquisition_channel",
            orientation="h",
            color_discrete_sequence=[ACCENT],
            labels={"signups": "Signups", "acquisition_channel": "Channel"},
        )
        fig_vol.update_layout(template=PLOTLY_TEMPLATE, showlegend=False)
        st.plotly_chart(fig_vol, use_container_width=True)

    with col2:
        st.subheader("Conversion Rate by Channel")
        fig_conv = px.bar(
            channel_df.sort_values("conversion_rate", ascending=True),
            x="conversion_rate",
            y="acquisition_channel",
            orientation="h",
            color_discrete_sequence=[ACCENT],
            labels={"conversion_rate": "Visitor → Signup (%)", "acquisition_channel": "Channel"},
        )
        fig_conv.update_layout(template=PLOTLY_TEMPLATE, showlegend=False)
        st.plotly_chart(fig_conv, use_container_width=True)

    best_channel = channel_df.loc[channel_df["conversion_rate"].idxmax(), "acquisition_channel"]
    top_volume = channel_df.loc[channel_df["signups"].idxmax(), "acquisition_channel"]
    st.info(
        f"**{top_volume}** drives the most signups by volume, but **{best_channel}** "
        f"has the highest visitor-to-signup conversion rate — the better signal for efficient spend."
    )


def retention_engagement(df):
    """
    Retention & Engagement — measures whether activated users come back and
    use the product. Day-N retention is the north-star proxy for product-market fit.
    """
    st.markdown('<hr/>', unsafe_allow_html=True)
    st.markdown('<p class="section-label">— Retention</p>', unsafe_allow_html=True)
    st.header("Retention & Engagement")

    # Users who completed onboarding
    onboarded = df[df["event_name"] == "onboarding_complete"].copy()
    onboarded_users = onboarded.groupby("user_id")["timestamp"].min().reset_index()
    onboarded_users.columns = ["user_id", "onboard_date"]

    # Feature usage within 7 days of onboarding
    feature_events = df[df["event_name"] == "feature_used"].copy()
    merged = feature_events.merge(onboarded_users, on="user_id")
    merged["days_since_onboard"] = (merged["timestamp"] - merged["onboard_date"]).dt.days
    within_7d = merged[merged["days_since_onboard"] <= 7]["user_id"].nunique()
    total_onboarded = len(onboarded_users)
    engagement_rate = (within_7d / total_onboarded * 100) if total_onboarded > 0 else 0

    col1, col2 = st.columns(2)
    col1.metric("Onboarded Users", f"{total_onboarded:,}")
    col2.metric("Used Feature Within 7 Days", f"{within_7d:,} ({engagement_rate:.1f}%)")

    # Day-1, Day-7, Day-30 retention based on any event activity
    signup_events = (
        df[df["event_name"] == "signup_complete"]
        .groupby("user_id")["timestamp"]
        .min()
        .reset_index()
    )
    signup_events.columns = ["user_id", "signup_date"]

    all_events = df.merge(signup_events, on="user_id")
    all_events["days_since_signup"] = (
        all_events["timestamp"] - all_events["signup_date"]
    ).dt.days

    retention_rows = []
    cohort_size = len(signup_events)
    for day in [1, 7, 30]:
        active = all_events[all_events["days_since_signup"] == day]["user_id"].nunique()
        rate = (active / cohort_size * 100) if cohort_size > 0 else 0
        retention_rows.append({"day": f"Day {day}", "active_users": active, "retention_rate": f"{rate:.1f}%"})

    st.subheader("Signup Cohort Retention")
    st.dataframe(pd.DataFrame(retention_rows), hide_index=True, use_container_width=True)


def ab_test_analysis(df):
    """
    A/B Test Simulation — compares signup conversion between control and
    variant signup pages. Statistical significance tells us whether the lift
    is real or noise before rolling out to 100% of traffic.
    """
    st.markdown('<hr/>', unsafe_allow_html=True)
    st.markdown('<p class="section-label">— Experimentation</p>', unsafe_allow_html=True)
    st.header("A/B Test: Signup Page Variant")

    # Denominator: users who attempted signup (saw the signup form)
    attempts = df[df["event_name"] == "signup_attempt"].drop_duplicates("user_id")
    completes = df[df["event_name"] == "signup_complete"].drop_duplicates("user_id")
    complete_ids = set(completes["user_id"])

    ab_data = []
    for variant in ["control", "variant"]:
        variant_attempts = attempts[attempts["ab_variant"] == variant]
        n_attempts = len(variant_attempts)
        n_completes = variant_attempts["user_id"].isin(complete_ids).sum()
        rate = (n_completes / n_attempts * 100) if n_attempts > 0 else 0
        ab_data.append(
            {
                "variant": variant,
                "signup_attempts": n_attempts,
                "signup_completes": n_completes,
                "conversion_rate": round(rate, 1),
            }
        )

    ab_df = pd.DataFrame(ab_data)

    fig = px.bar(
        ab_df,
        x="variant",
        y="conversion_rate",
        color="variant",
        color_discrete_map={"control": MUTED, "variant": ACCENT},
        labels={"conversion_rate": "Signup Conversion (%)", "variant": "Variant"},
        text="conversion_rate",
    )
    fig.update_layout(template=PLOTLY_TEMPLATE, showlegend=False)
    fig.update_traces(texttemplate="%{text}%", textposition="outside")
    st.plotly_chart(fig, use_container_width=True)

    # Two-proportion z-test
    control = ab_df[ab_df["variant"] == "control"].iloc[0]
    variant = ab_df[ab_df["variant"] == "variant"].iloc[0]

    successes = [control["signup_completes"], variant["signup_completes"]]
    trials = [control["signup_attempts"], variant["signup_attempts"]]

    # Chi-square test on 2×2 contingency table (variant × signup outcome)
    table = [
        [successes[0], trials[0] - successes[0]],
        [successes[1], trials[1] - successes[1]],
    ]
    _, p_value, _, _ = chi2_contingency(table)

    st.subheader("Statistical Significance")
    result_col1, result_col2, result_col3 = st.columns(3)
    result_col1.metric("Control Conversion", f"{control['conversion_rate']}%")
    result_col2.metric("Variant Conversion", f"{variant['conversion_rate']}%")
    result_col3.metric("P-Value", f"{p_value:.4f}")

    sample_size = control["signup_attempts"] + variant["signup_attempts"]
    st.write(f"**Sample size:** {sample_size:,} signup attempts (50/50 split)")

    if p_value < 0.05:
        st.success(
            f"Result is statistically significant (p = {p_value:.4f} < 0.05). "
            "The variant signup page shows a meaningful lift — consider rolling out."
        )
    else:
        st.warning(
            f"Result is not statistically significant (p = {p_value:.4f} ≥ 0.05). "
            "Continue the experiment or increase sample size before deciding."
        )


def main():
    apply_page_style()

    st.markdown(
        '<p class="section-label">— Growth Analytics</p>',
        unsafe_allow_html=True,
    )
    st.title("Flowdesk Analytics")
    st.caption("Simulated growth data · 90-day window · 5,000 events")

    df = load_data()
    st.sidebar.markdown("### Filters")
    channels = st.sidebar.multiselect(
        "Acquisition Channel",
        options=sorted(df["acquisition_channel"].unique()),
        default=sorted(df["acquisition_channel"].unique()),
    )
    if channels:
        df = df[df["acquisition_channel"].isin(channels)]

    funnel_analysis(df)
    acquisition_breakdown(df)
    retention_engagement(df)
    ab_test_analysis(df)


if __name__ == "__main__":
    main()
