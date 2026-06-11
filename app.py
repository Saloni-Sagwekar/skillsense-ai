
import streamlit as st
from sentence_transformers import SentenceTransformer, util
import pdfplumber
import re
import io
import streamlit.components.v1 as components
import sys
sys.path.insert(0, '/content/drive/MyDrive/SkillSense')
from graph_helper import build_graph_html

st.set_page_config(page_title="SkillSense AI", page_icon="🧠", layout="wide")

st.markdown('''
<style>
.skill-box { display:inline-block; background:#1f6feb; color:white; padding:4px 12px; border-radius:20px; margin:3px; font-size:13px; }
.hidden-skill { display:inline-block; background:#388bfd22; color:#58a6ff; border:1px solid #388bfd; padding:4px 12px; border-radius:20px; margin:3px; font-size:13px; }
.missing-skill { display:inline-block; background:#da363322; color:#ff7b72; border:1px solid #da3633; padding:4px 12px; border-radius:20px; margin:3px; font-size:13px; }
.matched-skill { display:inline-block; background:#23863622; color:#3fb950; border:1px solid #238636; padding:4px 12px; border-radius:20px; margin:3px; font-size:13px; }
.rec-card { background:#161b22; border:1px solid #30363d; border-radius:10px; padding:15px; margin:8px 0; }
.graph-card { background:#0d1117; border:1px solid #388bfd; border-radius:10px; padding:15px; margin:10px 0; }
.high-priority { color:#ff7b72; font-weight:bold; }
.medium-priority { color:#e3b341; font-weight:bold; }
.low-priority { color:#3fb950; font-weight:bold; }
</style>
''', unsafe_allow_html=True)

SKILL_DICT = {
    "programming_languages": ["python","java","javascript","c++","c#","r","scala","kotlin","swift","go","ruby","php","typescript","matlab","bash","shell","perl","rust"],
    "data_science_ml": ["machine learning","deep learning","neural network","natural language processing","nlp","computer vision","reinforcement learning","transfer learning","supervised learning","unsupervised learning","feature engineering","model deployment","mlops","time series","forecasting","classification","regression","clustering","dimensionality reduction"],
    "ml_frameworks": ["tensorflow","pytorch","keras","scikit-learn","sklearn","xgboost","lightgbm","catboost","huggingface","transformers","bert","gpt","spacy","nltk","opencv","fastai","onnx"],
    "data_tools": ["pandas","numpy","matplotlib","seaborn","plotly","scipy","statsmodels","dask","pyspark","hadoop","hive","pig","kafka","airflow","luigi"],
    "databases": ["sql","mysql","postgresql","mongodb","sqlite","oracle","redis","cassandra","elasticsearch","dynamodb","neo4j","firebase","bigquery","snowflake"],
    "cloud_devops": ["aws","azure","gcp","google cloud","docker","kubernetes","jenkins","git","github","gitlab","ci/cd","terraform","ansible","linux","ubuntu"],
    "web_backend": ["rest api","api","flask","django","fastapi","node.js","express","spring boot","microservices","graphql","html","css","react","angular","vue"],
    "data_analytics": ["power bi","tableau","excel","data visualization","business intelligence","bi","looker","qlik","google analytics","data analysis","statistical analysis","a/b testing","hypothesis testing","reporting"],
    "soft_skills": ["communication","teamwork","problem solving","leadership","project management","agile","scrum","critical thinking","collaboration","time management"]
}

ROLE_SKILL_MAP = {
    "data scientist": ["python","machine learning","statistical analysis","pandas","numpy","scikit-learn","matplotlib","seaborn","jupyter","data analysis","feature engineering","hypothesis testing","regression","classification"],
    "machine learning engineer": ["python","tensorflow","pytorch","keras","scikit-learn","model deployment","mlops","feature engineering","deep learning","neural network","git"],
    "backend developer": ["python","rest api","flask","django","fastapi","postgresql","mysql","mongodb","docker","git","linux","microservices","sql"],
    "software engineer": ["python","java","javascript","git","sql","rest api","agile","scrum","linux","testing"],
    "data analyst": ["sql","excel","python","tableau","power bi","data analysis","data visualization","statistical analysis","pandas","numpy","business intelligence","reporting","mysql","google analytics"],
    "nlp engineer": ["python","nlp","bert","transformers","spacy","nltk","huggingface","machine learning","text classification","named entity recognition"],
    "devops engineer": ["docker","kubernetes","jenkins","aws","azure","terraform","ansible","linux","git","ci/cd","bash"],
    "data engineer": ["python","sql","hadoop","kafka","airflow","spark","postgresql","mongodb","git","etl"],
    "full stack developer": ["javascript","python","html","css","react","node.js","sql","mongodb","rest api","git"],
    "business analyst": ["sql","excel","power bi","tableau","data analysis","business intelligence","communication","project management","reporting","agile"]
}

