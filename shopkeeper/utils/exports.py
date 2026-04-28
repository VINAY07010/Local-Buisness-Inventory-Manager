import io, datetime
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

# ── Palette ───────────────────────────────────────────────────────────────────
BG      = "0D0D0D"
CARD    = "161616"
MID     = "1E1E1E"
BORDER  = "2A2A2A"
WHITE   = "FFFFFF"
LIGHT   = "E8E8E8"
GOLD    = "C9A84C"
GREEN   = "22C55E"
RED     = "EF4444"
SUBTEXT = "666666"

def _f(h): return PatternFill("solid", fgColor=h)
def _s(c=BORDER):
    sd = Side(style="thin", color=c)
    return Border(left=sd, right=sd, top=sd, bottom=sd)
def _font(bold=False, sz=11, color=LIGHT, italic=False):
    return Font(name="Calibri", bold=bold, size=sz, color=color, italic=italic)
def _c(): return Alignment(horizontal="center", vertical="center", wrap_text=True)
def _l(): return Alignment(horizontal="left",   vertical="center", wrap_text=True)
def _r(): return Alignment(horizontal="right",  vertical="center")

def _set_widths(ws, widths):
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w

def _header_band(ws, row, text, subtext, num_cols):
    lc = get_column_letter(num_cols)
    ws.merge_cells(f"A{row}:{lc}{row}")
    ws[f"A{row}"].fill = _f(BG)
    ws.row_dimensions[row].height = 6
    row += 1

    ws.merge_cells(f"A{row}:{lc}{row}")
    ws[f"A{row}"].value = text
    ws[f"A{row}"].font = Font(name="Calibri", bold=True, size=18, color=WHITE)
    ws[f"A{row}"].alignment = _c()
    ws[f"A{row}"].fill = _f(CARD)
    ws.row_dimensions[row].height = 40
    row += 1

    ws.merge_cells(f"A{row}:{lc}{row}")
    ws[f"A{row}"].value = subtext
    ws[f"A{row}"].font = _font(sz=10, color=SUBTEXT, italic=True)
    ws[f"A{row}"].alignment = _c()
    ws[f"A{row}"].fill = _f(CARD)
    ws.row_dimensions[row].height = 18
    row += 1

    ws.merge_cells(f"A{row}:{lc}{row}")
    ws[f"A{row}"].fill = _f(CARD)
    ws.row_dimensions[row].height = 8
    row += 1

    return row

def _table_header(ws, row, headers, bg=WHITE, text_color=BG):
    for i, h in enumerate(headers, 1):
        c = ws.cell(row=row, column=i)
        c.value = h
        c.font = Font(name="Calibri", bold=True, size=11, color=text_color)
        c.fill = _f(bg)
        c.alignment = _c()
        c.border = _s("CCCCCC")
    ws.row_dimensions[row].height = 24
    return row + 1


