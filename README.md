# Drug Discovery Pipeline Using OpenFold2

## College Project: AI-Powered Drug Discovery Platform

This project demonstrates a complete drug discovery pipeline using NVIDIA's OpenFold2 API for protein structure prediction, enabling rational drug design.

---

## What is This Project?

This platform uses **AI-powered protein structure prediction** to accelerate drug discovery. By predicting the 3D structure of disease-related proteins, we can:

1. **Identify drug targets** - Find binding sites on proteins
2. **Design new molecules** - Create drugs that fit into binding pockets
3. **Predict drug interactions** - Understand how drugs will bind to targets
4. **Reduce R&D time** - From 10-15 years to potentially 2-3 years

---

## Real-World Use Cases

### 1. Cancer Drug Discovery
- **Problem**: Cancer cells have mutated proteins (like EGFR, HER2)
- **Solution**: Predict mutant protein structures → Design inhibitors
- **Example**: Predicting EGFR structure to design tyrosine kinase inhibitors

### 2. Antibiotic Development
- **Problem**: Antibiotic-resistant bacteria have modified proteins
- **Solution**: Predict bacterial protein structures → Find new drug targets
- **Example**: Targeting bacterial ribosomal proteins

### 3. Viral Drug Discovery (COVID-19)
- **Problem**: Viruses have surface proteins for infection
- **Solution**: Predict spike protein structure → Design blockers
- **Example**: Designing ACE2 receptor blockers

### 4. Rare Disease Treatment
- **Problem**: Rare diseases have limited research
- **Solution**: Predict disease-related protein structures affordably
- **Example**: Designing enzyme replacement therapies

### 5. Personalized Medicine
- **Problem**: Same drug works differently in different patients
- **Solution**: Predict patient-specific protein variants
- **Example**: Customizing cancer treatment based on tumor mutations

---

## Pipeline Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         DRUG DISCOVERY PIPELINE                              │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐    ┌────────────┐ │
│  │   STEP 1     │    │   STEP 2     │    │   STEP 3     │    │   STEP 4   │ │
│  │   Target     │───▶│   Structure  │───▶│   Binding    │───▶│   Drug     │ │
│  │   Selection  │    │   Prediction │    │   Site ID    │    │   Design   │ │
│  └──────────────┘    └──────────────┘    └──────────────┘    └────────────┘ │
│        │                    │                   │                   │        │
│        ▼                    ▼                   ▼                   ▼        │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐    ┌────────────┐ │
│  │ Input:       │    │ OpenFold2    │    │ Pocket       │    │ Virtual    │ │
│  │ - Gene ID    │    │ API Call     │    │ Detection    │    │ Screening  │ │
│  │ - Disease    │    │ - Sequence   │    │ Algorithm    │    │ Docking    │ │
│  │ - UniProt ID │    │ - MSA        │    │              │    │            │ │
│  └──────────────┘    └──────────────┘    └──────────────┘    └────────────┘ │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## Technology Stack

- **Backend**: Python + FastAPI
- **AI Model**: NVIDIA OpenFold2 (via NIM API)
- **3D Visualization**: NGL Viewer / Mol* Viewer
- **Frontend**: HTML5, CSS3, JavaScript
- **Database**: SQLite (for demo) / PostgreSQL (production)

---

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Set your API key
export NVIDIA_API_KEY="your-api-key-here"

# 3. Run the application
python app.py

# 4. Open browser
# http://localhost:5000
```

---

## Project Structure

```
drug-discovery-pipeline/
├── app.py                      # Main Flask application
├── config.py                   # Configuration settings
├── requirements.txt            # Python dependencies
├── README.md                   # This file
│
├── pipeline/                   # Drug discovery pipeline modules
│   ├── __init__.py
│   ├── target_selection.py     # Step 1: Target identification
│   ├── structure_prediction.py # Step 2: OpenFold2 integration
│   ├── binding_site.py         # Step 3: Binding site detection
│   ├── drug_design.py          # Step 4: Drug candidate generation
│   └── visualization.py        # 3D structure visualization
│
├── api/                        # API endpoints
│   ├── __init__.py
│   └── routes.py               # REST API routes
│
├── templates/                  # HTML templates
│   ├── index.html              # Main dashboard
│   ├── pipeline.html           # Pipeline visualization
│   └── results.html            # Results display
│
├── static/                     # Static files
│   ├── css/
│   │   └── style.css
│   ├── js/
│   │   ├── main.js
│   │   ├── pipeline.js
│   │   └── viewer.js
│   └── images/
│
├── data/                       # Sample data
│   ├── sample_sequences.json
│   └── example_results/
│
└── tests/                      # Unit tests
    └── test_pipeline.py
```

---

## API Reference

### Predict Protein Structure
```
POST /api/predict
Content-Type: application/json

{
    "sequence": "MKFLKFSLLTAVLLSVVFAFSSCGDD...",
    "use_case": "cancer",
    "target_name": "EGFR"
}
```

### Get Pipeline Status
```
GET /api/status/{job_id}
```

### Get Results
```
GET /api/results/{job_id}
```

---

## Credits

- NVIDIA OpenFold2 NIM API
- OpenFold Consortium
- AlQuraishi Laboratory

---

## License

This project is for educational purposes (College Project).
