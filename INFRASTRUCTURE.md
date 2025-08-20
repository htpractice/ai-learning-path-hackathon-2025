# 🏗️ PostgreSQL ECS Infrastructure for AI Learning Management System

This guide helps you deploy a production-ready PostgreSQL cluster on AWS ECS with pgvector support for your AI learning management system.

## 🎯 Architecture Overview

```
┌─────────────────────┐    ┌─────────────────────┐    ┌─────────────────────┐
│   Internet Gateway  │    │   Network Load      │    │   ECS Fargate       │
│                     │◄──►│   Balancer          │◄──►│   PostgreSQL        │
│   (Public Access)   │    │   (TCP/5432)        │    │   + pgvector        │
└─────────────────────┘    └─────────────────────┘    └─────────────────────┘
                                     │                          │
┌─────────────────────┐    ┌─────────────────────┐    ┌─────────────────────┐
│   VPC with          │    │   Private Subnets   │    │   EFS Storage       │
│   2 Availability    │◄──►│   (Multi-AZ)        │◄──►│   (Persistent Data) │
│   Zones             │    │                     │    │                     │
└─────────────────────┘    └─────────────────────┘    └─────────────────────┘
```

## 📦 What Gets Deployed

### Core Infrastructure
- **VPC** with public and private subnets across 2 AZs
- **NAT Gateways** for secure outbound internet access
- **Security Groups** with least-privilege access
- **Application Load Balancer** for database access

### Container Platform
- **ECS Fargate Cluster** for serverless container hosting
- **PostgreSQL with pgvector** container (ankane/pgvector:v0.5.1)
- **EFS** for persistent database storage
- **CloudWatch** for logging and monitoring

### Security & Access
- **IAM Roles** with minimal required permissions
- **Secrets Manager** for credential storage
- **Encrypted EFS** for data at rest
- **VPC isolation** for network security

## 🚀 Quick Deploy

### Prerequisites
- AWS CLI installed and configured
- `jq` command-line JSON processor
- Appropriate AWS permissions for the resources

### 1. Deploy Infrastructure
```bash
# Make sure you're in the project directory
cd /path/to/hackathone_project_2025

# Edit parameters if needed
vim postgresql-ecs-parameters.json

# Deploy the stack
./deploy-infrastructure.sh deploy
```

### 2. Wait for Deployment
The deployment takes approximately **10-15 minutes**. The script will:
- ✅ Validate the CloudFormation template
- ✅ Create/update the infrastructure stack
- ✅ Generate a `.env` file with connection details
- ✅ Provide setup instructions

### 3. Verify Deployment
```bash
# Check stack outputs
./deploy-infrastructure.sh outputs

# Check ECS service status
aws ecs describe-services \
  --cluster ai-learning-system-dev-cluster \
  --services ai-learning-system-dev-postgresql \
  --region us-west-2
```

## 🔧 Configuration

### Parameters File
Edit `postgresql-ecs-parameters.json` to customize your deployment:

```json
{
  "ParameterKey": "ProjectName",
  "ParameterValue": "ai-learning-system"
},
{
  "ParameterKey": "Environment", 
  "ParameterValue": "dev"
},
{
  "ParameterKey": "PostgresPassword",
  "ParameterValue": "YourSecurePassword123!"
},
{
  "ParameterKey": "TaskCpu",
  "ParameterValue": "1024"
},
{
  "ParameterKey": "TaskMemory", 
  "ParameterValue": "2048"
}
```

### Key Parameters

| Parameter | Description | Default | Options |
|-----------|-------------|---------|---------|
| `PostgresPassword` | Database password | `ChangeMe123!` | 8-128 characters |
| `TaskCpu` | CPU units (1024 = 1 vCPU) | `1024` | 256, 512, 1024, 2048, 4096 |
| `TaskMemory` | Memory in MB | `2048` | 512-8192 |
| `Environment` | Environment name | `dev` | dev, staging, prod |

## 🗄️ Database Setup

### 1. Connect to PostgreSQL
Once deployed, connect using the endpoint from stack outputs:

```bash
# Get connection details
ENDPOINT=$(aws cloudformation describe-stacks \
  --stack-name ai-learning-postgresql-ecs \
  --query 'Stacks[0].Outputs[?OutputKey==`PostgreSQLEndpoint`].OutputValue' \
  --output text)

# Connect to database
psql -h $ENDPOINT -p 5432 -U postgres -d curriculum_db
```

### 2. Set Up Vector Database
```sql
-- Create the context database for embeddings
CREATE DATABASE context_db;

-- Connect to context database
\c context_db

-- Enable pgvector extension
CREATE EXTENSION vector;

-- Verify extension
SELECT * FROM pg_extension WHERE extname = 'vector';
```

### 3. Set Up Curriculum Database
```sql
-- Connect to curriculum database
\c curriculum_db

-- Run the setup script
\i database_setup.sql

-- Verify tables
\dt
```

