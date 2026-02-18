import streamlit as st
import pandas as pd
import json
import altair as alt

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

DATA_FILE = "data/analyzed_jobs.jsonl"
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
            if isinstance(row.get(column_name), list):
                skills.extend(row[column_name])
        return pd.Series(skills).value_counts().reset_index()

    core_skills_df = count_skills('core_requirements')
    core_skills_df.columns = ['Skill', 'Count']
    
    nice_skills_df = count_skills('nice_to_have')
    nice_skills_df.columns = ['Skill', 'Count']

    # Visualizations
    st.subheader("Top Required Skills (Core)")
    chart_core = alt.Chart(core_skills_df.head(20)).mark_bar().encode(
        x='Count',
        y=alt.Y('Skill', sort='-x'),
        tooltip=['Skill', 'Count']
    ).interactive()
    st.altair_chart(chart_core, use_container_width=True)

    st.subheader("Top Nice-to-Have Skills")
    chart_nice = alt.Chart(nice_skills_df.head(20)).mark_bar(color='orange').encode(
        x='Count',
        y=alt.Y('Skill', sort='-x'),
        tooltip=['Skill', 'Count']
    ).interactive()
    st.altair_chart(chart_nice, use_container_width=True)

    # Raw Data Table
    st.subheader("Raw Data")
    st.dataframe(filtered_df[['title', 'company', 'seniority_level', 'core_requirements']])
