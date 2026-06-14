import streamlit as st
import plotly.express as px
import csv

# 1. הגדרת פריסת מסך רחבה ומקצועית לדשבורד (חייב להופיע פעם אחת בלבד בראש הקוד)
st.set_page_config(layout="wide", page_title="דשבורד ניהול סיכוני אשראי")

# 2. כותרת המערכת וקו הפרדה
st.title("ניהול ואופטימיזציית סיכוני אשראי")
st.markdown("---")

# 3. הזרקת ה-CSS ליישור ימינה (RTL) של כל רכיבי הדשבורד
st.markdown(
    """
    <style>
    /* יישור כל גוף האתר והטקסטים לימין */
    .main .block-container, div[data-testid="stMarkdownContainer"] {
        direction: RTL;
        text-align: right;
    }
    /* יישור הלשוניות (Tabs) לימין */
    div[data-testid="stTabBar"] {
        direction: RTL;
    }
    /* יישור תיבות הבחירה והסליידרים לימין */
    div[data-testid="stSelectbox"], div[data-testid="stSlider"], div[data-testid="stRadio"] {
        direction: RTL;
        text-align: right;
    }
    </style>
    """,
    unsafe_allow_html=True 
)

# 2. טעינת נתונים והמרת טיפוסים (ללא פנדס!) - רץ באופן מלא על כל הדאטה
@st.cache_data
def load_data():
    with open("loan_data_new.csv", mode="r", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        data = []
        for row in reader:
            # המרות נומריות חובה לטובת חישובים וגרפים מתמטיים
            row["Age"] = int(row["Age"])
            row["Person Income"] = int(row["Person Income"])
            row["Employee Experience"] = int(row["Employee Experience"])
            row["Loan Amount"] = int(row["Loan Amount"]) # גובה ההלוואה בדולרים
            row["Loan interest Rate"] = float(row["Loan interest Rate"])
            row["Loan percentage"] = float(row["Loan percentage"])
            row["Credit Score"] = int(row["Credit Score"])
            row["סטטוס הלוואה"] = "כשל פירעון (1)" if row["Loan Status"] == "1" else "תקין (0)"
            data.append(row)
    return data

data = load_data()

# 3. יצירת חלוקה ל-5 לשוניות (Tabs) בדשבורד הניהולי
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "1. פרופיל סיכון סוציו-אקונומי", 
    "2. תמחור מבוסס סיכון", 
    "3. סימולטור מדיניות אשראי (What-If)",
    "4. ניתוח חשיפה ו-ותק תעסוקתי",
    "5. תמהיל פורטפוליו והקצאת הון"
])


# ==========================================
# לשונית 1 - שאלה 1
# ==========================================
with tab1:
    st.header("שאלה 1: ניתוח פרופיל סיכון וכשל פירעון")
    st.subheader("פילוח אחוז הדיפולטרים לפי רמת השכלה ומטרת ההלוואה")
    
    # 1. חילוץ נקי של מטרות ההלוואה
    loan_intents = sorted(list(set(row["Loan Intent"] for row in data if row["Loan Intent"])))
    selected_intent = st.selectbox("בחר מטרת הלוואה לסינון הגרף:", ["הצג הכל"] + loan_intents, key="q1_select")

    # 2. לוגיקת סינון קשוחה ומדויקת
    if selected_intent == "הצג הכל":
        filtered_data_q1 = data
    else:
        # סינון קפדני שמנקה רווחים מיותרים בטקסט
        filtered_data_q1 = [row for row in data if row["Loan Intent"].strip() == selected_intent.strip()]

    # 3. בניית הגרף - שימי לב שהוא מקבל כעת בוודאות את filtered_data_q1 המסונן!
    fig1 = px.histogram(
        filtered_data_q1, 
        x="Education", 
        color="סטטוס הלוואה",
        barnorm="percent",  # מיישר ל-100% כדי להציג אחוזים יחסיים
        title=f"התפלגות סטטוס הלוואה לפי השכלה (סינון נוכחי: {selected_intent})",
        labels={"Education": "רמת השכלה", "count": "אחוזים"},
        color_discrete_map={"תקין (0)": "#359bde", "כשל פירעון (1)": "#E91E63"}
    )
    
    fig1.update_layout(yaxis_title="אחוזים (%)", barmode="stack", title_x=0.5)
    
    # 4. הצגה דינמית
    st.plotly_chart(fig1, use_container_width=True)
# ==========================================
# לשונית 2 - שאלה 2
# ==========================================
with tab2:
    st.header("שאלה 2: אסטרטגיית תמחור מבוסס סיכון")
    educations = sorted(list(set(row["Education"] for row in data)))
    selected_edu = st.selectbox("בחר רמת השכלה לסינון הניתוח:", ["הצג הכל"] + educations, key="q2_select")
    filtered_data_q2 = [row for row in data if row["Education"] == selected_edu] if selected_edu != "הצג הכל" else data
    fig2 = px.scatter(filtered_data_q2, x="Credit Score", y="Loan interest Rate", color="סטטוס הלוואה",
        title=f"פיזור הלוואות: ציון אשראי מול גובה הריבית הנקבעת",
        labels={"Credit Score": "ציון אשראי", "Loan interest Rate": "גובה הריבית (%)"},
        color_discrete_map={"תקין (0)": "#9B59B6", "כשל פירעון (1)": "#8DA805"}, opacity=0.6)
    fig2.update_layout(title_x=0.5)
    st.plotly_chart(fig2, use_container_width=True)

