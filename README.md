# ⚔️ WAR ROOM — Smart Resolutions

**Dashboard interativo para controle total da operação via AI agents**

## 🚀 URLs

| Recurso | URL |
|---------|-----|
| **Dashboard** | https://idyllic-buttercream-fed1cc.netlify.app |
| **Netlify Admin** | https://app.netlify.com/projects/idyllic-buttercream-fed1cc |
| **Supabase SQL** | https://supabase.com/dashboard/project/sanmpryjkauwiiqdbhjb/sql |

## 📊 Funcionalidades

### Dashboard (React + Tailwind + Recharts)
- ✅ **Home**: KPIs em tempo real (MRR, Signups, Churn, NPS, Uptime, Revenue)
- ✅ **Charts**: Gráficos últimos 7 dias (MRR, Signups, Revenue, Engagement)
- ✅ **Decision Center**: Aprovar/Rejeitar com 1 clique + notificação Telegram
- ✅ **Alertas**: Críticos, warnings, ACK inline
- ✅ **Recomendações**: Sugestões automáticas do Jaspion
- ✅ **Reports**: Geração de Daily Brief HTML
- ✅ **Audit Trail**: Histórico completo de decisões
- ✅ **Mobile**: Responsive total + bottom nav

### Telegram Bot (@SpighelBot)
- ✅ `/brief` — Daily brief imediato
- ✅ `/decisions` — Ver pendentes
- ✅ `/alerts` — Ver alertas ativos
- ✅ `/metrics` — KPIs em tempo real
- ✅ `/status` — Status do sistema
- ✅ Botões inline [APROVAR] [REJEITAR]

## 🗄️ Setup Supabase

**AÇÃO NECESSÁRIA**: Executar o SQL de migração:

1. Acesse: https://supabase.com/dashboard/project/sanmpryjkauwiiqdbhjb/sql
2. Cole o conteúdo de `supabase/migration.sql`
3. Execute

Tabelas criadas:
- `wr_metrics` — KPIs (atualizado 5/5min)
- `wr_decisions` — Decisões pendentes
- `wr_alerts` — Alertas do sistema
- `wr_recommendations` — Recomendações do Jaspion
- `wr_daily` — Histórico diário para gráficos

## 🤖 Bot Deployment

O bot (`bot/bot.py`) requer servidor dedicado. Opções:
1. **Railway.app** (gratuito): Deploy `git push` automático
2. **Render.com**: Background worker
3. **VPS**: `nohup python3 bot.py &`

> ⚠️ Não pode rodar no mesmo Mac que o OpenClaw (conflito de polling)

## 🔄 Como adicionar métricas

Via agents (Growth, Analytics, etc):
```bash
curl -X POST "https://sanmpryjkauwiiqdbhjb.supabase.co/rest/v1/wr_metrics" \
  -H "apikey: [KEY]" \
  -H "Authorization: Bearer [KEY]" \
  -H "Content-Type: application/json" \
  -d '{"mrr": 12500, "signups_today": 8, "churn_rate": 1.5, "nps": 73, "uptime": 99.9}'
```

## 🚨 Como criar alertas

```bash
curl -X POST "https://sanmpryjkauwiiqdbhjb.supabase.co/rest/v1/wr_alerts" \
  -H "apikey: [KEY]" \
  -H "Authorization: Bearer [KEY]" \
  -H "Content-Type: application/json" \
  -d '{"type": "critical", "category": "churn", "title": "Churn spike!", "message": "5% em 24h"}'
```

## ⚡ Como criar decisão pendente

```bash
curl -X POST "https://sanmpryjkauwiiqdbhjb.supabase.co/rest/v1/wr_decisions" \
  -H "apikey: [KEY]" \
  -H "Authorization: Bearer [KEY]" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Aumentar ads budget",
    "context": "CPA $38, LTV $420, ROI 11x",
    "recommendation": "Aumentar para $1500",
    "priority": "high",
    "category": "growth"
  }'
```

## 🏗️ Arquitetura

```
Agents (Growth, Analytics, Support)
    ↓ POST via API
Supabase (wr_metrics, wr_decisions, wr_alerts)
    ↓ Realtime / polling 30s
War Room Dashboard (Netlify)
    ↓ 1-clique
Roberto aprova → Jaspion executa → resultado registrado
    ↓ Telegram
@SpighelBot notifica
```

---
*Criado por Jaspion em 25/12/2026 🎄*
