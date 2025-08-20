from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import boto3
import json
# import psycopg2
# from psycopg2.extras import RealDictCursor
import os
from typing import List, Dict, Any
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

# Initialize Bedrock client
bedrock_runtime = boto3.client(
    service_name='bedrock-runtime',
    region_name='us-west-2'
)

class LearningService:
    def __init__(self):
        # Database connections
        self.pg_conn = None
        self.vector_conn = None
        self.connect_databases()
    
    def connect_databases(self):
        """Connect to PostgreSQL and pgvector databases"""
        try:
            # For demo mode without database
            self.pg_conn = None
            self.vector_conn = None
            logger.info("Running in demo mode without database connections")
            # Uncomment below when database is set up:
            # # Main curriculum database
            # self.pg_conn = psycopg2.connect(
            #     host=os.getenv('POSTGRES_HOST', 'localhost'),
            #     database=os.getenv('POSTGRES_DB', 'curriculum_db'),
            #     user=os.getenv('POSTGRES_USER', 'postgres'),
            #     password=os.getenv('POSTGRES_PASSWORD', 'password'),
            #     port=os.getenv('POSTGRES_PORT', 5432)
            # )
            # 
            # # Vector database for context
            # self.vector_conn = psycopg2.connect(
            #     host=os.getenv('VECTOR_HOST', 'localhost'),
            #     database=os.getenv('VECTOR_DB', 'context_db'),
            #     user=os.getenv('VECTOR_USER', 'postgres'),
            #     password=os.getenv('VECTOR_PASSWORD', 'password'),
            #     port=os.getenv('VECTOR_PORT', 5432)
            # )
            # logger.info("Database connections established successfully")
        except Exception as e:
            logger.error(f"Database connection failed: {e}")
    
    def get_learning_paths(self) -> List[Dict]:
        """Fetch available learning paths from curriculum database"""
        if self.pg_conn is None:
            # Return sample data for demo mode
            return [
                {
                    'id': 1,
                    'title': 'Python Programming Basics',
                    'description': 'Learn the fundamentals of Python programming language',
                    'difficulty_level': 'Beginner',
                    'estimated_duration': '4 weeks'
                },
                {
                    'id': 2,
                    'title': 'Web Development with Flask',
                    'description': 'Build web applications using Flask framework',
                    'difficulty_level': 'Intermediate',
                    'estimated_duration': '6 weeks'
                },
                {
                    'id': 3,
                    'title': 'Machine Learning Fundamentals',
                    'description': 'Introduction to ML concepts and algorithms',
                    'difficulty_level': 'Advanced',
                    'estimated_duration': '8 weeks'
                }
            ]
        
        try:
            with self.pg_conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute("""
                    SELECT id, title, description, difficulty_level, estimated_duration 
                    FROM learning_paths 
                    ORDER BY difficulty_level, title
                """)
                return cursor.fetchall()
        except Exception as e:
            logger.error(f"Error fetching learning paths: {e}")
            return []
    
    def get_learning_path_units(self, path_id: int) -> List[Dict]:
        """Get units for a specific learning path"""
        if self.pg_conn is None:
            # Return sample units for demo mode
            sample_units = {
                1: [  # Python Programming Basics
                    {
                        'id': 1,
                        'title': 'Introduction to Programming',
                        'content': '<h4>Welcome to Programming!</h4><p>Programming is the process of creating instructions for computers. In this unit, you will learn the fundamental concepts.</p>',
                        'order_index': 1,
                        'learning_objectives': 'Understand what programming is\nLearn about Python\nSet up development environment'
                    },
                    {
                        'id': 2,
                        'title': 'Variables and Data Types',
                        'content': '<h4>Variables and Data Types</h4><p>Variables are containers for storing data. Learn about different data types in Python.</p>',
                        'order_index': 2,
                        'learning_objectives': 'Learn about variables\nUnderstand data types\nPractice variable creation'
                    },
                    {
                        'id': 3,
                        'title': 'Control Structures',
                        'content': '<h4>Control Structures</h4><p>Control the flow of your programs with if statements, loops, and more.</p>',
                        'order_index': 3,
                        'learning_objectives': 'Master if-else statements\nUnderstand loops\nPractice control flow'
                    }
                ],
                2: [  # Web Development
                    {
                        'id': 4,
                        'title': 'Introduction to Web Development',
                        'content': '<h4>Web Development Basics</h4><p>Learn the fundamentals of building web applications.</p>',
                        'order_index': 1,
                        'learning_objectives': 'Understand web development\nLearn about Flask\nCreate first web app'
                    }
                ],
                3: [  # Machine Learning
                    {
                        'id': 5,
                        'title': 'ML Introduction',
                        'content': '<h4>Machine Learning Overview</h4><p>Introduction to machine learning concepts and applications.</p>',
                        'order_index': 1,
                        'learning_objectives': 'Understand ML concepts\nLearn about algorithms\nExplore applications'
                    }
                ]
            }
            return sample_units.get(path_id, [])
        
        try:
            with self.pg_conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute("""
                    SELECT u.id, u.title, u.content, u.order_index, u.learning_objectives
                    FROM units u
                    WHERE u.learning_path_id = %s
                    ORDER BY u.order_index
                """, (path_id,))
                return cursor.fetchall()
        except Exception as e:
            logger.error(f"Error fetching units: {e}")
            return []
    
    def get_unit_mcqs(self, unit_id: int) -> List[Dict]:
        """Get MCQs for a specific unit"""
        if self.pg_conn is None:
            # Return sample MCQs for demo mode
            sample_mcqs = {
                1: [  # Introduction to Programming
                    {
                        'id': 1,
                        'question': 'What is the main purpose of programming?',
                        'options': ['To make computers look pretty', 'To create instructions for computers', 'To break computers', 'To make computers slower'],
                        'correct_answer': 1,
                        'explanation': 'Programming is fundamentally about creating instructions that tell computers how to perform tasks.'
                    }
                ],
                2: [  # Variables and Data Types
                    {
                        'id': 2,
                        'question': 'Which of the following is a valid variable name in Python?',
                        'options': ['2variable', 'variable-name', 'variable_name', 'variable name'],
                        'correct_answer': 2,
                        'explanation': 'Variable names must start with a letter or underscore and can contain letters, numbers, and underscores.'
                    }
                ],
                3: [  # Control Structures
                    {
                        'id': 3,
                        'question': 'What does a for loop do?',
                        'options': ['Runs forever', 'Repeats code a specific number of times', 'Only runs once', 'Never runs'],
                        'correct_answer': 1,
                        'explanation': 'For loops are used to repeat code a specific number of times or iterate over collections.'
                    }
                ]
            }
            return sample_mcqs.get(unit_id, [])
        
        try:
            with self.pg_conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute("""
                    SELECT id, question, options, correct_answer, explanation
                    FROM mcqs
                    WHERE unit_id = %s
                    ORDER BY id
                """, (unit_id,))
                return cursor.fetchall()
        except Exception as e:
            logger.error(f"Error fetching MCQs: {e}")
            return []
    
    def get_relevant_context(self, query: str, limit: int = 3) -> List[str]:
        """Retrieve relevant context from pgvector"""
        if self.vector_conn is None:
            # Return sample context for demo mode
            sample_context = [
                "Python is a high-level programming language known for its simplicity and readability.",
                "Variables in programming are containers that store data values for later use.",
                "Control structures like loops and conditionals control the flow of program execution."
            ]
            return sample_context[:limit]
        
        try:
            with self.vector_conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute("""
                    SELECT content, metadata
                    FROM wiki_embeddings
                    ORDER BY embedding <=> %s::vector
                    LIMIT %s
                """, (query, limit))
                results = cursor.fetchall()
                return [result['content'] for result in results]
        except Exception as e:
            logger.error(f"Error retrieving context: {e}")
            return []
    
    def generate_bedrock_response(self, prompt: str, context: List[str] = None) -> str:
        """Generate response using Bedrock LLM"""
        try:
            # Prepare context-enhanced prompt
            if context:
                context_text = "\n\n".join(context)
                enhanced_prompt = f"""
Context from documentation:
{context_text}

User Query: {prompt}

Please provide a helpful response based on the context above.
"""
            else:
                enhanced_prompt = prompt
            
            body = {
                "messages": [
                    {
                        "role": "user",
                        "content": enhanced_prompt
                    }
                ],
                "max_tokens": 500,
                "temperature": 0.7
            }
            
            response = bedrock_runtime.invoke_model(
                modelId='openai.gpt-oss-120b-1:0',
                body=json.dumps(body),
                contentType='application/json',
                accept='application/json'
            )
            
            response_body = json.loads(response['body'].read())
            return response_body['choices'][0]['message']['content']
        
        except Exception as e:
            logger.error(f"Bedrock API error: {e}")
            return "I apologize, but I'm having trouble generating a response right now."

