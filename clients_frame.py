# clients_frame.py
import os
import re
import customtkinter as ctk
from tkinter import ttk
import tkinter.messagebox as msg
from db import get_connection

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ── Palette LuxStay ────────────────────────────────────────────
BG_MAIN     = "#0f1623"
BG_CARD     = "#0a1628"
ACCENT_GOLD = "#c9a84c"
ACCENT_BLUE = "#1a4a8a"
BORDER_BLUE = "#1e3a5f"
TEXT_WHITE  = "#ffffff"
TEXT_MUTED  = "#8a9bb0"
BTN_RED     = "#3a0f0f"
BTN_RED_HOV = "#6b1a1a"
ROW_ODD     = "#0f1e33"
ROW_EVEN    = "#0a1628"
ROW_SEL     = "#1a4a8a"


class ClientsWindow:
    def __init__(self, parent):
        self.parent = parent
        self._style_tree()
        self.build_ui()
        self.load_clients()

    # ── Style Treeview ────────────────────────────────────────
    def _style_tree(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("LuxTree.Treeview",
            background=ROW_ODD, foreground=TEXT_WHITE,
            fieldbackground=ROW_ODD, rowheight=34,
            font=("Georgia", 11), borderwidth=0)
        style.configure("LuxTree.Treeview.Heading",
            background=BG_CARD, foreground=ACCENT_GOLD,
            font=("Georgia", 11, "bold"), relief="flat", borderwidth=0)
        style.map("LuxTree.Treeview",
            background=[("selected", ROW_SEL)],
            foreground=[("selected", TEXT_WHITE)])
        style.configure("LuxTree.Vertical.TScrollbar",
            background=BORDER_BLUE, troughcolor=BG_CARD,
            bordercolor=BG_CARD, arrowcolor=ACCENT_GOLD)
        style.configure("LuxTree.Horizontal.TScrollbar",
            background=BORDER_BLUE, troughcolor=BG_CARD,
            bordercolor=BG_CARD, arrowcolor=ACCENT_GOLD)

    # ── UI principale ─────────────────────────────────────────
    def build_ui(self):
        self.parent.configure(fg_color=BG_MAIN)

        # ── En-tête ───────────────────────────────────────────
        header = ctk.CTkFrame(self.parent, fg_color=BG_CARD,
                              corner_radius=0, height=110)
        header.pack(fill="x")
        header.pack_propagate(False)

        title_box = ctk.CTkFrame(header, fg_color="transparent")
        title_box.place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(title_box, text="Gestion des Clients",
            font=ctk.CTkFont(family="Georgia", size=26, weight="bold"),
            text_color=ACCENT_GOLD).pack()
        ctk.CTkLabel(title_box, text="LuxStay — Répertoire & Fidélisation",
            font=ctk.CTkFont(family="Georgia", size=12, slant="italic"),
            text_color=TEXT_MUTED).pack()

        # Séparateur doré
        ctk.CTkFrame(self.parent, height=2,
                     fg_color=ACCENT_GOLD).pack(fill="x")

        # ── Barre de recherche ────────────────────────────────
        search_card = ctk.CTkFrame(self.parent, fg_color=BG_CARD,
                                   corner_radius=10)
        search_card.pack(pady=(15, 5), padx=25, fill="x")

        ctk.CTkLabel(search_card, text="🔍  Recherche",
            font=ctk.CTkFont(family="Georgia", size=12),
            text_color=ACCENT_GOLD).pack(side="left", padx=(15, 5), pady=10)

        self.entry_search = ctk.CTkEntry(search_card, width=280,
            placeholder_text="Nom, prénom ou email...",
            fg_color="#0f1e33", border_color=BORDER_BLUE,
            text_color=TEXT_WHITE, placeholder_text_color=TEXT_MUTED,
            corner_radius=8)
        self.entry_search.pack(side="left", padx=8, pady=10)
        self.entry_search.bind("<Return>", self.search_clients)

        ctk.CTkButton(search_card, text="Rechercher", width=110,
            fg_color=ACCENT_BLUE, hover_color="#2255a0",
            corner_radius=8, font=ctk.CTkFont(size=12),
            command=self.search_clients).pack(side="left", padx=5)

        ctk.CTkButton(search_card, text="✖  Effacer", width=90,
            fg_color="#1e2a3a", hover_color=BORDER_BLUE,
            corner_radius=8, font=ctk.CTkFont(size=12),
            command=lambda: [self.entry_search.delete(0, "end"),
                             self.load_clients()]
        ).pack(side="left", padx=5)

        # ── Formulaire ────────────────────────────────────────
        form_card = ctk.CTkFrame(self.parent, fg_color=BG_CARD,
                                  corner_radius=10)
        form_card.pack(padx=25, pady=5, fill="x")

        ctk.CTkLabel(form_card, text="INFORMATIONS CLIENT",
            font=ctk.CTkFont(family="Georgia", size=10, weight="bold"),
            text_color=TEXT_MUTED).grid(
            row=0, column=0, columnspan=6, padx=15, pady=(12, 4), sticky="w")

        fields = [
            ("Nom",    "entry_nom",    200),
            ("Prénom", "entry_prenom", 200),
            ("Email",  "entry_email",  240),
        ]
        for i, (label, attr, width) in enumerate(fields):
            ctk.CTkLabel(form_card, text=label,
                font=ctk.CTkFont(family="Georgia", size=11),
                text_color=TEXT_MUTED).grid(
                row=1, column=i * 2, padx=(15, 4), pady=(0, 12))
            entry = ctk.CTkEntry(form_card, width=width,
                fg_color="#0f1e33", border_color=BORDER_BLUE,
                text_color=TEXT_WHITE, corner_radius=8)
            entry.grid(row=1, column=i * 2 + 1, padx=(0, 15), pady=(0, 12))
            setattr(self, attr, entry)

        # ── Boutons actions ───────────────────────────────────
        btn_card = ctk.CTkFrame(self.parent, fg_color=BG_CARD,
                                corner_radius=10)
        btn_card.pack(padx=25, pady=5, fill="x")

        buttons = [
            ("➕  Ajouter",    self.add_client,    ACCENT_BLUE, "#2255a0"),
            ("✏️  Modifier",   self.edit_client,   "#1a5a2a",   "#226633"),
            ("🗑️  Supprimer",  self.delete_client, BTN_RED,     BTN_RED_HOV),
            ("🔄  Actualiser", self.clear_fields,  "#1e2a3a",   BORDER_BLUE),
            ("📄  Export PDF", self.export_pdf,    "#4a3000",   "#7a5000"),
        ]
        for i, (text, cmd, fg, hv) in enumerate(buttons):
            ctk.CTkButton(btn_card, text=text, width=130, height=36,
                fg_color=fg, hover_color=hv, corner_radius=8,
                font=ctk.CTkFont(family="Georgia", size=12),
                command=cmd).grid(row=0, column=i, padx=10, pady=12)

        # ── Tableau ───────────────────────────────────────────
        tree_card = ctk.CTkFrame(self.parent, fg_color=BG_CARD,
                                  corner_radius=10)
        tree_card.pack(padx=25, pady=(5, 20), fill="both", expand=True)

        ctk.CTkLabel(tree_card, text="LISTE DES CLIENTS",
            font=ctk.CTkFont(family="Georgia", size=10, weight="bold"),
            text_color=TEXT_MUTED).pack(anchor="w", padx=15, pady=(12, 0))

        ctk.CTkFrame(tree_card, height=1,
                     fg_color=BORDER_BLUE).pack(fill="x", padx=15, pady=(6, 0))

        inner = ctk.CTkFrame(tree_card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=10, pady=10)

        cols = ("ID", "Nom", "Prénom", "Email")
        self.tree = ttk.Treeview(inner, columns=cols,
                                  show="headings", style="LuxTree.Treeview")

        col_widths = {"ID": 60, "Nom": 180, "Prénom": 180, "Email": 280}
        for col in cols:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=col_widths[col], anchor="center")

        self.tree.tag_configure("odd",  background=ROW_ODD)
        self.tree.tag_configure("even", background=ROW_EVEN)

        sy = ttk.Scrollbar(inner, orient="vertical",
            command=self.tree.yview, style="LuxTree.Vertical.TScrollbar")
        sx = ttk.Scrollbar(inner, orient="horizontal",
            command=self.tree.xview, style="LuxTree.Horizontal.TScrollbar")
        self.tree.configure(yscrollcommand=sy.set, xscrollcommand=sx.set)
        sy.pack(side="right", fill="y")
        sx.pack(side="bottom", fill="x")
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.fill_form)

    # ── Données ───────────────────────────────────────────────
    def load_clients(self):
        self.tree.delete(*self.tree.get_children())
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT id, nom, prenom, email FROM Clients")
            for i, row in enumerate(cursor.fetchall()):
                tag = "odd" if i % 2 == 0 else "even"
                self.tree.insert("", "end", values=row, tags=(tag,))
        except Exception as e:
            msg.showerror("Erreur", str(e))
        finally:
            cursor.close(); conn.close()

    def search_clients(self, event=None):
        keyword = self.entry_search.get().strip()
        if not keyword:
            self.load_clients(); return
        self.tree.delete(*self.tree.get_children())
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute(
                """SELECT id, nom, prenom, email FROM Clients
                   WHERE nom LIKE %s OR prenom LIKE %s OR email LIKE %s""",
                (f"%{keyword}%", f"%{keyword}%", f"%{keyword}%"))
            for i, row in enumerate(cursor.fetchall()):
                tag = "odd" if i % 2 == 0 else "even"
                self.tree.insert("", "end", values=row, tags=(tag,))
        except Exception as e:
            msg.showerror("Erreur", str(e))
        finally:
            cursor.close(); conn.close()

    def fill_form(self, event=None):
        selected = self.tree.focus()
        if selected:
            values = self.tree.item(selected)["values"]
            for entry, val in zip(
                [self.entry_nom, self.entry_prenom, self.entry_email],
                [values[1], values[2], values[3]]
            ):
                entry.delete(0, "end")
                entry.insert(0, val)

    def clear_fields(self):
        self.tree.selection_remove(self.tree.selection())
        for e in [self.entry_nom, self.entry_prenom, self.entry_email]:
            e.delete(0, "end")

    def is_valid_email(self, email):
        return re.match(r"^[\w\.-]+@[\w\.-]+\.\w+$", email)

    def add_client(self):
        nom    = self.entry_nom.get().strip()
        prenom = self.entry_prenom.get().strip()
        email  = self.entry_email.get().strip()
        if not all([nom, prenom, email]):
            msg.showerror("Erreur", "Remplir tous les champs"); return
        if not self.is_valid_email(email):
            msg.showerror("Erreur", "Email invalide"); return
        try:
            conn = get_connection(); cursor = conn.cursor()
            cursor.execute("SELECT * FROM Clients WHERE email=%s", (email,))
            if cursor.fetchone():
                msg.showerror("Erreur", "Email existe déjà"); return
            cursor.execute(
                "INSERT INTO Clients (nom, prenom, email) VALUES (%s,%s,%s)",
                (nom, prenom, email))
            conn.commit()
            self.load_clients(); self.clear_fields()
            msg.showinfo("Succès", "✅ Client ajouté !")
        except Exception as e:
            msg.showerror("Erreur", str(e))
        finally:
            cursor.close(); conn.close()

    def edit_client(self):
        selected = self.tree.focus()
        if not selected:
            msg.showerror("Erreur", "Sélectionnez un client"); return
        client_id = self.tree.item(selected)["values"][0]
        nom    = self.entry_nom.get().strip()
        prenom = self.entry_prenom.get().strip()
        email  = self.entry_email.get().strip()
        if not self.is_valid_email(email):
            msg.showerror("Erreur", "Email invalide"); return
        try:
            conn = get_connection(); cursor = conn.cursor()
            cursor.execute(
                "SELECT id FROM Clients WHERE email=%s AND id!=%s",
                (email, client_id))
            if cursor.fetchone():
                msg.showerror("Erreur", "Email déjà utilisé"); return
            cursor.execute(
                "UPDATE Clients SET nom=%s, prenom=%s, email=%s WHERE id=%s",
                (nom, prenom, email, client_id))
            conn.commit()
            self.load_clients(); self.clear_fields()
            msg.showinfo("Succès", "✅ Client modifié !")
        except Exception as e:
            msg.showerror("Erreur", str(e))
        finally:
            cursor.close(); conn.close()

    def delete_client(self):
        selected = self.tree.focus()
        if not selected:
            msg.showerror("Erreur", "Sélectionner un client"); return
        if not msg.askyesno("Confirmation", "Supprimer ce client ?"):
            return
        try:
            conn = get_connection(); cursor = conn.cursor()
            cursor.execute("DELETE FROM Clients WHERE id=%s",
                           (self.tree.item(selected)["values"][0],))
            conn.commit(); self.load_clients()
            msg.showinfo("Succès", "✅ Client supprimé !")
        except Exception as e:
            msg.showerror("Erreur", str(e))
        finally:
            cursor.close(); conn.close()

    # ── Export PDF ────────────────────────────────────────────
    def export_pdf(self):
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.lib import colors
            from reportlab.lib.units import cm
            from reportlab.platypus import (SimpleDocTemplate, Table,
                TableStyle, Paragraph, Spacer, Image as RLImage)
            from reportlab.lib.styles import ParagraphStyle
            from reportlab.lib.enums import TA_CENTER
            from reportlab.platypus import HRFlowable
            import datetime
            from tkinter import filedialog

            # ── Demander l'emplacement de sauvegarde ──────────
            filename = filedialog.asksaveasfilename(
                title="Enregistrer le PDF",
                defaultextension=".pdf",
                initialfile="clients_luxstay.pdf",
                filetypes=[("Fichiers PDF", "*.pdf"),
                           ("Tous les fichiers", "*.*")]
            )
            if not filename:   # L'utilisateur a annulé
                return
            # ──────────────────────────────────────────────────

            doc = SimpleDocTemplate(filename, pagesize=A4,
                leftMargin=2*cm, rightMargin=2*cm,
                topMargin=1.5*cm, bottomMargin=1.5*cm)

            gold  = colors.HexColor("#c9a84c")
            navy  = colors.HexColor("#0a1628")
            muted = colors.HexColor("#5a7a9a")
            row_a = colors.HexColor("#0f1e33")
            row_b = colors.HexColor("#0a1628")
            white = colors.white

            title_style = ParagraphStyle("T", fontName="Times-Bold",
                fontSize=22, textColor=gold, alignment=TA_CENTER, spaceAfter=2)
            sub_style   = ParagraphStyle("S", fontName="Times-Italic",
                fontSize=11, textColor=muted, alignment=TA_CENTER, spaceAfter=4)
            date_style  = ParagraphStyle("D", fontName="Times-Roman",
                fontSize=9, textColor=muted, alignment=TA_CENTER, spaceAfter=12)
            foot_style  = ParagraphStyle("F", fontName="Times-Italic",
                fontSize=8, textColor=muted, alignment=TA_CENTER)

            story = []

            logo_path = os.path.join(BASE_DIR, "pic", "logo.png")
            if os.path.exists(logo_path):
                logo = RLImage(logo_path, width=3*cm, height=3*cm)
                logo.hAlign = "CENTER"
                story.append(logo)
                story.append(Spacer(1, 0.3*cm))

            story.append(Paragraph("Rapport — Gestion des Clients", sub_style))
            story.append(Paragraph(
                f"Généré le {datetime.datetime.now().strftime('%d/%m/%Y à %H:%M')}",
                date_style))
            story.append(HRFlowable(width="100%", thickness=1.5,
                color=gold, spaceAfter=14))

            data = [["ID", "Nom", "Prénom", "Email"]]
            for row_id in self.tree.get_children():
                data.append(list(self.tree.item(row_id)["values"]))

            col_widths_pdf = [1.5*cm, 4*cm, 4*cm, 7.5*cm]
            table = Table(data, colWidths=col_widths_pdf, repeatRows=1)

            ts = TableStyle([
                ("BACKGROUND",    (0, 0), (-1, 0), navy),
                ("TEXTCOLOR",     (0, 0), (-1, 0), gold),
                ("FONTNAME",      (0, 0), (-1, 0), "Times-Bold"),
                ("FONTSIZE",      (0, 0), (-1, 0), 11),
                ("ALIGN",         (0, 0), (-1, 0), "CENTER"),
                ("TOPPADDING",    (0, 0), (-1, 0), 10),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 10),
                ("FONTNAME",      (0, 1), (-1, -1), "Times-Roman"),
                ("FONTSIZE",      (0, 1), (-1, -1), 10),
                ("ALIGN",         (0, 1), (-1, -1), "CENTER"),
                ("TOPPADDING",    (0, 1), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 1), (-1, -1), 8),
                ("LINEBELOW",     (0, 0), (-1, 0), 1.5, gold),
                ("LINEBELOW",     (0, 1), (-1, -1), 0.3, muted),
                ("GRID",          (0, 0), (-1, -1), 0.3, muted),
                ("BOX",           (0, 0), (-1, -1), 1.5, gold),
            ])
            for i in range(1, len(data)):
                bg = row_a if i % 2 == 1 else row_b
                ts.add("BACKGROUND", (0, i), (-1, i), bg)
                ts.add("TEXTCOLOR",  (0, i), (-1, i), white)
            table.setStyle(ts)
            story.append(table)

            story.append(Spacer(1, 1*cm))
            story.append(HRFlowable(width="100%", thickness=0.5,
                color=muted, spaceAfter=6))
            story.append(Paragraph(
                f"LuxStay — Le Luxe à Chaque Nuit  •  {len(data)-1} client(s)",
                foot_style))

            doc.build(story)
            msg.showinfo("Export PDF",
                f"✅ PDF exporté avec succès !\n📄 Fichier : {filename}")
        except Exception as e:
            msg.showerror("Erreur PDF", str(e))