### 4. Test the Setup
```sql
-- Test basic functionality
SELECT version();

-- Test pgvector (in context_db)
\c context_db
SELECT '[1,2,3]'::vector;

-- Test sample data (in curriculum_db)
\c curriculum_db
SELECT COUNT(*) FROM learning_paths;
```

## 🔍 Monitoring & Troubleshooting

### Check ECS Service Health
```bash
# View service status
aws ecs describe-services \
  --cluster ai-learning-system-dev-cluster \
  --services ai-learning-system-dev-postgresql

# View task definition
aws ecs describe-task-definition \
  --task-definition ai-learning-system-dev-postgresql

# View running tasks
aws ecs list-tasks \
  --cluster ai-learning-system-dev-cluster \
  --service-name ai-learning-system-dev-postgresql
```

### View Logs
```bash
# Stream PostgreSQL logs
aws logs tail /ecs/ai-learning-system-dev-postgresql \
  --follow \
  --region us-west-2
```

### Common Issues

#### 1. ECS Service Not Starting
- **Check task definition**: Verify CPU/memory allocation
- **Check security groups**: Ensure proper networking
- **Check logs**: Look for container startup errors

#### 2. Database Connection Issues
- **Network connectivity**: Verify security groups allow port 5432
- **Load balancer health**: Check target group health
- **EFS mounting**: Verify EFS mount targets are healthy

#### 3. Persistent Data Issues
- **EFS permissions**: Check task role has EFS access
- **Mount paths**: Verify container mount points
- **File system**: Check EFS file system status

## 💰 Cost Optimization

### Development Environment
- **Fargate Spot**: Use Fargate Spot for cost savings
- **Right-sizing**: Start with smaller CPU/memory and scale up
- **Scheduled scaling**: Stop non-critical environments overnight

### Production Environment
- **Reserved capacity**: Use Fargate reserved capacity
- **Multi-AZ**: Keep high availability for production
- **Monitoring**: Set up CloudWatch alarms for cost tracking

### Estimated Costs (us-west-2)
| Component | Monthly Cost |
|-----------|--------------|
| Fargate (1 vCPU, 2GB) | ~$30 |
| EFS Storage (10GB) | ~$3 |
| Network Load Balancer | ~$16 |
| NAT Gateway (2) | ~$45 |
| **Total** | **~$94/month** |

## 🔒 Security Best Practices

### Network Security
- ✅ Private subnets for database containers
- ✅ Security groups with minimal access
- ✅ VPC isolation from internet

### Data Security
- ✅ EFS encryption at rest
- ✅ Secrets Manager for credentials
- ✅ IAM roles with least privilege

### Access Control
- ✅ Database authentication
- ✅ Network-level access control
- ✅ CloudTrail logging for audit

## 📝 Maintenance

### Backup Strategy
```bash
# Manual backup
pg_dump -h $ENDPOINT -U postgres curriculum_db > backup.sql

# Automated backups (add to crontab)
0 2 * * * pg_dump -h $ENDPOINT -U postgres curriculum_db > backup_$(date +\%Y\%m\%d).sql
```

### Updates
```bash
# Update stack with new parameters
./deploy-infrastructure.sh deploy

# Force new deployment (rolling update)
aws ecs update-service \
  --cluster ai-learning-system-dev-cluster \
  --service ai-learning-system-dev-postgresql \
  --force-new-deployment
```

### Monitoring
- **CloudWatch Metrics**: CPU, Memory, Network utilization
- **Database Metrics**: Connection count, query performance
- **Application Metrics**: Error rates, response times

## 🗑️ Cleanup

### Delete Infrastructure
```bash
# Delete the entire stack
./deploy-infrastructure.sh delete

# This will remove:
# - ECS cluster and services
# - Load balancer and target groups
# - VPC and networking components
# - EFS file system (and all data!)
# - IAM roles and policies
```

⚠️ **Warning**: This will permanently delete all data stored in the databases!

## 🆘 Support

### Getting Help
1. **Check CloudFormation Events**: Look for specific error messages
2. **Review ECS Service Events**: Check for deployment issues
3. **Examine CloudWatch Logs**: Look for application errors
4. **Test Connectivity**: Verify network and security group settings

### Useful Commands
```bash
# Get stack status
aws cloudformation describe-stacks --stack-name ai-learning-postgresql-ecs

# Get service status
aws ecs describe-services --cluster ai-learning-system-dev-cluster --services ai-learning-system-dev-postgresql

# Get task logs
aws logs tail /ecs/ai-learning-system-dev-postgresql --follow

# Test database connection
psql -h $ENDPOINT -p 5432 -U postgres -c "SELECT version();"
```

---

## 🎉 Next Steps

After successful deployment:

1. ✅ **Update Application**: Use the generated `.env` file in your learning app
2. ✅ **Import Data**: Load your existing curriculum and wiki embeddings
3. ✅ **Test Integration**: Verify Bedrock API + database integration
4. ✅ **Monitor Performance**: Set up CloudWatch dashboards
5. ✅ **Plan Scaling**: Configure auto-scaling based on usage

Your PostgreSQL infrastructure is now ready to power your AI Learning Management System! 🚀
