import customtkinter as ctk
from tkinter import ttk, messagebox
import pandas as pd
from datetime import datetime

class QuoteFormDialog(ctk.CTkToplevel):
    """견적서 작성을 위한 팝업 창 (헤더 + 품목 리스트)"""
    def __init__(self, parent, data_manager):
        super().__init__(parent)
        self.data_manager = data_manager
        self.parent_view = parent
        self.staged_items = [] 
        
        self.title("견적서 작성 및 발행")
        self.geometry("900x700") # 입력할 게 많으니 크게
        
        self.transient(parent)
        self.grab_set()
        
        self.setup_ui()
        self.load_company_list()
        self.generate_temp_quote_no()

    def setup_ui(self):
        # 1. 상단 헤더 정보
        header_frame = ctk.CTkFrame(self)
        header_frame.pack(fill="x", padx=15, pady=15)
        
        # 1행
        ctk.CTkLabel(header_frame, text="견적번호").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.entry_no = ctk.CTkEntry(header_frame, width=150)
        self.entry_no.configure(state="disabled")
        self.entry_no.grid(row=0, column=1, padx=5, pady=5)
        
        ctk.CTkLabel(header_frame, text="발행일").grid(row=0, column=2, padx=5, pady=5, sticky="w")
        self.entry_date = ctk.CTkEntry(header_frame, width=150)
        self.entry_date.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.entry_date.grid(row=0, column=3, padx=5, pady=5)
        
        # 2행
        ctk.CTkLabel(header_frame, text="업체선택").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.combo_company = ctk.CTkComboBox(header_frame, width=200, command=self.on_company_select)
        self.combo_company.grid(row=1, column=1, padx=5, pady=5)
        
        ctk.CTkLabel(header_frame, text="담당자").grid(row=1, column=2, padx=5, pady=5, sticky="w")
        self.entry_contact = ctk.CTkEntry(header_frame, width=150)
        self.entry_contact.grid(row=1, column=3, padx=5, pady=5)
        
        # 3행
        ctk.CTkLabel(header_frame, text="통화/조건").grid(row=2, column=0, padx=5, pady=5, sticky="w")
        self.entry_currency = ctk.CTkEntry(header_frame, width=200, placeholder_text="KRW / VAT 별도")
        self.entry_currency.grid(row=2, column=1, padx=5, pady=5)

        # 2. 품목 입력 바
        input_frame = ctk.CTkFrame(self, border_width=1, border_color="gray")
        input_frame.pack(fill="x", padx=15, pady=5)
        
        ctk.CTkLabel(input_frame, text="품목 추가", font=("Arial", 14, "bold")).pack(anchor="w", padx=10, pady=5)
        grid_frame = ctk.CTkFrame(input_frame, fg_color="transparent")
        grid_frame.pack(fill="x", padx=5, pady=5)

        self.item_entries = {}
        placeholders = ["품명", "모델명", "수량", "단가", "비고"]
        widths = [200, 200, 80, 120, 150]
        
        for i, ph in enumerate(placeholders):
            entry = ctk.CTkEntry(grid_frame, placeholder_text=ph, width=widths[i])
            entry.pack(side="left", padx=2)
            self.item_entries[ph] = entry
            
        ctk.CTkButton(grid_frame, text="추가", width=80, command=self.add_item, fg_color="#E67E22").pack(side="left", padx=10)

        # 3. 품목 리스트 (Treeview)
        list_frame = ctk.CTkFrame(self, fg_color="#2b2b2b")
        list_frame.pack(fill="both", expand=True, padx=15, pady=10)
        
        cols = ("품명", "모델명", "수량", "단가", "합계", "비고")
        self.tree = ttk.Treeview(list_frame, columns=cols, show="headings", height=10)
        
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, anchor="center")
        self.tree.column("품명", width=200)
        self.tree.column("모델명", width=200)
        
        self.tree.pack(side="left", fill="both", expand=True)
        
        # 4. 하단 저장 버튼
        footer = ctk.CTkFrame(self, fg_color="transparent")
        footer.pack(fill="x", padx=15, pady=15)
        
        self.lbl_total = ctk.CTkLabel(footer, text="총 합계: 0", font=("Arial", 16, "bold"), text_color="#F39C12")
        self.lbl_total.pack(side="left")
        
        ctk.CTkButton(footer, text="견적서 발행 (저장)", width=200, height=45, fg_color="#2CC985", 
                      font=("Arial", 16, "bold"), command=self.save_quote).pack(side="right")

    def load_company_list(self):
        df = self.data_manager.load_data("company_path")
        if not df.empty:
            self.combo_company.configure(values=df["업체명"].unique().tolist())

    def on_company_select(self, choice):
        df = self.data_manager.load_data("company_path")
        row = df[df["업체명"] == choice]
        if not row.empty:
            contact = row.iloc[0].get("담당자", "")
            curr = row.iloc[0].get("통화", "")
            self.entry_contact.delete(0, "end")
            self.entry_contact.insert(0, str(contact) if pd.notna(contact) else "")
            self.entry_currency.delete(0, "end")
            self.entry_currency.insert(0, str(curr) if pd.notna(curr) else "")

    def generate_temp_quote_no(self):
        """가번호 생성 (실제 저장 시 중복 체크 다시 함)"""
        df = self.data_manager.load_data("quote_path")
        today_ym = datetime.now().strftime("%y%m")
        prefix = f"QT{today_ym}"
        max_seq = 0
        if not df.empty and "견적번호" in df.columns:
            for q_no in df["견적번호"].unique():
                if str(q_no).startswith(prefix):
                    try:
                        seq = int(str(q_no).split("-")[1])
                        if seq > max_seq: max_seq = seq
                    except: continue
        
        new_no = f"{prefix}-{max_seq + 1:03d}"
        self.entry_no.configure(state="normal")
        self.entry_no.delete(0, "end")
        self.entry_no.insert(0, new_no)
        self.entry_no.configure(state="disabled")

    def add_item(self):
        item = {k: v.get() for k, v in self.item_entries.items()}
        if not item["품명"]: return
        
        try:
            qty = int(item["수량"])
            price = float(item["단가"])
            total = qty * price
        except:
            messagebox.showerror("오류", "수량/단가는 숫자여야 합니다.")
            return
            
        # UI 추가
        vals = (item["품명"], item["모델명"], qty, f"{price:,.0f}", f"{total:,.0f}", item["비고"])
        self.tree.insert("", "end", values=vals)
        
        # 데이터 저장
        item["금액"] = total
        self.staged_items.append(item)
        
        # 합계 갱신
        total_sum = sum(i["금액"] for i in self.staged_items)
        self.lbl_total.configure(text=f"총 합계: {total_sum:,.0f}")
        
        # 입력창 클리어
        self.item_entries["품명"].delete(0, "end")
        self.item_entries["모델명"].delete(0, "end")
        self.item_entries["수량"].delete(0, "end")
        self.item_entries["비고"].delete(0, "end")
        self.item_entries["품명"].focus_set()

    def save_quote(self):
        if not self.staged_items:
            messagebox.showwarning("경고", "품목이 없습니다.")
            return
        company = self.combo_company.get()
        if not company:
            messagebox.showwarning("경고", "업체를 선택하세요.")
            return
            
        df = self.data_manager.load_data("quote_path")
        quote_no = self.entry_no.get() # 가번호 사용 (동시성 이슈 없다고 가정)
        
        new_rows = []
        for item in self.staged_items:
            row = {
                "견적번호": quote_no,
                "발행일": self.entry_date.get(),
                "업체명": company,
                "담당자": self.entry_contact.get(),
                "통화": self.entry_currency.get(),
                "품명": item["품명"],
                "모델명": item["모델명"],
                "수량": item["수량"],
                "단가": item["단가"],
                "금액": item["금액"],
                "비고": item["비고"]
            }
            new_rows.append(row)
            
        df = pd.concat([df, pd.DataFrame(new_rows)], ignore_index=True)
        if self.data_manager.save_data("quote_path", df):
            messagebox.showinfo("완료", f"견적서가 발행되었습니다.\n번호: {quote_no}")
            self.parent_view.load_history()
            self.destroy()