# Initialize service
learning_service = LearningService()

@app.route('/')
def home():
    """Serve the main learning interface"""
    return render_template('index.html')

@app.route('/api/learning-paths', methods=['GET'])
def get_learning_paths():
    """API endpoint to get all learning paths"""
    paths = learning_service.get_learning_paths()
    return jsonify({
        'success': True,
        'data': paths
    })

@app.route('/api/learning-paths/<int:path_id>/units', methods=['GET'])
def get_path_units(path_id):
    """Get units for a specific learning path"""
    units = learning_service.get_learning_path_units(path_id)
    return jsonify({
        'success': True,
        'data': units
    })

@app.route('/api/units/<int:unit_id>/mcqs', methods=['GET'])
def get_unit_mcqs(unit_id):
    """Get MCQs for a specific unit"""
    mcqs = learning_service.get_unit_mcqs(unit_id)
    return jsonify({
        'success': True,
        'data': mcqs
    })

@app.route('/api/ask-learning-path', methods=['POST'])
def ask_learning_path():
    """Generate learning path recommendation using Bedrock"""
    data = request.get_json()
    user_query = data.get('query', '')
    
    if not user_query:
        return jsonify({
            'success': False,
            'error': 'Query is required'
        }), 400
    
    # Get relevant context
    context = learning_service.get_relevant_context(user_query)
    
    # Generate learning path recommendation
    prompt = f"""
Based on the user's request: "{user_query}"

Please recommend a structured learning path with the following format:
1. Suggested learning path title
2. Brief description
3. List of 3-5 main units/topics to cover
4. Estimated difficulty level (Beginner/Intermediate/Advanced)
5. Estimated duration

Make the recommendation specific and actionable.
"""
    
    response = learning_service.generate_bedrock_response(prompt, context)
    
    return jsonify({
        'success': True,
        'recommendation': response,
        'context_used': len(context) > 0
    })

