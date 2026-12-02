# -*- coding: utf-8 -*-
"""
TRIGER RAM V2
Offline-first Kivy prototype.
Local-only features: profile/TR ID, QR payload text, local chat/groups,
PIN gate, status, notes, JSON backup, Tajik/Russian language switch.
Not implemented yet: device-to-device transport, QR camera scanning,
Wi-Fi Direct/Bluetooth mesh, remote chat sync, real file transfer.
"""
import json
import os
import uuid
import hashlib
from datetime import datetime
from kivy.app import App
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.popup import Popup
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.core.window import Window

Window.clearcolor = (0.035, 0.045, 0.07, 1)

TEXT = {
    "tg": {
        "title": "TRIGER RAM V2", "chats": "Чатҳо", "profile": "Профил",
        "notes": "Қайдҳо", "status": "Ҳолат", "settings": "Танзимот",
        "name": "Ном", "birthday": "Санаи таваллуд (DD.MM.YYYY)",
        "save": "Нигоҳ доштан", "new_chat": "Паёми нав",
        "send": "Фиристодан", "group": "Гурӯҳи нав", "note": "Қайди нав",
        "pin": "PIN", "unlock": "Кушодан", "language": "Забон",
        "backup": "Сохтани нусхаи эҳтиётӣ", "qr": "Маълумоти QR",
        "offline": "Офлайн — танҳо дар ҳамин телефон",
        "empty": "Ҳоло чизе нест."
    },
    "ru": {
        "title": "TRIGER RAM V2", "chats": "Чаты", "profile": "Профиль",
        "notes": "Заметки", "status": "Статус", "settings": "Настройки",
        "name": "Имя", "birthday": "Дата рождения (DD.MM.YYYY)",
        "save": "Сохранить", "new_chat": "Новое сообщение",
        "send": "Отправить", "group": "Новая группа", "note": "Новая заметка",
        "pin": "PIN", "unlock": "Открыть", "language": "Язык",
        "backup": "Создать резервную копию", "qr": "Данные QR",
        "offline": "Офлайн — только на этом телефоне",
        "empty": "Пока пусто."
    }
}

def default_data():
    return {
        "local_uuid": str(uuid.uuid4()),
        "tr_id": "TR-" + datetime.now().strftime("%Y%m%d") + "-" + uuid.uuid4().hex[:6].upper(),
        "name": "", "birthday": "", "pin_hash": "",
        "language": "tg", "messages": [], "groups": [], "notes": [],
        "status": "Available"
    }