LEARNING_RESOURCES = {
    "python":               {"platform":"Coursera",     "course":"Python for Everybody",          "url":"https://coursera.org/learn/python"},
    "sql":                  {"platform":"W3Schools",    "course":"SQL Tutorial",                  "url":"https://www.w3schools.com/sql"},
    "machine learning":     {"platform":"Coursera",     "course":"ML Specialization-Andrew Ng",   "url":"https://coursera.org/specializations/machine-learning"},
    "deep learning":        {"platform":"Coursera",     "course":"Deep Learning Specialization",  "url":"https://coursera.org/specializations/deep-learning"},
    "tensorflow":           {"platform":"Coursera",     "course":"TensorFlow Developer Cert",     "url":"https://coursera.org/professional-certificates/tensorflow"},
    "pytorch":              {"platform":"YouTube",      "course":"PyTorch Full Tutorial",         "url":"https://youtube.com/pytorch-tutorial"},
    "docker":               {"platform":"Udemy",        "course":"Docker Mastery",                "url":"https://udemy.com/course/docker-mastery"},
    "aws":                  {"platform":"AWS",          "course":"AWS Cloud Practitioner",        "url":"https://aws.amazon.com/training"},
    "tableau":              {"platform":"Tableau",      "course":"Tableau Public Training",       "url":"https://public.tableau.com/learn"},
    "power bi":             {"platform":"Microsoft",    "course":"Power BI Guided Learning",      "url":"https://learn.microsoft.com/power-bi"},
    "bi":                   {"platform":"Microsoft",    "course":"Power BI Guided Learning",      "url":"https://learn.microsoft.com/power-bi"},
    "pandas":               {"platform":"Kaggle",       "course":"Pandas Course",                 "url":"https://kaggle.com/learn/pandas"},
    "numpy":                {"platform":"W3Schools",    "course":"NumPy Tutorial",                "url":"https://www.w3schools.com/python/numpy"},
    "scikit-learn":         {"platform":"Kaggle",       "course":"Intro to ML",                   "url":"https://kaggle.com/learn/intro-to-machine-learning"},
    "git":                  {"platform":"GitHub",       "course":"Git and GitHub Crash Course",   "url":"https://docs.github.com/get-started"},
    "nlp":                  {"platform":"Coursera",     "course":"NLP Specialization",            "url":"https://coursera.org/specializations/natural-language-processing"},
    "statistical analysis": {"platform":"Khan Academy", "course":"Statistics and Probability",    "url":"https://khanacademy.org/math/statistics-probability"},
    "data visualization":   {"platform":"Kaggle",       "course":"Data Visualization",            "url":"https://kaggle.com/learn/data-visualization"},
    "excel":                {"platform":"Microsoft",    "course":"Excel Training",                "url":"https://support.microsoft.com/excel"},
    "communication":        {"platform":"Coursera",     "course":"Communication Skills",          "url":"https://coursera.org/learn/communication"},
    "reporting":            {"platform":"Microsoft",    "course":"Power BI Reporting",            "url":"https://learn.microsoft.com/power-bi/create-reports"},
    "business intelligence":{"platform":"Coursera",     "course":"Business Intelligence Concepts","url":"https://coursera.org/learn/business-intelligence"},
    "agile":                {"platform":"Coursera",     "course":"Agile Development",             "url":"https://coursera.org/learn/agile-development"},
    "rest api":             {"platform":"Udemy",        "course":"REST API Design",               "url":"https://udemy.com/course/rest-api"},
    "linux":                {"platform":"Coursera",     "course":"Linux for Developers",          "url":"https://coursera.org/learn/linux"},
    "kubernetes":           {"platform":"Udemy",        "course":"Kubernetes for Beginners",      "url":"https://udemy.com/course/kubernetes"},
    "mongodb":              {"platform":"MongoDB",      "course":"MongoDB Basics",                "url":"https://university.mongodb.com"},
    "matplotlib":           {"platform":"Kaggle",       "course":"Data Visualization",            "url":"https://kaggle.com/learn/data-visualization"},
    "r":                    {"platform":"Coursera",     "course":"R Programming",                 "url":"https://coursera.org/learn/r-programming"},
    "problem solving":      {"platform":"Coursera",     "course":"Critical Thinking",             "url":"https://coursera.org/learn/problem-solving"},
    "leadership":           {"platform":"Coursera",     "course":"Leadership Skills",             "url":"https://coursera.org/learn/leadership-skills"},
}

