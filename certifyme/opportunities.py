from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user

from models import db, Opportunity

opportunities_bp = Blueprint('opportunities', __name__, url_prefix='/api/opportunities')


def _parse_skills(raw):
    if isinstance(raw, list):
        return ','.join(s.strip() for s in raw if str(s).strip())
    return ','.join(s.strip() for s in str(raw).split(',') if s.strip())


# ---------------------------------------------------------------------------
# GET /api/opportunities
# ---------------------------------------------------------------------------
@opportunities_bp.route('', methods=['GET'])
@login_required
def list_opportunities():
    opps = Opportunity.query.filter_by(admin_id=current_user.id).order_by(Opportunity.created_at.desc()).all()
    return jsonify(success=True, opportunities=[o.to_dict() for o in opps]), 200


# ---------------------------------------------------------------------------
# POST /api/opportunities
# ---------------------------------------------------------------------------
@opportunities_bp.route('', methods=['POST'])
@login_required
def create_opportunity():
    data = request.get_json(silent=True) or {}

    required = ['name', 'duration', 'start_date', 'description', 'skills', 'category', 'future_opportunities']
    for field in required:
        val = data.get(field)
        if not val or (isinstance(val, str) and not val.strip()):
            return jsonify(success=False, error=f'Field "{field}" is required.'), 400

    max_applicants = data.get('max_applicants')
    if max_applicants is not None and max_applicants != '':
        try:
            max_applicants = int(max_applicants)
        except (ValueError, TypeError):
            max_applicants = None
    else:
        max_applicants = None

    opp = Opportunity(
        admin_id=current_user.id,
        name=data['name'].strip(),
        duration=data['duration'].strip(),
        start_date=data['start_date'].strip(),
        description=data['description'].strip(),
        skills=_parse_skills(data['skills']),
        category=data['category'].strip(),
        future_opportunities=data['future_opportunities'].strip(),
        max_applicants=max_applicants,
    )
    db.session.add(opp)
    db.session.commit()

    return jsonify(success=True, opportunity=opp.to_dict()), 201


# ---------------------------------------------------------------------------
# GET /api/opportunities/<id>
# ---------------------------------------------------------------------------
@opportunities_bp.route('/<int:opp_id>', methods=['GET'])
@login_required
def get_opportunity(opp_id):
    opp = Opportunity.query.filter_by(id=opp_id, admin_id=current_user.id).first()
    if not opp:
        return jsonify(success=False, error='Not found.'), 404
    return jsonify(success=True, opportunity=opp.to_dict()), 200


# ---------------------------------------------------------------------------
# PUT /api/opportunities/<id>
# ---------------------------------------------------------------------------
@opportunities_bp.route('/<int:opp_id>', methods=['PUT'])
@login_required
def update_opportunity(opp_id):
    opp = Opportunity.query.filter_by(id=opp_id, admin_id=current_user.id).first()
    if not opp:
        return jsonify(success=False, error='Not found.'), 404

    data = request.get_json(silent=True) or {}

    required = ['name', 'duration', 'start_date', 'description', 'skills', 'category', 'future_opportunities']
    for field in required:
        val = data.get(field)
        if not val or (isinstance(val, str) and not val.strip()):
            return jsonify(success=False, error=f'Field "{field}" is required.'), 400

    max_applicants = data.get('max_applicants')
    if max_applicants is not None and max_applicants != '':
        try:
            max_applicants = int(max_applicants)
        except (ValueError, TypeError):
            max_applicants = None
    else:
        max_applicants = None

    opp.name = data['name'].strip()
    opp.duration = data['duration'].strip()
    opp.start_date = data['start_date'].strip()
    opp.description = data['description'].strip()
    opp.skills = _parse_skills(data['skills'])
    opp.category = data['category'].strip()
    opp.future_opportunities = data['future_opportunities'].strip()
    opp.max_applicants = max_applicants
    db.session.commit()

    return jsonify(success=True, opportunity=opp.to_dict()), 200


# ---------------------------------------------------------------------------
# DELETE /api/opportunities/<id>
# ---------------------------------------------------------------------------
@opportunities_bp.route('/<int:opp_id>', methods=['DELETE'])
@login_required
def delete_opportunity(opp_id):
    opp = Opportunity.query.filter_by(id=opp_id, admin_id=current_user.id).first()
    if not opp:
        return jsonify(success=False, error='Not found.'), 404
    db.session.delete(opp)
    db.session.commit()
    return jsonify(success=True), 200
