#!/bin/bash

# Deploy PostgreSQL ECS Cluster for AI Learning Management System
# This script deploys the CloudFormation stack for PostgreSQL with pgvector

set -e

# Configuration
STACK_NAME="ai-learning-postgresql-ecs"
TEMPLATE_FILE="postgresql-ecs-cluster.yaml"
PARAMETERS_FILE="postgresql-ecs-parameters.json"
REGION="us-west-2"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Functions
print_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

check_aws_cli() {
    if ! command -v aws &> /dev/null; then
        print_error "AWS CLI not found. Please install AWS CLI first."
        exit 1
    fi
    
    if ! aws sts get-caller-identity &> /dev/null; then
        print_error "AWS credentials not configured. Please run 'aws configure' first."
        exit 1
    fi
    
    print_success "AWS CLI configured and authenticated"
}

validate_template() {
    print_info "Validating CloudFormation template..."
    aws cloudformation validate-template \
        --template-body file://$TEMPLATE_FILE \
        --region $REGION > /dev/null
    print_success "Template validation passed"
}

check_stack_exists() {
    aws cloudformation describe-stacks \
        --stack-name $STACK_NAME \
        --region $REGION &> /dev/null
}

deploy_stack() {
    if check_stack_exists; then
        print_info "Stack $STACK_NAME exists. Updating..."
        OPERATION="update-stack"
    else
        print_info "Stack $STACK_NAME does not exist. Creating..."
        OPERATION="create-stack"
    fi
    
    print_info "Deploying CloudFormation stack..."
    
    aws cloudformation $OPERATION \
        --stack-name $STACK_NAME \
        --template-body file://$TEMPLATE_FILE \
        --parameters file://$PARAMETERS_FILE \
        --capabilities CAPABILITY_NAMED_IAM \
        --region $REGION \
        --tags Key=Project,Value=ai-learning-system Key=Environment,Value=dev
    
    print_info "Waiting for stack operation to complete..."
    
    if [ "$OPERATION" = "create-stack" ]; then
        aws cloudformation wait stack-create-complete \
            --stack-name $STACK_NAME \
            --region $REGION
    else
        aws cloudformation wait stack-update-complete \
            --stack-name $STACK_NAME \
            --region $REGION
    fi
    
    print_success "Stack deployment completed successfully!"
}

get_outputs() {
    print_info "Retrieving stack outputs..."
    aws cloudformation describe-stacks \
        --stack-name $STACK_NAME \
        --region $REGION \
        --query 'Stacks[0].Outputs[*].[OutputKey,OutputValue]' \
        --output table
}

generate_env_file() {
    print_info "Generating .env file with database connection details..."
    
    # Get outputs
    ENDPOINT=$(aws cloudformation describe-stacks \
        --stack-name $STACK_NAME \
        --region $REGION \
        --query 'Stacks[0].Outputs[?OutputKey==`PostgreSQLEndpoint`].OutputValue' \
        --output text)
    
    PORT=$(aws cloudformation describe-stacks \
        --stack-name $STACK_NAME \
        --region $REGION \
        --query 'Stacks[0].Outputs[?OutputKey==`PostgreSQLPort`].OutputValue' \
        --output text)
    
    # Read password from parameters file
    PASSWORD=$(cat $PARAMETERS_FILE | jq -r '.[] | select(.ParameterKey=="PostgresPassword") | .ParameterValue')
    USER=$(cat $PARAMETERS_FILE | jq -r '.[] | select(.ParameterKey=="PostgresUser") | .ParameterValue')
    
    # Create .env file
    cat > .env << EOF
# Database Configuration (Generated from CloudFormation deployment)
POSTGRES_HOST=$ENDPOINT
POSTGRES_DB=curriculum_db
POSTGRES_USER=$USER
POSTGRES_PASSWORD=$PASSWORD
POSTGRES_PORT=$PORT

# Vector Database Configuration (Same host, different database)
VECTOR_HOST=$ENDPOINT
VECTOR_DB=context_db
VECTOR_USER=$USER
VECTOR_PASSWORD=$PASSWORD
VECTOR_PORT=$PORT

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

# Logging Configuration
LOG_LEVEL=INFO
LOG_FILE=app.log
EOF
    
    print_success ".env file created with database connection details"
    print_warning "Don't forget to update AWS credentials in the .env file"
}

setup_databases() {
    print_info "Setting up databases..."
    
    # Get connection details
    ENDPOINT=$(aws cloudformation describe-stacks \
        --stack-name $STACK_NAME \
        --region $REGION \
        --query 'Stacks[0].Outputs[?OutputKey==`PostgreSQLEndpoint`].OutputValue' \
        --output text)
    
    PORT=$(aws cloudformation describe-stacks \
        --stack-name $STACK_NAME \
        --region $REGION \
        --query 'Stacks[0].Outputs[?OutputKey==`PostgreSQLPort`].OutputValue' \
        --output text)
    
    PASSWORD=$(cat $PARAMETERS_FILE | jq -r '.[] | select(.ParameterKey=="PostgresPassword") | .ParameterValue')
    USER=$(cat $PARAMETERS_FILE | jq -r '.[] | select(.ParameterKey=="PostgresUser") | .ParameterValue')
    
    print_info "Database setup instructions:"
    echo "1. Wait for the ECS service to be healthy (may take 5-10 minutes)"
    echo "2. Test connection:"
    echo "   psql -h $ENDPOINT -p $PORT -U $USER -d curriculum_db"
    echo "3. Create the vector database:"
    echo "   CREATE DATABASE context_db;"
    echo "   \\c context_db"
    echo "   CREATE EXTENSION vector;"
    echo "4. Set up curriculum database:"
    echo "   \\c curriculum_db"
    echo "   \\i database_setup.sql"
}

main() {
    print_info "Starting PostgreSQL ECS deployment for AI Learning Management System"
    
    # Check prerequisites
    check_aws_cli
    
    # Validate template
    validate_template
    
    # Deploy stack
    deploy_stack
    
    # Get outputs
    get_outputs
    
    # Generate .env file
    generate_env_file
    
    # Show setup instructions
    setup_databases
    
    print_success "Deployment completed successfully!"
    print_info "Next steps:"
    echo "1. Wait for ECS service to become healthy"
    echo "2. Update .env file with your AWS credentials"
    echo "3. Run database setup scripts"
    echo "4. Test your learning management system"
}

# Parse command line arguments
case "${1:-deploy}" in
    deploy)
        main
        ;;
    delete)
        print_warning "Deleting stack $STACK_NAME..."
        aws cloudformation delete-stack \
            --stack-name $STACK_NAME \
            --region $REGION
        print_info "Waiting for stack deletion to complete..."
        aws cloudformation wait stack-delete-complete \
            --stack-name $STACK_NAME \
            --region $REGION
        print_success "Stack deleted successfully!"
        ;;
    outputs)
        get_outputs
        ;;
    *)
        echo "Usage: $0 [deploy|delete|outputs]"
        echo "  deploy  - Deploy the infrastructure (default)"
        echo "  delete  - Delete the infrastructure"
        echo "  outputs - Show stack outputs"
        exit 1
        ;;
esac
