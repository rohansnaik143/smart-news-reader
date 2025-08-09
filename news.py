import requests
from bs4 import BeautifulSoup
from gtts import gTTS
from playsound import playsound
import os
import threading
import customtkinter as ctk
from tkinter import messagebox


def fetch_headlines():
    url = "https://www.deccanherald.com/"
    response = requests.get(url)
    soup = BeautifulSoup(response.content, "html.parser")
    headlines = soup.find_all("h3")

    seen = set()
    news_list = []

    for headline in headlines:
        text = headline.get_text(strip=True)
        if text and text not in seen:
            seen.add(text)
            news_list.append(text)
        if len(news_list) == 10:
            break

    return news_list


def speak_news(news_list, save_audio=False):
    combined = "Here are the top news headlines for today. "
    for i, news in enumerate(news_list, 1):
        combined += f"Headline {i}: {news}. "

    tts = gTTS(text=combined, lang='en')
    audio_file = "news.mp3"
    tts.save(audio_file)
    
    try:
        playsound(audio_file)
    except Exception as e:
        messagebox.showerror("Audio Error", str(e))

    if not save_audio:
        os.remove(audio_file)


def threaded_news_reader():
    read_button.configure(state="disabled", text="Loading...")
    try:
        headlines = fetch_headlines()
        if headlines:
            news_display.configure(state="normal")
            news_display.delete("1.0", "end")
            for i, headline in enumerate(headlines, 1):
                news_display.insert("end", f"{i}. {headline}\n\n")
            news_display.configure(state="disabled")
            speak_news(headlines, save_audio=save_audio.get())
        else:
            news_display.configure(state="normal")
            news_display.delete("1.0", "end")
            news_display.insert("end", "No headlines found.")
            news_display.configure(state="disabled")
    except Exception as e:
        messagebox.showerror("Error", str(e))
    finally:
        read_button.configure(state="normal", text="🗣️ Read News")

def on_read_news():
    threading.Thread(target=threaded_news_reader, daemon=True).start()


ctk.set_appearance_mode("light")  
ctk.set_default_color_theme("blue")  

app = ctk.CTk()
app.title("📰 Smart News Reader")
app.geometry("800x600")
app.resizable(False, False)


title = ctk.CTkLabel(app, text="Smart News Reader 🗞️", font=ctk.CTkFont(size=26, weight="bold"))
title.pack(pady=20)


options_frame = ctk.CTkFrame(app, fg_color="transparent")
options_frame.pack(pady=10)

save_audio = ctk.BooleanVar()
save_check = ctk.CTkCheckBox(options_frame, text="💾 Save Audio", variable=save_audio)
save_check.pack(side="left", padx=10)

read_button = ctk.CTkButton(options_frame, text="🗣️ Read News", command=on_read_news)
read_button.pack(side="left", padx=10)

news_display = ctk.CTkTextbox(app, wrap="word", font=("Segoe UI", 13), width=720, height=360)
news_display.pack(padx=20, pady=20)
news_display.configure(state="disabled")


footer = ctk.CTkLabel(app, text="Built with ❤️ using Python, gTTS, and BeautifulSoup", font=("Segoe UI", 10))
footer.pack(pady=10)

app.mainloop()
