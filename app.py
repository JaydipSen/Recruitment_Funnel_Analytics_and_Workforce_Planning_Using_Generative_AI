import os
from datetime import date, timedelta
import numpy as np
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt

st.set_page_config(page_title="Recruitment Funnel & Workforce Planning", page_icon="🧭", layout="wide")

st.title("🧭 Recruitment Funnel Analytics and Workforce Planning")
st.caption("Aggregate recruitment-process analytics, bottleneck detection, workforce planning, and optional GenAI advisory. This tool does not rank candidates.")

ROLES = ["Data Analyst", "Software Engineer", "Product Manager", "Sales Executive", "HR Associate", "Operations Manager", "AI/ML Engineer"]
DEPARTMENTS = {"Data Analyst":"Analytics", "Software Engineer":"Technology", "Product Manager":"Product", "Sales Executive":"Sales", "HR Associate":"Human Resources", "Operations Manager":"Operations", "AI/ML Engineer":"Technology"}
SOURCES = ["Job Portal", "Employee Referral", "Campus Recruitment", "LinkedIn", "Recruitment Agency", "Company Website"]
SKILL_POOL = ["Python", "SQL", "Excel", "Power BI", "Machine Learning", "Communication", "Project Management", "Java", "Cloud", "Leadership", "Statistics", "Data Visualization", "Customer Management", "Process Improvement"]


def synthesize_data(n=1200, seed=42, days=365):
    rng = np.random.default_rng(seed)
    end = pd.Timestamp.today().normalize()
    dates = end - pd.to_timedelta(rng.integers(0, days, size=n), unit="D")
    role = rng.choice(ROLES, size=n, p=[.17,.20,.12,.18,.10,.11,.12])
    source = rng.choice(SOURCES, size=n, p=[.25,.22,.12,.18,.10,.13])
    dept = np.array([DEPARTMENTS[r] for r in role])
    screening_prob = np.clip(np.array([.68 if s in ["Employee Referral","Campus Recruitment"] else .55 for s in source]), .3,.85)
    screening_pass = rng.random(n) < screening_prob
    interview_reached = screening_pass & (rng.random(n) < .86)
    interview_prob = np.where(interview_reached, np.where(role=="AI/ML Engineer", .58, .64), 0)
    interview_pass = rng.random(n) < interview_prob
    offer_prob = np.where(interview_pass, .48 + np.where(source=="Employee Referral",.07,0),0)
    offer = rng.random(n) < offer_prob
    accept_prob = np.where(offer, .72 + np.where(source=="Employee Referral",.08,0) - np.where(role=="Sales Executive",.04,0),0)
    joined = rng.random(n) < np.clip(accept_prob,0,1)
    screening_status = np.where(screening_pass,"Passed",np.where(rng.random(n)<.85,"Rejected","Pending"))
    interview_status = np.where(~interview_reached,"Not Reached",np.where(interview_pass,"Passed",np.where(rng.random(n)<.12,"Pending","Rejected")))
    offer_status = np.where(~interview_pass,"Not Reached",np.where(offer,"Offer Made","No Offer"))
    joining_status = np.where(~offer,"Not Applicable",np.where(joined,"Joined","Declined"))
    base_salary = np.select([role=="Data Analyst",role=="Software Engineer",role=="Product Manager",role=="Sales Executive",role=="HR Associate",role=="Operations Manager",role=="AI/ML Engineer"],[900000,1250000,1500000,850000,650000,1100000,1600000])
    salary = (base_salary * rng.uniform(.88,1.18,n)).round(-3)
    recruitment_cost = rng.uniform(2500,25000,n) + np.where(source=="Recruitment Agency",18000,0) + np.where(source=="Campus Recruitment",5000,0)
    # Simulated time-to-hire only for hired candidates; make it role/source dependent and bounded.
    tth = np.where(joined, rng.integers(20,95,n) + np.where(source=="Recruitment Agency",8,0), np.nan)
    required = []
    available = []
    for r in role:
        if r=="Data Analyst": req=["SQL","Excel","Statistics","Data Visualization"]
        elif r=="Software Engineer": req=["Python","Java","Cloud"]
        elif r=="Product Manager": req=["Project Management","Communication","Leadership"]
        elif r=="Sales Executive": req=["Communication","Customer Management","Leadership"]
        elif r=="HR Associate": req=["Communication","Excel","Project Management"]
        elif r=="Operations Manager": req=["Process Improvement","Leadership","Excel"]
        else: req=["Python","Machine Learning","Statistics","Cloud"]
        required.append("; ".join(req))
        pool=list(req)+[x for x in SKILL_POOL if x not in req]
        k=rng.integers(max(1,len(req)-1),len(req)+2)
        available.append("; ".join(rng.choice(pool,size=min(k,len(pool)),replace=False)))
    return pd.DataFrame({"Candidate ID":[f"C-{i+1:05d}" for i in range(n)],"Job ID":[f"J-{rng.integers(1,90):03d}" for _ in range(n)],"Job Role":role,"Department":dept,"Application Date":pd.to_datetime(dates),"Source":source,"Screening Status":screening_status,"Interview Status":interview_status,"Offer Status":offer_status,"Joining Status":joining_status,"Recruitment Cost":recruitment_cost.round(2),"Time to Hire":tth,"Salary Offered":salary.astype(int),"Required Skills":required,"Skills Available":available})


