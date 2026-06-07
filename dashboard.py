"""
dashboard.py — Task Scheduler Elite Dashboard
Run: python -m streamlit run dashboard.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import sys
import time

sys.path.insert(0, ".")
from src.generator import (
    generate_tasks, generate_cpu_tasks,
    generate_project_tasks, tasks_to_dataframe,
)
from src.scheduler  import TaskScheduler
from src.analyzer   import ScheduleAnalyzer
from src.reporter   import generate_all_reports
from src.algorithms import ALGORITHMS

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Task Scheduler",
    page_icon="🗓️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Elite CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700;900&display=swap');
  * { font-family: 'Inter', sans-serif !important; }
  .stApp { background: #020408; }

  section[data-testid="stSidebar"] {
      background: linear-gradient(180deg,#0a0f1e,#050810) !important;
      border-right: 1px solid #1a2744;
  }
  [data-testid="stMetric"] {
      background: linear-gradient(135deg,#0a0f1e,#0d1526);
      border: 1px solid #1a2744;
      border-radius: 16px;
      padding: 20px !important;
      position: relative; overflow: hidden;
  }
  [data-testid="stMetric"]::before {
      content:''; position:absolute;
      top:0; left:0; right:0; height:2px;
      background: linear-gradient(90deg,#f59e0b,#ef4444,#f59e0b);
  }
  [data-testid="stMetricValue"] {
      font-size:2rem !important; font-weight:900 !important;
      background: linear-gradient(135deg,#f59e0b,#ef4444);
      -webkit-background-clip:text;
      -webkit-text-fill-color:transparent;
  }
  [data-testid="stMetricLabel"] {
      color:#8892b0 !important;
      font-size:0.75rem !important;
      text-transform:uppercase; letter-spacing:1px;
  }
  .hero-card {
      background: linear-gradient(135deg,#0a0f1e,#0d1526,#0a0f1e);
      border: 1px solid #1a2744; border-radius:20px;
      padding:30px; margin:10px 0;
      position:relative; overflow:hidden;
  }
  .hero-card::before {
      content:''; position:absolute;
      top:0; left:0; right:0; height:3px;
      background: linear-gradient(90deg,#f59e0b,#ef4444,#10b981,#f59e0b);
      background-size:200% 100%;
      animation: move 3s linear infinite;
  }
  @keyframes move {
      0%{background-position:0%} 100%{background-position:200%}
  }
  .task-card {
      background:#0a0f1e; border:1px solid #1a2744;
      border-radius:12px; padding:14px; margin:6px 0;
  }
  .algo-card {
      background:#0a0f1e; border:1px solid #1a2744;
      border-radius:12px; padding:16px; margin:6px 0;
      position:relative; overflow:hidden;
  }
  .section-title {
      font-size:1.1rem; font-weight:700; color:#ccd6f6;
      margin:16px 0 8px; padding-left:10px;
      border-left:3px solid #f59e0b;
  }
  .insight-card {
      background:#0a0f1e; border:1px solid #1a2744;
      border-left:4px solid #f59e0b;
      border-radius:10px; padding:12px 16px; margin:6px 0;
      color:#ccd6f6; font-size:0.9rem;
  }
  .stButton>button {
      background:linear-gradient(135deg,#f59e0b,#ef4444) !important;
      color:white !important; border:none !important;
      border-radius:12px !important; font-weight:700 !important;
      padding:12px 28px !important; width:100% !important;
  }
  div[data-testid="stDataFrame"] {
      border:1px solid #1a2744 !important;
      border-radius:12px !important;
  }
</style>
""", unsafe_allow_html=True)

# ── Plotly theme ──────────────────────────────────────────────────────────────
PT = dict(
    template="plotly_dark",
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(10,15,30,0.8)",
    font=dict(family="Inter", color="#8892b0"),
)

ALGO_COLORS = {
    "FCFS":               "#3b82f6",
    "SJF":                "#10b981",
    "Priority":           "#f59e0b",
    "EDF":                "#ef4444",
    "Round Robin":        "#8b5cf6",
    "Greedy (Max Profit)":"#ec4899",
    "LLF":                "#14b8a6",
}

