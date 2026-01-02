from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models import db, Topic, LearningPath, LearnerProficiency, Activity, User
from sqlalchemy import func

main_bp = Blueprint('main', __name__)

@main_bp.route('/learner/<int:learner_id>/map', methods=['GET'])
@jwt_required()
def get_learner_map(learner_id):
    # Verify access: Learners can only see their own data, Teachers can see all
    current_user_id = int(get_jwt_identity())
    current_user = User.query.get(current_user_id)
    if current_user.role == 'learner' and current_user_id != learner_id:
        return jsonify({"msg": "Permission denied"}), 403

    # Fetch topics and proficiency
    proficiencies = LearnerProficiency.query.filter_by(user_id=learner_id).all()
    topics = Topic.query.all()
    paths = LearningPath.query.all()

    data = {
        "learner_id": str(learner_id),
        "topics": [{
            "id": t.id,
            "name": t.name,
            "proficiency": next((p.proficiency for p in proficiencies if p.topic_id == t.id), 0.0),
            "needs_attention": next((p.proficiency for p in proficiencies if p.topic_id == t.id), 0.0) < 0.3
        } for t in topics],
        "edges": [{
            "from": p.prerequisite_id,
            "to": p.successor_id
        } for p in paths]
    }
    return jsonify(data), 200

@main_bp.route('/learner/<int:learner_id>/activities', methods=['GET'])
@jwt_required()
def get_learner_activities(learner_id):
    current_user_id = int(get_jwt_identity())
    current_user = User.query.get(current_user_id)
    if current_user.role == 'learner' and current_user_id != learner_id:
        return jsonify({"msg": "Permission denied"}), 403

    # Aggregate activity counts and total minutes
    activity_stats = db.session.query(
        Activity.activity_type,
        func.count(Activity.id).label('count'),
        func.sum(Activity.duration_minutes).label('total_minutes')
    ).filter_by(user_id=learner_id).group_by(Activity.activity_type).all()

    counts = {a.activity_type: a.count for a in activity_stats}
    durations = {a.activity_type: a.total_minutes for a in activity_stats}
    total_activities = sum(counts.values())
    
    # Check for diversity (if any type accounts for > 80% of activities)
    is_low_diversity = False
    if total_activities > 0:
        for activity_type, count in counts.items():
            if (count / total_activities) > 0.8:
                is_low_diversity = True
                break

    return jsonify({
        "learner_id": str(learner_id),
        "activity_counts": counts,
        "activity_durations": durations,
        "total_activities": total_activities,
        "is_low_diversity": is_low_diversity
    }), 200

@main_bp.route('/learner/<int:learner_id>/recommendations', methods=['GET'])
@jwt_required()
def get_learner_recommendations(learner_id):
    from app.logic import get_recommendations
    
    current_user_id = int(get_jwt_identity())
    current_user = User.query.get(current_user_id)
    if current_user.role == 'learner' and current_user_id != learner_id:
        return jsonify({"msg": "Permission denied"}), 403

    recommendations = get_recommendations(learner_id)
    return jsonify(recommendations), 200

@main_bp.route('/planner', methods=['POST'])
@jwt_required()
def topic_planner():
    data = request.get_json()
    start_id = data.get('start_topic_id')
    end_id = data.get('end_topic_id')
    
    from app.logic import find_path
    path = find_path(start_id, end_id)
    
    if not path:
        return jsonify({"msg": "No path found between these topics"}), 404
        
    topics = Topic.query.filter(Topic.id.in_(path)).all()
    topic_map = {t.id: t.name for t in topics}
    
    return jsonify({
        "path_ids": path,
        "path_names": [topic_map.get(tid) for tid in path]
    }), 200

@main_bp.route('/learner/<int:learner_id>/velocity', methods=['GET'])
@jwt_required()
def get_learner_velocity(learner_id):
    from app.logic import calculate_velocity
    velocity = calculate_velocity(learner_id)
    return jsonify({
        "learner_id": learner_id,
        "learning_velocity": round(velocity, 4),
        "unit": "proficiency_points_per_minute"
    }), 200

@main_bp.route('/teacher/insights', methods=['GET'])
@jwt_required()
def get_teacher_insights():
    current_user_id = int(get_jwt_identity())
    current_user = User.query.get(current_user_id)
    if current_user.role not in ['teacher', 'admin']:
        return jsonify({"msg": "Teacher or Admin role required"}), 403

    # Find topics where average proficiency is < 0.4
    avg_proficiency = db.session.query(
        Topic.id,
        Topic.name,
        func.avg(LearnerProficiency.proficiency).label('avg_prof')
    ).join(LearnerProficiency, Topic.id == LearnerProficiency.topic_id)\
     .group_by(Topic.id).all()
     
    struggling_topics = [
        {"topic_id": t.id, "topic_name": t.name, "avg_proficiency": round(t.avg_prof, 2)}
        for t in avg_proficiency if t.avg_prof < 0.4
    ]
    
    return jsonify({
        "struggling_topics": struggling_topics,
        "recommendation": "Consider reviewing these topics in class as many students are below 40% mastery."
    }), 200
