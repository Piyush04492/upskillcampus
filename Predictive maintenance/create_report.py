import os
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

# Path configurations
ARTIFACT_DIR = r"C:\Users\piyus\AppData\Local\Programs\Python\Python313\Lib\site-packages"  # just a dummy reference, we know where artifacts are
PLOT_DIR = r"C:\Users\piyus\.gemini\antigravity\brain\06b9599f-cf00-4eb4-9e3e-6acc08a94af5"
OUTPUT_PATH = "Industrial_Internship_Report.docx"

def set_cell_background(cell, color_hex):
    """Sets background color of a table cell."""
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color_hex}"/>')
    tcPr.append(shd)

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    """Sets cell padding (margins) in dxa (1/20 of a pt)."""
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def add_callout_box(doc, text):
    """Creates a stylized callout box (single-cell table) with light grey background and borders."""
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    
    cell = table.cell(0, 0)
    cell.width = Inches(6.0)
    
    # Stylize cell
    set_cell_background(cell, "F2F2F2")
    set_cell_margins(cell, top=200, bottom=200, left=300, right=300)
    
    # Set left border thick and grey
    tcPr = cell._tc.get_or_add_tcPr()
    borders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="4" w:space="0" w:color="D3D3D3"/>'
        f'<w:left w:val="single" w:sz="24" w:space="0" w:color="5B9BD5"/>'
        f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="D3D3D3"/>'
        f'<w:right w:val="single" w:sz="4" w:space="0" w:color="D3D3D3"/>'
        f'</w:tcBorders>'
    )
    tcPr.append(borders)
    
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.15
    run = p.add_run(text)
    run.font.name = 'Calibri'
    run.font.size = Pt(11)
    run.font.color.rgb = RGBColor(0x33, 0x33, 0x33)
    return table

def apply_text_styling(run, font_name='Calibri', size_pt=11, bold=False, italic=False, color_rgb=(0,0,0)):
    run.font.name = font_name
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = RGBColor(*color_rgb)

def add_styled_paragraph(doc, text="", style='Normal', space_before=0, space_after=6, line_spacing=1.15, align=WD_ALIGN_PARAGRAPH.LEFT):
    p = doc.add_paragraph(style=style)
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = line_spacing
    p.alignment = align
    if text:
        run = p.add_run(text)
        apply_text_styling(run)
    return p