SKILL_KNOWLEDGE_GRAPH = {
    "python":               {"related":["pandas","numpy","scikit-learn","flask","django"],          "roles":["data scientist","ml engineer","backend developer"]},
    "machine learning":     {"related":["python","scikit-learn","tensorflow","feature engineering"],"roles":["data scientist","ml engineer","ai engineer"]},
    "sql":                  {"related":["mysql","postgresql","mongodb","data analysis"],            "roles":["data analyst","backend developer","data engineer"]},
    "deep learning":        {"related":["tensorflow","pytorch","keras","neural network"],           "roles":["ml engineer","ai engineer","nlp engineer"]},
    "data analysis":        {"related":["sql","excel","python","tableau","power bi"],              "roles":["data analyst","business analyst"]},
    "docker":               {"related":["kubernetes","linux","aws","ci/cd"],                       "roles":["devops engineer","ml engineer","backend developer"]},
    "tensorflow":           {"related":["python","keras","pytorch","deep learning"],               "roles":["ml engineer","ai engineer"]},
    "tableau":              {"related":["power bi","excel","data visualization","sql"],            "roles":["data analyst","business analyst"]},
    "git":                  {"related":["github","gitlab","ci/cd","linux"],                        "roles":["software engineer","backend developer","ml engineer"]},
    "aws":                  {"related":["docker","kubernetes","linux","terraform"],                "roles":["devops engineer","ml engineer","data engineer"]},
    "pandas":               {"related":["python","numpy","matplotlib","scikit-learn"],             "roles":["data scientist","data analyst","ml engineer"]},
    "numpy":                {"related":["python","pandas","scipy","matplotlib"],                   "roles":["data scientist","data analyst","ml engineer"]},
    "scikit-learn":         {"related":["python","pandas","machine learning","xgboost"],           "roles":["data scientist","ml engineer"]},
    "matplotlib":           {"related":["seaborn","plotly","pandas","python"],                     "roles":["data analyst","data scientist"]},
    "seaborn":              {"related":["matplotlib","plotly","pandas","python"],                  "roles":["data analyst","data scientist"]},
    "power bi":             {"related":["tableau","excel","sql","data visualization","reporting"], "roles":["data analyst","business analyst"]},
    "bi":                   {"related":["power bi","tableau","excel","sql","reporting"],           "roles":["data analyst","business analyst","consultant"]},
    "excel":                {"related":["power bi","tableau","sql","data analysis"],               "roles":["data analyst","business analyst","consultant"]},
    "communication":        {"related":["teamwork","leadership","project management","agile"],     "roles":["business analyst","consultant","project manager"]},
    "reporting":            {"related":["power bi","tableau","excel","sql","bi"],                 "roles":["data analyst","business analyst","consultant"]},
    "business intelligence":{"related":["power bi","tableau","sql","excel","reporting"],          "roles":["business analyst","data analyst","consultant"]},
    "problem solving":      {"related":["critical thinking","communication","agile"],              "roles":["software engineer","data scientist","business analyst"]},
    "leadership":           {"related":["project management","communication","agile","scrum"],     "roles":["project manager","team lead","consultant"]},
    "agile":                {"related":["scrum","project management","git","communication"],       "roles":["software engineer","project manager","business analyst"]},
    "scrum":                {"related":["agile","project management","communication","git"],       "roles":["software engineer","project manager"]},
    "project management":   {"related":["agile","scrum","communication","leadership"],             "roles":["project manager","business analyst","consultant"]},
    "mysql":                {"related":["sql","postgresql","mongodb","python"],                    "roles":["data analyst","backend developer","data engineer"]},
    "postgresql":           {"related":["sql","mysql","mongodb","python"],                        "roles":["backend developer","data engineer","data analyst"]},
    "mongodb":              {"related":["sql","postgresql","mysql","python"],                     "roles":["backend developer","data engineer","full stack developer"]},
    "statistical analysis": {"related":["python","r","pandas","numpy","hypothesis testing"],      "roles":["data scientist","data analyst","researcher"]},
    "data visualization":   {"related":["tableau","power bi","matplotlib","seaborn"],            "roles":["data analyst","data scientist","business analyst"]},
    "feature engineering":  {"related":["python","pandas","scikit-learn","machine learning"],    "roles":["data scientist","ml engineer"]},
    "r":                    {"related":["python","statistical analysis","ggplot","dplyr"],        "roles":["data scientist","data analyst","researcher"]},
    "regression":           {"related":["python","scikit-learn","statistical analysis","pandas"], "roles":["data scientist","data analyst"]},
    "classification":       {"related":["python","scikit-learn","machine learning","pandas"],     "roles":["data scientist","ml engineer"]},
    "hypothesis testing":   {"related":["statistical analysis","python","r","pandas"],            "roles":["data scientist","data analyst","researcher"]},
    "teamwork":             {"related":["communication","agile","scrum","collaboration"],          "roles":["any role"]},
    "critical thinking":    {"related":["problem solving","communication","data analysis"],        "roles":["data scientist","business analyst","consultant"]},
    "time management":      {"related":["project management","agile","communication"],             "roles":["any role"]},
    "github":               {"related":["git","gitlab","ci/cd","linux"],                          "roles":["software engineer","ml engineer","backend developer"]},
    "javascript":           {"related":["html","css","react","node.js"],                          "roles":["frontend developer","full stack developer"]},
    "html":                 {"related":["css","javascript","react"],                              "roles":["frontend developer","full stack developer"]},
    "nlp":                  {"related":["python","bert","spacy","nltk","transformers"],            "roles":["nlp engineer","data scientist","ai engineer"]},
    "pytorch":              {"related":["tensorflow","keras","python","deep learning"],            "roles":["ml engineer","ai engineer","nlp engineer"]},
    "linux":                {"related":["bash","docker","git","aws"],                             "roles":["devops engineer","backend developer","data engineer"]},
    "flask":                {"related":["python","django","rest api","postgresql"],               "roles":["backend developer","full stack developer"]},
    "django":               {"related":["python","flask","rest api","postgresql"],               "roles":["backend developer","full stack developer"]},
    "rest api":             {"related":["flask","django","fastapi","docker"],                     "roles":["backend developer","software engineer","full stack developer"]},
    "kubernetes":           {"related":["docker","aws","terraform","ci/cd"],                     "roles":["devops engineer","ml engineer"]},
}

