-- ESX Platform PostgreSQL Database Schema
-- Ethiopian Securities Exchange Automated Trading System

-- Enable extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";
CREATE EXTENSION IF NOT EXISTS "btree_gin";

-- ============================================================================
-- USERS & AUTHENTICATION
-- ============================================================================

CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) UNIQUE NOT NULL,
    phone VARCHAR(20) UNIQUE,
    full_name VARCHAR(255) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    kyc_status VARCHAR(50) DEFAULT 'pending',
    fayda_id VARCHAR(255) UNIQUE,
    national_id_number VARCHAR(255),
    tax_id VARCHAR(255),
    account_type VARCHAR(50) DEFAULT 'retail',
    account_status VARCHAR(50) DEFAULT 'active',
    date_of_birth DATE,
    country VARCHAR(100) DEFAULT 'ET',
    city VARCHAR(100),
    address TEXT,
    email_verified BOOLEAN DEFAULT false,
    phone_verified BOOLEAN DEFAULT false,
    two_factor_enabled BOOLEAN DEFAULT false,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP
);

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_kyc_status ON users(kyc_status);
CREATE INDEX idx_users_created_at ON users(created_at DESC);

-- ============================================================================
-- WALLETS & LEDGERS
-- ============================================================================

CREATE TABLE IF NOT EXISTS user_wallets (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    currency VARCHAR(10) DEFAULT 'ETB',
    balance DECIMAL(20, 2) DEFAULT 0.00,
    available_balance DECIMAL(20, 2) DEFAULT 0.00,
    reserved_balance DECIMAL(20, 2) DEFAULT 0.00,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_user_wallets_user_id ON user_wallets(user_id);

CREATE TABLE IF NOT EXISTS wallet_ledger (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    wallet_id UUID NOT NULL REFERENCES user_wallets(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    transaction_type VARCHAR(50) NOT NULL,
    amount DECIMAL(20, 2) NOT NULL,
    balance_before DECIMAL(20, 2),
    balance_after DECIMAL(20, 2),
    reference_id VARCHAR(255),
    description TEXT,
    status VARCHAR(50) DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_wallet_ledger_wallet_id ON wallet_ledger(wallet_id);
CREATE INDEX idx_wallet_ledger_user_id ON wallet_ledger(user_id);
CREATE INDEX idx_wallet_ledger_created_at ON wallet_ledger(created_at DESC);

-- ============================================================================
-- MARKET DATA
-- ============================================================================

CREATE TABLE IF NOT EXISTS securities (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    symbol VARCHAR(20) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    sector VARCHAR(100),
    market_cap DECIMAL(20, 2),
    listed_shares BIGINT,
    isin_code VARCHAR(50),
    currency VARCHAR(10) DEFAULT 'ETB',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_securities_symbol ON securities(symbol);

CREATE TABLE IF NOT EXISTS market_ticks (
    id BIGSERIAL PRIMARY KEY,
    security_id UUID NOT NULL REFERENCES securities(id) ON DELETE CASCADE,
    symbol VARCHAR(20) NOT NULL,
    open_price DECIMAL(15, 2),
    high_price DECIMAL(15, 2),
    low_price DECIMAL(15, 2),
    close_price DECIMAL(15, 2),
    last_price DECIMAL(15, 2),
    volume BIGINT DEFAULT 0,
    value DECIMAL(20, 2) DEFAULT 0,
    tick_time TIMESTAMP NOT NULL,
    date DATE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_market_ticks_symbol ON market_ticks(symbol);
CREATE INDEX idx_market_ticks_tick_time ON market_ticks(tick_time DESC);
CREATE INDEX idx_market_ticks_date ON market_ticks(date DESC);

-- ============================================================================
-- TECHNICAL INDICATORS
-- ============================================================================

CREATE TABLE IF NOT EXISTS technical_indicators (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    security_id UUID NOT NULL REFERENCES securities(id) ON DELETE CASCADE,
    symbol VARCHAR(20) NOT NULL,
    sma_20 DECIMAL(15, 2),
    sma_50 DECIMAL(15, 2),
    sma_200 DECIMAL(15, 2),
    ema_12 DECIMAL(15, 2),
    ema_26 DECIMAL(15, 2),
    rsi_14 DECIMAL(5, 2),
    macd DECIMAL(15, 4),
    macd_signal DECIMAL(15, 4),
    macd_histogram DECIMAL(15, 4),
    bollinger_upper DECIMAL(15, 2),
    bollinger_middle DECIMAL(15, 2),
    bollinger_lower DECIMAL(15, 2),
    atr_14 DECIMAL(15, 4),
    obv BIGINT,
    volume_sma_20 BIGINT,
    signal_type VARCHAR(50),
    signal_strength DECIMAL(5, 2),
    calculated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_technical_indicators_symbol ON technical_indicators(symbol);
CREATE INDEX idx_technical_indicators_signal_type ON technical_indicators(signal_type);

-- ============================================================================
-- TRADING ORDERS
-- ============================================================================

CREATE TABLE IF NOT EXISTS trade_orders (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    security_id UUID NOT NULL REFERENCES securities(id) ON DELETE CASCADE,
    symbol VARCHAR(20) NOT NULL,
    order_type VARCHAR(50) NOT NULL,
    order_status VARCHAR(50) DEFAULT 'pending',
    quantity BIGINT NOT NULL,
    unit_price DECIMAL(15, 2) NOT NULL,
    total_value DECIMAL(20, 2) GENERATED ALWAYS AS (quantity * unit_price) STORED,
    validity_type VARCHAR(50) DEFAULT 'day',
    valid_until TIMESTAMP,
    filled_quantity BIGINT DEFAULT 0,
    average_filled_price DECIMAL(15, 2),
    filled_at TIMESTAMP,
    commission_rate DECIMAL(5, 4) DEFAULT 0.001,
    commission_amount DECIMAL(20, 2) GENERATED ALWAYS AS (quantity * unit_price * commission_rate) STORED,
    order_source VARCHAR(50) DEFAULT 'web',
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_trade_orders_user_id ON trade_orders(user_id);
CREATE INDEX idx_trade_orders_symbol ON trade_orders(symbol);
CREATE INDEX idx_trade_orders_status ON trade_orders(order_status);
CREATE INDEX idx_trade_orders_created_at ON trade_orders(created_at DESC);

-- ============================================================================
-- PAYMENTS & TRANSACTIONS
-- ============================================================================

CREATE TABLE IF NOT EXISTS payments (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    amount DECIMAL(20, 2) NOT NULL,
    currency VARCHAR(10) DEFAULT 'ETB',
    payment_type VARCHAR(50) NOT NULL,
    payment_method VARCHAR(50),
    status VARCHAR(50) DEFAULT 'pending',
    gateway_transaction_id VARCHAR(255) UNIQUE,
    gateway_reference_code VARCHAR(255),
    webhook_received BOOLEAN DEFAULT false,
    webhook_verified BOOLEAN DEFAULT false,
    bank_account_number VARCHAR(50),
    bank_name VARCHAR(100),
    account_holder_name VARCHAR(255),
    description TEXT,
    error_message TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_payments_user_id ON payments(user_id);
CREATE INDEX idx_payments_status ON payments(status);
CREATE INDEX idx_payments_gateway_transaction_id ON payments(gateway_transaction_id);
CREATE INDEX idx_payments_created_at ON payments(created_at DESC);

-- ============================================================================
-- PORTFOLIO & HOLDINGS
-- ============================================================================

CREATE TABLE IF NOT EXISTS portfolio_holdings (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    security_id UUID NOT NULL REFERENCES securities(id) ON DELETE CASCADE,
    symbol VARCHAR(20) NOT NULL,
    quantity BIGINT NOT NULL,
    average_buy_price DECIMAL(15, 2),
    current_price DECIMAL(15, 2),
    total_cost DECIMAL(20, 2),
    current_value DECIMAL(20, 2) GENERATED ALWAYS AS (quantity * current_price) STORED,
    unrealized_gain_loss DECIMAL(20, 2) GENERATED ALWAYS AS (current_value - total_cost) STORED,
    first_acquired_at TIMESTAMP,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_portfolio_holdings_user_id ON portfolio_holdings(user_id);
CREATE INDEX idx_portfolio_holdings_symbol ON portfolio_holdings(symbol);

-- ============================================================================
-- ALERTS & NOTIFICATIONS
-- ============================================================================

CREATE TABLE IF NOT EXISTS user_alerts (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    security_id UUID REFERENCES securities(id) ON DELETE CASCADE,
    alert_type VARCHAR(50) NOT NULL,
    threshold_value DECIMAL(15, 2),
    is_active BOOLEAN DEFAULT true,
    notify_email BOOLEAN DEFAULT true,
    notify_sms BOOLEAN DEFAULT false,
    notify_push BOOLEAN DEFAULT false,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_user_alerts_user_id ON user_alerts(user_id);

CREATE TABLE IF NOT EXISTS notifications (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    notification_type VARCHAR(50),
    title VARCHAR(255),
    message TEXT,
    is_read BOOLEAN DEFAULT false,
    read_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_notifications_user_id ON notifications(user_id);
CREATE INDEX idx_notifications_created_at ON notifications(created_at DESC);

-- ============================================================================
-- AUDIT & COMPLIANCE
-- ============================================================================

CREATE TABLE IF NOT EXISTS audit_log (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE SET NULL,
    action VARCHAR(100) NOT NULL,
    resource_type VARCHAR(100),
    resource_id VARCHAR(255),
    old_value JSONB,
    new_value JSONB,
    ip_address INET,
    user_agent TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_audit_log_user_id ON audit_log(user_id);
CREATE INDEX idx_audit_log_created_at ON audit_log(created_at DESC);

-- ============================================================================
-- SYSTEM CONFIGURATION
-- ============================================================================

CREATE TABLE IF NOT EXISTS system_config (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    config_key VARCHAR(255) UNIQUE NOT NULL,
    config_value TEXT,
    description TEXT,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_system_config_key ON system_config(config_key);

INSERT INTO system_config (config_key, config_value, description) VALUES
('trading_commission_rate', '0.001', 'Default trading commission rate (0.1%)'),
('min_order_value', '100', 'Minimum order value in ETB'),
('max_order_value', '10000000', 'Maximum order value in ETB'),
('market_open_time', '10:00:00', 'Market opening time (EAT)'),
('market_close_time', '16:00:00', 'Market closing time (EAT)'),
('maintenance_mode', 'false', 'System maintenance mode')
ON CONFLICT (config_key) DO NOTHING;

-- ============================================================================
-- INSERT SAMPLE DATA FOR TESTING
-- ============================================================================

INSERT INTO securities (symbol, name, sector, listed_shares) VALUES
('DASHEN', 'Dashen Bank SC', 'Banking', 100000000),
('MIDROC', 'Midroc Gold', 'Mining', 50000000),
('AWASH', 'Awash International Bank', 'Banking', 80000000),
('ETHIO', 'Ethiopian Airlines', 'Aviation', 60000000),
('ADDIS', 'Addis Pharma', 'Pharmaceuticals', 40000000)
ON CONFLICT (symbol) DO NOTHING;