# ── SALE BILL ─────────────────────────────────────────────────────────────────
def generate_bill_excel(cart_items, shop_name, owner_name, bill_number):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Bill"
    ws.sheet_view.showGridLines = False
    ws.page_setup.orientation = "portrait"
    ws.page_setup.paperSize = 9
    _set_widths(ws, [6, 34, 12, 16, 16])

    r = _header_band(ws, 1, shop_name.upper(), f"Proprietor: {owner_name}", 5)

    # Meta
    now = datetime.datetime.now()
    for label, value in [("Bill No.", bill_number),
                          ("Date", now.strftime("%d %B %Y")),
                          ("Time", now.strftime("%I:%M %p"))]:
        ws[f"B{r}"].value = label
        ws[f"B{r}"].font = _font(sz=10, color=SUBTEXT)
        ws[f"B{r}"].alignment = _r()
        ws[f"B{r}"].fill = _f(MID)
        ws[f"C{r}"].value = value
        ws[f"C{r}"].font = _font(bold=True, sz=10)
        ws[f"C{r}"].alignment = _l()
        ws[f"C{r}"].fill = _f(MID)
        for col in ["A","D","E"]:
            ws[f"{col}{r}"].fill = _f(MID)
        ws.row_dimensions[r].height = 18
        r += 1

    ws.merge_cells(f"A{r}:E{r}")
    ws[f"A{r}"].fill = _f(MID)
    ws.row_dimensions[r].height = 10
    r += 1

    r = _table_header(ws, r, ["#", "Item / Product", "Qty", "Rate (Rs.)", "Amount (Rs.)"])

    grand = 0
    for idx, item in enumerate(cart_items, 1):
        bg = CARD if idx % 2 == 0 else MID
        qty   = item.get("quantity", 0)
        price = item.get("unit_price", 0)
        total = item.get("total", qty * price)
        grand += total
        row_data = [idx, item.get("product_name",""), qty, f"Rs.{price:.2f}", f"Rs.{total:.2f}"]
        row_align = [_c(), _l(), _c(), _r(), _r()]
        for ci, (v, al) in enumerate(zip(row_data, row_align), 1):
            c = ws.cell(row=r, column=ci)
            c.value = v; c.font = _font(sz=11)
            c.fill = _f(bg); c.alignment = al; c.border = _s()
        ws.row_dimensions[r].height = 20
        r += 1

    # Spacer
    for ci in range(1,6): ws.cell(row=r,column=ci).fill = _f(CARD)
    ws.row_dimensions[r].height = 6; r += 1

    # Total row
    ws.merge_cells(f"A{r}:D{r}")
    ws[f"A{r}"].value = "TOTAL AMOUNT"
    ws[f"A{r}"].font = Font(name="Calibri", bold=True, size=13, color=BG)
    ws[f"A{r}"].fill = _f(WHITE)
    ws[f"A{r}"].alignment = Alignment(horizontal="right", vertical="center")
    ws[f"A{r}"].border = _s("AAAAAA")
    ws[f"E{r}"].value = f"Rs.{grand:.2f}"
    ws[f"E{r}"].font = Font(name="Calibri", bold=True, size=13, color=BG)
    ws[f"E{r}"].fill = _f(WHITE)
    ws[f"E{r}"].alignment = _r()
    ws[f"E{r}"].border = _s("AAAAAA")
    ws.row_dimensions[r].height = 28; r += 1

    ws.merge_cells(f"A{r}:E{r}")
    ws[f"A{r}"].fill = _f(CARD)
    ws.row_dimensions[r].height = 10; r += 1

    ws.merge_cells(f"A{r}:E{r}")
    ws[f"A{r}"].value = "Thank you for your purchase!"
    ws[f"A{r}"].font = Font(name="Calibri", bold=True, size=13, color=GOLD)
    ws[f"A{r}"].alignment = _c()
    ws[f"A{r}"].fill = _f(CARD)
    ws.row_dimensions[r].height = 28; r += 1

    ws.merge_cells(f"A{r}:E{r}")
    ws[f"A{r}"].value = "ShopKeeper Pro"
    ws[f"A{r}"].font = _font(sz=9, color="333333", italic=True)
    ws[f"A{r}"].alignment = _c()
    ws[f"A{r}"].fill = _f(CARD)
    ws.row_dimensions[r].height = 14

    ws.print_area = f"A1:E{r}"
    buf = io.BytesIO(); wb.save(buf); buf.seek(0)
    return buf.getvalue()


