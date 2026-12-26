#!/bin/bash
# ⚔️ WAR ROOM API Helper
# Uso: ./api_helper.sh <command> [args]

SUPABASE_URL="https://sanmpryjkauwiiqdbhjb.supabase.co"
SUPABASE_KEY="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InNhbm1wcnlqa2F1d2lpcWRiaGpiIiwicm9sZSI6InNlcnZpY2Vfcm9sZSIsImlhdCI6MTc3Njk2MzMyNCwiZXhwIjoyMDkyNTM5MzI0fQ.0hn23AKIFPtWp9bFr2ejofaO1dub86tVNro79ArxT4k"
BOT_TOKEN="8402172073:AAF2kOIdRY9MDPjBaIF9IZwx7Ba7ebJy-_8"
ROBERTO_CHAT_ID="7508068697"

sb_post() {
  curl -s -X POST "$SUPABASE_URL/rest/v1/$1" \
    -H "apikey: $SUPABASE_KEY" \
    -H "Authorization: Bearer $SUPABASE_KEY" \
    -H "Content-Type: application/json" \
    -d "$2"
}

tg_send() {
  curl -s -X POST "https://api.telegram.org/bot$BOT_TOKEN/sendMessage" \
    -H "Content-Type: application/json" \
    -d "{\"chat_id\": $ROBERTO_CHAT_ID, \"text\": \"$1\", \"parse_mode\": \"HTML\"}"
}

case "$1" in
  metric)
    # ./api_helper.sh metric '{"mrr":12500,"signups_today":8}'
    echo "📊 Enviando métrica..."
    sb_post "wr_metrics" "$2"
    echo "✅ Métrica registrada"
    ;;
  
  alert)
    # ./api_helper.sh alert critical churn "Churn spike!" "5 cancelamentos em 2h"
    TYPE=$2 CATEGORY=$3 TITLE=$4 MSG=$5
    echo "🚨 Criando alerta $TYPE..."
    RESULT=$(sb_post "wr_alerts" "{\"type\":\"$TYPE\",\"category\":\"$CATEGORY\",\"title\":\"$TITLE\",\"message\":\"$MSG\"}")
    echo "$RESULT" | python3 -m json.tool 2>/dev/null | head -5
    # Enviar Telegram para críticos
    if [ "$TYPE" = "critical" ]; then
      tg_send "🚨 <b>ALERTA CRÍTICO</b>\n<b>$TITLE</b>\n$MSG" > /dev/null
      echo "📱 Telegram enviado"
    fi
    ;;
  
  decision)
    # ./api_helper.sh decision "Aumentar ads" "CPA $38" "Aumentar para $1500" "high" "growth"
    TITLE=$2 CTX=$3 REC=$4 PRIO=${5:-medium} CAT=${6:-growth}
    echo "⚡ Criando decisão..."
    sb_post "wr_decisions" "{\"title\":\"$TITLE\",\"context\":\"$CTX\",\"recommendation\":\"$REC\",\"priority\":\"$PRIO\",\"category\":\"$CAT\"}"
    tg_send "⚡ <b>Nova decisão pendente</b>\n📋 $TITLE\n\n🔗 https://idyllic-buttercream-fed1cc.netlify.app" > /dev/null
    echo "✅ Decisão criada + Telegram enviado"
    ;;
  
  brief)
    echo "📋 Enviando daily brief..."
    # Buscar última métrica
    METRICS=$(curl -s "$SUPABASE_URL/rest/v1/wr_metrics?order=ts.desc&limit=1" \
      -H "apikey: $SUPABASE_KEY" -H "Authorization: Bearer $SUPABASE_KEY")
    MRR=$(echo "$METRICS" | python3 -c "import sys,json; d=json.load(sys.stdin); print(d[0].get('mrr',0) if d else 0)" 2>/dev/null)
    SIGNUPS=$(echo "$METRICS" | python3 -c "import sys,json; d=json.load(sys.stdin); print(d[0].get('signups_today',0) if d else 0)" 2>/dev/null)
    tg_send "⚔️ <b>WAR ROOM — Daily Brief</b>\n\n💰 MRR: \$$MRR\n👤 Signups hoje: $SIGNUPS\n\n🔗 Dashboard: https://idyllic-buttercream-fed1cc.netlify.app" > /dev/null
    echo "✅ Brief enviado para Roberto"
    ;;
  
  *)
    echo "⚔️ WAR ROOM API Helper"
    echo ""
    echo "Comandos:"
    echo "  metric    <json>                      — Registrar métricas"
    echo "  alert     <type> <cat> <title> <msg>  — Criar alerta"
    echo "  decision  <title> <ctx> <rec> <prio>  — Criar decisão"
    echo "  brief                                  — Enviar daily brief"
    ;;
esac
