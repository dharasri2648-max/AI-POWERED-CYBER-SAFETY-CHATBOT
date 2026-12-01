#AI POWERED CYBER SAFETY CHATBOT
import tkinter as tk
import urllib.request
import json
import threading
#WINDOW
window=tk.Tk()
window.title("Cyber Safety Chatbot")
window.state("zoomed")
window.config(bg="black")
#FRAME
frame=tk.Frame(window,bg="white")
frame.pack(pady=10)
#Scrollbar
scrollbar=tk.Scrollbar(frame)
scrollbar.pack(side=tk.RIGHT,fill=tk.Y)
#CHAT AREA
chat_area=tk.Text(frame,height=25,width=90,bg="white",fg="black",font=("Times New Roman",14),yscrollcommand=scrollbar.set,wrap=tk.WORD)
chat_area.pack(side=tk.LEFT)
scrollbar.config(command=chat_area.yview)
#MAKE CHAT AREA READ ONLY
chat_area.config(state="disabled")
#ENTRY
entry=tk.Entry(
    window,
    width=60,
    bg="white",
    fg="black",
    font=("Times New Roman",14))
entry.pack(pady=5)
# Conversation history
messages = [{
    "role": "system",
    "content": (
        "You are a friendly Cyber Safety Chatbot. "
        "Explain phishing, online scams, password safety, "
        "privacy, and account security in simple language. "
        "Help users protect themselves from cyber threats. "
        "If someone suspects their phone or account is hacked, "
        "provide practical defensive advice. "
        "Explain how to protect personal information, "
        "secure accounts, check for suspicious access, "
        "and seek trusted technical assistance. "
        "If someone may be monitored by another person, "
        "consider their personal safety and privacy. "
        "Do not automatically refuse legitimate questions "
        "about protecting themselves from hacking. "
        "Never claim that a device is definitely hacked "
        "without sufficient evidence. "
        "If you are unsure, say so clearly."
    )
}]
# Display messages
def display_message(sender, message, tag):
    chat_area.config(state="normal")
    chat_area.insert(tk.END, sender + ": " + message + "\n\n", tag)
    chat_area.config(state="disabled")
    chat_area.see(tk.END)
# Ask Ollama for an AI response
def get_ai_reply(user_text):
    messages.append({"role": "user","content": user_text})
    data = {"model": "llama3.2:1b","messages": messages,"stream": False}
    request = urllib.request.Request("http://localhost:11434/api/chat",data=json.dumps(data).encode("utf-8"),headers={"Content-Type": "application/json"},method="POST")
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            result = json.loads(response.read().decode("utf-8"))

        bot_reply = result["message"]["content"]

        messages.append({
            "role": "assistant",
            "content": bot_reply
        })

        window.after(
            0, lambda: display_message("AI", bot_reply, "bot")
        )

    except Exception as error:
        messages.pop()  # Remove unanswered user message
        window.after(
            0,
            lambda: display_message(
                "Error",
                "Could not connect to Ollama. Check that it is running.",
                "error"
            )
        )


# Send button function
def send():
    user_text = entry.get().strip()

    if not user_text:
        return

    entry.delete(0, tk.END)
    display_message("You", user_text, "user")

    entry.config(state="disabled")
    button.config(state="disabled")

    display_message("AI", "Thinking...", "thinking")

    # Run AI request in background
    threading.Thread(
        target=ask_ai_safely,
        args=(user_text,),
        daemon=True
    ).start()


def ask_ai_safely(user_text):
    # Remove the temporary Thinking message before showing the reply
    def remove_thinking():
        chat_area.config(state="normal")
        content = chat_area.get("1.0", tk.END)
        if "AI: Thinking...\n\n" in content:
            start = content.rfind("AI: Thinking...\n\n")
            chat_area.delete(
                f"1.0 + {start} chars",
                f"1.0 + {start + len('AI: Thinking...\n\n')} chars"
            )
        chat_area.config(state="disabled")

    try:
        get_ai_reply(user_text)
    finally:
        window.after(0, remove_thinking)
        window.after(0, lambda: entry.config(state="normal"))
        window.after(0, lambda: button.config(state="normal"))
        window.after(0, entry.focus_set)


# Button
button = tk.Button(
    window,
    text="Send",
    command=send,
    bg="#800000",
    fg="white",
    font=("Times New Roman",14),
    width=10
)
button.pack()

# Message colors
chat_area.tag_config("user", foreground="#800000")
chat_area.tag_config("bot", foreground="#000080")
chat_area.tag_config("thinking", foreground="#808080")
chat_area.tag_config("error", foreground="red")

# Welcome message
display_message("AI","Hi! I am your AI-powered Cyber Safety Chatbot!","bot")

window.mainloop()
