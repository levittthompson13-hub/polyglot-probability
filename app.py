import streamlit as st
import pandas as pd
import sqlite3
import subprocess
import json
import os

# 1. Config Web Dashboard Theme & Interface
st.set_page_config(page_title="Polyglot Probability Dashboard", page_icon="⚡", layout="wide")

# 2. Database Creation & SQL Schema Setup
def init_database():
    conn = sqlite3.connect("history.db")
    cursor = conn.cursor()
    if os.path.exists("setup.sql"):
        with open("setup.sql", "r") as sql_file:
            cursor.executescript(sql_file.read())
    conn.commit()
    conn.close()

init_database()

# 3. Read JSON Branch Tree Structures
if not os.path.exists("story.json"):
    st.error("Missing critical file: story.json mapping is not found in local workspace.")
    st.stop()

with open("story.json", "r") as f:
    story = json.load(f)

# 4. Handle Persistent Web Session Parameters
if "current_node" not in st.session_state:
    st.session_state.current_node = "start"

# 5. Core Interface Setup
st.title("⚡ Polyglot Branching & Probability Pipeline")
st.markdown("This live system coordinates **JSON configs**, compiles and runs a **C++ background binary** for calculations, and commits states using **SQL databases**.")
st.markdown("---")

left_panel, right_panel = st.columns([1, 1])

with left_panel:
    st.header("🎮 Story Engine Instance")
    active_id = st.session_state.current_node
    node = story[active_id]
    
    # Display story text inside a graphical block
    st.info(node["text"])
    
    # Check if there are paths left to pick
    if node["choices"]:
        st.subheader("Select your next tactical decision:")
        for index, pathway in enumerate(node["choices"]):
            if st.button(pathway["text"], key=f"path_{active_id}_{index}", use_container_width=True):
                
                # PIPELINE BRIDGE: Call the compiled C++ binary through a background sub-process
                cpp_call = subprocess.run(
                    ["./roll_engine", str(pathway['chance'])],
                    capture_output=True, text=True
                )
                
                # Fetch raw number outputted by C++
                rolled_decimal = float(cpp_call.stdout.strip())
                
                # Capture the operational code outputted by the compiled C++ engine (0=Success, 1=Fail)
                if cpp_call.returncode == 0:
                    result_state = "SUCCESS"
                    st.session_state.current_node = pathway['success']
                else:
                    result_state = "FAILURE"
                    st.session_state.current_node = pathway['fail']
                
                # DATABASE COMMITS: Write actions to SQL files using transaction processing queries
                db_conn = sqlite3.connect("history.db")
                db_cursor = db_conn.cursor()
                db_cursor.execute(
                    "INSERT INTO game_logs (chosen_path, target_chance, dice_roll, outcome) VALUES (?, ?, ?, ?)",
                    (pathway['text'], pathway['chance'], rolled_decimal, result_state)
                )
                db_conn.commit()
                db_conn.close()
                
                # Reload client viewport to dynamically populate real-time metrics
                st.rerun()
    else:
        st.success("🎉 Endpoint terminal achieved. This path evaluation run is concluded.")
        if st.button("🔄 Reset Environment Memory", use_container_width=True):
            st.session_state.current_node = "start"
            st.rerun()

with right_panel:
    st.header("📊 Analytical Metrics Window")
    
    # Query Database contents directly into pandas memory frames
    db_conn = sqlite3.connect("history.db")
    dataframe = pd.read_sql_query("SELECT id, timestamp, dice_roll, target_chance, outcome FROM game_logs ORDER BY id DESC", db_conn)
    db_conn.close()
    
    if not dataframe.empty:
        total_evaluations = len(dataframe)
        successful_rolls = len(dataframe[dataframe['outcome'] == 'SUCCESS'])
        ratio_percentage = (successful_rolls / total_evaluations) * 100
        
        # Display statistical value cards
        metric_col1, metric_col2 = st.columns(2)
        metric_col1.metric("Total Iterations Executed", total_evaluations)
        metric_col2.metric("Calculated Win Ratio", f"{ratio_percentage:.1f}%")
        
        # Graphical Plot Engine
        st.subheader("Random Value Variance History")
        chart_view = dataframe.rename(columns={"dice_roll": "C++ Random Roll Value", "id": "Evaluation ID"})
        st.line_chart(chart_view, x="Evaluation ID", y="C++ Random Roll Value")
        
        # Output SQL Database inside an interactive viewer table
        st.subheader("Live SQL Database View")
        st.dataframe(dataframe, use_container_width=True)
    else:
        st.warning("The database is currently empty. Make a decision choice on the left dashboard panel to generate analytics logs.")
