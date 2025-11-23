import customtkinter as ctk
from tkinter import ttk

# 분리된 모듈 임포트
from config_manager import ConfigManager
from data_manager import DataManager
from views.company_view import CompanyView
from views.quote_view import QuoteView
from views.order_view import OrderView # [추가됨]
from views.settings_view import SettingsView

class ERPSystem(ctk.CTk):
    def __init__(self):
        super().__init__()

        # 1. 기본 설정
        self.title("Simple ERP System (Refactored)")
        self.geometry("1200x800")
        ctk.set_appearance_mode("Dark")
        ctk.set_default_color_theme("blue")
        
        # 2. 매니저 초기화
        self.config_manager = ConfigManager()
        self.data_manager = DataManager(self.config_manager.config)
        self.data_manager.initialize_files()

        # 3. 레이아웃
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        self.setup_treeview_style()
        self.create_sidebar()
        
        # 메인 컨텐츠 프레임
        self.main_frame = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.main_frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        
        # 초기 화면
        self.show_settings()

    def setup_treeview_style(self):
        style = ttk.Style()
        style.theme_use("default")
        
        style.configure("Treeview", 
                        background="#2b2b2b", 
                        foreground="white", 
                        fieldbackground="#2b2b2b", 
                        rowheight=35,
                        font=("Arial", 14))
        
        style.configure("Treeview.Heading", 
                        background="#1f538d", 
                        foreground="white", 
                        font=("Arial", 15, "bold"))
        
        style.map("Treeview", background=[("selected", "#1f538d")])

    def create_sidebar(self):
        sidebar = ctk.CTkFrame(self, width=200, corner_radius=0)
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_rowconfigure(7, weight=1)

        ctk.CTkLabel(sidebar, text="My ERP", font=ctk.CTkFont(size=24, weight="bold")).grid(row=0, column=0, padx=20, pady=(30, 20))

        menus = [
            ("업체 관리", self.show_company),
            ("견적 관리", self.show_quote),
            ("주문 관리", self.show_order),
            ("출고 관리", self.show_shipment),
            ("RMA 관리", self.show_rma),
            ("설    정", self.show_settings)
        ]

        for i, (text, cmd) in enumerate(menus):
            ctk.CTkButton(sidebar, text=text, command=cmd, font=ctk.CTkFont(size=14, weight="bold"), 
                          height=45, fg_color="transparent", anchor="w", 
                          text_color=("gray10", "#DCE4EE"), hover_color=("gray70", "gray25")).grid(row=i+1, column=0, padx=10, pady=5, sticky="ew")

    def switch_view(self, view_class, **kwargs):
        """화면 전환 헬퍼 함수"""
        for widget in self.main_frame.winfo_children():
            widget.destroy()
        
        view = view_class(self.main_frame, **kwargs)
        view.pack(fill="both", expand=True)

    def show_company(self):
        self.switch_view(CompanyView, data_manager=self.data_manager)
    
    def show_quote(self):
        self.switch_view(QuoteView, data_manager=self.data_manager)

    def show_order(self):
        self.switch_view(OrderView, data_manager=self.data_manager)

    def show_settings(self):
        self.switch_view(SettingsView, config_manager=self.config_manager, data_manager=self.data_manager)

    # --- Placeholder Views ---
    def show_placeholder(self, title):
        for widget in self.main_frame.winfo_children(): widget.destroy()
        ctk.CTkLabel(self.main_frame, text=title, font=("Arial", 24, "bold")).pack(pady=20, anchor="w")
        ctk.CTkLabel(self.main_frame, text="개발 예정입니다.", font=("Arial", 14)).pack(pady=10)

    def show_shipment(self): self.show_placeholder("출고 관리")
    def show_rma(self): self.show_placeholder("RMA 관리")

if __name__ == "__main__":
    app = ERPSystem()
    app.mainloop()