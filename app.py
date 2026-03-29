import streamlit as st
import pandas as pd
import plotly.express as px
import re

# --- Dashboard Setup ---
st.set_page_config(page_title="Pro Scraper Dashboard", layout="wide")

st.title("🚀 Project 1: Enterprise Smart Scraper Dashboard")
st.markdown("---")

# --- Data Load ---
try:
    df = pd.read_excel("My_First_Project_Data.xlsx")
    
    # POWER CLEANING (Har kism ke faltu symbols khatam karne ke liye)
    def super_clean_price(price_val):
        # Ye line sirf number (0-9) aur decimal (.) rakhti hai baaki sab ura deti hai
        clean_val = re.sub(r'[^0-9.]', '', str(price_val))
        try:
            return float(clean_val)
        except:
            return 0.0

    df['Price_Clean'] = df['Price'].apply(super_clean_price)
    
    # Price Categories
    df['Price_Range'] = pd.cut(df['Price_Clean'], bins=[0, 30, 200], labels=['Budget Friendly', 'Premium'])
    
    # --- Sidebar Filters ---
    st.sidebar.header("🔍 Advanced Filters")
    search = st.sidebar.text_input("Search Title", "")
    
    # Slider ke liye min/max setup
    min_p = float(df['Price_Clean'].min())
    max_p = float(df['Price_Clean'].max())
    price_filter = st.sidebar.slider("Price Range (£)", min_p, max_p, (min_p, max_p))

    # Filtering Logic
    filtered_df = df[(df['Title'].str.contains(search, case=False)) & 
                     (df['Price_Clean'] >= price_filter[0]) & 
                     (df['Price_Clean'] <= price_filter[1])]

    # --- Dashboard Visuals ---
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Items", len(df))
    col2.metric("Filtered Result", len(filtered_df))
    col3.metric("Avg Price", f"£{round(filtered_df['Price_Clean'].mean(), 2) if not filtered_df.empty else 0}")

    st.subheader("📈 Market Price Trends")
    if not filtered_df.empty:
        fig_bar = px.bar(filtered_df, x='Title', y='Price_Clean', color='Price_Clean', 
                         template="plotly_dark", color_continuous_scale='Turbo')
        st.plotly_chart(fig_bar, use_container_width=True)

        c1, c2 = st.columns([1, 1])
        with c1:
            st.subheader("📑 Data Table")
            st.dataframe(filtered_df[['Title', 'Price']], use_container_width=True, height=400)
        with c2:
            st.subheader("🍩 Inventory Mix")
            fig_pie = px.pie(filtered_df, names='Price_Range', hole=0.5, color_discrete_sequence=px.colors.sequential.RdBu)
            st.plotly_chart(fig_pie, use_container_width=True)
    else:
        st.warning("Filters match nahi kar rahay, slider ko adjust karein!")

except Exception as e:
    st.error(f"Data Load Error: {e}")