@app.route('/api/mcq/feedback', methods=['POST'])
def get_mcq_feedback():
    """Provide feedback for MCQ answers using Bedrock"""
    data = request.get_json()
    question = data.get('question', '')
    user_answer = data.get('user_answer', '')
    correct_answer = data.get('correct_answer', '')
    explanation = data.get('explanation', '')
    
    if user_answer == correct_answer:
        return jsonify({
            'success': True,
            'is_correct': True,
            'feedback': "Correct! " + explanation
        })
    
    # Get context for wrong answer explanation
    context = learning_service.get_relevant_context(question)
    
    prompt = f"""
The user answered a question incorrectly. Please provide helpful feedback.

Question: {question}
User's Answer: {user_answer}
Correct Answer: {correct_answer}
Basic Explanation: {explanation}

Please provide:
1. Why the user's answer was incorrect
2. A clear explanation of the correct concept
3. Suggestions for what the user should study next
4. Any helpful tips to remember this concept

Be encouraging and educational in your response.
"""
    
    feedback = learning_service.generate_bedrock_response(prompt, context)
    
    return jsonify({
        'success': True,
        'is_correct': False,
        'feedback': feedback
    })

@app.route('/api/unit/completion', methods=['POST'])
def mark_unit_complete():
    """Mark a unit as completed for user progress tracking"""
    data = request.get_json()
    user_id = data.get('user_id', 'anonymous')
    unit_id = data.get('unit_id')
    score = data.get('score', 0)
    
    if learning_service.pg_conn is None:
        # Demo mode - just return success
        logger.info(f"Demo mode: Unit {unit_id} completed by {user_id} with score {score}")
        return jsonify({
            'success': True,
            'message': 'Unit marked as completed (demo mode)'
        })
    
    try:
        with learning_service.pg_conn.cursor() as cursor:
            cursor.execute("""
                INSERT INTO user_progress (user_id, unit_id, completed_at, score)
                VALUES (%s, %s, NOW(), %s)
                ON CONFLICT (user_id, unit_id) 
                DO UPDATE SET completed_at = NOW(), score = %s
            """, (user_id, unit_id, score, score))
            learning_service.pg_conn.commit()
        
        return jsonify({
            'success': True,
            'message': 'Unit marked as completed'
        })
    except Exception as e:
        logger.error(f"Error marking unit complete: {e}")
        return jsonify({
            'success': False,
            'error': 'Failed to update progress'
        }), 500

