#!/bin/bash
# Import Kibana Dashboard and Test Syslog Traffic

set -e

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configuration
KIBANA_URL="http://172.16.254.103:5601"
ELASTICSEARCH_URL="http://172.16.254.103:9200"

log() {
    echo -e "${GREEN}[$(date +'%Y-%m-%d %H:%M:%S')] $1${NC}"
}

info() {
    echo -e "${BLUE}[INFO] $1${NC}"
}

warn() {
    echo -e "${YELLOW}[WARNING] $1${NC}"
}

# Import Kibana Dashboard
import_dashboard() {
    log "Importing Kibana Dashboard..."
    
    # Check if Kibana is accessible
    if ! curl -s "$KIBANA_URL" &> /dev/null; then
        warn "Kibana is not accessible at $KIBANA_URL"
        return 1
    fi
    
    # Import dashboard
    if [ -f "dashboards/syslog-dashboard.json" ]; then
        log "Importing syslog dashboard..."
        curl -X POST "$KIBANA_URL/api/kibana/dashboards/import" \
            -H "kbn-xsrf: true" \
            -H "Content-Type: application/json" \
            -d @dashboards/syslog-dashboard.json
        
        if [ $? -eq 0 ]; then
            log "Dashboard imported successfully!"
            log "Access dashboard at: $KIBANA_URL/app/kibana#/dashboard/syslog-overview-dashboard"
        else
            warn "Failed to import dashboard"
        fi
    else
        warn "Dashboard file not found"
    fi
}

# Test syslog traffic for all vendors
test_syslog_traffic() {
    log "Testing syslog traffic for all vendors..."
    
    vendors=("fortinet" "cisco" "crowdstrike" "okta" "snort" "suricata" "zeek" "pfsense" "ossec")
    
    for vendor in "${vendors[@]}"; do
        log "Sending 10 test messages for $vendor..."
        
        case $vendor in
            "fortinet")
                for i in {1..10}; do
                    echo "CEF:0|Fortinet|FortiGate|v6.4.0|0000000013|virus:av|6|src=192.168.1.$((100 + i)) dst=10.0.0.$((1 + i)) spt=$((1024 + i)) dpt=80 proto=tcp act=blocked cn1=0 cn2=0 cs1=test cs2=test cs3=test cs4=test cs5=test cs6=test rt=$(date '+%b %d %H:%M:%S')" | nc -u 127.0.0.1 5140
                    sleep 0.1
                done
                ;;
            "cisco")
                for i in {1..10}; do
                    echo "CEF:0|Cisco|ASA|9.8.2|106015|Deny TCP (no connection) from 192.168.1.$((100 + i))/$((1024 + i)) to 10.0.0.$((1 + i))/80" | nc -u 127.0.0.1 5141
                    sleep 0.1
                done
                ;;
            "crowdstrike")
                for i in {1..10}; do
                    echo "{\"timestamp\":\"$(date -u +%Y-%m-%dT%H:%M:%SZ)\",\"eventType\":\"DetectionSummaryEvent\",\"aid\":\"$(printf "%010d" $i)abcdef\",\"ComputerName\":\"DESKTOP-$(printf "%03d" $i)\",\"UserName\":\"user$i\",\"DetectName\":\"Malware.BadThing\",\"Severity\":$((1 + i % 5))}" | nc -u 127.0.0.1 5142
                    sleep 0.1
                done
                ;;
            "okta")
                for i in {1..10}; do
                    echo "{\"actor\":{\"id\":\"00u$(printf "%07d" $i)\",\"type\":\"User\",\"alternateId\":\"user$i@company.com\"},\"client\":{\"userAgent\":{\"browser\":\"CHROME\",\"os\":\"WINDOWS\"},\"ipAddress\":\"192.168.1.$((100 + i))\"},\"eventId\":\"evt$(printf "%010d" $i)\",\"eventType\":\"user.session.start\",\"outcome\":{\"result\":\"SUCCESS\"},\"published\":\"$(date -u +%Y-%m-%dT%H:%M:%S.000Z)\",\"target\":[{\"id\":\"00u$(printf "%07d" $i)\",\"type\":\"User\",\"alternateId\":\"user$i@company.com\"}]}" | nc -u 127.0.0.1 5143
                    sleep 0.1
                done
                ;;
            "snort")
                for i in {1..10}; do
                    echo "[**] [1:$(printf "%07d" $i):1] ICMP test detected [**] [Classification: (null)] [Priority: $((i % 4))] {ICMP} 192.168.1.$((100 + i)) -> 10.0.0.$((1 + i))" | nc -u 127.0.0.1 5144
                    sleep 0.1
                done
                ;;
            "suricata")
                for i in {1..10}; do
                    echo "{\"timestamp\":\"$(date -u +%Y-%m-%dT%H:%M:%S.000000+0000)\",\"event_type\":\"alert\",\"alert\":{\"signature\":\"ET MALWARE Suspicious User-Agent\",\"signature_id\":$((2000000 + i)),\"gid\":1,\"rev\":1,\"category\":\"Malware\",\"severity\":$((1 + i % 3))},\"flow_id\":$(printf "%010d" $i),\"in_iface\":\"eth0\",\"src_ip\":\"192.168.1.$((100 + i))\",\"src_port\":$((1024 + i)),\"dest_ip\":\"10.0.0.$((1 + i))\",\"dest_port\":80,\"proto\":\"TCP\",\"app_proto\":\"http\"}" | nc -u 127.0.0.1 5145
                    sleep 0.1
                done
                ;;
            "zeek")
                for i in {1..10}; do
                    echo "{\"ts\":$(date +%s),\"uid\":\"C$(printf "%010d" $i)abcdef\",\"id.orig_h\":\"192.168.1.$((100 + i))\",\"id.orig_p\":$((1024 + i)),\"id.resp_h\":\"10.0.0.$((1 + i))\",\"id.resp_p\":80,\"proto\":\"tcp\",\"service\":\"http\",\"duration\":$((1 + i)).$((i % 10)),\"orig_bytes\":$((1000 + i * 100)),\"resp_bytes\":$((2000 + i * 100)),\"conn_state\":\"SF\",\"local_orig\":false,\"local_resp\":false,\"missed_bytes\":0,\"history\":\"ShAdDafF\",\"orig_pkts\":$((10 + i)),\"orig_ip_bytes\":$((1200 + i * 100)),\"resp_pkts\":$((8 + i)),\"resp_ip_bytes\":$((1600 + i * 100))}" | nc -u 127.0.0.1 5146
                    sleep 0.1
                done
                ;;
            "pfsense")
                for i in {1..10}; do
                    echo "$(date '+%b %d %H:%M:%S') pfSense filterlog: $((i % 1000)),,$((i % 1000)),0,em0,match,block,in,4,0x0,,64,0,0,DF,6,tcp,60,192.168.1.$((100 + i)),10.0.0.$((1 + i)),$((1024 + i)),80,0,S,$((1000000000 + i)),$((1000000000 + i)),65535,0," | nc -u 127.0.0.1 5147
                    sleep 0.1
                done
                ;;
            "ossec")
                for i in {1..10}; do
                    echo "$(date '+%b %d %H:%M:%S') hostname ossec: Alert Level: $((1 + i % 15)); Rule: $((1000 + i)); Location: (local) 192.168.1.$((100 + i))->/var/log/auth.log; srcip: 192.168.1.$((100 + i)); $(date '+%b %d %H:%M:%S') hostname sshd[$((1000 + i))]: Failed password for invalid user admin from 192.168.1.$((100 + i)) port $((1024 + i)) ssh2" | nc -u 127.0.0.1 5148
                    sleep 0.1
                done
                ;;
        esac
        
        log "Sent 10 messages for $vendor"
    done
    
    log "All vendor tests completed!"
}

