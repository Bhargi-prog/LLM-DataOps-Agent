from typing import Any

import streamlit as st


class SessionMemory:
    def __init__(self) -> None:
        if "analyst_memory" not in st.session_state:
            st.session_state.analyst_memory = {
                "dataset_name": None,
                "dataframe": None,
                "schema": None,
                "upload_insights": [],
                "chat_suggestions": [],
                "chat_history": [],
                "last_query": None,
                "last_result_summary": None,
            }

    @property
    def state(self) -> dict[str, Any]:
        return st.session_state.analyst_memory

    def set_dataset(
        self,
        dataset_name: str,
        dataframe,
        schema: dict[str, Any],
        upload_insights: list[str],
        suggestions: list[str],
    ) -> None:
        self.state["dataset_name"] = dataset_name
        self.state["dataframe"] = dataframe
        self.state["schema"] = schema
        self.state["upload_insights"] = upload_insights
        self.state["chat_suggestions"] = suggestions
        self.state["chat_history"] = []
        self.state["last_query"] = None
        self.state["last_result_summary"] = None

    def add_message(self, message: dict[str, Any]) -> None:
        self.state["chat_history"].append(message)

    def update_last_exchange(self, query: str, summary: str) -> None:
        self.state["last_query"] = query
        self.state["last_result_summary"] = summary

    def conversation_context(self) -> dict[str, Any]:
        recent_messages = []
        for msg in self.state["chat_history"][-4:]:
            safe_msg = {k: v for k, v in msg.items() if k not in ["table", "chart"]}
            recent_messages.append(safe_msg)
        return {
            "dataset_name": self.state["dataset_name"],
            "last_query": self.state["last_query"],
            "last_result_summary": self.state["last_result_summary"],
            "recent_messages": recent_messages,
        }
