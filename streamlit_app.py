import streamlit as st
import pandas as pd
from datetime import datetime, timedelta, timezone
import plotly.express as px
from supabase import create_client

st.set_page_config(page_title="家庭健康记录管理", layout="wide")

# ==========================================
# 1. 连接 Supabase 数据库
# ==========================================
@st.cache_resource
def get_supabase():
    url = st.secrets["SUPABASE_URL"]
    key = st.secrets["SUPABASE_KEY"]
    return create_client(url, key)

supabase = get_supabase()

# ==========================================
# 2. 样式代码
# ==========================================
st.markdown(
    """
    <style>
    .stApp {
        background-image: url("https://images.unsplash.com/photo-1490645935967-10de6ba17061?w=1600&q=60");
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
    }
    .input-card {
        background-image: url("https://images.unsplash.com/photo-1512621776951-a57141f2eefd?w=1200&q=60");
        background-size: cover;
        background-position: center;
        padding: 20px;
        border-radius: 16px;
        position: relative;
        overflow: hidden;
        margin-bottom: 20px;
    }
    .input-card > div {
        background-color: rgba(255,255,255,0.78);
        padding:16px;
        border-radius:12px;
    }
    .eval-card {
        background-image: url("https://images.unsplash.com/photo-1571019613454-1cbaccc76b69?w=1200&q=60");
        background-size: cover;
        background-position: center;
        padding: 20px;
        border-radius: 16px;
        position: relative;
        overflow: hidden;
        margin-bottom: 20px;
    }
    .eval-card > div {
        background-color: rgba(255,255,255,0.78);
        padding:16px;
        border-radius:12px;
    }
    .history-card {
        background-image: url("https://images.unsplash.com/photo-1517836357463-d25dfeac3438?w=1200&q=60");
        background-size: cover;
        background-position: center;
        padding: 20px;
        border-radius: 16px;
        position: relative;
        overflow: hidden;
        margin-bottom: 20px;
    }
    .history-card > div {
        background-color: rgba(255,255,255,0.78);
        padding:16px;
        border-radius:12px;
    }
    .box-blue {
        background-color: #e6f2ff;
        border-left: 6px solid #3399ff;
        padding: 12px 16px;
        border-radius: 8px;
        margin:8px 0;
    }
    .box-green {
        background-color: #e8f8e8;
        border-left: 6px solid #42c970;
        padding: 12px 16px;
        border-radius: 8px;
        margin:8px 0;
        line-height: 1.8;
    }
    .label-whitebold {
        color:#ffffff;
        font-weight:bold;
        text-shadow: 2px 2px 6px rgba(0,0,0,0.85);
        display:block;
        margin-bottom: -10px;
        padding-bottom: 0;
    }
    .range-tip {
        color:#ffe066;
        font-size: 0.82rem;
        font-weight: bold;
        text-shadow: 1px 1px 4px rgba(0,0,0,0.9);
        display:block;
        margin-top: 2px;
        margin-bottom: 4px;
    }
    div[data-testid="stPlotlyChart"] {
        background-color: #ffffff !important;
        border-radius: 12px !important;
        padding: 15px !important;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1) !important;
        margin-bottom: 10px;
    }
    .trend-chart-container { padding-bottom: 20px; }
    .member-title-wrap {
        text-align: center;
        margin-bottom: 20px;
        border-bottom: 2px solid #eee;
        padding-bottom: 15px;
    }
    .member-title {
        display: inline-block;
        font-size: 20px;
        font-weight: bold;
        padding: 8px 24px;
        border-radius: 30px;
        color: #333; 
        box-shadow: 0 2px 4px rgba(0,0,0,0.15);
    }
    .trend-subtitle {
        color: #FF8C00; 
        font-weight: bold;
        margin-top: 10px;
        margin-bottom: 15px;
        text-shadow: 1px 1px 2px rgba(255,255,255,0.8); 
        background-color: transparent;
    }
    .stDataFrame div[data-testid="stTable"] table { text-align: center !important; }
    .stDataFrame div[data-testid="stTable"] th {
        text-align: center !important;
        background-color: #e0e0e0 !important;
        color: #333 !important;
        font-weight: bold;
    }
    .stDataFrame div[data-testid="stTable"] td { text-align: center !important; }
    div[role="radiogroup"] {
        justify-content: center;
        gap: 15px;
        margin-bottom: 10px;
    }
    div[role="radiogroup"] label {
        background-color: #f0f2f6;
        padding: 8px 20px;
        border-radius: 20px;
        cursor: pointer;
        transition: all 0.2s;
    }
    div[role="radiogroup"] label:hover { background-color: #d6e4ff; }
    div[role="radiogroup"] label > div:first-child { display: none; }
    div[role="radiogroup"] label p { font-weight: bold; color: #444; margin: 0; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ==========================================
# 3. 从云端拉取数据
# ==========================================
if "records" not in st.session_state:
    try:
        response = supabase.table("health_records").select("*").order("record_time", desc=False).execute()
        if response.data:
            df = pd.DataFrame(response.data)
            
            if "record_time" in df.columns:
                df["record_time"] = pd.to_datetime(df["record_time"])
                if df["record_time"].dt.tz is not None:
                    df["record_time"] = df["record_time"].dt.tz_convert('Asia/Shanghai').dt.tz_localize(None)
                df["record_time"] = df["record_time"].dt.strftime('%Y-%m-%d %H:%M:%S')

            df = df.rename(columns={
                "record_time": "time",
                "sbp": "systolic",
                "dbp": "diastolic",
                "calories": "calorie"
            })
            
            if "gender" not in df.columns:
                df["gender"] = "未录入"
            else:
                df["gender"] = df["gender"].fillna("未录入")

            st.session_state.records = df
        else:
            st.session_state.records = pd.DataFrame(columns=["id", "full_name", "gender", "age", "height_cm", "weight_kg", "bmi", "systolic", "diastolic", "heart_rate", "body_fat", "calorie", "time"])
    except Exception as e:
        st.error(f"读取云端数据失败：{e}")
        st.session_state.records = pd.DataFrame(columns=["id", "full_name", "gender", "age", "height_cm", "weight_kg", "bmi", "systolic", "diastolic", "heart_rate", "body_fat", "calorie", "time"])

title_list = ["爸爸", "妈妈", "姐姐", "妹妹", "哥哥", "弟弟"]

st.markdown(
    '<h1 style="color:#b3e0ff; font-weight:bold; text-shadow: 2px 2px 8px rgba(0,0,0,0.85); text-align: center; margin-bottom: 30px;">家庭健康记录管理</h1>',
    unsafe_allow_html=True
)

# ==========================================
# 4. 输入表单
# ==========================================
st.markdown('<div class="input-card"><div>', unsafe_allow_html=True)
st.markdown(
    '<h2 style="color:#ffffff; font-weight:bold; text-shadow: 2px 2px 8px rgba(0,0,0,0.85);">录入健康数据</h2>',
    unsafe_allow_html=True
)

row1_col1, row1_col2, row1_col3, row1_col4 = st.columns(4)
with row1_col1:
    st.markdown('<span class="label-whitebold">姓名（自己输入）</span>', unsafe_allow_html=True)
    name = st.text_input("", value="", key="name_input")
with row1_col2:
    st.markdown('<span class="label-whitebold">家庭成员称号</span>', unsafe_allow_html=True)
    title = st.selectbox("", title_list, key="title_select")
with row1_col3:
    st.markdown('<span class="label-whitebold">年龄</span>', unsafe_allow_html=True)
    age = st.number_input("", min_value=1, max_value=120, value=22, key="age_input")
with row1_col4:
    st.markdown('<span class="label-whitebold">性别</span>', unsafe_allow_html=True)
    gender = st.selectbox("", ["男", "女"], key="gender_select")

row2_col1, row2_col2, _, _ = st.columns(4)
with row2_col1:
    st.markdown('<span class="label-whitebold">身高 (cm)</span>', unsafe_allow_html=True)
    height_cm = st.number_input("", min_value=50.0, max_value=250.0, value=170.0, key="height_input")
with row2_col2:
    st.markdown('<span class="label-whitebold">体重 (kg)</span>', unsafe_allow_html=True)
    weight_kg = st.number_input("", min_value=10.0, max_value=300.0, value=65.0, key="weight_input")

row3_col1, row3_col2, row3_col3, _ = st.columns(4)
with row3_col1:
    st.markdown('<span class="label-whitebold">收缩压（高压）</span>', unsafe_allow_html=True)
    st.markdown('<span class="range-tip">正常范围：90–120 mmHg</span>', unsafe_allow_html=True)
    systolic = st.number_input("", min_value=60, max_value=250, value=120, key="sys_input")
with row3_col2:
    st.markdown('<span class="label-whitebold">舒张压（低压）</span>', unsafe_allow_html=True)
    st.markdown('<span class="range-tip">正常范围：60–80 mmHg</span>', unsafe_allow_html=True)
    diastolic = st.number_input("", min_value=30, max_value=150, value=80, key="dia_input")
with row3_col3:
    st.markdown('<span class="label-whitebold">心率</span>', unsafe_allow_html=True)
    st.markdown('<span class="range-tip">正常范围：60–100 次/分</span>', unsafe_allow_html=True)
    heart_rate = st.number_input("", min_value=30, max_value=200, value=70, key="hr_input")

row4_col1, row4_col2, _, _ = st.columns(4)
with row4_col1:
    st.markdown('<span class="label-whitebold">体脂率 %</span>', unsafe_allow_html=True)
    st.markdown('<span class="range-tip">参考：男 10–20%，女 18–28%</span>', unsafe_allow_html=True)
    body_fat = st.number_input("", min_value=5.0, max_value=60.0, value=22.0, key="fat_input")
with row4_col2:
    st.markdown('<span class="label-whitebold">今日卡路里摄入</span>', unsafe_allow_html=True)
    st.markdown('<span class="range-tip">参考：女 1500–2000，男 1800–2400 kcal</span>', unsafe_allow_html=True)
    calorie = st.number_input("", min_value=0, max_value=8000, value=1100, key="cal_input")

bmi = weight_kg / (height_cm / 100) ** 2
st.info(f"计算得到 BMI：{bmi:.2f}")

if st.button("保存这条记录"):
    full_name = f"{title}｜{name}"
    data_to_insert = {
        "full_name": full_name,
        "gender": gender,
        "age": int(age),
        "height_cm": float(height_cm),
        "weight_kg": float(weight_kg),
        "bmi": round(bmi, 2),
        "sbp": int(systolic),
        "dbp": int(diastolic),
        "heart_rate": int(heart_rate),
        "body_fat": float(body_fat),
        "calories": int(calorie)
    }
    
    try:
        supabase.table("health_records").insert(data_to_insert).execute()
        
        china_tz = timezone(timedelta(hours=8))
        current_time = datetime.now(china_tz).strftime("%Y-%m-%d %H:%M:%S")
        
        new_row = pd.DataFrame([{
            "full_name": full_name, "name": name, "title": title, "gender": gender, "time": current_time,
            "age": age, "height_cm": height_cm, "weight_kg": weight_kg, "bmi": round(bmi, 2),
            "systolic": systolic, "diastolic": diastolic, "heart_rate": heart_rate,
            "body_fat": body_fat, "calorie": calorie
        }])
        st.session_state.records = pd.concat([st.session_state.records, new_row], ignore_index=True)
        st.success("✅ 记录已成功保存到云端数据库！")
        st.rerun()
    except Exception as e:
        st.error(f"保存到数据库失败：{e}")
        
st.markdown('</div></div>', unsafe_allow_html=True)


# ==========================================
# 5. AI 健康方案
# ==========================================
def get_advice(bmi, systolic, diastolic, calorie, body_fat, gender):
    if bmi < 18.5:
        bmi_note = "偏瘦"
        bmi_tip = "💡 **体重管理**：体重偏轻。建议增加优质蛋白（鸡蛋、鱼虾、瘦肉）与健康碳水（燕麦、红薯）。配合抗阻力训练（如深蹲、哑铃）增加肌肉量。适当增加坚果和牛油果摄入，提升能量密度。"
    elif bmi < 24:
        bmi_note = "正常"
        bmi_tip = "💡 **体重管理**：体重控制良好。继续保持规律饮食，维持当前肌肉量和基础代谢。预防隐性肥胖，避免久坐。"
    elif bmi < 28:
        bmi_note = "超重"
        bmi_tip = "💡 **体重管理**：处于超重状态。建议每日制造 300-500 大卡热量缺口。改变进食顺序：先吃蔬菜，再吃肉，最后吃主食。减少精制碳水，主食中至少一半替换为粗粮（糙米、荞麦）。"
    else:
        bmi_note = "肥胖"
        bmi_tip = "💡 **体重管理**：处于肥胖状态。建议在专业指导下科学减重。拒绝含糖饮料和油炸食品。注意保护膝关节，初期运动可选游泳、快走。定期复查血脂和血糖。"

    if systolic < 120 and diastolic < 80:
        bp_note = "血压理想"
        bp_tip = "🩺 **血压保健**：血压控制极佳。继续保持低钠饮食（每日盐<5g）。多摄入高钾食物（香蕉、土豆、菠菜）和低脂奶制品。保持良好作息，避免长期熬夜。"
    elif systolic < 130 and diastolic < 85:
        bp_note = "血压正常偏高"
        bp_tip = "🩺 **血压保健**：血压处于临界值。建议每周测 2-3 次血压，尽量在早晨起床后 1 小时内、排尿后测量。限制酒精和咖啡因，每日食盐<4g。多吃富含 Omega-3 的深海鱼。"
    else:
        bp_note = "血压偏高，建议监测"
        bp_tip = "🩺 **血压保健**：血压偏高，建议及时就医。严格控盐，可使用限盐勺（每人每天 6g 标准）。戒烟限酒，避免情绪激动。血压若超过 160/100，请暂停中高强度运动。"

    if calorie > 2200:
        diet_tip = "热量超标。减少奶茶、甜点、油炸等空热量食物。增加高纤维蔬菜（西蓝花、魔芋、菌菇）以增加饱腹感。吃饭时细嚼慢咽，每口咀嚼 20 次以上，延长进食时间。"
    elif calorie < 1000:
        diet_tip = "热量过低。不要过度节食，以免肌肉流失和基础代谢下降。可增加少食多餐，适当补充坚果、牛油果等健康脂肪，以及鸡蛋、牛奶等优质蛋白。每日碳水化合物占比保持在 50% 左右。"
    else:
        diet_tip = "热量摄入合适。推荐地中海饮食：多吃深海鱼、橄榄油、全谷物和新鲜蔬果，少吃红肉。每日喝水 1.5-2 升（温开水最佳），适量摄入抗氧化食物（蓝莓、番茄），保护心血管。"

    fat_tip = ""
    if gender == "女":
        if body_fat > 30:
            fat_tip = "女性体脂偏高。每周 3-4 次有氧运动（慢跑、游泳、跳绳），每次 40 分钟以上。结合核心力量训练（平板支撑、卷腹）。避免久坐，每坐 1 小时起身活动 5 分钟。"
        elif body_fat < 18:
            fat_tip = "女性体脂偏低。可能影响内分泌（如生理期不规律）。建议增加健康脂肪和优质蛋白摄入，适当减少有氧，增加力量训练。"
        else:
            fat_tip = "女性体脂率健康，继续保持良好的饮食与运动习惯。"
    else:
        if body_fat > 25:
            fat_tip = "男性体脂偏高。增加有氧+力量训练（深蹲、硬拉、卧推），提高肌肉量以提升基础代谢。饮食上减少晚餐碳水化合物比例，多吃高蛋白低脂肉类（鸡胸肉、鱼肉）。"
        elif body_fat < 10:
            fat_tip = "男性体脂偏低。注意营养补充，适当增加碳水和蛋白质摄入。保证充足睡眠（7-8小时），有助于肌肉恢复和激素分泌。"
        else:
            fat_tip = "男性体脂率健康，保持当前的运动频率与饮食模式。"

    max_hr = 220 - 22 
    if bmi >= 24 or body_fat > (30 if gender=="女" else 25):
        sport_tip = f"【减脂塑形】每周 150-300 分钟中等强度有氧（快走、动感单车），心率控制在 {int(max_hr*0.6)}-{int(max_hr*0.7)} 次/分。配合每周 2-3 次全身抗阻力训练（深蹲、俯卧撑、弹力带）。运动前后各 5 分钟拉伸，保护关节。"
    elif systolic >= 130 or diastolic >= 85:
        sport_tip = "【稳压运动】推荐低至中等强度的有氧运动（散步、太极、瑜伽）。避免憋气发力（如大重量深蹲）。运动前监测血压，若 >160/100 请暂停。每天 5 分钟深呼吸练习，降低交感神经兴奋。"
    else:
        sport_tip = "【保持活力】每周 ≥150 分钟中等强度有氧（快走、骑行、跳绳），搭配轻力量训练。尝试 HIIT（高强度间歇训练）提高心肺，每次 15-20 分钟。安排 1-2 天“主动恢复期”（散步、冥想），保证 7-8 小时睡眠。"

    result_text = f"【AI评估结果】BMI：{bmi:.2f} → {bmi_note}｜血压：{systolic}/{diastolic} → {bp_note}"
    food_text = f"🍽 **饮食建议**：{diet_tip}<br>{bmi_tip} {fat_tip}"
    move_text = f"🏃 **运动建议**：{sport_tip}<br>{bp_tip}"
    return result_text, food_text, move_text

st.markdown('<div class="eval-card"><div>', unsafe_allow_html=True)
st.markdown(
    '<h2 style="color:#cff5c2; font-weight:bold; text-shadow: 2px 2px 8px rgba(0,0,0,0.85);">智能健康评估 & 生活方案</h2>',
    unsafe_allow_html=True
)
res, food, move = get_advice(bmi, systolic, diastolic, calorie, body_fat, gender)

st.markdown(f'<div class="box-blue">{res}</div>', unsafe_allow_html=True)
st.markdown(f'<div class="box-green">{food}<br><br>{move}</div>', unsafe_allow_html=True)
st.warning("提示：本评估仅为作业演示参考，不能替代医生诊断。")
st.markdown('</div></div>', unsafe_allow_html=True)


# ==========================================
# 6. 历史记录与删除 & 趋势图
# ==========================================
st.markdown('<div class="history-card"><div>', unsafe_allow_html=True)
st.markdown(
    '<h2 style="color:#ffffff; font-weight:bold; text-shadow: 2px 2px 8px rgba(0,0,0,0.85);">历史健康记录 & 趋势图</h2>',
    unsafe_allow_html=True
)

df = st.session_state.records.copy()
if not df.empty:
    df["time"] = pd.to_datetime(df["time"])
    
    df_display = df.copy()
    
    cols_to_drop = []
    if "title" in df_display.columns: cols_to_drop.append("title")
    if "name" in df_display.columns: cols_to_drop.append("name")
    
    if cols_to_drop:
        df_display = df_display.drop(columns=cols_to_drop)
    
    column_mapping = {
        "time": "时间 (time)",
        "full_name": "姓名｜称号 (full_name)",
        "age": "年龄 (age)",
        "height_cm": "身高 (height_cm)",
        "weight_kg": "体重 (weight_kg)",
        "bmi": "BMI",
        "systolic": "收缩压 (systolic)",
        "diastolic": "舒张压 (diastolic)",
        "heart_rate": "心率 (heart_rate)",
        "body_fat": "体脂率% (body_fat)",
        "calorie": "卡路里 (calorie)",
        "gender": "性别 (gender)"
    }
    
    ordered_cols = [col for col in column_mapping.keys() if col in df_display.columns]
    df_display = df_display[ordered_cols]
    df_display = df_display.rename(columns=column_mapping)
    
    st.write("💡 **提示**：勾选左侧的复选框，然后点击下方的“确认删除”即可删除对应的记录。")
    
    df_display.insert(0, "🗑️ 选择", False)
    
    edited_df = st.data_editor(
        df_display,
        use_container_width=True,
        hide_index=True,
        column_config={
            "🗑️ 选择": st.column_config.CheckboxColumn(
                "🗑️ 选择",
                help="勾选此项以删除该记录",
                default=False,
            )
        },
        disabled=[col for col in df_display.columns if col != "🗑️ 选择"],
        key="data_editor"
    )
    
    selected_indices = edited_df[edited_df["🗑️ 选择"] == True].index.tolist()
    
    ids_to_delete = []
    if selected_indices:
        for idx in selected_indices:
            ids_to_delete.append(df.iloc[idx]["id"])
    
    if ids_to_delete:
        st.warning(f"⚠️ 您已勾选 **{len(ids_to_delete)}** 条记录，确定要永久删除吗？")
        
        col_btn1, col_btn2, _ = st.columns([1, 1, 4])
        with col_btn1:
            if st.button("✅ 确认删除", type="primary", key="confirm_btn"):
                try:
                    for real_id in ids_to_delete:
                        supabase.table("health_records").delete().eq("id", real_id).execute()
                    
                    # 强制清除旧缓存，让页面重新从数据库拉取
                    st.session_state.pop("records", None)
                    st.success(f"✅ 成功删除了 {len(ids_to_delete)} 条记录！")
                    st.rerun()
                except Exception as e:
                    st.error(f"删除失败：{e}")
        with col_btn2:
            if st.button("❌ 取消", key="cancel_btn"):
                st.rerun()

    st.markdown("---")
    
    st.markdown('<h3 class="trend-subtitle">📈 健康趋势分析（按成员显示）</h3>', unsafe_allow_html=True)

    family_members = df["full_name"].unique()
    bright_colors = ["#FFB3BA", "#BAE1FF", "#BAFFC9", "#FFFFBA", "#FFD8B3", "#E0BBE4"]

    for i, member in enumerate(family_members):
        member_df = df[df["full_name"] == member]
        latest_age = member_df.iloc[-1]["age"]
        color = bright_colors[i % len(bright_colors)]
        
        st.markdown('<div class="trend-chart-container">', unsafe_allow_html=True)
        
        st.markdown(
            f'<div class="member-title-wrap">'
            f'<div class="member-title" style="background-color: {color};">{member} | 年龄: {latest_age}</div>'
            f'</div>', 
            unsafe_allow_html=True
        )
        
        chart_choice = st.radio(
            f"选择要查看的 {member} 的趋势指标：",
            ["收缩压（高压）", "舒张压（低压）", "心率", "BMI", "卡路里", "体脂率%"],
            key=f"radio_{member}",
            horizontal=True,
            label_visibility="collapsed"
        )

        if chart_choice == "收缩压（高压）":
            fig = px.line(member_df, x="time", y="systolic", title="收缩压（高压）趋势", markers=True)
            fig.update_traces(line_color="#e74c3c")
        elif chart_choice == "舒张压（低压）":
            fig = px.line(member_df, x="time", y="diastolic", title="舒张压（低压）趋势", markers=True)
            fig.update_traces(line_color="#3498db")
        elif chart_choice == "心率":
            fig = px.line(member_df, x="time", y="heart_rate", title="心率趋势", markers=True)
            fig.update_traces(line_color="#2ecc71")
        elif chart_choice == "BMI":
            fig = px.line(member_df, x="time", y="bmi", title="BMI 趋势", markers=True)
            fig.update_traces(line_color="#9b59b6")
        elif chart_choice == "卡路里":
            fig = px.line(member_df, x="time", y="calorie", title="每日卡路里摄入趋势", markers=True)
            fig.update_traces(line_color="#f1c40f")
        elif chart_choice == "体脂率%":
            fig = px.line(member_df, x="time", y="body_fat", title="体脂率（%）趋势", markers=True)
            fig.update_traces(line_color="#e67e22")

        fig.update_layout(title_x=0.5, margin=dict(t=40, b=20), paper_bgcolor='#ffffff', plot_bgcolor='#ffffff')
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

else:
    st.info("暂无历史记录，保存数据后自动生成趋势图")

st.markdown('</div></div>', unsafe_allow_html=True)