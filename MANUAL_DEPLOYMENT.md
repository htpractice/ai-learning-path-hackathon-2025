# 🚀 Manual CloudFormation Deployment Guide

## Files You Need

✅ **CloudFormation Template**: `postgresql-ecs-cluster.yaml` (Already created)
✅ **Parameters Reference**: `postgresql-ecs-parameters.json` (Already created)

## Step-by-Step Manual Deployment

### 1. Open AWS CloudFormation Console

1. Go to [AWS CloudFormation Console](https://console.aws.amazon.com/cloudformation/)
2. Make sure you're in the correct region (recommended: `us-west-2`)
3. Click **"Create stack"** → **"With new resources (standard)"**

### 2. Upload Template

1. Select **"Upload a template file"**
2. Click **"Choose file"** and select: `postgresql-ecs-cluster.yaml`
3. Click **"Next"**

### 3. Configure Stack Parameters

**Stack name**: `ai-learning-postgresql-ecs`

**Parameters to configure**:

| Parameter | Value | Description |
|-----------|-------|-------------|
| ProjectName | `ai-learning-system` | Project identifier |
| Environment | `dev` | Environment name |
| PostgresUser | `postgres` | Database username |
| PostgresPassword | `YourSecurePassword123!` | **⚠️ Change this!** |
| PostgresPort | `5432` | Database port |
| TaskCpu | `1024` | CPU units (1024 = 1 vCPU) |
| TaskMemory | `2048` | Memory in MB |
| VpcCIDR | `10.0.0.0/16` | VPC IP range |
| PublicSubnet1CIDR | `10.0.1.0/24` | Public subnet 1 |
| PublicSubnet2CIDR | `10.0.2.0/24` | Public subnet 2 |
| PrivateSubnet1CIDR | `10.0.3.0/24` | Private subnet 1 |
| PrivateSubnet2CIDR | `10.0.4.0/24` | Private subnet 2 |

**⚠️ IMPORTANT**: Change the `PostgresPassword` to a secure password!

4. Click **"Next"**

### 4. Configure Stack Options

1. **Tags** (optional but recommended):
   - Key: `Project`, Value: `ai-learning-system`
   - Key: `Environment`, Value: `dev`

2. **Permissions**: 
   - Leave as default (uses your current IAM permissions)

3. **Stack failure options**:
   - Select "Roll back all stack resources"

4. Click **"Next"**

### 5. Review and Deploy

1. **Review all parameters** carefully
2. **Capabilities**: Check the box:
   - ☑️ "I acknowledge that AWS CloudFormation might create IAM resources with custom names"
3. Click **"Submit"**

### 6. Monitor Deployment

**Deployment takes 10-15 minutes**

1. Watch the **Events** tab for progress
2. Status will show:
   - 🟡 `CREATE_IN_PROGRESS` (deploying)
   - 🟢 `CREATE_COMPLETE` (success)
   - 🔴 `CREATE_FAILED` (error - check events)

### 7. Get Connection Details

Once `CREATE_COMPLETE`:

1. Go to **Outputs** tab
2. Note these important values:
   - `PostgreSQLEndpoint`: Your database hostname
   - `PostgreSQLPort`: Database port (5432)
   - `ConnectionString`: Full connection string

## After Deployment

### 1. Create .env File

Create a `.env` file with your connection details:

```env
# Database Configuration
POSTGRES_HOST=<PostgreSQLEndpoint from outputs>
POSTGRES_DB=curriculum_db
POSTGRES_USER=postgres
POSTGRES_PASSWORD=<your-password>
POSTGRES_PORT=5432

# Vector Database Configuration
VECTOR_HOST=<PostgreSQLEndpoint from outputs>
VECTOR_DB=context_db
VECTOR_USER=postgres
VECTOR_PASSWORD=<your-password>
VECTOR_PORT=5432

# AWS Configuration for Bedrock
AWS_DEFAULT_REGION=us-west-2
AWS_ACCESS_KEY_ID=your_aws_access_key_here
AWS_SECRET_ACCESS_KEY=your_aws_secret_key_here

# Bedrock Model Configuration
BEDROCK_MODEL_ID=openai.gpt-oss-120b-1:0
BEDROCK_REGION=us-west-2

# Flask Configuration
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=your_secret_key_for_flask_sessions
```

### 2. Wait for ECS Service

**Important**: The ECS service takes 5-10 minutes to become healthy after the CloudFormation stack completes.

Check ECS service status:
1. Go to [ECS Console](https://console.aws.amazon.com/ecs/)
2. Select cluster: `ai-learning-system-dev-cluster`
3. Select service: `ai-learning-system-dev-postgresql`
4. Wait for **Running count: 1** and **Health status: Healthy**

### 3. Test Database Connection

```bash
# Install psql client (if not installed)
# macOS: brew install postgresql
# Ubuntu: sudo apt-get install postgresql-client

# Test connection
psql -h <PostgreSQLEndpoint> -p 5432 -U postgres -d curriculum_db
```

### 4. Set Up Databases

```sql
-- 1. Create vector database
CREATE DATABASE context_db;

-- 2. Connect to vector database and enable extension
\c context_db
CREATE EXTENSION vector;

-- 3. Connect to curriculum database and run setup
\c curriculum_db
\i database_setup.sql
```

### 5. Test Your Application

```bash
# Install dependencies
pip install -r requirements.txt

# Test database connectivity
python test-database-connection.py

# Run the application
python app.py
```

Visit `http://localhost:5000` to access your learning system!

## Troubleshooting

### Common Issues

#### 1. Stack Creation Failed
- **Check Events tab** for specific error messages
- **Common causes**: 
  - Insufficient IAM permissions
  - Resource limits in your AWS account
  - Invalid parameter values

#### 2. ECS Service Not Starting
- **Wait longer**: ECS tasks can take 5-10 minutes to become healthy
- **Check ECS Console**: Look for task definition errors
- **Check CloudWatch Logs**: `/ecs/ai-learning-system-dev-postgresql`

#### 3. Database Connection Refused
- **Wait for ECS service**: Must show "Running" and "Healthy"
- **Check security groups**: May need to adjust if connecting from specific IPs
- **Verify endpoint**: Use exact endpoint from CloudFormation outputs

#### 4. Can't Connect to Database
```bash
# Test network connectivity
telnet <PostgreSQLEndpoint> 5432

# Check if ECS task is running
aws ecs list-tasks --cluster ai-learning-system-dev-cluster
```

### Getting Help

1. **CloudFormation Events**: Check for specific error messages
2. **ECS Service Events**: Look for deployment issues
3. **CloudWatch Logs**: Check container logs
4. **AWS Support**: For AWS-specific issues

## Cost Management

### Development Cost Saving
- **Stop ECS service** when not in use:
  ```bash
  aws ecs update-service \
    --cluster ai-learning-system-dev-cluster \
    --service ai-learning-system-dev-postgresql \
    --desired-count 0
  ```

### Clean Up
To delete everything and stop charges:
1. Go to CloudFormation console
2. Select stack: `ai-learning-postgresql-ecs`
3. Click **Delete**
4. Confirm deletion

⚠️ **Warning**: This will permanently delete all data!

## Next Steps

1. ✅ Deploy CloudFormation stack
2. ✅ Wait for ECS service to be healthy
3. ✅ Test database connectivity
4. ✅ Set up databases with sample data
5. ✅ Configure your learning application
6. ✅ Test the complete system

Your PostgreSQL infrastructure will be ready to power your AI Learning Management System! 🎉
