import threading
from socket import socket, AF_INET, SOCK_STREAM
from customtkinter import *


class MainWindow(CTk):
    def __init__(self):
        super().__init__()
        self.geometry('400x300')
        self.title('LogiTalk')
        self.username, self.menu_open, self.menu_w = 'Diana', False, 0

        self.menu = CTkFrame(self, width=0)
        self.menu.pack(side='left', fill='y')
        self.menu.pack_propagate(False)
        CTkLabel(self.menu, text='Імʼя').pack(pady=(45, 5))
        self.name_entry = CTkEntry(self.menu)
        self.name_entry.insert(0, self.username)
        self.name_entry.pack(padx=10)

        self.btn = CTkButton(self, text='▶️', width=30, command=self.toggle_menu)
        self.btn.place(x=5, y=5)

        main = CTkFrame(self, fg_color='transparent')
        main.pack(side='right', fill='both', expand=True, padx=(40, 5), pady=5)
        self.chat = CTkTextbox(main, font=('Arial', 14, 'bold'), state='disabled')
        self.chat.pack(fill='both', expand=True, pady=(0, 5))

        bottom = CTkFrame(main, fg_color='transparent')
        bottom.pack(fill='x')
        self.entry = CTkEntry(bottom, placeholder_text='Введіть повідомлення:', height=40)
        self.entry.pack(side='left', fill='x', expand=True, padx=(0, 5))
        self.entry.bind('<Return>', lambda e: self.send_msg())
        CTkButton(bottom, text='>', width=50, height=40, command=self.send_msg).pack(side='right')

        try:
            self.sock = socket(AF_INET, SOCK_STREAM)
            self.sock.connect(('192.168.0.103', 8080))
            self.sock.sendall(f"TEXT@{self.username}@[SYSTEM] {self.username} приєднався(лась) до чату!\n".encode())
            threading.Thread(target=self.recv_msg, daemon=True).start()
        except Exception as e:
            self.add_msg(f"Помилка підключення: {e}")

    def toggle_menu(self):
        self.menu_open = not self.menu_open
        self.btn.configure(text='◀️' if self.menu_open else '▶️')
        self.animate()

    def animate(self):
        step = 20 if self.menu_open else -20
        if 0 <= self.menu_w + step <= 180:
            self.menu_w += step
            self.menu.configure(width=self.menu_w)
            self.after(10, self.animate)

    def add_msg(self, text):
        self.chat.configure(state='normal')
        self.chat.insert(END, text + '\n')
        self.chat.see(END)
        self.chat.configure(state='disabled')

    def send_msg(self):
        name = self.name_entry.get().strip() or self.username
        if msg := self.entry.get().strip():
            self.add_msg(f"{name}: {msg}")
            try:
                self.sock.sendall(f"TEXT@{name}@{msg}\n".encode())
            except Exception:
                pass
        self.entry.delete(0, END)

    def recv_msg(self):
        buf = ""
        while True:
            try:
                chunk = self.sock.recv(4096).decode('utf-8', errors='ignore')
                if not chunk:
                    break
                buf += chunk
                while "\n" in buf:
                    line, buf = buf.split("\n", 1)
                    self.after(0, self.handle_line, line.strip())
            except Exception:
                break
        self.sock.close()

    def handle_line(self, line):
        parts = line.split("@", 3)
        if parts[0] == "TEXT" and len(parts) >= 3:
            self.add_msg(f"{parts[1]}: {parts[2]}")
        elif parts[0] == "IMAGE" and len(parts) >= 4:
            self.add_msg(f"{parts[1]} надіслав(ла) зображення: {parts[2]}")
        elif line:
            self.add_msg(line)


MainWindow().mainloop()