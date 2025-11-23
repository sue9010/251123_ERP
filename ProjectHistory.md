Development History

Phase 1: 기획 및 구조 설계

요구사항 분석: 5개의 주요 엑셀 테이블(업체, 견적, 주문, 출고, RMA)을 기반으로 한 ERP.

DB 결정: SQLite 대신 사용자 친화적인 .xlsx 파일을 직접 DB로 사용하기로 결정.

아키텍처: 유지보수를 위해 기능별 모듈 분리 (Refactoring 완료).

Phase 2: 기본 시스템 구축

GUI: CustomTkinter 기반의 다크모드 사이드바 레이아웃 적용.

File I/O: DataManager 클래스를 통해 경로 설정 시 엑셀 파일 및 헤더 자동 생성 기능 구현.

Settings: 파일 경로를 config.json에 저장하고 동적으로 로드하는 기능 구현.

Phase 3: 업체 관리 (Company Management) 개발

기초 구현: 좌측 입력폼 + 우측 리스트 형태.

ID 자동화: 사용자 입력 대신 000001 형태의 순차적 ID 자동 생성 로직 적용.

CRUD 완성: 데이터 선택 후 수정/삭제 기능 추가.

UI 리팩토링: 입력 폼이 메인 화면을 차지하는 문제를 해결하기 위해 팝업 다이얼로그(Dialog) 방식으로 전면 수정.

Phase 4: 견적 관리 (Quote Management) 개발

구조 정의: 견적 헤더(Header)와 품목(Items)이 1:N 관계이나, 엑셀은 Flat 구조이므로 행 단위로 저장하되 UI에서는 묶어서 보여주는 로직 구현.

UI 구현:

메인 화면: 견적 이력(History) 리스트 조회.

작성 팝업: 업체 선택(콤보박스), 품목 임시 추가(Staging Area), 합계 계산 기능 구현.

기능: 견적 저장 시 QT{YYMM}-{SEQ} 형태의 문서 번호 자동 생성.

Current Status

업체 관리와 견적 관리 기능이 팝업 형태의 UI로 안정적으로 구현됨.

다음 단계로 주문 관리(Order Management) 개발이 필요함. 주문은 견적 정보를 불러와서 연동되는 구조가 되어야 함.
