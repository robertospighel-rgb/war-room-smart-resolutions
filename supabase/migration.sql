-- ============================================================
-- WAR ROOM — Smart Resolutions
-- Supabase Migration v1.0
-- Projeto: sanmpryjkauwiiqdbhjb
-- ============================================================

-- 1. MÉTRICAS (atualizado 5/5min pelos agents)
CREATE TABLE IF NOT EXISTS wr_metrics (
  id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
  ts TIMESTAMPTZ DEFAULT now() NOT NULL,
  mrr NUMERIC(12,2) DEFAULT 0,
  signups_today INTEGER DEFAULT 0,
  signups_7d INTEGER DEFAULT 0,
  churn_rate NUMERIC(5,2) DEFAULT 0,        -- % diário
  nps NUMERIC(5,1) DEFAULT 0,
  uptime NUMERIC(5,2) DEFAULT 100,          -- %
  revenue_today NUMERIC(12,2) DEFAULT 0,
  revenue_7d NUMERIC(12,2) DEFAULT 0,
  active_users INTEGER DEFAULT 0,
  trials INTEGER DEFAULT 0,
  conversions_today INTEGER DEFAULT 0,
  arr NUMERIC(12,2) DEFAULT 0,
  source TEXT DEFAULT 'agent',
  meta JSONB
);

-- Índice para queries por tempo
CREATE INDEX IF NOT EXISTS wr_metrics_ts_idx ON wr_metrics(ts DESC);

-- 2. DECISÕES (Roberto aprova/rejeita)
CREATE TABLE IF NOT EXISTS wr_decisions (
  id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
  created_at TIMESTAMPTZ DEFAULT now() NOT NULL,
  decided_at TIMESTAMPTZ,
  title TEXT NOT NULL,
  context TEXT NOT NULL,
  recommendation TEXT NOT NULL,
  impact TEXT,
  risk TEXT,
  options JSONB,                            -- [{label, action, value}]
  status TEXT DEFAULT 'pending' CHECK (status IN ('pending','approved','rejected','info_requested')),
  decision TEXT,                            -- 'approved'/'rejected'
  decided_by TEXT DEFAULT 'Roberto',
  result TEXT,                              -- Resultado após execução
  executed_at TIMESTAMPTZ,
  agent TEXT DEFAULT 'Jaspion',
  priority TEXT DEFAULT 'medium' CHECK (priority IN ('critical','high','medium','low')),
  category TEXT DEFAULT 'growth',
  tg_message_id INTEGER                     -- ID da mensagem no Telegram
);

CREATE INDEX IF NOT EXISTS wr_decisions_status_idx ON wr_decisions(status, created_at DESC);

-- 3. ALERTAS
CREATE TABLE IF NOT EXISTS wr_alerts (
  id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
  created_at TIMESTAMPTZ DEFAULT now() NOT NULL,
  acknowledged_at TIMESTAMPTZ,
  type TEXT NOT NULL CHECK (type IN ('critical','warning','info')),
  category TEXT NOT NULL,                   -- 'churn','uptime','revenue','bug','conversion'
  title TEXT NOT NULL,
  message TEXT NOT NULL,
  value NUMERIC,                            -- Valor que triggou o alerta
  threshold NUMERIC,                        -- Threshold configurado
  status TEXT DEFAULT 'active' CHECK (status IN ('active','acknowledged','resolved')),
  acknowledged_by TEXT,
  tg_sent BOOLEAN DEFAULT false,
  meta JSONB
);

CREATE INDEX IF NOT EXISTS wr_alerts_status_idx ON wr_alerts(status, created_at DESC);

-- 4. RECOMENDAÇÕES do Jaspion
CREATE TABLE IF NOT EXISTS wr_recommendations (
  id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
  created_at TIMESTAMPTZ DEFAULT now() NOT NULL,
  title TEXT NOT NULL,
  body TEXT NOT NULL,
  impact TEXT,
  effort TEXT CHECK (effort IN ('low','medium','high')),
  priority INTEGER DEFAULT 3,
  status TEXT DEFAULT 'active' CHECK (status IN ('active','done','dismissed')),
  category TEXT DEFAULT 'growth',
  agent TEXT DEFAULT 'Jaspion',
  related_decision_id UUID REFERENCES wr_decisions(id)
);

-- 5. DADOS HISTÓRICOS para gráficos (1 entrada/dia)
CREATE TABLE IF NOT EXISTS wr_daily (
  id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
  date DATE DEFAULT CURRENT_DATE UNIQUE NOT NULL,
  mrr NUMERIC(12,2) DEFAULT 0,
  signups INTEGER DEFAULT 0,
  churned INTEGER DEFAULT 0,
  revenue NUMERIC(12,2) DEFAULT 0,
  active_users INTEGER DEFAULT 0,
  engagement NUMERIC(5,2) DEFAULT 0,        -- % usuários ativos vs total
  nps NUMERIC(5,1) DEFAULT 0,
  conversions INTEGER DEFAULT 0
);

