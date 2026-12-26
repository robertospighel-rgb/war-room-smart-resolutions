#!/usr/bin/env python3
"""
⚔️ WAR ROOM BOT — Smart Resolutions
@SpighelBot — Telegram Bot

Features:
- Daily Brief às 10h ET
- Alertas críticos em tempo real
- Quick decisions com inline buttons
- 1-clique execution
"""

import os
import asyncio
import logging
import json
from datetime import datetime, timezone, timedelta
from typing import Optional
import requests

# ============================================================
# CONFIG
# ============================================================
BOT_TOKEN = "8402172073:AAF2kOIdRY9MDPjBaIF9IZwx7Ba7ebJy-_8"
ROBERTO_CHAT_ID = 7508068697
CLEVEL_GROUP_ID = -1003764351668

SUPABASE_URL = "https://sanmpryjkauwiiqdbhjb.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InNhbm1wcnlqa2F1d2lpcWRiaGpiIiwicm9sZSI6InNlcnZpY2Vfcm9sZSIsImlhdCI6MTc3Njk2MzMyNCwiZXhwIjoyMDkyNTM5MzI0fQ.0hn23AKIFPtWp9bFr2ejofaO1dub86tVNro79ArxT4k"

API = f"https://api.telegram.org/bot{BOT_TOKEN}"
SB_HEADERS = {
    "apikey": SUPABASE_KEY,
    "Authorization": f"Bearer {SUPABASE_KEY}",
    "Content-Type": "application/json",
    "Prefer": "return=representation"
}

logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')
log = logging.getLogger(__name__)

# ============================================================
# TELEGRAM HELPERS
# ============================================================
def send(chat_id, text, reply_markup=None, parse_mode="HTML"):
    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": parse_mode,
        "disable_web_page_preview": True
    }
    if reply_markup:
        payload["reply_markup"] = json.dumps(reply_markup)
    try:
        r = requests.post(f"{API}/sendMessage", json=payload, timeout=10)
        return r.json()
    except Exception as e:
        log.error(f"send error: {e}")
        return None

def edit_message(chat_id, msg_id, text, reply_markup=None):
    payload = {
        "chat_id": chat_id,
        "message_id": msg_id,
        "text": text,
        "parse_mode": "HTML"
    }
    if reply_markup:
        payload["reply_markup"] = json.dumps(reply_markup)
    try:
        r = requests.post(f"{API}/editMessageText", json=payload, timeout=10)
        return r.json()
    except Exception as e:
        log.error(f"edit error: {e}")

def answer_callback(callback_id, text="✅"):
    try:
        requests.post(f"{API}/answerCallbackQuery", json={
            "callback_query_id": callback_id,
            "text": text
        }, timeout=5)
    except: pass

# ============================================================
# SUPABASE HELPERS
# ============================================================
def sb_get(table, params=""):
    try:
        r = requests.get(f"{SUPABASE_URL}/rest/v1/{table}?{params}", headers=SB_HEADERS, timeout=10)
        return r.json() if r.ok else []
    except Exception as e:
        log.error(f"sb_get {table}: {e}")
        return []

def sb_patch(table, data, filter_str):
    try:
        r = requests.patch(
            f"{SUPABASE_URL}/rest/v1/{table}?{filter_str}",
            headers=SB_HEADERS,
            json=data,
            timeout=10
        )
        return r.ok
    except Exception as e:
        log.error(f"sb_patch {table}: {e}")
        return False

def sb_post(table, data):
    try:
        r = requests.post(f"{SUPABASE_URL}/rest/v1/{table}", headers=SB_HEADERS, json=data, timeout=10)
        return r.json() if r.ok else None
    except Exception as e:
        log.error(f"sb_post {table}: {e}")
        return None

# ============================================================
# METRICS
# ============================================================
def get_latest_metrics():
    rows = sb_get("wr_metrics", "order=ts.desc&limit=1")
    return rows[0] if rows else None

def get_pending_decisions():
    return sb_get("wr_decisions", "status=eq.pending&order=created_at.desc")

def get_active_alerts():
    return sb_get("wr_alerts", "status=eq.active&order=created_at.desc")