def clean_uploaded(df):
    required = ["Candidate ID","Job Role","Department","Application Date","Source","Screening Status","Interview Status","Offer Status","Joining Status"]
    missing=[c for c in required if c not in df.columns]
    if missing: raise ValueError("Missing required columns: "+", ".join(missing))
    df=df.copy()
    df["Application Date"]=pd.to_datetime(df["Application Date"],errors="coerce")
    for col in ["Recruitment Cost","Time to Hire","Salary Offered"]:
        if col not in df.columns: df[col]=np.nan
        df[col]=pd.to_numeric(df[col],errors="coerce")
    for col in ["Required Skills","Skills Available"]:
        if col not in df.columns: df[col]=""
        df[col]=df[col].fillna("").astype(str)
    for col in ["Job ID"]:
        if col not in df.columns: df[col]="Not specified"
    return df.dropna(subset=["Application Date"])



def funnel_counts(df):
    app=len(df)
    screened=df["Screening Status"].eq("Passed").sum()
    interviewed=df["Interview Status"].isin(["Passed","Rejected","Pending"]).sum()
    offered=df["Offer Status"].eq("Offer Made").sum()
    joined=df["Joining Status"].eq("Joined").sum()
    return pd.DataFrame({"Stage":["Applications","Passed screening","Reached interview","Offers made","Joined"],"Candidates":[app,screened,interviewed,offered,joined]})

def rate(num,den): return (num/den*100) if den else 0

def summarize(df):
    app=len(df)
    screened=df["Screening Status"].eq("Passed").sum()
    interviewed=df["Interview Status"].isin(["Passed","Rejected","Pending"]).sum()
    offered=df["Offer Status"].eq("Offer Made").sum()
    joined=df["Joining Status"].eq("Joined").sum()
    costs=df["Recruitment Cost"].sum(skipna=True)
    avg_cost_per_hire=costs/joined if joined else np.nan
    return {"Applications":app,"Passed Screening":screened,"Passed Interview":interviewed,"Offers":offered,"Joined":joined,
            "Application → Screening":rate(screened,app),"Screening → Interview":rate(interviewed,screened),
            "Interview → Offer":rate(offered,interviewed),"Offer Acceptance":rate(joined,offered),
            "Overall Hiring Conversion":rate(joined,app),"Cost per Hire":avg_cost_per_hire,
            "Average Time to Hire":df.loc[df["Joining Status"].eq("Joined"),"Time to Hire"].mean()}

def skills_gap(df):
    if not {"Required Skills","Skills Available"}.issubset(df.columns): return pd.DataFrame()
    rows=[]
    for _,r in df.iterrows():
        req={x.strip() for x in str(r["Required Skills"]).split(";") if x.strip()}
        avail={x.strip() for x in str(r["Skills Available"]).split(";") if x.strip()}
        gap=req-avail
        rows.extend([{"Department":r["Department"],"Job Role":r["Job Role"],"Skill":s,"Candidate Records with Gap":1} for s in gap])
    if not rows: return pd.DataFrame(columns=["Department","Job Role","Skill","Candidate Records with Gap"])
    return pd.DataFrame(rows).groupby(["Department","Job Role","Skill"],as_index=False)["Candidate Records with Gap"].sum().sort_values("Candidate Records with Gap",ascending=False)

