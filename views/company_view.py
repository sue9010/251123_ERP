import customtkinter as ctk
from tkinter import ttk, messagebox
import pandas as pd

class CompanyView(ctk.CTkFrame):
    def __init__(self, parent, data_manager):
        super().__init__(parent, fg_color="transparent")
        self.data_manager = data_manager
        
        # 레이아웃 구성
        self.setup_ui()
        self.load_list()

    def setup_ui(self):
        # 타이틀
        ctk.CTkLabel(self, text="업체 관리 (Company Info)", font=("Arial", 22, "bold")).pack(anchor="w", pady=(0, 20))

        # 컨텐츠 영역 분할
        content_frame = ctk.CTkFrame(self, fg_color="transparent")
        content_frame.pack(fill="both", expand=True)

        # 1. 좌측 입력 폼
        self.create_input_form(content_frame)
        
        # 2. 우측 리스트 (Treeview)
        self.create_list_view(content_frame)

    def create_input_form(self, parent):
        input_frame = ctk.CTkFrame(parent, width=350, corner_radius=10)
        input_frame.pack(side="left", fill="y", padx=(0, 20))
        
        ctk.CTkLabel(input_frame, text="새 업체 등록", font=("Arial", 16, "bold")).pack(pady=15)

        self.entries = {}
        fields = [
            ("업체ID", "Auto or Manual"), ("업체명", ""), ("국가", ""), 
            ("주소", ""), ("담당자", ""), ("전화번호", ""), ("이메일", ""),
            ("통화", "USD/KRW"), ("운송방법", "DHL/FedEx"), ("운송계정", "")
        ]

        for label, placeholder in fields:
            row = ctk.CTkFrame(input_frame, fg_color="transparent")
            row.pack(fill="x", pady=2, padx=10)
            ctk.CTkLabel(row, text=label, width=80, anchor="w").pack(side="left")
            entry = ctk.CTkEntry(row, placeholder_text=placeholder, height=30)
            entry.pack(side="left", fill="x", expand=True)
            self.entries[label] = entry
        
        ctk.CTkLabel(input_frame, text="특이사항", anchor="w").pack(fill="x", padx=10, pady=(10, 0))
        self.note_text = ctk.CTkTextbox(input_frame, height=80)
        self.note_text.pack(fill="x", padx=10, pady=5)

        # 버튼
        btn_frame = ctk.CTkFrame(input_frame, fg_color="transparent")
        btn_frame.pack(pady=20, fill="x")
        ctk.CTkButton(btn_frame, text="초기화", width=80, fg_color="gray", command=self.clear_inputs).pack(side="left", padx=10)
        ctk.CTkButton(btn_frame, text="저 장", width=150, fg_color="#1f538d", command=self.save_data).pack(side="right", padx=10)

    def create_list_view(self, parent):
        list_frame = ctk.CTkFrame(parent, fg_color="#2b2b2b", corner_radius=10)
        list_frame.pack(side="right", fill="both", expand=True)

        columns = ("업체ID", "업체명", "국가", "담당자", "전화번호", "이메일")
        self.tree = ttk.Treeview(list_frame, columns=columns, show="headings", style="Treeview")
        
        self.tree.heading("업체ID", text="ID")
        self.tree.column("업체ID", width=60, anchor="center")
        self.tree.heading("업체명", text="업체명")
        self.tree.column("업체명", width=150)
        self.tree.heading("국가", text="국가")
        self.tree.column("국가", width=80, anchor="center")
        self.tree.heading("담당자", text="담당자")
        self.tree.column("담당자", width=100, anchor="center")
        self.tree.heading("전화번호", text="전화번호")
        self.tree.heading("이메일", text="이메일")

        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True, padx=5, pady=5)
        scrollbar.pack(side="right", fill="y")

    def clear_inputs(self):
        for entry in self.entries.values():
            entry.delete(0, "end")
        self.note_text.delete("1.0", "end")

    def load_list(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        df = self.data_manager.load_data("company_path")
        if df.empty: return

        display_cols = ["업체ID", "업체명", "국가", "담당자", "전화번호", "이메일"]
        for _, row in df.iterrows():
            values = [row.get(col, "") for col in display_cols]
            self.tree.insert("", "end", values=values)

    def save_data(self):
        name = self.entries["업체명"].get()
        if not name:
            messagebox.showwarning("경고", "업체명은 필수 입력 항목입니다.")
            return

        new_data = {k: v.get() for k, v in self.entries.items()}
        new_data["특이사항"] = self.note_text.get("1.0", "end-1c")

        df = self.data_manager.load_data("company_path")
        new_row = pd.DataFrame([new_data])
        df = pd.concat([df, new_row], ignore_index=True)
        
        if self.data_manager.save_data("company_path", df):
            messagebox.showinfo("성공", "업체가 등록되었습니다.")
            self.clear_inputs()
            self.load_list()