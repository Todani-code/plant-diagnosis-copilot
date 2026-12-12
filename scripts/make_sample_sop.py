from reportlab.pdfgen import canvas

PAGES = [
    ["DEMO SOP (fictional)", "High pressure and rising pressure in Reactor B",
     "1. Notify the shift supervisor.", "2. Stop the reactant feed.",
     "3. Increase cooling water flow.", "4. Check the vent line and relief valve."],
    ["DEMO SOP (fictional)", "High temperature in Reactor B",
     "1. Stop the heating supply.", "2. Increase cooling water flow."],
    ["DEMO SOP (fictional)", "Low flow in the feed line",
     "1. Check the pump status.", "2. Inspect the strainer for blockage."],
]

pdf = canvas.Canvas("data/sops/demo_sop.pdf")
for lines in PAGES:
    for n, line in enumerate(lines):
        pdf.drawString(72, 780 - 20 * n, line)
    pdf.showPage()
pdf.save()