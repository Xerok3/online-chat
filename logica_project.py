from customtkinter import *
from socket import *
import threading

#Якщо вилазить проблема пиши у терміналі pip install customtkinter та міня версію пайтону на 3.13!

class MainWindow(CTk):
    def __init__(self):
        super().__init__()
        self.geometry("720x420")
        self.title("LogiTalk")

        self.menu_frame = CTkFrame(self, width=30, height=420)
        self.menu_frame.pack_propagate(False)
        self.menu_frame.place(x=0, y=0)

        self.is_show_menu = False
        self.speed_animation_menu = -5

        self.btn = CTkButton(self, text=">", width=30, height=30,
                             command=self.toggle_show_menu)
        self.btn.place(x=0, y=0)

        self.chat_field = CTkTextbox(self, font=("Arial", 15, "bold"), state="disabled")
        self.chat_field.place(x=0, y=0)

        self.message_entry = CTkEntry(self, placeholder_text="Enter your message", height=40)
        self.message_entry.place(x=0, y=0)

        self.send_button = CTkButton(self, text=">", width=50, height=40,
                                     command=self.send_message)
        self.send_button.place(x=0, y=0)

        self.username = "Biba"

        # Змінна для збереження поточної теми
        self.current_theme = "dark"

        # Словник з усіма темами оформлення
        self.themes = {
            "dark": {
                "window": "#1e1e1e",
                "menu": "#2b2b2b",
                "textbox": "#252526",
                "entry": "#3c3c3c"
            },
            "light": {
                "window": "#ffffff",
                "menu": "#e5e5e5",
                "textbox": "#f5f5f5",
                "entry": "#ffffff"
            }
        }

        # Підключення до сервера
        try:
            self.sock = socket(AF_INET, SOCK_STREAM)
            self.sock.connect(("0.tcp.eu.ngrok.io", 10453))
            hello = f"TEXT@{self.username}@[SYSTEM MESSAGE] {self.username} приєднався до чату!\n"
            self.sock.sendall(hello.encode('utf-8'))
            threading.Thread(target=self.recv_message, daemon=True).start()
        except Exception as e:
            print(f"Failed to connect: {e}")
            self.add_message(f"Не вдалося підключитися: {e}")

        self.change_theme("dark")
        self.adaptive_ui()

    def recv_message(self):
        buffer = ""
        while True:
            try:
                chunk = self.sock.recv(4096)
                if not chunk:
                    break
                buffer += chunk.decode('utf-8', errors='ignore')
                while "\n" in buffer:
                    line, buffer = buffer.split("\n", 1)
                    self.handle_line(line.strip())
            except Exception as e:
                print(f"Помилка при отриманні даних: {e}")
                break
        if self.sock:
            self.sock.close()

    def handle_line(self, line):
        if not line:
            return
        parts = line.split("@", 3)
        if not parts:
            return
        if parts[0] == "TEXT" and len(parts) >= 3:
            self.add_message(f"{parts[1]}: {parts[2]}")
        else:
            self.add_message(line)

    def add_message(self, text):
        self.chat_field.configure(state="normal")
        self.chat_field.insert(END, text + "\n")
        self.chat_field.see(END)
        self.chat_field.configure(state="disabled")

    def send_message(self):
        message = self.message_entry.get().strip()
        if message:
            self.add_message(f"{self.username}: {message}")
            try:
                self.sock.sendall(f"TEXT@{self.username}@{message}\n".encode("utf-8"))
            except Exception as e:
                print(f"Помилка відправки: {e}")
        self.message_entry.delete(0, END)

    def set_dark_theme(self):
        self.change_theme("dark")

    def set_light_theme(self):
        self.change_theme("light")

    def adaptive_ui(self):
        self.menu_frame.configure(height=self.winfo_height())
        self.chat_field.place(x=self.menu_frame.winfo_width())
        self.chat_field.configure(width=self.winfo_width()-self.menu_frame.winfo_width(),
                                  height=self.winfo_height()-50)
        self.send_button.place(x=self.winfo_width()-55, y=self.winfo_height()-45)
        self.message_entry.place(x=self.menu_frame.winfo_width(), y=self.send_button.winfo_y())
        self.message_entry.configure(width=self.winfo_width()-self.menu_frame.winfo_width()-self.send_button.winfo_width()-10)
        self.after(50, self.adaptive_ui)

    def toggle_show_menu(self):
        if self.is_show_menu:
            self.is_show_menu=False
            self.speed_animation_menu*=-1
            self.btn.configure(text=">")
            self.show_menu()
        else:
            self.is_show_menu=True
            self.speed_animation_menu*=-1
            self.btn.configure(text="<")
            self.show_menu()

            self.entry=CTkEntry(self.menu_frame)
            self.entry.pack(pady=10,padx=5)

            self.dark_btn=CTkButton(self.menu_frame,text="Dark Theme",command=self.set_dark_theme)
            self.dark_btn.pack(pady=5)

            self.light_btn=CTkButton(self.menu_frame,text="Light Theme",command=self.set_light_theme)
            self.light_btn.pack(pady=5)

            self.color_entry=CTkEntry(self.menu_frame,placeholder_text="#ff0000")
            self.color_entry.pack(pady=5)

            self.color_btn=CTkButton(self.menu_frame,text="Apply Color",command=self.custom_color)
            self.color_btn.pack(pady=5)

    def show_menu(self):
        current_width=self.menu_frame.winfo_width()
        self.menu_frame.configure(width=current_width+self.speed_animation_menu)
        if self.is_show_menu and current_width<200:
            self.after(10,self.show_menu)
        elif not self.is_show_menu and current_width>30:
            self.after(10,self.show_menu)
            for widget_name in ["entry","dark_btn","light_btn","color_entry","color_btn"]:
                if hasattr(self,widget_name):
                    getattr(self,widget_name).destroy()

    def change_theme(self, theme_name):
        self.current_theme=theme_name
        theme=self.themes[theme_name]
        self.configure(fg_color=theme["window"])
        self.menu_frame.configure(fg_color=theme["menu"])
        self.chat_field.configure(fg_color=theme["textbox"])
        self.message_entry.configure(fg_color=theme["entry"])

    def custom_color(self):
        color=self.color_entry.get()
        try:
            self.menu_frame.configure(fg_color=color)
        except:
            print("Помилка. Невірний формат кольору.")

win=MainWindow()
win.mainloop()
