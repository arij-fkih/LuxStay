import os
import customtkinter as ctk
import tkinter.messagebox as msg
from PIL import Image, ImageEnhance

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


class DashboardWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("LuxStay — Gestion Hôtel")
        self.root.geometry("1200x700")
        self.root.minsize(1000, 600)
        self.build_ui()

    def _load_icon(self, filename, size=(22, 22)):
        try:
            pil_img = Image.open(os.path.join(BASE_DIR, "pic", filename))
            return ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=size)
        except FileNotFoundError:
            return None

    def build_ui(self):
        self.sidebar = ctk.CTkFrame(
            self.root, width=220, corner_radius=0,
            fg_color="#0a1628"
        )
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        try:
            pil_logo = Image.open(os.path.join(BASE_DIR, "pic", "logo.png"))
            self.logo_img = ctk.CTkImage(light_image=pil_logo, dark_image=pil_logo, size=(120, 120))
            ctk.CTkLabel(self.sidebar, image=self.logo_img, text="").pack(pady=(25, 5))
        except FileNotFoundError:
            ctk.CTkLabel(self.sidebar, text="🏨", font=ctk.CTkFont(size=40)).pack(pady=(25, 5))

        ctk.CTkLabel(
            self.sidebar,
            text="LuxStay",
            font=ctk.CTkFont(family="Georgia", size=18, weight="bold"),
            text_color="#c9a84c"
        ).pack(pady=(0, 5))

        ctk.CTkLabel(
            self.sidebar,
            text="Le Luxe à Chaque Nuit",
            font=ctk.CTkFont(family="Georgia", size=10, slant="italic"),
            text_color="#5a7a9a"
        ).pack(pady=(0, 25))

        ctk.CTkFrame(
            self.sidebar,
            height=1,
            fg_color="#1e3a5f"
        ).pack(fill="x", padx=20, pady=(0, 20))


        for text, command in [
            ("  Chambres", self.open_chambres),
            ("  Clients", self.open_clients),
            ("  Réservations", self.open_reservations),
            ("  Factures", self.open_factures),
        ]:
            btn = ctk.CTkButton(
                self.sidebar,
                text=text,
                height=42,
                corner_radius=8,
                anchor="w",
                font=ctk.CTkFont(size=13),
                fg_color="transparent",
                hover_color="#1e3a5f",
                border_width=0,
                command=command
            )
            btn.pack(pady=4, padx=15, fill="x")

        ctk.CTkButton(
            self.sidebar,
            text="🚪   Déconnexion",
            height=40,
            corner_radius=8,
            font=ctk.CTkFont(size=12),
            fg_color="#3a0f0f",
            hover_color="#6b1a1a",
            command=self.deconnexion
        ).pack(pady=20, padx=15, fill="x", side="bottom")

        self.main_frame = ctk.CTkFrame(
            self.root,
            corner_radius=0,
            fg_color="#0f1623"
        )
        self.main_frame.pack(side="right", fill="both", expand=True)
        self.show_welcome()

    def show_welcome(self):
        self.clear_main()
        try:
            bg = Image.open(os.path.join(BASE_DIR, "pic", "dashboard.jpg"))
            bg = ImageEnhance.Brightness(bg).enhance(0.45)
            bg = bg.resize((980, 700))
            self.bg_img = ctk.CTkImage(light_image=bg, dark_image=bg, size=(980, 700))
            bg_label = ctk.CTkLabel(self.main_frame, image=self.bg_img, text="")
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        except FileNotFoundError:
            pass

        overlay = ctk.CTkFrame(
            self.main_frame,
            fg_color="#0a1628",
            corner_radius=16
        )
        overlay.place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(
            overlay,
            text="Bienvenue",
            font=ctk.CTkFont(family="Georgia", size=38, weight="bold"),
            text_color="#c9a84c"
        ).pack(pady=(35, 5), padx=60)

        ctk.CTkLabel(
            overlay,
            text="Système de Gestion — LuxStay",
            font=ctk.CTkFont(family="Georgia", size=16),
            text_color="white"
        ).pack(pady=(0, 8))

        ctk.CTkLabel(
            overlay,
            text="Choisissez une section dans le menu à gauche",
            font=ctk.CTkFont(family="Georgia", size=12, slant="italic"),
            text_color="#8a9bb0"
        ).pack(pady=(0, 35))

    def clear_main(self):
        for widget in self.main_frame.winfo_children():
            widget.destroy()

    def open_chambres(self):
        self.clear_main()
        from chambres import ChambresWindow
        ChambresWindow(self.main_frame)

    def open_clients(self):
        self.clear_main()
        from clients_frame import ClientsWindow
        ClientsWindow(self.main_frame)

    def open_reservations(self):
        self.clear_main()
        from reservations import ReservationsWindow
        ReservationsWindow(self.main_frame)

    def open_factures(self):
        self.clear_main()
        from factures import FacturesWindow
        FacturesWindow(self.main_frame)

    def deconnexion(self):
        if msg.askyesno("Déconnexion", "Voulez-vous vous déconnecter ?"):
            self.root.destroy()
            from login import LoginWindow
            new_root = ctk.CTk()
            LoginWindow(new_root)
            new_root.mainloop()