class QuoteView(ctk.CTkFrame):
    def __init__(self, parent, data_manager):
        super().__init__(parent, fg_color="transparent")
        self.data_manager = data_manager
        self.setup_ui()
        self.load_history()

    def setup_ui(self):
        # 상단 헤더
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", pady=(0, 10))
        
        ctk.CTkLabel(header, text="견적 관리 (History)", font=("Arial", 24, "bold")).pack(side="left")
        ctk.CTkButton(header, text="+ 새 견적 작성", width=150, height=40, fg_color="#1f538d", 
                      font=("Arial", 14, "bold"), command=self.open_new_quote_dialog).pack(side="right")

        # 메인 리스트 (이력 조회용)
        list_frame = ctk.CTkFrame(self, fg_color="#2b2b2b", corner_radius=10)
        list_frame.pack(fill="both", expand=True)

        cols = ("견적번호", "업체명", "발행일", "품목수", "총액", "담당자")
        self.tree = ttk.Treeview(list_frame, columns=cols, show="headings", style="Treeview")
        
        self.tree.heading("견적번호", text="No")
        self.tree.column("견적번호", width=120, anchor="center")
        self.tree.heading("업체명", text="업체명")
        self.tree.column("업체명", width=200)
        self.tree.heading("발행일", text="발행일")
        self.tree.column("발행일", width=100, anchor="center")
        self.tree.heading("품목수", text="품목수")
        self.tree.column("품목수", width=80, anchor="center")
        self.tree.heading("총액", text="총액")
        self.tree.column("총액", width=120, anchor="e")
        self.tree.heading("담당자", text="담당자")
        self.tree.column("담당자", width=100)

        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True, padx=5, pady=5)
        scrollbar.pack(side="right", fill="y")

    def load_history(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        df = self.data_manager.load_data("quote_path")
        if df.empty: return
        
        # 숫자형 변환
        if "금액" in df.columns:
            df["금액"] = pd.to_numeric(df["금액"], errors='coerce').fillna(0)
            
        # 그룹화 (Flat 데이터를 문서 단위로 요약)
        summary = df.groupby(["견적번호", "업체명", "발행일", "담당자"]).agg(
            총액=('금액', 'sum'),
            품목수=('품명', 'count')
        ).reset_index()
        
        summary = summary.sort_values(by="견적번호", ascending=False)
        
        for _, row in summary.iterrows():
            self.tree.insert("", "end", values=(
                row["견적번호"], row["업체명"], row["발행일"], 
                row["품목수"], f"{row['총액']:,.0f}", row["담당자"]
            ))

    def open_new_quote_dialog(self):
        QuoteFormDialog(self, self.data_manager)