from fpdf import FPDF
import time
import os

def generate_incident_report(incident_id, image_path, state_log):
    try:
        # Ensure the directory exists
        if not os.path.exists('reports'):
            os.makedirs('reports')
            
        pdf = FPDF()
        pdf.add_page()
        
        # Header
        pdf.set_font("Arial", 'B', 20)
        pdf.set_text_color(200, 0, 0)
        pdf.cell(190, 15, "MTC SENTINEL: INCIDENT REPORT", ln=True, align='C')
        
        # Data
        pdf.set_font("Arial", size=12)
        pdf.set_text_color(0, 0, 0)
        pdf.ln(10)
        pdf.cell(100, 10, f"Incident ID: {incident_id}", ln=True)
        pdf.cell(100, 10, f"Timestamp: {time.strftime('%Y-%m-%d %H:%M:%S')}", ln=True)
        
        # Image Evidence (The most important part)
        if os.path.exists(image_path):
            # We scale the image to fit the page so it doesn't crash the PDF
            pdf.image(image_path, x=10, y=60, w=180)
        else:
            pdf.cell(100, 10, "IMAGE ERROR: Evidence file missing at time of print.", ln=True)

        # Force save and close
        output_path = f"reports/INCIDENT_{incident_id}.pdf"
        pdf.output(output_path)
        
        return output_path
    except Exception as e:
        print(f"CRITICAL ERROR generating PDF: {e}")
        return None