import os
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

def create_test_pdf(output_path, num_pages=10):
    """
    Create a test PDF file with the specified number of pages.
    Each page will contain its page number and some test text.
    """
    c = canvas.Canvas(output_path, pagesize=letter)
    
    for i in range(1, num_pages + 1):
        c.drawString(100, 700, f"Page {i}")
        c.drawString(100, 650, "This is a test PDF file.")
        c.drawString(100, 600, "Created for testing PDF Processor functionality.")
        c.showPage()
    
    c.save()

if __name__ == "__main__":
    # Create test directory if it doesn't exist
    os.makedirs("tests/files", exist_ok=True)
    
    # Create test PDFs
    create_test_pdf("tests/files/test_10pages.pdf", 10)
    create_test_pdf("tests/files/test_5pages.pdf", 5)
    create_test_pdf("tests/files/test_3pages.pdf", 3) 