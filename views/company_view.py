import customtkinter as ctk
from tkinter import ttk, messagebox
import pandas as pd

class CompanyView(ctk.CTkFrame):
    def __init__(self, parent, data_manager):
        super().__init__(parent, fg_color="transparent")
        self.data_manager = data_manager
        
        # 레이아웃 구성
        self.setup_ui()
        
        # 데이터 로드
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
        
        ctk.CTkLabel(input_frame, text="업체 정보 입력", font=("Arial", 16, "bold")).pack(pady=15)

        self.entries = {}
        fields = [
            ("업체ID", "자동 생성됨"), ("업체명", ""), ("국가", ""), 
            ("주소", ""), ("담당자", ""), ("전화번호", ""), ("이메일", ""),
            ("통화", "USD/KRW"), ("운송방법", "DHL/FedEx"), ("운송계정", "")
        ]

        for label, placeholder in fields:
            row = ctk.CTkFrame(input_frame, fg_color="transparent")
            row.pack(fill="x", pady=2, padx=10)
            ctk.CTkLabel(row, text=label, width=80, anchor="w").pack(side="left")
            
            entry = ctk.CTkEntry(row, placeholder_text=placeholder, height=30)
            entry.pack(side="left", fill="x", expand=True)
            
            if label == "업체ID":
                entry.configure(state="disabled") # ID는 수정 불가
                
            self.entries[label] = entry
        
        ctk.CTkLabel(input_frame, text="특이사항", anchor="w").pack(fill="x", padx=10, pady=(10, 0))
        self.note_text = ctk.CTkTextbox(input_frame, height=80)
        self.note_text.pack(fill="x", padx=10, pady=5)

        # --- 버튼 영역 (수정/삭제 추가) ---
        btn_frame = ctk.CTkFrame(input_frame, fg_color="transparent")
        btn_frame.pack(pady=20, fill="x", padx=10)
        
        # 상단: 초기화 / 신규등록
        grid_top = ctk.CTkFrame(btn_frame, fg_color="transparent")
        grid_top.pack(fill="x", pady=2)
        ctk.CTkButton(grid_top, text="초기화", width=100, fg_color="gray", command=self.clear_inputs).pack(side="left", padx=(0, 5), expand=True)
        ctk.CTkButton(grid_top, text="신규 등록", width=100, fg_color="#1f538d", command=self.add_data).pack(side="left", padx=(5, 0), expand=True)

        # 하단: 수정 / 삭제
        grid_bottom = ctk.CTkFrame(btn_frame, fg_color="transparent")
        grid_bottom.pack(fill="x", pady=5)
        ctk.CTkButton(grid_bottom, text="수 정", width=100, fg_color="#229A66", command=self.update_data).pack(side="left", padx=(0, 5), expand=True)
        ctk.CTkButton(grid_bottom, text="삭 제", width=100, fg_color="#C0392B", hover_color="#A93226", command=self.delete_data).pack(side="left", padx=(5, 0), expand=True)

    def create_list_view(self, parent):
        list_frame = ctk.CTkFrame(parent, fg_color="#2b2b2b", corner_radius=10)
        list_frame.pack(side="right", fill="both", expand=True)

        columns = ("업체ID", "업체명", "국가", "담당자", "전화번호", "이메일")
        self.tree = ttk.Treeview(list_frame, columns=columns, show="headings", style="Treeview")
        
        self.tree.heading("업체ID", text="ID")
        self.tree.column("업체ID", width=80, anchor="center") 
        self.tree.heading("업체명", text="업체명")
        self.tree.column("업체명", width=180)
        self.tree.heading("국가", text="국가")
        self.tree.column("국가", width=100, anchor="center")
        self.tree.heading("담당자", text="담당자")
        self.tree.column("담당자", width=120, anchor="center")
        self.tree.heading("전화번호", text="전화번호")
        self.tree.column("전화번호", width=150)
        self.tree.heading("이메일", text="이메일")
        self.tree.column("이메일", width=200)

        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True, padx=5, pady=5)
        scrollbar.pack(side="right", fill="y")

        # [추가됨] 리스트 선택 이벤트 연결
        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)

    def clear_inputs(self):
        """입력 폼 초기화"""
        for key, entry in self.entries.items():
            if key == "업체ID":
                entry.configure(state="normal")
                entry.delete(0, "end")
                entry.configure(state="disabled")
            else:
                entry.delete(0, "end")
        self.note_text.delete("1.0", "end")
        
        # 선택 해제
        if self.tree.selection():
            self.tree.selection_remove(self.tree.selection())

    def load_list(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        df = self.data_manager.load_data("company_path")
        if df.empty: return

        display_cols = ["업체ID", "업체명", "국가", "담당자", "전화번호", "이메일"]
        for _, row in df.iterrows():
            values = [row.get(col, "") for col in display_cols]
            self.tree.insert("", "end", values=values)

    def on_tree_select(self, event):
        """리스트에서 항목 선택 시 입력 폼에 데이터 채우기"""
        selected_item = self.tree.selection()
        if not selected_item:
            return
        
        # Treeview에서 기본 정보 가져오기
        values = self.tree.item(selected_item, "values")
        if not values: return
        
        selected_id = values[0] # 업체ID
        
        # 엑셀 전체 데이터에서 해당 ID 검색 (Treeview에 없는 주소, 특이사항 등을 가져오기 위해)
        df = self.data_manager.load_data("company_path")
        row_data = df[df["업체ID"].astype(str) == str(selected_id)]
        
        if row_data.empty:
            return
            
        row_data = row_data.iloc[0] # Series 객체
        
        # 입력 폼 채우기
        self.clear_inputs() # 먼저 비우고
        
        for key, entry in self.entries.items():
            val = row_data.get(key, "")
            # NaN 값 처리
            if pd.isna(val): val = ""
            
            if key == "업체ID":
                entry.configure(state="normal")
                entry.insert(0, str(val))
                entry.configure(state="disabled")
            else:
                entry.insert(0, str(val))
                
        # 특이사항 채우기
        note = row_data.get("특이사항", "")
        if pd.isna(note): note = ""
        self.note_text.insert("1.0", str(note))

    def generate_new_id(self, df):
        if df.empty or "업체ID" not in df.columns:
            return "000001"
        
        max_num = 0
        for existing_id in df["업체ID"].astype(str):
            if existing_id.isdigit():
                try:
                    num = int(existing_id)
                    if num > max_num:
                        max_num = num
                except:
                    continue
        return f"{max_num + 1:06d}"

    def add_data(self):
        """신규 등록"""
        name = self.entries["업체명"].get()
        if not name:
            messagebox.showwarning("경고", "업체명은 필수 입력 항목입니다.")
            return

        df = self.data_manager.load_data("company_path")
        new_id = self.generate_new_id(df)

        new_data = {k: v.get() for k, v in self.entries.items()}
        new_data["업체ID"] = new_id 
        new_data["특이사항"] = self.note_text.get("1.0", "end-1c")

        new_row = pd.DataFrame([new_data])
        df = pd.concat([df, new_row], ignore_index=True)
        
        if self.data_manager.save_data("company_path", df):
            messagebox.showinfo("성공", f"신규 업체가 등록되었습니다.\n(ID: {new_id})")
            self.clear_inputs()
            self.load_list()

    def update_data(self):
        """수정"""
        current_id = self.entries["업체ID"].get()
        if not current_id:
            messagebox.showwarning("경고", "수정할 업체를 리스트에서 선택해주세요.")
            return
            
        df = self.data_manager.load_data("company_path")
        
        # 해당 ID가 존재하는 행의 인덱스 찾기
        idx = df.index[df["업체ID"].astype(str) == current_id].tolist()
        
        if not idx:
            messagebox.showerror("에러", "해당 ID의 데이터를 찾을 수 없습니다.")
            return
            
        idx = idx[0] # 첫 번째 매칭되는 인덱스
        
        # 데이터 업데이트
        for key, entry in self.entries.items():
            if key == "업체ID": continue # ID는 변경 안함
            df.at[idx, key] = entry.get()
            
        df.at[idx, "특이사항"] = self.note_text.get("1.0", "end-1c")
        
        if self.data_manager.save_data("company_path", df):
            messagebox.showinfo("성공", "업체 정보가 수정되었습니다.")
            self.clear_inputs()
            self.load_list()

    def delete_data(self):
        """삭제"""
        current_id = self.entries["업체ID"].get()
        if not current_id:
            messagebox.showwarning("경고", "삭제할 업체를 리스트에서 선택해주세요.")
            return
            
        if not messagebox.askyesno("확인", f"정말로 삭제하시겠습니까?\nID: {current_id}"):
            return

        df = self.data_manager.load_data("company_path")
        
        # 해당 ID가 아닌 행들만 남기기 (삭제 효과)
        df = df[df["업체ID"].astype(str) != current_id]
        
        if self.data_manager.save_data("company_path", df):
            messagebox.showinfo("성공", "업체 정보가 삭제되었습니다.")
            self.clear_inputs()
            self.load_list()