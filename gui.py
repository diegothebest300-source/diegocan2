"""Desktop chat window for DiegoCan2. Uses Python's built-in Tkinter."""

import threading
from datetime import datetime, timezone

import app


def main():
    """Launch the DiegoCan2 desktop interface."""
    import tkinter as tk
    from tkinter import messagebox, scrolledtext, ttk

    history = app.load_history()
    messages = [{"role": "system", "content": app.SYSTEM_PROMPT}]
    current_history_index = None
    busy = False

    root = tk.Tk()
    closing = threading.Event()

    def post_to_ui(callback):
        """Safely schedule a UI callback unless the window is closing."""
        if closing.is_set():
            return
        try:
            root.after(0, callback)
        except (RuntimeError, tk.TclError):
            # The Tk event loop may already be shutting down.
            pass

    def close_app():
        closing.set()
        root.destroy()

    root.title("DiegoCan2 — Local AI Assistant")
    root.geometry("900x650")
    root.minsize(620, 450)

    root.columnconfigure(1, weight=1)
    root.rowconfigure(0, weight=1)

    sidebar = ttk.Frame(root, padding=10)
    sidebar.grid(row=0, column=0, sticky="ns")
    ttk.Label(sidebar, text="DiegoCan2", font=("Segoe UI", 16, "bold")).pack(anchor="w")
    ttk.Label(sidebar, text="Your local AI assistant").pack(anchor="w", pady=(0, 12))
    ttk.Button(sidebar, text="＋ New chat", command=lambda: new_chat()).pack(fill="x")
    ttk.Button(sidebar, text="Delete selected chat", command=lambda: delete_selected_chat()).pack(fill="x", pady=(5, 0))
    ttk.Label(sidebar, text="Saved chats").pack(anchor="w", pady=(16, 5))
    chat_list = tk.Listbox(sidebar, width=27, height=20, exportselection=False)
    chat_list.pack(fill="both", expand=True)

    main_area = ttk.Frame(root, padding=(0, 10, 10, 10))
    main_area.grid(row=0, column=1, sticky="nsew")
    main_area.columnconfigure(0, weight=1)
    main_area.rowconfigure(1, weight=1)

    top = ttk.Frame(main_area)
    top.grid(row=0, column=0, sticky="ew", pady=(0, 8))
    ttk.Label(top, text="Model:").pack(side="left")
    model_var = tk.StringVar(value=app.MODEL)
    model_picker = ttk.Combobox(
        top, textvariable=model_var, values=[app.MODEL], width=20, state="readonly"
    )
    model_picker.pack(side="left", padx=(5, 6))
    refresh_button = ttk.Button(top, text="Refresh models")
    refresh_button.pack(side="left")
    setup_button = ttk.Button(top, text="Setup help")
    setup_button.pack(side="left", padx=(6, 0))
    copy_button = ttk.Button(top, text="Copy last reply", state="disabled")
    copy_button.pack(side="right", padx=(8, 0))
    ttk.Button(top, text="Export chat", command=lambda: export_chat()).pack(side="right", padx=(8, 0))
    status = ttk.Label(top, text="Ready")
    status.pack(side="right")

    transcript = scrolledtext.ScrolledText(
        main_area, wrap="word", state="disabled", font=("Segoe UI", 11),
        padx=12, pady=12
    )
    transcript.grid(row=1, column=0, sticky="nsew")
    transcript.tag_configure("you", foreground="#1769aa", font=("Segoe UI", 10, "bold"))
    transcript.tag_configure("assistant", foreground="#16803c", font=("Segoe UI", 10, "bold"))
    transcript.tag_configure("body", spacing3=10)

    compose = ttk.Frame(main_area)
    compose.grid(row=2, column=0, sticky="ew", pady=(10, 0))
    compose.columnconfigure(0, weight=1)
    entry = tk.Text(compose, height=3, wrap="word", font=("Segoe UI", 10))
    entry.grid(row=0, column=0, sticky="ew")
    send_button = ttk.Button(compose, text="Send")
    send_button.grid(row=0, column=1, padx=(8, 0), sticky="ns")

    def show_setup_help():
        messagebox.showinfo(
            "Get DiegoCan2 ready",
            "DiegoCan2 needs Ollama and at least one downloaded model.\n\n"
            "1. Install Ollama from https://ollama.com/download\n"
            "2. Open Ollama and let it run in the background.\n"
            "3. Open PowerShell and run:\n\n"
            "   ollama pull qwen2.5:3b\n\n"
            "4. Return here and click Refresh models.\n"
            "5. Choose your model and send a message.\n\n"
            "To check installed models, run: ollama list\n"
            "No paid API key is required. Model downloads use disk space.",
        )

    def refresh_models(show_errors=False):
        refresh_button.configure(state="disabled")
        status.configure(text="Checking Ollama…")

        def worker():
            try:
                models = app.list_ollama_models()
                post_to_ui(lambda: finish_model_refresh(models=models))
            except Exception as error:
                post_to_ui(
                    lambda error=error: finish_model_refresh(
                        error=str(error), show_errors=show_errors
                    )
                )

        threading.Thread(target=worker, daemon=True).start()

    def finish_model_refresh(models=None, error=None, show_errors=False):
        refresh_button.configure(state="normal")
        if error:
            status.configure(text="Ollama unavailable")
            if show_errors:
                messagebox.showwarning(
                    "Couldn't load models",
                    "DiegoCan2 couldn't get the installed models from Ollama. "
                    "Open Setup help for first-time instructions, then try again.\n\n" + error,
                )
            return
        if not models:
            model_picker.configure(values=[])
            status.configure(text="No models installed")
            if show_errors:
                messagebox.showinfo(
                    "No Ollama models found",
                    "Open Setup help for instructions to download your first model.",
                )
            return
        model_picker.configure(values=models)
        if model_var.get() not in models:
            model_var.set(models[0])
        status.configure(text=f"Found {len(models)} model(s)")

    def add_message(who, content):
        transcript.configure(state="normal")
        tag = "you" if who == "You" else "assistant"
        transcript.insert("end", who + "\n", tag)
        transcript.insert("end", content.strip() + "\n\n", "body")
        transcript.configure(state="disabled")
        transcript.see("end")

    def update_copy_button():
        has_reply = any(item.get("role") == "assistant" for item in messages)
        copy_button.configure(state="normal" if has_reply else "disabled")

    def copy_last_reply():
        answer = next(
            (item.get("content", "") for item in reversed(messages)
             if item.get("role") == "assistant"),
            "",
        )
        if not answer:
            status.configure(text="No reply to copy")
            return
        root.clipboard_clear()
        root.clipboard_append(answer)
        status.configure(text="Last reply copied")

    def refresh_history():
        chat_list.delete(0, "end")
        for index, item in enumerate(history):
            preview = item.get("preview", "Saved conversation").replace("\n", " ")
            chat_list.insert("end", f"{index + 1}. {preview[:28]}")

    def show_conversation(chat_messages):
        transcript.configure(state="normal")
        transcript.delete("1.0", "end")
        transcript.configure(state="disabled")
        for item in chat_messages:
            if item.get("role") == "user":
                add_message("You", item.get("content", ""))
            elif item.get("role") == "assistant":
                add_message("DiegoCan2", item.get("content", ""))
        update_copy_button()

    def export_chat():
        from tkinter import filedialog

        chat_messages = [item for item in messages if item.get("role") in {"user", "assistant"}]
        if not chat_messages:
            messagebox.showinfo("Nothing to export", "Send a message before exporting this chat.")
            return
        destination = filedialog.asksaveasfilename(
            title="Export DiegoCan2 conversation",
            defaultextension=".md",
            filetypes=[("Markdown files", "*.md"), ("Text files", "*.txt")],
            initialfile="diegocan2-chat.md",
        )
        if not destination:
            return
        try:
            app.export_conversation(chat_messages, destination)
        except OSError as error:
            messagebox.showerror("Export failed", str(error))
        else:
            status.configure(text="Chat exported")

    def new_chat():
        nonlocal messages, current_history_index
        if busy:
            return
        messages = [{"role": "system", "content": app.SYSTEM_PROMPT}]
        current_history_index = None
        show_conversation([])
        status.configure(text="New chat")

    def delete_selected_chat():
        nonlocal history, messages, current_history_index
        if busy:
            return
        selection = chat_list.curselection()
        if not selection:
            messagebox.showinfo("Select a chat", "Choose a saved chat to delete first.")
            return
        index = selection[0]
        preview = history[index].get("preview", "this conversation")
        if not messagebox.askyesno(
            "Delete saved chat?",
            f"Delete '{preview}' from this computer? This cannot be undone.",
        ):
            return
        try:
            updated_history = app.delete_saved_chat(history, index)
            app.save_history(updated_history)
        except (OSError, IndexError, TypeError) as error:
            messagebox.showerror("Couldn't delete chat", str(error))
            return

        history = updated_history
        if current_history_index == index:
            messages = [{"role": "system", "content": app.SYSTEM_PROMPT}]
            current_history_index = None
            show_conversation([])
        elif current_history_index is not None and current_history_index > index:
            current_history_index -= 1

        refresh_history()
        if history:
            next_selection = min(index, len(history) - 1)
            chat_list.selection_set(next_selection)
        status.configure(text="Saved chat deleted")

    def load_selected(event=None):
        nonlocal messages, current_history_index
        if busy:
            return
        selection = chat_list.curselection()
        if not selection:
            return
        index = selection[0]
        current_history_index = index
        messages = [{"role": "system", "content": app.SYSTEM_PROMPT}] + history[index]["messages"]
        show_conversation(history[index]["messages"])
        status.configure(text="Saved chat loaded")

    def finish_reply(user_text, answer=None, error=None):
        nonlocal busy, history, current_history_index
        busy = False
        send_button.configure(state="normal")
        entry.configure(state="normal")
        if error:
            messages.pop()
            # Keep the visible transcript consistent with the context sent to Ollama.
            show_conversation(messages[1:])
            entry.insert("1.0", user_text)
            status.configure(text="Message restored — ready to retry")
            messagebox.showerror(
                "DiegoCan2 couldn't reply",
                f"{error}\n\nYour message has been restored so you can retry. "
                "Make sure Ollama is running and your model is installed."
            )
            entry.focus_set()
            return

        messages.append({"role": "assistant", "content": answer})
        add_message("DiegoCan2", answer)
        update_copy_button()
        saved_messages = messages[1:]
        first_user_message = next(
            (item["content"][:80] for item in saved_messages if item["role"] == "user"),
            user_text[:80],
        )
        record = {
            "saved_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "preview": first_user_message,
            "messages": saved_messages,
        }
        if current_history_index is None:
            history.append(record)
            history = history[-20:]
            current_history_index = len(history) - 1
        else:
            history[current_history_index] = record
        try:
            app.save_history(history)
            refresh_history()
            if current_history_index is not None:
                chat_list.selection_set(current_history_index)
        except OSError as save_error:
            messagebox.showwarning("Chat not saved", str(save_error))
        status.configure(text="Ready")

    def send_message(event=None):
        nonlocal busy
        if busy:
            return "break"
        user_text = entry.get("1.0", "end").strip()
        if not user_text:
            return "break"
        entry.delete("1.0", "end")
        messages.append({"role": "user", "content": user_text})
        add_message("You", user_text)
        busy = True
        send_button.configure(state="disabled")
        entry.configure(state="disabled")
        status.configure(text="Thinking…")

        def worker():
            try:
                answer = app.ask_ollama(messages, model=model_var.get().strip() or app.MODEL)
                post_to_ui(lambda: finish_reply(user_text, answer=answer))
            except Exception as error:
                post_to_ui(lambda error=error: finish_reply(user_text, error=str(error)))

        threading.Thread(target=worker, daemon=True).start()
        return "break"

    send_button.configure(command=send_message)
    refresh_button.configure(command=lambda: refresh_models(show_errors=True))
    setup_button.configure(command=show_setup_help)
    copy_button.configure(command=copy_last_reply)
    entry.bind("<Control-Return>", send_message)
    chat_list.bind("<<ListboxSelect>>", load_selected)
    refresh_history()
    add_message("DiegoCan2", "Hi! I'm ready. What would you like to talk about?")
    refresh_models()
    root.protocol("WM_DELETE_WINDOW", close_app)
    root.mainloop()


if __name__ == "__main__":
    main()
