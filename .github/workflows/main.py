# -*- coding: utf-8 -*-
"""
سیستم جامع مدیریت و آنالیز آکادمی فوتبال باراد (Barad Analysis System)
هسته مرکزی و راه انداز اصلی: main.py
نسخه یکپارچه با اتصال کامل به تمامی ماژول‌ها و صفحات
"""

import os
import sys
import sqlite3
import hashlib
import importlib

# تنظیم دقیق دایرکتوری جاری در پایتون پایدروید ۳
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

from kivy.core.window import Window
from kivy.core.text import LabelBase
from kivy.lang import Builder
from kivy.uix.screenmanager import ScreenManager, Screen, FadeTransition
from kivy.metrics import dp
from kivy.uix.scrollview import ScrollView

from kivymd.app import MDApp
from kivymd.uix.button import MDRaisedButton, MDIconButton, MDFlatButton
from kivymd.uix.textfield import MDTextField
from kivymd.uix.label import MDLabel
from kivymd.uix.card import MDCard
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.gridlayout import MDGridLayout
from kivymd.uix.dialog import MDDialog
from kivymd.uix.snackbar import MDSnackbar

# -------------------------------------------------------------
# اتصال به دیتابیس و رسانه‌ها
# -------------------------------------------------------------
try:
    import database
    importlib.reload(database)
except Exception:
    database = None

import media_helper

# -------------------------------------------------------------
# وارد کردن تمام صفحات از ماژول‌های پروژه
# -------------------------------------------------------------
from coaches import CoachesScreen
from finance import FinanceScreen
from camps_ops import CampsScreen, MatchesScreen
from exports import ExportsScreen
from players import PlayersScreen
from qr_attendance import QRAttendanceScreen

# -------------------------------------------------------------
# تنظیم فونت فارسی استاندارد سیستم اندروید
# -------------------------------------------------------------
def setup_persian_font():
    font_paths = [
        "/system/fonts/NotoSansArabic-Regular.ttf",
        "/system/fonts/DroidSansArabic.ttf",
        "/system/fonts/NotoNaskhArabic-Regular.ttf",
    ]
    for path in font_paths:
        if os.path.exists(path):
            LabelBase.register(name="Roboto", fn_regular=path)
            LabelBase.register(name="PersianFont", fn_regular=path)
            return
    LabelBase.register(name="PersianFont", fn_regular="Roboto")

setup_persian_font()

def fa(text: str) -> str:
    """اصلاح نمایش متون فارسی و راست‌به‌چپ بدون حروف جدا جدا"""
    if not text:
        return ""
    try:
        import arabic_reshaper
        from bidi.algorithm import get_display
        return get_display(arabic_reshaper.reshape(str(text)))
    except Exception:
        return str(text)


