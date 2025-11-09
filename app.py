# Wellness Dashboard - Streamlit App
# This app will visualize meeting data, system usage, focus score, and provide wellness suggestions.

import streamlit as st
import pandas as pd
import datetime
from icalendar import Calendar
from io import StringIO
import os

st.set_page_config(page_title="Employee Wellness Dashboard", layout="wide")
st.title("Employee Wellness Dashboard")

# Upload and parse .ics calendar file
def parse_ics(file):
    content = file.read().decode('utf-8')
    cal = Calendar.from_ical(content)
    meetings = []
    for component in cal.walk():
        if component.name == "VEVENT":
            start = component.get('dtstart').dt
            if isinstance(start, datetime.datetime):
                start = start.date()
            meetings.append(start)
    df = pd.DataFrame(meetings, columns=['date'])
    df['count'] = 1
    return df.groupby('date').count().reset_index().rename(columns={'count': 'meetings'})

uploaded_file = st.file_uploader("Upload your Outlook (.ics) calendar file for meeting analysis", type=["ics"])
if uploaded_file:
    meetings = parse_ics(uploaded_file)
    st.success("Calendar file uploaded and parsed!")
else:
    # Fallback to sample data
    meetings = pd.DataFrame({
        'date': pd.date_range(end=datetime.date.today(), periods=7),
        'meetings': [3, 5, 2, 4, 6, 3, 1]
    })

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

# Progress tracker for wellness challenge
st.header("Wellness Challenge Progress Tracker")

WELLNESS_CHALLENGES = [
    "This week: Take a 2-minute stretch break every hour!",
    "This week: Drink at least 6 glasses of water each day.",
    "This week: Try a 5-minute mindfulness exercise every morning.",
    "This week: Keep your posture in check throughout your workday.",
    "This month: Aim for a focus score above 80 for 3 consecutive days!",
    "This month: Limit your daily meetings to 4 or fewer whenever possible.",
    "This month: Take a walk outside during your lunch break at least twice a week."
]

today = datetime.date.today()
week_num = today.isocalendar()[1]
month_num = today.month
if week_num % 2 == 0:
    challenge = WELLNESS_CHALLENGES[week_num % len(WELLNESS_CHALLENGES)]
else:
    challenge = WELLNESS_CHALLENGES[month_num % len(WELLNESS_CHALLENGES)]

st.subheader(f"Current Challenge: {challenge}")

# Simple progress tracker (checkboxes)
progress_file = 'challenge_progress.csv'
if os.path.exists(progress_file):
    progress_df = pd.read_csv(progress_file)
else:
    progress_df = pd.DataFrame({'date': [], 'completed': []})

completed_today = today.strftime('%Y-%m-%d') in progress_df['date'].values
completed = st.checkbox("I completed today's challenge!", value=completed_today)

if completed and not completed_today:
    progress_df = progress_df.append({'date': today.strftime('%Y-%m-%d'), 'completed': True}, ignore_index=True)
    progress_df.to_csv(progress_file, index=False)
    st.success("Progress saved!")

# Show progress for the week
week_dates = [today - datetime.timedelta(days=i) for i in range(6, -1, -1)]
week_strs = [d.strftime('%Y-%m-%d') for d in week_dates]
week_progress = progress_df[progress_df['date'].isin(week_strs)]
progress_count = week_progress['completed'].sum() if not week_progress.empty else 0
st.progress(progress_count / 7)
st.write(f"You have completed the challenge {int(progress_count)} out of 7 days this week.")