class TRApp(App):
    def build(self):
        self.title = "TRIGER RAM V2"
        self.data_path = os.path.join(self.user_data_dir, "triger_ram_data.json")
        self.data = self.load_data()
        self.t = TEXT.get(self.data.get("language", "tg"), TEXT["tg"])
        self.sm = ScreenManager()
        self.locked = bool(self.data.get("pin_hash"))
        self.show_home()
        if self.locked:
            self.show_pin()
        return self.sm

    def load_data(self):
        try:
            with open(self.data_path, "r", encoding="utf-8") as f:
                d = json.load(f)
            base = default_data()
            base.update(d)
            return base
        except Exception:
            return default_data()

    def save_data(self):
        os.makedirs(self.user_data_dir, exist_ok=True)
        with open(self.data_path, "w", encoding="utf-8") as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)

    def label(self, text, size=16, height=dp(42)):
        return Label(text=text, size_hint_y=None, height=height, color=(0.92,0.95,1,1),
                     font_size=size, halign="center", valign="middle")

    def btn(self, text, callback, height=dp(46)):
        b = Button(text=text, size_hint_y=None, height=height,
                   background_normal="", background_color=(0.12,0.32,0.55,1),
                   color=(1,1,1,1), font_size=dp(15))
        b.bind(on_release=lambda *_: callback())
        return b

    def field(self, hint, text=""):
        return TextInput(hint_text=hint, text=text, multiline=False,
                         size_hint_y=None, height=dp(44), padding=dp(10),
                         background_color=(0.10,0.13,0.19,1),
                         foreground_color=(1,1,1,1), hint_text_color=(0.6,0.67,0.76,1))

    def page(self, heading):
        s = Screen(name=heading)
        outer = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(8))
        outer.add_widget(self.label("TRIGER RAM V2  •  " + heading, 19, dp(48)))
        scroll = ScrollView()
        body = BoxLayout(orientation="vertical", spacing=dp(8), size_hint_y=None)
        body.bind(minimum_height=body.setter("height"))
        scroll.add_widget(body)
        outer.add_widget(scroll)
        nav = GridLayout(cols=5, size_hint_y=None, height=dp(48), spacing=dp(4))
        for name, title in [("chats",self.t["chats"]),("profile",self.t["profile"]),
                            ("notes",self.t["notes"]),("status",self.t["status"]),
                            ("settings",self.t["settings"])]:
            nav.add_widget(self.btn(title, lambda n=name: self.go(n), dp(44)))
        outer.add_widget(nav)
        s.add_widget(outer)
        s.body = body
        self.sm.add_widget(s)
        return s

    def go(self, name):
        if name not in self.sm.screen_names:
            self.make_page(name)
        self.sm.current = name

    def show_home(self):
        self.make_page("chats")
        self.sm.current = "chats"

    def make_page(self, name):
        if name in self.sm.screen_names:
            self.sm.remove_widget(self.sm.get_screen(name))
        s = self.page(name)
        b = s.body
        if name == "chats":
            b.add_widget(self.label(self.t["offline"], 13, dp(36)))
            b.add_widget(self.btn(self.t["new_chat"], self.new_message))
            b.add_widget(self.btn(self.t["group"], self.new_group))
            if not self.data["messages"] and not self.data["groups"]:
                b.add_widget(self.label(self.t["empty"]))
            for m in self.data["messages"]:
                b.add_widget(self.label(f'{m["time"]} | {m["text"]}', 14, dp(50)))
            for g in self.data["groups"]:
                b.add_widget(self.label("👥 " + g, 14))
        elif name == "profile":
            b.add_widget(self.label("TR ID: " + self.data["tr_id"], 16))
            b.add_widget(self.label("UUID: " + self.data["local_uuid"][:18] + "…", 12))
            self.name_input = self.field(self.t["name"], self.data.get("name",""))
            self.bday_input = self.field(self.t["birthday"], self.data.get("birthday",""))
            b.add_widget(self.name_input); b.add_widget(self.bday_input)
            b.add_widget(self.btn(self.t["save"], self.save_profile))
            b.add_widget(self.btn(self.t["qr"], self.show_qr))
        elif name == "notes":
            b.add_widget(self.btn(self.t["note"], self.new_note))
            for n in self.data["notes"]:
                b.add_widget(self.label(n, 14, dp(52)))
        elif name == "status":
            b.add_widget(self.label("STATUS: " + self.data.get("status","Available")))
            b.add_widget(self.label("RADAR: танҳо намоиши маҳаллӣ; дастгоҳҳои наздикро намеёбад.", 13, dp(60)))
            b.add_widget(self.btn("Available", lambda: self.set_status("Available")))
            b.add_widget(self.btn("Busy", lambda: self.set_status("Busy")))
        elif name == "settings":
            b.add_widget(self.label("TR SECURITY", 18))
            b.add_widget(self.btn("Танзими PIN", self.set_pin))
            b.add_widget(self.btn(self.t["backup"], self.backup))
            b.add_widget(self.label(self.t["language"], 16))
            b.add_widget(self.btn("Тоҷикӣ", lambda: self.set_language("tg")))
            b.add_widget(self.btn("Русский", lambda: self.set_language("ru")))
            b.add_widget(self.label("TR MESH / TR SHARE: барои кори воқеӣ Android API лозим аст.", 13, dp(60)))

    def popup(self, title, content, buttons=None):
        box = BoxLayout(orientation="vertical", padding=dp(10), spacing=dp(8))
        box.add_widget(content)
        if buttons:
            row = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(6))
            for txt, fn in buttons:
                row.add_widget(self.btn(txt, fn))
            box.add_widget(row)
        p = Popup(title=title, content=box, size_hint=(.9,.55))
        return p

    def new_message(self):
        inp = self.field("Матни паём / Текст сообщения")
        p = self.popup(self.t["new_chat"], inp, [
            (self.t["send"], lambda: self.add_message(inp.text, p)),
            ("Бекор", lambda: p.dismiss())
        ])
        p.open()

    def add_message(self, text, popup):
        if text.strip():
            self.data["messages"].append({"text":text.strip(),"time":datetime.now().strftime("%d.%m %H:%M")})
            self.save_data()
            popup.dismiss(); self.make_page("chats"); self.sm.current="chats"

    def new_group(self):
        inp = self.field("Номи гурӯҳ")
        p = self.popup(self.t["group"], inp, [
            ("Сохтан", lambda: self.add_group(inp.text,p)),
            ("Бекор", lambda: p.dismiss())
        ])
        p.open()

    def add_group(self, name, popup):
        if name.strip():
            self.data["groups"].append(name.strip())
            self.save_data(); popup.dismiss(); self.make_page("chats"); self.sm.current="chats"

    def save_profile(self):
        self.data["name"] = self.name_input.text.strip()
        self.data["birthday"] = self.bday_input.text.strip()
        self.save_data()
        self.notice("Профил нигоҳ дошта шуд.")

    def show_qr(self):
        payload = f'TRIGER-RAM|{self.data["tr_id"]}|{self.data.get("name","")}'
        self.notice("Матни барои QR (сканер ҳоло нест):\n" + payload)

    def new_note(self):
        inp = TextInput(hint_text="Матни қайд", multiline=True)
        p = self.popup(self.t["note"], inp, [
            ("Нигоҳ доштан", lambda: self.add_note(inp.text,p)),
            ("Бекор", lambda: p.dismiss())
        ])
        p.open()

    def add_note(self, text, popup):
        if text.strip():
            self.data["notes"].append(text.strip())
            self.save_data(); popup.dismiss(); self.make_page("notes"); self.sm.current="notes"

    def set_status(self, status):
        self.data["status"] = status; self.save_data()
        self.make_page("status"); self.sm.current="status"

    def set_pin(self):
        inp = self.field("PIN-и 4 то 8 рақама")
        p = self.popup("TR SECURITY", inp, [
            ("Сабт", lambda: self.store_pin(inp.text,p)),
            ("Бекор", lambda: p.dismiss())
        ])
        p.open()

    def store_pin(self, pin, popup):
        if pin.isdigit() and 4 <= len(pin) <= 8:
            self.data["pin_hash"] = hashlib.sha256(pin.encode()).hexdigest()
            self.save_data(); popup.dismiss()
            self.notice("PIN сабт шуд. Муҳофизати ибтидоӣ фаъол аст.")
        else:
            self.notice("PIN бояд 4–8 рақам бошад.")

    def show_pin(self):
        scr = Screen(name="lock")
        box = BoxLayout(orientation="vertical", padding=dp(24), spacing=dp(12))
        box.add_widget(self.label("TRIGER RAM — PIN", 20))
        inp = self.field("PIN")
        box.add_widget(inp)
        box.add_widget(self.btn(self.t["unlock"], lambda: self.check_pin(inp.text)))
        scr.add_widget(box)
        self.sm.add_widget(scr); self.sm.current="lock"

    def check_pin(self, pin):
        if hashlib.sha256(pin.encode()).hexdigest() == self.data.get("pin_hash"):
            self.sm.current="chats"
        else:
            self.notice("PIN нодуруст аст.")

    def backup(self):
        path = os.path.join(self.user_data_dir, "TRIGER_RAM_BACKUP.json")
        with open(path,"w",encoding="utf-8") as f:
            json.dump(self.data,f,ensure_ascii=False,indent=2)
        self.notice("Нусхаи эҳтиётӣ сохта шуд:\n" + path)

    def set_language(self, lang):
        self.data["language"] = lang; self.save_data()
        self.t = TEXT[lang]
        for name in ["chats","profile","notes","status","settings"]:
            if name in self.sm.screen_names:
                self.sm.remove_widget(self.sm.get_screen(name))
        self.make_page("chats"); self.sm.current="chats"

    def notice(self, message):
        p = Popup(title="TRIGER RAM", content=self.label(message,14,dp(100)),
                  size_hint=(.88,.4))
        p.open()

if __name__ == "__main__":
    TRApp().run()