# -------------------------------------------------------------
# صفحه ۱: راه‌اندازی و فعال‌سازی اولیه سیستم (Activation Screen)
# -------------------------------------------------------------
class ActivationScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.dialog = None

    def on_enter(self):
        self.build_ui()

    def build_ui(self):
        self.clear_widgets()
        root = MDBoxLayout(orientation="vertical", padding=dp(20), spacing=dp(15))
        
        card = MDCard(
            orientation="vertical",
            padding=dp(25),
            spacing=dp(18),
            size_hint=(0.95, None),
            height=dp(540),
            pos_hint={"center_x": 0.5, "center_y": 0.5},
            radius=[dp(20), dp(20), dp(20), dp(20)],
            elevation=4,
            md_bg_color=[0.08, 0.13, 0.20, 0.95]
        )

        title = MDLabel(
            text=fa("راه‌اندازی اولیه آکادمی باراد"),
            halign="center",
            font_style="H5",
            font_name="PersianFont",
            theme_text_color="Custom",
            text_color=[1, 1, 1, 1]
        )
        subtitle = MDLabel(
            text=fa("تعریف مشخصات مدیر کل جهت ورود به سیستم"),
            halign="center",
            font_style="Caption",
            font_name="PersianFont",
            theme_text_color="Custom",
            text_color=[0.7, 0.8, 0.9, 1]
        )

        self.name_field = MDTextField(
            hint_text=fa("نام و نام خانوادگی مدیر کل"),
            mode="rectangle",
            font_name_hint_text="PersianFont",
            font_name="PersianFont",
            text_color_normal=[1, 1, 1, 1],
            text_color_focus=[0.2, 0.7, 1, 1]
        )

        self.national_id_field = MDTextField(
            hint_text=fa("کد ملی ۱۰ رقمی (نام کاربری مدیر)"),
            mode="rectangle",
            max_text_length=10,
            input_filter="int",
            font_name_hint_text="PersianFont",
            font_name="PersianFont",
            text_color_normal=[1, 1, 1, 1],
            text_color_focus=[0.2, 0.7, 1, 1]
        )

        self.password_field = MDTextField(
            hint_text=fa("رمز عبور مدیر"),
            password=True,
            mode="rectangle",
            font_name_hint_text="PersianFont",
            font_name="PersianFont",
            text_color_normal=[1, 1, 1, 1],
            text_color_focus=[0.2, 0.7, 1, 1]
        )

        btn_activate = MDRaisedButton(
            text=fa("تکمیل و فعال‌سازی سیستم"),
            font_name="PersianFont",
            font_size="16sp",
            size_hint=(1, None),
            height=dp(50),
            md_bg_color=[0.12, 0.53, 0.90, 1],
            on_release=self.perform_activation
        )

        card.add_widget(title)
        card.add_widget(subtitle)
        card.add_widget(self.name_field)
        card.add_widget(self.national_id_field)
        card.add_widget(self.password_field)
        card.add_widget(btn_activate)

        root.add_widget(MDBoxLayout(size_hint_y=0.1))
        root.add_widget(card)
        root.add_widget(MDBoxLayout(size_hint_y=0.1))
        self.add_widget(root)

    def show_alert(self, title_text, msg_text):
        if self.dialog:
            self.dialog.dismiss()
        self.dialog = MDDialog(
            title=fa(title_text),
            text=fa(msg_text),
            buttons=[
                MDFlatButton(
                    text=fa("متوجه شدم"),
                    font_name="PersianFont",
                    on_release=lambda x: self.dialog.dismiss()
                )
            ],
        )
        self.dialog.open()

    def perform_activation(self, *args):
        name = self.name_field.text.strip()
        nat_id = self.national_id_field.text.strip()
        pwd = self.password_field.text.strip()

        if not name or not nat_id or not pwd:
            self.show_alert("خطا", "لطفاً تمام فیلدها را پر کنید.")
            return

        if len(nat_id) != 10 or not nat_id.isdigit():
            self.show_alert("خطا", "کد ملی مدیر باید دقیقاً ۱۰ رقم باشد.")
            return

        conn = database.get_connection()
        cursor = conn.cursor()
        pwd_hashed = database.hash_password(pwd)
        
        cursor.execute("""
            UPDATE app_settings 
            SET is_activated = 1, admin_national_id = ?, admin_password_hash = ?, admin_name = ?
            WHERE id = 1;
        """, (nat_id, pwd_hashed, name))
        conn.commit()
        conn.close()

        app = MDApp.get_running_app()
        app.root.current = "login_screen"


