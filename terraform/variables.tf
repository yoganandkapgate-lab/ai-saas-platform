variable "aws_region" {
  description = "AWS region"
  type        = string
  default     = "ap-south-1"  # Mumbai — lowest latency for India
}

variable "project_name" {
  description = "Project name prefix for all resources"
  type        = string
  default     = "bot-factory"
}

variable "environment" {
  description = "Deployment environment"
  type        = string
  default     = "prod"
}

variable "n8n_admin_password" {
  description = "n8n admin UI password — set via TF_VAR_n8n_admin_password"
  type        = string
  sensitive   = true
}

variable "ec2_instance_type" {
  description = "EC2 instance type (ARM-based for cost savings)"
  type        = string
  default     = "t4g.small"
}

variable "db_instance_class" {
  description = "RDS instance class"
  type        = string
  default     = "db.t4g.micro"
}

variable "db_name" {
  description = "PostgreSQL database name"
  type        = string
  default     = "bot_factory"
}

variable "db_username" {
  description = "PostgreSQL master username"
  type        = string
  default     = "botfactory"
  sensitive   = true
}

variable "db_password" {
  description = "PostgreSQL master password — set via TF_VAR_db_password env var"
  type        = string
  sensitive   = true
}

variable "redis_node_type" {
  description = "ElastiCache node type"
  type        = string
  default     = "cache.t4g.micro"
}

variable "s3_bucket_name" {
  description = "S3 bucket for backups and static assets"
  type        = string
  default     = "bot-factory-backups"
}

variable "claude_api_key" {
  description = "Anthropic Claude API key — set via TF_VAR_claude_api_key"
  type        = string
  sensitive   = true
}

variable "jwt_secret" {
  description = "JWT signing secret (min 32 chars) — set via TF_VAR_jwt_secret"
  type        = string
  sensitive   = true
}

variable "meta_whatsapp_token" {
  description = "Meta WhatsApp Business API token"
  type        = string
  sensitive   = true
  default     = ""
}

variable "razorpay_key_id" {
  description = "Razorpay Key ID"
  type        = string
  sensitive   = true
  default     = ""
}

variable "razorpay_key_secret" {
  description = "Razorpay Key Secret"
  type        = string
  sensitive   = true
  default     = ""
}

variable "sentry_dsn" {
  description = "Sentry DSN for error tracking"
  type        = string
  default     = ""
}

variable "alert_email" {
  description = "Email for bot error alerts"
  type        = string
  default     = ""
}

variable "ssh_public_key" {
  description = "SSH public key for EC2 access"
  type        = string
  default     = ""
}
