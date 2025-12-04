# PDF Processor

A local web application for processing PDF files. This tool provides two main functionalities:
1. PDF Clipper - Split large PDFs into smaller ones
2. PDF Merger - Combine multiple PDFs into one

## Features

### PDF Clipper
- Split PDFs by specifying the number of output files
- Split PDFs by page range
- Preview and download split PDFs

### PDF Merger
- Upload multiple PDF files
- Reorder files before merging
- Download the merged PDF

## Setup

1. Create a Python virtual environment:
```bash
python -m venv venv
```

2. Activate the virtual environment:
- On macOS/Linux:
```bash
source venv/bin/activate
```
- On Windows:
```bash
venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Run the application:
```bash
python app.py
```

5. Open your web browser and navigate to:
```
http://localhost:5000
```

## Requirements
- Python 3.8 or higher
- Modern web browser (Chrome, Firefox, Safari, Edge)

## Usage
1. Access the web interface through your browser
2. Choose either PDF Clipper or PDF Merger
3. Follow the on-screen instructions to process your PDFs
4. Download the resulting files

## Security Note
This application runs entirely offline and processes files locally on your machine. No files are uploaded to any external servers. 