CREATE INDEX IF NOT EXISTS wr_daily_date_idx ON wr_daily(date DESC);

-- ============================================================
-- SEEDS — Dados iniciais para demonstração
-- ============================================================

-- Métricas atuais
INSERT INTO wr_metrics (mrr, signups_today, signups_7d, churn_rate, nps, uptime, revenue_today, revenue_7d, active_users, trials, conversions_today, arr) VALUES
(12450.00, 7, 42, 1.8, 72, 99.7, 890.00, 5230.00, 134, 23, 3, 149400.00);

-- Dados históricos 7 dias
INSERT INTO wr_daily (date, mrr, signups, churned, revenue, active_users, engagement, nps, conversions) VALUES
(CURRENT_DATE - 6, 10200, 4, 1, 680, 118, 78, 70, 2),
(CURRENT_DATE - 5, 10800, 6, 0, 790, 122, 79, 71, 3),
(CURRENT_DATE - 4, 11200, 8, 2, 820, 126, 80, 72, 4),
(CURRENT_DATE - 3, 11500, 5, 1, 750, 128, 81, 71, 2),
(CURRENT_DATE - 2, 11900, 9, 1, 850, 131, 82, 73, 4),
(CURRENT_DATE - 1, 12100, 7, 0, 870, 133, 83, 72, 3),
(CURRENT_DATE,     12450, 7, 0, 890, 134, 84, 72, 3)
ON CONFLICT (date) DO NOTHING;

-- Decisões pendentes
INSERT INTO wr_decisions (title, context, recommendation, impact, risk, priority, category, options) VALUES
(
  'Aumentar budget Google Ads para $1.500/mês',
  'Campanha atual ($500/mês) está convertendo a 4.2%. Dados dos últimos 14 dias mostram CPA de $38 e LTV médio de $420. ROI atual: 11x.',
  'Aumentar para $1.500 agora. Com CPA de $38 e LTV $420, cada dólar gera $11. Oportunidade de capturar mais 25-30 signups/mês.',
  'Estimativa: +28 signups/mês → +$1.400 MRR em 2 meses',
  'Baixo. CPA validado. Budget controlado. Pode pausar a qualquer momento.',
  'high',
  'growth',
  '[{"label":"Aprovar +$1.500/mês","action":"approve_ads_1500"},{"label":"Aprovar +$1.000/mês","action":"approve_ads_1000"},{"label":"Manter atual","action":"reject"}]'
),
(
  'Lançar plano Anual com 20% desconto',
  '23 trials ativos. 8 estão no D14 sem converter. Oferecendo plano anual antecipado pode acelerar conversão e melhorar cashflow.',
  'Criar plano anual ($997/ano vs $997/12=$83.08/mês). Enviar oferta exclusiva para trials D10+. Projeção: 5-6 upgrades imediatos.',
  '+$5.000-6.000 receita imediata + redução churn (clientes anuais têm 60% menos churn)',
  'Médio. Pode descontar quem iria pagar mensal. Mitigar: oferecer só para trials, não para clientes ativos.',
  'high',
  'revenue',
  '[{"label":"Lançar plano anual","action":"launch_annual"},{"label":"Testar com 5 trials","action":"test_annual_5"},{"label":"Negar","action":"reject"}]'
);

-- Alertas
INSERT INTO wr_alerts (type, category, title, message, value, threshold) VALUES
('warning', 'churn', 'Churn spike detectado — 2 cancelamentos hoje', 'Usuários: @joao.santos e @maria.silva cancelaram nas últimas 4h. Motivo registrado: "Preço". Ambos no plano $97/mês há 45 dias.', 2, 1),
('info', 'conversion', 'Trial D14 sem converter — 3 usuários', '3 usuários chegaram ao D14 de trial sem converter. Jaspion recomenda sequência de resgate automático.', 3, 2);

-- Recomendações
INSERT INTO wr_recommendations (title, body, impact, effort, priority, category) VALUES
(
  'Sequência de resgate para trials D14+',
  'Enviar email personalizado + oferta 20% desconto no D14 para quem não converteu. Implementar em 1h com GHL automation.',
  'Estima-se 2-3 conversões adicionais/semana (+$200-300 MRR)',
  'low',
  1,
  'conversion'
),
(
  'Adicionar NPS survey no D7 do onboarding',
  'Usuários no D7 têm 3x mais probabilidade de responder e fornecer feedback acionável. Implementar com Typeform → Supabase.',
  'Dados de NPS mais precisos + identificação precoce de risco de churn',
  'low',
  2,
  'retention'
),
(
  'Dashboard de uso por feature',
  'Identificar quais features têm <20% de adoção. Features não usadas = risco de churn. Priorizar onboarding dessas features.',
  'Reduzir churn em 15-20% nos primeiros 30 dias',
  'medium',
  3,
  'product'
);
