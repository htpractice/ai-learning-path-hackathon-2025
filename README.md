# 🎓 AI Learning Management System

A comprehensive learning management system that integrates AWS Bedrock AI with Confluence documentation to provide personalized learning experiences.

## ✨ Features

- **🤖 AI Chat Assistant** - Interactive chatbot for real-time learning support and Q&A
- **AI-Powered Learning Recommendations** - Get personalized learning paths using AWS Bedrock
- **Interactive Unit Progression** - Step-by-step learning with knowledge checks
- **MCQ Assessment System** - Intelligent feedback for wrong answers using LLM
- **Context-Aware Learning** - Leverages pgvector for relevant documentation context
- **Progress Tracking** - Monitor learning progress with detailed analytics
- **Responsive UI** - Modern, mobile-friendly interface built with Bootstrap

## 🏗 Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Frontend UI   │    │   Flask Backend  │    │  AWS Bedrock    │
│   (Bootstrap)   │◄──►│                  │◄──►│   (OpenAI)      │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                              │                         
                              ▼                         
                    ┌──────────────────┐    ┌─────────────────┐
                    │   PostgreSQL     │    │    pgvector     │
                    │  (Curriculum)    │    │   (Context)     │
                    └──────────────────┘    └─────────────────┘
```

## 🚀 Quick Start

### Option 1: AWS ECS Deployment (Recommended for Production)

#### Prerequisites
- Python 3.8+
- AWS CLI configured with appropriate permissions
- AWS Account with Bedrock access
- `jq` command-line JSON processor

#### Deploy Infrastructure
```bash
# 1. Clone and setup
git clone <your-repo-url>
cd hackathone_project_2025

# 2. Deploy PostgreSQL ECS cluster
./deploy-infrastructure.sh deploy

# 3. Wait for deployment (10-15 minutes)
# The script will generate a .env file automatically

# 4. Setup application
source hackathon/bin/activate
pip install -r requirements.txt

# 5. Test database connectivity
python test-database-connection.py

# 6. Run the application
python app.py
```

Visit `http://localhost:5000` to access the learning system!

### Option 2: Local Development Setup

#### Prerequisites
- Python 3.8+
- PostgreSQL with pgvector extension (local install)
- AWS Account with Bedrock access

#### Installation
1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd hackathone_project_2025
   ```

2. **Run the setup script**
   ```bash
   python setup.py
   ```

3. **Activate virtual environment**
   ```bash
   source hackathon/bin/activate
   ```

4. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

5. **Configure environment variables**
   ```bash
   cp env_template.txt .env
   # Edit .env with your actual configuration
   ```

6. **Set up local databases**
   ```bash
   # Create databases
   createdb curriculum_db
   createdb context_db
   
   # Run setup script
   psql -d curriculum_db -f database_setup.sql
   psql -d context_db -c "CREATE EXTENSION vector;"
   ```

7. **Test Bedrock connection**
   ```bash
   python test_bedrock_api.py
   ```

8. **Run the application**
   ```bash
   python app.py
   ```

Visit `http://localhost:5000` to access the learning system!

## 📁 Project Structure

```
hackathone_project_2025/
├── 📱 Application
│   ├── app.py                           # Main Flask application
│   ├── test_bedrock_api.py              # Bedrock API testing
│   ├── templates/index.html             # Main learning interface
│   ├── static/css/style.css             # Custom styling
│   └── static/js/app.js                 # Frontend JavaScript
├── 🏗️ Infrastructure (AWS ECS)
│   ├── postgresql-ecs-cluster.yaml     # CloudFormation template
│   ├── postgresql-ecs-parameters.json  # Deployment parameters
│   ├── deploy-infrastructure.sh        # Deployment script
│   ├── test-database-connection.py     # Database connectivity test
│   └── INFRASTRUCTURE.md               # Infrastructure documentation
├── 🛠️ Setup & Configuration
│   ├── requirements.txt                 # Python dependencies
│   ├── database_setup.sql              # Database schema + sample data
│   ├── env_template.txt                # Environment variables template
│   ├── setup.py                        # Automated setup script
│   └── README.md                       # This file
└── 🐍 Environment
    └── hackathon/                       # Virtual environment
```

## 🔧 Configuration

### Environment Variables

Copy `env_template.txt` to `.env` and configure:

```env
# Database Configuration
POSTGRES_HOST=localhost
POSTGRES_DB=curriculum_db
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your_password

# Vector Database
VECTOR_HOST=localhost
VECTOR_DB=context_db
VECTOR_USER=postgres
VECTOR_PASSWORD=your_password

# AWS Bedrock
AWS_ACCESS_KEY_ID=your_aws_key
AWS_SECRET_ACCESS_KEY=your_aws_secret
AWS_DEFAULT_REGION=us-west-2
BEDROCK_MODEL_ID=openai.gpt-oss-120b-1:0
```

### Database Setup

The system uses two PostgreSQL databases:

1. **curriculum_db** - Stores learning paths, units, MCQs, and progress
2. **context_db** - Stores wiki embeddings using pgvector for context retrieval

**Option 1: AWS ECS (Automatic)**
```bash
# Deploy infrastructure and get .env automatically
./deploy-infrastructure.sh deploy
```

