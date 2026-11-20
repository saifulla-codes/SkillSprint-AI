from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, verify_jwt_in_request
from app.database import db_session
from app.models.experiment import ExperimentAssignment
from app.services.flagsmith_service import flagsmith_service
from app.services.experiment_service import experiment_service

experiment_bp = Blueprint('experiment', __name__, url_prefix='/api/v1/experiment')

@experiment_bp.route('/variant', methods=['GET'])
@jwt_required()
def get_user_variant():
    user_id = int(get_jwt_identity())
    assignment = db_session.query(ExperimentAssignment).filter_by(user_id=user_id).first()
    if assignment:
        return jsonify({
            "experiment_name": assignment.experiment_name,
            "variant": assignment.variant,
            "source": "stored_assignment"
        }), 200

    variant = flagsmith_service.get_variant_for_user(user_id)
    return jsonify({
        "experiment_name": "onboarding_flow_experiment",
        "variant": variant,
        "source": "flagsmith_evaluation"
    }), 200


@experiment_bp.route('/exposure', methods=['POST'])
@jwt_required()
def log_exposure():
    user_id = int(get_jwt_identity())
    data = request.get_json() or {}
    step = data.get('step', 'onboarding_view')
    metadata = data.get('metadata', {})

    result = experiment_service.record_exposure(user_id=user_id, step=step, client_metadata=metadata)
    return jsonify(result), 200


@experiment_bp.route('/analytics', methods=['GET'])
def get_experiment_analytics():
    """
    Public or authenticated endpoint returning complete statistical experiment results.
    Accepts query param: ?cohort=live (default) or ?cohort=simulated
    """
    cohort = request.args.get('cohort', 'live')
    if cohort not in ['live', 'simulated']:
        cohort = 'live'

    analytics_data = experiment_service.calculate_experiment_metrics(cohort=cohort)
    flagsmith_info = flagsmith_service.check_connection()

    return jsonify({
        "experiment": analytics_data,
        "flagsmith": flagsmith_info
    }), 200


@experiment_bp.route('/flagsmith-status', methods=['GET'])
def get_flagsmith_status():
    status_info = flagsmith_service.check_connection()
    return jsonify(status_info), 200


@experiment_bp.route('/track-event', methods=['POST'])
@jwt_required()
def track_event():
    user_id = int(get_jwt_identity())
    data = request.get_json() or {}
    event_name = data.get('event_name')
    if not event_name:
        return jsonify({"error": "event_name is required"}), 400

    properties = data.get('properties', {})
    unique_id = data.get('unique_id', '')

    result = experiment_service.record_event(
        user_id=user_id,
        event_name=event_name,
        properties=properties,
        unique_id=unique_id
    )
    return jsonify(result), 200
