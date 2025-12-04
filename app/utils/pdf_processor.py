import os
import math
import logging
from datetime import datetime
from pypdf import PdfReader, PdfWriter

logger = logging.getLogger(__name__)

def get_pdf_info(input_path):
    """
    Get information about a PDF file.
    
    Args:
        input_path (str): Path to the input PDF file
        
    Returns:
        dict: Dictionary containing PDF information
        
    Raises:
        IOError: If there are issues reading the PDF file
    """
    try:
        reader = PdfReader(input_path)
        total_pages = len(reader.pages)
        logger.info(f"PDF has {total_pages} pages")
        
        return {
            'total_pages': total_pages,
            'filename': os.path.basename(input_path)
        }

    except Exception as e:
        logger.error(f"Error getting PDF info: {str(e)}")
        raise

def split_pdf_by_count(input_path, count, output_folder):
    """
    Split a PDF into a specified number of smaller PDFs.
    
    Args:
        input_path (str): Path to the input PDF file
        count (int): Number of output PDFs desired
        output_folder (str): Directory to save the output PDFs
        
    Returns:
        list: List of output PDF filenames
        
    Raises:
        ValueError: If count is invalid or if the PDF has fewer pages than requested splits
        IOError: If there are issues reading or writing PDF files
    """
    try:
        reader = PdfReader(input_path)
        total_pages = len(reader.pages)
        logger.info(f"Processing PDF with {total_pages} pages")
        
        if count > total_pages:
            raise ValueError(f"Cannot split into {count} PDFs. Document only has {total_pages} pages.")
        
        # Calculate pages per file
        pages_per_file = math.ceil(total_pages / count)
        output_files = []
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        for i in range(count):
            writer = PdfWriter()
            start_page = i * pages_per_file
            end_page = min((i + 1) * pages_per_file, total_pages)
            
            logger.debug(f"Creating part {i+1}: pages {start_page+1} to {end_page}")
            for page_num in range(start_page, end_page):
                writer.add_page(reader.pages[page_num])
            
            output_filename = f"split_{timestamp}_part{i+1}.pdf"
            output_path = os.path.join(output_folder, output_filename)
            
            with open(output_path, 'wb') as output_file:
                writer.write(output_file)
            
            output_files.append(output_filename)
            logger.debug(f"Created {output_filename}")
        
        logger.info(f"Successfully split PDF into {count} parts")
        return output_files

    except Exception as e:
        logger.error(f"Error splitting PDF by count: {str(e)}")
        raise

def split_pdf_by_range(input_path, start_page, end_page, output_folder):
    """
    Extract pages from a PDF within the specified range.
    
    Args:
        input_path (str): Path to the input PDF file
        start_page (int): Starting page number (1-based)
        end_page (int): Ending page number (1-based)
        output_folder (str): Directory to save the output PDF
        
    Returns:
        list: List containing the output PDF filename
        
    Raises:
        ValueError: If page range is invalid
        IOError: If there are issues reading or writing PDF files
    """
    try:
        reader = PdfReader(input_path)
        total_pages = len(reader.pages)
        logger.info(f"Processing PDF with {total_pages} pages")
        
        # Validate page range
        if start_page < 1 or end_page > total_pages or start_page > end_page:
            raise ValueError(
                f"Invalid page range. Please specify pages between 1 and {total_pages}."
            )
        
        writer = PdfWriter()
        # Convert to 0-based index
        logger.debug(f"Extracting pages {start_page} to {end_page}")
        for page_num in range(start_page - 1, end_page):
            writer.add_page(reader.pages[page_num])
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_filename = f"split_{timestamp}_pages_{start_page}-{end_page}.pdf"
        output_path = os.path.join(output_folder, output_filename)
        
        with open(output_path, 'wb') as output_file:
            writer.write(output_file)
        
        logger.info(f"Successfully extracted pages {start_page} to {end_page}")
        return [output_filename]

    except Exception as e:
        logger.error(f"Error splitting PDF by range: {str(e)}")
        raise

