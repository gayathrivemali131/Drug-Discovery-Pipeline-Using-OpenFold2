"""
API Routes
==========

REST API endpoints for the Drug Discovery Pipeline.

Endpoints:
- POST /api/predict - Predict protein structure
- GET /api/targets - List available targets
- POST /api/analyze - Analyze binding sites
- POST /api/design - Generate drug candidates
- GET /api/status/<job_id> - Check job status
"""

from flask import Blueprint, request, jsonify
from pipeline import (
    TargetSelector,
    StructurePredictor,
    BindingSiteDetector,
    DrugDesigner,
    StructureVisualizer
)
import uuid

api_blueprint = Blueprint('api', __name__, url_prefix='/api')

# Initialize pipeline components
target_selector = TargetSelector()
structure_predictor = StructurePredictor()
binding_detector = BindingSiteDetector()
drug_designer = DrugDesigner()
visualizer = StructureVisualizer()

# Store for job results (in production, use a database)
job_store = {}


@api_blueprint.route('/health', methods=['GET'])
def health_check():
    """Check API health status."""
    return jsonify({
        "status": "healthy",
        "service": "Drug Discovery Pipeline API",
        "version": "1.0.0"
    })


@api_blueprint.route('/targets', methods=['GET'])
def list_targets():
    """
    List available protein targets for demonstration.

    Query params:
    - disease: Filter by disease category (cancer, viral, metabolic, etc.)
    """
    disease = request.args.get('disease')

    if disease:
        targets = target_selector.get_targets_for_disease(disease)
    else:
        targets = target_selector.list_available_proteins()

    return jsonify({
        "success": True,
        "data": targets
    })


@api_blueprint.route('/targets/<protein_name>', methods=['GET'])
def get_target(protein_name):
    """Get details for a specific protein target."""
    protein = target_selector.get_protein_sequence(protein_name.upper())

    if protein:
        return jsonify({
            "success": True,
            "data": protein
        })
    else:
        return jsonify({
            "success": False,
            "error": f"Protein '{protein_name}' not found"
        }), 404


@api_blueprint.route('/diseases', methods=['GET'])
def list_diseases():
    """List available disease categories."""
    from config import DISEASE_TARGETS

    categories = []
    for key, value in DISEASE_TARGETS.items():
        categories.append({
            "id": key,
            "name": value["description"],
            "targets": value["targets"],
            "drug_types": value["drug_types"]
        })

    return jsonify({
        "success": True,
        "data": categories
    })


@api_blueprint.route('/predict', methods=['POST'])
def predict_structure():
    """
    Predict protein structure using OpenFold2.

    Request body:
    {
        "sequence": "MKFLK...",  // Required
        "protein_name": "EGFR",  // Optional
        "use_case": "cancer"     // Optional
    }
    """
    data = request.get_json()

    if not data:
        return jsonify({
            "success": False,
            "error": "No data provided"
        }), 400

    # Get sequence from request or lookup by name
    sequence = data.get('sequence')
    protein_name = data.get('protein_name')

    if not sequence and protein_name:
        protein_data = target_selector.get_protein_sequence(protein_name.upper())
        if protein_data:
            sequence = protein_data['sequence']

    if not sequence:
        return jsonify({
            "success": False,
            "error": "No sequence provided. Provide 'sequence' or valid 'protein_name'"
        }), 400

    # Validate sequence
    validation = target_selector.validate_sequence(sequence)
    if not validation['valid']:
        return jsonify({
            "success": False,
            "error": "Invalid sequence",
            "details": validation['errors']
        }), 400

    # Create job ID
    job_id = str(uuid.uuid4())[:8]

    # Run prediction (with demo fallback)
    result = structure_predictor.predict_with_demo_fallback(
        sequence=validation['sequence'],
        protein_name=protein_name or "unknown"
    )

    # Store job result
    job_store[job_id] = {
        "type": "prediction",
        "status": "completed" if result["success"] else "failed",
        "result": result,
        "protein_name": protein_name,
        "use_case": data.get('use_case', 'general')
    }

    return jsonify({
        "success": result["success"],
        "job_id": job_id,
        "message": result.get("message", ""),
        "data": result.get("data", {}),
        "warnings": validation.get('warnings', [])
    })


