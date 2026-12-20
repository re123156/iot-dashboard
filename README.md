# 物联网环境实时监测看板

基于 **Python + Streamlit** 构建的物联网传感器监测演示应用，数据由程序模拟生成，无需真实硬件。

## 功能

- 🌡️ 温度、湿度、在线节点、告警节点四项核心指标卡
- 📈 多节点温湿度实时趋势曲线，支持自动刷新
- ⚠️ 高温 / 湿度过低 / 湿度过高阈值告警
- 🎛️ 侧边栏可调节点数量、刷新间隔、温湿度阈值与自动刷新开关
- 📋 各节点最新状态明细表

## 本地运行

```bash
pip install -r requirements.txt
streamlit run app.py
```

浏览器会自动打开 <http://localhost:8501>。

## 部署到 Streamlit Community Cloud

1. 将本项目文件上传到一个 **公开的 GitHub 仓库**（`app.py` 需位于仓库根目录）。
2. 使用 GitHub 账号登录 <https://share.streamlit.io>。
3. 点击 **New app**，选择该仓库、分支（通常为 `main`）和主文件 `app.py`。
4. 点击 **Deploy**，等待几分钟即可获得形如
   `https://<用户名>-<仓库名>-<分支>-app.streamlit.app` 的访问域名。

## 技术栈

- Streamlit（页面与实时刷新 `st.fragment`）
- pandas（时序数据整理与图表）
- Python 标准库 `random`、`datetime`（模拟数据）
