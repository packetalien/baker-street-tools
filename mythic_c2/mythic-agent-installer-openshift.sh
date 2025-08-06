#!/bin/bash

# Baker Street Labs - Mythic C2 Agent Installer for OpenShift
# Addresses issues from mythic_setup.sh with proper OpenShift integration

set -euo pipefail

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to log messages with timestamps
log() {
    echo -e "${BLUE}[$(date '+%Y-%m-%d %H:%M:%S')]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[$(date '+%Y-%m-%d %H:%M:%S')] SUCCESS:${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[$(date '+%Y-%m-%d %H:%M:%S')] WARNING:${NC} $1"
}

log_error() {
    echo -e "${RED}[$(date '+%Y-%m-%d %H:%M:%S')] ERROR:${NC} $1"
}

# Function to check if a command was successful
check_success() {
    if [ $? -ne 0 ]; then
        log_error "Last command failed. Exiting script."
        exit 1
    fi
}

# Function to validate OpenShift CLI
validate_openshift_cli() {
    log "Validating OpenShift CLI installation..."
    
    if ! command -v oc &> /dev/null; then
        log_error "OpenShift CLI (oc) is not installed or not in PATH"
        log "Please install OpenShift CLI: https://docs.openshift.com/container-platform/latest/cli_reference/openshift_cli/getting-started-cli.html"
        exit 1
    fi
    
    log_success "OpenShift CLI found"
}

# Function to check OpenShift authentication
check_openshift_auth() {
    log "Checking OpenShift authentication..."
    
    if ! oc whoami &> /dev/null; then
        log_error "Not authenticated to OpenShift cluster"
        log "Please run: oc login <cluster-url>"
        exit 1
    fi
    
    log_success "Authenticated to OpenShift cluster as: $(oc whoami)"
}

# Function to validate namespace exists
validate_namespace() {
    local namespace="$1"
    log "Validating namespace: $namespace"
    
    if ! oc get namespace "$namespace" &> /dev/null; then
        log_error "Namespace '$namespace' does not exist"
        log "Please create the namespace first or check your permissions"
        exit 1
    fi
    
    log_success "Namespace '$namespace' exists"
}

# Function to get Mythic server pod
get_mythic_server_pod() {
    local namespace="$1"
    log "Getting Mythic server pod name..."
    
    local pod_name=$(oc get pods -n "$namespace" -l app=mythic-server -o jsonpath='{.items[0].metadata.name}' 2>/dev/null)
    
    if [ -z "$pod_name" ]; then
        log_error "No Mythic server pod found in namespace '$namespace'"
        log "Please ensure Mythic is deployed and running"
        exit 1
    fi
    
    log_success "Found Mythic server pod: $pod_name"
    echo "$pod_name"
}

# Function to install Mythic agent via CLI
install_mythic_agent() {
    local namespace="$1"
    local pod_name="$2"
    local agent_url="$3"
    local agent_name="$4"
    
    log "Installing Mythic agent: $agent_name"
    log "Agent URL: $agent_url"
    
    # Execute mythic-cli install command in the pod
    if oc exec -n "$namespace" "$pod_name" -- mythic-cli install github "$agent_url"; then
        log_success "Successfully installed agent: $agent_name"
    else
        log_error "Failed to install agent: $agent_name"
        return 1
    fi
}

# Function to install Mythic C2 profile via CLI
install_mythic_c2_profile() {
    local namespace="$1"
    local pod_name="$2"
    local profile_url="$3"
    local profile_name="$4"
    
    log "Installing Mythic C2 profile: $profile_name"
    log "Profile URL: $profile_url"
    
    # Execute mythic-cli install command in the pod
    if oc exec -n "$namespace" "$pod_name" -- mythic-cli install github "$profile_url"; then
        log_success "Successfully installed C2 profile: $profile_name"
    else
        log_error "Failed to install C2 profile: $profile_name"
        return 1
    fi
}

# Function to get available agents from GitHub API
get_available_agents() {
    log "Fetching available Mythic agents from GitHub API..."
    
    # Use GitHub API to get MythicAgents repositories
    local agents=$(curl -s -H "Accept: application/vnd.github.v3+json" \
        "https://api.github.com/orgs/MythicAgents/repos?per_page=100" | \
        jq -r '.[] | select(.name != ".github" and .name != "MythicAgents.github.io") | .name' 2>/dev/null)
    
    if [ $? -ne 0 ]; then
        log_error "Failed to fetch agents from GitHub API"
        return 1
    fi
    
    echo "$agents"
}

# Function to get available C2 profiles from GitHub API
get_available_c2_profiles() {
    log "Fetching available Mythic C2 profiles from GitHub API..."
    
    # Use GitHub API to get MythicC2Profiles repositories
    local profiles=$(curl -s -H "Accept: application/vnd.github.v3+json" \
        "https://api.github.com/orgs/MythicC2Profiles/repos?per_page=100" | \
        jq -r '.[] | select(.name != ".github") | .name' 2>/dev/null)
    
    if [ $? -ne 0 ]; then
        log_error "Failed to fetch C2 profiles from GitHub API"
        return 1
    fi
    
    echo "$profiles"
}

# Function to install all agents
install_all_agents() {
    local namespace="$1"
    local pod_name="$2"
    
    log "Installing all available Mythic agents..."
    
    local agents=$(get_available_agents)
    if [ $? -ne 0 ]; then
        log_error "Failed to get available agents"
        return 1
    fi
    
    local success_count=0
    local failure_count=0
    
    while IFS= read -r agent; do
        if [ -n "$agent" ]; then
            local agent_url="https://github.com/MythicAgents/$agent"
            if install_mythic_agent "$namespace" "$pod_name" "$agent_url" "$agent"; then
                ((success_count++))
            else
                ((failure_count++))
            fi
        fi
    done <<< "$agents"
    
    log_success "Agent installation completed: $success_count successful, $failure_count failed"
}

