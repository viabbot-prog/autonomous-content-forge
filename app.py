import streamlit as st
from youtube_transcript_api import YouTubeTranscriptApi
import google.generativeai as genai
import os

st.set_page_config(page_title="ContentForge AI", page_icon="✍️")

st.title("✍️ ContentForge AI: YouTube to Blog")

# Load secrets if available
try:
    gemini_key = st.secrets["GEMINI_API_KEY"]
except (KeyError, FileNotFoundError):
    gemini_key = None

api_key = st.text_input("Enter Google Gemini API Key", type="password", value=gemini_key if gemini_key else "")
video_url = st.text_input("Enter YouTube Video URL")

if st.button("Generate Blog Post"):
    if not api_key:
        st.error("Please enter an API Key.")
    elif not video_url:
        st.error("Please enter a YouTube URL.")
    else:
        try:
            if "v=" in video_url:
                video_id = video_url.split("v=")[1].split("&")[0]
            elif "youtu.be/" in video_url:
                video_id = video_url.split("youtu.be/")[1].split("?")[0]
            else:
                st.error("Invalid YouTube URL format.")
                st.stop()
            
            # Explicitly import and use the static method directly to avoid instance confusion
            from youtube_transcript_api import YouTubeTranscriptApi as yta
            
            transcript_list = yta.get_transcript(video_id)
            transcript_text = " ".join([i['text'] for i in transcript_list])
            
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel('gemini-1.5-flash')
            
            prompt = f"""
            You are an expert technical writer. Turn the following YouTube transcript into a high-quality, engaging blog post.
            Use Markdown formatting. Include a catchy title, introduction, key takeaways, and a conclusion.
            
            Transcript:
            {transcript_text[:15000]} 
            """
            
            with st.spinner("Generating content..."):
                response = model.generate_content(prompt)
                st.markdown(response.text)
                
        except Exception as e:
            st.error(f"Error: {e}")
            # st.exception(e) # Uncomment for full traceback