def ai_prompt(df, summary, funnel, channel, roles, skills):
    metric_lines = "\n".join(
        f"{k}: {v:.2f}" if isinstance(v, (float, np.floating)) and pd.notna(v) else f"{k}: {v}"
        for k, v in summary.items()
    )
    return f"""You are an ethical HR analytics and workforce planning advisor. Analyze only aggregate recruitment-process information; do not rank, score, or recommend candidates and do not infer sensitive personal characteristics. Treat data patterns as descriptive, not causal.


Summary metrics:
{metric_lines}


Funnel counts:
{funnel.to_string(index=False)}


Recruitment channel summary:
{channel.to_string(index=False) if not channel.empty else 'Not available'}


Role/department summary:
{roles.to_string(index=False) if not roles.empty else 'Not available'}


Skill gap summary:
{skills.head(25).to_string(index=False) if not skills.empty else 'Not available'}


Produce a concise but actionable report with: (1) executive diagnosis, (2) funnel bottlenecks and cautious interpretations, (3) recruitment-channel improvement ideas, (4) job-description and skills clarity suggestions, (5) candidate communication and interview-process improvements, (6) timeline/resource recommendations, (7) workforce-planning considerations, (8) a 30/60/90-day action plan, and (9) fairness/privacy safeguards and measurable KPIs. Clearly label hypotheses and avoid claiming causation."""

# Sidebar controls
with st.sidebar:
    st.header("Data & Filters")
    mode=st.radio("Dataset",["Generate synthetic data","Upload CSV"],index=0)
    if mode=="Generate synthetic data":
        n=st.slider("Applications to generate",500,2000,1200,100)
        seed=st.number_input("Random seed",min_value=1,max_value=999999,value=42,step=1)
        days=st.slider("History (days)",60,730,365,30)
        df=synthesize_data(n,int(seed),days)
    else:
        upload=st.file_uploader("Upload recruitment CSV",type=["csv"])
        if upload is None:
            st.info("Upload a CSV to continue. A synthetic sample is shown until then.")
            df=synthesize_data(1000,42,365)
        else:
            try: df=clean_uploaded(pd.read_csv(upload))
            except Exception as e: st.error(str(e)); df=synthesize_data(1000,42,365)
    if not df.empty:
        min_date=df["Application Date"].min().date(); max_date=df["Application Date"].max().date()
        selected=st.date_input("Application date range",value=(min_date,max_date),min_value=min_date,max_value=max_date)
        if isinstance(selected,tuple) and len(selected)==2: start,end=selected
        else: start,end=min_date,max_date
        roles_filter=st.multiselect("Job role",sorted(df["Job Role"].dropna().unique()),default=list(df["Job Role"].dropna().unique()))
        dept_filter=st.multiselect("Department",sorted(df["Department"].dropna().unique()),default=list(df["Department"].dropna().unique()))
        source_filter=st.multiselect("Recruitment source",sorted(df["Source"].dropna().unique()),default=list(df["Source"].dropna().unique()))
        df=df[(df["Application Date"].dt.date>=start)& (df["Application Date"].dt.date<=end)&df["Job Role"].isin(roles_filter)&df["Department"].isin(dept_filter)&df["Source"].isin(source_filter)]

if df.empty:
    st.warning("No records match the selected filters. Adjust the filters.")
    st.stop()

summary=summarize(df)
funnel=funnel_counts(df)
joined=df[df["Joining Status"].eq("Joined")]
channel=df.groupby("Source",dropna=False).agg(Applications=("Candidate ID","count"),Offers=("Offer Status",lambda x:(x=="Offer Made").sum()),Joined=("Joining Status",lambda x:(x=="Joined").sum()),Total_Cost=("Recruitment Cost","sum"),Avg_Time_to_Hire=("Time to Hire","mean")).reset_index()
channel["Hiring Conversion %"]=channel["Joined"]/channel["Applications"]*100
channel["Cost per Hire"]=channel["Total_Cost"]/channel["Joined"].replace(0,np.nan)
role_summary=df.groupby(["Department","Job Role"],dropna=False).agg(Applications=("Candidate ID","count"),Screening_Passed=("Screening Status",lambda x:(x=="Passed").sum()),Offers=("Offer Status",lambda x:(x=="Offer Made").sum()),Joined=("Joining Status",lambda x:(x=="Joined").sum()),Avg_Time_to_Hire=("Time to Hire","mean"),Total_Recruitment_Cost=("Recruitment Cost","sum")).reset_index()
role_summary["Hiring Conversion %"]=role_summary["Joined"]/role_summary["Applications"]*100
skills=skills_gap(df)

