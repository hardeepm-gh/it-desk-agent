#!/bin/bash
NS=aiops-m5
case "$1" in
  stop)
    kubectl scale deploy it-desk-gateway -n $NS --replicas=0
    echo "Agent stopped. GLPI, MariaDB, Prometheus untouched."
    ;;
  start)
    kubectl scale deploy it-desk-gateway -n $NS --replicas=1
    kubectl rollout status deploy/it-desk-gateway -n $NS --timeout=180s
    echo "Agent started."
    ;;
  test)
    kubectl exec -n $NS deploy/glpi -- curl -s -m 5 http://it-desk-gateway/health; echo
    TOKEN=$(curl -s -X POST http://localhost:8081/apirest.php/initSession -H "App-Token: drGdgJmZatHE2FgA03vj0REc9EEq8FEDU8Mu1QIW" -H "Authorization: user_token dcW49YGoeV3ziZjofSDTwBybIMxl3jmA34SZ9hXV" | python3 -c "import sys,json; print(json.load(sys.stdin)['session_token'])")
    curl -s -X POST "http://localhost:8081/apirest.php/Ticket" -H "App-Token: drGdgJmZatHE2FgA03vj0REc9EEq8FEDU8Mu1QIW" -H "Session-Token: $TOKEN" -H "Content-Type: application/json" -d '{"input": {"name": "VPN agent test", "content": "VPN down"}}'; echo
    echo "Waiting 100s for webhook cron + agent..."
    sleep 100
    kubectl exec -n $NS deploy/glpi-mariadb -- mariadb -uglpi -pglpi123 glpi -N -e "SELECT id,status,name FROM glpi_tickets ORDER BY id DESC LIMIT 1;"
    echo "Status 5 = Solved = PASS"
    ;;
  status)
    kubectl get pods -n $NS | grep -E "it-desk|glpi|prometheus"
    ;;
  *)
    echo "Usage: $0 {stop|start|test|status}"
    ;;
esac
