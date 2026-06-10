# views/chambres.py
import os
import customtkinter as ctk
from tkinter import ttk
import tkinter.messagebox as msg
from db import get_connection
from PIL import Image

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ── Palette LuxStay ────────────────────────────────────────────
BG_MAIN      = "#0f1623"
BG_CARD      = "#0a1628"
BG_SIDEBAR   = "#0a1628"
ACCENT_GOLD  = "#c9a84c"
ACCENT_BLUE  = "#1a4a8a"
BORDER_BLUE  = "#1e3a5f"
TEXT_WHITE   = "#ffffff"
TEXT_MUTED   = "#8a9bb0"
BTN_RED      = "#3a0f0f"
BTN_RED_HOV  = "#6b1a1a"
ROW_ODD      = "#0f1e33"
ROW_EVEN     = "#0a1628"
ROW_SEL      = "#1a4a8a"

TYPE_OPTIONS   = ["Single", "Double"]
VUE_OPTIONS    = ["Mer", "Piscine", "Jardin"]
STATUT_OPTIONS = ["Disponible", "Occupée", "En maintenance"]


class ChambresWindow:
    def __init__(self, parent):
        self.parent = parent
        self.selected_id = None
        self._style_tree()
        self.build_ui()
        self.load_data()

    # ── Style Treeview ────────────────────────────────────────
    def _style_tree(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("LuxTree.Treeview",
            background=ROW_ODD,
            foreground=TEXT_WHITE,
            fieldbackground=ROW_ODD,
            rowheight=34,
            font=("Georgia", 11),
            borderwidth=0,
        )
        style.configure("LuxTree.Treeview.Heading",
            background=BG_CARD,
            foreground=ACCENT_GOLD,
            font=("Georgia", 11, "bold"),
            relief="flat",
            borderwidth=0,
        )
        style.map("LuxTree.Treeview",
            background=[("selected", ROW_SEL)],
            foreground=[("selected", TEXT_WHITE)],
        )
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

        ctk.CTkLabel(title_box, text="Gestion des Chambres",
            font=ctk.CTkFont(family="Georgia", size=26, weight="bold"),
            text_color=ACCENT_GOLD).pack()
        ctk.CTkLabel(title_box, text="LuxStay — Inventaire & Disponibilités",
            font=ctk.CTkFont(family="Georgia", size=12, slant="italic"),
            text_color=TEXT_MUTED).pack()

        ctk.CTkFrame(self.parent, height=2,
                     fg_color=ACCENT_GOLD).pack(fill="x")

        # ── Barre de recherche ────────────────────────────────
        search_card = ctk.CTkFrame(self.parent, fg_color=BG_CARD,
                                   corner_radius=10)
        search_card.pack(pady=(15, 5), padx=25, fill="x")

        ctk.CTkLabel(search_card,
            text="🔍  Recherche",
            font=ctk.CTkFont(family="Georgia", size=12),
            text_color=ACCENT_GOLD).pack(side="left", padx=(15, 5), pady=10)

        self.entry_search = ctk.CTkEntry(
            search_card, width=260,
            placeholder_text="Numéro, type, vue ou statut...",
            fg_color="#0f1e33", border_color=BORDER_BLUE,
            text_color=TEXT_WHITE, placeholder_text_color=TEXT_MUTED,
            corner_radius=8)
        self.entry_search.pack(side="left", padx=8, pady=10)

        ctk.CTkButton(search_card, text="Rechercher", width=110,
            fg_color=ACCENT_BLUE, hover_color="#2255a0",
            corner_radius=8, font=ctk.CTkFont(size=12),
            command=self.search).pack(side="left", padx=5)

        ctk.CTkButton(search_card, text="✖  Effacer", width=90,
            fg_color="#1e2a3a", hover_color=BORDER_BLUE,
            corner_radius=8, font=ctk.CTkFont(size=12),
            command=lambda: [self.entry_search.delete(0, "end"),
                             self.load_data()]
        ).pack(side="left", padx=5)

        # ── Formulaire ────────────────────────────────────────
        form_card = ctk.CTkFrame(self.parent, fg_color=BG_CARD,
                                  corner_radius=10)
        form_card.pack(padx=25, pady=5, fill="x")

        ctk.CTkLabel(form_card,
            text="DÉTAILS DE LA CHAMBRE",
            font=ctk.CTkFont(family="Georgia", size=10, weight="bold"),
            text_color=TEXT_MUTED).grid(
            row=0, column=0, columnspan=12, padx=15, pady=(12, 4), sticky="w")

        # ── Row 1 : Numéro + Prix ─────────────────────────────
        ctk.CTkLabel(form_card, text="Numéro",
            font=ctk.CTkFont(family="Georgia", size=11),
            text_color=TEXT_MUTED).grid(
            row=1, column=0, padx=(15, 4), pady=(0, 12), sticky="e")
        self.entry_numero = ctk.CTkEntry(form_card, width=120,
            fg_color="#0f1e33", border_color=BORDER_BLUE,
            text_color=TEXT_WHITE, corner_radius=8)
        self.entry_numero.grid(row=1, column=1, padx=(0, 15), pady=(0, 12))

        ctk.CTkLabel(form_card, text="Prix (DT)",
            font=ctk.CTkFont(family="Georgia", size=11),
            text_color=TEXT_MUTED).grid(
            row=1, column=2, padx=(15, 4), pady=(0, 12), sticky="e")
        self.entry_prix = ctk.CTkEntry(form_card, width=100,
            fg_color="#0f1e33", border_color=BORDER_BLUE,
            text_color=TEXT_WHITE, corner_radius=8)
        self.entry_prix.grid(row=1, column=3, padx=(0, 15), pady=(0, 12))

        # ── Row 2 : Type + Vue + Statut (dropdowns) ───────────
        ctk.CTkLabel(form_card, text="Type",
            font=ctk.CTkFont(family="Georgia", size=11),
            text_color=TEXT_MUTED).grid(
            row=2, column=0, padx=(15, 4), pady=(0, 14), sticky="e")
        self.combo_type = ctk.CTkComboBox(
            form_card, values=TYPE_OPTIONS, width=130,
            fg_color="#0f1e33", border_color=BORDER_BLUE,
            button_color=ACCENT_BLUE, button_hover_color="#2255a0",
            text_color=TEXT_WHITE, dropdown_fg_color="#0f1e33",
            dropdown_text_color=TEXT_WHITE,
            dropdown_hover_color=ACCENT_BLUE,
            corner_radius=8, state="readonly")
        self.combo_type.set(TYPE_OPTIONS[0])
        self.combo_type.grid(row=2, column=1, padx=(0, 15), pady=(0, 14))

        ctk.CTkLabel(form_card, text="Vue",
            font=ctk.CTkFont(family="Georgia", size=11),
            text_color=TEXT_MUTED).grid(
            row=2, column=2, padx=(15, 4), pady=(0, 14), sticky="e")
        self.combo_vue = ctk.CTkComboBox(
            form_card, values=VUE_OPTIONS, width=130,
            fg_color="#0f1e33", border_color=BORDER_BLUE,
            button_color=ACCENT_BLUE, button_hover_color="#2255a0",
            text_color=TEXT_WHITE, dropdown_fg_color="#0f1e33",
            dropdown_text_color=TEXT_WHITE,
            dropdown_hover_color=ACCENT_BLUE,
            corner_radius=8, state="readonly")
        self.combo_vue.set(VUE_OPTIONS[0])
        self.combo_vue.grid(row=2, column=3, padx=(0, 15), pady=(0, 14))

        ctk.CTkLabel(form_card, text="Statut",
            font=ctk.CTkFont(family="Georgia", size=11),
            text_color=TEXT_MUTED).grid(
            row=2, column=4, padx=(15, 4), pady=(0, 14), sticky="e")
        self.combo_statut = ctk.CTkComboBox(
            form_card, values=STATUT_OPTIONS, width=160,
            fg_color="#0f1e33", border_color=BORDER_BLUE,
            button_color=ACCENT_BLUE, button_hover_color="#2255a0",
            text_color=TEXT_WHITE, dropdown_fg_color="#0f1e33",
            dropdown_text_color=TEXT_WHITE,
            dropdown_hover_color=ACCENT_BLUE,
            corner_radius=8, state="readonly")
        self.combo_statut.set(STATUT_OPTIONS[0])
        self.combo_statut.grid(row=2, column=5, padx=(0, 15), pady=(0, 14))

        # ── Boutons actions ───────────────────────────────────
        btn_card = ctk.CTkFrame(self.parent, fg_color=BG_CARD,
                                corner_radius=10)
        btn_card.pack(padx=25, pady=5, fill="x")

        buttons = [
            ("➕  Ajouter",    self.ajouter,    ACCENT_BLUE,  "#2255a0"),
            ("✏️  Modifier",   self.modifier,   "#1a5a2a",    "#226633"),
            ("🗑️  Supprimer",  self.supprimer,  BTN_RED,      BTN_RED_HOV),
            ("🔄  Actualiser", self.load_data,  "#1e2a3a",    BORDER_BLUE),
            ("📄  Export PDF", self.export_pdf, "#4a3000",    "#7a5000"),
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

        ctk.CTkLabel(tree_card,
            text="LISTE DES CHAMBRES",
            font=ctk.CTkFont(family="Georgia", size=10, weight="bold"),
            text_color=TEXT_MUTED).pack(anchor="w", padx=15, pady=(12, 0))

        ctk.CTkFrame(tree_card, height=1,
                     fg_color=BORDER_BLUE).pack(fill="x", padx=15, pady=(6, 0))

        inner = ctk.CTkFrame(tree_card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=10, pady=10)

        cols = ("ID", "Numéro", "Type", "Vue", "Statut", "Prix (DT)")
        self.tree = ttk.Treeview(inner, columns=cols,
                                  show="headings", style="LuxTree.Treeview")

        col_widths = {
            "ID": 55,
            "Numéro": 90,
            "Type": 100,
            "Vue": 110,
            "Statut": 140,
            "Prix (DT)": 110,
        }
        for col in cols:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=col_widths[col], anchor="center")

        self.tree.tag_configure("odd",  background=ROW_ODD)
        self.tree.tag_configure("even", background=ROW_EVEN)

        # colour-coded statut tags
        self.tree.tag_configure("disponible",  foreground="#4caf50")
        self.tree.tag_configure("occupee",     foreground="#e57373")
        self.tree.tag_configure("maintenance", foreground="#ffb74d")

        sy = ttk.Scrollbar(inner, orient="vertical",
            command=self.tree.yview,
            style="LuxTree.Vertical.TScrollbar")
        sx = ttk.Scrollbar(inner, orient="horizontal",
            command=self.tree.xview,
            style="LuxTree.Horizontal.TScrollbar")
        self.tree.configure(yscrollcommand=sy.set, xscrollcommand=sx.set)
        sy.pack(side="right", fill="y")
        sx.pack(side="bottom", fill="x")
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

    # ── helper : statut → tag ─────────────────────────────────
    @staticmethod
    def _statut_tag(statut: str) -> str:
        s = statut.lower()
        if "disponible" in s:
            return "disponible"
        if "occup" in s:
            return "occupee"
        return "maintenance"

    # ── Données ───────────────────────────────────────────────
    def load_data(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, numero, type, vue, statut, prix FROM chambres")
            for i, row in enumerate(cursor.fetchall()):
                base_tag = "odd" if i % 2 == 0 else "even"
                statut_tag = self._statut_tag(str(row[4]))
                self.tree.insert("", "end", values=row,
                                 tags=(base_tag, statut_tag))
        except Exception as e:
            msg.showerror("Erreur", str(e))
        finally:
            cursor.close(); conn.close()

    def search(self):
        keyword = self.entry_search.get().strip()
        if not keyword:
            self.load_data(); return
        for row in self.tree.get_children():
            self.tree.delete(row)
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, numero, type, vue, statut, prix FROM chambres "
                "WHERE numero LIKE %s OR type LIKE %s "
                "   OR vue LIKE %s OR statut LIKE %s",
                (f"%{keyword}%",) * 4)
            for i, row in enumerate(cursor.fetchall()):
                base_tag = "odd" if i % 2 == 0 else "even"
                statut_tag = self._statut_tag(str(row[4]))
                self.tree.insert("", "end", values=row,
                                 tags=(base_tag, statut_tag))
        except Exception as e:
            msg.showerror("Erreur", str(e))
        finally:
            cursor.close(); conn.close()

    def on_select(self, event):
        selected = self.tree.focus()
        if not selected:
            return
        values = self.tree.item(selected, "values")
        # values: (id, numero, type, vue, statut, prix)
        self.selected_id = values[0]

        self.entry_numero.delete(0, "end")
        self.entry_numero.insert(0, values[1])

        self.combo_type.set(values[2] if values[2] in TYPE_OPTIONS
                            else TYPE_OPTIONS[0])
        self.combo_vue.set(values[3] if values[3] in VUE_OPTIONS
                           else VUE_OPTIONS[0])
        self.combo_statut.set(values[4] if values[4] in STATUT_OPTIONS
                              else STATUT_OPTIONS[0])

        self.entry_prix.delete(0, "end")
        self.entry_prix.insert(0, values[5])

    def ajouter(self):
        numero = self.entry_numero.get().strip()
        type_  = self.combo_type.get()
        vue    = self.combo_vue.get()
        statut = self.combo_statut.get()
        prix   = self.entry_prix.get().strip()

        if not all([numero, type_, vue, statut, prix]):
            msg.showwarning("Attention", "Remplissez tous les champs !")
            return
        try:
            prix_float = float(prix)
        except ValueError:
            msg.showerror("Erreur", "Le prix doit être un nombre !")
            return
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO chambres (numero, type, vue, statut, prix) "
                "VALUES (%s, %s, %s, %s, %s)",
                (numero, type_, vue, statut, prix_float))
            conn.commit()
            msg.showinfo("Succès", "✅ Chambre ajoutée avec succès !")
            self.load_data()
        except Exception as e:
            msg.showerror("Erreur", str(e))
        finally:
            cursor.close(); conn.close()

    def modifier(self):
        if not self.selected_id:
            msg.showwarning("Attention", "Sélectionnez une chambre !")
            return
        numero = self.entry_numero.get().strip()
        type_  = self.combo_type.get()
        vue    = self.combo_vue.get()
        statut = self.combo_statut.get()
        prix   = self.entry_prix.get().strip()

        try:
            prix_float = float(prix)
        except ValueError:
            msg.showerror("Erreur", "Le prix doit être un nombre !")
            return
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE chambres "
                "SET numero=%s, type=%s, vue=%s, statut=%s, prix=%s "
                "WHERE id=%s",
                (numero, type_, vue, statut, prix_float, self.selected_id))
            conn.commit()
            msg.showinfo("Succès", "✅ Chambre modifiée avec succès !")
            self.load_data()
        except Exception as e:
            msg.showerror("Erreur", str(e))
        finally:
            cursor.close(); conn.close()

    def supprimer(self):
        if not self.selected_id:
            msg.showwarning("Attention", "Sélectionnez une chambre !")
            return
        if msg.askyesno("Confirmation", "Supprimer cette chambre ?"):
            try:
                conn = get_connection()
                cursor = conn.cursor()
                cursor.execute("DELETE FROM chambres WHERE id=%s",
                               (self.selected_id,))
                conn.commit()
                msg.showinfo("Succès", "✅ Chambre supprimée !")
                self.load_data()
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
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.enums import TA_CENTER
            from reportlab.platypus import HRFlowable
            import datetime
            from tkinter import filedialog

            # ── Demander l'emplacement de sauvegarde ──────────
            filename = filedialog.asksaveasfilename(
                title="Enregistrer le rapport PDF",
                defaultextension=".pdf",
                initialfile="chambres_luxstay.pdf",
                filetypes=[("Fichiers PDF", "*.pdf"),
                           ("Tous les fichiers", "*.*")]
            )
            if not filename:   # L'utilisateur a annulé
                return
        

            doc = SimpleDocTemplate(filename, pagesize=A4,
                leftMargin=2*cm, rightMargin=2*cm,
                topMargin=1.5*cm, bottomMargin=1.5*cm)

            gold   = colors.HexColor("#c9a84c")
            navy   = colors.HexColor("#0a1628")
            muted  = colors.HexColor("#5a7a9a")
            row_a  = colors.HexColor("#0f1e33")
            row_b  = colors.HexColor("#0a1628")
            white  = colors.white
            green  = colors.HexColor("#4caf50")
            red    = colors.HexColor("#e57373")
            orange = colors.HexColor("#ffb74d")

            title_style = ParagraphStyle("Title",
                fontName="Times-Bold", fontSize=22,
                textColor=gold, alignment=TA_CENTER, spaceAfter=2)
            sub_style = ParagraphStyle("Sub",
                fontName="Times-Italic", fontSize=11,
                textColor=muted, alignment=TA_CENTER, spaceAfter=4)
            date_style = ParagraphStyle("Date",
                fontName="Times-Roman", fontSize=9,
                textColor=muted, alignment=TA_CENTER, spaceAfter=12)
            footer_style = ParagraphStyle("Footer",
                fontName="Times-Italic", fontSize=8,
                textColor=muted, alignment=TA_CENTER)

            story = []

            logo_path = os.path.join(BASE_DIR, "pic", "logo.png")
            if os.path.exists(logo_path):
                logo = RLImage(logo_path, width=3*cm, height=3*cm)
                logo.hAlign = "CENTER"
                story.append(logo)
                story.append(Spacer(1, 0.3*cm))

            story.append(Paragraph("Rapport — Gestion des Chambres", sub_style))
            story.append(Paragraph(
                f"Généré le {datetime.datetime.now().strftime('%d/%m/%Y à %H:%M')}",
                date_style))
            story.append(HRFlowable(width="100%", thickness=1.5,
                color=gold, spaceAfter=14))

            data = [["ID", "Numéro", "Type", "Vue", "Statut", "Prix (DT)"]]
            for row_id in self.tree.get_children():
                data.append(list(self.tree.item(row_id)["values"]))

            col_widths_pdf = [1.5*cm, 2*cm, 2.5*cm, 2.5*cm, 4*cm, 3*cm]
            table = Table(data, colWidths=col_widths_pdf, repeatRows=1)

            ts = TableStyle([
                ("BACKGROUND",    (0, 0), (-1, 0), navy),
                ("TEXTCOLOR",     (0, 0), (-1, 0), gold),
                ("FONTNAME",      (0, 0), (-1, 0), "Times-Bold"),
                ("FONTSIZE",      (0, 0), (-1, 0), 11),
                ("ALIGN",         (0, 0), (-1, -1), "CENTER"),
                ("VALIGN",        (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING",    (0, 0), (-1, 0), 10),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 10),
                ("FONTNAME",      (0, 1), (-1, -1), "Times-Roman"),
                ("FONTSIZE",      (0, 1), (-1, -1), 10),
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
                # colour-code the Statut column (index 4)
                statut_val = str(data[i][4]).lower()
                if "disponible" in statut_val:
                    ts.add("TEXTCOLOR", (4, i), (4, i), green)
                elif "occup" in statut_val:
                    ts.add("TEXTCOLOR", (4, i), (4, i), red)
                else:
                    ts.add("TEXTCOLOR", (4, i), (4, i), orange)

            table.setStyle(ts)
            story.append(table)

            story.append(Spacer(1, 1*cm))
            story.append(HRFlowable(width="100%", thickness=0.5,
                color=muted, spaceAfter=6))
            story.append(Paragraph(
                f"LuxStay — Le Luxe à Chaque Nuit  •  {len(data)-1} chambre(s)",
                footer_style))

            doc.build(story)
            msg.showinfo("Export PDF",
                f"✅ PDF exporté avec succès !\n📄 Fichier : {filename}")

        except Exception as e:
            msg.showerror("Erreur PDF", str(e))