import customtkinter as ctk
from tkinter import ttk, messagebox
import pandas as pd
from datetime import datetime
import os
from pdf_generator import create_quote_pdf

class QuoteFormDialog(ctk.CTkToplevel):
    """견적서 작성을 위한 팝업 창 (헤더 + 품목 리스트)"""
    def __init__(self, parent, data_manager, quote_no=None):
        super().__init__(parent)
        self.data_manager = data_manager
        self.parent_view = parent
        self.staged_items = [] 
        self.quote_no = quote_no
        self.is_edit_mode = (quote_no is not None)
        self.editing_item_details = None # 품목 수정 상태 추적
        
        self.title("견적서 수정" if self.is_edit_mode else "견적서 작성 및 발행")
        self.geometry("900x700") # 입력할 게 많으니 크게
        
        self.transient(parent)
        self.grab_set()
        
        self.setup_ui()
        self.load_company_list()
        
        if self.is_edit_mode:
            self.load_quote_data(quote_no)
        else:
            self.generate_temp_quote_no()

    def setup_ui(self):
        # 1. 상단 헤더 정보
        header_frame = ctk.CTkFrame(self)
        header_frame.pack(fill="x", padx=15, pady=15)
        
        # 1행
        ctk.CTkLabel(header_frame, text="견적번호").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.entry_no = ctk.CTkEntry(header_frame, width=150)
        self.entry_no.configure(state="disabled")
        if self.is_edit_mode:
            self.entry_no.configure(state="normal")
            self.entry_no.insert(0, self.quote_no)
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
        
        ctk.CTkLabel(input_frame, text="품목 추가/수정 (더블클릭으로 수정)", font=("Arial", 14, "bold")).pack(anchor="w", padx=10, pady=5)
        grid_frame = ctk.CTkFrame(input_frame, fg_color="transparent")
        grid_frame.pack(fill="x", padx=5, pady=5)

        self.item_entries = {}
        placeholders = ["품명", "모델명", "수량", "단가", "비고"]
        widths = [200, 200, 80, 120, 150]
        
        for i, ph in enumerate(placeholders):
            entry = ctk.CTkEntry(grid_frame, placeholder_text=ph, width=widths[i])
            entry.pack(side="left", padx=2)
            self.item_entries[ph] = entry
            
        self.add_update_button = ctk.CTkButton(grid_frame, text="추가", width=80, command=self.add_item, fg_color="#E67E22")
        self.add_update_button.pack(side="left", padx=(10, 2))
        
        self.cancel_edit_button = ctk.CTkButton(grid_frame, text="취소", width=60, command=self.cancel_editing, fg_color="gray")
        # cancel_edit_button은 초기에 숨김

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
        self.tree.bind("<Delete>", self.remove_selected_item) # 품목 삭제 이벤트 바인딩
        self.tree.bind("<<TreeviewSelect>>", self.on_item_select) # 품목 선택 이벤트 바인딩
        self.tree.bind("<Double-1>", self.start_editing_item) # 더블클릭으로 수정 시작

        # 품목 삭제 버튼 추가
        self.delete_item_button = ctk.CTkButton(list_frame, text="선택 품목 삭제", command=self.remove_selected_item, fg_color="#D35400", state="disabled")
        self.delete_item_button.pack(pady=5)
        
        # 4. 하단 저장 버튼
        footer = ctk.CTkFrame(self, fg_color="transparent")
        footer.pack(fill="x", padx=15, pady=15)
        
        self.lbl_total = ctk.CTkLabel(footer, text="총 합계: 0", font=("Arial", 16, "bold"), text_color="#F39C12")
        self.lbl_total.pack(side="left")
        
        ctk.CTkButton(footer, text="견적서 발행 (저장)" if not self.is_edit_mode else "견적서 수정 (저장)", width=200, height=45, fg_color="#2CC985", 
                      font=("Arial", 16, "bold"), command=self.save_quote).pack(side="right")

    def on_item_select(self, event=None):
        """Treeview 아이템 선택 시 삭제 버튼 활성화"""
        if self.tree.selection():
            self.delete_item_button.configure(state="normal")
        else:
            self.delete_item_button.configure(state="disabled")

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

    def load_quote_data(self, quote_no):
        df = self.data_manager.load_data("quote_path")
        if df.empty:
            messagebox.showerror("오류", "견적 데이터를 찾을 수 없습니다.")
            self.destroy()
            return
        
        quote_items_df = df[df["견적번호"] == quote_no]
        if quote_items_df.empty:
            messagebox.showerror("오류", f"견적번호 {quote_no}에 해당하는 데이터를 찾을 수 없습니다.")
            self.destroy()
            return
            
        first_item = quote_items_df.iloc[0]
        self.entry_date.delete(0, "end")
        self.entry_date.insert(0, str(first_item["발행일"]))
        
        company_name = str(first_item["업체명"])
        if company_name in self.combo_company.cget("values"):
            self.combo_company.set(company_name)
            self.on_company_select(company_name)
        else:
            self.combo_company.set(company_name)

        self.staged_items = []
        for index, item_row in quote_items_df.iterrows():
            item = {
                "품명": item_row["품명"], "모델명": item_row["모델명"],
                "수량": int(item_row["수량"]), "단가": float(item_row["단가"]),
                "금액": float(item_row["금액"]), "비고": str(item_row.get("비고", ""))
            }
            self.staged_items.append(item)
            vals = (item["품명"], item["모델명"], item["수량"], f"{item['단가']:,.0f}", f"{item['금액']:,.0f}", item["비고"])
            self.tree.insert("", "end", values=vals, iid=f"I{len(self.staged_items)}")

        self.update_total_label()

    def generate_temp_quote_no(self):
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
        item_data = {k: v.get() for k, v in self.item_entries.items()}
        if not item_data["품명"]: return
        
        try:
            qty = int(item_data["수량"])
            price = float(item_data["단가"])
            total = qty * price
        except (ValueError, TypeError):
            messagebox.showerror("오류", "수량/단가는 숫자여야 합니다.")
            return
        
        item_data["수량"], item_data["단가"], item_data["금액"] = qty, price, total
        
        self.staged_items.append(item_data)
        
        vals = (item_data["품명"], item_data["모델명"], qty, f"{price:,.0f}", f"{total:,.0f}", item_data["비고"])
        self.tree.insert("", "end", values=vals, iid=f"I{len(self.staged_items)}")
        
        self.update_total_label()
        self.clear_item_entries()
        self.tree.selection_set([])
        self.on_item_select()

    def remove_selected_item(self, event=None):
        selected_items_in_tree = self.tree.selection()
        if not selected_items_in_tree: return

        if messagebox.askyesno("품목 삭제", f"{len(selected_items_in_tree)}개의 품목을 삭제하시겠습니까?"):
            self.cancel_editing()
            
            indices_to_remove = sorted([self.tree.index(i) for i in selected_items_in_tree], reverse=True)
            
            for idx in indices_to_remove:
                if 0 <= idx < len(self.staged_items):
                    self.staged_items.pop(idx)
            
            for item_id in selected_items_in_tree:
                self.tree.delete(item_id)
            
            self.update_total_label()
            self.on_item_select()

    def start_editing_item(self, event):
        selected_item_id = self.tree.focus()
        if not selected_item_id: return
        
        item_index = self.tree.index(selected_item_id)
        item_data = self.staged_items[item_index]
        
        self.clear_item_entries()
        self.item_entries["품명"].insert(0, item_data.get("품명", ""))
        self.item_entries["모델명"].insert(0, item_data.get("모델명", ""))
        self.item_entries["수량"].insert(0, str(item_data.get("수량", "")))
        self.item_entries["단가"].insert(0, str(item_data.get("단가", "")))
        self.item_entries["비고"].insert(0, str(item_data.get("비고", "")))
        
        self.editing_item_details = {"tree_item": selected_item_id, "index": item_index}
        
        self.add_update_button.configure(text="수정", command=self.update_edited_item, fg_color="#2980B9")
        self.cancel_edit_button.pack(side="left", padx=2)
        
    def update_edited_item(self):
        if not self.editing_item_details: return
        
        new_data = {k: v.get() for k, v in self.item_entries.items()}
        if not new_data["품명"]: return

        try:
            qty = int(new_data["수량"])
            price = float(new_data["단가"])
            total = qty * price
        except (ValueError, TypeError):
            messagebox.showerror("오류", "수량/단가는 숫자여야 합니다.")
            return

        new_data["수량"], new_data["단가"], new_data["금액"] = qty, price, total
        
        item_index = self.editing_item_details["index"]
        tree_item_id = self.editing_item_details["tree_item"]
        
        self.staged_items[item_index] = new_data
        
        vals = (new_data["품명"], new_data["모델명"], qty, f"{price:,.0f}", f"{total:,.0f}", new_data["비고"])
        self.tree.item(tree_item_id, values=vals)
        
        self.update_total_label()
        self.cancel_editing()
        
    def cancel_editing(self):
        self.clear_item_entries()
        self.add_update_button.configure(text="추가", command=self.add_item, fg_color="#E67E22")
        self.cancel_edit_button.pack_forget()
        self.editing_item_details = None
        self.tree.selection_set([])
        self.on_item_select()
        
    def clear_item_entries(self):
        for entry in self.item_entries.values():
            entry.delete(0, "end")
        self.item_entries["품명"].focus_set()

    def update_total_label(self):
        total_sum = sum(i["금액"] for i in self.staged_items)
        self.lbl_total.configure(text=f"총 합계: {total_sum:,.0f}")

    def save_quote(self):
        if not self.staged_items:
            messagebox.showwarning("경고", "품목이 없습니다.")
            return
        company = self.combo_company.get()
        if not company:
            messagebox.showwarning("경고", "업체를 선택하세요.")
            return
            
        df = self.data_manager.load_data("quote_path")
        quote_no = self.entry_no.get()
        
        if self.is_edit_mode:
            df = df[df["견적번호"] != quote_no]
        else:
            today_ym = datetime.now().strftime("%y%m")
            prefix = f"QT{today_ym}"
            existing_quotes = df[df["견적번호"].str.startswith(prefix)]["견적번호"].tolist() if not df.empty else []
            max_seq = 0
            for q_no_exist in existing_quotes:
                try:
                    seq = int(q_no_exist.split("-")[1])
                    if seq > max_seq: max_seq = seq
                except: continue
            quote_no = f"{prefix}-{max_seq + 1:03d}"

        new_rows = []
        for item in self.staged_items:
            row = {
                "견적번호": quote_no, "발행일": self.entry_date.get(), "상태": "발행됨",
                "업체명": company, "담당자": self.entry_contact.get(),
                "통화": self.entry_currency.get(), "품명": item["품명"],
                "모델명": item["모델명"], "수량": item["수량"],
                "단가": item["단가"], "금액": item["금액"],
                "비고": str(item.get("비고", ""))
            }
            new_rows.append(row)
            
        df = pd.concat([df, pd.DataFrame(new_rows)], ignore_index=True)
        if self.data_manager.save_data("quote_path", df):
            messagebox.showinfo("완료", f"견적서가 {'수정' if self.is_edit_mode else '발행'}되었습니다.\n번호: {quote_no}")
            self.parent_view.load_history()
            self.destroy()