# -------------------------------------------------------------
# صفحه ۲: ورود کاربران با ۴ نقش کاربری (Login Screen)
# -------------------------------------------------------------
class LoginScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.selected_role = "مدیر"
        self.dialog = None

    def on_enter(self):
        self.build_ui()

    def build_ui(self):
        self.clear_widgets()
        root = MDBoxLayout(orientation="vertical", padding=dp(20), spacing=dp(10))

        card = MDCard(
            orientation="vertical",
            padding=dp(20),
            spacing=dp(14),
            size_hint=(0.95, None),
            height=dp(520),
            pos_hint={"center_x": 0.5, "center_y": 0.5},
            radius=[dp(20), dp(20), dp(20), dp(20)],
            elevation=4,
            md_bg_color=[0.08, 0.13, 0.20, 0.95]
        )

        app_title = MDLabel(
            text=fa("سیستم مدیریت فوتبال باراد"),
            halign="center",
            font_style="H5",
            font_name="PersianFont",
            theme_text_color="Custom",
            text_color=[1, 1, 1, 1]
        )
        
        login_sub = MDLabel(
            text=fa("ورود به پنل کاربری"),
            halign="center",
            font_style="Caption",
            font_name="PersianFont",
            theme_text_color="Custom",
            text_color=[0.7, 0.8, 0.9, 1]
        )

        roles_layout = MDGridLayout(cols=4, spacing=dp(6), size_hint_y=None, height=dp(45))
        self.role_buttons = {}
        roles = ["مدیر", "مربی", "بازیکن", "خانواده"]

        for r in roles:
            btn = MDRaisedButton(
                text=fa(r),
                font_name="PersianFont",
                size_hint_x=0.25,
                md_bg_color=[0.12, 0.53, 0.90, 1] if r == self.selected_role else [0.2, 0.25, 0.35, 1],
                on_release=lambda x, role_name=r: self.select_role(role_name)
            )
            self.role_buttons[r] = btn
            roles_layout.add_widget(btn)

        self.username_field = MDTextField(
            hint_text=fa("کد ملی ۱۰ رقمی"),
            mode="rectangle",
            max_text_length=10,
            input_filter="int",
            font_name_hint_text="PersianFont",
            font_name="PersianFont",
            text_color_normal=[1, 1, 1, 1],
            text_color_focus=[0.2, 0.7, 1, 1]
        )

        self.password_field = MDTextField(
            hint_text=fa("رمز عبور"),
            password=True,
            mode="rectangle",
            font_name_hint_text="PersianFont",
            font_name="PersianFont",
            text_color_normal=[1, 1, 1, 1],
            text_color_focus=[0.2, 0.7, 1, 1]
        )

        btn_login = MDRaisedButton(
            text=fa("ورود به سامانه"),
            font_name="PersianFont",
            font_size="16sp",
            size_hint=(1, None),
            height=dp(50),
            md_bg_color=[0.12, 0.53, 0.90, 1],
            on_release=self.perform_login
        )

        card.add_widget(app_title)
        card.add_widget(login_sub)
        card.add_widget(roles_layout)
        card.add_widget(self.username_field)
        card.add_widget(self.password_field)
        card.add_widget(btn_login)

        root.add_widget(MDBoxLayout(size_hint_y=0.1))
        root.add_widget(card)
        root.add_widget(MDBoxLayout(size_hint_y=0.1))
        self.add_widget(root)

    def select_role(self, role_name):
        self.selected_role = role_name
        for r, btn in self.role_buttons.items():
            btn.md_bg_color = [0.12, 0.53, 0.90, 1] if r == role_name else [0.2, 0.25, 0.35, 1]
        
        if role_name == "بازیکن":
            self.password_field.hint_text = fa("رمز: تاریخ تولد بدون خط تیره + شماره پیراهن")
        elif role_name == "خانواده":
            self.password_field.hint_text = fa("رمز: تاریخ تولد فرزند (بدون خط تیره)")
        else:
            self.password_field.hint_text = fa("رمز عبور")

    def show_alert(self, title_text, msg_text):
        if self.dialog:
            self.dialog.dismiss()
        self.dialog = MDDialog(
            title=fa(title_text),
            text=fa(msg_text),
            buttons=[
                MDFlatButton(
                    text=fa("تأیید"),
                    font_name="PersianFont",
                    on_release=lambda x: self.dialog.dismiss()
                )
            ],
        )
        self.dialog.open()

    def perform_login(self, *args):
        nat_id = self.username_field.text.strip()
        pwd = self.password_field.text.strip()

        if not nat_id or not pwd:
            self.show_alert("خطا", "لطفاً کد ملی و رمز عبور را وارد کنید.")
            return

        conn = database.get_connection()
        cursor = conn.cursor()
        app = MDApp.get_running_app()
        entered_hash = database.hash_password(pwd)

        if self.selected_role == "مدیر":
            cursor.execute("SELECT admin_national_id, admin_password_hash, admin_name FROM app_settings WHERE id = 1;")
            row = cursor.fetchone()
            if row and row[0] == nat_id and row[1] == entered_hash:
                app.current_user = {
                    "role": "admin",
                    "national_id": nat_id,
                    "name": row[2] or "مدیریت آکادمی",
                    "welcome": f"آقای {row[2] or 'مدیر'}، خوش آمدید!"
                }
                conn.close()
                app.root.current = "dashboard_screen"
                return

        elif self.selected_role == "مربی":
            cursor.execute("SELECT id, full_name, password_hash, age_group_1, age_group_2 FROM coaches WHERE national_id = ? AND is_active = 1;", (nat_id,))
            row = cursor.fetchone()
            if row and row[2] == entered_hash:
                app.current_user = {
                    "role": "coach",
                    "coach_id": row[0],
                    "national_id": nat_id,
                    "name": row[1],
                    "age_groups": [row[3], row[4]],
                    "welcome": f"مربی عزیز {row[1]}، خوش آمدید!"
                }
                conn.close()
                app.root.current = "dashboard_screen"
                return

        elif self.selected_role == "بازیکن":
            cursor.execute("SELECT id, full_name, birth_date_shamsi, jersey_number FROM players WHERE national_id = ? AND is_active = 1;", (nat_id,))
            row = cursor.fetchone()
            if row:
                bdate_clean = row[2].replace("/", "").replace("-", "").strip() if row[2] else ""
                expected_pwd = f"{bdate_clean}{row[3]}".strip()
                if pwd == expected_pwd or pwd == bdate_clean:
                    app.current_user = {
                        "role": "player",
                        "player_id": row[0],
                        "national_id": nat_id,
                        "name": row[1],
                        "welcome": f"بازیکن عزیز {row[1]}، خوش اومدی!"
                    }
                    conn.close()
                    app.root.current = "dashboard_screen"
                    return

        elif self.selected_role == "خانواده":
            cursor.execute("SELECT id, full_name, father_name, birth_date_shamsi FROM players WHERE national_id = ? AND is_active = 1;", (nat_id,))
            row = cursor.fetchone()
            if row:
                bdate_clean = row[3].replace("/", "").replace("-", "").strip() if row[3] else ""
                if pwd == bdate_clean:
                    family_title = row[1].split()[-1] if row[1] else "گرامی"
                    app.current_user = {
                        "role": "family",
                        "player_id": row[0],
                        "national_id": nat_id,
                        "name": row[1],
                        "welcome": f"خانواده {family_title}، خوش آمدید!"
                    }
                    conn.close()
                    app.root.current = "dashboard_screen"
                    return

        conn.close()
        self.show_alert("خطای ورود", "کد ملی یا رمز عبور وارد شده نادرست است.")


