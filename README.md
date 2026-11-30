# Recruitment Funnel Analytics and Workforce Planning

An interactive Streamlit application for aggregate recruitment-process analytics, hiring funnel conversion, recruitment-channel comparison, bottleneck screening, workforce demand planning, optional skills-gap summaries, and process-level GenAI recommendations.


## Problem
Organizations can experience long recruitment timelines, recruitment expenditure, and candidate attrition at different stages. This app helps HR and hiring managers review the funnel, compare process outcomes across job roles, departments, and channels, spot low-conversion stages, and compare hires with planned openings. It supports process investigation; it is **not a candidate ranking, screening, or automated selection system**.

## Features
- Synthetic recruitment dataset with 500–2,000 application records (default 1,200).
- Upload a CSV with required recruitment-process columns.
- Application date, role, department, and recruitment-source filters.
- Recruitment funnel visualization: Applications → Screening Passed → Interview Reached → Offers → Joined.
- Conversion indicators: application-to-screening, screening-to-interview, interview-to-offer, offer acceptance, and application-to-hire.
- Recruitment channel comparison: application volumes, offers, hires, conversion, costs, cost-per-hire, and average time-to-hire.
- Role and department analysis.
- Bottleneck screening based on the lowest observed funnel transition rate, with process diagnostic questions.
- Editable workforce demand table to compare planned openings with observed hires and calculate remaining openings/fulfillment.
- Optional aggregate skills-gap summary when `Required Skills` and `Skills Available` are supplied.
- Optional OpenAI-powered process improvement report: channel, job-description, candidate communication, interview, timelines, workforce planning, and 30/60/90-day actions.
- CSV downloads for filtered data and funnel conversion summary.

## Data dictionary
| Column | Description |
|---|---|
| Candidate ID | Anonymous candidate record ID (not used to rank people) |
| Job ID | Position/requisition identifier |
| Job Role | Position applied for |
| Department | Hiring department |
| Application Date | Date of application |
| Source | Recruitment channel |
| Screening Status | Screening result (`Passed`, `Rejected`, `Pending`) |
| Interview Status | Interview outcome/state (`Passed`, `Rejected`, `Pending`, `Not Reached`) |
| Offer Status | Offer stage (`Offer Made`, `No Offer`, `Not Reached`) |
| Joining Status | Joining outcome (`Joined`, `Declined`, `Not Applicable`) |
| Recruitment Cost | Estimated acquisition/recruitment expenditure allocated to application record |
| Time to Hire | Simulated days from application to joining for joined records |
| Salary Offered | Illustrative offered annual compensation (synthetic records) |
| Required Skills | Job-related skills for role (semicolon-separated) |
| Skills Available | Synthetic skill set for the record (semicolon-separated) |


## KPI definitions
- **Application → Screening:** records marked `Passed` in screening / applications.
- **Screening → Interview:** records that reached an interview (`Passed`, `Rejected`, or `Pending`) / passed screening.
- **Interview → Offer:** offers made / records that reached interview.
- **Offer acceptance:** joined / offers made.
- **Overall hiring conversion:** joined / applications.
- **Cost per hire:** total recorded recruitment cost in the filtered dataset / hires. The synthetic dataset assigns recruitment expenditure at application-record level; actual organizations should define and reconcile costs consistently.
- **Average time to hire:** average recorded `Time to Hire` for joined records only. For uploaded data, define the field consistently (typically application-to-accepted/joined date, according to HR policy).
- **Workforce fulfillment:** hires in the selected data / planned openings entered by the user. Interpret dates and requisition timing before using it as a staffing status.

## Ethical use and limitations
- The app analyzes process-level aggregates and job-related fields. It does not rank, score, recommend, or automatically select candidates.
- Do not add sensitive personal attributes or use them to make recruitment decisions.
- Synthetic data are illustrative, not evidence about a real organization.
- Differences among channels, roles, or departments are descriptive; they do not establish causation and may be confounded by role mix or hiring difficulty.
- Candidate-record skill-gap counts are aggregate summaries for process/role planning—not individual assessments or screening recommendations.
- GenAI output can be incorrect or incomplete. Review recommendations with HR, hiring managers, and relevant legal/compliance stakeholders before implementation.
- Avoid uploading personal, confidential, or identifiable candidate data unless permitted by organizational policy and appropriate data protection controls are in place.

## CSV upload schema
The following fields are required:
`Candidate ID`, `Job Role`, `Department`, `Application Date`, `Source`, `Screening Status`, `Interview Status`, `Offer Status`, `Joining Status`.

Optional fields: `Job ID`, `Recruitment Cost`, `Time to Hire`, `Salary Offered`, `Required Skills`, `Skills Available`. The app fills missing optional fields with blank/NA values. Dates should be parseable. Use status labels consistent with the synthetic dataset or normalize them before upload.

## Run locally
Use Python 3.12 (recommended for dependency compatibility). In a virtual environment:

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
# source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Deploy to Streamlit Community Cloud
1. Push `app.py`, `requirements.txt`, and `README.md` to a GitHub repository.
2. Create a Streamlit Community Cloud app from the repository, branch, and `app.py` entry point.
3. Select **Python 3.12** in the deployment's advanced settings/runtime selection.
4. Wait for dependencies to install and inspect the app logs if deployment fails.
5. For AI Advisor, configure the secret `OPENAI_API_KEY` in app settings or enter an API key in the app. The API key is not required for other dashboard features.

Example Streamlit Secrets configuration:
```toml
OPENAI_API_KEY = "your-api-key"
```

## Suggested classroom exercise
1. Identify the lowest funnel transition.
2. Compare channel outcomes while noting role-mix and sample-size limitations.
3. Identify a role/department with hiring progress below planned openings.
4. Review cost per hire and time-to-hire metrics.
5. Draft a process improvement experiment and specify KPIs for follow-up.
6. Discuss ethical safeguards: transparent job criteria, consistent structured interviews, candidate communication, accessibility, privacy, and human accountability.

## Technology
Python, Streamlit, Pandas, NumPy, Matplotlib, and optional OpenAI API integration.