@api_blueprint.route('/analyze', methods=['POST'])
def analyze_structure():
    """
    Analyze protein structure for binding sites.

    Request body:
    {
        "pdb_data": "...",     // PDB format structure
        "job_id": "abc123"     // Or reference a previous prediction
    }
    """
    data = request.get_json()

    if not data:
        return jsonify({
            "success": False,
            "error": "No data provided"
        }), 400

    # Get PDB data from request or lookup job
    pdb_data = data.get('pdb_data')
    job_id = data.get('job_id')

    if not pdb_data and job_id:
        job = job_store.get(job_id)
        if job and job['result'].get('data', {}).get('pdb_data'):
            pdb_data = job['result']['data']['pdb_data']

    if not pdb_data:
        return jsonify({
            "success": False,
            "error": "No structure data provided"
        }), 400

    # Analyze binding sites
    analysis = binding_detector.analyze_structure(pdb_data)

    if "error" in analysis:
        return jsonify({
            "success": False,
            "error": analysis["error"]
        }), 400

    # Store analysis result
    analysis_job_id = str(uuid.uuid4())[:8]
    job_store[analysis_job_id] = {
        "type": "analysis",
        "status": "completed",
        "result": analysis,
        "parent_job": job_id
    }

    return jsonify({
        "success": True,
        "job_id": analysis_job_id,
        "data": analysis
    })


@api_blueprint.route('/design', methods=['POST'])
def design_drugs():
    """
    Generate drug candidates based on binding site analysis.

    Request body:
    {
        "binding_sites": [...],  // From analyze endpoint
        "target_type": "cancer", // Disease category
        "num_candidates": 5      // Number to generate
    }
    """
    data = request.get_json()

    if not data:
        return jsonify({
            "success": False,
            "error": "No data provided"
        }), 400

    binding_sites = data.get('binding_sites', [])
    target_type = data.get('target_type', 'general')
    num_candidates = data.get('num_candidates', 5)

    # Generate drug candidates
    candidates = drug_designer.design_candidates(
        binding_sites=binding_sites,
        target_type=target_type,
        num_candidates=num_candidates
    )

    # Store result
    design_job_id = str(uuid.uuid4())[:8]
    job_store[design_job_id] = {
        "type": "design",
        "status": "completed",
        "result": candidates
    }

    return jsonify({
        "success": True,
        "job_id": design_job_id,
        "data": candidates
    })


@api_blueprint.route('/screen', methods=['POST'])
def virtual_screen():
    """
    Run virtual screening on drug candidates.

    Request body:
    {
        "sequence": "MKFLK...",
        "candidates": [...]  // From design endpoint
    }
    """
    data = request.get_json()

    if not data:
        return jsonify({
            "success": False,
            "error": "No data provided"
        }), 400

    sequence = data.get('sequence', '')
    candidates = data.get('candidates', [])

    if not candidates:
        return jsonify({
            "success": False,
            "error": "No candidates provided"
        }), 400

    # Run virtual screening
    results = drug_designer.virtual_screen(sequence, candidates)

    return jsonify({
        "success": True,
        "data": results
    })