# ============================================================
# MESSAGES
# ============================================================
def format_daily_brief(m):
    if not m:
        return "⚔️ <b>WAR ROOM — Daily Brief</b>\n\n⚠️ Dados indisponíveis no momento."

    churn_emoji = "🔴" if m.get("churn_rate", 0) > 5 else "🟡" if m.get("churn_rate", 0) > 2 else "🟢"
    uptime_emoji = "🔴" if m.get("uptime", 100) < 99 else "🟢"

    return f"""⚔️ <b>WAR ROOM — Daily Brief</b>
📅 {datetime.now(timezone(timedelta(hours=-5))).strftime('%d/%m/%Y %H:%M')} ET

━━━━━━━━━━━━━━━━━━━━
💰 <b>MRR:</b> ${m.get('mrr', 0):,.0f}
👤 <b>Signups hoje:</b> {m.get('signups_today', 0)}
📉 <b>Churn diário:</b> {churn_emoji} {m.get('churn_rate', 0):.1f}%
⭐ <b>NPS:</b> {m.get('nps', 0):.0f}
{uptime_emoji} <b>Uptime:</b> {m.get('uptime', 100):.1f}%
💵 <b>Revenue hoje:</b> ${m.get('revenue_today', 0):,.0f}
👥 <b>Trials ativos:</b> {m.get('trials', 0)}
━━━━━━━━━━━━━━━━━━━━

🤖 <i>Jaspion monitorando. Próximo brief: amanhã às 10h ET.</i>"""

def format_decision_msg(d):
    priority_emoji = {"critical": "🔴", "high": "🟠", "medium": "🟡", "low": "⚪"}.get(d.get("priority", "medium"), "🟡")
    return f"""{priority_emoji} <b>DECISÃO PENDENTE</b> — {d.get('category', '').upper()}

📋 <b>{d.get('title')}</b>

<b>Contexto:</b>
{d.get('context', '')}

🤖 <b>Jaspion recomenda:</b>
{d.get('recommendation', '')}

📈 <b>Impacto:</b> {d.get('impact', 'N/A')}
⚠️ <b>Risco:</b> {d.get('risk', 'N/A')}"""

def format_alert_msg(a):
    type_emoji = {"critical": "🚨", "warning": "⚠️", "info": "ℹ️"}.get(a.get("type"), "📢")
    return f"""{type_emoji} <b>ALERTA {a.get('type', '').upper()}</b>

<b>{a.get('title')}</b>

{a.get('message', '')}

⏰ {datetime.now().strftime('%d/%m %H:%M')}"""

# ============================================================
# SEND DECISION TO TELEGRAM
# ============================================================
def send_decision(d, chat_id=ROBERTO_CHAT_ID):
    text = format_decision_msg(d)
    markup = {
        "inline_keyboard": [[
            {"text": "✅ APROVAR", "callback_data": f"approve:{d['id']}"},
            {"text": "❌ REJEITAR", "callback_data": f"reject:{d['id']}"},
        ], [
            {"text": "❓ Mais Info", "callback_data": f"info:{d['id']}"},
            {"text": "⏭ Ver Dashboard", "url": "https://war-room.netlify.app"}
        ]]
    }
    result = send(chat_id, text, reply_markup=markup)
    if result and result.get("ok"):
        msg_id = result["result"]["message_id"]
        # Salvar msg_id na decisão
        sb_patch("wr_decisions", {"tg_message_id": msg_id}, f"id=eq.{d['id']}")
    return result

def send_alert(a, chat_id=ROBERTO_CHAT_ID):
    text = format_alert_msg(a)
    markup = {
        "inline_keyboard": [[
            {"text": "✅ Acknowledge", "callback_data": f"ack_alert:{a['id']}"},
            {"text": "🔗 Dashboard", "url": "https://war-room.netlify.app"}
        ]]
    }
    result = send(chat_id, text, reply_markup=markup)
    if result and result.get("ok"):
        sb_patch("wr_alerts", {"tg_sent": True}, f"id=eq.{a['id']}")

