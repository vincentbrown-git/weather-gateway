provider "aws" {
  region = var.aws_region
}

# Look up which AZs (Availability Zones) are available in the region
data "aws_availability_zones" "available" {
  state = "available"
}

locals {
  # Use the first 2 AZs for our subnets
  azs = slice(data.aws_availability_zones.available.names, 0, 2)

  tags = {
    Project     = "messages-api"
    ManagedBy   = "terraform"
    Environment = "learning"
  }
}

############################
# VPC (Virtual Private Cloud)
############################
module "vpc" {
  source  = "terraform-aws-modules/vpc/aws"
  version = "~> 5.0"

  name = "${var.cluster_name}-vpc"
  cidr = "10.0.0.0/16"

  azs             = local.azs
  private_subnets = ["10.0.1.0/24", "10.0.2.0/24"]
  public_subnets  = ["10.0.101.0/24", "10.0.102.0/24"]

  enable_nat_gateway   = true
  single_nat_gateway   = true   # one shared NAT (cheaper, fine for learning)
  enable_dns_hostnames = true

  # Tags EKS needs to know which subnets to use for load balancers
  public_subnet_tags = {
    "kubernetes.io/role/elb" = 1
  }

  private_subnet_tags = {
    "kubernetes.io/role/internal-elb" = 1
  }

  tags = local.tags
}

############################
# EKS (Elastic Kubernetes Service) cluster
############################
module "eks" {
  source  = "terraform-aws-modules/eks/aws"
  version = "~> 20.0"

  cluster_name    = var.cluster_name
  cluster_version = var.cluster_version

  # Make the API endpoint reachable from your Mac (for kubectl)
  cluster_endpoint_public_access = true

  # Grant your IAM user (the one that runs terraform) admin access to the cluster
  enable_cluster_creator_admin_permissions = true

  vpc_id     = module.vpc.vpc_id
  subnet_ids = module.vpc.private_subnets

  # Managed node group - the EC2 worker nodes that run pods
  eks_managed_node_groups = {
    main = {
      desired_size = var.node_desired_size
      min_size     = var.node_min_size
      max_size     = var.node_max_size

      instance_types = var.node_instance_types
    }
  }

  tags = local.tags
}