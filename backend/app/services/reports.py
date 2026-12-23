import csv
import io
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle
from xml.sax.saxutils import escape

def csv_report(data):
    out=io.StringIO(newline=""); w=csv.writer(out)
    w.writerow(["GRIDSIGHT AI benchmark report"])
    w.writerow(["Images",data["images"],"Questions",data["questions"],"Runs",data["runs"]])
    w.writerow(["Methodology","Accuracy excludes request errors. Mock results are simulations."])
    for section in ("models","categories","difficulties"):
        w.writerow([]); w.writerow([section,"Attempts","Correct","Errors","Accuracy %","Average ms","Mock"])
        for r in data[section]:
            w.writerow([r["name"],r["total"],r["correct"],r["errors"],r["accuracy"],r["avg_ms"],r.get("is_mock","")])
    w.writerow([]); w.writerow(["Failure category","Count"])
    for r in data["failures"]: w.writerow([r["name"],r["count"]])
    return out.getvalue().encode("utf-8-sig")

def pdf_report(data):
    out=io.BytesIO(); doc=SimpleDocTemplate(out,title="GRIDSIGHT AI Benchmark Report")
    styles=getSampleStyleSheet()
    story=[Paragraph("GRIDSIGHT AI",styles["Title"]),Paragraph("Benchmark report",styles["Heading1"]),
           Paragraph(f'Images: {data["images"]} | Questions: {data["questions"]} | Runs: {data["runs"]}',styles["Normal"]),
           Spacer(1,14),Paragraph("Methodology",styles["Heading2"]),
           Paragraph("Reference answers are derived from the scene graph and geometry. Accuracy excludes request errors. Mock results are simulations.",styles["Normal"])]
    for section in ("models","categories","difficulties"):
        story.append(Paragraph(section.title(),styles["Heading2"]))
        rows=[["Name","Attempts","Accuracy","Errors"]]
        for r in data[section]:
            name=r["name"]+(" (mock)" if r.get("is_mock") else "")
            rows.append([Paragraph(escape(name),styles["Normal"]),str(r["total"]),f'{r["accuracy"]}%',str(r["errors"])])
        table=Table(rows,repeatRows=1,hAlign="LEFT")
        table.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#dbe8f5")),("GRID",(0,0),(-1,-1),0.4,colors.lightgrey),("VALIGN",(0,0),(-1,-1),"TOP")]))
        story.append(table)
    story.append(Paragraph("Failure analysis",styles["Heading2"]))
    for r in data["failures"]: story.append(Paragraph(f'{escape(r["name"])}: {r["count"]}',styles["Normal"]))
    if not data["failures"]: story.append(Paragraph("No failures recorded.",styles["Normal"]))
    doc.build(story); return out.getvalue()

