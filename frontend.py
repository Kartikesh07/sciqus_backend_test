import streamlit as st
import requests
import pandas as pd

BACKEND = "http://127.0.0.1:5000"

st.set_page_config(page_title="Student Management System", layout="wide")
st.title("🎓 Student & Course Management System")

# --- AUTHENTICATION ---
if 'role' not in st.session_state: st.session_state.update({'role': None, 'user_id': None})

with st.sidebar:
    st.header("Login")
    if not st.session_state['role']:
        email = st.text_input("Email", "admin@test.com")
        pwd = st.text_input("Password", type="password", value="admin123")
        if st.button("Login"):
            try:
                res = requests.post(f"{BACKEND}/login", json={"email": email, "password": pwd})
                if res.status_code == 200:
                    data = res.json()
                    st.session_state['role'] = data['role']
                    st.session_state['user_id'] = str(data['user_id']) # Store as string for headers
                    st.rerun()
                else: st.error("Invalid")
            except: st.error("Server Down")
    else:
        st.success(f"User: {st.session_state['role']}")
        if st.button("Logout"):
            st.session_state.update({'role': None, 'user_id': None})
            st.rerun()

# --- MAIN APP ---
if st.session_state['role']:
    headers = {"Role": st.session_state['role'], "User-ID": st.session_state['user_id']}
    
    # Tabs
    tabs = ["View Students", "View Courses"]
    if st.session_state['role'] == 'admin':
        tabs.extend(["Add Student", "Manage Students", "Filter by Course"])
    
    active_tab = st.radio("Navigate", tabs, horizontal=True)
    st.divider()

    # 1. VIEW STUDENTS
    if active_tab == "View Students":
        res = requests.get(f"{BACKEND}/students", headers=headers)
        if res.status_code == 200:
            df = pd.DataFrame(res.json())
            if not df.empty: 
                st.dataframe(df, use_container_width=True)
            else: 
                st.info("No records found.")
        else:
            st.error(f"Error: {res.json().get('error', 'Unknown error')}")
    
    # 2. VIEW COURSES
    elif active_tab == "View Courses":
        res = requests.get(f"{BACKEND}/courses")
        if res.status_code == 200:
            df = pd.DataFrame(res.json())
            if not df.empty:
                st.dataframe(df, use_container_width=True)
            else:
                st.info("No courses available.")
    
    # 3. ADD STUDENT (Admin)
    elif active_tab == "Add Student":
        if st.session_state['role'] != 'admin':
            st.error("Admins only.")
        else:
            # Fetch available courses
            courses_res = requests.get(f"{BACKEND}/courses")
            courses = courses_res.json() if courses_res.status_code == 200 else []
            
            with st.form("add"):
                name = st.text_input("Full Name *", placeholder="John Doe")
                email = st.text_input("Email *", placeholder="john@example.com")
                pwd = st.text_input("Password *", type="password", placeholder="Min 6 characters")
                
                if courses:
                    course_options = {f"{c['course_code']} - {c['course_name']}": c['id'] for c in courses}
                    selected_course = st.selectbox("Select Course *", options=course_options.keys())
                    cid = course_options[selected_course]
                else:
                    st.warning("No courses available. Please create courses first.")
                    cid = None
                
                if st.form_submit_button("Register Student"):
                    if not all([name, email, pwd, cid]):
                        st.error("All fields are required")
                    else:
                        res = requests.post(f"{BACKEND}/students", headers=headers,
                                            json={"name": name, "email": email, "password": pwd, "course_id": cid})
                        if res.status_code == 201: 
                            st.success("✅ Student created successfully!")
                        else: 
                            st.error(f"❌ {res.json().get('error')}")

    # 4. MANAGE (Update/Delete) - Enhanced
    elif active_tab == "Manage Students":
        st.subheader("Update or Delete Student")
        
        # Fetch students for selection
        students_res = requests.get(f"{BACKEND}/students", headers=headers)
        if students_res.status_code == 200:
            students = students_res.json()
            if students:
                student_options = {f"ID {s['id']}: {s['name']} ({s['email']})": s['id'] for s in students}
                selected_student = st.selectbox("Select Student", options=student_options.keys())
                sid = student_options[selected_student]
                
                col1, col2 = st.columns(2)
                
                # UPDATE
                with col1:
                    st.markdown("### Update Student")
                    courses_res = requests.get(f"{BACKEND}/courses")
                    courses = courses_res.json() if courses_res.status_code == 200 else []
                    
                    new_name = st.text_input("New Name", placeholder="Leave empty to keep current")
                    
                    if courses:
                        course_options = {f"{c['course_code']} - {c['course_name']}": c['id'] for c in courses}
                        selected_course = st.selectbox("New Course", options=course_options.keys())
                        new_cid = course_options[selected_course]
                    else:
                        new_cid = None
                    
                    if st.button("💾 Update Student", use_container_width=True):
                        update_data = {}
                        if new_name: update_data['name'] = new_name
                        if new_cid: update_data['course_id'] = new_cid
                        
                        if update_data:
                            res = requests.put(f"{BACKEND}/students/{sid}", headers=headers, json=update_data)
                            if res.status_code == 200: 
                                st.success("✅ Updated successfully!")
                                st.rerun()
                            else: 
                                st.error(f"❌ {res.json().get('error')}")
                        else:
                            st.warning("Please provide at least one field to update")
                
                # DELETE
                with col2:
                    st.markdown("### ⚠️ Danger Zone")
                    st.write("Delete this student record")
                    
                    force_delete = st.checkbox("Force delete (even if enrolled in course)")
                    
                    if st.button("🗑️ DELETE Student", type="primary", use_container_width=True):
                        url = f"{BACKEND}/students/{sid}"
                        if force_delete:
                            url += "?force=true"
                        
                        res = requests.delete(url, headers=headers)
                        if res.status_code == 200: 
                            st.success("✅ Deleted successfully!")
                            st.rerun()
                        elif res.status_code == 409:
                            st.error(f"❌ {res.json().get('error')}")
                        else: 
                            st.error(f"❌ Error: {res.json().get('error', 'Unknown error')}")
            else:
                st.info("No students found.")

    # 5. FILTER BY COURSE
    elif active_tab == "Filter by Course":
        courses_res = requests.get(f"{BACKEND}/courses")
        if courses_res.status_code == 200:
            courses = courses_res.json()
            if courses:
                course_options = {f"{c['course_code']} - {c['course_name']}": c['id'] for c in courses}
                selected_course = st.selectbox("Select Course", options=course_options.keys())
                cid = course_options[selected_course]
                
                if st.button("🔍 Filter Students"):
                    res = requests.get(f"{BACKEND}/courses/{cid}/students")
                    if res.status_code == 200:
                        df = pd.DataFrame(res.json())
                        if not df.empty: 
                            st.dataframe(df, use_container_width=True)
                        else: 
                            st.info("No students enrolled in this course.")
                    else:
                        st.error(f"Error: {res.json().get('error', 'Unknown error')}")
            else:
                st.info("No courses available.")

else:
    st.info("👈 Please login from the sidebar to continue.")