# ============================================================
# CALLBACK HANDLER
# ============================================================
def handle_callback(callback):
    q = callback.get("data", "")
    callback_id = callback.get("id")
    chat_id = callback["message"]["chat"]["id"]
    msg_id = callback["message"]["message_id"]
    user = callback.get("from", {}).get("first_name", "Roberto")

    if q.startswith("approve:"):
        decision_id = q.split(":", 1)[1]
        d = sb_get("wr_decisions", f"id=eq.{decision_id}")
        d = d[0] if d else {}
        
        sb_patch("wr_decisions", {
            "status": "approved",
            "decision": "approved",
            "decided_at": datetime.utcnow().isoformat(),
            "decided_by": user
        }, f"id=eq.{decision_id}")

        answer_callback(callback_id, "✅ Aprovado!")
        edit_message(chat_id, msg_id,
            f"✅ <b>APROVADO</b> por {user}\n\n📋 {d.get('title', 'Decisão')}\n\n🤖 Jaspion executará em instantes.",
            {"inline_keyboard": [[{"text": "🔗 Ver Dashboard", "url": "https://war-room.netlify.app"}]]}
        )
        
        # Notificar grupo C-Level
        send(CLEVEL_GROUP_ID, f"✅ <b>Decisão aprovada por Roberto</b>\n📋 {d.get('title', '')}")
        log.info(f"Decision approved: {decision_id}")

    elif q.startswith("reject:"):
        decision_id = q.split(":", 1)[1]
        d = sb_get("wr_decisions", f"id=eq.{decision_id}")
        d = d[0] if d else {}
        
        sb_patch("wr_decisions", {
            "status": "rejected",
            "decision": "rejected",
            "decided_at": datetime.utcnow().isoformat(),
            "decided_by": user
        }, f"id=eq.{decision_id}")

        answer_callback(callback_id, "❌ Rejeitado")
        edit_message(chat_id, msg_id,
            f"❌ <b>REJEITADO</b> por {user}\n\n📋 {d.get('title', 'Decisão')}\n\n⏸ Decisão registrada no audit trail.",
            {"inline_keyboard": [[{"text": "🔗 Ver Dashboard", "url": "https://war-room.netlify.app"}]]}
        )
        log.info(f"Decision rejected: {decision_id}")

    elif q.startswith("info:"):
        decision_id = q.split(":", 1)[1]
        answer_callback(callback_id, "📋 Info solicitado")
        sb_patch("wr_decisions", {
            "status": "info_requested",
            "decided_at": datetime.utcnow().isoformat()
        }, f"id=eq.{decision_id}")
        edit_message(chat_id, msg_id, callback["message"]["text"] + "\n\n❓ <i>Mais informações solicitadas.</i>")

    elif q.startswith("ack_alert:"):
        alert_id = q.split(":", 1)[1]
        sb_patch("wr_alerts", {
            "status": "acknowledged",
            "acknowledged_at": datetime.utcnow().isoformat(),
            "acknowledged_by": user
        }, f"id=eq.{alert_id}")
        answer_callback(callback_id, "✅ Alerta confirmado")
        edit_message(chat_id, msg_id, callback["message"]["text"] + f"\n\n✅ <i>ACK por {user}</i>")
        log.info(f"Alert ACK: {alert_id}")