# ── BILL PDF ──────────────────────────────────────────────────────────────────
def generate_bill_pdf(cart_items, shop_name, owner_name, bill_number):
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib import colors
        from reportlab.lib.units import cm
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, HRFlowable
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT

        buf = io.BytesIO()
        doc = SimpleDocTemplate(buf, pagesize=A4,
                                leftMargin=2*cm, rightMargin=2*cm,
                                topMargin=2*cm, bottomMargin=2*cm)

        gold  = colors.HexColor("#C9A84C")
        dark  = colors.HexColor("#0D0D0D")
        card  = colors.HexColor("#161616")
        light = colors.HexColor("#E8E8E8")
        mid   = colors.HexColor("#888888")
        white = colors.white

        styles = getSampleStyleSheet()
        def sty(name, **kwargs):
            fn = kwargs.pop("fontName", "Helvetica")
            return ParagraphStyle(name, fontName=fn, **kwargs)

        title_style  = sty("T",  fontSize=22, textColor=white,   alignment=TA_CENTER, spaceAfter=4)
        sub_style    = sty("S",  fontSize=11, textColor=mid,     alignment=TA_CENTER, spaceAfter=2)
        label_style  = sty("L",  fontSize=10, textColor=mid,     alignment=TA_LEFT)
        value_style  = sty("V",  fontSize=10, textColor=light,   alignment=TA_LEFT)
        footer_style = sty("F",  fontSize=11, textColor=gold,    alignment=TA_CENTER, fontName="Helvetica-Bold")
        tiny_style   = sty("TY", fontSize=8,  textColor=colors.HexColor("#444444"), alignment=TA_CENTER, italic=True)

        now = datetime.datetime.now()
        story = []

        # Header table
        header_data = [[Paragraph(shop_name.upper(), title_style)],
                       [Paragraph(f"Proprietor: {owner_name}", sub_style)]]
        header_table = Table(header_data, colWidths=[17*cm])
        header_table.setStyle(TableStyle([
            ("BACKGROUND", (0,0), (-1,-1), card),
            ("ROWBACKGROUNDS", (0,0), (-1,-1), [card]),
            ("TOPPADDING",    (0,0), (-1,-1), 12),
            ("BOTTOMPADDING", (0,0), (-1,-1), 12),
            ("LEFTPADDING",   (0,0), (-1,-1), 16),
            ("RIGHTPADDING",  (0,0), (-1,-1), 16),
        ]))
        story.append(header_table)
        story.append(Spacer(1, 0.3*cm))

        # Meta table
        meta_style_l = sty("ML", fontSize=10, textColor=mid,   alignment=TA_RIGHT)
        meta_style_v = sty("MV", fontSize=10, textColor=light, alignment=TA_LEFT, fontName="Helvetica-Bold")
        meta_data = [
            [Paragraph("Bill No.", meta_style_l), Paragraph(bill_number, meta_style_v)],
            [Paragraph("Date",     meta_style_l), Paragraph(now.strftime("%d %B %Y"), meta_style_v)],
            [Paragraph("Time",     meta_style_l), Paragraph(now.strftime("%I:%M %p"), meta_style_v)],
        ]
        meta_table = Table(meta_data, colWidths=[4*cm, 13*cm])
        meta_table.setStyle(TableStyle([
            ("BACKGROUND",    (0,0), (-1,-1), colors.HexColor("#1E1E1E")),
            ("TOPPADDING",    (0,0), (-1,-1), 5),
            ("BOTTOMPADDING", (0,0), (-1,-1), 5),
            ("LEFTPADDING",   (0,0), (-1,-1), 12),
            ("RIGHTPADDING",  (0,0), (-1,-1), 12),
        ]))
        story.append(meta_table)
        story.append(Spacer(1, 0.4*cm))

        # Items table
        col_h  = sty("CH", fontSize=11, textColor=dark, alignment=TA_CENTER, fontName="Helvetica-Bold")
        cell_l = sty("CL", fontSize=11, textColor=light, alignment=TA_LEFT)
        cell_c = sty("CC", fontSize=11, textColor=light, alignment=TA_CENTER)
        cell_r = sty("CR", fontSize=11, textColor=light, alignment=TA_RIGHT)

        table_data = [[Paragraph("#",col_h), Paragraph("Product / Item",col_h),
                       Paragraph("Qty",col_h), Paragraph("Rate",col_h), Paragraph("Amount",col_h)]]

        grand = 0
        for idx, item in enumerate(cart_items, 1):
            qty   = item.get("quantity", 0)
            price = item.get("unit_price", 0)
            total = item.get("total", qty * price)
            grand += total
            table_data.append([
                Paragraph(str(idx), cell_c),
                Paragraph(str(item.get("product_name","")), cell_l),
                Paragraph(str(int(qty)), cell_c),
                Paragraph(f"Rs.{price:.2f}", cell_r),
                Paragraph(f"Rs.{total:.2f}", cell_r),
            ])

        # Total row
        total_r_style = sty("TR", fontSize=13, textColor=dark, alignment=TA_RIGHT, fontName="Helvetica-Bold")
        total_v_style = sty("TV", fontSize=13, textColor=dark, alignment=TA_RIGHT, fontName="Helvetica-Bold")
        table_data.append([Paragraph("", cell_c), Paragraph("", cell_l),
                           Paragraph("", cell_c), Paragraph("TOTAL", total_r_style),
                           Paragraph(f"Rs.{grand:.2f}", total_v_style)])

        items_table = Table(table_data, colWidths=[1.2*cm, 8.3*cm, 2.2*cm, 2.8*cm, 2.8*cm])
        n = len(table_data)
        items_style = TableStyle([
            ("BACKGROUND",    (0, 0), (-1, 0),    white),
            ("BACKGROUND",    (0, n-1), (-1, n-1), white),
            ("LINEBELOW",     (0, 0),  (-1, 0),   0.5, colors.HexColor("#CCCCCC")),
            ("LINEABOVE",     (0, n-1), (-1, n-1), 0.5, colors.HexColor("#AAAAAA")),
            ("GRID",          (0, 1), (-1, n-2),  0.3, colors.HexColor("#2A2A2A")),
            ("TOPPADDING",    (0, 0), (-1, -1),  6),
            ("BOTTOMPADDING", (0, 0), (-1, -1),  6),
            ("LEFTPADDING",   (0, 0), (-1, -1),  8),
            ("RIGHTPADDING",  (0, 0), (-1, -1),  8),
        ])
        # Alternating rows
        for i in range(1, n-1):
            bg = colors.HexColor("#161616") if i % 2 == 0 else colors.HexColor("#1E1E1E")
            items_style.add("BACKGROUND", (0, i), (-1, i), bg)
        items_table.setStyle(items_style)
        story.append(items_table)
        story.append(Spacer(1, 0.6*cm))

        story.append(Paragraph("Thank you for your purchase!", footer_style))
        story.append(Spacer(1, 0.2*cm))
        story.append(HRFlowable(width="100%", thickness=0.3, color=colors.HexColor("#222222")))
        story.append(Spacer(1, 0.2*cm))
        story.append(Paragraph("ShopKeeper Pro — Offline Inventory Manager", tiny_style))

        doc.build(story)
        buf.seek(0)
        return buf.getvalue()

    except ImportError:
        return None


