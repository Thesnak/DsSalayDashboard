import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Set wide layout
st.set_page_config(layout="wide", page_title="Data Job Salaries Dashboard")
st.markdown("""
<style>
[data-testid="metric-container"] {
    background-color: #f0f2f6;
    padding: 1rem;
    border-radius: 10px;
    box-shadow: 2px 2px 8px rgba(0,0,0,0.1);
    text-align: center;
}
[data-testid="metric-container"] > div {
    justify-content: center;
}
</style>
""", unsafe_allow_html=True)

# Load dataset
@st.cache_data
def load_data():
    df = pd.read_csv("dsSalary\data\salaries.csv")
    return df

df = load_data()

# Sidebar filters
st.sidebar.header("Filters")
st.sidebar.markdown("Select filters to customize the dashboard")
st.sidebar.markdown("You can select multiple options for each filter.")
work_year = st.sidebar.multiselect("Select Work Year", sorted(df['work_year'].unique()), default=sorted(df['work_year'].unique()))
remote_ratio = st.sidebar.multiselect("Remote Ratio", sorted(df['remote_ratio'].unique()), default=sorted(df['remote_ratio'].unique()))
experience = st.sidebar.multiselect("Experience Level", sorted(df['experience_level'].unique()), default=sorted(df['experience_level'].unique()))
employment_type = st.sidebar.multiselect("Employment Type", sorted(df['employment_type'].unique()), default=sorted(df['employment_type'].unique()))

# Filter data
filtered_df = df[
    (df['work_year'].isin(work_year)) &
    (df['remote_ratio'].isin(remote_ratio)) &
    (df['experience_level'].isin(experience)) &
    (df['employment_type'].isin(employment_type))
]
col1, col2, col3 = st.columns(3)

with col1:
    st.metric(label="💼 Total Jobs", value=f"{df.shape[0]:,}")

with col2:
    avg_salary = df['salary_in_usd'].mean()
    st.metric(label="💰 Avg Salary (USD)", value=f"${avg_salary:,.0f}")

with col3:
    remote_percent = (df['remote_ratio'] > 0).mean() * 100
    st.metric(label="🌐 Remote Roles", value=f"{remote_percent:.1f}%") 


# Tabs layout
tab1, tab2, tab3 = st.tabs(["📊 Overview", "💰 Salary Analysis", "🌍 Job Distribution"])

# ====================
# 📊 Overview Tab
# ====================
with tab1:
    col1, col2 = st.columns(2)

    with col1:
        st.metric("Total Jobs", len(filtered_df))
        st.metric("Avg Salary (USD)", int(filtered_df['salary_in_usd'].mean()))

    with col2:
        exp_counts = filtered_df['experience_level'].value_counts()
        st.plotly_chart(px.pie(values=exp_counts.values, names=exp_counts.index, title="Experience Level Distribution"), use_container_width=True)

    # Animated bar chart
    st.subheader("Top 10 Paying Job Titles (Animated)")
    top_jobs = (
        filtered_df.groupby(['work_year', 'job_title'])['salary_in_usd']
        .mean().reset_index()
    )
    top_jobs_sorted = top_jobs.sort_values(['work_year', 'salary_in_usd'], ascending=[True, False])
    top_jobs_top10 = top_jobs_sorted.groupby('work_year').head(10)

    fig = px.bar(
        top_jobs_top10,
        x="job_title",
        y="salary_in_usd",
        color="job_title",
        animation_frame="work_year",
        title="Top 10 Jobs by Average Salary (Animated)",
        range_y=[0, top_jobs_top10['salary_in_usd'].max() * 1.1]
    )
    st.plotly_chart(fig, use_container_width=True)

# ====================
# 💰 Salary Analysis Tab
# ====================
with tab2:
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Salary Box Plot by Experience Level")
        fig = px.box(filtered_df, x="experience_level", y="salary_in_usd", color="experience_level")
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("Treemap: Job Title by Salary")
        tree_df = filtered_df.groupby("job_title")['salary_in_usd'].mean().reset_index()
        fig = px.treemap(tree_df, path=["job_title"], values="salary_in_usd", title="Avg Salary by Job Title")
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Salary Heatmap: Year vs Experience")
    heatmap_data = filtered_df.groupby(['work_year', 'experience_level'])['salary_in_usd'].mean().reset_index()
    pivot = heatmap_data.pivot(index='work_year', columns='experience_level', values='salary_in_usd')
    fig = go.Figure(data=go.Heatmap(
        z=pivot.values,
        x=pivot.columns,
        y=pivot.index,
        colorscale='Viridis',
        colorbar=dict(title="Avg Salary (USD)")
    ))
    fig.update_layout(
        title="Avg Salary by Work Year and Experience Level",
        xaxis_title="Experience Level",
        yaxis_title="Work Year",
        autosize=True,
        margin=dict(t=50, l=50, r=50, b=50)
    )
    st.plotly_chart(fig, use_container_width=True)

# ====================
# 🌍 Job Distribution Tab
# ====================
with tab3:
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Job Count by Company Location")
        loc_counts = filtered_df['company_location'].value_counts().reset_index()
        loc_counts.columns = ['company_location', 'count']
        fig = px.bar(loc_counts.head(10), x='company_location', y='count', color='company_location', title="Top 10 Locations")
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("Remote Ratio Distribution")
        fig = px.histogram(filtered_df, x="remote_ratio", color="remote_ratio", nbins=3)
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Top Companies Hiring")
    top_companies = filtered_df['company_location'].value_counts().head(10).reset_index()
    top_companies.columns = ['Company', 'Job Count']
    st.plotly_chart(px.bar(top_companies, x='Company', y='Job Count', color='Company', title="Top 10 Hiring Companies"), use_container_width=True)

