from flask import render_template, request, jsonify, send_file
from werkzeug.utils import secure_filename
import os
import json
from app import app, logger
from app.utils.pdf_processor import split_pdf_by_count, split_pdf_by_range, merge_pdfs, get_pdf_info, translate_pdf

ALLOWED_EXTENSIONS = {'pdf'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/split', methods=['POST'])
def split_pdf():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type. Only PDF files are allowed.'}), 400

        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        try:
            split_type = request.form.get('split_type')
            output_files = []

            if split_type == 'count':
                count = int(request.form.get('count', 2))
                if count < 2:
                    raise ValueError('Count must be at least 2')
                output_files = split_pdf_by_count(filepath, count, app.config['OUTPUT_FOLDER'])
            elif split_type == 'range':
                ranges = json.loads(request.form.get('ranges', '[]'))
                if not ranges:
                    raise ValueError('No page ranges provided')
                
                # Process each range and collect all output files
                for page_range in ranges:
                    start = int(page_range['start'])
                    end = int(page_range['end'])
                    if start < 1 or start > end:
                        raise ValueError('Invalid page range')
                    range_files = split_pdf_by_range(filepath, start, end, app.config['OUTPUT_FOLDER'])
                    output_files.extend(range_files)
            else:
                raise ValueError('Invalid split type')

            # Clean up the uploaded file
            os.remove(filepath)
            
            return jsonify({
                'message': 'PDF split successfully',
                'files': output_files
            })

        except ValueError as e:
            logger.error(f"Value error in split_pdf: {str(e)}")
            return jsonify({'error': str(e)}), 400
        except Exception as e:
            logger.error(f"Error in split_pdf: {str(e)}")
            return jsonify({'error': 'An error occurred while processing the PDF'}), 500
        finally:
            # Clean up the uploaded file if it exists
            if os.path.exists(filepath):
                os.remove(filepath)

    except Exception as e:
        logger.error(f"Unexpected error in split_pdf: {str(e)}")
        return jsonify({'error': 'An unexpected error occurred'}), 500

@app.route('/merge', methods=['POST'])
def merge_pdf():
    try:
        if 'files[]' not in request.files:
            return jsonify({'error': 'No files provided'}), 400

        files = request.files.getlist('files[]')
        if not files:
            return jsonify({'error': 'No files selected'}), 400

        if any(not allowed_file(f.filename) for f in files):
            return jsonify({'error': 'Invalid file type. Only PDF files are allowed.'}), 400

        # Save uploaded files
        filepaths = []
        try:
            for file in files:
                filename = secure_filename(file.filename)
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(filepath)
                filepaths.append(filepath)

            # Merge PDFs
            output_path = merge_pdfs(filepaths, app.config['OUTPUT_FOLDER'])

            return jsonify({
                'message': 'PDFs merged successfully',
                'file': os.path.basename(output_path)
            })

        except Exception as e:
            logger.error(f"Error in merge_pdf: {str(e)}")
            return jsonify({'error': 'An error occurred while merging the PDFs'}), 500
        finally:
            # Clean up uploaded files
            for filepath in filepaths:
                if os.path.exists(filepath):
                    os.remove(filepath)

    except Exception as e:
        logger.error(f"Unexpected error in merge_pdf: {str(e)}")
        return jsonify({'error': 'An unexpected error occurred'}), 500

@app.route('/download/<filename>')
def download_file(filename):
    try:
        return send_file(
            os.path.join(app.config['OUTPUT_FOLDER'], filename),
            as_attachment=True
        )
    except Exception as e:
        logger.error(f"Error in download_file: {str(e)}")
        return jsonify({'error': 'File not found'}), 404

@app.route('/pdf-info', methods=['POST'])
def pdf_info():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type. Only PDF files are allowed.'}), 400

        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        try:
            info = get_pdf_info(filepath)
            return jsonify(info)
        finally:
            if os.path.exists(filepath):
                os.remove(filepath)

    except Exception as e:
        logger.error(f"Error getting PDF info: {str(e)}")
        return jsonify({'error': 'An error occurred while reading the PDF'}), 500

@app.route('/translate', methods=['POST'])
def translate_pdf_route():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type. Only PDF files are allowed.'}), 400

        source_lang = request.form.get('source_lang', 'en')
        target_lang = request.form.get('target_lang', 'es')

        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        try:
            output_path = translate_pdf(filepath, app.config['OUTPUT_FOLDER'], source_lang, target_lang)
            output_filename = os.path.basename(output_path)
            
            return jsonify({
                'message': 'PDF translated successfully',
                'file': output_filename
            })
        finally:
            if os.path.exists(filepath):
                os.remove(filepath)

    except Exception as e:
        logger.error(f"Error in translate_pdf_route: {str(e)}")
        return jsonify({'error': 'An error occurred while translating the PDF'}), 500 