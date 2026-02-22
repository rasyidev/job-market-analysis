import streamlit as st
import pandas as pd
import json
import altair as alt
import plotly.express as px

st.set_page_config(page_title="Job Market Analysis", layout="wide")

@st.cache_data
def load_data(file_path):
    try:
        data = []
        with open(file_path, 'r') as f:
            for line in f:
                if line.strip():
                    data.append(json.loads(line))
        return pd.DataFrame(data)
    except FileNotFoundError:
        return pd.DataFrame()

from pathlib import Path

# Robust path resolution relative to the repository root
ROOT_DIR = Path(__file__).parent.parent.parent
DATA_FILE = str(ROOT_DIR / "data" / "analyzed_jobs.jsonl")
df = load_data(DATA_FILE)

st.title("📊 Job Market Analysis")

if df.empty:
    st.warning(f"No data found in `{DATA_FILE}`. Run the analyzer first!")
else:
    # Sidebar Filters
    st.sidebar.header("Filters")
    
    unique_sources = df['source'].unique() if 'source' in df.columns else []
    selected_sources = st.sidebar.multiselect("Source", unique_sources, default=unique_sources)
    
    search_query = st.sidebar.text_input("Search Job Title", "")

    # Apply Filters
    filtered_df = df.copy()
    if selected_sources:
        filtered_df = filtered_df[filtered_df['source'].isin(selected_sources)]
    
    if search_query:
        filtered_df = filtered_df[filtered_df['title'].str.contains(search_query, case=False, na=False)]

    # Metrics
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Jobs", len(filtered_df))
    
    # Analyze Skills
    def count_skills(column_name):
        skills = []
        for _, row in filtered_df.iterrows():
            if column_name in row and isinstance(row[column_name], list):
                skills.extend(row[column_name])
            elif column_name in row and isinstance(row[column_name], dict):
                # For nested dicts like technical_skills
                for category, skill_list in row[column_name].items():
                    if isinstance(skill_list, list):
                        skills.extend(skill_list)
        return pd.Series(skills).value_counts().reset_index()

    st.subheader("💡 Taxonomy Suggestions (Auto-Discovered Open Skills)")
    oov_skills_df = count_skills("suggested_new_skills")
    
    if not oov_skills_df.empty:
        oov_skills_df.columns = ['Suggested Skill', 'Frequency']
        
        # Display as columns: a bar chart and a raw actionable table
        col_chart, col_table = st.columns([2, 1])
        
        with col_chart:
            chart_oov = alt.Chart(oov_skills_df.head(15)).mark_bar(color='#E5B181').encode(
                x=alt.X('Frequency:Q', title='Times Mentioned'),
                y=alt.Y('Suggested Skill:N', sort='-x', title='Suggested Skill'),
                tooltip=['Suggested Skill', 'Frequency']
            ).interactive()
            st.altair_chart(chart_oov, use_container_width=True)
            
        with col_table:
            st.dataframe(oov_skills_df.head(15), use_container_width=True)
    else:
        st.info("No out-of-vocabulary skills discovered in the current dataset.")

    st.markdown("---")
    
    def get_hierarchical_skills(column_name):
        records = []
        for _, row in filtered_df.iterrows():
            if column_name in row and isinstance(row[column_name], dict):
                for category, skill_list in row[column_name].items():
                    if isinstance(skill_list, list):
                        for skill in skill_list:
                            # Clean up category names for display (e.g., 'data_tools' -> 'Data Tools')
                            display_cat = category.replace('_', ' ').title()
                            records.append({'Category': display_cat, 'Skill': skill})
        if not records:
            return pd.DataFrame()
        df_skills = pd.DataFrame(records)
        return df_skills.groupby(['Category', 'Skill']).size().reset_index(name='Count')

    hierarchical_skills_df = get_hierarchical_skills('technical_skills')
    
    if not hierarchical_skills_df.empty:
        st.subheader("Required Skills by Category (Taxonomy)")
        fig = px.sunburst(
            hierarchical_skills_df,
            path=['Category', 'Skill'],
            values='Count',
            color='Category',
            height=600
        )
        # Update layout for better appearance in dark/light mode
        fig.update_layout(margin=dict(t=0, l=0, r=0, b=0))
        st.plotly_chart(fig, use_container_width=True)

    # Raw Data Table
    st.subheader("Raw Data")
    
    # Select columns that actually exist in the dataframe
    display_cols = ['title', 'company', 'seniority_level']
    if 'technical_skills' in filtered_df.columns:
        display_cols.append('technical_skills')
    if 'suggested_new_skills' in filtered_df.columns:
        display_cols.append('suggested_new_skills')
        
    st.dataframe(filtered_df[display_cols])
