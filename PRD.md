# Ocertly - Product Requirements Document v1.0

## 1. Project Overview

### 1.1 Mission
Transform scanned/screenshot PDFs and DOCX files into editable Markdown text with extracted graphics, preparing documents for Google File Search RAG system.

### 1.2 Core Change from Original Plan
**SIMPLIFIED OUTPUT:** Only Markdown format (no JSON). Google File Search accepts Markdown directly and handles all RAG complexity automatically.

### 1.3 Target Users
- Technical professionals working with norms, manuals, technical documentation
- Users preparing documents for knowledge base systems

### 1.4 Success Criteria
- Accurate OCR with <2% error rate for clean documents
- Processing time <5 seconds per page
- Clean Markdown output ready for Google File Search
- Successful extraction of embedded images

---

## 2. Core Features (Priority Order)

### 2.1 Document Upload ⭐ P0
**User Story:** As a user, I want to upload PDF or DOCX files.

**Acceptance Criteria:**
- [x] Support PDF files (1-100 pages initially)
- [x] Support DOCX files
- [x] Simple file uploader (Streamlit native)
- [x] File validation (format, size <100MB)
- [x] Clear error messages

---

### 2.2 OCR Method Selection ⭐ P0
**User Story:** As a user, I want to choose between two OCR methods.

**Acceptance Criteria:**
- [x] Two buttons:
  - "🎯 Complex Document (LandingAI)" - tables, graphs, forms
  - "💰 Simple Text (Google Vision)" - plain text, cheaper
- [x] Clear explanation of differences
- [x] Cost indication

**Technical:**
- LandingAI: ~$0.003/page
- Google Vision: ~$0.0015/page

---

### 2.3 DOCX Direct Processing ⭐ P0
**User Story:** As a user, DOCX files should be processed instantly without OCR.

**Acceptance Criteria:**
- [x] Automatic detection of DOCX format
- [x] Direct text extraction (no OCR needed)
- [x] Table preservation
- [x] Image extraction

---

### 2.4 OCR Processing ⭐ P0
**User Story:** As a user, I want accurate processing with preserved structure.

**Acceptance Criteria:**
- [x] LandingAI path preserves tables, graphs, forms
- [x] Google Vision extracts clean text
- [x] Progress indicator
- [x] Error handling with retry logic

---

### 2.5 Markdown Output ⭐ P0
**User Story:** As a user, I want clean Markdown output.

**Acceptance Criteria:**
- [x] Preview in app
- [x] Download button
- [x] Proper formatting:
  - Headings hierarchy preserved
  - Tables in markdown format
  - Image references with captions
  - Clean, readable structure

**Example Output:**
```markdown
# Technical Manual ABC-123

## Section 1: Safety Requirements

Safety requirements include...

| Parameter | Min Value | Max Value |
|-----------|-----------|-----------|
| Pressure  | 100 kPa   | 150 kPa   |

![Pressure diagram](images/page2_img1.png)
```

---

### 2.6 Image Extraction ⭐ P1
**User Story:** As a user, I want images extracted separately.

**Acceptance Criteria:**
- [x] All images extracted to `images/` folder
- [x] Named systematically (page1_img1.png)
- [x] Referenced in markdown
- [x] Downloadable as ZIP

---

## 3. MVP Scope (Week 1-2)

**Must Have:**
✅ File upload (PDF, DOCX)
✅ LandingAI integration
✅ Markdown output with preview
✅ Download button

**Should Have:**
⚠️ Google Vision integration
⚠️ DOCX processing
⚠️ Image extraction

**Nice to Have:**
💡 Cost calculator
💡 Batch processing
💡 Progress percentage

---

## 4. Technical Stack
```
Frontend: Streamlit
Backend: Python 3.10+
OCR APIs:
  ├─ LandingAI (agentic_doc)
  └─ Google Cloud Vision (future)
Libraries:
  ├─ python-docx (DOCX handling)
  ├─ PyMuPDF (PDF operations)
  └─ python-dotenv (config)
```

---

## 5. User Flow (Simplified)
```
1. Open app → Streamlit interface
2. Upload file → PDF or DOCX
3. Click method → "Complex" or "Simple" (only if PDF)
4. Processing → See progress
5. Preview → Markdown in app
6. Download → Get MD file + images
```

---

## 6. Out of Scope v1.0

❌ JSON output (not needed with Google File Search)
❌ Web deployment (ETAPA 2)
❌ User authentication
❌ Batch processing
❌ Custom chunking strategies
❌ RAG integration (ETAPA 2)

---

## 7. Development Phases

### Week 1: Core (MVP)
- [ ] Project setup
- [ ] Streamlit UI skeleton
- [ ] File upload
- [ ] LandingAI integration
- [ ] Markdown output

### Week 2: Enhancement
- [ ] Google Vision integration
- [ ] DOCX processing
- [ ] Image extraction
- [ ] Error handling polish

### Week 3: Testing & Documentation
- [ ] Real document testing
- [ ] Edge cases
- [ ] Documentation
- [ ] Demo preparation

---

## 8. Success Metrics

- **Speed:** <5 sec/page processing
- **Accuracy:** <2% OCR errors on clean docs
- **Usability:** User completes flow in <2 minutes
- **Output Quality:** Markdown is Google File Search ready