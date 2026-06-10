import os
import calendar
import datetime
import tkinter as tk
from tkinter import filedialog
import customtkinter as ctk
from tkinter import ttk
import tkinter.messagebox as msg
from db import get_connection

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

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

class DatePickerButton(ctk.CTkFrame):
    """Bouton + popup calendrier au style LuxStay."""

    CAL_BG      = "#0a1628"
    CAL_HEADER  = "#061020"
    CAL_SEL     = "#1a4a8a"
    CAL_TODAY   = "#c9a84c"
    CAL_HOVER   = "#1e3a5f"
    CAL_TEXT    = "#ffffff"
    CAL_MUTED   = "#8a9bb0"
    CAL_BORDER  = "#1e3a5f"

    DAYS_FR   = ["Lun", "Mar", "Mer", "Jeu", "Ven", "Sam", "Dim"]
    MONTHS_FR = [
        "", "Janvier", "Février", "Mars", "Avril", "Mai", "Juin",
        "Juillet", "Août", "Septembre", "Octobre", "Novembre", "Décembre"
    ]

    def __init__(self, master, width=160, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        today = datetime.date.today()
        self._year  = today.year
        self._month = today.month
        self._selected: datetime.date | None = None
        self._popup = None

        self._btn = ctk.CTkButton(
            self, text="📅  Choisir une date", width=width, height=34,
            fg_color="#0f1e33", border_color=BORDER_BLUE, border_width=1,
            text_color=TEXT_MUTED, hover_color="#1e3a5f", corner_radius=8,
            font=ctk.CTkFont(family="Georgia", size=11),
            command=self._toggle_popup
        )
        self._btn.pack()

    # ── API publique (compatible avec CTkEntry) ────────────────────
    def get(self) -> str:
        return self._selected.strftime("%Y-%m-%d") if self._selected else ""

    def set_date(self, value: str):
        try:
            self._selected = datetime.date.fromisoformat(str(value))
            self._update_btn_text()
        except (ValueError, TypeError):
            self._selected = None
            self._btn.configure(text="📅  Choisir une date",
                                text_color=TEXT_MUTED)

    def delete(self, *_):
        self._selected = None
        self._btn.configure(text="📅  Choisir une date",
                            text_color=TEXT_MUTED)

    def insert(self, _, value: str):
        self.set_date(value)

    # ── Interne ───────────────────────────────────────────────────
    def _update_btn_text(self):
        if self._selected:
            self._btn.configure(
                text=f"📅  {self._selected.strftime('%d/%m/%Y')}",
                text_color=ACCENT_GOLD
            )

    def _toggle_popup(self):
        if self._popup and self._popup.winfo_exists():
            self._popup.destroy()
            self._popup = None
            return
        self._open_popup()

    def _open_popup(self):
        if self._selected:
            self._year  = self._selected.year
            self._month = self._selected.month
        else:
            today = datetime.date.today()
            self._year  = today.year
            self._month = today.month

        popup = ctk.CTkToplevel()
        popup.withdraw()
        popup.overrideredirect(True)
        popup.configure(fg_color=self.CAL_BG)
        popup.attributes("-topmost", True)
        self._popup = popup

        popup.bind("<FocusOut>", lambda e: self._close_popup_if_outside(e))

        self._cal_frame = ctk.CTkFrame(popup, fg_color=self.CAL_BG,
                                        corner_radius=10,
                                        border_width=1,
                                        border_color=self.CAL_BORDER)
        self._cal_frame.pack(padx=0, pady=0)
        self._build_calendar(self._cal_frame)

        popup.update_idletasks()

        bx = self._btn.winfo_rootx()
        by = self._btn.winfo_rooty() + self._btn.winfo_height() + 4
        sw = popup.winfo_screenwidth()
        pw = popup.winfo_reqwidth()
        if bx + pw > sw - 10:
            bx = sw - pw - 10
        popup.geometry(f"+{bx}+{by}")
        popup.deiconify()
        popup.focus_set()

    def _close_popup_if_outside(self, event):
        try:
            if self._popup and self._popup.winfo_exists():
                x, y = event.widget.winfo_rootx(), event.widget.winfo_rooty()
                px, py = self._popup.winfo_rootx(), self._popup.winfo_rooty()
                pw, ph = self._popup.winfo_width(), self._popup.winfo_height()
                if not (px <= x <= px + pw and py <= y <= py + ph):
                    self._popup.destroy()
                    self._popup = None
        except Exception:
            pass

    def _build_calendar(self, parent):
        for widget in parent.winfo_children():
            widget.destroy()

        today = datetime.date.today()

        # ── En-tête mois/année ──────────────────────────────────
        header = ctk.CTkFrame(parent, fg_color=self.CAL_HEADER,
                               corner_radius=0)
        header.pack(fill="x")

        ctk.CTkButton(header, text="◀", width=32, height=32,
            fg_color=self.CAL_HEADER, hover_color=self.CAL_HOVER,
            text_color=ACCENT_GOLD, corner_radius=6,
            font=ctk.CTkFont(size=14),
            command=self._prev_month).pack(side="left", padx=(6, 0), pady=6)

        ctk.CTkLabel(
            header,
            text=f"{self.MONTHS_FR[self._month]}  {self._year}",
            font=ctk.CTkFont(family="Georgia", size=12, weight="bold"),
            text_color=ACCENT_GOLD
        ).pack(side="left", expand=True)

        ctk.CTkButton(header, text="▶", width=32, height=32,
            fg_color=self.CAL_HEADER, hover_color=self.CAL_HOVER,
            text_color=ACCENT_GOLD, corner_radius=6,
            font=ctk.CTkFont(size=14),
            command=self._next_month).pack(side="right", padx=(0, 6), pady=6)

        # ── Séparateur ──────────────────────────────────────────
        ctk.CTkFrame(parent, height=1,
                     fg_color=ACCENT_GOLD).pack(fill="x", padx=8, pady=(0, 4))

        # ── Noms des jours ──────────────────────────────────────
        days_row = ctk.CTkFrame(parent, fg_color="transparent")
        days_row.pack(padx=8)
        for d in self.DAYS_FR:
            color = ACCENT_GOLD if d in ("Sam", "Dim") else self.CAL_MUTED
            ctk.CTkLabel(days_row, text=d, width=36, height=22,
                font=ctk.CTkFont(family="Georgia", size=10, weight="bold"),
                text_color=color).pack(side="left")

        # ── Grille des jours ────────────────────────────────────
        cal_grid = ctk.CTkFrame(parent, fg_color="transparent")
        cal_grid.pack(padx=8, pady=(0, 8))

        first_weekday   = datetime.date(self._year, self._month, 1).weekday()
        days_in_month   = calendar.monthrange(self._year, self._month)[1]

        col, row = first_weekday, 0
        for day in range(1, days_in_month + 1):
            d = datetime.date(self._year, self._month, day)
            is_today    = (d == today)
            is_selected = (d == self._selected)
            is_weekend  = col >= 5

            if is_selected:
                bg = self.CAL_SEL; fg_txt = TEXT_WHITE; relief = "solid"; bd = 1; hl = ACCENT_BLUE
            elif is_today:
                bg = self.CAL_BG; fg_txt = ACCENT_GOLD; relief = "solid"; bd = 1; hl = ACCENT_GOLD
            else:
                bg = self.CAL_BG
                fg_txt = ACCENT_GOLD if is_weekend else TEXT_WHITE
                relief = "flat"; bd = 0; hl = self.CAL_BG

            tk.Button(
                cal_grid, text=str(day), width=2, height=1,
                bg=bg, fg=fg_txt, activebackground=self.CAL_HOVER,
                activeforeground=TEXT_WHITE,
                relief=relief, bd=bd,
                highlightbackground=hl, highlightcolor=hl,
                highlightthickness=bd,
                font=("Georgia", 10, "bold" if (is_today or is_selected) else "normal"),
                cursor="hand2",
                command=lambda d=d: self._select_date(d)
            ).grid(row=row, column=col, padx=1, pady=1, ipadx=4, ipady=3)

            col += 1
            if col == 7:
                col = 0; row += 1

        # ── Bouton "Aujourd'hui" ────────────────────────────────
        ctk.CTkFrame(parent, height=1,
                     fg_color=BORDER_BLUE).pack(fill="x", padx=8, pady=(2, 4))
        ctk.CTkButton(parent, text="Aujourd'hui", height=28,
            fg_color=self.CAL_BG, hover_color=self.CAL_HOVER,
            text_color=ACCENT_GOLD, corner_radius=6,
            font=ctk.CTkFont(family="Georgia", size=10),
            command=lambda: self._select_date(today)
        ).pack(pady=(0, 6))

    def _prev_month(self):
        if self._month == 1:
            self._month = 12; self._year -= 1
        else:
            self._month -= 1
        self._build_calendar(self._cal_frame)

    def _next_month(self):
        if self._month == 12:
            self._month = 1; self._year += 1
        else:
            self._month += 1
        self._build_calendar(self._cal_frame)

    def _select_date(self, date: datetime.date):
        self._selected = date
        self._update_btn_text()
        if self._popup and self._popup.winfo_exists():
            self._popup.destroy()
            self._popup = None


# ═══════════════════════════════════════════════════════════════════
#  Fenêtre principale
# ═══════════════════════════════════════════════════════════════════
class FacturesWindow:
    def __init__(self, parent):
        self.parent = parent
        self.selected_id = None
        self._style_tree()
        self.build_ui()
        self.load_data()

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

    def build_ui(self):
        self.parent.configure(fg_color=BG_MAIN)

        # ── En-tête ───────────────────────────────────────────
        header = ctk.CTkFrame(self.parent, fg_color=BG_CARD,
                              corner_radius=0, height=110)
        header.pack(fill="x")
        header.pack_propagate(False)

        title_box = ctk.CTkFrame(header, fg_color="transparent")
        title_box.place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(title_box, text="Gestion des Factures",
            font=ctk.CTkFont(family="Georgia", size=26, weight="bold"),
            text_color=ACCENT_GOLD).pack()
        ctk.CTkLabel(title_box, text="LuxStay — Facturation & Paiements",
            font=ctk.CTkFont(family="Georgia", size=12, slant="italic"),
            text_color=TEXT_MUTED).pack()

        ctk.CTkFrame(self.parent, height=2,
                     fg_color=ACCENT_GOLD).pack(fill="x")

        # ── Formulaire ────────────────────────────────────────
        form_card = ctk.CTkFrame(self.parent, fg_color=BG_CARD,
                                  corner_radius=10)
        form_card.pack(padx=25, pady=(15, 5), fill="x")

        ctk.CTkLabel(form_card, text="DÉTAILS DE LA FACTURE",
            font=ctk.CTkFont(family="Georgia", size=10, weight="bold"),
            text_color=TEXT_MUTED).grid(
            row=0, column=0, columnspan=8, padx=15, pady=(12, 4), sticky="w")

        # Ligne 1 : ID Réservation + Montant
        fields_r1 = [
            ("ID Réservation", "entry_reservation", 120),
            ("Montant (DT)",   "entry_montant",      120),
        ]
        for i, (label, attr, width) in enumerate(fields_r1):
            ctk.CTkLabel(form_card, text=label,
                font=ctk.CTkFont(family="Georgia", size=11),
                text_color=TEXT_MUTED).grid(
                row=1, column=i*2, padx=(15, 4), pady=(0, 8))
            e = ctk.CTkEntry(form_card, width=width,
                fg_color="#0f1e33", border_color=BORDER_BLUE,
                text_color=TEXT_WHITE, corner_radius=8)
            e.grid(row=1, column=i*2+1, padx=(0, 15), pady=(0, 8))
            setattr(self, attr, e)

        # Ligne 2 : Date (calendrier) + Statut
        ctk.CTkLabel(form_card, text="Date",
            font=ctk.CTkFont(family="Georgia", size=11),
            text_color=TEXT_MUTED).grid(row=2, column=0, padx=(15, 4), pady=(0, 12))
        self.entry_date = DatePickerButton(form_card, width=165)
        self.entry_date.grid(row=2, column=1, padx=(0, 15), pady=(0, 12),
                             sticky="w")

        ctk.CTkLabel(form_card, text="Statut",
            font=ctk.CTkFont(family="Georgia", size=11),
            text_color=TEXT_MUTED).grid(row=2, column=2, padx=(15, 4), pady=(0, 12))
        self.combo_statut = ctk.CTkComboBox(form_card,
            values=["impayée", "payée"], width=130, state="readonly",
            fg_color="#0f1e33", border_color=BORDER_BLUE,
            text_color=TEXT_WHITE, button_color=ACCENT_BLUE,
            dropdown_fg_color=BG_CARD, dropdown_text_color=TEXT_WHITE,
            corner_radius=8)
        self.combo_statut.set("impayée")
        self.combo_statut.grid(row=2, column=3, padx=(0, 15), pady=(0, 12))

        # ── Boutons ───────────────────────────────────────────
        btn_card = ctk.CTkFrame(self.parent, fg_color=BG_CARD,
                                corner_radius=10)
        btn_card.pack(padx=25, pady=5, fill="x")

        buttons = [
            ("➕  Ajouter",    self.ajouter,    ACCENT_BLUE, "#2255a0"),
            ("✏️  Modifier",   self.modifier,   "#1a5a2a",   "#226633"),
            ("🗑️  Supprimer",  self.supprimer,  BTN_RED,     BTN_RED_HOV),
            ("🔄  Actualiser", self.load_data,  "#1e2a3a",   BORDER_BLUE),
            ("📄  Export PDF", self.export_pdf, "#4a3000",   "#7a5000"),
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

        ctk.CTkLabel(tree_card, text="LISTE DES FACTURES",
            font=ctk.CTkFont(family="Georgia", size=10, weight="bold"),
            text_color=TEXT_MUTED).pack(anchor="w", padx=15, pady=(12, 0))
        ctk.CTkFrame(tree_card, height=1,
                     fg_color=BORDER_BLUE).pack(fill="x", padx=15, pady=(6, 0))

        inner = ctk.CTkFrame(tree_card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=10, pady=10)

        cols = ("ID", "ID Réservation", "Montant (DT)", "Date", "Statut")
        self.tree = ttk.Treeview(inner, columns=cols,
                                  show="headings", style="LuxTree.Treeview")
        col_widths = {"ID": 60, "ID Réservation": 140,
                      "Montant (DT)": 130, "Date": 140, "Statut": 110}
        for col in cols:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=col_widths[col], anchor="center")

        self.tree.tag_configure("odd",  background=ROW_ODD)
        self.tree.tag_configure("even", background=ROW_EVEN)
        self.tree.tag_configure("payee",   foreground="#4ade80")
        self.tree.tag_configure("impayee", foreground="#f87171")

        sy = ttk.Scrollbar(inner, orient="vertical",
            command=self.tree.yview, style="LuxTree.Vertical.TScrollbar")
        sx = ttk.Scrollbar(inner, orient="horizontal",
            command=self.tree.xview, style="LuxTree.Horizontal.TScrollbar")
        self.tree.configure(yscrollcommand=sy.set, xscrollcommand=sx.set)
        sy.pack(side="right", fill="y")
        sx.pack(side="bottom", fill="x")
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

    # ── Données ───────────────────────────────────────────────
    def load_data(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        try:
            conn = get_connection(); cursor = conn.cursor()
            cursor.execute("SELECT * FROM factures")
            for i, row in enumerate(cursor.fetchall()):
                statut = str(row[4]).lower() if len(row) > 4 else ""
                base_tag  = "odd" if i % 2 == 0 else "even"
                color_tag = "payee" if statut == "payée" else "impayee"
                self.tree.insert("", "end", values=row,
                                 tags=(base_tag, color_tag))
        except Exception as e:
            msg.showerror("Erreur", str(e))
        finally:
            cursor.close(); conn.close()

    def on_select(self, event):
        selected = self.tree.focus()
        if selected:
            values = self.tree.item(selected, "values")
            self.selected_id = values[0]
            self.entry_reservation.delete(0, "end")
            self.entry_reservation.insert(0, values[1])
            self.entry_montant.delete(0, "end")
            self.entry_montant.insert(0, values[2])
            self.entry_date.set_date(values[3])
            self.combo_statut.set(values[4])

    def ajouter(self):
        reservation = self.entry_reservation.get().strip()
        montant     = self.entry_montant.get().strip()
        date        = self.entry_date.get()
        statut      = self.combo_statut.get()
        if not all([reservation, montant, date]):
            msg.showwarning("Attention",
                "Remplissez tous les champs !\n"
                "(N'oubliez pas de sélectionner une date)"); return
        try:
            float(montant)
        except ValueError:
            msg.showerror("Erreur", "Le montant doit être un nombre !"); return
        try:
            conn = get_connection(); cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO factures (reservation_id, montant, date, statut) "
                "VALUES (%s,%s,%s,%s)",
                (reservation, montant, date, statut))
            conn.commit(); self.load_data()
            msg.showinfo("Succès", "✅ Facture ajoutée !")
        except Exception as e:
            msg.showerror("Erreur", str(e))
        finally:
            cursor.close(); conn.close()

    def modifier(self):
        if not self.selected_id:
            msg.showwarning("Attention", "Sélectionnez une facture !"); return
        reservation = self.entry_reservation.get().strip()
        montant     = self.entry_montant.get().strip()
        date        = self.entry_date.get()
        statut      = self.combo_statut.get()
        try:
            conn = get_connection(); cursor = conn.cursor()
            cursor.execute(
                "UPDATE factures SET reservation_id=%s, montant=%s, "
                "date=%s, statut=%s WHERE id=%s",
                (reservation, montant, date, statut, self.selected_id))
            conn.commit(); self.load_data()
            msg.showinfo("Succès", "✅ Facture modifiée !")
        except Exception as e:
            msg.showerror("Erreur", str(e))
        finally:
            cursor.close(); conn.close()

    def supprimer(self):
        if not self.selected_id:
            msg.showwarning("Attention", "Sélectionnez une facture !"); return
        if msg.askyesno("Confirmation", "Supprimer cette facture ?"):
            try:
                conn = get_connection(); cursor = conn.cursor()
                cursor.execute("DELETE FROM factures WHERE id=%s",
                               (self.selected_id,))
                conn.commit(); self.load_data()
                msg.showinfo("Succès", "✅ Facture supprimée !")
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

            # ── Une seule boîte de dialogue, résultat utilisé directement ──
            filename = filedialog.asksaveasfilename(
                title="Enregistrer le rapport PDF",
                defaultextension=".pdf",
                initialfile="factures_luxstay.pdf",
                filetypes=[("Fichiers PDF", "*.pdf"), ("Tous les fichiers", "*.*")]
            )
            if not filename:
                return  # l'utilisateur a annulé

            doc = SimpleDocTemplate(filename, pagesize=A4,
                leftMargin=2*cm, rightMargin=2*cm,
                topMargin=1.5*cm, bottomMargin=1.5*cm)

            gold    = colors.HexColor("#c9a84c")
            navy    = colors.HexColor("#0a1628")
            muted   = colors.HexColor("#5a7a9a")
            row_a   = colors.HexColor("#0f1e33")
            row_b   = colors.HexColor("#0a1628")
            green   = colors.HexColor("#4ade80")
            red_c   = colors.HexColor("#f87171")
            white   = colors.white

            st = lambda name, **kw: ParagraphStyle(name, **kw)
            title_s = st("T", fontName="Times-Bold", fontSize=22,
                textColor=gold, alignment=TA_CENTER, spaceAfter=2)
            sub_s   = st("S", fontName="Times-Italic", fontSize=11,
                textColor=muted, alignment=TA_CENTER, spaceAfter=4)
            date_s  = st("D", fontName="Times-Roman", fontSize=9,
                textColor=muted, alignment=TA_CENTER, spaceAfter=12)
            foot_s  = st("F", fontName="Times-Italic", fontSize=8,
                textColor=muted, alignment=TA_CENTER)

            story = []
            logo_path = os.path.join(BASE_DIR, "pic", "logo.png")
            if os.path.exists(logo_path):
                logo = RLImage(logo_path, width=3*cm, height=3*cm)
                logo.hAlign = "CENTER"
                story.append(logo)
                story.append(Spacer(1, 0.3*cm))
            story.append(Paragraph("Rapport — Gestion des Factures", sub_s))
            story.append(Paragraph(
                f"Généré le {datetime.datetime.now().strftime('%d/%m/%Y à %H:%M')}",
                date_s))
            story.append(HRFlowable(width="100%", thickness=1.5,
                color=gold, spaceAfter=14))

            data = [["ID", "ID Réservation", "Montant (DT)", "Date", "Statut"]]
            raw_rows = []
            for row_id in self.tree.get_children():
                raw_rows.append(list(self.tree.item(row_id)["values"]))
                data.append(raw_rows[-1])

            col_widths_pdf = [1.5*cm, 3.5*cm, 3.5*cm, 4*cm, 3.5*cm]
            table = Table(data, colWidths=col_widths_pdf, repeatRows=1)

            ts = TableStyle([
                ("BACKGROUND",    (0, 0), (-1, 0), navy),
                ("TEXTCOLOR",     (0, 0), (-1, 0), gold),
                ("FONTNAME",      (0, 0), (-1, 0), "Times-Bold"),
                ("FONTSIZE",      (0, 0), (-1, 0), 11),
                ("ALIGN",         (0, 0), (-1, -1), "CENTER"),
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
            for i, row in enumerate(raw_rows, start=1):
                bg = row_a if i % 2 == 1 else row_b
                ts.add("BACKGROUND", (0, i), (-1, i), bg)
                statut_val = str(row[4]).lower() if len(row) > 4 else ""
                text_color = green if statut_val == "payée" else red_c
                ts.add("TEXTCOLOR", (0, i), (3, i), white)
                ts.add("TEXTCOLOR", (4, i), (4, i), text_color)
                ts.add("FONTNAME",  (4, i), (4, i), "Times-Bold")
            table.setStyle(ts)
            story.append(table)

            story.append(Spacer(1, 1*cm))
            story.append(HRFlowable(width="100%", thickness=0.5,
                color=muted, spaceAfter=6))
            story.append(Paragraph(
                f"LuxStay — Le Luxe à Chaque Nuit  •  {len(data)-1} facture(s)",
                foot_s))
            doc.build(story)
            msg.showinfo("Export PDF",
                f"✅ PDF exporté avec succès !\n📄 Fichier : {filename}")
        except Exception as e:
            msg.showerror("Erreur PDF", str(e))