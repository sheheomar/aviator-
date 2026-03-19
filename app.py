import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime

# --- APP CONFIGURATION ---
st.set_page_config(page_title="Aviator Trend Monitor", layout="wide")
st.title("🚀 Aviator Real-Time Trend Monitor")
st.markdown("Monitor patterns, volatility, and 'Pink' frequency in real-time.")

# --- SIDEBAR: DATA ENTRY ---
with st.sidebar:
    st.header("📥 Input Latest Rounds")
    new_multiplier = st.number_input("Enter Multiplier (e.g., 1.50):", min_value=1.0, step=0.01)
    if st.button("Add Round"):
        if 'history' not in st.session_state:
            st.session_state.history = []
        # Add to the start of the list to keep "latest" first
        st.session_state.history.insert(0, {"time": datetime.now().strftime("%H:%M:%S"), "val": new_multiplier})

    if st.button("Clear History"):
        st.session_state.history = []

# --- DATA PROCESSING ---
if 'history' in st.session_state and st.session_state.history:
    df = pd.DataFrame(st.session_state.history)
    
    # Categorize for visualization
    def get_color(val):
        if val < 2.0: return "Blue (<2x)"
        if val < 10.0: return "Purple (2x-10x)"
        return "Pink (10x+)"
    
    df['Category'] = df['val'].apply(get_color)

    # --- METRICS DASHBOARD ---
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Latest Round", f"{df['val'].iloc[0]}x")
    with col2:
        blue_pct = (df['val'] < 2).mean() * 100
        st.metric("Blue Rate (Low)", f"{blue_pct:.1f}%")
    with col3:
        avg_val = df['val'].mean()
        st.metric("Average Multiplier", f"{avg_val:.2f}x")
    with col4:
        # Rounds since last Pink (>10x)
        pink_indices = df.index[df['val'] >= 10.0].tolist()
        rounds_since = pink_indices[0] if pink_indices else len(df)
        st.metric("Rounds Since Pink", rounds_since)

    # --- VISUALIZATIONS ---
    st.divider()
    
    c1, c2 = st.columns([2, 1])
    
    with c1:
        st.subheader("📈 Multiplier Volatility Map")
        fig = px.line(df.iloc[::-1], x='time', y='val', title="Trend Movement",
                     markers=True, line_shape="spline", template="plotly_dark")
        fig.add_hline(y=2.0, line_dash="dash", line_color="cyan", annotation_text="2x Barrier")
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.subheader("📊 Distribution")
        pie_fig = px.pie(df, names='Category', color='Category',
                        color_discrete_map={'Blue (<2x)':'#1F77B4', 'Purple (2x-10x)':'#9467BD', 'Pink (10x+)':'#E377C2'})
        st.plotly_chart(pie_fig, use_container_width=True)

    # --- RAW DATA TABLE ---
    st.subheader("📜 Recent History")
    st.dataframe(df, use_container_width=True)

else:
    st.info("Waiting for data... Enter the latest multipliers in the sidebar to start monitoring trends.")