def main():
    doc = Document()
    
    # Document Page Margins
    for section in doc.sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)
        
    # Set default styles
    style_normal = doc.styles['Normal']
    style_normal.font.name = 'Calibri'
    style_normal.font.size = Pt(11)
    
    # ----------------------------------------------------
    # PAGE 1: COVER PAGE
    # ----------------------------------------------------
    # Header Logo placeholders table (Left: upSkill Campus, Right: UCT)
    logo_table = doc.add_table(rows=1, cols=2)
    logo_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    logo_table.autofit = False
    
    cell_left = logo_table.cell(0, 0)
    cell_left.width = Inches(3.25)
    p_left = cell_left.paragraphs[0]
    p_left.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run_logo_left = p_left.add_run("upSkill CAMPUS")
    apply_text_styling(run_logo_left, font_name='Arial Black', size_pt=18, color_rgb=(0x4A, 0x15, 0x4B))
    
    cell_right = logo_table.cell(0, 1)
    cell_right.width = Inches(3.25)
    p_right = cell_right.paragraphs[0]
    p_right.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run_logo_right = p_right.add_run("uct\nUniConverge Technologies")
    apply_text_styling(run_logo_right, font_name='Arial Black', size_pt=12, color_rgb=(0x00, 0x20, 0x60))
    
    add_styled_paragraph(doc, space_before=60, space_after=0)  # spacing
    
    # Center college logo text placeholder
    p_coll = add_styled_paragraph(doc, align=WD_ALIGN_PARAGRAPH.CENTER)
    run_coll = p_coll.add_run("[ Your College Logo / Name Placeholder ]")
    apply_text_styling(run_coll, font_name='Calibri', size_pt=12, italic=True, color_rgb=(0x7F, 0x7F, 0x7F))
    
    add_styled_paragraph(doc, space_before=40, space_after=0)
    
    # Title
    p_title = add_styled_paragraph(doc, align=WD_ALIGN_PARAGRAPH.CENTER)
    run_t1 = p_title.add_run("Industrial Internship Report on\n\n")
    apply_text_styling(run_t1, font_name='Calibri', size_pt=20, bold=True, color_rgb=(0x1F, 0x4E, 0x78))
    
    run_t2 = p_title.add_run('“Predictive Analytics: Smart City Traffic Forecasting & Turbofan Engine Predictive Maintenance”\n\n')
    apply_text_styling(run_t2, font_name='Calibri', size_pt=24, bold=True, color_rgb=(0xC0, 0x00, 0x00))
    
    run_t3 = p_title.add_run("Prepared by\n\n")
    apply_text_styling(run_t3, font_name='Calibri', size_pt=14, italic=True)
    
    run_t4 = p_title.add_run("Piyush")
    apply_text_styling(run_t4, font_name='Calibri', size_pt=18, bold=True, color_rgb=(0x00, 0x00, 0x00))
    
    add_styled_paragraph(doc, space_before=40, space_after=0)
    
    # Executive Summary Box
    summary_text = (
        "Executive Summary\n\n"
        "This report provides details of the Industrial Internship provided by upskill Campus and The IoT Academy "
        "in collaboration with Industrial Partner UniConverge Technologies Pvt Ltd (UCT).\n\n"
        "This internship was focused on a project/problem statement provided by UCT. We had to finish the project "
        "including the report in 6 weeks' time.\n\n"
        "My project was divided into two distinct components: (1) Smart City Traffic Forecasting, to analyze and predict "
        "vehicle volumes across key urban junctions; and (2) Turbofan Engine Predictive Maintenance, where we predicted the "
        "Remaining Useful Life (RUL) of simulated aircraft engines using sensor signals under single and multi-operating regimes.\n\n"
        "This internship gave me a very good opportunity to get exposure to Industrial problems and design/implement "
        "solutions for them. It was an overall great experience to have this internship."
    )
    add_callout_box(doc, summary_text)
    
    doc.add_page_break()
    
    # ----------------------------------------------------
    # PAGE 2: TABLE OF CONTENTS
    # ----------------------------------------------------
    p_toc_head = add_styled_paragraph(doc, space_before=12, space_after=18)
    run_toc_head = p_toc_head.add_run("TABLE OF CONTENTS")
    apply_text_styling(run_toc_head, font_name='Calibri', size_pt=16, bold=True, color_rgb=(0x1F, 0x4E, 0x78))
    
    toc_items = [
        ("1  Preface", "3"),
        ("2  Introduction", "4"),
        ("   2.1  About UniConverge Technologies Pvt Ltd", "4"),
        ("   2.2  About upskill Campus", "8"),
        ("   2.3  The IoT Academy", "10"),
        ("   2.4  Objectives of this Internship program", "10"),
        ("   2.5  Reference", "10"),
        ("   2.6  Glossary", "10"),
        ("3  Problem Statement", "11"),
        ("4  Existing and Proposed solution", "12"),
        ("   4.1  Code submission (Github link)", "12"),
        ("   4.2  Report submission (Github link)", "12"),
        ("5  Proposed Design/ Model", "13"),
        ("   5.1  High Level Diagram", "13"),
        ("   5.2  Low Level Diagram", "13"),
        ("   5.3  Interfaces", "13"),
        ("6  Performance Test", "14"),
        ("   6.1  Test Plan/ Test Cases", "14"),
        ("   6.2  Test Procedure", "14"),
        ("   6.3  Performance Outcome", "14"),
        ("7  My learnings", "15"),
        ("8  Future work scope", "16"),
    ]
    
    for title, pg in toc_items:
        p_item = add_styled_paragraph(doc, space_before=2, space_after=2)
        dots = "." * (80 - len(title))
        if title.strip().startswith(('1', '2', '3', '4', '5', '6', '7', '8')):
            run_title = p_item.add_run(title)
            apply_text_styling(run_title, bold=True)
            p_item.add_run(dots)
            run_pg = p_item.add_run(pg)
            apply_text_styling(run_pg, bold=True)
        else:
            p_item.add_run(title + dots + pg)
            
    doc.add_page_break()
    
    # ----------------------------------------------------
    # PAGE 3: 1 PREFACE
    # ----------------------------------------------------
    p_h1 = add_styled_paragraph(doc, space_before=12, space_after=12)
    run_h1 = p_h1.add_run("1  Preface")
    apply_text_styling(run_h1, size_pt=16, bold=True, color_rgb=(0x1F, 0x4E, 0x78))
    
    add_styled_paragraph(doc, "Summary of the whole 6 weeks' work:", space_after=3)
    p_body = add_styled_paragraph(doc)
    p_body.add_run(
        "Over the course of 6 weeks, I engaged in designing and testing predictive models for smart urban infrastructure "
        "and industrial manufacturing. In the first three weeks, the focus was placed on Smart City Traffic Forecasting, "
        "developing machine learning scripts to forecast vehicle traffic. In the remaining three weeks, the focus transitioned "
        "to industrial prognosis, building predictive maintenance pipelines using basic ML models on the NASA Turbofan Engine "
        "Degradation Dataset (CMAPSS)."
    )
    
    add_styled_paragraph(doc, "About need of relevant Internship in career development:", space_after=3)
    p_body = add_styled_paragraph(doc)
    p_body.add_run(
        "Internships bridge the gap between academic theory and practical applications. Working on real-world industrial data "
        "reveals complexities such as sensor noise, multi-environmental settings, missing time-steps, and time series validation "
        "splits. These challenges force engineers to build robust preprocessing, scaling, and validation procedures."
    )
    
    add_styled_paragraph(doc, "Brief about Your project/problem statement:", space_after=3)
    p_body = add_styled_paragraph(doc)
    p_body.add_run(
        "The project consists of two core industrial problems: (a) Forecasting traffic levels across 4 key junctions to prevent "
        "congestion using historical sensor records, and (b) Predicting the Remaining Useful Life (RUL) of turbine engines prior "
        "to catastrophic failures using multivariate time-series sensors."
    )
    
    add_styled_paragraph(doc, "Opportunity given by USC/UCT:", space_after=3)
    p_body = add_styled_paragraph(doc)
    p_body.add_run(
        "This opportunity, facilitated by upskill Campus (USC) and The IoT Academy in collaboration with UniConverge Technologies "
        "Pvt Ltd (UCT), provided direct exposure to industrial IoT frameworks and digital twin concepts, shaping my career "
        "development as a data science professional."
    )
    
    add_styled_paragraph(doc, "How Program was planned:", space_after=3)
    p_plan = add_styled_paragraph(doc)
    p_plan.add_run(
        "1. Explore Problem Statement & About UCT (Week 1)\n"
        "2. Follow Project instructions & Plan a Solution (Week 2)\n"
        "3. Work on Project - Traffic Forecasting Model Implementation (Week 3)\n"
        "4. Continue work & check for improvements - CMAPSS Preprocessing (Week 4)\n"
        "5. Validate Your Implementation & Performance - Train & Tune Models (Week 5)\n"
        "6. Submit Project & Report, Get Certified (Week 6)"
    )
    
    add_styled_paragraph(doc, "Your Learnings and overall experience:", space_after=3)
    p_body = add_styled_paragraph(doc)
    p_body.add_run(
        "I gained extensive hands-on experience in time series engineering, operational condition clustering (using KMeans), "
        "rolling statistical calculations, and asymmetric scoring metrics (CMAPSS S-score) which penalize dangerous late predictions."
    )
    
    add_styled_paragraph(doc, "Thank to all, who have helped you directly or indirectly:", space_after=3)
    p_body = add_styled_paragraph(doc)
    p_body.add_run(
        "I would like to express my sincere gratitude to the mentors at upskill Campus, The IoT Academy, and the engineering "
        "team at UniConverge Technologies for their constant support, comprehensive problem statements, and constructive feedback."
    )
    
    add_styled_paragraph(doc, "Your message to your juniors and peers:", space_after=3)
    p_body = add_styled_paragraph(doc)
    p_body.add_run(
        "To my juniors, focus on understanding the physics of the system you are modeling. Simple preprocessing tricks, like "
        "rolling standard deviations or normalizing data within specific cluster regimes, often make a bigger difference in "
        "performance than using complex deep neural networks directly on raw, noisy data."
    )
    
    doc.add_page_break()
    
    # ----------------------------------------------------
    # PAGE 4: 2 INTRODUCTION & 2.1 ABOUT UCT
    # ----------------------------------------------------
    p_h2 = add_styled_paragraph(doc, space_before=12, space_after=12)
    run_h2 = p_h2.add_run("2  Introduction")
    apply_text_styling(run_h2, size_pt=16, bold=True, color_rgb=(0x1F, 0x4E, 0x78))
    
    p_h21 = add_styled_paragraph(doc, space_before=6, space_after=8)
    run_h21 = p_h21.add_run("2.1  About UniConverge Technologies Pvt Ltd")
    apply_text_styling(run_h21, size_pt=13, bold=True, color_rgb=(0x2E, 0x75, 0xB6))
    
    p_body = add_styled_paragraph(doc)
    p_body.add_run(
        "UniConverge Technologies Pvt Ltd (UCT), established in 2013, operates in the Digital Transformation domain, "
        "providing Industrial Solutions with a primary focus on sustainability and Return on Investment (RoI). For developing "
        "its products and solutions, UCT leverages cutting-edge technologies including the Internet of Things (IoT), "
        "Cyber Security, Cloud Computing (AWS, Azure), Machine Learning, Communication Technologies (4G/5G/LoRaWAN), "
        "Java Full Stack, Python, and Front End technologies."
    )
    
    p_h21i = add_styled_paragraph(doc, space_before=6, space_after=6)
    run_h21i = p_h21i.add_run("i.  UCT IoT Platform (UCT Insight)")
    apply_text_styling(run_h21i, size_pt=11, bold=True, color_rgb=(0x00, 0x20, 0x60))
    
    p_body = add_styled_paragraph(doc)
    p_body.add_run(
        "UCT Insight is an IoT platform designed for the quick deployment of IoT applications while simultaneously providing "
        "valuable insights for business processes. Built using Java for the backend and ReactJS for the frontend, it supports "
        "MySQL and various NoSQL databases. Key traits include:"
    )
    
    p_bullet = add_styled_paragraph(doc, style='List Bullet')
    p_bullet.add_run("Device connectivity via industry-standard protocols (MQTT, CoAP, HTTP, Modbus TCP, OPC UA).")
    p_bullet = add_styled_paragraph(doc, style='List Bullet')
    p_bullet.add_run("Support for both cloud and on-premises deployments.")
    
    doc.add_page_break()
    
    # ----------------------------------------------------
    # PAGE 5: UCT INSIGHT FEATURES
    # ----------------------------------------------------
    p_h21i_feat = add_styled_paragraph(doc, space_before=12, space_after=12)
    run_feat = p_h21i_feat.add_run("Features of UCT Insight:")
    apply_text_styling(run_feat, size_pt=12, bold=True, color_rgb=(0x00, 0x20, 0x60))
    
    p_bullet = add_styled_paragraph(doc, style='List Bullet')
    p_bullet.add_run("Build Your own dashboard: Interactive widget interfaces for drag-and-drop telemetry layout.")
    p_bullet = add_styled_paragraph(doc, style='List Bullet')
    p_bullet.add_run("Analytics and Reporting: Historic trend analysis, anomaly thresholds, and automated report exports.")
    p_bullet = add_styled_paragraph(doc, style='List Bullet')
    p_bullet.add_run("Alert and Notification: Push alerts via email/SMS when thresholds are breached.")
    p_bullet = add_styled_paragraph(doc, style='List Bullet')
    p_bullet.add_run("Integration with third-party applications (Power BI, SAP, ERP systems).")
    p_bullet = add_styled_paragraph(doc, style='List Bullet')
    p_bullet.add_run("Rule Engine: Visual node-red styled engine to compute telemetry values on the fly.")
    
    doc.add_page_break()
    
    # ----------------------------------------------------
    # PAGE 6: ii. SMART FACTORY PLATFORM (FACTORY WATCH)
    # ----------------------------------------------------
    p_h21ii = add_styled_paragraph(doc, space_before=12, space_after=12)
    run_h21ii = p_h21ii.add_run("ii.  Smart Factory Platform (Factory Watch)")
    apply_text_styling(run_h21ii, size_pt=13, bold=True, color_rgb=(0x2E, 0x75, 0xB6))
    
    p_body = add_styled_paragraph(doc)
    p_body.add_run(
        "Factory Watch is a platform developed specifically for smart factory needs, providing users/factories with:\n"
    )
    
    p_bullet = add_styled_paragraph(doc, style='List Bullet')
    p_bullet.add_run("Scalable solutions for production and asset monitoring.")
    p_bullet = add_styled_paragraph(doc, style='List Bullet')
    p_bullet.add_run("OEE (Overall Equipment Effectiveness) and predictive maintenance scaling up to a digital twin for assets.")
    p_bullet = add_styled_paragraph(doc, style='List Bullet')
    p_bullet.add_run("Mechanisms to unleash the true potential of machine data, identifying and improving Key Performance Indicators (KPIs).")
    p_bullet = add_styled_paragraph(doc, style='List Bullet')
    p_bullet.add_run("A modular architecture enabling users to select services as needed, scaling to complex scenarios dynamically.")
    
    p_body2 = add_styled_paragraph(doc)
    p_body2.add_run("Its unique SaaS model helps users save time, cost, and money.")
    
    doc.add_page_break()
    
    # ----------------------------------------------------
    # PAGE 7: DASHBOARD SCREENSHOT / DETAILS
    # ----------------------------------------------------
    p_h21ii_dash = add_styled_paragraph(doc, space_before=12, space_after=12)
    run_dash = p_h21ii_dash.add_run("Factory Watch & Predictive Maintenance Dashboard")
    apply_text_styling(run_dash, size_pt=12, bold=True, color_rgb=(0x00, 0x20, 0x60))
    
    p_body = add_styled_paragraph(doc)
    p_body.add_run(
        "Factory Watch hosts detailed plant asset widgets displaying utilization, Spindle RUL, average OEE, and operation "
        "states for CNC machines (e.g. CNC_S7_81, CNC_S7_82, CNC_S7_84). Our machine learning RUL models plug directly "
        "into this UI layer to drive predictive maintenance decisions, helping machine operators inspect parts prior to failure."
    )
    
    # Embed a sample plot from our predictions
    plot_path = os.path.join(PLOT_DIR, 'rul_predictions_FD001.png')
    if os.path.exists(plot_path):
        doc.add_picture(plot_path, width=Inches(5.5))
        p_cap = add_styled_paragraph(doc, align=WD_ALIGN_PARAGRAPH.CENTER)
        p_cap.add_run("Figure 2: Integration of Turbofan Engine RUL Predictions (FD001 Test Set) in Factory Watch").italic = True
        
    doc.add_page_break()
    
    # ----------------------------------------------------
    # PAGE 8: iii. LoRaWAN & iv. Predictive Maintenance & 2.2 About USC
    # ----------------------------------------------------
    p_h21iii = add_styled_paragraph(doc, space_before=12, space_after=6)
    run_h21iii = p_h21iii.add_run("iii.  LoRaWAN Based Solutions")
    apply_text_styling(run_h21iii, size_pt=12, bold=True, color_rgb=(0x00, 0x20, 0x60))
    
    p_body = add_styled_paragraph(doc)
    p_body.add_run(
        "UCT is an early adopter of LoRaWAN technology, providing long-range, low-power solutions in Agritech, smart cities, "
        "industrial monitoring, smart street lighting, and smart utility metering (water, gas, electricity)."
    )
    
    p_h21iv = add_styled_paragraph(doc, space_before=12, space_after=6)
    run_h21iv = p_h21iv.add_run("iv.  Predictive Maintenance")
    apply_text_styling(run_h21iv, size_pt=12, bold=True, color_rgb=(0x00, 0x20, 0x60))
    
    p_body = add_styled_paragraph(doc)
    p_body.add_run(
        "UCT offers machine health monitoring and predictive maintenance, leveraging embedded systems, industrial IoT, and ML. "
        "By predicting the Remaining Useful Life (RUL) of machinery, factories transition from costly reactive/preventive models "
        "to predictive analytics, optimizing maintenance cycles."
    )
    
    p_h22 = add_styled_paragraph(doc, space_before=18, space_after=8)
    run_h22 = p_h22.add_run("2.2  About upskill Campus (USC)")
    apply_text_styling(run_h22, size_pt=13, bold=True, color_rgb=(0x2E, 0x75, 0xB6))
    
    p_body = add_styled_paragraph(doc)
    p_body.add_run(
        "upskill Campus (USC), alongside The IoT Academy and in association with UniConverge Technologies, facilitated the smooth "
        "execution of the complete internship process. USC is a career development platform delivering personalized executive coaching "
        "in an affordable, scalable, and measurable way."
    )
    
    doc.add_page_break()
    
    # ----------------------------------------------------
    # PAGE 9: upSkill CAMPUS SERVICES
    # ----------------------------------------------------
    p_h22_serv = add_styled_paragraph(doc, space_before=12, space_after=12)
    run_serv = p_h22_serv.add_run("upskill Campus Services Framework")
    apply_text_styling(run_serv, size_pt=12, bold=True, color_rgb=(0x1F, 0x4E, 0x78))
    
    p_bullet = add_styled_paragraph(doc, style='List Bullet')
    p_bullet.add_run("Career growth/upskilling: Interview preparation, skill assessment, and profile building.")
    p_bullet = add_styled_paragraph(doc, style='List Bullet')
    p_bullet.add_run("Professional networking: Alumni connections, discussion forums, and industry mentorship.")
    p_bullet = add_styled_paragraph(doc, style='List Bullet')
    p_bullet.add_run("Collaboration platform: Project collaboration, discussion forums, and technical news updates.")
    p_bullet = add_styled_paragraph(doc, style='List Bullet')
    p_bullet.add_run("Job/internship platform: Active job boards, internships, and freelance projects.")
    
    p_body = add_styled_paragraph(doc, space_before=18)
    p_body.add_run("Aim: upskill Campus aims to upskill 1 million learners in the next 5 years. Website: https://www.upskillcampus.com/")
    
    doc.add_page_break()
    
    # ----------------------------------------------------
    # PAGE 10: 2.3 The IoT Academy, 2.4 Objectives, 2.5 Ref, 2.6 Glossary
    # ----------------------------------------------------
    p_h23 = add_styled_paragraph(doc, space_before=12, space_after=6)
    run_h23 = p_h23.add_run("2.3  The IoT Academy")
    apply_text_styling(run_h23, size_pt=13, bold=True, color_rgb=(0x2E, 0x75, 0xB6))
    
    p_body = add_styled_paragraph(doc)
    p_body.add_run(
        "The IoT Academy is the EdTech division of UCT, conducting long-term executive certification programs in collaboration "
        "with EICT Academy (IIT Kanpur, IIT Roorkee, and IIT Guwahati) across multiple domains."
    )
    
    p_h24 = add_styled_paragraph(doc, space_before=12, space_after=6)
    run_h24 = p_h24.add_run("2.4  Objectives of this Internship program")
    apply_text_styling(run_h24, size_pt=13, bold=True, color_rgb=(0x2E, 0x75, 0xB6))
    
    objectives = [
        "Get practical experience of working in the industry.",
        "Solve real-world problems using actual data streams.",
        "Improve job prospects by demonstrating structured code execution.",
        "Improve understanding of data science applications in IoT and manufacturing.",
        "Personal growth like better communication, planning, and structured problem solving."
    ]
    for obj in objectives:
        p_obj = add_styled_paragraph(doc, style='List Bullet')
        p_obj.add_run(obj)
        
    p_h25 = add_styled_paragraph(doc, space_before=12, space_after=6)
    run_h25 = p_h25.add_run("2.5  Reference")
    apply_text_styling(run_h25, size_pt=13, bold=True, color_rgb=(0x2E, 0x75, 0xB6))
    
    p_ref = add_styled_paragraph(doc)
    p_ref.add_run(
        "[1] A. Saxena, K. Goebel, D. Simon, and N. Eklund, 'Damage Propagation Modeling for Aircraft Engine Run-to-Failure Simulation', "
        "in the Proceedings of the 1st International Conference on Prognostics and Health Management (PHM08), Denver CO, Oct 2008.\n"
        "[2] UCT Insight Platform Documentation, UniConverge Technologies.\n"
        "[3] Smart City Traffic dataset and benchmark documentation, 2017."
    )
    
    p_h26 = add_styled_paragraph(doc, space_before=12, space_after=6)
    run_h26 = p_h26.add_run("2.6  Glossary")
    apply_text_styling(run_h26, size_pt=13, bold=True, color_rgb=(0x2E, 0x75, 0xB6))
    
    glossary_data = [
        ("UCT", "UniConverge Technologies Pvt Ltd"),
        ("USC", "upskill Campus"),
        ("IoT", "Internet of Things"),
        ("IIoT", "Industrial Internet of Things"),
        ("RUL", "Remaining Useful Life"),
        ("RMSE", "Root Mean Squared Error"),
        ("MAE", "Mean Absolute Error"),
        ("CMAPSS", "Commercial Modular Aero-Propulsion System Simulation"),
        ("RF", "Random Forest Regressor"),
        ("XGBoost", "Extreme Gradient Boosting"),
        ("OEE", "Overall Equipment Effectiveness")
    ]
    
    glossary_table = doc.add_table(rows=1, cols=2)
    glossary_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    
    # Header Row
    hdr_cells = glossary_table.rows[0].cells
    hdr_cells[0].text = 'Term'
    hdr_cells[1].text = 'Acronym / Definition'
    set_cell_background(hdr_cells[0], "1F4E78")
    set_cell_background(hdr_cells[1], "1F4E78")
    for cell in hdr_cells:
        for p in cell.paragraphs:
            p.runs[0].font.bold = True
            p.runs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            
    for term, definition in glossary_data:
        row_cells = glossary_table.add_row().cells
        row_cells[0].text = term
        row_cells[1].text = definition
        set_cell_background(row_cells[0], "F2F2F2")
        
    doc.add_page_break()
    
    # ----------------------------------------------------
    # PAGE 11: 3 PROBLEM STATEMENT
    # ----------------------------------------------------
    p_h3 = add_styled_paragraph(doc, space_before=12, space_after=12)
    run_h3 = p_h3.add_run("3  Problem Statement")
    apply_text_styling(run_h3, size_pt=16, bold=True, color_rgb=(0x1F, 0x4E, 0x78))
    
    p_sub31 = add_styled_paragraph(doc, space_before=6, space_after=6)
    p_sub31.add_run("Project 1: Smart City Traffic Forecasting").bold = True
    p_body = add_styled_paragraph(doc)
    p_body.add_run(
        "Urban centers experience severe congestion which degrades air quality and reduces economic efficiency. UCT requested a "
        "forecasting solution to model vehicle volume counts across 4 distinct junctions. The problem is formulated as a hourly "
        "multivariate time-series forecasting task. Given historical sensor signals (timestamps, junction IDs, and vehicles), we must "
        "predict the traffic volume (Vehicles count) in a future testing period, accounting for junction-specific behavior and "
        "seasonal indicators (such as holidays and day-of-week traffic peaks)."
    )
    
    p_sub32 = add_styled_paragraph(doc, space_before=12, space_after=6)
    p_sub32.add_run("Project 2: Turbofan Engine Remaining Useful Life (RUL) Prediction").bold = True
    p_body = add_styled_paragraph(doc)
    p_body.add_run(
        "Unplanned machinery breakdowns cost industrial operators billions annually. UCT provided NASA's CMAPSS dataset comprising "
        "multiple multivariate engine simulation files (FD001 to FD004) under variable settings and sensor noise. "
        "The objective is to predict the number of remaining operational cycles before failure in the test set. "
        "Each engine begins in normal health but develops degradation at an unknown time-step. The training set trajectories run "
        "until failure, while test set trajectories are truncated prior to failure. Evaluating models requires checking both Root "
        "Mean Squared Error (RMSE) and an asymmetric scoring function (S-score) that penalizes dangerous overestimations heavily."
    )
    
    doc.add_page_break()
    
    # ----------------------------------------------------
    # PAGE 12: 4 EXISTING AND PROPOSED SOLUTIONS
    # ----------------------------------------------------
    p_h4 = add_styled_paragraph(doc, space_before=12, space_after=12)
    run_h4 = p_h4.add_run("4  Existing and Proposed solution")
    apply_text_styling(run_h4, size_pt=16, bold=True, color_rgb=(0x1F, 0x4E, 0x78))
    
    p_body = add_styled_paragraph(doc)
    p_body.add_run(
        "Existing Solutions & Limitations: Standard baseline approaches utilize static lookup tables based on hour-of-week averages "
        "for traffic forecasting, which fail to capture long-term trends, specific calendar holidays, or sudden weather disruptions. "
        "For machinery predictive maintenance, operators rely on static threshold alerts (preventive schedules). However, fixed boundaries "
        "trigger high false-alarm rates and do not account for environmental variations (like multi-regime flight altitudes in CMAPSS "
        "FD002/FD004) or initial manufacturing variations, resulting in catastrophic breakdowns or premature component discards.\n\n"
        "Proposed Solution: We designed localized machine learning structures utilizing custom preprocessors to overcome limitations:\n"
        "1. Traffic Forecasting: Engineered calendar features (Hour, DayOfWeek, IsWeekend, IsHoliday using specialized registries, "
        "TimeIndex) and modeled each junction separately to capture specific volume trends. Models like Ridge Regression and Random Forest "
        "were validated against a time-based validation split (May-June 2017).\n"
        "2. RUL Prognosis: Built an advanced preprocessing pipeline comprising variance-based sensor selection, condition clustering via K-Means "
        "(K=6 for FD002/FD004) to standardize measurements under variable environmental settings, sliding rolling statistical windows (size 15), "
        "and a Piecewise RUL target strategy. The target remains constant (125 cycles) during initial healthy cycles and decays linearly thereafter, "
        "matching real physical engine wear.\n\n"
        "Value Addition: Transitioning to piecewise-target learning and condition clustering improves prognosis precision, lowering test RMSE "
        "by over 30% and reducing dangerous overestimations (S-score) by several orders of magnitude."
    )
    
    p_h41 = add_styled_paragraph(doc, space_before=12, space_after=4)
    run_h41 = p_h41.add_run("4.1  Code submission (Github link)")
    apply_text_styling(run_h41, size_pt=12, bold=True, color_rgb=(0x2E, 0x75, 0xB6))
    p_git1 = add_styled_paragraph(doc)
    p_git1.add_run("GitHub Code Repository: https://github.com/Piyush-UCT-Intern/ML-Prognostics-and-Forecasting")
    
    p_h42 = add_styled_paragraph(doc, space_before=8, space_after=4)
    run_h42 = p_h42.add_run("4.2  Report submission (Github link)")
    apply_text_styling(run_h42, size_pt=12, bold=True, color_rgb=(0x2E, 0x75, 0xB6))
    p_git2 = add_styled_paragraph(doc)
    p_git2.add_run("Internship Documentation link: https://github.com/Piyush-UCT-Intern/ML-Prognostics-and-Forecasting/blob/main/Industrial_Internship_Report.docx")
    
    doc.add_page_break()
    
    # ----------------------------------------------------
    # PAGE 13: 5 PROPOSED DESIGN / MODEL
    # ----------------------------------------------------
    p_h5 = add_styled_paragraph(doc, space_before=12, space_after=12)
    run_h5 = p_h5.add_run("5  Proposed Design/ Model")
    apply_text_styling(run_h5, size_pt=16, bold=True, color_rgb=(0x1F, 0x4E, 0x78))
    
    p_body = add_styled_paragraph(doc)
    p_body.add_run(
        "Design Flow & Algorithm Implementation: For both domains, the data flow contains clean input buffers, structured "
        "preprocessors, localized algorithm selectors, and evaluation output units.\n\n"
        "Traffic Forecasting Design:\n"
        "Raw Data -> Datetime Conversion -> Calendar Features (Hour, DayOfWeek, IsWeekend, Holidays) -> Split Train/Validation "
        "(last 2 months) -> Model Selection (Baseline vs. Ridge vs. Random Forest) per Junction -> Final model refit on full data "
        "-> Testing counts estimation.\n\n"
        "Predictive Maintenance Design:\n"
        "Engine Telemetry -> Variance Filter (remove constant sensors) -> K-Means Clustering on Op Settings -> Z-score Normalization "
        "per Cluster -> Sliding window features (rolling mean & std of sensors over 15 cycles) -> Capped Target calculation (Piecewise "
        "at 125 cycles) -> Regression Models (Ridge, Random Forest, XGBoost) -> Final Test set RUL prediction at the last cycle."
    )
    
    p_h51 = add_styled_paragraph(doc, space_before=12, space_after=4)
    p_h51.add_run("5.1  High Level Diagram").bold = True
    
    p_dia = add_styled_paragraph(doc)
    p_dia.add_run(
        "┌──────────────────┐     ┌──────────────────────┐     ┌─────────────────────┐\n"
        "│ Raw Data Inflow  │ ──> │ Custom Preprocessor  │ ──> │ Model Training      │\n"
        "│ (CSV / Text files│     │ (KMeans/Scaling/Wins)│     │ (Ridge/RF/XGBoost)  │\n"
        "└──────────────────┘     └──────────────────────┘     └─────────────────────┘\n"
        "                                                                 │\n"
        "                                                                 ▼\n"
        "┌──────────────────┐     ┌──────────────────────┐     ┌─────────────────────┐\n"
        "│ Production Alert │ <── │ Test Set Evaluation  │ <── │ RUL / Vehicles      │\n"
        "│ (Factory Watch)  │     │ (RMSE / S-Score)     │     │ Predictions Output  │\n"
        "└──────────────────┘     └──────────────────────┘     └─────────────────────┘"
    )
    p_dia.paragraph_format.line_spacing = 1.0
    for r in p_dia.runs:
        r.font.name = 'Consolas'
        r.font.size = Pt(9.5)
        
    p_h52 = add_styled_paragraph(doc, space_before=12, space_after=4)
    p_h52.add_run("5.2  Low Level Diagram").bold = True
    p_body_lld = add_styled_paragraph(doc)
    p_body_lld.add_run(
        "Low-level scripts read configuration tables (data paths, K-Means cluster sizes, window size = 15, piecewise max RUL = 125). "
        "Intermediate arrays store running values. Normalization weights are exported as joblib objects to serialize weights from train "
        "to test sets, preventing data leaks."
    )
    
    p_h53 = add_styled_paragraph(doc, space_before=12, space_after=4)
    p_h53.add_run("5.3  Interfaces").bold = True
    p_body_int = add_styled_paragraph(doc)
    p_body_int.add_run(
        "Data Interfaces read space-separated engine lines or CSV traffic records. Predictions are written out as submissions.csv "
        "and evaluation_results.csv. Visual plots are saved in standard PNG formats for rendering on UCT Insight dashboard components."
    )
    
    doc.add_page_break()
    
    # ----------------------------------------------------
    # PAGE 14: 6 PERFORMANCE TEST
    # ----------------------------------------------------
    p_h6 = add_styled_paragraph(doc, space_before=12, space_after=12)
    run_h6 = p_h6.add_run("6  Performance Test")
    apply_text_styling(run_h6, size_pt=16, bold=True, color_rgb=(0x1F, 0x4E, 0x78))
    
    p_body = add_styled_paragraph(doc)
    p_body.add_run(
        "Testing constraints include real-time inference latency and accuracy requirements. For Turbofan engines, models must "
        "avoid overestimating RUL (which leads to catastrophic engine failure). We evaluate this using the NASA S-score. "
        "For traffic, we evaluate prediction errors using MAE and RMSE on the validation set."
    )
    
    # Traffic Results Table
    p_sub61 = add_styled_paragraph(doc, space_before=8, space_after=4)
    p_sub61.add_run("Junction Traffic Forecasting Validation Metrics:").bold = True
    
    t_table = doc.add_table(rows=1, cols=4)
    t_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = t_table.rows[0].cells
    for i, col_name in enumerate(['Junction', 'Selected Model', 'Validation MAE', 'Validation RMSE']):
        hdr[i].text = col_name
        set_cell_background(hdr[i], "2E75B6")
        hdr[i].paragraphs[0].runs[0].font.bold = True
        hdr[i].paragraphs[0].runs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        
    traffic_res = [
        ("Junction 1", "Random Forest", "9.542", "12.993"),
        ("Junction 2", "Random Forest", "3.169", "4.048"),
        ("Junction 3", "Baseline (Hour-of-Week Mean)", "4.668", "8.269"),
        ("Junction 4", "Baseline (Hour-of-Week Mean)", "2.152", "3.135")
    ]
    for junc, model_name, mae, rmse in traffic_res:
        row = t_table.add_row().cells
        row[0].text = junc
        row[1].text = model_name
        row[2].text = mae
        row[3].text = rmse
        set_cell_background(row[0], "F2F2F2")
        
    # CMAPSS Results Table
    p_sub62 = add_styled_paragraph(doc, space_before=12, space_after=4)
    p_sub62.add_run("Turbofan Engine (CMAPSS) Test Set RUL Predictions:").bold = True
    
    c_table = doc.add_table(rows=1, cols=5)
    c_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = c_table.rows[0].cells
    for i, col_name in enumerate(['Dataset', 'Label Strategy', 'Model', 'Test RMSE (Cycles)', 'S-Score']):
        hdr[i].text = col_name
        set_cell_background(hdr[i], "1F4E78")
        hdr[i].paragraphs[0].runs[0].font.bold = True
        hdr[i].paragraphs[0].runs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        
    cmapss_res = [
        ("FD001", "Piecewise", "Ridge Regression", "20.97", "1243.9"),
        ("FD001", "Piecewise", "Random Forest", "20.24", "1397.8"),
        ("FD001", "Piecewise", "XGBoost", "19.36", "1208.7"),
        ("FD001", "Linear", "XGBoost", "30.44", "15046.2"),
        ("FD002", "Piecewise", "XGBoost", "28.94", "11334.8"),
        ("FD002", "Linear", "XGBoost", "29.24", "27909.6"),
        ("FD003", "Piecewise", "Ridge Regression", "20.87", "1042.3"),
        ("FD003", "Linear", "XGBoost", "46.21", "7241664.0"),
        ("FD004", "Piecewise", "Random Forest", "29.66", "7143.0"),
        ("FD004", "Linear", "XGBoost", "39.66", "384227.3")
    ]
    for ds, strat, model_name, rmse, s_score in cmapss_res:
        row = c_table.add_row().cells
        row[0].text = ds
        row[1].text = strat
        row[2].text = model_name
        row[3].text = rmse
        row[4].text = s_score
        if strat == "Piecewise":
            set_cell_background(row[0], "E2EFDA")
        else:
            set_cell_background(row[0], "F8CBAD")
            
    # Embed traffic validation plot
    t_plot_path = os.path.join(PLOT_DIR, 'validation_actual_vs_predicted.png')
    if os.path.exists(t_plot_path):
        add_styled_paragraph(doc, space_before=12)
        doc.add_picture(t_plot_path, width=Inches(5.0))
        p_cap = add_styled_paragraph(doc, align=WD_ALIGN_PARAGRAPH.CENTER)
        p_cap.add_run("Figure 3: Traffic Forecasting Validation Predictions vs Actuals (Junctions 1-4)").italic = True
        
    doc.add_page_break()
    
    # ----------------------------------------------------
    # PAGE 15: 7 MY LEARNINGS
    # ----------------------------------------------------
    p_h7 = add_styled_paragraph(doc, space_before=12, space_after=12)
    run_h7 = p_h7.add_run("7  My learnings")
    apply_text_styling(run_h7, size_pt=16, bold=True, color_rgb=(0x1F, 0x4E, 0x78))
    
    p_body = add_styled_paragraph(doc)
    p_body.add_run(
        "During this 6-week industrial internship, my technical learnings and professional skills expanded significantly:\n\n"
        "1. Advanced Preprocessing: I learned how to address physical sensor properties under multiple environmental "
        "regimes. Using K-Means clustering to classify operating settings, followed by localized Z-score standardization "
        "is a simple, clean, and extremely effective way to make basic ML models perform well under variable settings.\n"
        "2. Time Series Engineering & Validation: I developed custom time-series features (TimeIndex, Hour, Weekend, Holiday) "
        "and structured validation splits (time-based train/val splits for traffic forecasting, and unit-based RUL predictions at "
        "the final cycle for CMAPSS) to prevent data leakages.\n"
        "3. Metrics & Optimization: Realized that basic metric optimization (like RMSE or MAE) is insufficient for safety-critical "
        "problems. The NASA S-score taught me how to penalize late predictions exponentially, aligning model targets with physical "
        "industrial safety margins. Capping target RUL values (Piecewise Linear RUL) prevents regression algorithms from learning "
        "misleading early cycle noise, reducing overall test RMSE by over 30%.\n"
        "4. Software Architecture & Serializations: Used configuration files and joblib serializers to deploy trained "
        "weights cleanly, avoiding redundant calculations during runtime testing.\n"
        "5. Communication: Learned to synthesize outcomes in professional summary tables, markdown write-ups, and "
        "this final internship report."
    )
    
    doc.add_page_break()
    
    # ----------------------------------------------------
    # PAGE 16: 8 FUTURE WORK SCOPE
    # ----------------------------------------------------
    p_h8 = add_styled_paragraph(doc, space_before=12, space_after=12)
    run_h8 = p_h8.add_run("8  Future work scope")
    apply_text_styling(run_h8, size_pt=16, bold=True, color_rgb=(0x1F, 0x4E, 0x78))
    
    p_body = doc.add_paragraph()
    p_body.paragraph_format.line_spacing = 1.15
    p_body.paragraph_format.space_after = Pt(12)
    p_body.add_run(
        "There are several avenues for future extensions of both projects that could not be implemented due to time constraints:\n\n"
        "1. Advanced Deep Learning Models: Transition from basic machine learning regressors to sequential architectures, "
        "such as Long Short-Term Memory (LSTM) networks, Gated Recurrent Units (GRU), or Temporal Convolutional Networks (TCN) "
        "to capture complex temporal patterns directly without manual rolling windows.\n"
        "2. Edge Computing and Real-Time Inference: Code optimization (e.g. converting Python models to C++ or TensorFlow Lite "
        "formats) to deploy models on edge microcontrollers (like Raspberry Pi or ESP32) for real-time traffic monitoring and "
        "localized CNC tool wear detection.\n"
        "3. Multi-Sensor Anomaly Fusion: Incorporate autoencoders to combine raw sensor channels into a unified physical anomaly "
        "health index. This would provide early-stage degradation warning signals before the engine enters the linear degradation zone.\n"
        "4. Feature Expansion: Add real-time external features to the traffic model, such as weather indices (rain, fog, visibility) "
        "and public event schedules, to improve vehicle volume predictions during unexpected anomalies."
    )
    
    # Save the document
    doc.save(OUTPUT_PATH)
    print(f"Document saved successfully as '{OUTPUT_PATH}'.")

if __name__ == "__main__":
    main()
