import customtkinter as ctk
import json
import os
import pandas as pd
from tkinter import filedialog, messagebox

# -----------------------------------------------------------
# [클래스 1] 설정 관리 (ConfigManager)
# config.json 파일을 읽고 쓰는 역할을 담당합니다.
# -----------------------------------------------------------
class ConfigManager:
    def __init__(self, config_file="config.json"):
        self.config_file = config_file
        self.default_config = {
            "company_path": "",
            "quote_path": "",
            "order_path": "",
            "shipment_path": "",
            "rma_path": ""
        }
        self.config = self.load_config()

    def load_config(self):
        """설정 파일이 있으면 로드하고, 없거나 깨졌으면 기본값 반환"""
        if not os.path.exists(self.config_file):
            return self.default_config.copy()
        try:
            with open(self.config_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"[설정 로드 오류] {e}")
            return self.default_config.copy()

    def save_config(self, new_config):
        """변경된 설정을 파일에 저장"""
        self.config = new_config
        try:
            with open(self.config_file, "w", encoding="utf-8") as f:
                json.dump(self.config, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f"[설정 저장 오류] {e}")

# -----------------------------------------------------------
# [클래스 2] 데이터 관리 (DataManager)
# 엑셀 파일의 헤더(컬럼) 정의 및 파일 초기화/생성을 담당합니다.
# -----------------------------------------------------------
class DataManager:
    def __init__(self, config):
        self.config = config
        
        # 각 파일별 필수 컬럼 정의
        # Flat 구조: 헤더 정보와 품목 정보가 하나의 행(Row)에 들어갑니다.
        self.headers = {
            "company_path": [
                "업체ID", "업체명", "국가", "주소", "담당자", "전화번호", "이메일", 
                "통화", "운송방법", "운송계정", "특이사항"
            ],
            "quote_path": [
                "견적번호", "발행일", "업체명", "담당자", "이메일", "유효기간", 
                "지불조건", "운송조건", "납기", "보증기간", "통화", 
                "품명", "모델명", "Description", "수량", "단가", "금액", "비고"
            ],
            "order_path": [
                "주문번호", "견적번호", "발주서번호", "업체명", "주문일", "납기", "출고예정일", "Status",
                "품명", "모델명", "수량", "단가", "금액"
            ],
            "shipment_path": [
                "출고번호", "주문번호", "업체명", "출고일", "생산팀메모",
                "품명", "모델명", "시리얼번호", "렌즈크기", "온도범위", "택배사", "송장번호"
            ],
            "rma_path": [
                "RMA번호", "접수일", "업체명", "담당자", "연락처",
                "품명", "모델명", "시리얼번호", "증상", "고장원인", "처리내역", "비용", "진행상태"
            ]
        }

    def initialize_files(self):
        """설정된 경로에 파일이 없으면 헤더를 포함하여 엑셀 파일을 자동 생성함"""
        created_files = []
        
        for key, path in self.config.items():
            if not path: # 경로가 설정되지 않았으면 건너뜀
                continue
                
            # 파일이 존재하지 않을 경우에만 생성
            if not os.path.exists(path):
                try:
                    # 해당 키에 맞는 헤더 가져오기 (없으면 빈 리스트)
                    cols = self.headers.get(key, [])
                    
                    # 빈 데이터프레임 생성
                    df = pd.DataFrame(columns=cols)
                    
                    # 엑셀 파일로 저장 (index=False는 행 번호 제외)
                    df.to_excel(path, index=False)
                    created_files.append(path)
                    print(f"[파일 생성 완료] {path}")
                except Exception as e:
                    print(f"[파일 생성 에러] {path} : {e}")
            else:
                # 파일이 이미 존재하면 건드리지 않음
                pass
                
        return created_files

