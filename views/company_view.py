import customtkinter as ctk
from tkinter import ttk, messagebox
import pandas as pd

class CompanyFormDialog(ctk.CTkToplevel):
    """업체 등록/수정을 위한 팝업 창"""
    def __init__(self, parent, data_manager, company_id=None):
        super().__init__(parent)
        self.data_manager = data_manager
        self.company_id = company_id # None이면 신규 등록, 값이 있으면 수정
        self.parent_view = parent
        
        # 윈도우 설정
        title = "업체 수정" if company_id else "신규 업체 등록"
        self.title(title)
        self.geometry("400x600")
        self.resizable(False, False)
        
        # 모달 설정 (팝업이 켜진 동안 뒤 화면 클릭 방지)
        self.transient(parent)
        self.grab_set()
        
        self.setup_ui()
        if company_id:
            self.load_data()
        else:
            self.generate_new_id()

    def setup_ui(self):
        self.entries = {}
        fields = [
            ("업체ID", "자동 생성됨"), ("업체명", ""), ("국가", ""), 
            ("주소", ""), ("담당자", ""), ("전화번호", ""), ("이메일", ""),
            ("통화", "USD/KRW"), ("운송방법", "DHL/FedEx"), ("운송계정", "")
        ]

        # 입력 필드 배치
        for i, (label, placeholder) in enumerate(fields):
            row = ctk.CTkFrame(self, fg_color="transparent")
            row.pack(fill="x", pady=5, padx=20)
            ctk.CTkLabel(row, text=label, width=80, anchor="w").pack(side="left")
            entry = ctk.CTkEntry(row, placeholder_text=placeholder)
            entry.pack(side="left", fill="x", expand=True)
            
            if label == "업체ID":
                entry.configure(state="disabled")
            
            self.entries[label] = entry

        # 특이사항
        ctk.CTkLabel(self, text="특이사항", anchor="w").pack(fill="x", padx=20, pady=(10, 0))
        self.note_text = ctk.CTkTextbox(self, height=80)
        self.note_text.pack(fill="x", padx=20, pady=5)

        # 저장 버튼
        ctk.CTkButton(self, text="저 장", command=self.save_data, fg_color="#1f538d", height=40).pack(fill="x", padx=20, pady=20)

    def generate_new_id(self):
        df = self.data_manager.load_data("company_path")
        max_num = 0
        if not df.empty and "업체ID" in df.columns:
            for existing_id in df["업체ID"].astype(str):
                if existing_id.isdigit():
                    try:
                        if int(existing_id) > max_num: max_num = int(existing_id)
                    except: continue
        new_id = f"{max_num + 1:06d}"
        
        entry = self.entries["업체ID"]
        entry.configure(state="normal")
        entry.insert(0, new_id)
        entry.configure(state="disabled")

    def load_data(self):
        """수정 시 기존 데이터 채우기"""
        df = self.data_manager.load_data("company_path")
        row = df[df["업체ID"].astype(str) == str(self.company_id)]
        if row.empty: return
        
        data = row.iloc[0]
        for key, entry in self.entries.items():
            val = data.get(key, "")
            if pd.isna(val): val = ""
            
            if key == "업체ID":
                entry.configure(state="normal")
                entry.delete(0, "end")
                entry.insert(0, str(val))
                entry.configure(state="disabled")
            else:
                entry.delete(0, "end")
                entry.insert(0, str(val))
        
        note = data.get("특이사항", "")
        if pd.notna(note):
            self.note_text.insert("1.0", str(note))

    def save_data(self):
        name = self.entries["업체명"].get()
        if not name:
            messagebox.showwarning("경고", "업체명은 필수입니다.")
            return

        df = self.data_manager.load_data("company_path")
        current_id = self.entries["업체ID"].get()
        
        new_data = {k: v.get() for k, v in self.entries.items()}
        new_data["특이사항"] = self.note_text.get("1.0", "end-1c")

        if self.company_id: # 수정 모드
            idx = df.index[df["업체ID"].astype(str) == str(current_id)].tolist()
            if idx:
                for col, val in new_data.items():
                    df.at[idx[0], col] = val
        else: # 신규 모드
            new_row = pd.DataFrame([new_data])
            df = pd.concat([df, new_row], ignore_index=True)

        if self.data_manager.save_data("company_path", df):
            messagebox.showinfo("완료", "저장되었습니다.")
            self.parent_view.load_list() # 부모 뷰 리프레시
            self.destroy()


