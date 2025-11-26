# Development Log

## 2024-11-07 - Project Initialization

### Decisions Made
1. **Simplified Output:** Removed JSON format - only Markdown needed
   - Reason: Google File Search accepts MD directly
   - Impact: -50 lines of code, faster development

2. **Tech Stack Confirmed:**
   - Streamlit (local app)
   - LandingAI for complex docs
   - Google Vision for simple text (Phase 2)
   - python-docx for DOCX files

3. **Architecture:** Simple processor pattern
   - Each processor returns same format: `{'markdown': str, 'images': list}`
   - Easy to add new processors

### Next Steps
1. Setup project structure
2. Create basic Streamlit UI
3. Integrate LandingAI
4. Test with real documents

### Questions/Blockers
- None yet

---

## [Template for future entries]

### Changes
- 

### Learnings
- 

### Next Steps
- 
```

---

### **FÁZA 2: Prvý prompt pre Cursor** 🚀

**Otvor Cursor a do chatu napíš:**
```
Ahoj! Začínam nový projekt - PDF OCR Tool.

KONTEXT:
Pred začatím kódenia si prosím prečítaj tieto súbory v tomto poradí:
1. .context/PRD.md - pochopíš čo budujeme
2. .context/ARCHITECTURE.md - technický dizajn
3. .context/CONVENTIONS.md - coding style
4. .cursorrules - development guidelines

ÚLOHA:
Chcem vytvoriť MVP - minimálny fungujúci prototyp s týmito features:
1. ✅ Streamlit UI s file uploaderom
2. ✅ Jednoduchý layout (title, upload, process button)
3. ✅ Placeholder pre processing (zatiaľ len zobrazí "Processing..." a vráti dummy markdown)
4. ✅ Preview markdown výstupu v aplikácii
5. ✅ Download button pre markdown

POŽIADAVKY:
- Vytvor src/main.py s týmto MVP
- Jednoduché, čisté, funkčné
- Zatiaľ bez skutočného OCR (to pridáme ďalej)
- Použij dummy text ako output pre testovanie UI

ŠTRUKTÚRA:
Vytvor aj:
- src/config.py (prázdny config zatiaľ)
- src/__init__.py
- requirements.txt (základné: streamlit, python-dotenv)
- .env.example (template pre API keys)
- .gitignore (Python + Streamlit standard)

Môžeš začať? Ukaž mi src/main.py ako prvý krok.
```

---

### **FÁZA 3: Iteratívny vývoj**

**Po prvom prompte budeš postupovať takto:**

#### **Iterácia 1: UI funguje** ✅
```
Skvelé! UI funguje. Teraz pridaj:
1. File validation (len PDF a DOCX, max 100MB)
2. Error messages ak zlý formát
3. Zobraz info o súbore (name, size, type)

Testuj to s reálnym PDF súborom.
```

#### **Iterácia 2: LandingAI integrácia** ✅
```
UI je hotové. Teraz integruj skutočný OCR:

1. Vytvor src/processors/landingai_processor.py
2. Použij agentic_doc library
3. Napoj to na main.py
4. Namiesto dummy textu použi skutočný OCR output

Potrebujem:
- API key z .env
- Error handling
- Progress indicator počas OCR

Nezabudni updatnuť requirements.txt (pridaj agentic-doc).
```

#### **Iterácia 3: Image extraction** ✅
```
OCR funguje! Teraz pridaj:
1. Extrakciu images z výsledkov
2. Uloženie do output/images/
3. Správne odkazy v markdown
4. ZIP download pre celý output (MD + images)
```

---

## **Kompletný Checklist - MVP Development**
```
🎯 SETUP (1 deň)
[ ] Vytvor projekt adresár
[ ] Inicializuj Git
[ ] Vytvor .context súbory
[ ] Vytvor .cursorrules
[ ] Otvor v Cursor

🖼️ UI PROTOTYPE (1 deň)
[ ] Základný Streamlit layout
[ ] File uploader
[ ] Process button
[ ] Dummy markdown preview
[ ] Download button
→ TEST: Môžem uploadnuť súbor a stiahnuť dummy output?

🔌 LANDINGAI INTEGRÁCIA (2 dni)
[ ] Vytvor processor modul
[ ] API key setup v .env
[ ] Integrácia agentic_doc
[ ] Error handling
[ ] Progress indicator
→ TEST: Môžem spracovať reálny PDF a dostať markdown?

🖼️ IMAGE HANDLING (1 deň)
[ ] Extract images z results
[ ] Ulož do images/
[ ] Update markdown odkazy
[ ] ZIP download
→ TEST: Images sú správne extrahované?

✨ POLISH (1 deň)
[ ] UI vylepšenia
[ ] Error messages
[ ] Loading states
[ ] README dokumentácia
→ TEST: Celý flow funguje plynulo?