# ── SALES REPORT EXCEL ────────────────────────────────────────────────────────
def generate_sales_excel(sales_df, shop_name, period_label):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Sales Report"
    ws.sheet_view.showGridLines = False
    _set_widths(ws, [22, 30, 10, 16, 16, 20])
    NC = 6; LC = get_column_letter(NC)

    r = _header_band(ws, 1, f"{shop_name.upper()} — SALES REPORT",
                     f"Period: {period_label}  |  Generated: {datetime.datetime.now().strftime('%d %B %Y %I:%M %p')}", NC)

    if not sales_df.empty:
        total_rev = float(sales_df["total"].sum()) if "total" in sales_df.columns else 0
        for label, val in [("Total Revenue", f"Rs.{total_rev:,.2f}"),
                            ("Transactions", str(len(sales_df)))]:
            ws[f"A{r}"].value = label; ws[f"A{r}"].font = _font(sz=11, color=SUBTEXT)
            ws[f"A{r}"].fill = _f(MID); ws[f"A{r}"].alignment = _r()
            ws[f"B{r}"].value = val
            ws[f"B{r}"].font = Font(name="Calibri", bold=True, sz=12, color=WHITE)
            ws[f"B{r}"].fill = _f(MID); ws[f"B{r}"].alignment = _l()
            for col in ["C","D","E",LC]: ws[f"{col}{r}"].fill = _f(MID)
            ws.row_dimensions[r].height = 20; r += 1

        ws.merge_cells(f"A{r}:{LC}{r}")
        ws[f"A{r}"].fill = _f(MID); ws.row_dimensions[r].height = 10; r += 1

        dcols  = [c for c in ["bill_number","sold_at","product_name","quantity","unit_price","total"] if c in sales_df.columns]
        labels = {"bill_number":"Bill No.","sold_at":"Date & Time","product_name":"Product",
                  "quantity":"Qty","unit_price":"Rate (Rs.)","total":"Amount (Rs.)"}
        for ci, cn in enumerate(dcols, 1):
            c = ws.cell(row=r, column=ci)
            c.value = labels.get(cn, cn.replace("_"," ").title())
            c.font = Font(name="Calibri", bold=True, size=11, color=BG)
            c.fill = _f(WHITE); c.alignment = _c(); c.border = _s("BBBBBB")
        ws.row_dimensions[r].height = 22; r += 1

        grand = 0
        for idx, (_, row_data) in enumerate(sales_df.iterrows()):
            bg = CARD if idx % 2 == 0 else MID
            for ci, cn in enumerate(dcols, 1):
                c = ws.cell(row=r, column=ci)
                val = row_data.get(cn, "")
                if cn in ("unit_price","total"):
                    try: fv = round(float(val),2); c.value=fv; c.number_format='Rs.#,##0.00'; c.alignment=_r()
                    except: c.value=str(val); c.alignment=_r()
                    if cn=="total":
                        try: grand+=float(val)
                        except: pass
                elif cn=="quantity":
                    try: c.value=round(float(val),2); c.alignment=_c()
                    except: c.value=str(val); c.alignment=_c()
                else:
                    c.value=str(val) if val else ""; c.alignment=_l()
                c.font=_font(sz=10); c.fill=_f(bg); c.border=_s()
            ws.row_dimensions[r].height = 18; r += 1

        ws.merge_cells(f"A{r}:E{r}")
        ws[f"A{r}"].value="TOTAL"
        ws[f"A{r}"].font=Font(name="Calibri",bold=True,size=12,color=BG)
        ws[f"A{r}"].fill=_f(WHITE)
        ws[f"A{r}"].alignment=Alignment(horizontal="right",vertical="center")
        ws[f"A{r}"].border=_s("AAAAAA")
        ws[f"F{r}"].value=round(grand,2); ws[f"F{r}"].number_format='Rs.#,##0.00'
        ws[f"F{r}"].font=Font(name="Calibri",bold=True,size=12,color=BG)
        ws[f"F{r}"].fill=_f(WHITE); ws[f"F{r}"].alignment=_r()
        ws[f"F{r}"].border=_s("AAAAAA")
        ws.row_dimensions[r].height=24; r+=1

    ws.merge_cells(f"A{r}:{LC}{r}")
    ws[f"A{r}"].value="ShopKeeper Pro"
    ws[f"A{r}"].font=_font(sz=9,color="333333",italic=True)
    ws[f"A{r}"].alignment=_c(); ws[f"A{r}"].fill=_f(CARD)
    ws.row_dimensions[r].height=14
    ws.print_area=f"A1:{LC}{r}"
    buf=io.BytesIO(); wb.save(buf); buf.seek(0)
    return buf.getvalue()