class QuoteView(ctk.CTkFrame):
    def __init__(self, parent, data_manager):
        super().__init__(parent, fg_color="transparent")
        self.data_manager = data_manager
        self.setup_ui()
        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select) # TreeviewSelect 이벤트 바인딩
        self.tree.bind("<Double-1>", self.open_edit_quote_dialog) # 더블클릭 이벤트 바인딩
        self.load_history()
        self.on_tree_select() # 초기 버튼 상태 설정

    def setup_ui(self):
        # 상단 헤더
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", pady=(0, 10))
        
        ctk.CTkLabel(header, text="견적 관리 (History)", font=("Arial", 24, "bold")).pack(side="left")

        # 버튼들을 담을 프레임
        button_frame = ctk.CTkFrame(header, fg_color="transparent")
        button_frame.pack(side="right", padx=0)
        
        self.delete_button = ctk.CTkButton(button_frame, text="삭제", width=100, height=40, fg_color="#E74C3C", 
                                          font=("Arial", 14, "bold"), command=self.delete_selected_quote, state="disabled")
        self.delete_button.pack(side="left", padx=(10, 0))

        self.edit_button = ctk.CTkButton(button_frame, text="수정", width=100, height=40, fg_color="#2ECC71", 
                                         font=("Arial", 14, "bold"), command=self.open_edit_quote_dialog, state="disabled")
        self.edit_button.pack(side="left", padx=(10, 0))

        self.pdf_button = ctk.CTkButton(button_frame, text="PDF 생성", width=110, height=40, fg_color="#9B59B6", 
                                         font=("Arial", 14, "bold"), command=self.generate_selected_quote_pdf, state="disabled")
        self.pdf_button.pack(side="left", padx=(10, 0))

        ctk.CTkButton(button_frame, text="+ 새 견적 작성", width=150, height=40, fg_color="#1f538d", 
                      font=("Arial", 14, "bold"), command=self.open_new_quote_dialog).pack(side="left", padx=(10, 0))

        # 메인 리스트 (이력 조회용)
        list_frame = ctk.CTkFrame(self, fg_color="#2b2b2b", corner_radius=10)
        list_frame.pack(fill="both", expand=True)

        cols = ("견적번호", "업체명", "발행일", "상태", "품목수", "총액", "담당자")
        self.tree = ttk.Treeview(list_frame, columns=cols, show="headings", style="Treeview")
        
        self.tree.heading("견적번호", text="No")
        self.tree.column("견적번호", width=120, anchor="center")
        self.tree.heading("업체명", text="업체명")
        self.tree.column("업체명", width=200)
        self.tree.heading("발행일", text="발행일")
        self.tree.column("발행일", width=100, anchor="center")
        self.tree.heading("상태", text="상태")
        self.tree.column("상태", width=80, anchor="center")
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

    def on_tree_select(self, event=None):
        selected_items = self.tree.selection()
        if selected_items:
            self.edit_button.configure(state="normal")
            self.delete_button.configure(state="normal")
            self.pdf_button.configure(state="normal")
        else:
            self.edit_button.configure(state="disabled")
            self.delete_button.configure(state="disabled")
            self.pdf_button.configure(state="disabled")

    def load_history(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        df = self.data_manager.load_data("quote_path")
        if df.empty: 
            self.on_tree_select() # 데이터가 없으면 버튼 비활성화
            return
        
        if "금액" in df.columns:
            df["금액"] = pd.to_numeric(df["금액"], errors='coerce').fillna(0)
            
        if "상태" not in df.columns: # 호환성을 위해 상태 컬럼이 없으면 추가
            df["상태"] = "발행됨"
            
        summary = df.groupby(["견적번호", "업체명", "발행일", "상태", "담당자"]).agg(
            총액=('금액', 'sum'),
            품목수=('품명', 'count')
        ).reset_index()
        
        summary = summary.sort_values(by="견적번호", ascending=False)
        
        for _, row in summary.iterrows():
            self.tree.insert("", "end", values=(
                row["견적번호"], row["업체명"], row["발행일"], row["상태"],
                row["품목수"], f"{row['총액']:,.0f}", row["담당자"]
            ))
        self.on_tree_select() # 데이터 로드 후 버튼 상태 갱신

    def open_new_quote_dialog(self):
        QuoteFormDialog(self, self.data_manager)

    def open_edit_quote_dialog(self, event=None):
        selected_item = self.tree.focus() # 현재 선택된 아이템 (한 개)
        if selected_item:
            values = self.tree.item(selected_item, 'values')
            quote_no = values[0] # 견적번호는 첫 번째 컬럼에 있다고 가정
            QuoteFormDialog(self, self.data_manager, quote_no=quote_no)
        else:
            messagebox.showwarning("경고", "수정할 견적을 선택해주세요.")

    def delete_selected_quote(self):
        selected_item = self.tree.focus() # 현재 선택된 아이템 (한 개)
        if selected_item:
            values = self.tree.item(selected_item, 'values')
            quote_no = values[0] # 견적번호는 첫 번째 컬럼에 있다고 가정

            if messagebox.askyesno("견적 삭제", f"견적번호 {quote_no}를 삭제하시겠습니까?\n이 작업은 되돌릴 수 없습니다."):
                df = self.data_manager.load_data("quote_path")
                # 해당 견적번호와 일치하지 않는 모든 행을 유지
                df_filtered = df[df["견적번호"] != quote_no]

                if self.data_manager.save_data("quote_path", df_filtered):
                    messagebox.showinfo("삭제 완료", f"견적번호 {quote_no}가 삭제되었습니다.")
                    self.tree.selection([]) # 선택 해제
                    self.load_history() # 리스트 갱신
                else:
                    messagebox.showerror("오류", "견적 삭제 중 오류가 발생했습니다.")
        else:
            messagebox.showwarning("경고", "삭제할 견적을 선택해주세요.")

    def generate_selected_quote_pdf(self):
        selected_item = self.tree.focus()
        if not selected_item:
            messagebox.showwarning("경고", "PDF로 생성할 견적을 선택해주세요.")
            return

        values = self.tree.item(selected_item, 'values')
        quote_no = values[0]
        company_name = values[1]

        # 1. 견적 데이터 로드
        quote_df = self.data_manager.load_data("quote_path")
        quote_items_df = quote_df[quote_df["견적번호"] == quote_no]

        if quote_items_df.empty:
            messagebox.showerror("오류", f"견적번호 {quote_no}에 대한 데이터를 찾을 수 없습니다.")
            return
        
        # 2. 업체 정보(국가, 통화) 로드
        company_df = self.data_manager.load_data("company_path")
        company_row = company_df[company_df["업체명"] == company_name]
        
        country = "대한민국" # 기본값
        currency = "KRW" # 기본값
        if not company_row.empty:
            country = company_row.iloc[0].get("국가", country)
            currency = company_row.iloc[0].get("통화", currency)

        # 3. 데이터 형식 변환
        quote_header = quote_items_df.iloc[0].to_dict()
        quote_items = quote_items_df.to_dict('records')

        # 4. 파일 경로 설정 및 폴더 생성
        pdf_dir = "PDF"
        if not os.path.exists(pdf_dir):
            os.makedirs(pdf_dir)
        
        file_path = os.path.join(pdf_dir, f"견적서_{quote_no}.pdf")

        # 5. PDF 생성 함수 호출
        success = create_quote_pdf(quote_header, quote_items, file_path, country, currency)

        # 6. 결과 알림
        if success:
            messagebox.showinfo("PDF 생성 완료", f"PDF 파일이 성공적으로 생성되었습니다.\n경로: {os.path.abspath(file_path)}")