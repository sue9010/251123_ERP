import customtkinter as ctk
from tkinter import filedialog, messagebox

class SettingsView(ctk.CTkFrame):
    def __init__(self, parent, config_manager, data_manager):
        super().__init__(parent, fg_color="transparent")
        self.config_manager = config_manager
        self.data_manager = data_manager
        self.setup_ui()

    def setup_ui(self):
        title = ctk.CTkLabel(self, text="환경 설정", font=ctk.CTkFont(size=24, weight="bold"))
        title.pack(anchor="w", pady=(0, 10))
        
        desc = ctk.CTkLabel(self, text="데이터 저장을 위한 엑셀 파일 경로를 지정해주세요.", font=ctk.CTkFont(size=14), text_color="gray")
        desc.pack(anchor="w", pady=(0, 30))

        self.path_vars = {}
        file_labels = {
            "company_path": "업체정보 파일",
            "quote_path": "견적서 파일",
            "order_path": "주문서 파일",
            "shipment_path": "출고요청서 파일",
            "rma_path": "RMA요청서 파일"
        }

        current_config = self.config_manager.config
        
        for key, label_text in file_labels.items():
            frame = ctk.CTkFrame(self, fg_color="transparent")
            frame.pack(fill="x", pady=8)
            ctk.CTkLabel(frame, text=label_text, width=120, anchor="w", font=("Arial", 14, "bold")).pack(side="left")
            
            var = ctk.StringVar(value=current_config.get(key, ""))
            self.path_vars[key] = var
            ctk.CTkEntry(frame, textvariable=var, font=("Arial", 13), height=35).pack(side="left", padx=10, fill="x", expand=True)
            ctk.CTkButton(frame, text="찾아보기", width=90, height=35, command=lambda k=key: self.browse_file(k)).pack(side="left")

        ctk.CTkButton(self, text="설정 저장 및 파일 생성", command=self.save_settings, 
                                 fg_color="#2CC985", hover_color="#229A66", height=50, font=("Arial", 16, "bold")).pack(pady=50, fill="x")

    def browse_file(self, key):
        filename = filedialog.askopenfilename(title="엑셀 파일 선택", filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")])
        if filename:
            self.path_vars[key].set(filename)

    def save_settings(self):
        new_config = {key: var.get() for key, var in self.path_vars.items()}
        self.config_manager.save_config(new_config)
        
        # ConfigManager 값 갱신 후 DataManager에 주입 (중요: 객체 재생성 대신 config 갱신)
        self.data_manager.config = new_config
        created_files = self.data_manager.initialize_files()
        
        msg = "설정이 저장되었습니다."
        if created_files: msg += f"\n\n[생성됨] {len(created_files)}개 파일"
        messagebox.showinfo("완료", msg)