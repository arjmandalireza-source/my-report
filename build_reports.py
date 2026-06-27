# -*- coding: utf-8 -*-
# build_reports.py - Phase 2: Build Reports, Pivots, and Dashboards

import pandas as pd
import numpy as np
from openpyxl import load_workbook
from openpyxl.styles import (
    PatternFill, Font, Alignment, Border, Side, GradientFill
)
from openpyxl.utils import get_column_letter
from openpyxl.utils.dataframe import dataframe_to_rows
from openpyxl.chart import BarChart, LineChart, PieChart, Reference
from openpyxl.chart.series import DataPoint
from openpyxl.formatting.rule import ColorScaleRule, DataBarRule, CellIsRule
import warnings
warnings.filterwarnings('ignore')

FILE_PATH = 'FMCG_Reports.xlsx'

# ─────────────────────────────────────────────
# STYLES
# ─────────────────────────────────────────────
COLORS = {
    'header_dark':   '1F3864',
    'header_mid':    '2E75B6',
    'header_light':  'BDD7EE',
    'accent_green':  '70AD47',
    'accent_orange': 'ED7D31',
    'accent_red':    'FF0000',
    'accent_yellow': 'FFD700',
    'row_alt':       'F2F7FC',
    'white':         'FFFFFF',
    'kpi_bg':        'DEEAF1',
    'positive':      'E2EFDA',
    'negative':      'FFDDC1',
    'total_row':     'D6E4F0',
}

def hdr_style(ws, cell, text, bg=COLORS['header_dark'], fg=COLORS['white'],
              bold=True, size=11, align='center', wrap=False):
    c = ws[cell]
    c.value = text
    c.font = Font(bold=bold, color=fg, size=size, name='Calibri')
    c.fill = PatternFill('solid', fgColor=bg)
    c.alignment = Alignment(horizontal=align, vertical='center', wrap_text=wrap)

def thin_border():
    s = Side(style='thin', color='BFBFBF')
    return Border(left=s, right=s, top=s, bottom=s)

def apply_border(ws, min_row, max_row, min_col, max_col):
    for row in ws.iter_rows(min_row=min_row, max_row=max_row,
                             min_col=min_col, max_col=max_col):
        for cell in row:
            cell.border = thin_border()

def set_col_width(ws, col, width):
    ws.column_dimensions[get_column_letter(col)].width = width

def money(ws, cell):
    ws[cell].number_format = '#,##0'

def pct(ws, cell):
    ws[cell].number_format = '0.0%'

def write_df(ws, df, start_row=1, start_col=1,
             header_bg=COLORS['header_mid'], index=False):
    """Write dataframe to worksheet with styled header."""
    if index:
        df = df.reset_index()
    cols = list(df.columns)
    # Header row
    for ci, col in enumerate(cols, start=start_col):
        cell = ws.cell(row=start_row, column=ci)
        cell.value = col
        cell.font = Font(bold=True, color=COLORS['white'], size=10, name='Calibri')
        cell.fill = PatternFill('solid', fgColor=header_bg)
        cell.alignment = Alignment(horizontal='center', vertical='center')
        cell.border = thin_border()
    # Data rows
    for ri, row_data in enumerate(df.itertuples(index=False), start=start_row+1):
        for ci, val in enumerate(row_data, start=start_col):
            cell = ws.cell(row=ri, column=ci)
            cell.value = val
            cell.border = thin_border()
            cell.alignment = Alignment(horizontal='center', vertical='center')
            if ri % 2 == 0:
                cell.fill = PatternFill('solid', fgColor=COLORS['row_alt'])
    return start_row + len(df) + 1


# ─────────────────────────────────────────────
# LOAD RAW DATA
# ─────────────────────────────────────────────
def load_data():
    print("Loading raw data...")
    sales     = pd.read_excel(FILE_PATH, sheet_name='Sales')
    customers = pd.read_excel(FILE_PATH, sheet_name='Customers')
    visitors  = pd.read_excel(FILE_PATH, sheet_name='Visitors')
    skus      = pd.read_excel(FILE_PATH, sheet_name='SKUs')
    targets   = pd.read_excel(FILE_PATH, sheet_name='Targets')
    returns   = pd.read_excel(FILE_PATH, sheet_name='Returns')

    sales['Date'] = pd.to_datetime(sales['Date'])
    sales['Month'] = sales['Date'].dt.month
    sales['MonthName'] = sales['Date'].dt.strftime('%b')
    sales['Quarter'] = sales['Date'].dt.quarter.map(
        {1:'Q1', 2:'Q2', 3:'Q3', 4:'Q4'})
    sales['YearMonth'] = sales['Date'].dt.to_period('M').astype(str)

    if 'Date' in returns.columns:
        returns['Date'] = pd.to_datetime(returns['Date'])
        returns['Month'] = returns['Date'].dt.month

    print(f"  Sales rows: {len(sales):,}")
    print(f"  Customers : {len(customers):,}")
    print(f"  Visitors  : {len(visitors):,}")
    return sales, customers, visitors, skus, targets, returns