# Top metrics
cols=st.columns(6)
for col,(label,value) in zip(cols,[("Applications",f"{summary['Applications']:,}"),("Joined",f"{summary['Joined']:,}"),("Overall conversion",f"{summary['Overall Hiring Conversion']:.1f}%"),("Offer acceptance",f"{summary['Offer Acceptance']:.1f}%"),("Cost / hire",f"₹{summary['Cost per Hire']:,.0f}" if pd.notna(summary['Cost per Hire']) else "N/A"),("Avg. time to hire",f"{summary['Average Time to Hire']:.1f} days" if pd.notna(summary['Average Time to Hire']) else "N/A")]):
    col.metric(label,value)


st.markdown("### Recruitment funnel")
fig,ax=plt.subplots(figsize=(10,4.2))
fc=funnel
ax.barh(fc["Stage"],fc["Candidates"])
ax.invert_yaxis(); ax.set_xlabel("Candidate records"); ax.grid(axis="x",alpha=.25)
for i,v in enumerate(fc["Candidates"]): ax.text(v,max(i-.05,0),f" {v:,}",va="center")
st.pyplot(fig); plt.close(fig)

# Conversion rates
st.markdown("### Stage conversion rates")
conv=pd.DataFrame({"Transition":["Application → Screening","Screening → Interview","Interview → Offer","Offer → Joined","Application → Joined"],"Rate (%)":[summary["Application → Screening"],summary["Screening → Interview"],summary["Interview → Offer"],summary["Offer Acceptance"],summary["Overall Hiring Conversion"]]})
st.dataframe(conv,use_container_width=True,hide_index=True)

# tabs
tabs = st.tabs(["Channel Analysis","Role & Department","Bottlenecks","Workforce Planning","Skills Gap","AI Advisor","Data"])
with tabs[0]:
    st.subheader("Recruitment channel performance")
    st.caption("Interpret channel outcomes in context of role mix, hiring difficulty, and sample size; channel differences are not causal evidence.")
    st.dataframe(channel.sort_values("Applications",ascending=False).rename(columns={"Total_Cost":"Total cost","Avg_Time_to_Hire":"Average time to hire (days)"}),use_container_width=True,hide_index=True)
    fig,ax=plt.subplots(figsize=(9,4)); ax.bar(channel["Source"],channel["Hiring Conversion %"]); ax.set_ylabel("Application-to-hire (%)"); ax.tick_params(axis="x",rotation=25); ax.grid(axis="y",alpha=.2); st.pyplot(fig); plt.close(fig)
with tabs[1]:
    st.subheader("Role and department performance")
    st.dataframe(role_summary.sort_values("Applications",ascending=False),use_container_width=True,hide_index=True)
    fig,ax=plt.subplots(figsize=(9,4)); ax.bar(role_summary["Job Role"],role_summary["Hiring Conversion %"]); ax.set_ylabel("Hiring conversion (%)"); ax.tick_params(axis="x",rotation=25); ax.grid(axis="y",alpha=.2); st.pyplot(fig); plt.close(fig)
with tabs[2]:
    st.subheader("Funnel bottleneck screening")
    stages=[summary["Application → Screening"],summary["Screening → Interview"],summary["Interview → Offer"],summary["Offer Acceptance"]]
    labels=["Application → Screening","Screening → Interview","Interview → Offer","Offer → Joined"]
    bottleneck=labels[int(np.argmin(stages))]
    st.metric("Lowest observed stage conversion",bottleneck,f"{min(stages):.1f}%")
    st.write("This identifies the lowest transition rate in the selected data. Investigate process design and context before attributing a cause.")
    st.dataframe(conv,use_container_width=True,hide_index=True)
    st.markdown("#### Potential diagnostic questions")
    diagnostic={"Application → Screening":"Are job requirements clear, are applications relevant, and are screening criteria consistent and job-related?","Screening → Interview":"Is interview scheduling timely, are candidates informed, and are screening/interview expectations aligned?","Interview → Offer":"Are role requirements and interview rubrics aligned; is decision turnaround predictable?","Offer → Joined":"Are compensation, candidate communication, expectations, and notice-period/timing issues understood?"}
    st.info(diagnostic[bottleneck])
