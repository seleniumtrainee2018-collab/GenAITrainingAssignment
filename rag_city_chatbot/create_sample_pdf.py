"""
Script to create a sample PDF from the text file for testing purposes.
"""

from reportlab.lib.pagesizes import letter
from reportlab.plib import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
import os

def create_sample_pdf():
    """Create a sample PDF from the Paris travel guide text."""
    
    # Read the text file
    text_file = "data/paris_travel_guide.txt"
    pdf_file = "data/paris_travel_guide.pdf"
    
    if not os.path.exists(text_file):
        print(f"Text file {text_file} not found!")
        return False
    
    try:
        with open(text_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Create PDF document
        doc = SimpleDocTemplate(pdf_file, pagesize=letter)
        styles = getSampleStyleSheet()
        
        # Create custom styles
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            spaceAfter=30,
            alignment=1  # Center alignment
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=14,
            spaceAfter=12,
            spaceBefore=12
        )
        
        # Split content into paragraphs
        paragraphs = content.split('\n\n')
        
        # Build PDF content
        story = []
        
        for para in paragraphs:
            para = para.strip()
            if not para:
                continue
            
            if para.startswith('# '):
                # Main title
                text = para[2:].strip()
                story.append(Paragraph(text, title_style))
                story.append(Spacer(1, 12))
            
            elif para.startswith('## '):
                # Section heading
                text = para[3:].strip()
                story.append(Paragraph(text, heading_style))
                story.append(Spacer(1, 6))
            
            elif para.startswith('### '):
                # Subsection heading
                text = para[4:].strip()
                story.append(Paragraph(f"<b>{text}</b>", styles['Normal']))
                story.append(Spacer(1, 6))
            
            elif para.startswith('**') and para.endswith('**'):
                # Bold text
                text = para[2:-2].strip()
                story.append(Paragraph(f"<b>{text}</b>", styles['Normal']))
                story.append(Spacer(1, 6))
            
            else:
                # Regular paragraph
                story.append(Paragraph(para, styles['Normal']))
                story.append(Spacer(1, 6))
        
        # Build PDF
        doc.build(story)
        
        print(f"✅ Successfully created PDF: {pdf_file}")
        return True
        
    except Exception as e:
        print(f"❌ Error creating PDF: {str(e)}")
        return False

if __name__ == "__main__":
    create_sample_pdf()

