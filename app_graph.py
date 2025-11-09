import streamlit as st
import pandas as pd
import datetime
import msal
import requests

# Azure AD app credentials (replace with your values)
CLIENT_ID = 'YOUR_CLIENT_ID'
CLIENT_SECRET = 'YOUR_CLIENT_SECRET'
TENANT_ID = 'YOUR_TENANT_ID'
AUTHORITY = f"https://login.microsoftonline.com/{TENANT_ID}"
SCOPE = ["https://graph.microsoft.com/.default"]

# Function to get access token
def get_token():
    app = msal.ConfidentialClientApplication(
        CLIENT_ID, authority=AUTHORITY, client_credential=CLIENT_SECRET
    )
    result = app.acquire_token_for_client(scopes=SCOPE)
    return result['access_token']

# Function to fetch calendar events from Outlook/Teams
def get_calendar_events(token, user_email):
    url = f"https://graph.microsoft.com/v1.0/users/{user_email}/calendar/events"
    headers = {'Authorization': f'Bearer {token}'}
    events = []
    response = requests.get(url, headers=headers)
    if response.status_code == 200:
        for event in response.json().get('value', []):
            start = event['start']['dateTime']
            events.append(start[:10])  # YYYY-MM-DD
    return pd.DataFrame(events, columns=['date'])

st.set_page_config(page_title="Employee Wellness Dashboard", layout="wide")
st.title("Employee Wellness Dashboard")

# User input for email (or use authenticated user in production)
user_email = st.text_input("Enter your work email to fetch meeting data:")

meetings = pd.DataFrame({'date': [], 'meetings': []})
if user_email and st.button("Fetch Meetings from Outlook/Teams"):
    with st.spinner("Fetching data from Microsoft Graph API..."):
        try:
            token = get_token()
            meetings_df = get_calendar_events(token, user_email)
            if not meetings_df.empty:
                meetings_df['count'] = 1
                meetings = meetings_df.groupby('date').count().reset_index().rename(columns={'count': 'meetings'})
                st.success("Meeting data fetched successfully!")
            else:
                st.warning("No meetings found for this user.")
        except Exception as e:
            st.error(f"Error fetching data: {e}")
else:
    # Fallback to sample data
    meetings = pd.DataFrame({
        'date': pd.date_range(end=datetime.date.today(), periods=7),
        'meetings': [3, 5, 2, 4, 6, 3, 1]
    })

# Placeholder for system usage and focus score (replace with real data as needed)
import os
focus_scores_path = '../focus_scores.csv'
if os.path.exists(focus_scores_path):
    focus_scores = pd.read_csv(focus_scores_path, names=['date', 'score'])
else:
    focus_scores = pd.DataFrame({'date': [], 'score': []})

system_usage = pd.DataFrame({
    'date': pd.date_range(end=datetime.date.today(), periods=7),
    'active_hours': [7, 8, 6, 9, 8, 7, 5]
})

col1, col2, col3 = st.columns(3)

with col1:
    st.subheader("Meetings per Day")
    st.bar_chart(meetings.set_index('date'))

with col2:
    st.subheader("System Active Hours")
    st.line_chart(system_usage.set_index('date'))

with col3:
    st.subheader("Focus Score Trend")
    if not focus_scores.empty:
        st.line_chart(focus_scores.set_index('date'))
    else:
        st.info("No focus score data available.")

# Weekly summary and wellness suggestions
st.header("Weekly Wellness Insights")

avg_meetings = meetings['meetings'].mean()
avg_active = system_usage['active_hours'].mean()
avg_focus = focus_scores['score'].mean() if not focus_scores.empty else None

if avg_meetings > 5:
    st.warning("You have a high number of meetings. Consider blocking focus time.")
if avg_active > 8:
    st.warning("You are working long hours. Remember to take breaks and disconnect.")
if avg_focus is not None and avg_focus < 60:
    st.warning("Your focus score is low. Try reducing distractions and taking regular breaks.")
if avg_focus is not None and avg_focus >= 80:
    st.success("Great focus this week! Keep it up.")

st.markdown("---")
st.markdown("**Wellness Tips:**")
st.markdown("- Schedule short breaks between meetings.")
st.markdown("- Stay hydrated and stretch regularly.")
st.markdown("- Review your work patterns and adjust for better balance.")
