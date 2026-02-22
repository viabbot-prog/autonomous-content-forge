import streamlit as st
import yt_dlp
import google.generativeai as genai
import os
import time

st.set_page_config(page_title="ContentForge AI", page_icon="✍️")

st.title("✍️ ContentForge AI: YouTube to Blog")

# Load secrets if available
try:
    gemini_key = st.secrets["GEMINI_API_KEY"]
except (KeyError, FileNotFoundError):
    gemini_key = None

api_key = st.text_input("Enter Google Gemini API Key", type="password", value=gemini_key if gemini_key else "")
video_url = st.text_input("Enter YouTube Video URL")

def download_subs(url):
    ydl_opts = {
        'skip_download': True,
        'writesubtitles': True,
        'writeautomaticsub': True,
        'subtitleslangs': ['en'],
        'outtmpl': 'subtitle_%(id)s',
    }
    
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        try:
            info = ydl.extract_info(url, download=False)
            video_id = info['id']
            # Actually download now
            ydl.download([url])
            
            # Find the vtt file
            # It usually saves as subtitle_VIDEOID.en.vtt
            vtt_file = f"subtitle_{video_id}.en.vtt"
            
            # If not found, try generic
            if not os.path.exists(vtt_file):
                 # Try listing dir to find it
                 for f in os.listdir('.'):
                     if f.startswith(f"subtitle_{video_id}") and f.endswith(".vtt"):
                         vtt_file = f
                         break
            
            if os.path.exists(vtt_file):
                with open(vtt_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                # Cleanup
                os.remove(vtt_file)
                return content
            else:
                return None
        except Exception as e:
            st.error(f"Download Error: {e}")
            return None

if st.button("Generate Blog Post"):
    if not api_key:
        st.error("Please enter an API Key.")
    elif not video_url:
        st.error("Please enter a YouTube URL.")
    else:
        try:
            with st.spinner("Fetching transcript (using yt-dlp)..."):
                transcript_text = download_subs(video_url)
            
            if not transcript_text:
                 st.error("Could not fetch subtitles. Video might not have closed captions.")
                 st.stop()

            genai.configure(api_key=api_key)
            # UPDATED: Use a valid model from the user's available list
            model = genai.GenerativeModel('gemini-2.0-flash') 
            
            prompt = f"""
            You are an expert technical writer. Turn the following YouTube VTT transcript into a high-quality, engaging blog post.
            Ignore timestamps and metadata in the VTT.
            Use Markdown formatting. Include a catchy title, introduction, key takeaways, and a conclusion.
            
            Transcript VTT:
            {transcript_text[:30000]} 
            """
            
            with st.spinner("Generating content..."):
                response = model.generate_content(prompt)
                st.markdown(response.text)
                
        except Exception as e:
            st.error(f"Error: {e}")
