
import streamlit as st
import os
from groq import Groq
from groq import AuthenticationError, APIConnectionError, APIStatusError
from dotenv import load_dotenv

# Load API key
load_dotenv()
API_KEY = os.getenv("GROQ_API_KEY")

# Streamlit page configuration
st.set_page_config(
    page_title="Smart AI Assistant",
    layout="centered"
)

st.title("Smart AI Assistant")
st.write("Your personal AI assistant for everyday tasks.")

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Dropdown menu
option = st.selectbox(
    "Select a task:",
    [
        "Ask a Question",
        "Summarize Text",
        "Generate Content",
        "Correct Grammar"
    ]
)

# Input area
user_input = st.text_area("Enter your text or question:")

# Clear Chat button
if st.button("Clear Chat"):
    st.session_state.messages = []
    st.rerun()

# Display previous conversation
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Generate response
if st.button("Generate Answer"):

    # Input validation
    if not user_input.strip():
        st.warning("Please enter some text or a question.")

    elif not API_KEY:
        st.error("API key is missing. Please configure your Groq API key.")

    else:
        # Define prompts for different tasks
        prompts = {
            "Ask a Question":
                "Answer the user's question clearly and accurately. "
                "Use simple language and relevant examples.",

            "Summarize Text":
                "Summarize the given text into short, clear bullet points. "
                "Include only the important information.",

            "Generate Content":
                "Generate meaningful, well-structured and relevant content "
                "based on the user's instructions.",

            "Correct Grammar":
                "Correct grammar, spelling and punctuation. "
                "Preserve the original meaning of the text."
        }

        try:
            client = Groq(api_key=API_KEY)

            # Prepare API messages
            messages = [
                {
                    "role": "system",
                    "content": prompts[option] +
                               " Format the response using headings and bullet points wherever appropriate."
                },
                {
                    "role": "user",
                    "content": user_input.strip()
                }
            ]

            # Display loading indicator
            with st.spinner("AI is generating your response..."):

                response = client.chat.completions.create(
                    model="openai/gpt-oss-20b",
                    messages=messages,
                    max_tokens=500,
                    temperature=0.5
                )

                answer = response.choices[0].message.content

            # Store conversation
            st.session_state.messages.append(
                {"role": "user", "content": user_input}
            )

            st.session_state.messages.append(
                {"role": "assistant", "content": answer}
            )

            # Display formatted response
            st.subheader("AI Response")

            with st.container(border=True):
                st.markdown(answer)

        except AuthenticationError:
            st.error("Invalid API key. Please check your Groq API key.")

        except APIConnectionError:
            st.error("Connection failed. Please check your internet connection.")

        except APIStatusError as e:
            st.error(
                f"Groq API request failed (Status: {e.status_code}). "
                "Please try again later."
            )

        except Exception:
            st.error(
                "Something went wrong while generating the response. "
                "Please try again."
            )
