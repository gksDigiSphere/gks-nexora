from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

BG_DARK = RGBColor(10, 15, 30)
ACCENT_CYAN = RGBColor(56, 189, 248)
TEXT_WHITE = RGBColor(248, 250, 252)
TEXT_MUTED = RGBColor(148, 163, 184)

slides_data = [
    ("GANGULI NEXORA v3.0", "Autonomous AI Marketplace & 12-Stage Software Factory\nA Flagship Digital Enterprise by GKS Industries"),
    ("1. The Problem & Market Gap", "• Traditional marketplaces only sell static files or physical goods.\n• Custom software & AI tools take weeks of manual coding and high agency fees.\n• Creators lack automated royalty splits and anti-piracy license protection."),
    ("2. The Solution: Ganguli Nexora v3.0", "• Zero-Human-Intervention Digital Marketplace + Autonomous AI Factory.\n• Instant 0-second delivery for eBooks, PDFs, and Exam/Digital Seva forms.\n• Custom AI Apps built and tested automatically in 12 stages."),
    ("3. 7 Enterprise Pro Modules", "• Smart AI Pricing & ETA Estimator (2-second INR/USD quote)\n• Auto-Payment & SHA-256 License Vault (NXA-XXXX-XXXX)\n• Live Isolated Sandbox Preview before final .ZIP download\n• Multi-Vendor AI Creator Hub (Automatic 80/20 Revenue Split)\n• Real-Time WebSocket Tracker, Auto-Notifier Bot & Credit Wallet"),
    ("4. 8-Stage End-to-End Automation Flow", "1. Discovery (0-sec AI Search)  ->  2. Smart Split & Quote\n3. Auto-Pay & Escrow Lock      ->  4. Auto-Queue Ticket\n5. 12-Stage AI Factory Build   ->  6. Live Sandbox Testing\n7. My Library & WhatsApp Alert ->  8. Auto KPI & Doc Sync"),
    ("5. 12-Stage Autonomous AI Factory", "• Stage 1–3: Requirement Parsing, DB Schema & API Architecture\n• Stage 4–6: Core Backend, 3D UI Generation & Auth/Security Layer\n• Stage 7–9: Automated Unit Testing, Vulnerability Scan & Sandbox\n• Stage 10–12: Documentation, ZIP Packaging & CEO Quality Gate"),
    ("6. Business Model & Revenue Streams", "• Direct Digital Sales: 100% margin on GKS Official eBooks, SaaS & Forms.\n• Multi-Vendor Marketplace: 20% platform commission on creator sales.\n• Custom AI Builds: High-ticket automated software & ERP generation.\n• Nexora Credit Wallet: 5% loyalty cashback driving repeat orders."),
    ("7. Next Milestones & Live Launch", "• Phase 1: Local v3.0 Engine & Storefront Live (Completed)\n• Phase 2: Razorpay Live Payment & WhatsApp Cloud API Integration\n• Phase 3: Ubuntu VPS Cloud Deployment & Custom Domain Launch\n• Contact: GKS Industries | Ganguli Studio & AI Labs")
]

for title_text, body_text in slides_data:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = BG_DARK

    # Title Box
    t_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.7), Inches(11.7), Inches(1.2))
    tf = t_box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title_text
    p.font.size = Pt(36)
    p.font.bold = True
    p.font.color.rgb = ACCENT_CYAN

    # Body Box
    b_box = slide.shapes.add_textbox(Inches(0.8), Inches(2.1), Inches(11.7), Inches(4.5))
    bf = b_box.text_frame
    bf.word_wrap = True
    for idx, line in enumerate(body_text.split("\n")):
        bp = bf.paragraphs[0] if idx == 0 else bf.add_paragraph()
        bp.text = line
        bp.font.size = Pt(22)
        bp.space_after = Pt(14)
        bp.font.color.rgb = TEXT_WHITE if idx > 0 or len(body_text.split("\n")) > 2 else TEXT_MUTED

prs.save("Ganguli_Nexora_v3_Pitch_Deck.pptx")
print("✅ PPT Ready: Ganguli_Nexora_v3_Pitch_Deck.pptx")
