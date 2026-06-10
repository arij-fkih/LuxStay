import os
import customtkinter as ctk
from tkinter import messagebox, Canvas
from PIL import Image, ImageFilter, ImageEnhance
from db import get_connection

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

class LoginWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("LuxStay")
        self.root.geometry("900x600")
        self.root.minsize(900, 600)
        self.root.resizable(False, False)
        self.build_ui()

    def build_ui(self):
        # ── Fond photo hôtel (côté gauche) ──────────────────────
        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_columnconfigure(1, weight=1)
        self.root.grid_rowconfigure(0, weight=1)

        # Canvas pour l'image de fond à gauche
        left_frame = ctk.CTkFrame(self.root, corner_radius=0, fg_color="transparent")
        left_frame.grid(row=0, column=0, sticky="nsew")

        try:
            bg_img = Image.open(os.path.join(BASE_DIR, "pic", "login.jpg"))
            bg_img = bg_img.resize((450, 600))
            # Assombrir légèrement pour lisibilité
            enhancer = ImageEnhance.Brightness(bg_img)
            bg_img = enhancer.enhance(0.6)
            self.bg_ctk = ctk.CTkImage(light_image=bg_img, dark_image=bg_img, size=(450, 600))
            ctk.CTkLabel(left_frame, image=self.bg_ctk, text="").place(x=0, y=0, relwidth=1, relheight=1)
        except FileNotFoundError:
            left_frame.configure(fg_color="#0a0f1e")

        
        # ── Panneau de droite (formulaire) ───────────────────────
        right_frame = ctk.CTkFrame(self.root, corner_radius=0, fg_color="#0f1623")
        right_frame.grid(row=0, column=1, sticky="nsew")

        # Conteneur centré
        center = ctk.CTkFrame(right_frame, fg_color="transparent")
        center.place(relx=0.5, rely=0.5, anchor="center")

        # ── Logo ────────────────────────────────────────────────
        try:
            pil_logo = Image.open(os.path.join(BASE_DIR, "pic", "logo.png"))
            self.logo_image = ctk.CTkImage(
                light_image=pil_logo,
                dark_image=pil_logo,
                size=(160, 160)
            )
            ctk.CTkLabel(center, image=self.logo_image, text="").pack(pady=(0, 20))
        except FileNotFoundError:
            ctk.CTkLabel(center, text="🏨", font=ctk.CTkFont(size=60)).pack(pady=(0, 20))

        # Sous-titre
        ctk.CTkLabel(
            center,
            text="Connectez-vous pour continuer",
            font=ctk.CTkFont(family="Georgia", size=12, slant="italic"),
            text_color="#8a9bb0"
        ).pack(pady=(0, 30))

        # ── Champs ───────────────────────────────────────────────
        self.entry_username = ctk.CTkEntry(
            center,
            placeholder_text="  Nom d'utilisateur",
            width=280,
            height=45,
            corner_radius=8,
            border_color="#1e3a5f",
            fg_color="#161f2e",
            font=ctk.CTkFont(size=13)
        )
        self.entry_username.pack(pady=(0, 12))

        self.entry_password = ctk.CTkEntry(
            center,
            placeholder_text="  Mot de passe",
            show="*",
            width=280,
            height=45,
            corner_radius=8,
            border_color="#1e3a5f",
            fg_color="#161f2e",
            font=ctk.CTkFont(size=13)
        )
        self.entry_password.pack(pady=(0, 8))

        # Erreur
        self.label_error = ctk.CTkLabel(
            center,
            text="",
            text_color="#e05c5c",
            font=ctk.CTkFont(size=12)
        )
        self.label_error.pack(pady=(0, 10))

        # Bouton
        ctk.CTkButton(
            center,
            text="Se connecter",
            font=ctk.CTkFont(size=14, weight="bold"),
            height=45,
            width=280,
            corner_radius=8,
            fg_color="#1a4a8a",
            hover_color="#c9a84c",
            command=self.login
        ).pack()

        self.root.bind("<Return>", lambda e: self.login())

    def login(self):
        username = self.entry_username.get().strip()
        password = self.entry_password.get().strip()

        if not username or not password:
            self.label_error.configure(text="⚠️ Veuillez remplir tous les champs.")
            return

        conn = get_connection()
        if conn is None:
            messagebox.showerror("Erreur", "Connexion BDD impossible.")
            return

        try:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM utilisateurs WHERE username = %s AND password = %s",
                (username, password)
            )
            if cursor.fetchone():
                self.open_dashboard()
            else:
                self.label_error.configure(text="❌ Identifiants incorrects.")
        except Exception as e:
            messagebox.showerror("Erreur", str(e))
        finally:
            cursor.close()
            conn.close()

    def open_dashboard(self):
        self.root.destroy()
        from dashboard import DashboardWindow
        new_root = ctk.CTk()
        DashboardWindow(new_root)
        new_root.mainloop()