class CompanyView(ctk.CTkFrame):
    def __init__(self, parent, data_manager):
        super().__init__(parent, fg_color="transparent")
        self.data_manager = data_manager
        self.setup_ui()
        self.load_list()

    def setup_ui(self):
        # 상단 헤더 (타이틀 + 버튼)
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", pady=(0, 10))
        
        ctk.CTkLabel(header, text="업체 관리", font=("Arial", 24, "bold")).pack(side="left")
        
        btn_frame = ctk.CTkFrame(header, fg_color="transparent")
        btn_frame.pack(side="right")
        
        ctk.CTkButton(btn_frame, text="신규 등록", width=100, fg_color="#1f538d", command=self.open_add_dialog).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="수 정", width=80, fg_color="#229A66", command=self.open_edit_dialog).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="삭 제", width=80, fg_color="#C0392B", hover_color="#A93226", command=self.delete_data).pack(side="left", padx=5)

        # 메인 리스트 (꽉 채우기)
        list_frame = ctk.CTkFrame(self, fg_color="#2b2b2b", corner_radius=10)
        list_frame.pack(fill="both", expand=True)

        columns = ("업체ID", "업체명", "국가", "담당자", "전화번호", "이메일", "비고")
        self.tree = ttk.Treeview(list_frame, columns=columns, show="headings", style="Treeview")
        
        # 컬럼 설정 (비율로 넓게)
        self.tree.heading("업체ID", text="ID")
        self.tree.column("업체ID", width=80, anchor="center")
        self.tree.heading("업체명", text="업체명")
        self.tree.column("업체명", width=250)
        self.tree.heading("국가", text="국가")
        self.tree.column("국가", width=100, anchor="center")
        self.tree.heading("담당자", text="담당자")
        self.tree.column("담당자", width=120, anchor="center")
        self.tree.heading("전화번호", text="전화번호")
        self.tree.column("전화번호", width=150)
        self.tree.heading("이메일", text="이메일")
        self.tree.column("이메일", width=200)
        self.tree.heading("비고", text="비고")
        self.tree.column("비고", width=150)

        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True, padx=5, pady=5)
        scrollbar.pack(side="right", fill="y")
        
        # 더블클릭 시 수정 창 열기
        self.tree.bind("<Double-1>", lambda e: self.open_edit_dialog())

    def load_list(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        df = self.data_manager.load_data("company_path")
        if df.empty: return

        cols = ["업체ID", "업체명", "국가", "담당자", "전화번호", "이메일", "특이사항"]
        for _, row in df.iterrows():
            vals = [row.get(c, "") for c in cols]
            self.tree.insert("", "end", values=vals)

    def open_add_dialog(self):
        CompanyFormDialog(self, self.data_manager, company_id=None)

    def open_edit_dialog(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("알림", "수정할 업체를 선택하세요.")
            return
        
        company_id = self.tree.item(selected[0], "values")[0]
        CompanyFormDialog(self, self.data_manager, company_id=company_id)

    def delete_data(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("알림", "삭제할 업체를 선택하세요.")
            return
        
        company_id = self.tree.item(selected[0], "values")[0]
        if not messagebox.askyesno("확인", f"ID: {company_id} 업체를 삭제하시겠습니까?"):
            return
            
        df = self.data_manager.load_data("company_path")
        df = df[df["업체ID"].astype(str) != str(company_id)]
        
        if self.data_manager.save_data("company_path", df):
            messagebox.showinfo("완료", "삭제되었습니다.")
            self.load_list()