# ============================================================
# COMMAND HANDLER
# ============================================================
def handle_command(msg):
    text = msg.get("text", "").strip()
    chat_id = msg["chat"]["id"]

    if text in ["/start", "/warroom"]:
        send(chat_id, """⚔️ <b>WAR ROOM Bot Online</b>

Comandos disponíveis:
/brief — Daily brief agora
/decisions — Ver decisões pendentes
/alerts — Ver alertas ativos
/metrics — KPIs em tempo real
/status — Status do sistema

🔗 Dashboard: https://war-room.netlify.app""")

    elif text == "/brief":
        m = get_latest_metrics()
        send(chat_id, format_daily_brief(m))

    elif text == "/decisions":
        decisions = get_pending_decisions()
        if not decisions:
            send(chat_id, "✅ Nenhuma decisão pendente no momento.")
        else:
            send(chat_id, f"⚡ <b>{len(decisions)} decisão(ões) pendente(s)</b>")
            for d in decisions[:3]:
                send_decision(d, chat_id)

    elif text == "/alerts":
        alerts = get_active_alerts()
        if not alerts:
            send(chat_id, "🟢 Todos os sistemas operacionais.")
        else:
            for a in alerts[:5]:
                send_alert(a, chat_id)

    elif text == "/metrics":
        m = get_latest_metrics()
        if m:
            send(chat_id, format_daily_brief(m))
        else:
            send(chat_id, "⚠️ Supabase ainda não configurado. Rodando em modo demo.")

    elif text == "/status":
        m = get_latest_metrics()
        decisions = get_pending_decisions()
        alerts = get_active_alerts()
        status_msg = f"""⚔️ <b>WAR ROOM Status</b>

🗄️ <b>Supabase:</b> {'✅ Connected' if m else '⚠️ Demo mode'}
⚡ <b>Decisões pendentes:</b> {len(decisions)}
🚨 <b>Alertas ativos:</b> {len(alerts)}
⏰ <b>Agora:</b> {datetime.now(timezone(timedelta(hours=-5))).strftime('%d/%m %H:%M')} ET

🔗 Dashboard: https://war-room.netlify.app"""
        send(chat_id, status_msg)

# ============================================================
# ALERT MONITOR
# ============================================================
def check_and_send_new_alerts():
    """Verifica alertas não enviados e envia via Telegram"""
    alerts = sb_get("wr_alerts", "status=eq.active&tg_sent=eq.false&order=created_at.desc")
    for a in alerts:
        log.info(f"Sending alert: {a.get('title')}")
        send_alert(a, ROBERTO_CHAT_ID)
        # Críticos também vão pro grupo
        if a.get("type") == "critical":
            send_alert(a, CLEVEL_GROUP_ID)

def check_and_send_new_decisions():
    """Envia decisões pendentes sem tg_message_id"""
    decisions = sb_get("wr_decisions", "status=eq.pending&tg_message_id=is.null&order=created_at.desc")
    for d in decisions:
        log.info(f"Sending decision: {d.get('title')}")
        send_decision(d, ROBERTO_CHAT_ID)

# ============================================================
# POLLING LOOP
# ============================================================
def run_polling():
    log.info("⚔️ WAR ROOM Bot iniciado — polling mode")
    offset = 0
    alert_check_counter = 0
    daily_brief_sent_hour = None

    # Enviar status de startup
    send(ROBERTO_CHAT_ID, "⚔️ <b>WAR ROOM Bot online</b>\n🤖 Jaspion monitoring ativo.\n/status para ver situação atual.")

    while True:
        try:
            # Obter updates
            r = requests.get(f"{API}/getUpdates", params={
                "offset": offset, "timeout": 25, "allowed_updates": ["message", "callback_query"]
            }, timeout=35)
            
            if not r.ok:
                log.warning(f"getUpdates error: {r.status_code}")
                import time; time.sleep(5)
                continue

            updates = r.json().get("result", [])
            
            for update in updates:
                offset = update["update_id"] + 1
                
                if "callback_query" in update:
                    handle_callback(update["callback_query"])
                elif "message" in update:
                    msg = update["message"]
                    if msg.get("text", "").startswith("/"):
                        # Só responder ao Roberto
                        if msg["chat"]["id"] == ROBERTO_CHAT_ID:
                            handle_command(msg)

            # A cada ~2min: verificar alertas e decisões novas
            alert_check_counter += 1
            if alert_check_counter >= 5:
                alert_check_counter = 0
                try:
                    check_and_send_new_alerts()
                    check_and_send_new_decisions()
                except Exception as e:
                    log.error(f"Check error: {e}")

            # Daily brief às 10h ET
            now_et = datetime.now(timezone(timedelta(hours=-5)))
            if now_et.hour == 10 and now_et.minute < 2 and daily_brief_sent_hour != now_et.date():
                daily_brief_sent_hour = now_et.date()
                m = get_latest_metrics()
                send(ROBERTO_CHAT_ID, format_daily_brief(m))
                log.info("Daily brief enviado")

        except requests.exceptions.Timeout:
            pass  # Normal em long polling
        except Exception as e:
            log.error(f"Polling error: {e}")
            import time; time.sleep(5)

if __name__ == "__main__":
    run_polling()
