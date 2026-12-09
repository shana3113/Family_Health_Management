import streamlit as st
import pandas as pd
import plotly.express as px
import requests
from datetime import datetime

st.set_page_config(page_title="家庭健康记录", layout="wide")
st.title("家庭健康记录管理")

# 用session_state存记录，演示临时存储
if "records" not in st.session_state:
    st.session_state["records"] = []

# 侧边栏录入表单
with st.sidebar:
    st.header("录入健康数据")
    age = st.number_input("年龄", min_value=1, max_value=120, value=25)
    height_cm = st.number_input("身高（cm）", min_value=50.0, max_value=250.0, value=165.0)
    weight_kg = st.number_input("体重（kg）", min_value=10.0, max_value=300.0, value=60.0)
    sbp = st.number_input("收缩压（高压）", min_value=50, max_value=250, value=120)
    dbp = st.number_input("舒张压（低压）", min_value=30, max_value=150, value=80)
    heart_rate = st.number_input("心率", min_value=40, max_value=220, value=75)
    body_fat = st.number_input("体脂率 %", min_value=5.0, max_value=60.0, value=22.0)
    calories = st.number_input("今日卡路里摄入", min_value=0, value=1800)

    bmi = round(weight_kg / ((height_cm / 100) ** 2), 2)
    st.info(f"计算得到 BMI：{bmi}")

    if st.button("保存这条记录"):
        new_row = {
            "时间": datetime.now(),
            "年龄": age,
            "身高cm": height_cm,
            "体重kg": weight_kg,
            "BMI": bmi,
            "高压": sbp,
            "低压": dbp,
            "心率": heart_rate,
            "体脂率": body_fat,
            "卡路里": calories
        }
        st.session_state["records"].append(new_row)
        st.success("记录已保存！")

# 安全读取密钥
api_key = ""
try:
    api_key = st.secrets["DEEPSEEK_API_KEY"]
except Exception:
    api_key = ""

if st.button("生成 AI 健康科普建议"):
    if not api_key:
        st.error("请先配置 DeepSeek API Key（线上部署后在 Settings-Secrets 添加）")
    else:
        prompt_text = f"""
你是家庭健康科普助手，不是医生。
用户信息：年龄 {age}，身高 {height_cm} cm，体重 {weight_kg} kg，BMI {bmi}
血压：{sbp}/{dbp}，心率 {heart_rate}，体脂率 {body_fat}%，今日卡路里 {calories}
给出简短通俗评估、风险提示、饮食和运动建议。
最后固定一行：本内容仅为健康科普参考，不能作为医疗诊断。
        """
        resp = requests.post(
            "https://api.deepseek.com/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            },
            json={
                "model": "deepseek-v3",
                "messages": [{"role": "user", "content": prompt_text}]
            }
        )
        if resp.ok:
            result = resp.json()["choices"][0]["message"]["content"]
            st.markdown("### AI 健康建议")
            st.write(result)
        else:
            st.error("调用 DeepSeek 失败，检查密钥和额度")

# 历史记录表格
st.subheader("历史健康记录")
df = pd.DataFrame(st.session_state["records"])
st.dataframe(df)

# 趋势图
if len(df) > 1:
    st.subheader("数据趋势图")
    fig = px.line(df, x="时间", y=["BMI", "高压", "低压", "心率"], title="健康指标趋势")
    st.plotly_chart(fig, use_container_width=True)