# ─────────────────────────────────────────────
# SHEET 1 — EXECUTIVE DASHBOARD
# ─────────────────────────────────────────────
def build_executive_dashboard(wb, sales, targets, returns):
    print("Building Executive Dashboard...")
    ws = wb.create_sheet('Executive Dashboard')
    ws.sheet_view.showGridLines = False
    ws.freeze_panes = 'A6'

    # Title
    ws.merge_cells('A1:N2')
    ws['A1'] = 'FMCG EXECUTIVE DASHBOARD — 2024'
    ws['A1'].font = Font(bold=True, size=18, color=COLORS['white'], name='Calibri')
    ws['A1'].fill = PatternFill('solid', fgColor=COLORS['header_dark'])
    ws['A1'].alignment = Alignment(horizontal='center', vertical='center')
    ws.row_dimensions[1].height = 35
    ws.row_dimensions[2].height = 10

    # ── KPI Cards (row 3-5) ──
    total_gross   = sales['Gross_Sales'].sum()
    total_net     = sales['Net_Sales'].sum()
    total_gp      = sales['Gross_Profit'].sum()
    avg_margin    = sales['Gross_Margin'].mean()
    total_orders  = len(sales)
    active_cust   = sales['Customer_ID'].nunique()
    total_disc    = sales['Discount'].sum()
    disc_rate     = total_disc / total_gross if total_gross else 0

    ret_val = returns['Return_Value'].sum() if 'Return_Value' in returns.columns else 0
    ret_rate = ret_val / total_gross if total_gross else 0

    kpis = [
        ('Gross Sales',    f"{total_gross:,.0f}",  COLORS['header_mid']),
        ('Net Sales',      f"{total_net:,.0f}",    COLORS['header_mid']),
        ('Gross Profit',   f"{total_gp:,.0f}",     COLORS['accent_green']),
        ('Avg GP Margin',  f"{avg_margin:.1%}",    COLORS['accent_green']),
        ('Total Orders',   f"{total_orders:,}",    COLORS['accent_orange']),
        ('Active Customers', f"{active_cust:,}",   COLORS['accent_orange']),
        ('Discount Rate',  f"{disc_rate:.1%}",     'C55A11'),
        ('Return Rate',    f"{ret_rate:.1%}",      'C00000'),
    ]

    kpi_cols = [1, 2, 4, 5, 7, 8, 10, 11]
    ws.row_dimensions[3].height = 14
    ws.row_dimensions[4].height = 28
    ws.row_dimensions[5].height = 14

    for i, (label, value, color) in enumerate(kpis):
        col = kpi_cols[i]
        ws.merge_cells(
            start_row=3, start_column=col, end_row=3, end_column=col+1)
        ws.merge_cells(
            start_row=4, start_column=col, end_row=4, end_column=col+1)
        ws.merge_cells(
            start_row=5, start_column=col, end_row=5, end_column=col+1)

        lc = ws.cell(row=3, column=col)
        lc.value = label
        lc.font = Font(bold=True, size=9, color=COLORS['white'], name='Calibri')
        lc.fill = PatternFill('solid', fgColor=color)
        lc.alignment = Alignment(horizontal='center', vertical='center')

        vc = ws.cell(row=4, column=col)
        vc.value = value
        vc.font = Font(bold=True, size=14, color=COLORS['white'], name='Calibri')
        vc.fill = PatternFill('solid', fgColor=color)
        vc.alignment = Alignment(horizontal='center', vertical='center')

        bc = ws.cell(row=5, column=col)
        bc.fill = PatternFill('solid', fgColor=color)

    # ── Monthly Sales Trend (row 7+) ──
    monthly = (sales.groupby(['Month', 'MonthName'])
               .agg(Gross_Sales=('Gross_Sales','sum'),
                    Net_Sales=('Net_Sales','sum'),
                    Gross_Profit=('Gross_Profit','sum'),
                    Orders=('Sale_ID','count'))
               .reset_index()
               .sort_values('Month'))
    monthly['GP_Margin'] = monthly['Gross_Profit'] / monthly['Net_Sales']

    ws.cell(row=7, column=1).value = 'MONTHLY PERFORMANCE'
    ws.cell(row=7, column=1).font = Font(bold=True, size=12,
                                          color=COLORS['header_dark'])

    headers = ['Month','Gross Sales','Net Sales','Gross Profit',
               'GP Margin %','Orders']
    for ci, h in enumerate(headers, 1):
        c = ws.cell(row=8, column=ci)
        c.value = h
        c.font = Font(bold=True, color=COLORS['white'], size=10)
        c.fill = PatternFill('solid', fgColor=COLORS['header_mid'])
        c.alignment = Alignment(horizontal='center')
        c.border = thin_border()

    for ri, row in enumerate(monthly.itertuples(), start=9):
        vals = [row.MonthName, row.Gross_Sales, row.Net_Sales,
                row.Gross_Profit, row.GP_Margin, row.Orders]
        for ci, v in enumerate(vals, 1):
            c = ws.cell(row=ri, column=ci)
            c.value = v
            c.border = thin_border()
            c.alignment = Alignment(horizontal='center')
            if ri % 2 == 0:
                c.fill = PatternFill('solid', fgColor=COLORS['row_alt'])
            if ci in [2, 3, 4]:
                c.number_format = '#,##0'
            if ci == 5:
                c.number_format = '0.0%'

    # Total row
    tr = 9 + len(monthly)
    totals = ['TOTAL', monthly['Gross_Sales'].sum(), monthly['Net_Sales'].sum(),
              monthly['Gross_Profit'].sum(),
              monthly['Gross_Profit'].sum()/monthly['Net_Sales'].sum(),
              monthly['Orders'].sum()]
    for ci, v in enumerate(totals, 1):
        c = ws.cell(row=tr, column=ci)
        c.value = v
        c.font = Font(bold=True, color=COLORS['header_dark'])
        c.fill = PatternFill('solid', fgColor=COLORS['total_row'])
        c.border = thin_border()
        c.alignment = Alignment(horizontal='center')
        if ci in [2, 3, 4]:
            c.number_format = '#,##0'
        if ci == 5:
            c.number_format = '0.0%'

    # ── Brand Split (col 8+) ──
    brand_sum = (sales.groupby('Brand')
                 .agg(Net_Sales=('Net_Sales','sum'),
                      Gross_Profit=('Gross_Profit','sum'),
                      Orders=('Sale_ID','count'))
                 .reset_index())
    brand_sum['GP_Margin'] = brand_sum['Gross_Profit'] / brand_sum['Net_Sales']
    brand_sum['Sales_Share'] = brand_sum['Net_Sales'] / brand_sum['Net_Sales'].sum()

    ws.cell(row=7, column=8).value = 'BRAND PERFORMANCE'
    ws.cell(row=7, column=8).font = Font(bold=True, size=12,
                                          color=COLORS['header_dark'])

    bh = ['Brand','Net Sales','Gross Profit','GP Margin','Sales Share','Orders']
    for ci, h in enumerate(bh, 8):
        c = ws.cell(row=8, column=ci)
        c.value = h
        c.font = Font(bold=True, color=COLORS['white'], size=10)
        c.fill = PatternFill('solid', fgColor=COLORS['accent_green'])
        c.alignment = Alignment(horizontal='center')
        c.border = thin_border()

    for ri, row in enumerate(brand_sum.itertuples(), start=9):
        vals = [row.Brand, row.Net_Sales, row.Gross_Profit,
                row.GP_Margin, row.Sales_Share, row.Orders]
        for ci, v in enumerate(vals, 8):
            c = ws.cell(row=ri, column=ci)
            c.value = v
            c.border = thin_border()
            c.alignment = Alignment(horizontal='center')
            if ci in [9, 10]:
                c.number_format = '#,##0'
            if ci in [11, 12]:
                c.number_format = '0.0%'

    # ── Channel Split (col 8, below brand) ──
    ch_start = 9 + len(brand_sum) + 2
    channel_sum = (sales.groupby('Channel')
                   .agg(Net_Sales=('Net_Sales','sum'),
                        Orders=('Sale_ID','count'),
                        Customers=('Customer_ID','nunique'))
                   .reset_index())
    channel_sum['Sales_Share'] = (channel_sum['Net_Sales'] /
                                   channel_sum['Net_Sales'].sum())
    channel_sum = channel_sum.sort_values('Net_Sales', ascending=False)

    ws.cell(row=ch_start-1, column=8).value = 'CHANNEL PERFORMANCE'
    ws.cell(row=ch_start-1, column=8).font = Font(bold=True, size=12,
                                                    color=COLORS['header_dark'])

    ch_headers = ['Channel','Net Sales','Orders','Customers','Sales Share']
    for ci, h in enumerate(ch_headers, 8):
        c = ws.cell(row=ch_start, column=ci)
        c.value = h
        c.font = Font(bold=True, color=COLORS['white'], size=10)
        c.fill = PatternFill('solid', fgColor=COLORS['accent_orange'])
        c.alignment = Alignment(horizontal='center')
        c.border = thin_border()

    for ri, row in enumerate(channel_sum.itertuples(), start=ch_start+1):
        vals = [row.Channel, row.Net_Sales, row.Orders,
                row.Customers, row.Sales_Share]
        for ci, v in enumerate(vals, 8):
            c = ws.cell(row=ri, column=ci)
            c.value = v
            c.border = thin_border()
            c.alignment = Alignment(horizontal='center')
            if ci == 9:
                c.number_format = '#,##0'
            if ci == 12:
                c.number_format = '0.0%'

    # Column widths
    widths = {1:12, 2:16, 3:16, 4:16, 5:12, 6:10,
              8:18, 9:16, 10:16, 11:12, 12:12, 13:10}
    for col, w in widths.items():
        set_col_width(ws, col, w)

    # ── Line Chart: Monthly Net Sales ──
    chart = LineChart()
    chart.title = "Monthly Net Sales Trend"
    chart.style = 10
    chart.y_axis.title = "Net Sales"
    chart.x_axis.title = "Month"
    chart.width = 18
    chart.height = 10

    data_ref = Reference(ws, min_col=3, min_row=8,
                         max_row=8+len(monthly))
    cats_ref = Reference(ws, min_col=1, min_row=9,
                         max_row=8+len(monthly))
    chart.add_data(data_ref, titles_from_data=True)
    chart.set_categories(cats_ref)
    ws.add_chart(chart, 'A22')

    # ── Bar Chart: Channel Sales ──
    bar = BarChart()
    bar.type = 'col'
    bar.title = "Sales by Channel"
    bar.style = 10
    bar.width = 16
    bar.height = 10

    b_data = Reference(ws, min_col=9, min_row=ch_start,
                       max_row=ch_start+len(channel_sum))
    b_cats = Reference(ws, min_col=8, min_row=ch_start+1,
                       max_row=ch_start+len(channel_sum))
    bar.add_data(b_data, titles_from_data=True)
    bar.set_categories(b_cats)
    ws.add_chart(bar, 'H22')


