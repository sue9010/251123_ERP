import pandas as pd
import os
from tkinter import messagebox

class DataManager:
    def __init__(self, config):
        self.config = config
        # 엑셀 헤더 정의
        self.headers = {
            "company_path": [
                "업체ID", "업체명", "국가", "주소", "담당자", "전화번호", "이메일", 
                "통화", "운송방법", "운송계정", "특이사항"
            ],
            "quote_path": [
                "견적번호", "발행일", "상태", "업체명", "담당자", "이메일", "유효기간", 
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
        """파일이 없으면 헤더를 포함해 생성"""
        created_files = []
        for key, path in self.config.items():
            if not path: continue
            if not os.path.exists(path):
                try:
                    cols = self.headers.get(key, [])
                    df = pd.DataFrame(columns=cols)
                    df.to_excel(path, index=False)
                    created_files.append(path)
                except Exception as e:
                    print(f"[파일 생성 에러] {path} : {e}")
        return created_files

    def load_data(self, key):
        """엑셀 파일 읽기"""
        path = self.config.get(key)
        if not path or not os.path.exists(path):
            return pd.DataFrame(columns=self.headers.get(key, []))
        try:
            return pd.read_excel(path)
        except Exception as e:
            messagebox.showerror("에러", f"파일을 읽을 수 없습니다:\n{e}")
            return pd.DataFrame(columns=self.headers.get(key, []))

    def save_data(self, key, df):
        """엑셀 파일 저장"""
        path = self.config.get(key)
        if not path:
            messagebox.showerror("에러", "저장할 파일 경로가 설정되지 않았습니다.")
            return False
        try:
            df.to_excel(path, index=False)
            return True
        except Exception as e:
            messagebox.showerror("에러", f"파일 저장 실패:\n{e}")
            return False