HIGH_PRIORITY   = ["python","sql","machine learning","git","data analysis","pandas","numpy"]
MEDIUM_PRIORITY = ["tensorflow","pytorch","docker","aws","tableau","power bi","scikit-learn","deep learning","bi","reporting"]
ALL_SKILLS      = list(set([s for skills in SKILL_DICT.values() for s in skills]))

@st.cache_resource
def load_model():
    return SentenceTransformer("all-MiniLM-L6-v2")

def extract_text_from_pdf(uploaded_file):
    text = ""
    with pdfplumber.open(io.BytesIO(uploaded_file.read())) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + " "
    return text.strip()

def clean_text(text):
    text = re.sub(r"http\S+|www\S+", "", text)
    text = re.sub(r"\S+@\S+", "", text)
    text = re.sub(r"[^a-zA-Z0-9\s\.\,\-\/\+\#]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.lower().strip()

def extract_explicit_skills(text):
    text_lower = clean_text(text)
    found = []
    for skill in ALL_SKILLS:
        pattern = r"\b" + re.escape(skill) + r"\b"
        if re.search(pattern, text_lower):
            found.append(skill)
    return sorted(list(set(found)))

def infer_hidden_skills(text, explicit_skills, model, threshold=0.55):
    role_names      = list(ROLE_SKILL_MAP.keys())
    role_embeddings = model.encode(role_names, convert_to_tensor=True)
    sentences       = [s.strip() for s in text.split(".") if len(s.strip()) > 20]
    if not sentences:
        return [], []
    sent_embs   = model.encode(sentences, convert_to_tensor=True)
    role_scores = {}
    for i in range(len(sentences)):
        sims       = util.cos_sim(sent_embs[i], role_embeddings)[0]
        best_idx   = int(sims.argmax())
        best_score = float(sims.max())
        best_role  = role_names[best_idx]
        if best_score >= threshold:
            if best_role not in role_scores:
                role_scores[best_role] = []
            role_scores[best_role].append(best_score)
    if not role_scores:
        return [], []
    strong_roles = [
        role for role, scores in role_scores.items()
        if len(scores) >= 2 or (sum(scores)/len(scores)) >= 0.65
    ]
    if not strong_roles:
        best_role = max(role_scores, key=lambda r: max(role_scores[r]))
        strong_roles = [best_role]
    inferred = []
    for role in strong_roles:
        inferred.extend(ROLE_SKILL_MAP[role])
    hidden = sorted(list(set([s for s in inferred if s not in explicit_skills])))
    return hidden, strong_roles

def skill_gap(candidate_skills, jd_skills, model, threshold=0.82):
    hard_matched  = [s for s in jd_skills if s in candidate_skills]
    hard_missing  = [s for s in jd_skills if s not in candidate_skills]
    soft_matched  = []
    still_missing = []
    if hard_missing and candidate_skills:
        m_embs = model.encode(hard_missing,     convert_to_tensor=True)
        c_embs = model.encode(candidate_skills, convert_to_tensor=True)
        for j, ms in enumerate(hard_missing):
            sims  = util.cos_sim(m_embs[j], c_embs)[0]
            score = float(sims.max())
            idx   = int(sims.argmax())
            if score >= threshold:
                soft_matched.append({"required":ms,"matched":candidate_skills[idx],"score":round(score,2)})
            else:
                still_missing.append(ms)
    else:
        still_missing = hard_missing
    total   = len(jd_skills)
    matched = len(hard_matched) + len(soft_matched)
    score   = round((matched/total)*100, 1) if total > 0 else 0
    return hard_matched, soft_matched, still_missing, score

def get_recommendations(missing_skills, top_n=5):
    recs = []
    for skill in missing_skills:
        sl = skill.lower()
        if sl in HIGH_PRIORITY:     priority = ("🔴 High",   3)
        elif sl in MEDIUM_PRIORITY: priority = ("🟡 Medium", 2)
        else:                       priority = ("🟢 Low",    1)
        if sl in LEARNING_RESOURCES:
            r = LEARNING_RESOURCES[sl]
            recs.append({"skill":skill,"priority":priority[0],"score":priority[1],
                         "platform":r["platform"],"course":r["course"],"url":r["url"]})
        else:
            recs.append({"skill":skill,"priority":priority[0],"score":priority[1],
                         "platform":"Google","course":f"Learn {skill}",
                         "url":f"https://google.com/search?q=learn+{skill.replace(' ','+')}"})
    recs.sort(key=lambda x: x["score"], reverse=True)
    return recs[:top_n]

def render_skills(skills, css_class):
    return " ".join([f'<span class="{css_class}">{s}</span>' for s in skills])

# ── UI ────────────────────────────────────────────────────
st.markdown("# 🧠 SkillSense AI")
st.markdown("### *Intelligent Hidden Skill Extraction and Job Match Analyzer*")
st.markdown("---")

model = load_model()

col1, col2 = st.columns(2)
with col1:
    st.markdown("#### 📄 Upload Your Resume (PDF)")
    uploaded_file = st.file_uploader("Upload Resume", type=["pdf"], label_visibility="collapsed")
    if uploaded_file:
        st.success(f"✅ Uploaded: {uploaded_file.name}")

with col2:
    st.markdown("#### 💼 Paste Job Description")
    jd_input = st.text_area("Job Description", placeholder="Paste the job description here...", height=200, label_visibility="collapsed")

st.markdown("")
analyze_btn = st.button("🔍 Analyze My Resume", use_container_width=True, type="primary")

if analyze_btn:
    if not uploaded_file:
        st.warning("⚠️ Please upload your resume PDF!")
    elif not jd_input.strip():
        st.warning("⚠️ Please paste a job description!")
    else:
        with st.spinner("🧠 Analyzing your resume..."):
            resume_text            = extract_text_from_pdf(uploaded_file)
            cleaned_resume         = clean_text(resume_text)
            explicit               = extract_explicit_skills(resume_text)
            hidden, roles          = infer_hidden_skills(cleaned_resume, explicit, model)
            all_skills             = list(set(explicit + hidden))
            jd_skills              = extract_explicit_skills(jd_input)
            hard_m, soft_m, missing, score = skill_gap(all_skills, jd_skills, model)
            recommendations        = get_recommendations(missing)

        st.markdown("---")
        st.markdown("## 📊 Analysis Results")

        m1, m2, m3, m4 = st.columns(4)
        with m1: st.metric("🎯 Match Score",     f"{score}%")
        with m2: st.metric("✅ Explicit Skills", len(explicit))
        with m3: st.metric("💡 Hidden Skills",   len(hidden))
        with m4: st.metric("❌ Missing Skills",  len(missing))

        if roles:
            st.markdown("**🔍 Roles detected in your resume:**")
            st.markdown(render_skills(roles, "skill-box"), unsafe_allow_html=True)

        st.markdown("---")

        tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
            "✅ Explicit", "💡 Hidden", "🎯 Matched",
            "❌ Missing",  "📚 Upskilling", "🕸️ Skill Graph"
        ])

        with tab1:
            st.markdown("**Skills directly written in your resume:**")
            if explicit:
                st.markdown(render_skills(explicit, "skill-box"), unsafe_allow_html=True)
            else:
                st.info("No explicit skills found.")

        with tab2:
            st.markdown("**Skills inferred from your experience:**")
            if hidden:
                st.markdown(render_skills(hidden, "hidden-skill"), unsafe_allow_html=True)
                st.caption("These are implied by your roles — not directly written.")
            else:
                st.info("No hidden skills inferred.")

        with tab3:
            st.markdown("**Your skills that match this job:**")
            matched_names = hard_m + [s["matched"] for s in soft_m]
            if matched_names:
                st.markdown(render_skills(matched_names, "matched-skill"), unsafe_allow_html=True)
                if soft_m:
                    st.markdown("**🔄 Semantic Matches:**")
                    for s in soft_m:
                        st.markdown(f"  `{s['required']}` ≈ `{s['matched']}` *(score: {s['score']})*")
            else:
                st.info("No matched skills found.")

        with tab4:
            st.markdown("**Skills the job requires that you are missing:**")
            if missing:
                st.markdown(render_skills(missing, "missing-skill"), unsafe_allow_html=True)
                st.info(f"💡 Focus on these {len(missing)} skills to boost your score!")
            else:
                st.success("🎉 You have all required skills!")

        with tab5:
            st.markdown("### 📚 Personalized Upskilling Recommendations")
            if recommendations:
                for rec in recommendations:
                    p_color = "high-priority" if "High" in rec["priority"] else "medium-priority" if "Medium" in rec["priority"] else "low-priority"
                    st.markdown(f'''
                    <div class="rec-card">
                        <span class="{p_color}">{rec["priority"]}</span>
                        &nbsp;&nbsp;<strong>{rec["skill"].upper()}</strong><br><br>
                        📘 <strong>Course:</strong> {rec["course"]}<br>
                        🏫 <strong>Platform:</strong> {rec["platform"]}<br>
                        🔗 <a href="{rec["url"]}" target="_blank">Click to Learn →</a>
                    </div>
                    ''', unsafe_allow_html=True)
            else:
                st.success("🎉 No upskilling needed!")

        with tab6:
            st.markdown("### 🕸️ Interactive Skill Knowledge Graph")
            st.markdown("🔴 Missing Skill &nbsp; 🔵 Related Skills &nbsp; 🟢 Career Roles — Drag and zoom!")
            if missing:
                graph_html = build_graph_html(missing, SKILL_KNOWLEDGE_GRAPH)
                if graph_html:
                    components.html(graph_html, height=550)
                else:
                    st.info("Graph data not available for these skills.")
            else:
                st.success("🎉 No missing skills!")

        st.markdown("### 🎯 Overall Match Score")
        color = "#3fb950" if score>=70 else "#d29922" if score>=40 else "#f85149"
        st.markdown(f'''
        <div style="background:#161b22;border-radius:10px;padding:20px;">
            <div style="background:#21262d;border-radius:8px;height:30px;overflow:hidden;">
                <div style="background:{color};width:{score}%;height:100%;border-radius:8px;"></div>
            </div>
            <p style="text-align:center;color:{color};font-size:32px;font-weight:bold;margin-top:10px;">{score}%</p>
        </div>
        ''', unsafe_allow_html=True)

        with st.expander("📄 View Extracted Resume Text"):
            st.text(resume_text[:2000])

        st.markdown("---")
        st.markdown("<p style='text-align:center;color:#8b949e;'>SkillSense AI | MSc Data Science Project</p>", unsafe_allow_html=True)