# ─────────────────────────────────────────────
# SHEET 2 — SALES SUMMARY (Pivot-style)
# ─────────────────────────────────────────────
def build_sales_summary(wb, sales):
    print("Building Sales Summary...")
    ws = wb.create_sheet('Sales Summary')
    ws.sheet_view.showGridLines = False

    ws.merge_cells('A1:R1')
    ws['A1'] = 'SALES SUMMARY REPORT — 2024'
    ws['A1'].font = Font(bold=True, size=16, color=COLORS['white'])
    ws['A1'].fill = PatternFill('solid', fgColor=COLORS['header_dark'])
    ws['A1'].alignment = Alignment(horizontal='center', vertical='center')
    ws.row_dimensions[1].height = 30

    # ── Pivot: Month x Brand ──
    pivot1 = sales.pivot_table(
        values='Net_Sales', index='MonthName', columns='Brand',
        aggfunc='sum', margins=True, margins_name='Total'
    ).round(0)
    pivot1.index.name = 'Month'

    ws.cell(row=3, column=1).value = 'Net Sales by Month & Brand'
    ws.cell(row=3, column=1).font = Font(bold=True, size=12,
                                          color=COLORS['header_dark'])

    # Sort months
    month_order = ['Jan','Feb','Mar','Apr','May','Jun',
                   'Jul','Aug','Sep','Oct','Nov','Dec','Total']
    try:
        pivot1 = pivot1.reindex(
            [m for m in month_order if m in pivot1.index])
    except Exception:
        pass

    next_row = write_df(ws, pivot1.reset_index(), start_row=4,
                        header_bg=COLORS['header_mid'])

    # Format numbers
    for row in ws.iter_rows(min_row=5, max_row=next_row-1,
                             min_col=2, max_col=pivot1.shape[1]+1):
        for cell in row:
            if isinstance(cell.value, (int, float)):
                cell.number_format = '#,##0'

    # ── Pivot: Month x Channel ──
    pivot2 = sales.pivot_table(
        values='Net_Sales', index='MonthName', columns='Channel',
        aggfunc='sum', margins=True, margins_name='Total'
    ).round(0)
    pivot2.index.name = 'Month'

    ws.cell(row=next_row+1, column=1).value = 'Net Sales by Month & Channel'
    ws.cell(row=next_row+1, column=1).font = Font(bold=True, size=12,
                                                    color=COLORS['header_dark'])

    try:
        pivot2 = pivot2.reindex(
            [m for m in month_order if m in pivot2.index])
    except Exception:
        pass

    next_row2 = write_df(ws, pivot2.reset_index(), start_row=next_row+2,
                          header_bg=COLORS['accent_orange'])

    for row in ws.iter_rows(min_row=next_row+3, max_row=next_row2-1,
                             min_col=2, max_col=pivot2.shape[1]+1):
        for cell in row:
            if isinstance(cell.value, (int, float)):
                cell.number_format = '#,##0'

    # ── Pivot: Brand x Channel ──
    pivot3 = sales.pivot_table(
        values='Net_Sales', index='Brand', columns='Channel',
        aggfunc='sum', margins=True, margins_name='Total'
    ).round(0)
    pivot3.index.name = 'Brand'

    ws.cell(row=next_row2+1, column=1).value = 'Net Sales by Brand & Channel'
    ws.cell(row=next_row2+1, column=1).font = Font(bold=True, size=12,
                                                    color=COLORS['header_dark'])

    next_row3 = write_df(ws, pivot3.reset_index(), start_row=next_row2+2,
                          header_bg=COLORS['accent_green'])

    for row in ws.iter_rows(min_row=next_row2+3, max_row=next_row3-1,
                             min_col=2, max_col=pivot3.shape[1]+1):
        for cell in row:
            if isinstance(cell.value, (int, float)):
                cell.number_format = '#,##0'

    # ── Quarterly Summary ──
    q_sum = (sales.groupby(['Quarter','Brand'])
             .agg(Net_Sales=('Net_Sales','sum'),
                  Gross_Profit=('Gross_Profit','sum'),
                  Orders=('Sale_ID','count'))
             .reset_index())
    q_sum['GP_Margin'] = q_sum['Gross_Profit'] / q_sum['Net_Sales']

    ws.cell(row=next_row3+1, column=1).value = 'Quarterly Performance by Brand'
    ws.cell(row=next_row3+1, column=1).font = Font(bold=True, size=12,
                                                    color=COLORS['header_dark'])

    write_df(ws, q_sum, start_row=next_row3+2,
             header_bg=COLORS['header_dark'])

    # Column widths
    for col in range(1, 15):
        set_col_width(ws, col, 16)