# Function to install all C2 profiles
install_all_c2_profiles() {
    local namespace="$1"
    local pod_name="$2"
    
    log "Installing all available Mythic C2 profiles..."
    
    local profiles=$(get_available_c2_profiles)
    if [ $? -ne 0 ]; then
        log_error "Failed to get available C2 profiles"
        return 1
    fi
    
    local success_count=0
    local failure_count=0
    
    while IFS= read -r profile; do
        if [ -n "$profile" ]; then
            local profile_url="https://github.com/MythicC2Profiles/$profile"
            if install_mythic_c2_profile "$namespace" "$pod_name" "$profile_url" "$profile"; then
                ((success_count++))
            else
                ((failure_count++))
            fi
        fi
    done <<< "$profiles"
    
    log_success "C2 profile installation completed: $success_count successful, $failure_count failed"
}

# Function to install specific agent
install_specific_agent() {
    local namespace="$1"
    local pod_name="$2"
    local agent_name="$3"
    
    log "Installing specific agent: $agent_name"
    
    local agent_url="https://github.com/MythicAgents/$agent_name"
    install_mythic_agent "$namespace" "$pod_name" "$agent_url" "$agent_name"
}

# Function to install specific C2 profile
install_specific_c2_profile() {
    local namespace="$1"
    local pod_name="$2"
    local profile_name="$3"
    
    log "Installing specific C2 profile: $profile_name"
    
    local profile_url="https://github.com/MythicC2Profiles/$profile_name"
    install_mythic_c2_profile "$namespace" "$pod_name" "$profile_url" "$profile_name"
}

# Function to check Mythic server status
check_mythic_status() {
    local namespace="$1"
    local pod_name="$2"
    
    log "Checking Mythic server status..."
    
    # Check if pod is running
    local pod_status=$(oc get pod "$pod_name" -n "$namespace" -o jsonpath='{.status.phase}' 2>/dev/null)
    
    if [ "$pod_status" != "Running" ]; then
        log_error "Mythic server pod is not running. Status: $pod_status"
        return 1
    fi
    
    # Check if mythic-cli is available
    if ! oc exec -n "$namespace" "$pod_name" -- which mythic-cli &> /dev/null; then
        log_error "mythic-cli is not available in the Mythic server pod"
        return 1
    fi
    
    log_success "Mythic server is running and ready"
}

# Function to show usage
show_usage() {
    echo "Usage: $0 [OPTIONS]"
    echo ""
    echo "Options:"
    echo "  -n, --namespace NAMESPACE    OpenShift namespace containing Mythic (default: mythic-c2)"
    echo "  -a, --agent AGENT_NAME       Install specific agent"
    echo "  -p, --profile PROFILE_NAME   Install specific C2 profile"
    echo "  --all-agents                 Install all available agents"
    echo "  --all-profiles               Install all available C2 profiles"
    echo "  --check-status               Check Mythic server status"
    echo "  -h, --help                   Show this help message"
    echo ""
    echo "Examples:"
    echo "  $0 --namespace mythic-c2 --all-agents"
    echo "  $0 --agent apfell"
    echo "  $0 --profile http"
    echo "  $0 --check-status"
}

# Main function
main() {
    local namespace="mythic-c2"
    local install_all_agents_flag=false
    local install_all_profiles_flag=false
    local check_status_flag=false
    local specific_agent=""
    local specific_profile=""
    
    # Parse command line arguments
    while [[ $# -gt 0 ]]; do
        case $1 in
            -n|--namespace)
                namespace="$2"
                shift 2
                ;;
            -a|--agent)
                specific_agent="$2"
                shift 2
                ;;
            -p|--profile)
                specific_profile="$2"
                shift 2
                ;;
            --all-agents)
                install_all_agents_flag=true
                shift
                ;;
            --all-profiles)
                install_all_profiles_flag=true
                shift
                ;;
            --check-status)
                check_status_flag=true
                shift
                ;;
            -h|--help)
                show_usage
                exit 0
                ;;
            *)
                log_error "Unknown option: $1"
                show_usage
                exit 1
                ;;
        esac
    done
    
    # Validate prerequisites
    validate_openshift_cli
    check_openshift_auth
    validate_namespace "$namespace"
    
    # Get Mythic server pod
    local pod_name=$(get_mythic_server_pod "$namespace")
    
    # Check status if requested
    if [ "$check_status_flag" = true ]; then
        check_mythic_status "$namespace" "$pod_name"
        exit 0
    fi
    
    # Check Mythic status before proceeding
    check_mythic_status "$namespace" "$pod_name"
    
    # Install based on options
    if [ "$install_all_agents_flag" = true ]; then
        install_all_agents "$namespace" "$pod_name"
    fi
    
    if [ "$install_all_profiles_flag" = true ]; then
        install_all_c2_profiles "$namespace" "$pod_name"
    fi
    
    if [ -n "$specific_agent" ]; then
        install_specific_agent "$namespace" "$pod_name" "$specific_agent"
    fi
    
    if [ -n "$specific_profile" ]; then
        install_specific_c2_profile "$namespace" "$pod_name" "$specific_profile"
    fi
    
    # If no specific action was requested, show usage
    if [ "$install_all_agents_flag" = false ] && [ "$install_all_profiles_flag" = false ] && \
       [ -z "$specific_agent" ] && [ -z "$specific_profile" ]; then
        log_warning "No installation action specified"
        show_usage
        exit 1
    fi
    
    log_success "Mythic agent installation completed"
}

# Run main function with all arguments
main "$@" 