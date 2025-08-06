# Quick Setup Guide

## 🚀 Get Started in 3 Steps

### Step 1: Start the Services
```bash
# Make sure you're in the project directory
cd metaextract

# Start all services with Docker
./start.sh
```

### Step 2: Access the Application
- **Frontend**: http://localhost
- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

### Step 3: Test the System
1. Open http://localhost in your browser
2. Upload a PDF insurance policy document
3. View the extracted metadata

## 📁 Project Structure
```
metaextract/
├── app.py                 # Main FastAPI application
├── requirements.txt       # Python dependencies
├── Dockerfile            # Docker configuration
├── docker-compose.yml    # Multi-service deployment
├── nginx.conf           # Nginx configuration
├── start.sh             # Quick startup script
├── README.md            # Full documentation
├── PROJECT_SUMMARY.md   # Project overview
├── SETUP.md             # This setup guide
├── frontend/
│   └── index.html       # Web interface
└── temp/                # Temporary file storage
```

## 🔧 Key Features

### API Endpoint
- **POST** `/extract-policy-metadata`
- **Input**: PDF file upload
- **Output**: Structured JSON metadata

### Extracted Metadata
- Document title and type
- Insurance company and type
- Policy identifier
- Coverage details (start date, key benefits)
- Document metadata (page count, creation date, author)

### Supported Insurance Types
- Health, Life, Auto, Home, Travel, Business, Disability, and more

## 🧪 Testing

### Web Interface (Recommended)
1. Open http://localhost
2. Drag and drop a PDF file
3. View extracted metadata in real-time

### API Testing
```bash
# Test health endpoint
curl http://localhost:8000/

# Test PDF upload with curl
curl -X POST "http://localhost:8000/extract-policy-metadata" \
     -H "accept: application/json" \
     -H "Content-Type: multipart/form-data" \
     -F "file=@your_policy.pdf"

# Test with Postman or similar API client
# Use the interactive docs at http://localhost:8000/docs
```

### Interactive API Documentation
- Visit http://localhost:8000/docs
- Try out the API endpoints directly
- View request/response schemas

## 🛠️ Troubleshooting

### Common Issues
1. **Port already in use**: Change ports in `docker-compose.yml`
2. **Docker not running**: Start Docker service
3. **Permission denied**: Run `chmod +x start.sh`

### View Logs
```bash
# View all logs
docker compose logs -f

# View specific service logs
docker compose logs api
docker compose logs frontend
```

### Restart Services
```bash
# Stop services
docker compose down

# Start services
docker compose up --build
```

## 📚 Next Steps

1. **Customize**: Modify extraction logic in `app.py`
2. **Extend**: Add support for more insurance types
3. **Deploy**: Use in production with proper security
4. **Scale**: Add database storage and user management

## 🆘 Support

- Check the full [README.md](README.md) for detailed documentation
- Review [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) for project overview
- Use interactive API documentation at http://localhost:8000/docs
- Check logs for error details 