# ─────────────────────────────────────────────
# SHEET 3 — REGIONAL REPORT
# ─────────────────────────────────────────────
def build_regional_report(wb, sales, targets):
    print("Building Regional Report...")
    ws = wb.create_sheet('Regional Report')
    ws.sheet_view.showGridLines = False

    ws.merge_cells('A1:L1')
    ws['A1'] = 'REGIONAL PERFORMANCE REPORT — 2024'
    ws['A1'].font = Font(bold=True, size=16, color=COLORS['white'])
    ws['A1'].fill = PatternFill('solid', fgColor=COLORS['header_dark'])
    ws['A1'].alignment = Alignment(horizontal='center', vertical='center')
    ws.row_dimensions[1].height = 30

    # ── Region Summary ──
    region_sum = (sales.groupby('Region')
                  .agg(Gross_Sales=('Gross_Sales','sum'),
                       Net_Sales=('Net_Sales','sum'),
                       Gross_Profit=('Gross_Profit','sum'),
                       Discount=('Discount','sum'),
                       Orders=('Sale_ID','count'),
                       Customers=('Customer_ID','nunique'),
                       Visitors=('Visitor_ID','nunique'))
                  .reset_index())
    region_sum['GP_Margin']    = region_sum['Gross_Profit'] / region_sum['Net_Sales']
    region_sum['Disc_Rate']    = region_sum['Discount'] / region_sum['Gross_Sales']
    region_sum['Sales_Share']  = region_sum['Net_Sales'] / region_sum['Net_Sales'].sum()
    region_sum['Avg_Order']    = region_sum['Net_Sales'] / region_sum['Orders']
    region_sum = region_sum.sort_values('Net_Sales', ascending=False)

    ws.cell(row=3, column=1).value = 'Regional Summary'
    ws.cell(row=3, column=1).font = Font(bold=True, size=12,
                                          color=COLORS['header_dark'])

    display_cols = ['Region','Gross_Sales','Net_Sales','Gross_Profit',
                    'GP_Margin','Disc_Rate','Sales_Share',
                    'Orders','Customers','Visitors','Avg_Order']
    next_row = write_df(ws, region_sum[display_cols], start_row=4,
                        header_bg=COLORS['header_mid'])

    for row in ws.iter_rows(min_row=5, max_row=next_row-1,
                             min_col=2, max_col=4):
        for cell in row:
            cell.number_format = '#,##0'
    for row in ws.iter_rows(min_row=5, max_row=next_row-1,
                             min_col=5, max_col=7):
        for cell in row:
            cell.number_format = '0.0%'
    for row in ws.iter_rows(min_row=5, max_row=next_row-1,
                             min_col=11, max_col=11):
        for cell in row:
            cell.number_format = '#,##0'

    # ── Region x Month Pivot ──
    reg_month = sales.pivot_table(
        values='Net_Sales', index='Region', columns='MonthName',
        aggfunc='sum', margins=True, margins_name='Total'
    ).round(0)

    month_order = ['Jan','Feb','Mar','Apr','May','Jun',
                   'Jul','Aug','Sep','Oct','Nov','Dec','Total']
    existing = [m for m in month_order if m in reg_month.columns]
    reg_month = reg_month[existing]

    ws.cell(row=next_row+1, column=1).value = 'Monthly Net Sales by Region'
    ws.cell(row=next_row+1, column=1).font = Font(bold=True, size=12,
                                                    color=COLORS['header_dark'])

    next_row2 = write_df(ws, reg_month.reset_index(), start_row=next_row+2,
                          header_bg=COLORS['accent_green'])

    for row in ws.iter_rows(min_row=next_row+3, max_row=next_row2-1,
                             min_col=2, max_col=15):
        for cell in row:
            if isinstance(cell.value, (int, float)):
                cell.number_format = '#,##0'

    # ── Region x Brand ──
    reg_brand = sales.pivot_table(
        values='Net_Sales', index='Region', columns='Brand',
        aggfunc='sum', margins=True, margins_name='Total'
    ).round(0)

    ws.cell(row=next_row2+1, column=1).value = 'Net Sales by Region & Brand'
    ws.cell(row=next_row2+1, column=1).font = Font(bold=True, size=12,
                                                    color=COLORS['header_dark'])

    next_row3 = write_df(ws, reg_brand.reset_index(), start_row=next_row2+2,
                          header_bg=COLORS['accent_orange'])

    for row in ws.iter_rows(min_row=next_row2+3, max_row=next_row3-1,
                             min_col=2, max_col=6):
        for cell in row:
            if isinstance(cell.value, (int, float)):
                cell.number_format = '#,##0'

    # Conditional formatting on region summary
    from openpyxl.formatting.rule import ColorScaleRule
    ws.conditional_formatting.add(
        f'C5:C{next_row-1}',
        ColorScaleRule(start_type='min', start_color='FFCCCC',
                       end_type='max',   end_color='CCFFCC')
    )

    for col in range(1, 15):
        set_col_width(ws, col, 16)


# ─────────────────────────────────────────────
# SHEET 4 — VISITOR PERFORMANCE
# ─────────────────────────────────────────────
def build_visitor_performance(wb, sales, visitors, targets):
    print("Building Visitor Performance...")
    ws = wb.create_sheet('Visitor Performance')
    ws.sheet_view.showGridLines = False

    ws.merge_cells('A1:N1')
    ws['A1'] = 'VISITOR PERFORMANCE REPORT — 2024'
    ws['A1'].font = Font(bold=True, size=16, color=COLORS['white'])
    ws['A1'].fill = PatternFill('solid', fgColor=COLORS['header_dark'])
    ws['A1'].alignment = Alignment(horizontal='center', vertical='center')
    ws.row_dimensions[1].height = 30

    # Annual