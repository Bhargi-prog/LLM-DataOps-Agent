from typing import Any

import streamlit as st

from agents.analysis_agent import AgentError, DataAnalysisAgent
from backend.config import settings
from backend.insights import summarize_result_frame
from backend.result_formatter import to_display_chart, to_display_table
from execution.sandbox import SecurePythonExecutor, UnsafeCodeError
from memory.session_memory import SessionMemory


def _assistant_payload(summary: str, analysis: list[str], recommendation: str, code: str, table, chart, error: str | None = None) -> dict[str, Any]:
    return {
        "role": "assistant",
        "summary": summary,
        "analysis": analysis,
        "recommendation": recommendation,
        "code": code,
        "table": table,
        "chart": chart,
        "error": error,
    }


def _render_message(message: dict[str, Any]) -> None:
    role = message["role"]
    bubble_role = "user" if role == "user" else "assistant"
    st.markdown(f"<div class='chat-row {bubble_role}'><div class='chat-bubble {bubble_role}'>", unsafe_allow_html=True)
    if role == "user":
        st.markdown(message["content"])
    else:
        st.markdown("<div class='section-label'>Summary</div>", unsafe_allow_html=True)
        st.markdown(f"<div class='summary-box'>{message['summary']}</div>", unsafe_allow_html=True)
        st.markdown("<div class='section-label'>Analysis</div>", unsafe_allow_html=True)
        
        if isinstance(message["analysis"], list):
            for item in message["analysis"]:
                st.markdown(f"- {item}")
        else:
            st.markdown(message["analysis"])
            
        if message.get("recommendation"):
            st.markdown("<div class='section-label'>Recommendation</div>", unsafe_allow_html=True)
            st.markdown(message["recommendation"])
        if message.get("table") is not None:
            st.markdown("<div class='section-label'>Output</div>", unsafe_allow_html=True)
            st.dataframe(message["table"], use_container_width=True)
        if message.get("chart") is not None:
            st.markdown("<div class='section-label'>Output</div>", unsafe_allow_html=True)
            st.plotly_chart(message["chart"], use_container_width=True)
        with st.expander("Generated Code"):
            st.code(message["code"], language="python")
        if message.get("error"):
            st.error(message["error"])
    st.markdown("</div></div>", unsafe_allow_html=True)


def render_chat_page() -> None:
    memory = SessionMemory()
    st.markdown("<div class='app-shell'>", unsafe_allow_html=True)
    st.title("Chat-based Analysis")
    st.warning("If charts or API responses fail to load, please disable AdBlock or try Incognito mode.")

    if memory.state["dataframe"] is None:
        st.warning("Upload a dataset first from the Dataset Upload page.")
        if st.button("Go to Upload Page"):
            st.switch_page("pages/1_Upload.py")
        st.markdown("</div>", unsafe_allow_html=True)
        return

    st.caption(f"Active dataset: {memory.state['dataset_name']}")
    active_suggestion = None
    with st.sidebar:
        st.subheader("Try asking")
        for suggestion in memory.state["chat_suggestions"]:
            if st.button(suggestion, key=f"sugg_{suggestion}", use_container_width=True):
                active_suggestion = suggestion
        st.divider()
        st.subheader("Upload Insights")
        for insight in memory.state["upload_insights"]:
            st.markdown(f"- {insight}")

    st.markdown("<div class='chat-wrap'>", unsafe_allow_html=True)
    for message in memory.state["chat_history"]:
        _render_message(message)
    st.markdown("</div>", unsafe_allow_html=True)

    user_query = st.chat_input("Ask a business question about your data")
    
    if active_suggestion:
        user_query = active_suggestion

    if not user_query:
        st.markdown("</div>", unsafe_allow_html=True)
        return

    memory.add_message({"role": "user", "content": user_query})
    agent = DataAnalysisAgent()
    executor = SecurePythonExecutor()
    schema = memory.state["schema"]
    context = memory.conversation_context()
    previous_code = None
    previous_error = None
    last_plan = None
    final_error = None
    execution_result = None

    for _ in range(settings.max_retries + 1):
        try:
            last_plan = agent.generate_plan(
                user_query=user_query,
                schema=schema,
                memory_summary=context,
                previous_code=previous_code,
                previous_error=previous_error,
            )
            execution_result = executor.execute(last_plan.code, memory.state["dataframe"])
            final_error = None
            break
        except (AgentError, UnsafeCodeError, ValueError) as exc:
            final_error = str(exc)
            if last_plan is not None:
                previous_code = last_plan.code
            previous_error = final_error

    if last_plan is None:
        assistant_message = _assistant_payload(
            summary="I could not complete the analysis request.",
            analysis=["The model did not return a usable analysis payload."],
            recommendation="Try rephrasing the question with a clearer business target.",
            code="",
            table=None,
            chart=None,
            error=final_error,
        )
    elif execution_result is None:
        assistant_message = _assistant_payload(
            summary="I could not safely execute the analysis.",
            analysis=["The generated code failed validation or execution after retries."],
            recommendation="Try narrowing the question or asking for a simpler summary first.",
            code=last_plan.code,
            table=None,
            chart=None,
            error=final_error,
        )
    else:
        table = to_display_table(execution_result.result)
        chart = to_display_chart(execution_result.figure)
        analysis_str = last_plan.analysis
        if table is not None:
            analysis_str += "\n\n" + summarize_result_frame(table)
        assistant_message = _assistant_payload(
            summary=last_plan.summary,
            analysis=analysis_str,
            recommendation="",
            code=last_plan.code,
            table=table,
            chart=chart,
            error=None,
        )
        memory.update_last_exchange(user_query, last_plan.summary)

    memory.add_message(assistant_message)
    st.rerun()
