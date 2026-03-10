import streamlit as st
import os

from src.langgraphagenticai.ui.uiconfigfile import Config


class LoadStreamlitUI:
    def __init__(self):
        self.config = Config()
        self.user_controls = {}

    def load_streamlit_ui(self):
        st.set_page_config(
            page_title="🤖 " + self.config.get_page_title(),
            layout="wide"
        )
        st.header("🤖 " + self.config.get_page_title())

        with st.sidebar:
            # Get options from config
            llm_options = self.config.get_llm_options()
            usecase_options = self.config.get_usecase_options()

            # LLM selection
            self.user_controls["selected_llm"] = st.selectbox("Select LLM", llm_options)

            if self.user_controls["selected_llm"] == "Groq":
                model_options = self.config.get_groq_model_options()
                self.user_controls["selected_groq_model"] = st.selectbox("Select Model", model_options)
                self.user_controls["GROQ_API_KEY"] = st.session_state["GROQ_API_KEY"] = st.text_input(
                    "API Key",
                    type="password"
                )

                if not self.user_controls["GROQ_API_KEY"]:
                    st.warning(
                        "⚠️ Please enter your GROQ API key to proceed. "
                        "Don't have one? Refer: https://console.groq.com/keys"
                    )

            # Use case selection
            self.user_controls["selected_usecase"] = st.selectbox("Select Usecases", usecase_options)

            if self.user_controls["selected_usecase"] == "Chatbot With Web":
                os.environ["TAVILY_API_KEY"] = self.user_controls["TAVILY_API_KEY"] = st.session_state["TAVILY_API_KEY"] = st.text_input(
                    "TAVILY API KEY",
                    type="password"
                )

                if not self.user_controls["TAVILY_API_KEY"]:
                    st.warning(
                        "⚠️ Please enter your TAVILY API key to proceed. "
                        "Don't have one? Refer: https://app.tavily.com/home"
                    )

            elif self.user_controls["selected_usecase"] == "AI News":
                st.subheader("📰 AI News Explorer")

                os.environ["TAVILY_API_KEY"] = self.user_controls["TAVILY_API_KEY"] = st.session_state["TAVILY_API_KEY"] = st.text_input(
                    "TAVILY API KEY",
                    type="password"
                )

                if not self.user_controls["TAVILY_API_KEY"]:
                    st.warning(
                        "⚠️ Please enter your TAVILY API key to proceed. "
                        "Don't have one? Refer: https://app.tavily.com/home"
                    )

                self.user_controls["time_frame"] = st.selectbox(
                    "📅 Select Time Frame",
                    ["Daily", "Weekly", "Monthly"],
                    index=0
                )

                self.user_controls["fetch_news"] = st.button(
                    "🔍 Fetch Latest AI News",
                    use_container_width=True
                )

                if self.user_controls["fetch_news"]:
                    st.session_state["IsFetchButtonClicked"] = True
                    st.session_state["timeframe"] = self.user_controls["time_frame"]

        return self.user_controls