@api_blueprint.route('/pipeline/full', methods=['POST'])
def run_full_pipeline():
    """
    Run the complete drug discovery pipeline.

    This combines all steps:
    1. Validate target
    2. Predict structure
    3. Analyze binding sites
    4. Design drug candidates

    Request body:
    {
        "protein_name": "EGFR",  // Or "sequence"
        "sequence": "...",
        "use_case": "cancer"
    }
    """
    data = request.get_json()

    if not data:
        return jsonify({
            "success": False,
            "error": "No data provided"
        }), 400

    # Pipeline job ID
    pipeline_job_id = str(uuid.uuid4())[:8]
    results = {"job_id": pipeline_job_id, "steps": []}

    try:
        # Step 1: Get target sequence
        sequence = data.get('sequence')
        protein_name = data.get('protein_name', 'custom')
        use_case = data.get('use_case', 'general')

        if not sequence and protein_name:
            protein_data = target_selector.get_protein_sequence(protein_name.upper())
            if protein_data:
                sequence = protein_data['sequence']
                results["protein_info"] = protein_data

        if not sequence:
            return jsonify({
                "success": False,
                "error": "No sequence provided"
            }), 400

        results["steps"].append({
            "step": 1,
            "name": "Target Selection",
            "status": "completed",
            "sequence_length": len(sequence)
        })

        # Step 2: Predict structure
        prediction = structure_predictor.predict_with_demo_fallback(
            sequence=sequence,
            protein_name=protein_name
        )
        results["steps"].append({
            "step": 2,
            "name": "Structure Prediction",
            "status": "completed" if prediction["success"] else "failed",
            "is_demo": prediction.get("is_demo", False)
        })

        pdb_data = prediction.get("data", {}).get("pdb_data", "")

        # Step 3: Analyze binding sites
        if pdb_data:
            analysis = binding_detector.analyze_structure(pdb_data)
            results["steps"].append({
                "step": 3,
                "name": "Binding Site Analysis",
                "status": "completed",
                "binding_sites": len(analysis.get("potential_binding_sites", []))
            })
            results["binding_analysis"] = analysis
        else:
            results["steps"].append({
                "step": 3,
                "name": "Binding Site Analysis",
                "status": "skipped",
                "reason": "No structure data"
            })
            analysis = {"potential_binding_sites": []}

        # Step 4: Design drug candidates
        candidates = drug_designer.design_candidates(
            binding_sites=analysis.get("potential_binding_sites", []),
            target_type=use_case,
            num_candidates=5
        )
        results["steps"].append({
            "step": 4,
            "name": "Drug Candidate Design",
            "status": "completed",
            "candidates_generated": candidates.get("num_candidates", 0)
        })
        results["drug_candidates"] = candidates

        # Generate visualization config
        results["visualization"] = visualizer.generate_result_summary(
            prediction_result=prediction.get("data", {}),
            binding_analysis=analysis,
            drug_candidates=candidates
        )

        results["pdb_data"] = pdb_data

        # Store complete results
        job_store[pipeline_job_id] = {
            "type": "full_pipeline",
            "status": "completed",
            "result": results
        }

        return jsonify({
            "success": True,
            "data": results
        })

    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e),
            "job_id": pipeline_job_id
        }), 500


@api_blueprint.route('/status/<job_id>', methods=['GET'])
def get_job_status(job_id):
    """Get status of a pipeline job."""
    job = job_store.get(job_id)

    if not job:
        return jsonify({
            "success": False,
            "error": f"Job {job_id} not found"
        }), 404

    return jsonify({
        "success": True,
        "job_id": job_id,
        "type": job["type"],
        "status": job["status"],
        "result": job.get("result", {})
    })


@api_blueprint.route('/jobs', methods=['GET'])
def list_jobs():
    """List all pipeline jobs."""
    jobs = []
    for job_id, job in job_store.items():
        jobs.append({
            "job_id": job_id,
            "type": job["type"],
            "status": job["status"]
        })

    return jsonify({
        "success": True,
        "jobs": jobs
    })


@api_blueprint.route('/use-cases', methods=['GET'])
def get_use_cases():
    """Get information about real-world use cases."""
    use_cases = []

    for use_case in ["cancer", "viral", "metabolic"]:
        info = target_selector.get_use_case_info(use_case)
        use_cases.append({
            "id": use_case,
            **info
        })

    return jsonify({
        "success": True,
        "data": use_cases
    })


@api_blueprint.route('/explain/<topic>', methods=['GET'])
def get_explanation(topic):
    """
    Get educational explanations for various topics.

    Topics:
    - prediction: How structure prediction works
    - binding_sites: What are binding sites
    - drug_design: How drug design works
    """
    explanations = {
        "prediction": structure_predictor.explain_prediction(),
        "binding_sites": binding_detector.explain_binding_sites(),
        "drug_design": drug_designer.explain_drug_design()
    }

    if topic not in explanations:
        return jsonify({
            "success": False,
            "error": f"Unknown topic. Available: {list(explanations.keys())}"
        }), 404

    return jsonify({
        "success": True,
        "topic": topic,
        "explanation": explanations[topic]
    })