# ── INVENTORY REPORT EXCEL ────────────────────────────────────────────────────
def generate_inventory_excel(products_df, shop_name):
    wb = openpyxl.Workbook()
    ws = wb.active; ws.title="Inventory"; ws.sheet_view.showGridLines=False
    _set_widths(ws, [28,18,12,10,14,14,12,16,12])
    NC=9; LC=get_column_letter(NC)

    r = _header_band(ws, 1, f"{shop_name.upper()} — INVENTORY REPORT",
                     f"Generated: {datetime.datetime.now().strftime('%d %B %Y %I:%M %p')}  |  Total: {len(products_df)} products", NC)

    if not products_df.empty:
        dcols = [c for c in ["name","barcode","category","quantity","unit","unit_price","cost_price","vendor","expiry_date"] if c in products_df.columns]
        labels = {"name":"Product","barcode":"Barcode","category":"Category","quantity":"Qty","unit":"Unit",
                  "unit_price":"Sell Price","cost_price":"Cost Price","vendor":"Vendor","expiry_date":"Expiry"}
        for ci, cn in enumerate(dcols, 1):
            c=ws.cell(row=r,column=ci); c.value=labels.get(cn,cn.title())
            c.font=Font(name="Calibri",bold=True,size=11,color=BG)
            c.fill=_f(WHITE); c.alignment=_c(); c.border=_s("BBBBBB")
        ws.row_dimensions[r].height=22; r+=1

        for idx,(_, rd) in enumerate(products_df.iterrows()):
            qty=0
            try: qty=float(rd.get("quantity",0))
            except: pass
            reorder=5
            try: reorder=float(rd.get("reorder_level",5))
            except: pass
            is_low=qty<=reorder
            bg="1C1400" if is_low else (CARD if idx%2==0 else MID)
            tc="C9A84C" if is_low else LIGHT
            for ci,cn in enumerate(dcols,1):
                c=ws.cell(row=r,column=ci); val=rd.get(cn,"")
                if cn in ("unit_price","cost_price"):
                    try: c.value=round(float(val),2); c.number_format='Rs.#,##0.00'; c.alignment=_r()
                    except: c.value=str(val) if val else ""; c.alignment=_r()
                elif cn=="quantity":
                    try: c.value=round(float(val),2); c.alignment=_c()
                    except: c.value=str(val); c.alignment=_c()
                else:
                    c.value=str(val) if val else ""; c.alignment=_l()
                c.font=_font(sz=10,color=tc); c.fill=_f(bg); c.border=_s()
            ws.row_dimensions[r].height=18; r+=1

    ws.merge_cells(f"A{r}:{LC}{r}")
    ws[f"A{r}"].value="Items in gold are below reorder level  |  ShopKeeper Pro"
    ws[f"A{r}"].font=_font(sz=9,color=GOLD,italic=True)
    ws[f"A{r}"].alignment=_c(); ws[f"A{r}"].fill=_f(CARD)
    ws.row_dimensions[r].height=14
    ws.print_area=f"A1:{LC}{r}"
    buf=io.BytesIO(); wb.save(buf); buf.seek(0)
    return buf.getvalue()


