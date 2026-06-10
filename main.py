import customtkinter as ctk
from login import LoginWindow
from db import init_db            

if __name__ == "__main__":
    init_db()                      
    root = ctk.CTk()
    app = LoginWindow(root)
    root.mainloop()