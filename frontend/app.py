import streamlit as st
import requests

st.set_page_config(page_title="AI简历岗位匹配分析系统", layout="wide")

st.title("AI简历岗位匹配分析系统")

st.write("上传简历，并输入岗位 JD，系统会分析简历与岗位的匹配度。")

resume_file = st.file_uploader("上传简历文件", type=["pdf", "docx", "txt"])

job_title = st.text_input("岗位名称", value="AI应用开发实习生")
company_name = st.text_input("公司名称", value="未填写")
jd_text = st.text_area("粘贴岗位 JD", height=250)

if st.button("开始分析"):
    if resume_file is None:
        st.error("请先上传简历文件")
    elif not jd_text.strip():
        st.error("请填写岗位 JD")
    else:
        files = {
            "resume_file": (
                resume_file.name,
                resume_file.getvalue(),
                resume_file.type
            )
        }

        data = {
            "jd_text": jd_text,
            "job_title": job_title,
            "company_name": company_name
        }

        with st.spinner("正在分析中，请稍等..."):
            response = requests.post(
                "http://127.0.0.1:8000/analyze",
                files=files,
                data=data
            )

        if response.status_code == 200:
            result = response.json()

            st.success("分析完成")

            st.metric("总体匹配度", f"{result.get('overall_score', 0)} 分")

            col1, col2, col3, col4 = st.columns(4)

            col1.metric("技能匹配", result.get("skill_score", 0))
            col2.metric("项目匹配", result.get("project_score", 0))
            col3.metric("教育背景", result.get("education_score", 0))
            col4.metric("经验匹配", result.get("experience_score", 0))

            st.subheader("匹配技能")
            st.write(result.get("matched_skills", []))

            st.subheader("缺失技能")
            st.write(result.get("missing_skills", []))

            st.subheader("风险点")
            st.write(result.get("risk_points", []))

            st.subheader("优化建议")
            st.write(result.get("suggestions", []))

            st.subheader("可能的面试问题")
            st.write(result.get("interview_questions", []))
        else:
            st.error("分析失败")
            st.write(response.text)

st.divider()

st.subheader("最近分析记录")

try:
    history_response = requests.get("http://127.0.0.1:8000/history")
    if history_response.status_code == 200:
        st.write(history_response.json())
except Exception:
    st.warning("暂时无法获取历史记录，请确认后端是否启动。")