# ── Sidebar ───────────────────────────────────────────────────────────────────
st.sidebar.markdown("""
<div style='text-align:center;padding:20px 0'>
  <div style='font-size:3rem'>🗓️</div>
  <div style='font-size:1.3rem;font-weight:900;
    background:linear-gradient(135deg,#f59e0b,#ef4444);
    -webkit-background-clip:text;
    -webkit-text-fill-color:transparent'>
    TaskScheduler
  </div>
  <div style='color:#8892b0;font-size:0.8rem'>
    DSA Optimization Engine
  </div>
</div>
""", unsafe_allow_html=True)

st.sidebar.markdown("---")

page = st.sidebar.radio("", [
    "🏠 Overview",
    "📋 Task Manager",
    "⚡ Algorithm Battle",
    "📅 Gantt Chart",
    "📊 Analytics",
    "🔬 What-If Simulator",
])

st.sidebar.markdown("---")
st.sidebar.markdown("### ⚙️ Settings")

task_type = st.sidebar.selectbox(
    "Task Set Type",
    ["General Tasks", "CPU Processes", "Project Tasks"]
)
n_tasks = st.sidebar.slider(
    "Number of Tasks", 5, 30, 15
)
quantum = st.sidebar.slider(
    "Round Robin Quantum", 1, 10, 3
)
seed    = st.sidebar.number_input(
    "Random Seed", value=42
)

st.sidebar.markdown("---")
st.sidebar.markdown("""
<div style='color:#8892b0;font-size:0.75rem'>
  <b style='color:#f59e0b'>Algorithms:</b><br>
  • FCFS — First Come First Served<br>
  • SJF  — Shortest Job First<br>
  • Priority Scheduling<br>
  • EDF  — Earliest Deadline First<br>
  • Round Robin (Preemptive)<br>
  • Greedy Max Profit<br>
  • LLF  — Least Laxity First<br><br>
  <b style='color:#f59e0b'>DSA Used:</b><br>
  • Min Heap / Priority Queue<br>
  • Greedy Algorithm<br>
  • Sorting Algorithms<br>
  • Dynamic Priority
</div>
""", unsafe_allow_html=True)

# ── Load data ─────────────────────────────────────────────────────────────────
@st.cache_data
def load_and_run(task_type, n_tasks, quantum, seed):
    if task_type == "CPU Processes":
        tasks = generate_cpu_tasks(n_tasks, seed)
    elif task_type == "Project Tasks":
        tasks = generate_project_tasks(n_tasks, seed)
    else:
        tasks = generate_tasks(n_tasks, seed)

    from src.algorithms import ALGORITHMS, round_robin
    import copy
    ALGORITHMS["Round Robin"] = lambda t: round_robin(
        t, quantum=quantum
    )

    scheduler = TaskScheduler()
    scheduler.load_tasks(tasks).run("all")
    analyzer  = ScheduleAnalyzer(scheduler)
    return scheduler, analyzer, tasks

scheduler, analyzer, tasks = load_and_run(
    task_type, n_tasks, quantum, int(seed)
)
best = scheduler.best_algo

