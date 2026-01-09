# agents/quiz_agent.py
import json
import random
from rag.retriever import retrieve_relevant_chunks

def generate_quiz(topic, mastery_level):
    """
    Generate quiz questions using RAG retrieval
    """
    # Determine difficulty based on mastery
    if mastery_level < 40:
        difficulty = "easy"
        num_questions = 3
    elif mastery_level < 70:
        difficulty = "medium"
        num_questions = 5
    else:
        difficulty = "hard"
        num_questions = 7
    
    print(f"🔍 Retrieving content for: {topic}")
    
    # Retrieve relevant content from RAG
    chunks = retrieve_relevant_chunks(topic, k=5)
    
    if not chunks:
        print("⚠️ No content found, using fallback questions")
        return _generate_fallback_quiz(topic, difficulty)
    
    # Extract text from chunks
    context = "\n".join([chunk.text for chunk in chunks])
    
    print(f"📚 Retrieved {len(chunks)} chunks")
    
    # Generate questions based on retrieved content
    mcqs = []
    
    # Sample questions from content
    lines = context.split('. ')
    relevant_lines = [line for line in lines if len(line) > 20]
    
    for i in range(min(num_questions, len(relevant_lines))):
        if i < len(relevant_lines):
            line = relevant_lines[i]
            
            # Create MCQ from the line
            question_word = "What" if "is" in line.lower() else "Which"
            mcq = {
                "question": f"{question_word} {line.split(',')[0] if ',' in line else line.split(' ')[0]}?",
                "options": self._generate_options(line),
                "correct": "A",  # First option is correct
                "explanation": line,
                "points": 1 if difficulty == "easy" else 2 if difficulty == "medium" else 3
            }
            mcqs.append(mcq)
    
    # Create short answer question
    short_question = f"Explain {topic} based on what you've learned."
    
    # Get answer from context
    answer_lines = [chunk.text for chunk in chunks[:2]]
    short_answer = " ".join(answer_lines)[:200] + "..." if answer_lines else f"{topic} is a data structure used for organizing data."
    
    return {
        "topic": topic,
        "difficulty": difficulty,
        "mastery_level": mastery_level,
        "mcqs": mcqs,
        "short_answer": {
            "question": short_question,
            "expected_answer": short_answer
        },
        "retrieved_chunks": len(chunks),
        "note": f"Generated from {len(chunks)} retrieved documents"
    }

def _generate_options(self, correct_line):
    """Generate multiple choice options"""
    correct_keyword = correct_line.split()[0] if correct_line else "correct"
    
    options = [
        f"{correct_keyword} (Correct)",
        f"Alternative approach",
        f"Different concept",
        f"Opposite principle"
    ]
    
    # Shuffle but keep track of correct answer
    shuffled = options[1:]
    random.shuffle(shuffled)
    return [options[0]] + shuffled[:3]

def _generate_fallback_quiz(topic, difficulty):
    """Generate quiz when no content is retrieved"""
    # ... (use the fallback quiz code from previous message)
    pass

def calculate_score(user_answers, quiz):
    """Calculate quiz score"""
    correct = 0
    for i, mcq in enumerate(quiz["mcqs"]):
        if i < len(user_answers) and user_answers[i] == mcq["correct"]:
            correct += 1
    
    total = len(quiz["mcqs"])
    return (correct / total) * 100 if total > 0 else 0

# Test
if __name__ == "__main__":
    print("🧪 Testing RAG-powered Quiz Agent...")
    quiz = generate_quiz("stack", 55)
    print(f"\n✅ Quiz generated for: {quiz['topic']}")
    print(f"📊 Difficulty: {quiz['difficulty']}")
    print(f"❓ Questions: {len(quiz['mcqs'])}")
    print(f"🔍 Retrieved from: {quiz['retrieved_chunks']} chunks")
    
    if quiz['mcqs']:
        print(f"\nSample question: {quiz['mcqs'][0]['question']}")
        print(f"Options: {quiz['mcqs'][0]['options']}")