# ==========================================
# לשונית 3 - שאלה 3 
# ==========================================
with tab3: 

    st.header(" שאלה 3: סימולטור תרחישי לקביעת מדיניות חיתום What-If") 

    col_input1, col_input2 = st.columns(2) 

    with col_input1: 

        min_score = st.slider("ציון אשראי מינימלי לקבלת הלוואה:", 400, 850, 500) 

    with col_input2: 

        max_pct = st.slider("אחוז הלוואה מקסימלי מתוך ההכנסה (%):", 0.0, 1.0, 0.40, step=0.05) 


    rejected_count = saved_defaults = lost_good_loans = remaining_defaults = remaining_goods = 0 

    for row in data: 

        if row["Credit Score"] < min_score or row["Loan percentage"] > max_pct: 

            rejected_count += 1 

            if row["Loan Status"] == "1": saved_defaults += 1 

            else: lost_good_loans += 1 

        else: 

            if row["Loan Status"] == "1": remaining_defaults += 1 

            else: remaining_goods += 1 
              

    total_remaining = remaining_defaults + remaining_goods 

    new_risk_rate = (remaining_defaults / total_remaining * 100) if total_remaining > 0 else 0 

    original_risk = (sum(1 for r in data if r["Loan Status"] == "1") / len(data)) * 100 

    st.markdown("---") 

    st.markdown("#### השפעת המדיניות על תיק האשראי:") 

    kpi1, kpi2, kpi3, kpi4 = st.columns(4) 

    kpi1.metric("הלוואות שנחסמו", f"{rejected_count}", f"{(rejected_count/len(data))*100:.1f}% מהתיק") 

    kpi2.metric("כשלי פירעון שנמנעו", f"{saved_defaults}", "מניעת הפסד", delta_color="inverse") 

    kpi3.metric("לקוחות טובים שפוספסו", f"{lost_good_loans}", "אובדן הכנסה") 

    kpi4.metric("שיעור הסיכון החדש", f"{new_risk_rate:.2f}%", f"מ- {original_risk:.1f}%") 

# ==========================================

# לשונית 4 - שאלה 4 
# ==========================================
with tab4: 

    st.header("שאלה 4: ניתוח מתאם וחשיפה פיננסית") 

    max_experience = max(row["Employee Experience"] for row in data) 

    selected_experience = st.slider("סנן לפי טווח שנות ותק תעסוקתי של הלווה:", min_value=0, max_value=max_experience, value=(0, max_experience)) 

    filtered_data_q4 = [row for row in data if selected_experience[0] <= row["Employee Experience"] <= selected_experience[1]] 

     

    fig4 = px.scatter(filtered_data_q4, x="Person Income", y="Loan Amount", color="סטטוס הלוואה", 

        title=f"פיזור חשיפה פיננסית: הכנסה מול גובה ההלוואה", 

        labels={"Person Income": "הכנסה שנתית ($)", "Loan Amount": "גובה ההלוואה ($)"}, 

        color_discrete_map={"תקין (0)": "#5bdaf3", "כשל פירעון (1)": "#EF82B8"}, opacity=0.6) 

    fig4.update_layout(title_x=0.5) 

    st.plotly_chart(fig4, use_container_width=True) 
# ==========================================
# לשונית 5 - שאלה 5
# ==========================================
with tab5: 

    st.header("שאלה 5: אסטרטגיית גיוון ותמהיל תיק ההלוואות") 

    st.subheader("ניתוח הקצאת הון כולל ($) ותמהיל סיכונים לפי מטרת ההלוואה ופילוח מגדרי") 

     

    # רכיב כפתורי רדיו (Radio Buttons) אופקיים לבחירת מגדר 

    selected_gender = st.radio( 

        "סנן את תמהיל הפורטפוליו לפי מגדר הלווה:", 

        ["הצג הכל", "female", "male"], 

        horizontal=True 

    ) 

    # סינון הנתונים לפי המגדר שנבחר 

    if selected_gender != "הצג הכל": 

        filtered_data_q5 = [row for row in data if row["Gender"] == selected_gender] 

    else: 

        filtered_data_q5 = data      

    # בניית גרף עמודות הסוכם את סך הכסף המצטבר בכל ענף (הקצאת תקציב אבסולוטית) 

    fig5 = px.histogram( 

        filtered_data_q5, 

        x="Loan Intent", 

        y="Loan Amount", # מפעיל את הגרף על גובה ההלוואה הכספי 

        color="סטטוס הלוואה", 

        histfunc="sum",   # פונקציית קסם! במקום לספור שורות, היא סוכמת את סך כל הדולרים בתיק! 

        title=f"הקצאת הון כולל ($) לפי קטגוריית הלוואה (מגדר מיושם: {selected_gender})", 

        labels={ 

            "Loan Intent": "מטרת ההלוואה (Loan Intent)",  

            "Loan Amount": "סך הון מושקע בתיק ($)", 

            "סטטוס הלוואה": "סטטוס הלוואה" 

        }, 

        color_discrete_map={"תקין (0)": "#9b59b6", "כשל פירעון (1)": "#f56bbe"} # סגול לתקין, כתום לכשל 

    ) 

    fig5.update_layout(title_x=0.5, xaxis_title="קטגוריית הלוואה", yaxis_title="סך כל ההון המושקע בתיק ($)") 

    st.plotly_chart(fig5, use_container_width=True) 
