import streamlit as st
from config import MODULE5_AGENTS_URL, MODULE5_CHAT_URL
from common import api_request

# SESSION STATE
def initialize_module5():
    defaults = {
        "module5_history": [],
        "module5_agents": None,
        "module5_clear_input": False,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

# LOAD AVAILABLE AGENTS
def load_agents():
    data = api_request("GET", MODULE5_AGENTS_URL, timeout=20)
    if data is None:
        return None
    return data.get("agents", [])

# DISPLAY AVAILABLE AGENTS
def display_agents():
    st.markdown("### 👨‍💻 Available Coding Agents")
    agents = load_agents()
    if agents is None:
        st.error("Unable to load agents.")
        return
    if not agents:
        st.warning("No coding agents available.")
        return

    cols = st.columns(len(agents))
    for col, agent_info in zip(cols, agents):
        with col:
            with st.container(border=True):
                st.markdown(f"### {agent_info.get('language', 'Agent')}")
                st.markdown(f"**{agent_info.get('name', 'Coding Agent')}**")
                st.write(agent_info.get("description","No description available."))
                st.success("● Available")

# DISPLAY GENERATED SOLUTIONS
def display_results():
    history = st.session_state.module5_history
    if not history:
        return
    st.markdown("### 🎯 Generated Solutions")
    for index, item in enumerate(history, start=1):
        st.markdown(f"**💬 Question {index}**")
        st.info(item["task"])
        results = item["result"].get("solutions", {})
        if not results:
            results = item["result"].get("results", {})
        if not results:
            st.warning("No solutions were returned.")
            continue
        for language, output in results.items():
            with st.expander(f"💻 {language} Solution",expanded=True):
                if isinstance(output, dict):
                    st.markdown(output.get("explanation", ""))
                    if output.get("code"):
                        st.code(output["code"],language=language.lower())

                    if output.get("time_complexity"):
                        st.markdown(
                            f"**Time Complexity:** "
                            f"{output['time_complexity']}"
                        )
                        
                    if output.get("space_complexity"):
                        st.markdown(
                            f"**Space Complexity:** "
                            f"{output['space_complexity']}"
                        )

                    if output.get("sample_input"):
                        st.markdown("**Sample Input**")
                        st.code(output["sample_input"])

                    if output.get("sample_output"):
                        st.markdown("**Sample Output**")
                        st.code(output["sample_output"])

                else:
                    st.markdown(str(output))
        # Small spacing between questions
        st.write("")

# MAIN MODULE
def render_module5():
    initialize_module5()
    st.subheader("🤖 Multi-Agent Coding Assistant")
    st.write(
        "Solve programming problems using multiple "
        "specialist coding agents."
    )
    # AVAILABLE AGENTS
    display_agents()
    # DISPLAY PREVIOUS QUESTIONS AND SOLUTIONS
    display_results()
    # CLEAR INPUT BEFORE CREATING THE WIDGET
    if st.session_state.module5_clear_input:
        st.session_state.module5_task_input = ""
        st.session_state.module5_clear_input = False

    # QUESTION INPUT
    st.markdown("### 💬 Ask Another Programming Question")
    task = st.text_area(
        "Enter your programming problem",
        placeholder=(
            "Example: Write a program to find the "
            "second largest element in an array."
        ),
        height=90,
        key="module5_task_input",
    )
    # GENERATE SOLUTIONS
    if st.button("🚀 Generate Solutions",use_container_width=True,type="primary"):
        if not task.strip():
            st.warning("Please enter a programming problem.")
        else:
            with st.spinner("🤖 C++, Java and Python agents are working..."):
                data = api_request("POST",MODULE5_CHAT_URL,json={"task": task.strip()},timeout=600)
            if data is not None:
                st.session_state.module5_history.append({"task": task.strip(),"result": data})
                # Schedule input clearing for next rerun
                st.session_state.module5_clear_input = True
                st.rerun()
