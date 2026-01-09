# agents/reflector.py
import json
import os
from datetime import datetime

def analyze_weak_topics(mastery_data, threshold=60):
    """Identify topics with mastery below threshold"""
    weak_topics = []
    
    if isinstance(mastery_data, dict):
        for topic, stats in mastery_data.items():
            if isinstance(stats, dict) and 'mastery' in stats:
                if stats['mastery'] < threshold:
                    weak_topics.append({
                        'topic': topic,
                        'mastery': stats['mastery'],
                        'attempts': stats.get('attempts', 0)
                    })
    
    return weak_topics

def adjust_study_plan(original_plan_path, weak_topics):
    """Adjust study plan to focus on weak topics"""
    
    try:
        with open(original_plan_path, 'r') as f:
            plan = json.load(f)
    except:
        print(f"⚠️ Could not load plan from {original_plan_path}")
        return None
    
    # Simple adjustment logic
    for week in plan.get('weeks', []):
        for i, topic in enumerate(week.get('topics', [])):
            # Check if this topic is weak
            is_weak = any(wt['topic'] == topic for wt in weak_topics)
            
            if is_weak:
                # Increase time allocation for weak topics
                week['hours'] = week.get('hours', 5) + 2
                week['priority'] = 'high'
                week['focus'] = 'revision'
                
                print(f"📈 Increased focus on weak topic: {topic}")
    
    # Save adjusted plan
    adjusted_path = original_plan_path.replace('.json', '_adjusted.json')
    with open(adjusted_path, 'w') as f:
        json.dump(plan, f, indent=2)
    
    print(f"✅ Adjusted plan saved to: {adjusted_path}")
    return plan

def log_reflection(weak_topics, action_taken, plan_path):
    """Log reflection for tracking"""
    
    log_entry = {
        'timestamp': datetime.now().isoformat(),
        'weak_topics': [wt['topic'] for wt in weak_topics],
        'weak_mastery_levels': [wt['mastery'] for wt in weak_topics],
        'action': action_taken,
        'plan_modified': plan_path
    }
    
    # Ensure memory directory exists
    os.makedirs('memory', exist_ok=True)
    
    log_file = 'memory/reflection_log.json'
    
    try:
        # Load existing logs
        if os.path.exists(log_file):
            with open(log_file, 'r') as f:
                logs = json.load(f)
        else:
            logs = []
        
        # Add new log
        logs.append(log_entry)
        
        # Save
        with open(log_file, 'w') as f:
            json.dump(logs, f, indent=2)
            
    except Exception as e:
        print(f"⚠️ Could not save reflection log: {e}")

def reflect_and_adjust(mastery_file='memory/mastery.json', plan_file='data/study_plan.json'):
    """Main reflection function"""
    
    print("\n🤔 Starting Reflection Process...")
    
    # Load mastery data
    try:
        with open(mastery_file, 'r') as f:
            mastery_data = json.load(f)
    except:
        print(f"⚠️ Could not load mastery data from {mastery_file}")
        return None
    
    # Analyze weak topics
    weak_topics = analyze_weak_topics(mastery_data)
    
    if not weak_topics:
        print("🎉 No weak topics found! Student is doing well.")
        return None
    
    print(f"📊 Found {len(weak_topics)} weak topics:")
    for wt in weak_topics:
        print(f"   • {wt['topic']}: {wt['mastery']}% mastery")
    
    # Adjust study plan
    adjusted_plan = adjust_study_plan(plan_file, weak_topics)
    
    # Log reflection
    action = f"Adjusted plan to focus on {len(weak_topics)} weak topics"
    log_reflection(weak_topics, action, plan_file)
    
    print("✅ Reflection complete!")
    return adjusted_plan, weak_topics

# Test
if __name__ == "__main__":
    # Create sample mastery data for testing
    sample_mastery = {
        "Stacks": {"attempts": 3, "avg_score": 55, "mastery": 55},
        "Queues": {"attempts": 2, "avg_score": 30, "mastery": 30},
        "Trees": {"attempts": 1, "avg_score": 80, "mastery": 80}
    }
    
    with open('memory/mastery.json', 'w') as f:
        json.dump(sample_mastery, f, indent=2)
    
    # Create sample study plan
    sample_plan = {
        "weeks": [
            {"week_number": 1, "topics": ["Stacks", "Queues"], "hours": 5},
            {"week_number": 2, "topics": ["Trees", "Graphs"], "hours": 5}
        ]
    }
    
    os.makedirs('data', exist_ok=True)
    with open('data/study_plan.json', 'w') as f:
        json.dump(sample_plan, f, indent=2)
    
    # Test reflection
    result = reflect_and_adjust()
    if result:
        adjusted_plan, weak_topics = result
        print(f"\n📅 Adjusted plan focuses on: {[wt['topic'] for wt in weak_topics]}")