# -------------------------------------------------------------
# صفحه ۳: داشبورد اصلی سوپرلوکس ورزشی (Dashboard Screen)
# -------------------------------------------------------------
class DashboardScreen(Screen):
    def on_enter(self):
        self.build_ui()

    def build_ui(self):
        self.clear_widgets()
        app = MDApp.get_running_app()
        user = app.current_user or {"role": "admin", "welcome": "خوش آمدید", "name": "کاربر"}

        root = MDBoxLayout(orientation="vertical", md_bg_color=[0.04, 0.07, 0.11, 1])

        # نوار بالایی لوکس
        top_bar = MDBoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(65),
            padding=[dp(15), dp(5), dp(15), dp(5)],
            md_bg_color=[0.06, 0.10, 0.16, 1]
        )

        btn_logout = MDIconButton(
            icon="logout",
            theme_text_color="Custom",
            text_color=[1, 0.3, 0.3, 1],
            on_release=self.perform_logout
        )

        user_label = MDLabel(
            text=fa(user.get("welcome", "خوش آمدید")),
            halign="right",
            font_name="PersianFont",
            font_style="Subtitle1",
            theme_text_color="Custom",
            text_color=[1, 1, 1, 1]
        )

        top_bar.add_widget(btn_logout)
        top_bar.add_widget(user_label)
        root.add_widget(top_bar)

        # اسکرول ماژول‌ها برای تبلت و موبایل
        scroll = ScrollView(size_hint=(1, 1))
        grid = MDGridLayout(
            cols=2,
            spacing=dp(15),
            padding=dp(20),
            size_hint_y=None
        )
        grid.bind(minimum_height=grid.setter('height'))

        role = user.get("role", "admin")

        if role == "admin":
            modules = [
                ("حضور و غیاب QR", "qrcode-scan", [0.1, 0.7, 0.3, 1], "qr_screen"),
                ("مدیریت بازیکنان", "account-group", [0.1, 0.5, 0.9, 1], "players_screen"),
                ("کادر فنی و مربیان", "whistle", [0.9, 0.5, 0.1, 1], "coaches_screen"),
                ("امور مالی و شهریه", "cash-multiple", [0.8, 0.2, 0.5, 1], "finance_screen"),
                ("اردوهای آکادمی", "bus-school", [0.2, 0.6, 0.8, 1], "camps_screen"),
                ("مسابقات و تمرینات", "soccer", [0.3, 0.8, 0.5, 1], "matches_screen"),
                ("چاپ و صدور گزارش‌ها", "file-pdf-box", [0.8, 0.1, 0.3, 1], "exports_screen"),
            ]
        elif role == "coach":
            modules = [
                ("حضور و غیاب QR", "qrcode-scan", [0.1, 0.7, 0.3, 1], "qr_screen"),
                ("لیست شاگردان من", "account-group", [0.1, 0.5, 0.9, 1], "players_screen"),
                ("تمرینات و مسابقات", "soccer", [0.3, 0.8, 0.5, 1], "matches_screen"),
                ("چالش‌های ورزشی", "trophy-award", [0.9, 0.6, 0.1, 1], "camps_screen"),
                ("فیش حقوقی من", "cash-check", [0.8, 0.2, 0.5, 1], "finance_screen"),
            ]
        else: # player & family
            modules = [
                ("کارت عضویت دیجیتال", "card-account-details", [0.1, 0.5, 0.9, 1], "players_screen"),
                ("وضعیت شهریه و تسویه", "cash-check", [0.1, 0.7, 0.3, 1], "finance_screen"),
                ("چالش‌ها و تمرینات", "trophy", [0.9, 0.5, 0.1, 1], "camps_screen"),
                ("اردوهای فعال", "bus", [0.2, 0.6, 0.8, 1], "camps_screen"),
            ]

        for title_text, icon_name, bg_color, target_screen in modules:
            card_btn = MDCard(
                orientation="vertical",
                padding=dp(15),
                spacing=dp(10),
                size_hint=(1, None),
                height=dp(125),
                radius=[dp(15)],
                elevation=3,
                md_bg_color=[0.08, 0.13, 0.22, 1],
                ripple_behavior=True,
                on_release=lambda x, s=target_screen: self.navigate_to(s)
            )

            icon_box = MDBoxLayout(
                size_hint=(None, None),
                size=(dp(50), dp(50)),
                pos_hint={"center_x": 0.5},
                radius=[dp(25)],
                md_bg_color=bg_color
            )
            icon = MDIconButton(
                icon=icon_name,
                theme_text_color="Custom",
                text_color=[1, 1, 1, 1],
                pos_hint={"center_x": 0.5, "center_y": 0.5}
            )
            icon_box.add_widget(icon)

            lbl = MDLabel(
                text=fa(title_text),
                halign="center",
                font_name="PersianFont",
                font_style="Subtitle2",
                theme_text_color="Custom",
                text_color=[1, 1, 1, 1]
            )

            card_btn.add_widget(icon_box)
            card_btn.add_widget(lbl)
            grid.add_widget(card_btn)

        scroll.add_widget(grid)
        root.add_widget(scroll)
        self.add_widget(root)

    def navigate_to(self, screen_name):
        app = MDApp.get_running_app()
        if app.root.has_screen(screen_name):
            app.root.current = screen_name
        else:
            MDSnackbar(
                MDLabel(text=fa("صفحه مورد نظر یافت نشد."), font_name="PersianFont")
            ).open()

    def perform_logout(self, *args):
        app = MDApp.get_running_app()
        app.current_user = None
        app.root.current = "login_screen"