# ═════════════════════════════════════════════════════════════════════════════
# PAGE 1 — OVERVIEW
# ═════════════════════════════════════════════════════════════════════════════
if page == "🏠 Overview":
    st.markdown("""
    <div class='hero-card'>
      <h1 style='margin:0;font-size:2.2rem;font-weight:900;
        background:linear-gradient(135deg,#f59e0b,#ef4444,#10b981);
        -webkit-background-clip:text;
        -webkit-text-fill-color:transparent'>
        🗓️ Task Scheduler Optimization System
      </h1>
      <p style='color:#8892b0;margin:8px 0 0;font-size:1rem'>
        FCFS • SJF • Priority • EDF • Round Robin • Greedy • LLF
      </p>
    </div>
    """, unsafe_allow_html=True)

    # KPIs
    task_stats = analyzer.task_analysis()
    best_m     = scheduler.metrics.get(best, {})

    c1,c2,c3,c4,c5,c6 = st.columns(6)
    c1.metric("📋 Total Tasks",    task_stats["total_tasks"])
    c2.metric("⚡ Algorithms",     7)
    c3.metric("🏆 Best Algorithm", best)
    c4.metric("✅ Completed",      best_m.get("completed",0))
    c5.metric("💰 Total Profit",
              f"₹{best_m.get('total_profit',0):.0f}")
    c6.metric("📈 Score",
              f"{best_m.get('score',0):.1f}")

    st.markdown("---")

    # Algorithm overview cards
    st.markdown(
        '<div class="section-title">'
        '⚡ Scheduling Algorithms</div>',
        unsafe_allow_html=True
    )

    algos_info = [
        ("FCFS",  "O(N log N)", "Non-preemptive",
         "First Come First Served — simple queue order",
         "#3b82f6"),
        ("SJF",   "O(N²)",      "Non-preemptive",
         "Shortest Job First — minimizes avg wait time",
         "#10b981"),
        ("Priority", "O(N log N)", "Non-preemptive",
         "Min Heap priority queue — high priority first",
         "#f59e0b"),
        ("EDF",   "O(N log N)", "Non-preemptive",
         "Earliest Deadline First — optimal for deadlines",
         "#ef4444"),
        ("Round Robin", "O(N×T/Q)", "Preemptive",
         "Time quantum sharing — fair CPU allocation",
         "#8b5cf6"),
        ("Greedy", "O(N²)",     "Greedy",
         "Max profit job scheduling — best total value",
         "#ec4899"),
        ("LLF",   "O(N²)",      "Dynamic Priority",
         "Least Laxity First — minimum slack time",
         "#14b8a6"),
    ]

    cols = st.columns(4)
    for i, (name, complexity, atype,
            desc, color) in enumerate(algos_info):
        with cols[i % 4]:
            m = scheduler.metrics.get(name, {})
            st.markdown(f"""
            <div class='algo-card'>
              <div style='color:{color};font-weight:700;
                margin-bottom:6px'>{name}</div>
              <div style='background:#1a2744;color:#8892b0;
                padding:2px 8px;border-radius:8px;
                font-size:0.7rem;font-family:monospace;
                display:inline-block;margin-bottom:6px'>
                {complexity}
              </div>
              <div style='color:#8892b0;font-size:0.75rem;
                margin-bottom:8px'>{desc}</div>
              <div style='color:#ccd6f6;font-size:0.8rem'>
                ✅ {m.get('completed',0)}/{m.get('total_tasks',0)}
                &nbsp;•&nbsp;
                ₹{m.get('total_profit',0):.0f}
                &nbsp;•&nbsp;
                {m.get('score',0):.1f}pts
              </div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("---")

    # Score comparison
    st.markdown(
        '<div class="section-title">'
        '📊 Algorithm Score Comparison</div>',
        unsafe_allow_html=True
    )

    algos  = list(scheduler.metrics.keys())
    scores = [scheduler.metrics[a]["score"] for a in algos]
    colors = [ALGO_COLORS.get(a, "#888") for a in algos]

    fig_score = go.Figure(go.Bar(
        x=algos, y=scores,
        marker=dict(
            color=colors,
            line=dict(color="#020408", width=1)
        ),
        text=[f"{s:.1f}" for s in scores],
        textposition="outside",
    ))
    fig_score.update_layout(
        **PT, height=320,
        yaxis=dict(title="Score", range=[0,105]),
        margin=dict(t=20,b=20,l=20,r=20)
    )
    st.plotly_chart(fig_score, use_container_width=True)

# ═════════════════════════════════════════════════════════════════════════════
# PAGE 2 — TASK MANAGER
# ═════════════════════════════════════════════════════════════════════════════
elif page == "📋 Task Manager":
    st.markdown("""
    <div class='hero-card'>
      <h2 style='margin:0;color:#f59e0b'>📋 Task Manager</h2>
      <p style='color:#8892b0;margin:5px 0 0'>
        View and analyze all tasks in the system
      </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    # Task stats
    task_stats = analyzer.task_analysis()
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("📋 Total Tasks",
              task_stats["total_tasks"])
    c2.metric("🔴 High Priority",
              task_stats["high_priority"])
    c3.metric("⏰ Tight Deadlines",
              task_stats["tight_deadline"])
    c4.metric("💰 Total Profit",
              f"₹{task_stats['total_profit']:.2f}")

    st.markdown("---")

    # Filters
    col1, col2, col3 = st.columns(3)
    with col1:
        dept_filter = st.selectbox(
            "Filter by Department",
            ["All"] + list(set(
                t.department for t in tasks
            ))
        )
    with col2:
        pri_filter = st.selectbox(
            "Filter by Priority",
            ["All", "High (1-3)", "Medium (4-6)",
             "Low (7-10)"]
        )
    with col3:
        sort_by = st.selectbox(
            "Sort By",
            ["priority","deadline","duration","profit"]
        )

    df = tasks_to_dataframe(tasks)

    if dept_filter != "All":
        df = df[df["department"] == dept_filter]

    if pri_filter == "High (1-3)":
        df = df[df["priority"] <= 3]
    elif pri_filter == "Medium (4-6)":
        df = df[(df["priority"] >= 4) &
                (df["priority"] <= 6)]
    elif pri_filter == "Low (7-10)":
        df = df[df["priority"] >= 7]

    df = df.sort_values(sort_by)

    st.markdown(
        '<div class="section-title">📋 Task List</div>',
        unsafe_allow_html=True
    )
    st.dataframe(
        df[["id","name","priority","deadline",
            "duration","profit","department",
            "assigned_to","arrival"]],
        use_container_width=True, height=400,
    )

    st.markdown("---")

    col_a, col_b = st.columns(2)

    with col_a:
        # Priority distribution
        st.markdown(
            '<div class="section-title">'
            '⚡ Priority Distribution</div>',
            unsafe_allow_html=True
        )
        df_all = tasks_to_dataframe(tasks)
        fig_pri = px.histogram(
            df_all, x="priority", nbins=10,
            color_discrete_sequence=["#f59e0b"],
            template="plotly_dark",
        )
        fig_pri.update_layout(
            **PT, height=280,
            xaxis_title="Priority Level",
            yaxis_title="Count",
            margin=dict(t=20,b=20,l=20,r=20)
        )

        
        st.plotly_chart(
            fig_pri, use_container_width=True
        )

    with col_b:
        # Department pie
        st.markdown(
            '<div class="section-title">'
            '🏢 Tasks by Department</div>',
            unsafe_allow_html=True
        )
        dept_counts = df_all["department"].value_counts()
        fig_dept = go.Figure(go.Pie(
            labels=dept_counts.index,
            values=dept_counts.values,
            hole=0.55,
            marker=dict(
                line=dict(color="#020408",width=2)
            ),
            textinfo="label+percent",
        ))
        fig_dept.update_layout(
            **PT, height=280,
            showlegend=False,
            margin=dict(t=20,b=20,l=10,r=10)
        )
        st.plotly_chart(
            fig_dept, use_container_width=True
        )

    # Scatter: deadline vs profit
    st.markdown(
        '<div class="section-title">'
        '🎯 Deadline vs Profit Analysis</div>',
        unsafe_allow_html=True
    )
    fig_scatter = px.scatter(
        df_all,
        x="deadline", y="profit",
        size="duration",
        color="priority",
        color_continuous_scale="RdYlGn_r",
        hover_data=["name","department"],
        template="plotly_dark",
    )
    fig_scatter.update_layout(
        **PT, height=350,
        xaxis_title="Deadline (time units)",
        yaxis_title="Profit (₹)",
        margin=dict(t=20,b=20,l=20,r=20)
    )
    st.plotly_chart(
        fig_scatter, use_container_width=True
    )

# ═════════════════════════════════════════════════════════════════════════════
# PAGE 3 — ALGORITHM BATTLE
# ═════════════════════════════════════════════════════════════════════════════
elif page == "⚡ Algorithm Battle":
    st.markdown("""
    <div class='hero-card'>
      <h2 style='margin:0;color:#f59e0b'>
        ⚡ Algorithm Battle
      </h2>
      <p style='color:#8892b0;margin:5px 0 0'>
        Head-to-head comparison of all 7 algorithms
      </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    # Winner banner
    best_m = scheduler.metrics.get(best, {})
    st.markdown(f"""
    <div style='background:linear-gradient(
      135deg,#451a03,#78350f);
      border:2px solid #f59e0b;
      border-radius:16px;padding:20px;
      text-align:center;margin-bottom:20px'>
      <div style='font-size:2rem'>🏆</div>
      <div style='color:#f59e0b;font-weight:900;
        font-size:1.5rem'>
        {best} WINS!
      </div>
      <div style='color:#8892b0;margin-top:6px'>
        Score: {best_m.get('score',0):.1f} pts &nbsp;|&nbsp;
        Completed: {best_m.get('completed',0)}/
        {best_m.get('total_tasks',0)} &nbsp;|&nbsp;
        Profit: ₹{best_m.get('total_profit',0):.1f}
      </div>
    </div>
    """, unsafe_allow_html=True)

    # Metrics cards
    cols = st.columns(4)
    for i, (algo, m) in enumerate(
        sorted(
            scheduler.metrics.items(),
            key=lambda x: x[1]["score"],
            reverse=True
        )
    ):
        with cols[i % 4]:
            color  = ALGO_COLORS.get(algo, "#888")
            is_best = algo == best
            st.markdown(f"""
            <div class='algo-card'
              style='border-left:4px solid {color};
              {"background:linear-gradient(135deg,#1a0d00,#1a1000);" if is_best else ""}'>
              <div style='display:flex;
                justify-content:space-between'>
                <span style='color:{color};
                  font-weight:700'>{algo}</span>
                {"<span style='color:#f59e0b;font-size:0.7rem'>🏆 BEST</span>" if is_best else ""}
              </div>
              <div style='margin-top:10px;
                color:#ccd6f6;font-size:0.85rem'>
                ✅ {m['completed']}/{m['total_tasks']} done<br>
                ❌ {m['missed']} missed<br>
                💰 ₹{m['total_profit']:.1f} profit<br>
                ⏱️ {m['avg_waiting']:.1f} avg wait<br>
                📅 {m['makespan']} makespan<br>
                ⭐ {m['score']:.1f} score
              </div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("---")

    # Comparison charts
    col1, col2 = st.columns(2)

    with col1:
        st.markdown(
            '<div class="section-title">'
            '✅ Completion Rate %</div>',
            unsafe_allow_html=True
        )
        algos  = list(scheduler.metrics.keys())
        rates  = [
            scheduler.metrics[a]["completion_rate"]
            for a in algos
        ]
        colors = [ALGO_COLORS.get(a,"#888") for a in algos]
        fig_cr = go.Figure(go.Bar(
            x=algos, y=rates,
            marker=dict(color=colors),
            text=[f"{r}%" for r in rates],
            textposition="outside",
        ))
        fig_cr.add_hline(
            y=80, line_dash="dash",
            line_color="#f59e0b",
            annotation_text="Target 80%"
        )
        fig_cr.update_layout(
            **PT, height=320,
            yaxis=dict(range=[0,115]),
            margin=dict(t=20,b=60,l=20,r=20)
        )
        st.plotly_chart(
            fig_cr, use_container_width=True
        )

    with col2:
        st.markdown(
            '<div class="section-title">'
            '💰 Total Profit Captured</div>',
            unsafe_allow_html=True
        )
        profits = [
            scheduler.metrics[a]["total_profit"]
            for a in algos
        ]
        fig_pr = go.Figure(go.Bar(
            x=algos, y=profits,
            marker=dict(color=colors),
            text=[f"₹{p:.0f}" for p in profits],
            textposition="outside",
        ))
        fig_pr.update_layout(
            **PT, height=320,
            yaxis_title="Profit (₹)",
            margin=dict(t=20,b=60,l=20,r=20)
        )
        st.plotly_chart(
            fig_pr, use_container_width=True
        )

    # Radar chart
    st.markdown(
        '<div class="section-title">'
        '🕸️ Algorithm Radar Comparison</div>',
        unsafe_allow_html=True
    )

    categories = [
        "Completion Rate",
        "Profit Efficiency",
        "Speed (inv wait)",
        "Makespan Score",
        "Overall Score",
    ]

    fig_radar = go.Figure()
    max_profit = max(
        scheduler.metrics[a]["total_profit"]
        for a in algos
    )
    max_ms = max(
        scheduler.metrics[a]["makespan"]
        for a in algos
    )
    max_wait = max(
        scheduler.metrics[a]["avg_waiting"]
        for a in algos
    )

    for algo in algos:
        m = scheduler.metrics[algo]
        vals = [
            m["completion_rate"],
            m["total_profit"]/max(max_profit,1)*100,
            max(0, 100-m["avg_waiting"]/max(max_wait,1)*100),
            max(0, 100-m["makespan"]/max(max_ms,1)*100),
            m["score"],
        ]
        color = ALGO_COLORS.get(algo, "#888888")
        fig_radar.add_trace(go.Scatterpolar(
            r=vals + [vals[0]],
            theta=categories + [categories[0]],
            fill="toself",
            fillcolor="rgba(100,100,200,0.1)",
            line=dict(color=color, width=2),
            name=algo,
        ))

    fig_radar.update_layout(
        **PT, height=450,
        polar=dict(
            bgcolor="rgba(10,15,30,0.8)",
            radialaxis=dict(
                range=[0,100],
                gridcolor="#1a2744",
                color="#8892b0",
            ),
            angularaxis=dict(
                gridcolor="#1a2744",
                color="#ccd6f6",
            ),
        ),
        legend=dict(
            bgcolor="rgba(10,15,30,0.9)",
            bordercolor="#1a2744",
        ),
        margin=dict(t=20,b=20),
    )
    st.plotly_chart(fig_radar, use_container_width=True)

    # Full metrics table
    st.markdown(
        '<div class="section-title">'
        '📊 Full Metrics Table</div>',
        unsafe_allow_html=True
    )
    df_metrics = scheduler.get_metrics_df()
    st.dataframe(df_metrics, use_container_width=True)

# ═════════════════════════════════════════════════════════════════════════════
# PAGE 4 — GANTT CHART
# ═════════════════════════════════════════════════════════════════════════════
elif page == "📅 Gantt Chart":
    st.markdown("""
    <div class='hero-card'>
      <h2 style='margin:0;color:#f59e0b'>
        📅 Gantt Chart — Execution Timeline
      </h2>
      <p style='color:#8892b0;margin:5px 0 0'>
        Visualize task execution order and timeline
      </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    selected_algo = st.selectbox(
        "Select Algorithm",
        list(ALGORITHMS.keys()),
        index=list(ALGORITHMS.keys()).index(best)
        if best in ALGORITHMS else 0,
    )

    timeline = scheduler.get_timeline(selected_algo)

    if not timeline:
        st.warning("No timeline data available!")
    else:
        # Gantt chart using plotly
        st.markdown(
            '<div class="section-title">'
            '📅 Gantt Chart</div>',
            unsafe_allow_html=True
        )

        fig_gantt = go.Figure()

        for i, seg in enumerate(timeline):
            color = (
                "#ef4444" if seg["late"] else "#10b981"
            )
            fig_gantt.add_trace(go.Bar(
                x=[seg["end"] - seg["start"]],
                y=[f"T{seg['task_id']:02d}: "
                   f"{seg['task_name'][:20]}"],
                orientation="h",
                base=seg["start"],
                marker=dict(
                    color=color,
                    line=dict(
                        color="#020408", width=1
                    ),
                    opacity=0.85,
                ),
                name=seg["status"],
                showlegend=False,
                hovertemplate=(
                    f"<b>{seg['task_name']}</b><br>"
                    f"Start: {seg['start']}<br>"
                    f"End: {seg['end']}<br>"
                    f"Duration: {seg['duration']}<br>"
                    f"Deadline: {seg['deadline']}<br>"
                    f"Status: {seg['status']}"
                    "<extra></extra>"
                ),
            ))

            # Deadline marker
            fig_gantt.add_shape(
                type="line",
                x0=seg["deadline"],
                x1=seg["deadline"],
                y0=i - 0.4,
                y1=i + 0.4,
                line=dict(
                    color="#f59e0b",
                    width=2,
                    dash="dot",
                ),
            )

        # Legend
        for color, label in [
            ("#10b981","✅ On Time"),
            ("#ef4444","❌ Missed Deadline"),
            ("#f59e0b","⏰ Deadline Marker"),
        ]:
            fig_gantt.add_trace(go.Bar(
                x=[None], y=[None],
                marker_color=color,
                name=label,
                showlegend=True,
            ))

        fig_gantt.update_layout(
            **PT,
            height=max(400, len(timeline) * 32),
            xaxis_title="Time Units",
            yaxis=dict(autorange="reversed"),
            barmode="overlay",
            legend=dict(
                orientation="h", y=1.02,
                bgcolor="rgba(10,15,30,0.9)",
                bordercolor="#1a2744",
            ),
            margin=dict(t=50,b=20,l=20,r=20)
        )
        st.plotly_chart(
            fig_gantt, use_container_width=True
        )

        # Timeline stats
        completed = sum(
            1 for s in timeline
            if s["status"] == "completed"
        )
        missed = sum(
            1 for s in timeline
            if s["status"] == "missed"
        )

        c1,c2,c3,c4 = st.columns(4)
        c1.metric("✅ Completed", completed)
        c2.metric("❌ Missed",    missed)
        c3.metric("📅 Makespan",
                  max(s["end"] for s in timeline))
        c4.metric("⏱️ Avg Duration",
                  round(
                      sum(s["duration"]
                          for s in timeline) /
                      len(timeline), 1
                  ))

        # Timeline table
        st.markdown(
            '<div class="section-title">'
            '📋 Execution Order</div>',
            unsafe_allow_html=True
        )
        df_tl = pd.DataFrame(timeline)
        st.dataframe(
            df_tl[[
                "task_id","task_name","start","end",
                "duration","deadline","status",
                "priority","profit","resource"
            ]],
            use_container_width=True,
        )

# ═════════════════════════════════════════════════════════════════════════════
# PAGE 5 — ANALYTICS
# ═════════════════════════════════════════════════════════════════════════════
elif page == "📊 Analytics":
    st.markdown("""
    <div class='hero-card'>
      <h2 style='margin:0;color:#f59e0b'>📊 Analytics</h2>
      <p style='color:#8892b0;margin:5px 0 0'>
        Deep dive into scheduling performance metrics
      </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    selected = st.selectbox(
        "Select Algorithm for Analysis",
        list(ALGORITHMS.keys()),
        index=list(ALGORITHMS.keys()).index(best)
        if best in ALGORITHMS else 0,
    )

    m = scheduler.metrics.get(selected, {})

    # KPIs
    c1,c2,c3,c4,c5 = st.columns(5)
    c1.metric("✅ Completed",
              f"{m.get('completion_rate',0)}%")
    c2.metric("💰 Profit",
              f"₹{m.get('total_profit',0):.1f}")
    c3.metric("⏳ Avg Wait",
              f"{m.get('avg_waiting',0):.1f}")
    c4.metric("🔄 Turnaround",
              f"{m.get('avg_turnaround',0):.1f}")
    c5.metric("📅 Makespan",
              m.get("makespan",0))

    st.markdown("---")

    col1, col2 = st.columns(2)

    with col1:
        # Department analysis
        st.markdown(
            '<div class="section-title">'
            '🏢 Department Performance</div>',
            unsafe_allow_html=True
        )
        dept_df = analyzer.department_analysis(selected)
        if not dept_df.empty:
            fig_dept = go.Figure(go.Bar(
                x=dept_df["department"],
                y=dept_df["completion_rate"],
                marker=dict(
                    color=dept_df["completion_rate"],
                    colorscale=[
                        [0,"#ef4444"],
                        [0.5,"#f59e0b"],
                        [1,"#10b981"],
                    ],
                    showscale=False,
                ),
                text=[
                    f"{r}%" for r in
                    dept_df["completion_rate"]
                ],
                textposition="outside",
            ))
            fig_dept.update_layout(
                **PT, height=320,
                yaxis=dict(
                    title="Completion Rate %",
                    range=[0,115],
                ),
                xaxis_tickangle=-20,
                margin=dict(t=20,b=60,l=20,r=20)
            )
            st.plotly_chart(
                fig_dept, use_container_width=True
            )

    with col2:
        # Resource utilization
        st.markdown(
            '<div class="section-title">'
            '👤 Resource Utilization</div>',
            unsafe_allow_html=True
        )
        resources = analyzer.resource_utilization(
            selected
        )
        if resources:
            res_names  = list(resources.keys())
            busy_times = [
                resources[r]["busy_time"]
                for r in res_names
            ]
            fig_res = go.Figure(go.Bar(
                x=res_names, y=busy_times,
                marker_color="#8b5cf6",
                text=busy_times,
                textposition="outside",
            ))
            fig_res.update_layout(
                **PT, height=320,
                yaxis_title="Busy Time (units)",
                xaxis_tickangle=-20,
                margin=dict(t=20,b=60,l=20,r=20)
            )
            st.plotly_chart(
                fig_res, use_container_width=True
            )

    # Bottleneck analysis
    st.markdown(
        '<div class="section-title">'
        '🔴 Bottleneck Analysis</div>',
        unsafe_allow_html=True
    )
    bottlenecks = analyzer.bottleneck_analysis(selected)
    if bottlenecks:
        df_bn = pd.DataFrame(bottlenecks)
        st.dataframe(df_bn, use_container_width=True)
    else:
        st.success(
            "✅ No bottlenecks detected! "
            "All tasks completed on time."
        )

    # Insights
    st.markdown(
        '<div class="section-title">'
        '💡 Smart Insights</div>',
        unsafe_allow_html=True
    )
    insights = analyzer.generate_insights(selected)
    for insight in insights:
        st.markdown(
            f'<div class="insight-card">'
            f'{insight}</div>',
            unsafe_allow_html=True
        )

# ═════════════════════════════════════════════════════════════════════════════
# PAGE 6 — WHAT-IF SIMULATOR
# ═════════════════════════════════════════════════════════════════════════════
elif page == "🔬 What-If Simulator":
    st.markdown("""
    <div class='hero-card'>
      <h2 style='margin:0;color:#f59e0b'>
        🔬 What-If Simulator
      </h2>
      <p style='color:#8892b0;margin:5px 0 0'>
        Change parameters and see how results change!
      </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### ⚙️ Simulation Parameters")
        sim_n        = st.slider(
            "Number of Tasks", 5, 30, 15
        )
        sim_algo     = st.selectbox(
            "Algorithm to Test",
            list(ALGORITHMS.keys())
        )
        sim_deadline = st.slider(
            "Max Deadline", 10, 100, 50
        )
        sim_duration = st.slider(
            "Max Duration",  1,  20,  10
        )
        sim_priority = st.slider(
            "Max Priority",  1,  10,  10
        )
        sim_seed     = st.number_input(
            "Seed", value=42
        )

        run_sim = st.button("🔬 Run Simulation")

    with col2:
        if run_sim:
            import random
            import copy as cp
            from src.task import create_task

            random.seed(int(sim_seed))
            sim_tasks = []

            for i in range(1, sim_n + 1):
                deadline = random.randint(
                    5, sim_deadline
                )
                duration = random.randint(
                    1, min(sim_duration, deadline)
                )
                sim_tasks.append(create_task(
                    id=i,
                    name=f"SimTask-{i:02d}",
                    priority=random.randint(
                        1, sim_priority
                    ),
                    deadline=deadline,
                    duration=duration,
                    profit=round(
                        random.uniform(10, 100), 2
                    ),
                    arrival=random.randint(0, 5),
                ))

            sim_scheduler = TaskScheduler()
            sim_scheduler.load_tasks(
                sim_tasks
            ).run("all")

            sim_m = sim_scheduler.metrics.get(
                sim_algo, {}
            )

            st.markdown("### 📊 Simulation Results")
            c1, c2 = st.columns(2)
            c1.metric(
                "✅ Completed",
                f"{sim_m.get('completion_rate',0)}%"
            )
            c2.metric(
                "💰 Profit",
                f"₹{sim_m.get('total_profit',0):.1f}"
            )
            c1.metric(
                "⏳ Avg Wait",
                f"{sim_m.get('avg_waiting',0):.1f}"
            )
            c2.metric(
                "⭐ Score",
                f"{sim_m.get('score',0):.1f}"
            )

            # Compare with original
            orig_m = scheduler.metrics.get(
                sim_algo, {}
            )
            st.markdown("### 🔄 Change from Original")

            changes = {
                "Completion Rate":
                    sim_m.get("completion_rate",0) -
                    orig_m.get("completion_rate",0),
                "Total Profit":
                    sim_m.get("total_profit",0) -
                    orig_m.get("total_profit",0),
                "Avg Waiting":
                    sim_m.get("avg_waiting",0) -
                    orig_m.get("avg_waiting",0),
                "Score":
                    sim_m.get("score",0) -
                    orig_m.get("score",0),
            }

            for metric, change in changes.items():
                color = (
                    "#10b981" if change > 0
                    else "#ef4444"
                )
                arrow = "▲" if change > 0 else "▼"
                st.markdown(f"""
                <div style='background:#0a0f1e;
                  border:1px solid #1a2744;
                  border-radius:10px;padding:10px 14px;
                  margin:4px 0;display:flex;
                  justify-content:space-between'>
                  <span style='color:#ccd6f6'>
                    {metric}
                  </span>
                  <span style='color:{color};
                    font-weight:700'>
                    {arrow} {abs(change):.1f}
                  </span>
                </div>
                """, unsafe_allow_html=True)

            # All algorithms comparison
            st.markdown("### ⚡ All Algorithms")
            df_sim = sim_scheduler.get_metrics_df()
            st.dataframe(
                df_sim[[
                    "algorithm","completed",
                    "missed","total_profit",
                    "completion_rate","score"
                ]],
                use_container_width=True,
            )

        else:
            st.info(
                "👈 Set parameters and click "
                "**Run Simulation** to see results!"
            )