@app.route('/api/chat', methods=['POST'])
def chat_with_ai():
    """Chat with AI assistant about learning content"""
    data = request.get_json()
    user_message = data.get('message', '')
    context = data.get('context', {})
    
    if not user_message:
        return jsonify({
            'success': False,
            'error': 'Message is required'
        }), 400
    
    try:
        # Get relevant context from knowledge base
        relevant_context = learning_service.get_relevant_context(user_message, limit=3)
        
        # Build context-aware prompt
        prompt = build_chat_prompt(user_message, context, relevant_context)
        
        # Generate response using Bedrock
        response = learning_service.generate_bedrock_response(prompt, relevant_context)
        
        # Generate quick actions based on context and response
        quick_actions = generate_quick_actions(user_message, context, response)
        
        return jsonify({
            'success': True,
            'response': response,
            'quickActions': quick_actions,
            'context_used': len(relevant_context) > 0
        })
        
    except Exception as e:
        logger.error(f"Chat API error: {e}")
        return jsonify({
            'success': False,
            'error': 'Failed to generate response'
        }), 500

def build_chat_prompt(user_message, context, relevant_context):
    """Build a comprehensive prompt for the chat AI"""
    
    # Build context string
    context_info = []
    if context.get('currentPath'):
        context_info.append(f"Current learning path: {context['currentPath']}")
    if context.get('currentUnit'):
        context_info.append(f"Current unit: {context['currentUnit']}")
    if context.get('progress'):
        context_info.append(f"Learning progress: {context['progress']:.1f}%")
    
    context_string = "\n".join(context_info) if context_info else "No active learning session"
    
    # Build knowledge base context
    knowledge_context = "\n".join(relevant_context) if relevant_context else ""
    
    prompt = f"""You are an AI learning assistant helping students with their educational journey. 

LEARNING CONTEXT:
{context_string}

KNOWLEDGE BASE:
{knowledge_context}

USER QUESTION: {user_message}

Please provide a helpful, educational response that:
1. Directly addresses the user's question
2. Uses the learning context to provide personalized guidance
3. Incorporates relevant information from the knowledge base
4. Encourages continued learning and engagement
5. Is concise but comprehensive
6. Uses a friendly, supportive tone

If the question relates to the current learning material, provide specific explanations and examples.
If the user seems confused, offer clarification and suggest next steps.
If they're doing well, provide encouragement and additional insights.

Response:"""
    
    return prompt

def generate_quick_actions(user_message, context, response):
    """Generate contextual quick action buttons"""
    actions = []
    
    # Analyze message intent and context to suggest actions
    message_lower = user_message.lower()
    
    if any(word in message_lower for word in ['explain', 'what is', 'how does', 'why']):
        if context.get('currentUnit'):
            actions.append({
                'type': 'example',
                'text': 'Give me an example',
                'topic': context.get('currentUnit')
            })
    
    if any(word in message_lower for word in ['difficult', 'hard', 'confused', 'don\'t understand']):
        actions.extend([
            {
                'type': 'explain',
                'text': 'Explain in simpler terms',
                'topic': context.get('currentUnit', 'this topic')
            },
            {
                'type': 'example',
                'text': 'Show me an example',
                'topic': context.get('currentUnit', 'this concept')
            }
        ])
    
    if context.get('currentUnit') and context.get('progress', 0) < 100:
        actions.append({
            'type': 'next',
            'text': 'Continue to next unit',
            'topic': 'next'
        })
    
    # Add common helpful actions
    if len(actions) < 3:
        actions.extend([
            {
                'type': 'question',
                'text': 'Ask another question',
                'topic': 'general'
            },
            {
                'type': 'tips',
                'text': 'Give me study tips',
                'topic': 'learning'
            }
        ])
    
    return actions[:3]  # Limit to 3 actions

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
