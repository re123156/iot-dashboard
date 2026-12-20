"""物联网环境实时监测看板（Streamlit）。

数据全部由随机游走模拟生成，无需真实硬件或外部数据文件，
适合作为物联网工程课程作业演示与 Streamlit Community Cloud 部署。
"""

import random
from datetime import datetime, timedelta

import pandas as pd
import streamlit as st

# ---------------------------------------------------------------------------
# 页面基础配置
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="物联网环境监测看板",
    page_icon="🌡️",
    layout="wide",
)

st.markdown(
    """
    <style>
        .block-container {padding-top: 1.6rem; padding-bottom: 2rem;}
        .dashboard-title {
            font-size: clamp(1.45rem, 3.2vw, 2.1rem);
            font-weight: 800; letter-spacing: .5px; line-height: 1.3;
            word-break: break-word;
            background: linear-gradient(90deg, #1f6feb, #15aabf);
            -webkit-background-clip: text; -webkit-text-fill-color: transparent;
            margin-bottom: .2rem;
        }
        .dashboard-subtitle {color: #6b7785; font-size: .95rem; margin-bottom: 1.2rem;}
        [data-testid="stMetric"] {
            background: #ffffff; border: 1px solid #e7ecf2;
            border-radius: 14px; padding: 16px 20px;
            box-shadow: 0 4px 14px rgba(31, 45, 61, .06);
        }
        [data-testid="stMetricLabel"] p {font-size: .85rem; color: #6b7785;}
        .stAlert {border-radius: 12px;}
        section[data-testid="stSidebar"] {background: #f5f8fc;}
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# 常量与数据模拟逻辑
# ---------------------------------------------------------------------------
LOCATIONS = [
    "一号教学楼", "二号教学楼", "实验楼A座", "实验楼B座",
    "图书馆", "体育馆", "学生宿舍1栋", "学生宿舍2栋",
]
HISTORY_LEN = 40  # 每个节点在内存中保留的最近采样点数


def clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def make_device(index: int, now: datetime) -> dict:
    """初始化一个节点，并回填一段历史数据，让首屏就有趋势曲线。"""
    temp = random.uniform(23.0, 27.0)
    hum = random.uniform(45.0, 60.0)
    history = []
    for step in range(HISTORY_LEN, 0, -1):
        temp = clamp(temp + random.uniform(-0.5, 0.5), 18.0, 34.0)
        hum = clamp(hum + random.uniform(-1.5, 1.5), 30.0, 80.0)
        history.append({
            "time": now - timedelta(seconds=5 * step),
            "temp": round(temp, 1),
            "hum": round(hum, 1),
        })
    return {
        "name": f"节点-{index + 1:02d}",
        "location": LOCATIONS[index % len(LOCATIONS)],
        "temp": temp,
        "hum": hum,
        "history": history,
    }


def sync_devices(count: int) -> None:
    """让会话中的节点数量与侧边栏滑块保持一致（新增 / 移除）。"""
    devices = st.session_state.devices
    while len(devices) < count:
        idx = len(devices)
        devices[f"节点-{idx + 1:02d}"] = make_device(idx, datetime.now())
    if len(devices) > count:
        for name in list(devices.keys())[count:]:
            del devices[name]


def advance_devices() -> None:
    """所有节点向前采样一次；小概率出现异常升温脉冲，便于演示告警。"""
    now = datetime.now()
    for device in st.session_state.devices.values():
        shock = random.uniform(2.0, 3.5) if random.random() < 0.03 else 0.0
        device["temp"] = clamp(
            device["temp"] + random.uniform(-0.5, 0.5) + shock, 18.0, 38.0
        )
        device["hum"] = clamp(
            device["hum"] + random.uniform(-1.5, 1.5), 25.0, 85.0
        )
        device["history"].append({
            "time": now,
            "temp": round(device["temp"], 1),
            "hum": round(device["hum"], 1),
        })
        if len(device["history"]) > HISTORY_LEN:
            device["history"].pop(0)


def device_status(device: dict, temp_limit: float,
                  hum_low: float, hum_high: float) -> str:
    if device["temp"] >= temp_limit:
        return "高温告警"
    if device["hum"] < hum_low:
        return "湿度过低"
    if device["hum"] > hum_high:
        return "湿度过高"
    return "正常"


# ---------------------------------------------------------------------------
# 侧边栏控制区
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### ⚙️ 监测设置")
    node_count = st.slider("监测节点数量", min_value=1, max_value=8, value=4)
    interval = st.slider("自动刷新间隔（秒）", min_value=2, max_value=10, value=3)
    temp_limit = st.slider("高温告警阈值（℃）", min_value=24, max_value=38, value=30)
    hum_low, hum_high = st.slider(
        "湿度正常范围（%）", min_value=20, max_value=90, value=(40, 70)
    )
    auto_refresh = st.toggle("开启自动刷新", value=True)
    st.caption("ℹ️ 数据为程序模拟生成，无需连接真实传感器。")

# ---------------------------------------------------------------------------
# 标题
# ---------------------------------------------------------------------------
st.markdown(
    """
    <div class="dashboard-title">🌡️ 物联网环境实时监测看板</div>
    <div class="dashboard-subtitle">
        模拟传感器网络 · 温度 / 湿度实时采集 · 阈值异常告警
    </div>
    """,
    unsafe_allow_html=True,
)

if "devices" not in st.session_state:
    st.session_state.devices = {}
sync_devices(node_count)


# ---------------------------------------------------------------------------
# 实时刷新区域（fragment 局部定时刷新，不重置侧边栏操作）
# ---------------------------------------------------------------------------
@st.fragment(
    run_every=timedelta(seconds=interval) if auto_refresh else None
)
def dashboard(temp_max: float, h_low: float, h_high: float, rotating: bool) -> None:
    if rotating:
        advance_devices()

    devices = st.session_state.devices
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # 汇总指标
    avg_temp = sum(d["temp"] for d in devices.values()) / len(devices)
    avg_hum = sum(d["hum"] for d in devices.values()) / len(devices)
    alert_items = []
    for name, d in devices.items():
        status = device_status(d, temp_max, h_low, h_high)
        if status != "正常":
            alert_items.append((name, d, status))

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("平均温度", f"{avg_temp:.1f} ℃")
    col2.metric("平均湿度", f"{avg_hum:.1f} %")
    col3.metric("在线节点", f"{len(devices)} / {len(devices)}")
    if alert_items:
        col4.metric(
            "告警节点", f"{len(alert_items)} 台",
            delta="需要处理", delta_color="inverse",
        )
    else:
        col4.metric("告警节点", "0 台", delta="全部正常", delta_color="off")

    # 告警信息
    if alert_items:
        for name, d, status in alert_items:
            if status == "高温告警":
                st.error(
                    f"🔥 **{name}**（{d['location']}）当前温度 "
                    f"**{d['temp']:.1f}℃**，已超过阈值 {temp_max:.0f}℃。"
                )
            elif status == "湿度过低":
                st.warning(
                    f"🏜️ **{name}**（{d['location']}）当前湿度 "
                    f"**{d['hum']:.1f}%**，低于正常下限 {h_low:.0f}%。"
                )
            else:
                st.warning(
                    f"💧 **{name}**（{d['location']}）当前湿度 "
                    f"**{d['hum']:.1f}%**，高于正常上限 {h_high:.0f}%。"
                )
    else:
        st.success("✅ 当前所有节点温湿度均在正常范围内。")

    # 组装趋势数据（长表，便于按节点分色）
    rows = []
    for name, d in devices.items():
        for point in d["history"]:
            rows.append({
                "采样时间": point["time"],
                "监测节点": name,
                "温度(℃)": point["temp"],
                "湿度(%)": point["hum"],
            })
    trend_df = pd.DataFrame(rows)

    chart_left, chart_right = st.columns(2)
    with chart_left:
        st.markdown("##### 温度变化趋势")
        st.line_chart(
            trend_df, x="采样时间", y="温度(℃)",
            color="监测节点", height=300,
        )
    with chart_right:
        st.markdown("##### 湿度变化趋势")
        st.line_chart(
            trend_df, x="采样时间", y="湿度(%)",
            color="监测节点", height=300,
        )

    # 最新状态表
    st.markdown("##### 各节点最新状态")
    table_rows = []
    for name, d in devices.items():
        table_rows.append({
            "节点编号": name,
            "安装位置": d["location"],
            "温度(℃)": round(d["temp"], 1),
            "湿度(%)": round(d["hum"], 1),
            "运行状态": device_status(d, temp_max, h_low, h_high),
            "最近上报时间": d["history"][-1]["time"].strftime("%H:%M:%S"),
        })
    st.dataframe(
        pd.DataFrame(table_rows),
        width="stretch",
        hide_index=True,
    )

    st.caption(f"最后更新时间：{now_str}　|　数据每 {interval} 秒自动刷新")


dashboard(temp_limit, hum_low, hum_high, auto_refresh)

with st.expander("ℹ️ 关于本应用"):
    st.write(
        "本应用为物联网工程课程演示项目，使用 Python + Streamlit 构建。"
        "传感器数据通过随机游走算法在内存中模拟产生，支持节点数量调整、"
        "刷新频率设置、温湿度阈值告警、实时趋势曲线与设备状态表，"
        "无需连接真实硬件或数据库。"
    )