# -------------------------------------------------------------
# کلاس اصلی اپلیکیشن باراد (BaradApp) - یکپارچه‌کننده تمام صفحات
# -------------------------------------------------------------
class BaradApp(MDApp):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.current_user = None

    def build(self):
        # ساخت قطعی دیتابیس بدون خطا در آغاز کار
        database.init_db()

        self.theme_cls.theme_style = "Dark"
        self.theme_cls.primary_palette = "Blue"
        self.theme_cls.material_style = "M3"

        sm = ScreenManager(transition=FadeTransition(duration=0.2))

        # ۱. ثبت صفحات پایه
        sm.add_widget(ActivationScreen(name="activation_screen"))
        sm.add_widget(LoginScreen(name="login_screen"))
        sm.add_widget(DashboardScreen(name="dashboard_screen"))

        # ۲. ثبت تمام صفحات ماژول‌های پروژه
        sm.add_widget(PlayersScreen(name="players_screen"))
        sm.add_widget(QRAttendanceScreen(name="qr_screen"))
        sm.add_widget(CoachesScreen(name="coaches_screen"))
        sm.add_widget(FinanceScreen(name="finance_screen"))
        sm.add_widget(CampsScreen(name="camps_screen"))
        sm.add_widget(MatchesScreen(name="matches_screen"))
        sm.add_widget(ExportsScreen(name="exports_screen"))

        # مدیریت دکمه بازگشت فیزیکی گوشی
        Window.bind(on_keyboard=self.on_hardware_back_button)

        # هدایت اولیه بر اساس فعال‌سازی قبلی
        conn = database.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT is_activated FROM app_settings WHERE id = 1;")
        row = cursor.fetchone()
        conn.close()

        if row and row[0] == 1:
            sm.current = "login_screen"
        else:
            sm.current = "activation_screen"

        return sm

    def on_hardware_back_button(self, window, key, *args):
        if key == 27:
            if self.root.current == "dashboard_screen":
                return False  # خروج از اپلیکیشن
            elif self.root.current in ["login_screen", "activation_screen"]:
                return False
            else:
                self.root.current = "dashboard_screen"
                return True
        return False


if __name__ == "__main__":
    BaradApp().run()