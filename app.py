import numpy as np
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Function Generator", layout="wide")

DEFAULTS = {
    "w1": "Sine", "f1": 50, "a1": 2.0, "o1": 0.0, "on1": True,
    "w2": "Sine", "f2": 25, "a2": 1.5, "o2": 0.0, "on2": True,
    "tdiv": 5.0, "vdiv": 1.0, "trig": 0.0,
}
for k, v in DEFAULTS.items():
    st.session_state.setdefault(k, v)


def reset():
    for k, v in DEFAULTS.items():
        st.session_state[k] = v


WAVES = ["Sine", "Square", "Triangle", "Saw"]
COLORS = ["#ef5350", "#ff9b91"]


def signal(kind, freq, amp, offset, t_ms):
    x = (t_ms * freq / 1000.0) % 1.0
    if kind == "Square":
        y = np.where(x < 0.5, 1.0, -1.0)
    elif kind == "Triangle":
        y = 1 - 4 * np.abs(x - 0.5)
    elif kind == "Saw":
        y = 2 * x - 1
    else:
        y = np.sin(2 * np.pi * x)
    return offset + amp * y


st.title("Function Generator")
st.caption("Dr Saed Soliman · dual channel · browser simulation")

# ---- scope ----
tdiv, vdiv, trig = st.session_state.tdiv, st.session_state.vdiv, st.session_state.trig
t = np.linspace(0, 10 * tdiv, 4000)
fig = go.Figure()
for i in (1, 2):
    if st.session_state[f"on{i}"]:
        y = signal(st.session_state[f"w{i}"], st.session_state[f"f{i}"],
                   st.session_state[f"a{i}"], st.session_state[f"o{i}"], t)
        fig.add_trace(go.Scatter(x=t, y=y, mode="lines", name=f"CH{i}",
                                 line=dict(color=COLORS[i - 1], width=2.5)))
fig.add_hline(y=trig, line=dict(color="#a68f73", dash="dash"), annotation_text="trigger")
fig.update_layout(
    template="plotly_dark", height=460, margin=dict(l=10, r=10, t=10, b=10),
    plot_bgcolor="#11191d", paper_bgcolor="#11191d",
    xaxis=dict(title="time (ms)", range=[0, 10 * tdiv], dtick=tdiv, gridcolor="#2a3438", zeroline=False),
    yaxis=dict(title="volts", range=[-4 * vdiv, 4 * vdiv], dtick=vdiv, gridcolor="#2a3438", zerolinecolor="#4a565a"),
    legend=dict(orientation="h", y=1.05),
)
st.plotly_chart(fig, width="stretch")

# ---- channels ----
cols = st.columns(2)
for i, col in zip((1, 2), cols):
    with col:
        with st.container(border=True):
            h1, h2 = st.columns([3, 1])
            h1.subheader(f"Channel {i}")
            h2.checkbox("ON", key=f"on{i}")
            st.radio("Waveform", WAVES, key=f"w{i}", horizontal=True, label_visibility="collapsed")
            st.slider("Frequency (Hz)", 1, 3000, key=f"f{i}")
            st.slider("Amplitude (V)", 0.1, 20.0, step=0.1, key=f"a{i}")
            st.slider("DC offset (V)", -10.0, 10.0, step=0.1, key=f"o{i}")

# ---- shared ----
with st.container(border=True):
    st.subheader("Horizontal / Trigger")
    c1, c2, c3, c4 = st.columns([2, 2, 2, 1])
    c1.slider("Time / div (ms)", 0.2, 50.0, step=0.1, key="tdiv")
    c2.select_slider("Volts / div", options=[0.5, 1.0, 2.0, 5.0, 10.0], key="vdiv")
    c3.slider("Trigger level (V)", -5.0, 5.0, step=0.1, key="trig")
    c4.write("")
    c4.button("RESET", on_click=reset, width="stretch")