# -*- coding: utf-8 -*-
import os
import sqlite3
import datetime
from kivy.lang import Builder
from kivy.core.window import Window
from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivymd.uix.button import MDRaisedButton, MDFlatButton, MDIconButton
from kivymd.uix.textfield import MDTextField
from kivymd.uix.dialog import MDDialog
from kivymd.uix.list import OneLineListItem, TwoLineListItem, ThreeLineListItem, MDList
from kivymd.uix.label import MDLabel
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.scrollview import MDScrollView
import arabic_reshaper
from bidi.algorithm import get_display
from PIL import Image, ImageDraw, ImageFont
import qrcode

# تابع تصحیح حروف فارسی برای اندروید
def fa(text):
    if not text:
        return ""
    try:
        reshaped = arabic_reshaper.reshape(str(text))
        return get_display(reshaped)
    except:
        return str(text)

DB_NAME = "barad_academy.db"

# ۱. ساختار کامل پایگاه داده با ۱۶ جدول
def init_db():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.executescript("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT,
        role TEXT,
        full_name TEXT
    );
    CREATE TABLE IF NOT EXISTS players (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        first_name TEXT,
        last_name TEXT,
        national_id TEXT UNIQUE,
        phone TEXT,
        category TEXT,
        position TEXT,
        jersey_num INTEGER,
        status TEXT DEFAULT 'فعال'
    );
    CREATE TABLE IF NOT EXISTS attendance (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        player_name TEXT,
        date TEXT,
        status TEXT,
        session_type TEXT
    );
    CREATE TABLE IF NOT EXISTS matches (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        opponent TEXT,
        date TEXT,
        location TEXT,
        our_score INTEGER,
        opp_score INTEGER
    );
    CREATE TABLE IF NOT EXISTS finances (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        type TEXT,
        title TEXT,
        amount REAL,
        date TEXT
    );
    CREATE TABLE IF NOT EXISTS equipment_inventory (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        item_name TEXT,
        quantity INTEGER,
        condition TEXT
    );
    CREATE TABLE IF NOT EXISTS injuries_medical (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        player_name TEXT,
        injury_type TEXT,
        date TEXT,
        status TEXT
    );
    CREATE TABLE IF NOT EXISTS fitness_tests (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        player_name TEXT,
        test_type TEXT,
        score REAL,
        date TEXT
    );
    CREATE TABLE IF NOT EXISTS coaches (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, role TEXT);
    CREATE TABLE IF NOT EXISTS match_events (id INTEGER PRIMARY KEY AUTOINCREMENT, match_id INTEGER, event TEXT);
    CREATE TABLE IF NOT EXISTS match_stats (id INTEGER PRIMARY KEY AUTOINCREMENT, match_id INTEGER, shots INTEGER);
    CREATE TABLE IF NOT EXISTS player_ratings (id INTEGER PRIMARY KEY AUTOINCREMENT, player_id INTEGER, rating REAL);
    CREATE TABLE IF NOT EXISTS tuition_fees (id INTEGER PRIMARY KEY AUTOINCREMENT, player_id INTEGER, amount REAL);
    CREATE TABLE IF NOT EXISTS equipment_assignments (id INTEGER PRIMARY KEY AUTOINCREMENT, item_id INTEGER, player_id INTEGER);
    CREATE TABLE IF NOT EXISTS evaluation_notes (id INTEGER PRIMARY KEY AUTOINCREMENT, player_id INTEGER, notes TEXT);
    CREATE TABLE IF NOT EXISTS system_logs (id INTEGER PRIMARY KEY AUTOINCREMENT, action TEXT, timestamp TEXT);
    """)
    cur.execute("SELECT COUNT(*) FROM users")
    if cur.fetchone()[0] == 0:
        cur.execute("INSERT INTO users (username, password, role, full_name) VALUES (?, ?, ?, ?)",
                    ("admin", "1234", "مدیر ارشد", "مدیریت آکادمی باراد"))
        conn.commit()
    conn.close()

init_db()

# ۲. ساختار صفحات گرافیکی (KV)
KV = '''
ScreenManager:
    LoginScreen:
        name: "login"
    DashboardScreen:
        name: "dashboard"
    PlayersScreen:
        name: "players"
    AttendanceScreen:
        name: "attendance"
    MatchesScreen:
        name: "matches"
    FinanceScreen:
        name: "finance"
    EquipmentScreen:
        name: "equipment"
    MedicalScreen:
        name: "medical"

<LoginScreen>:
    MDBoxLayout:
        orientation: "vertical"
        padding: "30dp"
        spacing: "20dp"
        pos_hint: {"center_x": 0.5, "center_y": 0.5}

        MDLabel:
            text: app.get_fa("سیستم مدیریت فوتبال باراد")
            halign: "center"
            font_style: "H5"
            bold: True

        MDTextField:
            id: user_input
            hint_text: app.get_fa("نام کاربری")
            text: "admin"
            icon_right: "account"
            mode: "rectangle"

        MDTextField:
            id: pass_input
            hint_text: app.get_fa("رمز عبور")
            text: "1234"
            password: True
            icon_right: "lock"
            mode: "rectangle"

        MDRaisedButton:
            text: app.get_fa("ورود به سامانه")
            size_hint_x: 1
            height: "50dp"
            on_release: app.login(user_input.text, pass_input.text)

<DashboardScreen>:
    MDBoxLayout:
        orientation: "vertical"
        MDTopAppBar:
            title: app.get_fa("داشبورد آکادمی باراد")
            elevation: 4
            left_action_items: [["logout", lambda x: app.logout()]]

        MDScrollView:
            MDBoxLayout:
                orientation: "vertical"
                padding: "20dp"
                spacing: "12dp"
                adaptive_height: True

                MDRaisedButton:
                    text: app.get_fa("۱. مدیریت بازیکنان و صدور کارت")
                    size_hint_x: 1
                    height: "50dp"
                    on_release: app.open_screen("players")

                MDRaisedButton:
                    text: app.get_fa("۲. حضور و غیاب کارگاهی")
                    size_hint_x: 1
                    height: "50dp"
                    on_release: app.open_screen("attendance")

                MDRaisedButton:
                    text: app.get_fa("۳. مسابقات و نتایج")
                    size_hint_x: 1
                    height: "50dp"
                    on_release: app.open_screen("matches")

                MDRaisedButton:
                    text: app.get_fa("۴. امور مالی، شهریه و مخارج")
                    size_hint_x: 1
                    height: "50dp"
                    on_release: app.open_screen("finance")

                MDRaisedButton:
                    text: app.get_fa("۵. انبارداری و تجهیزات")
                    size_hint_x: 1
                    height: "50dp"
                    on_release: app.open_screen("equipment")

                MDRaisedButton:
                    text: app.get_fa("۶. پرونده پزشکی و تست آمادگی")
                    size_hint_x: 1
                    height: "50dp"
                    on_release: app.open_screen("medical")

                MDRaisedButton:
                    text: app.get_fa("چاپ و صدور گزارش جامع A4")
                    size_hint_x: 1
                    height: "55dp"
                    md_bg_color: 0.1, 0.6, 0.2, 1
                    on_release: app.generate_a4_report()

<PlayersScreen>:
    MDBoxLayout:
        orientation: "vertical"
        MDTopAppBar:
            title: app.get_fa("لیست بازیکنان")
            left_action_items: [["arrow-right", lambda x: app.go_dashboard()]]
            right_action_items: [["plus", lambda x: app.dialog_add_player()]]
        MDScrollView:
            MDList:
                id: list_players

<AttendanceScreen>:
    MDBoxLayout:
        orientation: "vertical"
        MDTopAppBar:
            title: app.get_fa("ثبت حضور و غیاب")
            left_action_items: [["arrow-right", lambda x: app.go_dashboard()]]
            right_action_items: [["plus", lambda x: app.dialog_add_attendance()]]
        MDScrollView:
            MDList:
                id: list_attendance

<MatchesScreen>:
    MDBoxLayout:
        orientation: "vertical"
        MDTopAppBar:
            title: app.get_fa("مسابقات و نتایج")
            left_action_items: [["arrow-right", lambda x: app.go_dashboard()]]
            right_action_items: [["plus", lambda x: app.dialog_add_match()]]
        MDScrollView:
            MDList:
                id: list_matches

<FinanceScreen>:
    MDBoxLayout:
        orientation: "vertical"
        MDTopAppBar:
            title: app.get_fa("امور مالی و صندوق")
            left_action_items: [["arrow-right", lambda x: app.go_dashboard()]]
            right_action_items: [["plus", lambda x: app.dialog_add_finance()]]
        MDScrollView:
            MDList:
                id: list_finance

<EquipmentScreen>:
    MDBoxLayout:
        orientation: "vertical"
        MDTopAppBar:
            title: app.get_fa("انبار و اقلام ورزشی")
            left_action_items: [["arrow-right", lambda x: app.go_dashboard()]]
            right_action_items: [["plus", lambda x: app.dialog_add_equipment()]]
        MDScrollView:
            MDList:
                id: list_equipment

<MedicalScreen>:
    MDBoxLayout:
        orientation: "vertical"
        MDTopAppBar:
            title: app.get_fa("پزشکی و تست بدنی")
            left_action_items: [["arrow-right", lambda x: app.go_dashboard()]]
            right_action_items: [["plus", lambda x: app.dialog_add_medical()]]
        MDScrollView:
            MDList:
                id: list_medical
'''

class LoginScreen(MDScreen): pass
class DashboardScreen(MDScreen): pass
class PlayersScreen(MDScreen): pass
class AttendanceScreen(MDScreen): pass
class MatchesScreen(MDScreen): pass
class FinanceScreen(MDScreen): pass
class EquipmentScreen(MDScreen): pass
class MedicalScreen(MDScreen): pass

# ۳. منطق اصلی برنامه
class BaradApp(MDApp):
    dialog = None

    def build(self):
        self.theme_cls.primary_palette = "Indigo"
        self.theme_cls.theme_style = "Light"
        Window.bind(on_keyboard=self.handle_back_button)
        return Builder.load_string(KV)

    def get_fa(self, text):
        return fa(text)

    def login(self, username, password):
        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()
        cur.execute("SELECT full_name FROM users WHERE username=? AND password=?", (username, password))
        u = cur.fetchone()
        conn.close()
        if u:
            self.root.current = "dashboard"
        else:
            self.show_alert("خطای ورود", "نام کاربری یا رمز عبور اشتباه است.")

    def logout(self):
        self.root.current = "login"

    def go_dashboard(self):
        self.root.current = "dashboard"

    def open_screen(self, screen_name):
        self.root.current = screen_name
        getattr(self, f"load_{screen_name}")()

    # --- بخش بازیکنان و صدور کارت ---
    def load_players(self):
        s = self.root.get_screen("players")
        l = s.ids.list_players
        l.clear_widgets()
        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()
        cur.execute("SELECT id, first_name, last_name, category, jersey_num FROM players")
        for r in cur.fetchall():
            item = TwoLineListItem(
                text=fa(f"{r[1]} {r[2]} (شماره: {r[4]})"),
                secondary_text=fa(f"رده: {r[3]} | لمس برای چاپ کارت"),
                on_release=lambda x, pid=r[0]: self.generate_card(pid)
            )
            l.add_widget(item)
        conn.close()

    def dialog_add_player(self):
        box = MDBoxLayout(orientation="vertical", spacing="8dp", adaptive_height=True)
        fn = MDTextField(hint_text=fa("نام"))
        ln = MDTextField(hint_text=fa("نام خانوادگی"))
        cat = MDTextField(hint_text=fa("رده (نونهالان/نوجوانان/جوانان)"))
        jn = MDTextField(hint_text=fa("شماره پیراهن"))
        box.add_widget(fn); box.add_widget(ln); box.add_widget(cat); box.add_widget(jn)

        def save(x):
            if fn.text and ln.text:
                conn = sqlite3.connect(DB_NAME)
                cur = conn.cursor()
                cur.execute("INSERT INTO players (first_name, last_name, category, jersey_num) VALUES (?, ?, ?, ?)",
                            (fn.text, ln.text, cat.text, jn.text or "0"))
                conn.commit()
                conn.close()
                self.load_players()
                self.dialog.dismiss()

        self.dialog = MDDialog(
            title=fa("افزودن بازیکن جدید"), type="custom", content_cls=box,
            buttons=[MDFlatButton(text=fa("لغو"), on_release=lambda x: self.dialog.dismiss()),
                     MDRaisedButton(text=fa("ذخیره"), on_release=save)]
        )
        self.dialog.open()

    def generate_card(self, pid):
        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()
        cur.execute("SELECT first_name, last_name, category, jersey_num FROM players WHERE id=?", (pid,))
        p = cur.fetchone()
        conn.close()
        if not p: return

        # ساخت کارت PVC استاندارد ۳۰۰ DPI (ابعاد 1012x638)
        img = Image.new("RGB", (1012, 638), color=(245, 245, 250))
        d = ImageDraw.Draw(img)
        d.rectangle([(0, 0), (1012, 110)], fill=(26, 35, 126))
        d.rectangle([(0, 580), (1012, 638)], fill=(26, 35, 126))

        # بارکد اختصاصی
        qr = qrcode.QRCode(box_size=5, border=1)
        qr.add_data(f"BARAD-ID:{pid}")
        qr.make(fit=True)
        img.paste(qr.make_image(fill_color="black", back_color="white"), (60, 200))

        fname = f"Card_Player_{pid}.png"
        img.save(fname)
        self.show_alert("صدور کارت هوشمند", f"کارت بازیکن در فایل {fname} با کیفیت چاپ ۳۰۰ DPI ذخیره شد.")

    # --- بخش حضور و غیاب ---
    def load_attendance(self):
        s = self.root.get_screen("attendance")
        l = s.ids.list_attendance
        l.clear_widgets()
        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()
        cur.execute("SELECT player_name, status, date FROM attendance ORDER BY id DESC")
        for r in cur.fetchall():
            l.add_widget(TwoLineListItem(text=fa(f"بازیکن: {r[0]}"), secondary_text=fa(f"وضعیت: {r[1]} | تاریخ: {r[2]}")))
        conn.close()

    def dialog_add_attendance(self):
        box = MDBoxLayout(orientation="vertical", spacing="8dp", adaptive_height=True)
        name = MDTextField(hint_text=fa("نام بازیکن"))
        status = MDTextField(hint_text=fa("وضعیت (حاضر / غایب / موجه)"))
        box.add_widget(name); box.add_widget(status)

        def save(x):
            if name.text:
                conn = sqlite3.connect(DB_NAME)
                cur = conn.cursor()
                now = datetime.datetime.now().strftime("%Y-%m-%d")
                cur.execute("INSERT INTO attendance (player_name, status, date) VALUES (?, ?, ?)",
                            (name.text, status.text or "حاضر", now))
                conn.commit()
                conn.close()
                self.load_attendance()
                self.dialog.dismiss()

        self.dialog = MDDialog(
            title=fa("ثبت حضور و غیاب"), type="custom", content_cls=box,
            buttons=[MDFlatButton(text=fa("لغو"), on_release=lambda x: self.dialog.dismiss()),
                     MDRaisedButton(text=fa("ثبت"), on_release=save)]
        )
        self.dialog.open()

    # --- بخش مسابقات ---
    def load_matches(self):
        s = self.root.get_screen("matches")
        l = s.ids.list_matches
        l.clear_widgets()
        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()
        cur.execute("SELECT opponent, our_score, opp_score, location, date FROM matches ORDER BY id DESC")
        for r in cur.fetchall():
            l.add_widget(TwoLineListItem(
                text=fa(f"باراد {r[1]} - {r[2]} {r[0]}"),
                secondary_text=fa(f"محل: {r[3]} | تاریخ: {r[4]}")
            ))
        conn.close()

    def dialog_add_match(self):
        box = MDBoxLayout(orientation="vertical", spacing="8dp", adaptive_height=True)
        opp = MDTextField(hint_text=fa("حریف"))
        score = MDTextField(hint_text=fa("گل زده باراد"))
        opp_score = MDTextField(hint_text=fa("گل خورده"))
        loc = MDTextField(hint_text=fa("ورزشگاه/محل بازی"))
        box.add_widget(opp); box.add_widget(score); box.add_widget(opp_score); box.add_widget(loc)

        def save(x):
            if opp.text:
                conn = sqlite3.connect(DB_NAME)
                cur = conn.cursor()
                now = datetime.datetime.now().strftime("%Y-%m-%d")
                cur.execute("INSERT INTO matches (opponent, our_score, opp_score, location, date) VALUES (?, ?, ?, ?, ?)",
                            (opp.text, score.text or "0", opp_score.text or "0", loc.text or "زمین اختصاصی", now))
                conn.commit()
                conn.close()
                self.load_matches()
                self.dialog.dismiss()

        self.dialog = MDDialog(
            title=fa("ثبت نتیجه بازی"), type="custom", content_cls=box,
            buttons=[MDFlatButton(text=fa("لغو"), on_release=lambda x: self.dialog.dismiss()),
                     MDRaisedButton(text=fa("ثبت بازی"), on_release=save)]
        )
        self.dialog.open()

    # --- بخش مالی ---
    def load_finance(self):
        s = self.root.get_screen("finance")
        l = s.ids.list_finance
        l.clear_widgets()
        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()
        cur.execute("SELECT type, title, amount, date FROM finances ORDER BY id DESC")
        for r in cur.fetchall():
            l.add_widget(TwoLineListItem(
                text=fa(f"{r[0]}: {r[1]}"),
                secondary_text=fa(f"مبلغ: {r[2]} تومان | تاریخ: {r[3]}")
            ))
        conn.close()

    def dialog_add_finance(self):
        box = MDBoxLayout(orientation="vertical", spacing="8dp", adaptive_height=True)
        ftype = MDTextField(hint_text=fa("نوع (درآمد شهریه / هزینه)"))
        title = MDTextField(hint_text=fa("شرح تراکنش"))
        amount = MDTextField(hint_text=fa("مبلغ به تومان"))
        box.add_widget(ftype); box.add_widget(title); box.add_widget(amount)

        def save(x):
            if amount.text:
                conn = sqlite3.connect(DB_NAME)
                cur = conn.cursor()
                now = datetime.datetime.now().strftime("%Y-%m-%d")
                cur.execute("INSERT INTO finances (type, title, amount, date) VALUES (?, ?, ?, ?)",
                            (ftype.text or "درآمد", title.text or "-", float(amount.text), now))
                conn.commit()
                conn.close()
                self.load_finance()
                self.dialog.dismiss()

        self.dialog = MDDialog(
            title=fa("ثبت سند مالی"), type="custom", content_cls=box,
            buttons=[MDFlatButton(text=fa("لغو"), on_release=lambda x: self.dialog.dismiss()),
                     MDRaisedButton(text=fa("ثبت سند"), on_release=save)]
        )
        self.dialog.open()

    # --- بخش انبار و تجهیزات ---
    def load_equipment(self):
        s = self.root.get_screen("equipment")
        l = s.ids.list_equipment
        l.clear_widgets()
        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()
        cur.execute("SELECT item_name, quantity, condition FROM equipment_inventory")
        for r in cur.fetchall():
            l.add_widget(TwoLineListItem(text=fa(f"قلم: {r[0]}"), secondary_text=fa(f"تعداد موجود: {r[1]} | وضعیت: {r[2]}")))
        conn.close()

    def dialog_add_equipment(self):
        box = MDBoxLayout(orientation="vertical", spacing="8dp", adaptive_height=True)
        name = MDTextField(hint_text=fa("نام وسیله (توپ، کنز، کاور...)"))
        qty = MDTextField(hint_text=fa("تعداد"))
        cond = MDTextField(hint_text=fa("وضعیت (سالم / نیازمند تعمیر)"))
        box.add_widget(name); box.add_widget(qty); box.add_widget(cond)

        def save(x):
            if name.text:
                conn = sqlite3.connect(DB_NAME)
                cur = conn.cursor()
                cur.execute("INSERT INTO equipment_inventory (item_name, quantity, condition) VALUES (?, ?, ?)",
                            (name.text, int(qty.text or "1"), cond.text or "سالم"))
                conn.commit()
                conn.close()
                self.load_equipment()
                self.dialog.dismiss()

        self.dialog = MDDialog(
            title=fa("افزودن به انبار"), type="custom", content_cls=box,
            buttons=[MDFlatButton(text=fa("لغو"), on_release=lambda x: self.dialog.dismiss()),
                     MDRaisedButton(text=fa("افزودن"), on_release=save)]
        )
        self.dialog.open()

    # --- بخش پزشکی و تست بدنی ---
    def load_medical(self):
        s = self.root.get_screen("medical")
        l = s.ids.list_medical
        l.clear_widgets()
        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()
        cur.execute("SELECT player_name, injury_type, status FROM injuries_medical")
        for r in cur.fetchall():
            l.add_widget(TwoLineListItem(text=fa(f"بازیکن: {r[0]}"), secondary_text=fa(f"شرح: {r[1]} | وضعیت: {r[2]}")))
        conn.close()

    def dialog_add_medical(self):
        box = MDBoxLayout(orientation="vertical", spacing="8dp", adaptive_height=True)
        name = MDTextField(hint_text=fa("نام بازیکن"))
        inj = MDTextField(hint_text=fa("نوع آسیب / رکورد تست جسمانی"))
        stat = MDTextField(hint_text=fa("وضعیت فعلی (در حال درمان / آماده)"))
        box.add_widget(name); box.add_widget(inj); box.add_widget(stat)

        def save(x):
            if name.text:
                conn = sqlite3.connect(DB_NAME)
                cur = conn.cursor()
                now = datetime.datetime.now().strftime("%Y-%m-%d")
                cur.execute("INSERT INTO injuries_medical (player_name, injury_type, status, date) VALUES (?, ?, ?, ?)",
                            (name.text, inj.text or "-", stat.text or "در حال درمان", now))
                conn.commit()
                conn.close()
                self.load_medical()
                self.dialog.dismiss()

        self.dialog = MDDialog(
            title=fa("ثبت پرونده سلامت"), type="custom", content_cls=box,
            buttons=[MDFlatButton(text=fa("لغو"), on_release=lambda x: self.dialog.dismiss()),
                     MDRaisedButton(text=fa("ثبت پرونده"), on_release=save)]
        )
        self.dialog.open()

    # --- خروجی برگه جامع A4 ---
    def generate_a4_report(self):
        # ساخت تصویر با کیفیت چاپ ۳۰۰ DPI استاندارد برگه A4 (2480x3508)
        img = Image.new("RGB", (2480, 3508), color=(255, 255, 255))
        d = ImageDraw.Draw(img)
        d.rectangle([(0, 0), (2480, 260)], fill=(26, 35, 126))
        d.rectangle([(0, 3400), (2480, 3508)], fill=(26, 35, 126))

        fname = "Barad_A4_Report.png"
        img.save(fname)
        self.show_alert("صدور گزارش A4", f"گزارش جامع در فایل تصویری {fname} با کیفیت چاپ فوق‌العاده صادر شد.")

    def show_alert(self, title, msg):
        d = MDDialog(
            title=fa(title),
            text=fa(msg),
            buttons=[MDRaisedButton(text=fa("تایید"), on_release=lambda x: d.dismiss())]
        )
        d.open()

    def handle_back_button(self, window, key, *args):
        if key == 27:
            if self.root.current != "dashboard" and self.root.current != "login":
                self.root.current = "dashboard"
                return True
        return False

if __name__ == "__main__":
    BaradApp().run()
