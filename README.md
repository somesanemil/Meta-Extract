# Insurance Policy Metadata Extractor

A comprehensive API service that extracts structured metadata from insurance policy documents (PDFs) using advanced NLP and pattern matching techniques.

## 🎯 Features

- **PDF Text Extraction**: Uses PyMuPDF and pdfplumber for robust text extraction
- **NLP-Powered Analysis**: Leverages spaCy for natural language processing
- **Structured Output**: Returns metadata in a standardized JSON schema
- **Multiple Insurance Types**: Supports health, life, auto, home, travel, and business insurance
- **Company Recognition**: Recognizes major insurance companies
- **Benefit Extraction**: Identifies key benefits and coverage details
- **Document Metadata**: Extracts page count, creation date, and author information
- **Modern Web Interface**: Beautiful React-like frontend for easy testing
- **Docker Support**: Fully containerized for easy deployment

## 📋 Extracted Metadata Schema

The API extracts the following structured metadata:

```json
{
  "document_title": "string",
  "doctype": "string",
  "insurance_company": "string", 
  "insurance_type": "string",
  "policy_identifier": "string",
  "coverage_details": {
    "start_date": "string",
    "key_benefits": ["string"]
  },
  "document_metadata": {
    "page_count": "number",
    "creation_date": "string",
    "author": "string"
  }
}
```

## 🚀 Quick Start

### Option 1: Using Docker (Recommended)

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd metaextract
   ```

2. **Start the services**
   ```bash
   docker compose up --build
   ```

3. **Access the application**
   - Frontend: http://localhost
   - API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

### Option 2: Local Development

1. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   python -m spacy download en_core_web_sm
   ```

2. **Run the API server**
   ```bash
   python app.py
   ```

3. **Open the frontend**
   - Open `frontend/index.html` in your browser
   - Or serve it with a local server:
     ```bash
     cd frontend
     python -m http.server 8080
     ```

## 📖 API Usage

### Endpoint: `POST /extract-policy-metadata`

**Request:**
- Method: `POST`
- Content-Type: `multipart/form-data`
- Body: PDF file upload

**Response:**
```json
{
  "success": true,
  "metadata": {
    "document_title": "Health Insurance Policy",
    "doctype": "policy",
    "insurance_company": "Blue Cross Blue Shield",
    "insurance_type": "health",
    "policy_identifier": "POL123456789",
    "coverage_details": {
      "start_date": "01/01/2024",
      "key_benefits": [
        "Comprehensive medical coverage",
        "Prescription drug benefits",
        "Mental health services"
      ]
    },
    "document_metadata": {
      "page_count": 15,
      "creation_date": "2024-01-15",
      "author": "Insurance Company"
    }
  }
}
```

### Example with cURL

```bash
curl -X POST "http://localhost:8000/extract-policy-metadata" \
     -H "accept: application/json" \
     -H "Content-Type: multipart/form-data" \
     -F "file=@your_policy.pdf"
```

### Example with Python

```python
import requests

url = "http://localhost:8000/extract-policy-metadata"
files = {"file": open("policy.pdf", "rb")}

response = requests.post(url, files=files)
data = response.json()

if data["success"]:
    metadata = data["metadata"]
    print(f"Document Title: {metadata['document_title']}")
    print(f"Insurance Company: {metadata['insurance_company']}")
    print(f"Policy Number: {metadata['policy_identifier']}")
else:
    print(f"Error: {data['error']}")
```

## 🏗️ Architecture

### Core Components

1. **PDFExtractor Class**: Main extraction logic
   - Text extraction using PyMuPDF and pdfplumber
   - Pattern matching for structured data
   - NLP analysis for semantic understanding

2. **FastAPI Application**: RESTful API service
   - File upload handling
   - JSON response formatting
   - Error handling and validation

3. **Frontend Interface**: Modern web UI
   - Drag-and-drop file upload
   - Real-time metadata display
   - Responsive design

### Extraction Methods

- **Document Title**: Analyzes first 10 lines for title patterns
- **Insurance Company**: Matches against known companies and patterns
- **Insurance Type**: Uses keyword analysis and NLP classification
- **Policy Identifier**: Regex patterns for policy numbers
- **Start Date**: Date pattern matching with multiple formats
- **Key Benefits**: NLP sentence analysis for benefit identification
- **Document Metadata**: Direct PDF metadata extraction

## 🔧 Configuration

### Environment Variables

Create a `.env` file for configuration:

```env
# API Configuration
API_HOST=0.0.0.0
API_PORT=8000

# File Upload Settings
MAX_FILE_SIZE=50MB
ALLOWED_EXTENSIONS=pdf

# Logging
LOG_LEVEL=INFO
```

### Supported Insurance Companies

The system recognizes major insurance companies including:
- Allianz, AIG, AXA, Zurich, Travelers
- State Farm, Progressive, Geico, Nationwide
- Blue Cross Blue Shield, UnitedHealth, Cigna
- And many more...

### Supported Insurance Types

- Health Insurance
- Life Insurance
- Auto Insurance
- Home Insurance
- Travel Insurance
- Business Insurance
- Disability Insurance
- And more...

## 🧪 Testing

### Test with Sample PDFs

1. **Upload a PDF** through the web interface
2. **Check the extracted metadata** for accuracy
3. **Verify all required fields** are present
4. **Test with different insurance types**

### API Testing

```bash
# Test health endpoint
curl http://localhost:8000/

# Test with sample PDF
curl -X POST "http://localhost:8000/extract-policy-metadata" \
     -F "file=@sample_policy.pdf"
```

## 🐳 Docker Commands

```bash
# Build and start services
docker compose up --build

# Run in background
docker compose up -d

# View logs
docker compose logs -f

# Stop services
docker compose down

# Rebuild specific service
docker compose build api
```

## 📁 Project Structure

```
metaextract/
├── app.py                 # Main FastAPI application
├── requirements.txt       # Python dependencies
├── Dockerfile            # Docker configuration
├── docker-compose.yml    # Multi-service deployment
├── nginx.conf           # Nginx configuration
├── README.md            # Project documentation
├── frontend/
│   └── index.html       # Web interface
└── temp/                # Temporary file storage
```

## 🔍 Troubleshooting

### Common Issues

1. **spaCy model not found**
   ```bash
   python -m spacy download en_core_web_sm
   ```

2. **Port already in use**
   ```bash
   # Change port in docker-compose.yml or app.py
   ```

3. **File upload errors**
   - Check file size limits
   - Ensure PDF format is valid
   - Verify file permissions

4. **Memory issues with large PDFs**
   - Increase Docker memory limits
   - Process files in chunks

### Logs and Debugging

```bash
# View API logs
docker compose logs api

# View frontend logs
docker compose logs frontend

# Debug mode
docker compose up --build --force-recreate
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Create an issue in the repository
- Check the troubleshooting section
- Review the API documentation at `/docs`

---

**Note**: This service is designed for educational and development purposes. For production use, consider additional security measures, rate limiting, and comprehensive error handling. 