from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import fitz  # PyMuPDF
import pdfplumber
import re
from datetime import datetime
import spacy
from transformers import pipeline
import os
from dotenv import load_dotenv
import logging

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load spaCy model for NLP
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    logger.warning("spaCy model not found. Installing...")
    os.system("python -m spacy download en_core_web_sm")
    nlp = spacy.load("en_core_web_sm")

app = FastAPI(
    title="Insurance Policy Metadata Extractor",
    description="API service to extract metadata from insurance policy documents",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models based on the schema
class CoverageDetails(BaseModel):
    start_date: str
    key_benefits: List[str]

class DocumentMetadata(BaseModel):
    page_count: int
    creation_date: str
    author: str

class PolicyMetadata(BaseModel):
    document_title: str
    doctype: str
    insurance_company: str
    insurance_type: str
    policy_identifier: str
    coverage_details: CoverageDetails
    document_metadata: DocumentMetadata

class ExtractionResponse(BaseModel):
    success: bool
    metadata: Optional[PolicyMetadata] = None
    error: Optional[str] = None

class PDFExtractor:
    def __init__(self):
        self.insurance_companies = [
            "Allianz", "AIG", "AXA", "Zurich", "Travelers", "Liberty Mutual",
            "State Farm", "Progressive", "Geico", "Nationwide", "Farmers",
            "American Family", "USAA", "Erie", "Auto-Owners", "The Hartford",
            "Chubb", "MetLife", "Prudential", "New York Life", "Northwestern Mutual"
        ]
        
        self.insurance_types = [
            "health", "life", "auto", "home", "travel", "business", "disability",
            "liability", "property", "casualty", "marine", "aviation"
        ]
        
        self.document_types = [
            "policy", "policy wording", "quote", "product guide", "certificate",
            "schedule", "statement of fact", "endorsement", "rider", "amendment"
        ]

    def extract_text_from_pdf(self, pdf_path: str) -> tuple[str, dict]:
        """Extract text and metadata from PDF using both PyMuPDF and pdfplumber"""
        text_content = ""
        metadata = {}
        
        try:
            # Use PyMuPDF for basic text extraction and metadata
            doc = fitz.open(pdf_path)
            metadata["page_count"] = len(doc)
            
            # Extract document metadata
            if doc.metadata:
                metadata["creation_date"] = doc.metadata.get("creationDate", "")
                metadata["author"] = doc.metadata.get("author", "")
            
            # Extract text from all pages
            for page_num in range(len(doc)):
                page = doc.load_page(page_num)
                text_content += page.get_text()
            
            doc.close()
            
            # Use pdfplumber for better text extraction
            with pdfplumber.open(pdf_path) as pdf:
                plumber_text = ""
                for page in pdf.pages:
                    if page.extract_text():
                        plumber_text += page.extract_text() + "\n"
                
                # Use pdfplumber text if it's more comprehensive
                if len(plumber_text) > len(text_content):
                    text_content = plumber_text
            
        except Exception as e:
            logger.error(f"Error extracting text from PDF: {e}")
            raise HTTPException(status_code=400, detail=f"Error reading PDF: {str(e)}")
        
        return text_content, metadata

    def extract_document_title(self, text: str) -> str:
        """Extract document title from the first few lines"""
        lines = text.split('\n')[:10]  # Check first 10 lines
        
        for line in lines:
            line = line.strip()
            if line and len(line) > 5 and len(line) < 200:
                # Look for common title patterns
                if any(keyword in line.lower() for keyword in ['policy', 'insurance', 'coverage', 'certificate']):
                    return line
        
        # Fallback: return first non-empty line
        for line in lines:
            if line.strip():
                return line.strip()
        
        return "Insurance Policy Document"

    def extract_insurance_company(self, text: str) -> str:
        """Extract insurance company name"""
        text_lower = text.lower()
        
        for company in self.insurance_companies:
            if company.lower() in text_lower:
                return company
        
        # Try to find company patterns
        patterns = [
            r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+(?:Insurance|Assurance|Group|Company|Corp|Inc|LLC)',
            r'(?:by|from|issued by)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)',
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                return matches[0].strip()
        
        return "Unknown Insurance Company"

    def extract_insurance_type(self, text: str) -> str:
        """Extract insurance type"""
        text_lower = text.lower()
        
        # Check for specific insurance types
        for ins_type in self.insurance_types:
            if ins_type in text_lower:
                return ins_type
        
        # Use NLP to determine type based on keywords
        keywords = {
            'health': ['medical', 'healthcare', 'hospital', 'doctor', 'treatment'],
            'life': ['life', 'death', 'beneficiary', 'estate'],
            'auto': ['vehicle', 'car', 'automobile', 'driver', 'accident'],
            'home': ['home', 'house', 'property', 'residence', 'dwelling'],
            'travel': ['travel', 'trip', 'vacation', 'abroad', 'international'],
            'business': ['business', 'commercial', 'enterprise', 'corporate']
        }
        
        for ins_type, kw_list in keywords.items():
            if any(keyword in text_lower for keyword in kw_list):
                return ins_type
        
        return "general"

    def extract_policy_identifier(self, text: str) -> str:
        """Extract policy number or identifier"""
        patterns = [
            r'policy\s*(?:number|no|#)?\s*:?\s*([A-Z0-9\-_]+)',
            r'policy\s*id\s*:?\s*([A-Z0-9\-_]+)',
            r'policy\s*reference\s*:?\s*([A-Z0-9\-_]+)',
            r'([A-Z]{2,4}\d{6,10})',  # Common policy number format
            r'(\d{3,4}-\d{3,4}-\d{3,4})',  # XXX-XXX-XXX format
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                return matches[0].strip()
        
        return "Not specified"

    def extract_start_date(self, text: str) -> str:
        """Extract policy start date"""
        patterns = [
            r'start\s*date\s*:?\s*(\d{1,2}[/\-]\d{1,2}[/\-]\d{2,4})',
            r'effective\s*date\s*:?\s*(\d{1,2}[/\-]\d{1,2}[/\-]\d{2,4})',
            r'coverage\s*begins\s*:?\s*(\d{1,2}[/\-]\d{1,2}[/\-]\d{2,4})',
            r'(\d{1,2}[/\-]\d{1,2}[/\-]\d{2,4})',  # Any date format
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                return matches[0].strip()
        
        return "Not specified"

    def extract_key_benefits(self, text: str) -> List[str]:
        """Extract key benefits using NLP and pattern matching"""
        benefits = []
        
        # Common benefit keywords
        benefit_keywords = [
            'coverage', 'benefit', 'protection', 'compensation', 'reimbursement',
            'payment', 'settlement', 'indemnity', 'damages', 'medical',
            'hospitalization', 'surgery', 'prescription', 'dental', 'vision',
            'disability', 'accident', 'illness', 'death', 'burial'
        ]
        
        # Split text into sentences
        doc = nlp(text)
        sentences = [sent.text.strip() for sent in doc.sents]
        
        for sentence in sentences:
            sentence_lower = sentence.lower()
            
            # Check if sentence contains benefit-related keywords
            if any(keyword in sentence_lower for keyword in benefit_keywords):
                # Clean and format the benefit
                benefit = sentence.strip()
                if len(benefit) > 10 and len(benefit) < 200:
                    benefits.append(benefit)
        
        # If no benefits found, try pattern matching
        if not benefits:
            patterns = [
                r'coverage\s+for\s+([^.]*)',
                r'benefits\s+include\s+([^.]*)',
                r'provides\s+([^.]*)',
                r'covers\s+([^.]*)',
            ]
            
            for pattern in patterns:
                matches = re.findall(pattern, text, re.IGNORECASE)
                for match in matches:
                    if len(match.strip()) > 10:
                        benefits.append(match.strip())
        
        # Limit to top 10 benefits
        return benefits[:10] if benefits else ["Standard coverage as per policy terms"]

    def extract_doctype(self, text: str) -> str:
        """Extract document type"""
        text_lower = text.lower()
        
        for doc_type in self.document_types:
            if doc_type in text_lower:
                return doc_type
        
        # Try to infer from content
        if 'policy' in text_lower and 'wording' in text_lower:
            return "policy wording"
        elif 'quote' in text_lower:
            return "quote"
        elif 'certificate' in text_lower:
            return "certificate"
        elif 'schedule' in text_lower:
            return "schedule"
        
        return "policy"

    def extract_metadata(self, pdf_path: str) -> PolicyMetadata:
        """Main extraction method"""
        # Extract text and basic metadata
        text_content, pdf_metadata = self.extract_text_from_pdf(pdf_path)
        
        # Extract all required fields
        document_title = self.extract_document_title(text_content)
        doctype = self.extract_doctype(text_content)
        insurance_company = self.extract_insurance_company(text_content)
        insurance_type = self.extract_insurance_type(text_content)
        policy_identifier = self.extract_policy_identifier(text_content)
        start_date = self.extract_start_date(text_content)
        key_benefits = self.extract_key_benefits(text_content)
        
        # Create coverage details
        coverage_details = CoverageDetails(
            start_date=start_date,
            key_benefits=key_benefits
        )
        
        # Create document metadata
        document_metadata = DocumentMetadata(
            page_count=pdf_metadata.get("page_count", 0),
            creation_date=pdf_metadata.get("creation_date", "Not available"),
            author=pdf_metadata.get("author", "Not available")
        )
        
        # Create and return the complete metadata
        return PolicyMetadata(
            document_title=document_title,
            doctype=doctype,
            insurance_company=insurance_company,
            insurance_type=insurance_type,
            policy_identifier=policy_identifier,
            coverage_details=coverage_details,
            document_metadata=document_metadata
        )

# Initialize the extractor
extractor = PDFExtractor()

@app.post("/extract-policy-metadata", response_model=ExtractionResponse)
async def extract_policy_metadata(file: UploadFile = File(...)):
    """
    Extract metadata from an insurance policy PDF document.
    
    Upload a PDF file and receive structured metadata including:
    - Document title and type
    - Insurance company and type
    - Policy identifier
    - Coverage details (start date, key benefits)
    - Document metadata (page count, creation date, author)
    """
    try:
        # Validate file type
        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(status_code=400, detail="File must be a PDF")
        
        # Save uploaded file temporarily
        temp_path = f"temp_{file.filename}"
        with open(temp_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        try:
            # Extract metadata
            metadata = extractor.extract_metadata(temp_path)
            
            return ExtractionResponse(
                success=True,
                metadata=metadata
            )
        
        finally:
            # Clean up temporary file
            if os.path.exists(temp_path):
                os.remove(temp_path)
    
    except Exception as e:
        logger.error(f"Error processing PDF: {e}")
        return ExtractionResponse(
            success=False,
            error=str(e)
        )

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "message": "Insurance Policy Metadata Extractor API",
        "version": "1.0.0",
        "endpoints": {
            "extract_metadata": "POST /extract-policy-metadata"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000) 