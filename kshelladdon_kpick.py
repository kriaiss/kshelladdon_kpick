from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
                             QLabel, QColorDialog, QFrame, QApplication)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QColor
from AppKit import NSColorSampler

class ColorCard(QFrame):
    def __init__(self, label, color_code, parent=None):
        super().__init__(parent)
        card_layout = QHBoxLayout(self)
        card_layout.setContentsMargins(10, 5, 10, 5)
        
        self.label = QLabel(f"{label}: {color_code}")
        self.label.setObjectName("ColorCardLabel")
        
        self.copy_btn = QPushButton("copy")
        self.copy_btn.setObjectName("CardCopyBtn")
        self.copy_btn.setFixedWidth(60)
        self.copy_btn.setFixedHeight(22)
        self.copy_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.copy_btn.clicked.connect(lambda: self.copy_and_hide(color_code))
        
        card_layout.addWidget(self.label)
        card_layout.addStretch()
        card_layout.addWidget(self.copy_btn)

    def copy_and_hide(self, color_code):
        QApplication.clipboard().setText(color_code)
        win = self.window()
        if win:
            if hasattr(win, 'ktools'):
                win.ktools.toggle_plugin("kshell")
            elif hasattr(win, 'hide_anim'):
                win.hide_anim()
            else:
                win.hide()

class KPickTab(QWidget):
    def __init__(self):
        super().__init__()
        
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(20, 25, 20, 20)
        self.main_layout.setSpacing(15)

        self.preview = QFrame()
        self.preview.setFixedSize(90, 90)
        self.preview.setStyleSheet("background: #007AFF; border-radius: 45px; border: 3px solid rgba(255,255,255,30);")
        self.main_layout.addWidget(self.preview, 0, Qt.AlignmentFlag.AlignCenter)

        self.btn_sampler = QPushButton("native sampler")
        self.btn_sampler.setObjectName("PickBtn")
        self.btn_sampler.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_sampler.clicked.connect(self.run_native_picker)
        self.main_layout.addWidget(self.btn_sampler)

        self.btn_palette = QPushButton("palette")
        self.btn_palette.setObjectName("PickBtn")
        self.btn_palette.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_palette.clicked.connect(self.open_dialog)
        self.main_layout.addWidget(self.btn_palette)

        self.cards_layout = QVBoxLayout()
        self.main_layout.addLayout(self.cards_layout)
        
        self.main_layout.addStretch()
        self.sampler = None
        
        self.update_formats(QColor("#007AFF"))
        self.update_display()

    def update_display(self):
        try:
            import AppKit
            defaults = AppKit.NSUserDefaults.standardUserDefaults()
            is_dark = defaults.stringForKey_("AppleInterfaceStyle") == "Dark" if defaults else True
            text = "#ffffff" if is_dark else "#000000"
            btn_bg = "rgba(255, 255, 255, 15)" if is_dark else "rgba(0, 0, 0, 10)"
            
            self.setStyleSheet(f"""
            QPushButton#PickBtn {{
                background: {btn_bg};
                color: {text};
                border-radius: 12px;
                padding: 10px;
                font-family: 'Menlo';
                border: none;
            }}
            QPushButton#PickBtn:hover {{ background: rgba(128, 128, 128, 40); }}
            
            QPushButton#CardCopyBtn {{
                background: {btn_bg};
                color: {text};
                border-radius: 6px;
                padding: 4px;
                font-family: 'Menlo';
                font-size: 11px;
                border: none;
            }}
            QPushButton#CardCopyBtn:hover {{ background: rgba(128, 128, 128, 40); }}

            QLabel#ColorCardLabel {{
                font-family: 'Menlo';
                font-size: 13px;
                font-weight: bold;
                color: {text};
            }}
            """)
        except:
            pass

    def run_native_picker(self):
        if self.window() and hasattr(self.window(), 'hide_anim'):
            self.window().hide_anim()
        
        QTimer.singleShot(250, self._launch_sampler)

    def _launch_sampler(self):
        # apple color picker is a total black box
        self.sampler = NSColorSampler.alloc().init()
        self.sampler.showSamplerWithSelectionHandler_(self.handle_native_color)

    def handle_native_color(self, ns_color):
        if ns_color:
            r = int(ns_color.redComponent() * 255)
            g = int(ns_color.greenComponent() * 255)
            b = int(ns_color.blueComponent() * 255)
            QTimer.singleShot(0, lambda: self.update_formats(QColor(r, g, b)))
        
        if self.window() and hasattr(self.window(), 'ktools'):
            QTimer.singleShot(100, lambda: self.window().ktools.toggle_plugin("kshell"))

    def open_dialog(self):
        color = QColorDialog.getColor(options=QColorDialog.ColorDialogOption.DontUseNativeDialog)
        if color.isValid(): 
            self.update_formats(color)

    def calculate_cmyk(self, color):
        r, g, b = color.red() / 255.0, color.green() / 255.0, color.blue() / 255.0
        k = 1.0 - max(r, g, b)
        if k == 1.0:
            return 0, 0, 0, 100
        
        c = int((1.0 - r - k) / (1.0 - k) * 100)
        m = int((1.0 - g - k) / (1.0 - k) * 100)
        y = int((1.0 - b - k) / (1.0 - k) * 100)
        k = int(k * 100)
        return c, m, y, k

    def update_formats(self, color):
        self.preview.setStyleSheet(
            f"background: {color.name()}; border-radius: 45px; border: 3px solid rgba(255,255,255,30);"
        )
        
        while self.cards_layout.count():
            item = self.cards_layout.takeAt(0)
            if item.widget(): 
                item.widget().deleteLater()

        self.cards_layout.addWidget(ColorCard("HEX", color.name().upper(), self))
        self.cards_layout.addWidget(ColorCard("RGB", f"rgb({color.red()}, {color.green()}, {color.blue()})", self))
        
        h, s, l, _ = color.getHsl()
        h = max(0, h)
        s_pct = int((s / 255.0) * 100)
        l_pct = int((l / 255.0) * 100)
        self.cards_layout.addWidget(ColorCard("HSL", f"hsl({h}, {s_pct}%, {l_pct}%)", self))
        
        c, m, y, k = self.calculate_cmyk(color)
        self.cards_layout.addWidget(ColorCard("CMYK", f"cmyk({c}%, {m}%, {y}%, {k}%)", self))

class Plugin:
    def __init__(self, ktools):
        self.ktools = ktools
        self.name = "kshelladdon_kpick"
        self.widget = None
        QTimer.singleShot(500, self.register)

    def get_actions(self):
        return []
        
    def update_theme(self):
        if self.widget and hasattr(self.widget, "update_display"):
            self.widget.update_display()

    def unload(self):
        if self.widget:
            kshell_plugin = self.ktools.plugins.get("kshell")
            if kshell_plugin and hasattr(kshell_plugin, "shell") and kshell_plugin.shell:
                kshell_plugin.shell.unregister_tab("kpick")
                
            try:
                while self.widget.cards_layout.count():
                    item = self.widget.cards_layout.takeAt(0)
                    if item.widget():
                        item.widget().deleteLater()
                self.widget.deleteLater()
            except Exception:
                pass
            self.widget = None

    def register(self):
        try:
            kshell_plugin = self.ktools.plugins.get("kshell")
            if kshell_plugin and hasattr(kshell_plugin, "shell") and kshell_plugin.shell:
                if not self.widget:
                    self.widget = KPickTab()
                    kshell_plugin.shell.register_tab("kpick", "picker", self.widget)
            else:
                QTimer.singleShot(500, self.register)
        except Exception:
            pass