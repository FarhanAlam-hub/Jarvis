import customtkinter as ctk
import threading
from main import processCommand, listenCommand, waitForWakeWord, stop_speaking
from database import save_message, get_chat_history, clear_chat_history
from tkinter import messagebox

# Appearance
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# Main window
app = ctk.CTk()
app.title("JARVIS AI ASSISTANT")
app.geometry("900x600")
app.configure(fg_color="#0A0F1C")

# Heading
title = ctk.CTkLabel(
    app,
    text="J.A.R.V.I.S",
    font=("Arial", 32, "bold"),
    text_color="#00E5FF"
)
title.pack(pady=(25, 5))

# Status
status = ctk.CTkLabel(
    app,
    text="SYSTEM READY",
    font=("Arial", 13),
    text_color="#00E5FF"
)
status.pack(pady=5)

# Microphone button
mic_button = ctk.CTkButton(
    app,
    text="🎙",
    width=70,
    height=70,
    corner_radius=35,
    font=("Arial", 30),
    fg_color="#071D35",
    hover_color="#003B70",
    text_color="#00BFFF",
    command=lambda: start_listening(),
)

mic_button.pack(pady=5)

# Chat display
chat_box = ctk.CTkTextbox(
    app,
    width=750,
    height=300,
    font=("Arial", 15),
    fg_color="#071321",
    text_color="#FFFFFF",
    corner_radius=12
)
chat_box.pack(pady=15)
chat_box.configure(state="disabled")

# Display messages
def display_message(message):
    chat_box.configure(state="normal")
    chat_box.insert("end", message + "\n\n")
    chat_box.see("end")
    chat_box.configure(state="disabled")

# Process command
def send_command():
    command = input_box.get().strip()

    if not command:
        return

    input_box.delete(0, "end")
    display_message("YOU: " + command)

    save_message("user", command)

    status.configure(text="THINKING...", text_color="#FFD700")
    send_button.configure(state="disabled")

    def worker():
        try:
            response = processCommand(command, voice=False)
        except Exception as e:
            response = f"Error: {e}"

        save_message("assistant", str(response))

        app.after(0, lambda: display_message("JARVIS: " + str(response)))
        app.after(0, lambda: status.configure(
            text="SYSTEM READY",
            text_color="#00E5FF"
        ))
        app.after(0, lambda: send_button.configure(state="normal"))

    threading.Thread(target=worker, daemon=True).start()

def start_listening():
    status.configure(text="LISTENING...", text_color="#00BFFF")
    mic_button.configure(state="disabled")

    def worker():
        try:
            command = listenCommand()
            save_message("user", command)

            app.after(0, lambda: display_message("YOU: " + command))
            response = processCommand(command, voice=True)
            save_message("assistant", response)

        except Exception as e:
            response = f"Error: {e}"

        app.after(0, lambda: finish_voice_response(response))

    threading.Thread(target=worker, daemon=True).start()


def finish_voice_response(response):
    display_message("JARVIS: " + str(response))
    status.configure(text="SYSTEM READY", text_color="#00E5FF")
    mic_button.configure(state="normal")

# Conversation History
def show_history():
    history_window = ctk.CTkToplevel(app)
    history_window.title("JARVIS - Conversation History")
    history_window.geometry("600x500")

    history_window.attributes("-topmost", True)

    history_box = ctk.CTkTextbox(
        history_window,
        width=560,
        height=430,
        font=("Arial", 14)
    )
    history_box.pack(padx=20, pady=20, fill="both", expand=True)

    history = get_chat_history()

    for role, message, timestamp in history:
        name = "YOU" if role == "user" else "JARVIS"

        history_box.insert(
            "end",
            f"{timestamp}\n{name}: {message}\n\n"
        )

    history_box.configure(state="disabled")

    clear_button = ctk.CTkButton(
        history_window,
        text="CLEAR HISTORY",
        width=150,
        height=35,
        fg_color="#B22222",
        hover_color="#8B0000",
        command=lambda: clear_history(history_box)
    )
    clear_button.pack(pady=(0, 15))

def clear_history(history_box):
    confirm = messagebox.askyesno(
        "Clear History",
        "Are you sure you want to delete all conversation history?"
    )

    if confirm:
        clear_chat_history()

        history_box.configure(state="normal")
        history_box.delete("1.0", "end")
        history_box.insert("end", "Conversation history cleared.")
        history_box.configure(state="disabled")

def wake_word_worker():
    while True:
        try:
            app.after(0, lambda: status.configure(
                text="WAITING FOR WAKE WORD...",
                text_color="#00BFFF"
            ))

            waitForWakeWord()

            app.after(0, lambda: status.configure(
                text="LISTENING TO COMMAND...",
                text_color="#FFD700"
            ))

            command = listenCommand()
            save_message("user", command) # save users response in db

            app.after(0, lambda: display_message("YOU: " + command))

            response = processCommand(command, voice=True)
            save_message("assistant", response) # save jarvis response in db

            app.after(0, lambda r=response: display_message("JARVIS: " + str(r)))

        except Exception as e:
            print("Wake word error:", repr(e))

# Input frame
input_frame = ctk.CTkFrame(
    app,
    fg_color="transparent"
)
input_frame.pack(pady=10)

# Input box
input_box = ctk.CTkEntry(
    input_frame,
    width=600,
    height=45,
    placeholder_text="Type your message here...",
    font=("Arial", 14)
)
input_box.pack(side="left", padx=8)

# Send button
send_button = ctk.CTkButton(
    input_frame,
    text="SEND",
    width=100,
    height=45,
    command=send_command
)
send_button.pack(side="left")

#Stop button
stop_button = ctk.CTkButton(
    input_frame,
    text="STOP",
    width=80,
    height=45,
    fg_color="#B22222",
    hover_color="#8B0000",
    command=stop_speaking
)
stop_button.pack(side="left", padx=8)

# History button
history_button = ctk.CTkButton(
    app,
    text="HISTORY",
    width=100,
    height=35,
    command=show_history
)
history_button.place(x=20, y=20)

# Footer
footer = ctk.CTkLabel(
    app,
    text="YOUR PERSONAL AI ASSISTANT",
    font=("Arial", 12),
    text_color="#55758F"
)
footer.pack(side="bottom", pady=15)

# Enter key support
input_box.bind("<Return>", lambda event: send_command())

threading.Thread(
    target=wake_word_worker,
    daemon=True
).start()

app.mainloop()