Project: Simple ERP System (Excel Based)

1. 프로젝트 개요

목표: 파이썬과 엑셀을 활용한 소규모 제조업체용 ERP 구축 (1인 사용 최적화)

핵심 철학: 가볍고 수정이 쉬운 구조. 데이터베이스 대신 로컬 엑셀 파일(.xlsx)을 직접 DB로 사용.

UI 스타일: CustomTkinter (Dark Mode, Google Material Design)

2. 기술 스택

Language: Python 3.x

GUI: customtkinter (Main), tkinter.ttk (Treeview Table)

Data: pandas, openpyxl

Config: JSON (config.json)

3. 프로젝트 구조 (Architecture)

MVC 패턴을 변형하여 뷰(View)와 데이터 로직을 분리함.

root/
├── main.py # 프로그램 진입점 (Entry Point), 네비게이션 관리
├── config_manager.py # 설정 파일(config.json) 로드/저장
├── data_manager.py # 엑셀 파일 입출력(I/O), 헤더 정의, 파일 초기화
├── config.json # 사용자 설정 (엑셀 파일 경로 저장)
└── views/ # UI 화면 모듈
├── settings_view.py # 설정 화면
├── company_view.py # 업체 관리 (리스트 + 팝업 CRUD)
└── quote_view.py # 견적 관리 (이력 리스트 + 팝업 작성)

4. 데이터 스키마 (Excel Headers)

모든 데이터는 Flat 구조(Master-Detail 분리 없음)로 저장됨.

Company (업체): 업체ID, 업체명, 국가, 주소, 담당자, 전화번호, 이메일, 통화, 운송방법, 운송계정, 특이사항

Quote (견적): 견적번호, 발행일, 업체명, 담당자, 이메일, 유효기간, 지불조건, 운송조건, 납기, 보증기간, 통화, 품명, 모델명, Description, 수량, 단가, 금액, 비고

Order (주문 - 예정): 주문번호, 견적번호, 발주서번호, 업체명, 주문일, 납기, 출고예정일, Status, 품명, 모델명, 수량, 단가, 금액

Shipment (출고 - 예정): 출고번호, 주문번호, 업체명, 출고일, 생산팀메모, 품명, 모델명, 시리얼번호, 렌즈크기, 온도범위, 택배사, 송장번호

RMA (CS - 예정): RMA번호, 접수일, 업체명, 담당자, 연락처, 품명, 모델명, 시리얼번호, 증상, 고장원인, 처리내역, 비용, 진행상태

5. UI/UX 디자인 패턴 (Coding Convention)

화면 구성:

메인 화면: 데이터 조회(List/Table) 위주. 상단에 [신규], [수정], [삭제] 버튼 배치.

입력/수정: 반드시 CTkToplevel을 이용한 모달 팝업(Dialog) 형태를 사용. (화면 복잡도 감소 목적)

테이블(Grid): ttk.Treeview 사용 (CustomTkinter에는 테이블 위젯이 없음). 스타일은 다크모드(Configured in main.py) 적용.

자동 채번:

업체ID: 000001 (6자리 숫자, Max+1)

문서번호: QT2511-001 (prefix + YYMM + seq)

6. 구현 현황 및 다음 목표

[x] 기본 골격 및 설정 관리 (Step 1, 2)

[x] 업체 관리 (Step 3 - CRUD, Popup 적용 완료)

[x] 견적 관리 (Step 4 - History, Staging Item, Popup 적용 완료)

[ ] 주문 관리 (Next): 견적서를 불러와서 주문 생성, 진행 상태 관리

[ ] 출고 관리: 주문 기반 출고 처리, 시리얼 번호 관리

[ ] RMA 관리