# ── SALES REPORT PDF ──────────────────────────────────────────────────────────
def generate_sales_pdf(sales_df, shop_name, period_label):
    try:
        from reportlab.lib.pagesizes import A4, landscape
        from reportlab.lib import colors
        from reportlab.lib.units import cm
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.lib.styles import ParagraphStyle
        from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT

        buf = io.BytesIO()
        doc = SimpleDocTemplate(buf, pagesize=landscape(A4),
                                leftMargin=1.5*cm, rightMargin=1.5*cm,
                                topMargin=1.5*cm, bottomMargin=1.5*cm)

        gold  = colors.HexColor("#C9A84C")
        dark  = colors.HexColor("#0D0D0D")
        card  = colors.HexColor("#161616")
        mid   = colors.HexColor("#1E1E1E")
        light = colors.HexColor("#E8E8E8")
        grey  = colors.HexColor("#666666")
        white = colors.white

        def sty(name, fontName="Helvetica", **kw): return ParagraphStyle(name, fontName=fontName, **kw)

        story = []
        title_sty = sty("T", fontSize=18, textColor=white,  alignment=TA_CENTER, fontName="Helvetica-Bold", spaceAfter=3)
        sub_sty   = sty("S", fontSize=10, textColor=grey,   alignment=TA_CENTER, spaceAfter=0)
        hdr_sty   = sty("H", fontSize=10, textColor=dark,   alignment=TA_CENTER, fontName="Helvetica-Bold")
        cell_sty  = sty("C", fontSize=9,  textColor=light,  alignment=TA_LEFT)
        cell_r    = sty("R", fontSize=9,  textColor=light,  alignment=TA_RIGHT)
        cell_c    = sty("CC",fontSize=9,  textColor=light,  alignment=TA_CENTER)
        tot_sty   = sty("TO",fontSize=10, textColor=dark,   alignment=TA_RIGHT, fontName="Helvetica-Bold")

        header_tbl = Table([[Paragraph(f"{shop_name.upper()} — SALES REPORT", title_sty)],
                             [Paragraph(f"Period: {period_label}  |  Generated: {datetime.datetime.now().strftime('%d %B %Y')}", sub_sty)]])
        header_tbl.setStyle(TableStyle([
            ("BACKGROUND",(0,0),(-1,-1),card),
            ("TOPPADDING",(0,0),(-1,-1),10),("BOTTOMPADDING",(0,0),(-1,-1),10),
        ]))
        story.append(header_tbl); story.append(Spacer(1,0.3*cm))

        if not sales_df.empty:
            total_rev = float(sales_df["total"].sum()) if "total" in sales_df.columns else 0
            summary = Table([[Paragraph(f"Total Revenue: Rs.{total_rev:,.2f}  |  Transactions: {len(sales_df)}", sty("SM",fontSize=11,textColor=gold,fontName="Helvetica-Bold",alignment=TA_CENTER))]])
            summary.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,-1),mid),("TOPPADDING",(0,0),(-1,-1),8),("BOTTOMPADDING",(0,0),(-1,-1),8)]))
            story.append(summary); story.append(Spacer(1,0.3*cm))

            dcols  = [c for c in ["bill_number","sold_at","product_name","quantity","unit_price","total"] if c in sales_df.columns]
            labels = {"bill_number":"Bill No.","sold_at":"Date & Time","product_name":"Product",
                      "quantity":"Qty","unit_price":"Rate","total":"Amount"}
            col_w  = {"bill_number":3.5*cm,"sold_at":4*cm,"product_name":7*cm,"quantity":2*cm,"unit_price":3*cm,"total":3*cm}

            tdata = [[Paragraph(labels.get(c,c), hdr_sty) for c in dcols]]
            grand = 0
            for _, row in sales_df.iterrows():
                row_cells = []
                for cn in dcols:
                    val = row.get(cn,"")
                    if cn in ("unit_price","total"):
                        try: fv=float(val); row_cells.append(Paragraph(f"Rs.{fv:.2f}",cell_r))
                        except: row_cells.append(Paragraph(str(val),cell_r))
                        if cn=="total":
                            try: grand+=float(val)
                            except: pass
                    elif cn=="quantity":
                        try: row_cells.append(Paragraph(str(int(float(val))),cell_c))
                        except: row_cells.append(Paragraph(str(val),cell_c))
                    else:
                        row_cells.append(Paragraph(str(val) if val else "",cell_sty))
                tdata.append(row_cells)

            empty_row = [Paragraph("",cell_sty)]*len(dcols)
            tdata.append(empty_row[:len(dcols)-2] + [Paragraph("TOTAL",tot_sty), Paragraph(f"Rs.{grand:.2f}",tot_sty)])

            widths = [col_w.get(c,3*cm) for c in dcols]
            items_table = Table(tdata, colWidths=widths, repeatRows=1)
            n = len(tdata)
            ts = TableStyle([
                ("BACKGROUND",(0,0),(-1,0),white),
                ("BACKGROUND",(0,n-1),(-1,n-1),white),
                ("LINEBELOW",(0,0),(-1,0),0.5,colors.HexColor("#CCCCCC")),
                ("LINEABOVE",(0,n-1),(-1,n-1),0.5,colors.HexColor("#AAAAAA")),
                ("GRID",(0,1),(-1,n-2),0.3,colors.HexColor("#2A2A2A")),
                ("TOPPADDING",(0,0),(-1,-1),5),("BOTTOMPADDING",(0,0),(-1,-1),5),
                ("LEFTPADDING",(0,0),(-1,-1),6),("RIGHTPADDING",(0,0),(-1,-1),6),
            ])
            for i in range(1,n-1):
                bg = colors.HexColor("#161616") if i%2==0 else colors.HexColor("#1E1E1E")
                ts.add("BACKGROUND",(0,i),(-1,i),bg)
            items_table.setStyle(ts)
            story.append(items_table)
        else:
            story.append(Paragraph("No sales data for this period.", sty("E",fontSize=12,textColor=grey,alignment=TA_CENTER)))

        story.append(Spacer(1,0.3*cm))
        story.append(Paragraph("ShopKeeper Pro — Offline Inventory Manager", sty("FT",fontSize=8,textColor=colors.HexColor("#333333"),alignment=TA_CENTER,italic=True)))
        doc.build(story)
        buf.seek(0)
        return buf.getvalue()
    except ImportError:
        return None