def merge_pdfs(input_paths, output_folder):
    """
    Merge multiple PDFs into a single PDF.
    
    Args:
        input_paths (list): List of paths to input PDF files
        output_folder (str): Directory to save the merged PDF
        
    Returns:
        str: Path to the merged PDF file
        
    Raises:
        ValueError: If no input files are provided
        IOError: If there are issues reading or writing PDF files
    """
    try:
        if not input_paths:
            raise ValueError("No input files provided")
        
        merger = PdfWriter()
        total_pages = 0
        
        logger.info(f"Merging {len(input_paths)} PDF files")
        for path in input_paths:
            reader = PdfReader(path)
            page_count = len(reader.pages)
            logger.debug(f"Adding {path} with {page_count} pages")
            total_pages += page_count
            for page in reader.pages:
                merger.add_page(page)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_filename = f"merged_{timestamp}.pdf"
        output_path = os.path.join(output_folder, output_filename)
        
        with open(output_path, 'wb') as output_file:
            merger.write(output_file)
        
        logger.info(f"Successfully merged {len(input_paths)} PDFs into one file with {total_pages} pages")
        return output_path

    except Exception as e:
        logger.error(f"Error merging PDFs: {str(e)}")
        raise

def translate_pdf(input_path, output_folder, source_lang, target_lang):
    """
    Translate text in a PDF while preserving formatting.
    
    Args:
        input_path (str): Path to the input PDF file
        output_folder (str): Directory to save the translated PDF
        source_lang (str): Source language code (e.g., 'en', 'es')
        target_lang (str): Target language code (e.g., 'en', 'es')
        
    Returns:
        str: Path to the translated PDF file
        
    Raises:
        ValueError: If language codes are invalid
        IOError: If there are issues reading or writing PDF files
    """
    try:
        import openai
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import letter
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont
        import io
        import tempfile

        # Initialize OpenAI client
        client = openai.OpenAI()

        # Read the PDF
        reader = PdfReader(input_path)
        writer = PdfWriter()
        
        logger.info(f"Processing PDF with {len(reader.pages)} pages")
        
        # Process each page
        for page_num, page in enumerate(reader.pages, 1):
            logger.debug(f"Processing page {page_num}")
            
            # Extract text from the page
            text = page.extract_text()
            
            if not text.strip():
                # If no text, just copy the page as is
                writer.add_page(page)
                continue
            
            # Translate the text
            try:
                response = client.chat.completions.create(
                    model="gpt-4",
                    messages=[
                        {"role": "system", "content": f"You are a professional translator. Translate the following text from {source_lang} to {target_lang}. Preserve any special characters, numbers, and formatting."},
                        {"role": "user", "content": text}
                    ],
                    temperature=0.3
                )
                translated_text = response.choices[0].message.content
            except Exception as e:
                logger.error(f"Translation error on page {page_num}: {str(e)}")
                raise
            
            # Create a new PDF with translated text
            packet = io.BytesIO()
            can = canvas.Canvas(packet, pagesize=letter)
            can.drawString(72, 720, translated_text)  # Basic positioning, might need adjustment
            can.save()
            packet.seek(0)
            
            # Create a new PDF with the translated text
            new_pdf = PdfReader(packet)
            
            # Copy the original page's properties
            new_page = new_pdf.pages[0]
            new_page.merge_page(page)
            
            writer.add_page(new_page)
            logger.info(text)
            logger.info(translate_pdf)
            break
        
        # Save the translated PDF
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_filename = f"translated_{timestamp}.pdf"
        output_path = os.path.join(output_folder, output_filename)
        
        with open(output_path, 'wb') as output_file:
            writer.write(output_file)
        
        logger.info(f"Successfully translated PDF from {source_lang} to {target_lang}")
        return output_path

    except Exception as e:
        logger.error(f"Error translating PDF: {str(e)}")
        raise 