**Option 2: Local PostgreSQL**
```bash
psql -d curriculum_db -f database_setup.sql
```

## 🎯 Usage

### For Learners

1. **🤖 Use AI Chat Assistant**
   - Click the chat icon in the bottom-right corner
   - Ask questions about any learning topic
   - Get context-aware responses based on your current progress
   - Use quick action buttons for common tasks
   - Get study tips and explanations

2. **Ask for Learning Path**
   - Enter what you want to learn in the search box
   - Get AI-powered recommendations based on your query

3. **Select Learning Path**
   - Choose from available learning paths
   - View difficulty level and estimated duration

4. **Progress Through Units**
   - Complete units one by one
   - Read content and objectives
   - Answer MCQ questions
   - Use the chat assistant for help with difficult concepts

5. **Get Feedback**
   - Receive intelligent feedback for wrong answers
   - Learn from context-aware explanations
   - Ask the chat assistant for clarification

6. **Track Progress**
   - Monitor completion percentage
   - View scores and achievements

### For Administrators

The system includes sample learning paths and content. To add your own:

1. **Add Learning Paths**
   ```sql
   INSERT INTO learning_paths (title, description, difficulty_level, estimated_duration)
   VALUES ('Your Path', 'Description', 'Beginner', '4 weeks');
   ```

2. **Add Units**
   ```sql
   INSERT INTO units (learning_path_id, title, content, learning_objectives, order_index)
   VALUES (1, 'Unit Title', '<h4>Content</h4><p>HTML content...</p>', 'Objective 1\nObjective 2', 1);
   ```

3. **Add MCQs**
   ```sql
   INSERT INTO mcqs (unit_id, question, options, correct_answer, explanation)
   VALUES (1, 'Question?', '["Option A", "Option B", "Option C"]', 1, 'Explanation');
   ```

## 🔌 API Endpoints

### Learning Paths
- `GET /api/learning-paths` - Get all learning paths
- `GET /api/learning-paths/<id>/units` - Get units for a path

### Learning Content
- `GET /api/units/<id>/mcqs` - Get MCQs for a unit
- `POST /api/unit/completion` - Mark unit as completed

### AI Integration
- `POST /api/ask-learning-path` - Get AI learning recommendations
- `POST /api/mcq/feedback` - Get AI feedback for MCQ answers

## 🧪 Testing

### Test Bedrock Connection
```bash
python test_bedrock_api.py
```

### Test Database Connection
```bash
python -c "
import psycopg2
conn = psycopg2.connect(host='localhost', database='curriculum_db', user='postgres')
print('Database connection successful!')
conn.close()
"
```

### Manual Testing
1. Start the application: `python app.py`
2. Open browser to `http://localhost:5000`
3. Test the learning flow:
   - Ask for a learning path
   - Select a path
   - Complete a unit
   - Answer MCQs
   - Check feedback

## 🚀 Deployment

### AWS ECS Production Deployment
```bash
# Deploy infrastructure
./deploy-infrastructure.sh deploy

# Monitor deployment
aws ecs describe-services --cluster ai-learning-system-dev-cluster \
  --services ai-learning-system-dev-postgresql

# View logs
aws logs tail /ecs/ai-learning-system-dev-postgresql --follow
```

### Local Development
```bash
python app.py
```

### Production with Gunicorn (Local)
```bash
gunicorn -w 4 -b 0.0.0.0:8000 app:app
```

### Infrastructure Management
```bash
# Get infrastructure status
./deploy-infrastructure.sh outputs

# Test database connectivity
python test-database-connection.py

# Clean up infrastructure
./deploy-infrastructure.sh delete
```

### Docker (Optional)
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:8000", "app:app"]
```

### 💰 AWS Costs (Estimated)
| Component | Monthly Cost (us-west-2) |
|-----------|-------------------------|
| ECS Fargate (1 vCPU, 2GB) | ~$30 |
| EFS Storage (10GB) | ~$3 |
| Network Load Balancer | ~$16 |
| NAT Gateway (2 AZs) | ~$45 |
| **Total** | **~$94/month** |

*For development, you can reduce costs by stopping the ECS service when not in use.*

## 🐛 Troubleshooting

### Common Issues

1. **Bedrock API Errors**
   - Check AWS credentials are configured
   - Verify Bedrock model access in your region
   - Ensure token hasn't expired

2. **Database Connection Errors**
   - Verify PostgreSQL is running
   - Check database credentials in .env
   - Ensure databases exist

3. **pgvector Issues**
   - Install pgvector extension: `CREATE EXTENSION vector;`
   - Check vector dimension matches (1536 for OpenAI)

4. **Import Errors**
   - Activate virtual environment
   - Install requirements: `pip install -r requirements.txt`

### Debugging

Enable debug mode in `.env`:
```env
FLASK_DEBUG=True
LOG_LEVEL=DEBUG
```

Check application logs for detailed error information.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- AWS Bedrock for AI capabilities
- Flask framework for web development
- Bootstrap for responsive UI
- pgvector for similarity search
- PostgreSQL for data storage

## 📞 Support

For questions or issues:
1. Check the troubleshooting section
2. Search existing issues
3. Create a new issue with detailed information

---

**Happy Learning! 🎓✨**