# Check Elasticsearch indices
check_indices() {
    log "Checking Elasticsearch indices..."
    
    indices=$(curl -s "$ELASTICSEARCH_URL/_cat/indices?v" | grep -E "(fortinet|cisco|crowdstrike|okta|snort|suricata|zeek|pfsense|ossec)" || true)
    
    if [ -n "$indices" ]; then
        log "Vendor indices found:"
        echo "$indices"
    else
        warn "No vendor indices found yet"
    fi
}

# Show dashboard status
show_status() {
    log "=== Syslog Traffic Management Status ==="
    
    echo ""
    echo "Services:"
    echo "  - Elasticsearch: $ELASTICSEARCH_URL"
    echo "  - Kibana: $KIBANA_URL"
    echo "  - Filebeat: $(docker ps | grep filebeat-syslog | awk '{print $1}' || echo 'Not running')"
    
    echo ""
    echo "Dashboard:"
    echo "  - Syslog Overview: $KIBANA_URL/app/kibana#/dashboard/syslog-overview-dashboard"
    
    echo ""
    echo "Test Commands:"
    echo "  # Test single vendor"
    echo "  echo 'CEF:0|Fortinet|FortiGate|v6.4.0|0000000013|virus:av|6|src=192.168.1.100 dst=10.0.0.50 spt=12345 dpt=80 proto=tcp act=blocked' | nc -u 127.0.0.1 5140"
    echo ""
    echo "  # Test all vendors"
    echo "  ./scripts/import_dashboard.sh test"
}

# Main function
main() {
    case "${1:-help}" in
        "import")
            import_dashboard
            ;;
        "test")
            test_syslog_traffic
            check_indices
            ;;
        "status")
            show_status
            ;;
        "all")
            import_dashboard
            test_syslog_traffic
            check_indices
            show_status
            ;;
        *)
            echo "Usage: $0 {import|test|status|all}"
            echo ""
            echo "Commands:"
            echo "  import  - Import Kibana dashboard"
            echo "  test    - Test syslog traffic for all vendors"
            echo "  status  - Show current status"
            echo "  all     - Import dashboard and test traffic"
            echo ""
            echo "Examples:"
            echo "  $0 import    # Import dashboard only"
            echo "  $0 test      # Test traffic only"
            echo "  $0 all       # Full test and import"
            ;;
    esac
}

main "$@" 