# -----------------------------------------------------------
# [클래스 3] 메인 GUI 앱 (ERPSystem)
# 화면 구성 및 사용자 인터랙션을 담당합니다.
# -----------------------------------------------------------
class ERPSystem(ctk.CTk):
    def __init__(self):
        super().__init__()

        # 1. 기본 윈도우 설정
        self.title("Simple ERP System (Excel Based)")
        self.geometry("1100x700")
        ctk.set_appearance_mode("Dark")
        ctk.set_default_color_theme("blue")
        
        # 2. 설정 매니저 초기화
        self.config_manager = ConfigManager()
        self.curr_config = self.config_manager.config

        # 3. 데이터 매니저 초기화 및 파일 체크 (앱 시작 시 자동 실행)
        self.data_manager = DataManager(self.curr_config)
        self.data_manager.initialize_files()

        # 4. 레이아웃 구성 (Grid: 사이드바 + 메인프레임)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # 5. UI 요소 생성
        self.create_sidebar()
        self.main_frame = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.main_frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        
        # 초기 화면: 설정이 안 되어있을 확률이 높으므로 '설정' 화면부터 보여줌
        self.show_settings()

    def create_sidebar(self):
        """좌측 사이드바 메뉴 생성"""
        self.sidebar_frame = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(7, weight=1) # 하단 공백 채우기

        # 로고 영역
        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="My ERP", font=ctk.CTkFont(size=24, weight="bold"))
        self.logo_label.grid(row=0, column=0, padx=20, pady=(30, 20))

        # 메뉴 버튼 리스트
        btn_font = ctk.CTkFont(size=14, weight="bold")
        
        menus = [
            ("업체 관리", self.show_company),
            ("견적 관리", self.show_quote),
            ("주문 관리", self.show_order),
            ("출고 관리", self.show_shipment),
            ("RMA 관리", self.show_rma),
            ("설    정", self.show_settings)
        ]

        for i, (text, command) in enumerate(menus):
            btn = ctk.CTkButton(self.sidebar_frame, text=text, command=command, 
                                font=btn_font, height=45, fg_color="transparent", 
                                border_width=0, anchor="w", # 왼쪽 정렬
                                text_color=("gray10", "#DCE4EE"),
                                hover_color=("gray70", "gray25"))
            btn.grid(row=i+1, column=0, padx=10, pady=5, sticky="ew")

    # --- 화면 전환 함수들 ---
    def clear_frame(self):
        """메인 프레임의 모든 위젯 삭제 (화면 전환용)"""
        for widget in self.main_frame.winfo_children():
            widget.destroy()

    def show_company(self):
        self.clear_frame()
        self.show_placeholder("업체 관리")

    def show_quote(self):
        self.clear_frame()
        self.show_placeholder("견적 관리")

    def show_order(self):
        self.clear_frame()
        self.show_placeholder("주문 관리")

    def show_shipment(self):
        self.clear_frame()
        self.show_placeholder("출고 관리")

    def show_rma(self):
        self.clear_frame()
        self.show_placeholder("RMA 관리")
        
    def show_placeholder(self, title_text):
        """아직 개발되지 않은 화면을 위한 임시 표시 함수"""
        ctk.CTkLabel(self.main_frame, text=title_text, font=("Arial", 24, "bold")).pack(pady=20, anchor="w")
        ctk.CTkLabel(self.main_frame, text="기능 개발 예정입니다.", font=("Arial", 14)).pack(pady=10)

    # --- 설정 화면 구현 ---
    def show_settings(self):
        self.clear_frame()
        
        # 타이틀
        title = ctk.CTkLabel(self.main_frame, text="환경 설정", font=ctk.CTkFont(size=24, weight="bold"))
        title.pack(anchor="w", pady=(0, 10))
        
        desc = ctk.CTkLabel(self.main_frame, text="데이터 저장을 위한 엑셀 파일 경로를 지정해주세요.\n파일이 없으면 저장 시 자동으로 생성됩니다.", 
                            font=ctk.CTkFont(size=14), text_color="gray")
        desc.pack(anchor="w", pady=(0, 30))

        self.path_vars = {}
        file_labels = {
            "company_path": "업체정보 파일",
            "quote_path": "견적서 파일",
            "order_path": "주문서 파일",
            "shipment_path": "출고요청서 파일",
            "rma_path": "RMA요청서 파일"
        }

        # 파일 경로 입력 폼 생성
        for key, label_text in file_labels.items():
            frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
            frame.pack(fill="x", pady=8)

            lbl = ctk.CTkLabel(frame, text=label_text, width=120, anchor="w", font=("Arial", 14, "bold"))
            lbl.pack(side="left")

            # 현재 설정값 불러오기
            current_val = self.curr_config.get(key, "")
            var = ctk.StringVar(value=current_val)
            self.path_vars[key] = var

            entry = ctk.CTkEntry(frame, textvariable=var, font=("Arial", 13), height=35)
            entry.pack(side="left", padx=10, fill="x", expand=True)

            btn = ctk.CTkButton(frame, text="찾아보기", width=90, height=35, command=lambda k=key: self.browse_file(k))
            btn.pack(side="left")

        # 저장 버튼
        save_btn = ctk.CTkButton(self.main_frame, text="설정 저장 및 파일 생성", command=self.save_settings, 
                                 fg_color="#2CC985", hover_color="#229A66", height=50, font=("Arial", 16, "bold"))
        save_btn.pack(pady=50, fill="x")

    def browse_file(self, key):
        filename = filedialog.askopenfilename(
            title="엑셀 파일 선택",
            filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")]
        )
        if filename:
            self.path_vars[key].set(filename)

    def save_settings(self):
        # 1. 설정값 읽어오기
        new_config = {key: var.get() for key, var in self.path_vars.items()}
        
        # 2. ConfigManager를 통해 JSON 저장
        self.config_manager.save_config(new_config)
        self.curr_config = new_config
        
        # 3. DataManager 업데이트 및 파일 초기화 시도
        self.data_manager = DataManager(self.curr_config)
        created_files = self.data_manager.initialize_files()
        
        # 4. 결과 메시지 표시
        msg = "설정이 성공적으로 저장되었습니다."
        if created_files:
            msg += f"\n\n[알림] 다음 파일들이 새로 생성되었습니다:\n" + "\n".join(created_files)
            
        messagebox.showinfo("저장 완료", msg)

# --- 앱 실행 ---
if __name__ == "__main__":
    app = ERPSystem()
    app.mainloop()