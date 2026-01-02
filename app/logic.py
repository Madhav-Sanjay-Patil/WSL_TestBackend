from app.models import db, Topic, LearningPath, LearnerProficiency

def get_recommendations(learner_id):
    # Recommend topics where:
    # 1. Proficiency is < 1.0 (or not started)
    # 2. All prerequisites have proficiency >= 0.7
    
    proficiencies = {p.topic_id: p.proficiency for p in LearnerProficiency.query.filter_by(user_id=learner_id).all()}
    all_topics = Topic.query.all()
    all_paths = LearningPath.query.all()
    
    # Map successors to their prerequisites
    prerequisites_map = {}
    for path in all_paths:
        if path.successor_id not in prerequisites_map:
            prerequisites_map[path.successor_id] = []
        prerequisites_map[path.successor_id].append(path.prerequisite_id)
    
    recommendations = []
    
    for topic in all_topics:
        proficiency = proficiencies.get(topic.id, 0.0)
        
        # Already mastered
        if proficiency >= 0.95:
            continue
            
        prereqs = prerequisites_map.get(topic.id, [])
        can_recommend = True
        incomplete_prereqs = []
        
        for prereq_id in prereqs:
            prereq_prof = proficiencies.get(prereq_id, 0.0)
            if prereq_prof < 0.7:
                can_recommend = False
                incomplete_prereqs.append(prereq_id)
        
            recommendations.append({
                "topic_id": topic.id,
                "topic_name": topic.name,
                "reason": "All prerequisites met and topic not yet mastered."
            })
            
    return recommendations

def find_path(start_topic_id, end_topic_id):
    """BFS to find the shortest path of prerequisites."""
    from app.models import LearningPath
    
    all_paths = LearningPath.query.all()
    graph = {}
    for path in all_paths:
        if path.prerequisite_id not in graph:
            graph[path.prerequisite_id] = []
        graph[path.prerequisite_id].append(path.successor_id)
        
    queue = [[start_topic_id]]
    visited = set()
    
    while queue:
        path = queue.pop(0)
        node = path[-1]
        
        if node == end_topic_id:
            return path
            
        if node not in visited:
            neighbors = graph.get(node, [])
            for neighbor in neighbors:
                new_path = list(path)
                new_path.append(neighbor)
                queue.append(new_path)
            visited.add(node)
            
    return None

def calculate_velocity(learner_id):
    """Calculate proficiency points gained per activity minute."""
    from app.models import LearnerProficiency, Activity
    from sqlalchemy import func
    
    total_prof = db.session.query(func.sum(LearnerProficiency.proficiency)).filter_by(user_id=learner_id).scalar() or 0.0
    total_minutes = db.session.query(func.sum(Activity.duration_minutes)).filter_by(user_id=learner_id).scalar() or 0
    
    if total_minutes == 0:
        return 0.0
        
    return total_prof / total_minutes
