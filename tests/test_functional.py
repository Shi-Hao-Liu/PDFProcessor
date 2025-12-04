import os
import unittest
from app import app
from pypdf import PdfReader
from tests.test import create_test_pdf

class PDFProcessorTest(unittest.TestCase):
    def setUp(self):
        app.config['TESTING'] = True
        self.client = app.test_client()
        
        # Create test directories
        os.makedirs('tests/files', exist_ok=True)
        os.makedirs('uploads', exist_ok=True)
        os.makedirs('output', exist_ok=True)
        
        # Create test PDFs
        self.test_files = {
            '10pages': 'tests/files/test_10pages.pdf',
            '5pages': 'tests/files/test_5pages.pdf',
            '3pages': 'tests/files/test_3pages.pdf'
        }
        
        for filename, path in self.test_files.items():
            pages = int(filename.replace('pages', ''))
            create_test_pdf(path, pages)
    
    def tearDown(self):
        # Clean up test files
        for path in self.test_files.values():
            if os.path.exists(path):
                os.remove(path)
        
        # Clean up output files
        for folder in ['uploads', 'output']:
            if os.path.exists(folder):
                for file in os.listdir(folder):
                    os.remove(os.path.join(folder, file))
    
    def test_split_by_count(self):
        # Test splitting 10-page PDF into 3 parts
        with open(self.test_files['10pages'], 'rb') as f:
            response = self.client.post('/split', data={
                'file': (f, 'test_10pages.pdf'),
                'split_type': 'count',
                'count': '3'
            }, content_type='multipart/form-data')
        
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertIn('files', data)
        self.assertEqual(len(data['files']), 3)
        
        # Verify output files
        for filename in data['files']:
            path = os.path.join('output', filename)
            self.assertTrue(os.path.exists(path))
            reader = PdfReader(path)
            self.assertGreater(len(reader.pages), 0)
    
    def test_split_by_range(self):
        # Test extracting pages 2-4 from a 5-page PDF
        with open(self.test_files['5pages'], 'rb') as f:
            response = self.client.post('/split', data={
                'file': (f, 'test_5pages.pdf'),
                'split_type': 'range',
                'start': '2',
                'end': '4'
            }, content_type='multipart/form-data')
        
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertIn('files', data)
        self.assertEqual(len(data['files']), 1)
        
        # Verify output file
        filename = data['files'][0]
        path = os.path.join('output', filename)
        self.assertTrue(os.path.exists(path))
        reader = PdfReader(path)
        self.assertEqual(len(reader.pages), 3)  # Pages 2, 3, and 4
    
    def test_merge_pdfs(self):
        # Test merging 3-page and 5-page PDFs
        with open(self.test_files['3pages'], 'rb') as f1, \
             open(self.test_files['5pages'], 'rb') as f2:
            response = self.client.post('/merge', data={
                'files[]': [
                    (f1, 'test_3pages.pdf'),
                    (f2, 'test_5pages.pdf')
                ]
            }, content_type='multipart/form-data')
        
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertIn('file', data)
        
        # Verify output file
        path = os.path.join('output', data['file'])
        self.assertTrue(os.path.exists(path))
        reader = PdfReader(path)
        self.assertEqual(len(reader.pages), 8)  # 3 + 5 pages
    
    def test_invalid_split_count(self):
        # Test invalid split count (more parts than pages)
        with open(self.test_files['5pages'], 'rb') as f:
            response = self.client.post('/split', data={
                'file': (f, 'test_5pages.pdf'),
                'split_type': 'count',
                'count': '10'
            }, content_type='multipart/form-data')
        
        self.assertEqual(response.status_code, 400)
        data = response.get_json()
        self.assertIn('error', data)
    
    def test_invalid_page_range(self):
        # Test invalid page range (end page > total pages)
        with open(self.test_files['3pages'], 'rb') as f:
            response = self.client.post('/split', data={
                'file': (f, 'test_3pages.pdf'),
                'split_type': 'range',
                'start': '2',
                'end': '10'
            }, content_type='multipart/form-data')
        
        self.assertEqual(response.status_code, 400)
        data = response.get_json()
        self.assertIn('error', data)
    
    def test_invalid_file_type(self):
        # Create a text file
        with open('tests/files/test.txt', 'w') as f:
            f.write('This is not a PDF file')
        
        # Try to upload text file
        with open('tests/files/test.txt', 'rb') as f:
            response = self.client.post('/split', data={
                'file': (f, 'test.txt'),
                'split_type': 'count',
                'count': '2'
            }, content_type='multipart/form-data')
        
        self.assertEqual(response.status_code, 400)
        data = response.get_json()
        self.assertIn('error', data)
        self.assertIn('PDF', data['error'])
        
        # Clean up
        os.remove('tests/files/test.txt')

if __name__ == '__main__':
    unittest.main() 