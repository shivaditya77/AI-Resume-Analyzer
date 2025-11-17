# app.py
# Streamlit UI for AI Resume Analyzer (Professional Version with Sidebar)

import streamlit as st
from agent import analyze_resume
import tempfile
import os
from dotenv import load_dotenv

load_dotenv("api.env")

# 🎯 PROFESSIONAL UI CONFIG
st.set_page_config(
    page_title="Resume Analyzer Pro",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 🎨 CLEAN CSS FOR PROFESSIONAL LOOK
st.markdown("""
<style>
    .main-title {
        font-size: 2.2rem;
        color: #1f1f1f;
        margin-bottom: 1rem;
        font-weight: 600;
    }
    .section-header {
        font-size: 1.3rem;
        color: #2c3e50;
        margin: 1.5rem 0 1rem 0;
        font-weight: 500;
    }
    .analysis-card {
        background-color: #ffffff;
        padding: 1.5rem;
        border-radius: 8px;
        border: 1px solid #e1e8ed;
        margin: 1rem 0;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    }
    .sidebar-section {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# 📊 SIDEBAR - CONTROLS & INFO
with st.sidebar:
    st.markdown("## 🔧 Analysis Settings")
    
    # Analysis Configuration
    with st.container():
        st.markdown("### Analysis Type")
        analysis_type = st.selectbox(
            "Select analysis depth",
            ["Standard Analysis", "Comprehensive Review", "Quick Scan"]
        )
        
        st.markdown("### Output Format")
        output_format = st.radio(
            "Result format",
            ["Detailed Report", "Executive Summary", "Key Insights Only"]
        )
    
    st.markdown("---")
    
    # System Info
    with st.container():
        st.markdown("## ℹ️ System Info")
        st.info("""
        **Active Features:**
        • Resume Parsing
        • ATS Compatibility  
        • Content Optimization
        • Skill Analysis
        """)
        
        # Progress indicators
        col1, col2 = st.columns(2)
        with col1:
            st.metric("System Status", "Online")
        with col2:
            st.metric("Processing", "Ready")

# 🏢 MAIN CONTENT AREA
st.markdown('<h1 class="main-title">Resume Analysis Platform</h1>', unsafe_allow_html=True)
st.markdown("""
<div style='color: #7f8c8d; margin-bottom: 2rem;'>
    Advanced resume parsing and ATS optimization powered by AI technology
</div>
""", unsafe_allow_html=True)

# 📁 UPLOAD SECTION
with st.container():
    col1, col2 = st.columns([3, 2])
    
    with col1:
        # 📤 RESUME UPLOAD
        st.markdown("### 📄 Upload Resume")
        uploaded = st.file_uploader(
            "Choose your resume file",
            type=["pdf", "docx", "txt"],
            help="Supported formats: PDF, DOCX, TXT",
            label_visibility="collapsed"
        )
        
        if uploaded:
            st.success(f"✅ File uploaded: {uploaded.name}")
        
        # 📝 JOB DESCRIPTION
        st.markdown("### 🎯 Job Description")
        jd_text = st.text_area(
            "Paste job description for targeted analysis",
            height=150,
            placeholder="Optional: Add job description to get personalized recommendations and ATS matching...",
            label_visibility="collapsed"
        )

    with col2:
        # 📋 QUICK GUIDELINES
        st.markdown("### 💡 Tips for Best Results")
        with st.container():
            st.markdown("""
            **For accurate analysis:**
            • Use recent resume version
            • Include relevant keywords
            • Clear formatting
            • Complete work history
            • Add technical skills
            
            **With Job Description:**
            • Get ATS match score
            • Skill gap analysis
            • Targeted optimization
            """)

# 🎯 ANALYSIS BUTTON - CENTERED
col1, col2, col3, col4, col5 = st.columns([1, 1, 2, 1, 1])
with col3:
    analyze_btn = st.button(
        "Start Resume Analysis",
        use_container_width=True,
        type="primary"
    )

# 🔍 ANALYSIS PROCESSING
if analyze_btn:
    if uploaded is None:
        st.warning("Please upload a resume file to begin analysis.")
    else:
        # 📁 TEMP FILE SETUP
        suffix = "." + uploaded.name.split(".")[-1]
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(uploaded.getvalue())
            temp_path = tmp.name

        # ⏳ PROCESSING STATUS
        with st.status("Processing your resume...", expanded=True) as status:
            st.write("**Step 1:** Analyzing resume structure and content...")
            progress_bar = st.progress(0)
            
            st.write("**Step 2:** Evaluating ATS compatibility and keyword matching...")
            for percent in range(33, 66):
                progress_bar.progress(percent)
            
            st.write("**Step 3:** Generating optimization recommendations...")
            for percent in range(66, 100):
                progress_bar.progress(percent)
            
            try:
                result = analyze_resume(temp_path, jd_text)
                progress_bar.progress(100)
                status.update(label="Analysis Complete - Review Results Below", state="complete")
            except Exception as e:
                st.error(f"Analysis error: {str(e)}")
                result = None

        # 🧹 CLEANUP
        os.remove(temp_path)

        # 📊 RESULTS DISPLAY
        if result:
            st.markdown("---")
            st.markdown("## 📊 Analysis Results")
            
            # 🎪 AGENT 1 - STRUCTURED DATA
            with st.container():
                st.markdown("### Resume Structure Analysis")
                with st.expander("View Detailed Resume Breakdown", expanded=False):
                    structured_data = result.get("structured_resume", {})
                    if structured_data:
                        # Display in organized columns
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            st.markdown("**Personal Information**")
                            if "personal_info" in structured_data:
                                st.write(structured_data["personal_info"])
                            else:
                                st.write("No personal info extracted")
                            
                            st.markdown("**Education**")
                            if "education" in structured_data:
                                for edu in structured_data["education"]:
                                    st.write(f"• {edu}")
                            else:
                                st.write("No education info extracted")
                        
                        with col2:
                            st.markdown("**Experience Summary**")
                            if "experience" in structured_data:
                                st.write(f"Found {len(structured_data['experience'])} position(s)")
                                for exp in structured_data["experience"][:3]:  # Show first 3
                                    st.write(f"• {exp}")
                            else:
                                st.write("No experience info extracted")
                            
                            st.markdown("**Skills Overview**")
                            if "skills" in structured_data:
                                skills_text = ", ".join(structured_data["skills"][:15])
                                st.write(skills_text)
                                if len(structured_data["skills"]) > 15:
                                    st.write(f"... and {len(structured_data['skills']) - 15} more skills")
                            else:
                                st.write("No skills extracted")

            # 📈 AGENT 2 - ATS EVALUATION
            with st.container():
                st.markdown("### ATS Compatibility Report")
                ats = result.get("ats_report", {})
                
                # SCORE METRICS
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    score = ats.get("ATS Score", "N/A")
                    st.metric("Overall Score", score)
                
                with col2:
                    match = ats.get("JD Match %", "N/A")
                    st.metric("JD Match", match)
                
                with col3:
                    keywords = ats.get("Keywords Found", "N/A")
                    st.metric("Keywords", keywords)
                
                with col4:
                    readability = ats.get("Readability", "N/A")
                    st.metric("Readability", readability)
                
                # RECOMMENDATIONS & SUMMARY
                tab1, tab2, tab3 = st.tabs(["Improvement Areas", "Summary", "Details"])
                
                with tab1:
                    if "Missing Skills" in ats and ats["Missing Skills"]:
                        st.warning("**Recommended Improvements**")
                        st.write(ats["Missing Skills"])
                    else:
                        st.success("No major improvement areas identified")
                
                with tab2:
                    if "Summary" in ats:
                        st.info("**Evaluation Summary**")
                        st.write(ats["Summary"])
                    else:
                        st.write("No summary available")
                
                with tab3:
                    st.write("**Detailed ATS Analysis**")
                    st.json(ats)

            # ✨ AGENT 3 - OPTIMIZED RESUME
            with st.container():
                st.markdown("### Enhanced Resume Content")
                rewritten = result.get("rewritten_resume", "")
                
                if rewritten:
                    col1, col2 = st.columns([3, 1])
                    
                    with col1:
                        with st.expander("View Optimized Resume Content", expanded=False):
                            st.text_area(
                                "Enhanced Resume",
                                rewritten,
                                height=400,
                                label_visibility="collapsed"
                            )
                    
                    with col2:
                        st.download_button(
                            "📥 Download Enhanced Resume",
                            rewritten,
                            file_name="Optimized_Resume.txt",
                            mime="text/plain",
                            use_container_width=True
                        )
                        
                        st.download_button(
                            "📊 Download Full Report",
                            str(result),
                            file_name="Complete_Analysis_Report.txt",
                            mime="text/plain",
                            use_container_width=True
                        )

# 🏢 FOOTER
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #95a5a6; font-size: 0.9rem; padding: 1rem;'>
    Resume Analysis Platform • Professional ATS Optimization • AI-Powered Insights • v2.1
</div>
""", unsafe_allow_html=True)