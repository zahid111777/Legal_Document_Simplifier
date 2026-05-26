# ⚖️ Legal Document Simplifier

A full-stack web application that uses AI to simplify and analyze legal documents. Upload any legal document (PDF, DOCX, TXT, or image), and receive an automated 5-pass analysis including plain-language summaries, risk detection, obligation extraction, key dates, and smart questions to ask before signing.

## 🎯 Features

- **Document Upload**: Support for PDF, DOCX, TXT, and scanned images
- **AI-Powered Analysis**: 5-pass analysis pipeline using OpenRouter API
  - Plain-language summary
  - Risky clause detection with severity ratings
  - Obligation extraction by party
  - Key date and deadline identification
  - Smart pre-signing questions
- **Document Chat**: Ask follow-up questions about your document
- **PDF Reports**: Download professional analysis reports
- **Admin Dashboard**: Platform statistics and user management
- **Authentication**: Secure JWT-based user authentication
- **Role-Based Access**: Admin and regular user roles

## 🏗️ Tech Stack

### Backend
- **Python 3.11+** with **FastAPI** (async REST API)
- **SQLAlchemy** ORM with **SQLite** database
- **JWT** authentication with passlib + bcrypt
- **pdfplumber** for PDF extraction
- **python-docx** for DOCX extraction
- **Pillow** for image processing
- **ReportLab** for PDF report generation
- **OpenRouter API** for AI model access

### Frontend
- **Next.js 14** with App Router
- **React 18** with TypeScript
- **Tailwind CSS** for styling
- **Axios** for HTTP requests
- **lucide-react** for icons
- **react-dropzone** for file uploads

## 📁 Project Structure

```
Legal_Document_Simplifier/
├── backend/
│   ├── main.py                    # FastAPI entry point
│   ├── database.py                # SQLAlchemy configuration
│   ├── requirements.txt           # Python dependencies
│   ├── test_apis.py              # API testing script
│   ├── models/                    # Database models
│   ├── schemas/                   # Request/response schemas
│   ├── routers/                   # API route handlers
│   ├── services/                  # Business logic
│   ├── middleware/                # Custom middleware
│   └── uploads/                   # Uploaded documents (temporary)
│
├── frontend/
│   ├── app/                       # Next.js pages and layouts
│   ├── components/                # Reusable React components
│   ├── hooks/                     # Custom React hooks
│   ├── lib/                       # Utilities and helpers
│   ├── package.json               # Node dependencies
│   ├── tailwind.config.ts         # Tailwind configuration
│   └── tsconfig.json              # TypeScript configuration
│
├── code_explainer.md              # Detailed code documentation
├── Legal_Document_Simplifier_Copilot_Prompt.md
└── README.md                      # This file
```

## 🚀 Quick Start

### Prerequisites
- Python 3.11 or higher
- Node.js 18 or higher
- npm or yarn
- Git

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment:
```bash
python -m venv venv
```

3. Activate the virtual environment:
```bash
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
```

4. Install dependencies:
```bash
pip install -r requirements.txt
```

5. Configure environment variables by creating a `.env` file in the `backend/` directory:
```env
SECRET_KEY=your_super_secret_key
ALGORITHM=HS256
OPENROUTER_API_KEY=your_openrouter_api_key
OPENROUTER_MODEL=meta-llama/llama-3.3-70b-instruct:free
DATABASE_URL=sqlite:///./legal_simplifier.db
```

6. Run the backend server:
```bash
uvicorn main:app --reload --port 8000
```

The API will be available at `http://localhost:8000` with auto-generated docs at `/docs`.

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Create a `.env.local` file in the `frontend/` directory (if needed for API configuration)

4. Run the development server:
```bash
npm run dev
```

The frontend will be available at `http://localhost:3000`.

## 🔑 API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user
- `POST /api/auth/refresh` - Refresh JWT token

### Documents
- `POST /api/documents/upload` - Upload and analyze document
- `GET /api/documents` - List user's documents
- `GET /api/documents/{id}` - Get document analysis details
- `GET /api/documents/{id}/report` - Download PDF report
- `DELETE /api/documents/{id}` - Delete document

### Chat
- `POST /api/documents/{id}/chat` - Ask questions about a document

### Admin
- `GET /api/admin/stats` - Platform statistics
- `GET /api/admin/users` - List all users
- `PUT /api/admin/users/{id}/role` - Update user role

## 🧪 Testing

Run the test script to validate API endpoints:
```bash
cd backend
python test_apis.py
```

## 🔐 Security

- Passwords are hashed using bcrypt
- JWT tokens provide stateless authentication
- Role-based access control for admin endpoints
- CORS configured for frontend origin
- Environment variables protect sensitive credentials

## 📝 Environment Variables

### Backend (.env)
- `SECRET_KEY` - JWT signing key
- `ALGORITHM` - JWT algorithm (HS256)
- `OPENROUTER_API_KEY` - API key for OpenRouter
- `OPENROUTER_MODEL` - Selected AI model
- `DATABASE_URL` - SQLite database URL

### Frontend (.env.local)
- Configure API base URL if needed (defaults to localhost:8000)

## 🛠️ Development

### Adding New Features
1. Create database models in `backend/models/`
2. Define schemas in `backend/schemas/`
3. Implement services in `backend/services/`
4. Create API routes in `backend/routers/`
5. Build frontend components in `frontend/components/`

### Database Migrations
SQLAlchemy models are automatically created on first run. For manual database operations:
```bash
cd backend
python database.py
```

## 📚 Documentation

- [Code Explainer](code_explainer.md) - Detailed explanation of each module
- [Copilot Prompt](Legal_Document_Simplifier_Copilot_Prompt.md) - Project building guide

## 🐛 Troubleshooting

### Backend won't start
- Ensure Python version is 3.11+
- Check that all requirements are installed: `pip install -r requirements.txt`
- Verify `.env` file is in the `backend/` directory
- Check port 8000 is not in use

### Frontend build issues
- Clear cache: `rm -rf .next node_modules && npm install`
- Ensure Node.js version is 18+

### Document analysis failing
- Verify OpenRouter API key is valid
- Check API usage limits
- Ensure document is readable (PDFs not corrupted)

## 📄 License

This project is provided as-is for educational and commercial use.

## 👤 Author

Legal Document Simplifier Development Team

---

**Last Updated**: May 2026
