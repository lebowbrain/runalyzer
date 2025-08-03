import streamlit as st
import pandas as pd
import fitdecode
import matplotlib.pyplot as plt

st.title("Runalyzer: Analyze Your .fit Running Files")

uploaded_files = st.file_uploader("Upload one or more .fit files", accept_multiple_files=True)

def parse_fit(uploaded_file):
    try:
        with fitdecode.FitReader(uploaded_file) as fit:
            session_data = {}
            for frame in fit:
                if frame.frame_type == fitdecode.FIT_FRAME_DATA and frame.name == "session":
                    for field in frame.fields:
                        session_data[field.name] = field.value
                    break

        if session_data.get("sport") != "running":
            return None

        return {
            "File": uploaded_file.name,
            "Start Time": session_data.get("start_time"),
            "Distance (km)": round(session_data.get("total_distance", 0) / 1000, 2),
            "Duration (min)": round(session_data.get("total_elapsed_time", 0) / 60, 2),
            "Avg HR": session_data.get("avg_heart_rate"),
            "Calories": session_data.get("total_calories"),
            "Elevation Gain (m)": session_data.get("total_ascent"),
            "Temperature (C)": session_data.get("avg_temperature")
        }
    except Exception as e:
        return {"File": uploaded_file.name, "Error": str(e)}

if uploaded_files:
    results = []
    for file in uploaded_files:
        summary = parse_fit(file)
        if summary:
            results.append(summary)

    df = pd.DataFrame(results)
    st.write("### Summary Table", df)

    if not df.empty:
        df = df.sort_values("Start Time")
        fig, ax = plt.subplots()
        ax.plot(df["Start Time"], df["Avg HR"], marker='o', label='Avg HR')
        ax.set_xlabel("Date")
        ax.set_ylabel("Heart Rate")
        ax.set_title("Heart Rate Over Time")
        st.pyplot(fig)

