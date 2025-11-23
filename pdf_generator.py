# pdf_generator.py
import os
from tkinter import messagebox
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib import colors
from reportlab.platypus import Table, TableStyle
from reportlab.lib.units import cm

def create_quote_pdf(quote_header, quote_items, file_path, country, currency):
    try:
        # --- 디자인 및 언어 설정 ---
        point_color = colors.HexColor("#990000") # 사용자 지정 검붉은색
        light_gray_color = colors.HexColor("#F7F7F7")

        if country == "대한민국":
            lang = "ko"
            font_name = "MalgunGothic"
            font_name_bold = "MalgunGothic-Bold"
            for font, path_suffix in [(font_name, "malgun.ttf"), (font_name_bold, "malgunbd.ttf")]:
                font_path = f"c:/Windows/Fonts/{path_suffix}"
                if not os.path.exists(font_path):
                    messagebox.showerror("폰트 오류", f"PDF 생성을 위한 '{font}' 폰트를 찾을 수 없습니다.\n경로: {font_path}")
                    return False
                pdfmetrics.registerFont(TTFont(font, font_path))
        else:
            lang = "en"
            font_name = "Helvetica"
            font_name_bold = "Helvetica-Bold"

        labels = {
            "ko": {
                "title": "견 적 서", "customer_info_title": "고객 정보",
                "quote_info_title": "견적 정보",
                "customer_info_keys": ["업체명", "담당자", "연락처", "이메일"],
                "quote_info_keys": ["견적번호", "발행일", "유효기간", "지불조건"],
                "item_headers": ["No", "품명", "모델명", "수량", f"단가({currency})", f"금액({currency})", "비고"],
                "total_amount_label": "총 합계 금액 (VAT 별도):",
                "notice_keys": [f"유효기간: 발행일로부터 {quote_header.get('유효기간', '30')}일", "기타: 상기 금액은 VAT 별도입니다."],
                "footer_company_info": "주식회사 콕스 | 대표: 조덕상 | 사업자등록번호: 113-86-39237 | 주소: 서울시 구로구 디지털로 242 한화비즈메트로 1차 810호 | 연락처: 02-857-3888"
            },
            "en": {
                "title": "QUOTATION", "customer_info_title": "CUSTOMER",
                "quote_info_title": "QUOTE INFO",
                "customer_info_keys": ["Company", "Attention", "Tel", "E-mail"],
                "quote_info_keys": ["Quote No.", "Date", "Validity", "Payment Term"],
                "item_headers": ["No", "Description", "Model", "Q'ty", f"Unit Price({currency})", f"Amount({currency})", "Note"],
                "total_amount_label": "Total Amount (VAT excluded):",
                "notice_keys": [f"Validity: {quote_header.get('유효기간', '30')} days from date of issue", "Note: VAT is not included."],
                "footer_company_info": "COX CO., LTD. | CEO: Deogsang Cho | Business No: 113-86-39237 | Address: #810, Hanwha biz metro 1-cha, 242 Digital-ro, Guro-gu, Seoul, South Korea | Tel: +82-2-857-3888"
            }
        }
        L = labels[lang]
        
        c = canvas.Canvas(file_path, pagesize=A4)
        width, height = A4

        # 1. 상단 컬러 바 및 타이틀
        c.setFillColor(point_color)
        c.rect(0, height - 2.5*cm, width, 1.2*cm, stroke=0, fill=1)
        c.setFillColor(colors.white)
        c.setFont(font_name_bold, 20)
        c.drawCentredString(width / 2, height - 2.0*cm, L["title"])

        # 2. 정보 섹션 (고객, 견적)
        c.setFont(font_name_bold, 11)
        c.setFillColor(colors.black)
        c.drawString(2.2 * cm, height - 4*cm, L["customer_info_title"])
        c.drawString(11.2 * cm, height - 4*cm, L["quote_info_title"])

        customer_keys_map = ["업체명", "담당자", "전화번호", "이메일"]
        customer_data = [(L["customer_info_keys"][i], quote_header.get(key, "")) for i, key in enumerate(customer_keys_map)]
        customer_table = Table(customer_data, colWidths=[2.5*cm, 6*cm])
        customer_table.setStyle(TableStyle([('FONTNAME', (0,0), (-1,-1), font_name), ('FONTSIZE', (0,0), (-1,-1), 9), ('TEXTCOLOR', (0,0), (0,-1), colors.darkgrey)]))
        customer_table.wrapOn(c, width, height)
        customer_table.drawOn(c, 2 * cm, height - 6.7*cm)

        quote_keys_map = ["견적번호", "발행일", "유효기간", "지불조건"]
        quote_data = [(L["quote_info_keys"][i], quote_header.get(key, "")) for i, key in enumerate(quote_keys_map)]
        quote_table = Table(quote_data, colWidths=[2.5*cm, 6*cm])
        quote_table.setStyle(TableStyle([('FONTNAME', (0,0), (-1,-1), font_name), ('FONTSIZE', (0,0), (-1,-1), 9), ('TEXTCOLOR', (0,0), (0,-1), colors.darkgrey)]))
        quote_table.wrapOn(c, width, height)
        quote_table.drawOn(c, 11 * cm, height - 6.7*cm)

        # 3. 품목 리스트 테이블
        table_data = [L["item_headers"]]
        total_amount = 0
        for item in quote_items:
            total_amount += item.get("금액", 0)
            table_data.append([str(len(table_data)), item.get("품명", ""), item.get("모델명", ""), str(item.get("수량", 0)),
                               f"{item.get('단가', 0):,.0f}", f"{item.get('금액', 0):,.0f}", str(item.get("비고", ""))])
        
        item_table = Table(table_data, colWidths=[1*cm, 4*cm, 4*cm, 1.5*cm, 2.5*cm, 2.5*cm, 2.5*cm], repeatRows=1)
        item_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), point_color), ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'), ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('FONTNAME', (0, 0), (-1, 0), font_name_bold), ('FONTNAME', (0, 1), (-1, -1), font_name),
            ('FONTSIZE', (0, 0), (-1, -1), 9), ('BOTTOMPADDING', (0, 0), (-1, 0), 10), ('TOPPADDING', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 6), ('TOPPADDING', (0, 1), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.lightgrey),
        ] + [('BACKGROUND', (0, i), (-1, i), light_gray_color) for i in range(2, len(table_data), 2)]))
        
        item_table.wrapOn(c, width, height)
        item_table.drawOn(c, 2 * cm, height - 10*cm)

        # 4. 합계 및 고지사항
        c.setFont(font_name_bold, 11)
        c.setFillColor(colors.black)
        total_text = f"{L['total_amount_label']} {total_amount:,.0f} {currency}"
        c.drawRightString(width - 2 * cm, 6.5*cm, total_text)

        c.setFont(font_name, 8)
        c.setFillColor(colors.dimgrey)
        y = 5.5*cm
        for notice in L["notice_keys"]:
            c.drawString(2.5*cm, y, notice)
            y -= 0.5*cm

        # 5. 하단 바 및 회사 정보
        c.setFillColor(point_color)
        c.rect(0, 1*cm, width, 1.5*cm, stroke=0, fill=1)
        c.setFillColor(colors.white)
        c.setFont(font_name, 8)
        c.drawCentredString(width / 2, 1.7*cm, L["footer_company_info"])
        
        c.save()
        return True
    except Exception as e:
        messagebox.showerror("PDF 생성 오류", f"PDF를 생성하는 중 오류가 발생했습니다:\n{e}")
        return False