with tabs[3]:
    st.subheader("Workforce demand versus recruitment progress")
    st.markdown("Enter planned openings by role to compare demand with hires. This is a planning scenario, not an automated staffing decision.")
    demand=pd.DataFrame({"Job Role":sorted(df["Job Role"].unique()),"Planned Openings":[0]*len(sorted(df["Job Role"].unique()))})
    demand=st.data_editor(demand,num_rows="fixed",use_container_width=True,key="demand_editor")
    progress=df.groupby("Job Role")["Joining Status"].apply(lambda x:(x=="Joined").sum()).reset_index(name="Hires")
    wp=demand.merge(progress,on="Job Role",how="left").fillna(0)
    wp["Remaining Openings"]=(wp["Planned Openings"]-wp["Hires"]).clip(lower=0)
    wp["Fulfillment %"]=np.where(wp["Planned Openings"]>0,wp["Hires"]/wp["Planned Openings"]*100,0)
    st.dataframe(wp,use_container_width=True,hide_index=True)
    fig,ax=plt.subplots(figsize=(9,4)); ax.bar(wp["Job Role"],wp["Planned Openings"],label="Planned"); ax.bar(wp["Job Role"],wp["Hires"],label="Hired"); ax.set_ylabel("Headcount"); ax.tick_params(axis="x",rotation=25); ax.legend(); ax.grid(axis="y",alpha=.2); st.pyplot(fig); plt.close(fig)
with tabs[4]:
    st.subheader("Aggregate skills-gap analysis (optional fields)")
    if skills.empty: st.info("No skill-gap records available. Provide Required Skills and Skills Available columns in uploaded data.")
    else:
        st.caption("This view summarizes skill differences at record level. It is not candidate ranking or selection advice.")
        st.dataframe(skills,use_container_width=True,hide_index=True)
        if not skills.empty:
            fig,ax=plt.subplots(figsize=(9,4)); top=skills.head(15); ax.barh(top["Skill"],top["Candidate Records with Gap"]); ax.invert_yaxis(); ax.set_xlabel("Records with skill gap"); ax.grid(axis="x",alpha=.2); st.pyplot(fig); plt.close(fig)
with tabs[5]:
    st.subheader("GenAI recruitment process advisor")
    st.warning("AI provides process-level suggestions only. It must not rank candidates or make hiring decisions. Review recommendations with HR and legal/compliance teams.")
    api_key=st.text_input("OpenAI API key (optional)",type="password",value=os.getenv("OPENAI_API_KEY", ""),help="Alternatively configure OPENAI_API_KEY in Streamlit Secrets.")
    model=st.text_input("Model",value="gpt-4o-mini")
    if st.button("Generate recruitment improvement report",type="primary"):
        if not api_key: st.error("Provide an API key to use the AI advisor.")
        else:
            try:
                from openai import OpenAI
                prompt=ai_prompt(df,summary,funnel,channel,role_summary,skills)
                with st.spinner("Generating process-level recommendations..."):
                    response=OpenAI(api_key=api_key).chat.completions.create(model=model,messages=[{"role":"system","content":"You are an ethical HR operations and workforce planning advisor. Never score or rank individual candidates. Avoid sensitive attributes and ensure suggestions are job-related, aggregate, cautious, and actionable."},{"role":"user","content":prompt}],temperature=.3)
                st.markdown(response.choices[0].message.content)
            except Exception as e: st.error(f"AI request failed: {e}")
with tabs[6]:
    st.subheader("Filtered recruitment records")
    st.dataframe(df,use_container_width=True,hide_index=True)
    st.download_button("Download filtered CSV",df.to_csv(index=False).encode("utf-8"),"recruitment_filtered.csv","text/csv")
    st.download_button("Download funnel summary CSV",conv.to_csv(index=False).encode("utf-8"),"recruitment_funnel_summary.csv","text/csv")

st.divider()
st.caption("Ethical use: Analyze aggregate recruitment process outcomes and job-related criteria only. Do not use this app to rank candidates or infer sensitive characteristics. Validate hypotheses before acting.")
