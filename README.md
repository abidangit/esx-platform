# ESX Platform - Ethiopian Securities Exchange Automated Trading System

A comprehensive, microservices-based fintech platform for automated analytics, trading, and portfolio management on the Ethiopian Securities Exchange (ESX).

## Project Structure

```
esx-platform/
├── database/           # PostgreSQL schema & migrations
├── scraper/            # ESX data ingestion service
├── analytics/          # Time-series analysis & indicators
├── api/                # FastAPI backend (trading, payments, KYC)
├── ui/                 # Streamlit dashboard
├── docker-compose.yml  # Local development orchestration
└── deploy/             # Production deployment scripts
```

## Quick Start (Local Development)

### Prerequisites
- Docker & Docker Compose
- Python 3.10+
- PostgreSQL 14+

### Run Locally

```bash
# Clone repository
git clone https://github.com/abidangit/esx-platform.git
cd esx-platform

# Start all services
docker compose up --build -d

# Verify services
docker compose ps

# Access dashboard
open http://localhost:8501
```

## Production Deployment (Oracle Linux)

See `deploy/ORACLE_LINUX_SETUP.sh` for complete server configuration.

```bash
scp -r . user@your-oracle-server:/opt/esx-platform
ssh user@your-oracle-server
cd /opt/esx-platform
bash deploy/ORACLE_LINUX_SETUP.sh
docker compose up -d
```

## Key Features

- ✅ Real-time ESX market data ingestion
- ✅ Advanced technical analysis indicators
- ✅ Automated trading signals
- ✅ Payment gateway integration (Chapa, Telebirr, CBE Birr)
- ✅ KYC/AML compliance (Fayda ID integration)
- ✅ Multi-user wallet & ledger system
- ✅ RESTful API for integrations
- ✅ Docker containerization for scalability

## Compliance

This platform aligns with:
- **ECMA Proclamation No. 1248/2021** (Ethiopian Capital Market Authority)
- **FIX Protocol** for financial data feeds
- **PCI DSS** for payment processing
- **KYC/AML** regulatory requirements

## Development Phases

1. **Phase 1** (Weeks 1-2): Local development & Docker verification
2. **Phase 2** (Week 3): Production deployment on Oracle Linux
3. **Phase 3** (Weeks 4-6): ESX feed integration (FIX Protocol)
4. **Phase 4** (Weeks 7-8): Payment gateway integration
5. **Phase 5** (Ongoing): Legal & ECMA compliance
6. **Phase 6** (Post-launch): B2C/B2B scaling

## Documentation

- [API Documentation](./docs/API.md)
- [Database Schema](./database/SCHEMA.md)
- [Deployment Guide](./deploy/README.md)
- [Contributing Guidelines](./CONTRIBUTING.md)

## License

Proprietary - Ethiopian Securities Exchange Platform

## Contact

For questions or deployment support: abidangit@github.com
