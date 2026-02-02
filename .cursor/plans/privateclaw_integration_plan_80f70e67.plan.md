---
name: ClawShield Integration Plan
overview: Design and scaffold a new GitHub repository that integrates OpenClaw (AI assistant) with Open WebUI (web chat interface) as a glue layer, using git submodules to avoid forking, with Docker Compose for one-command deployment and OpenAI-compatible API as the integration protocol.
todos:
  - id: repo-init
    content: Initialize repository structure with submodules, directories, and .gitignore
    status: pending
  - id: config-design
    content: Design and create configuration files for OpenClaw gateway and Open WebUI
    status: pending
  - id: docker-compose
    content: Build docker-compose.yml with service definitions, networking, and volumes
    status: pending
  - id: scripts
    content: "Write glue scripts: init-submodules.sh, generate-secrets.sh, smoke-test.sh"
    status: pending
  - id: integration-tests
    content: Create Python integration test suite with pytest
    status: pending
  - id: ci-workflows
    content: Set up GitHub Actions workflows for CI, upstream checks, and security scanning
    status: pending
  - id: documentation
    content: "Write comprehensive documentation: README, ARCHITECTURE, SECURITY, UPDATING guides"
    status: pending
  - id: validation
    content: "End-to-end validation: deploy locally, run full smoke test, verify chat flow"
    status: pending
isProject: false
---

# ClawShield: Local Web UI for OpenClaw

## Executive Summary

This repository provides a secure, local-only web interface for OpenClaw agents by integrating two upstream open-source projects: OpenClaw (personal AI assistant) and Open WebUI (web chat interface).

**Integration Strategy**: Use OpenClaw's built-in OpenAI Chat Completions API endpoint as the backend for Open WebUI.

## Architecture Overview

### Integration Approach: OpenAI-Compatible API Bridge

**Chosen Strategy**: Direct Protocol Integration

```
┌─────────────────┐
│   Browser       │
└────────┬────────┘
         │ HTTPS (port 3000)
         ▼
┌─────────────────────────┐
│   Open WebUI            │
│   (Web Interface)       │
│   - Chat UI             │
│   - File upload/RAG     │
│   - Model management    │
└────────┬────────────────┘
         │ HTTP (port 18789)
         │ /gateway/openai-http-api
         ▼
┌─────────────────────────┐
│   OpenClaw Gateway      │
│   (Agent Runtime)       │
│   - OpenAI API endpoint │
│   - Authentication      │
│   - Agent execution     │
│   - Tool orchestration  │
└────────┬────────────────┘
         │
         ▼
┌─────────────────────────┐
│   LLM Provider          │
│   - OpenAI              │
│   - Anthropic           │
│   - Local models        │
│   - Custom providers    │
└─────────────────────────┘
```

**Why this approach**:

1. **Standards-based**: Uses OpenAI Chat Completions Protocol (OpenClaw's `/gateway/openai-http-api` endpoint)
2. **Zero upstream modifications**: Both projects run as-is
3. **Minimal glue code**: Configuration and environment management only
4. **Security**: OpenClaw's existing authentication protects the gateway
5. **Maintenance**: Upstream updates are simple submodule bumps
6. **Local models**: Both projects already support local LLM providers

### Alternative Approaches (Rejected)

**Option 2**: OpenResponses API

- Uses OpenClaw's `/v1/responses` endpoint
- Less standard than OpenAI API
- Similar complexity to Option 1
- **Rejected**: Less ecosystem compatibility

**Option 3**: Custom WebSocket Bridge

- Build middleware to translate WebSocket messages
- Significantly more complex
- **Rejected**: Unnecessary when standard APIs exist

## Repository Structure

```
ClawShield/
├── .github/
│   └── workflows/
│       ├── ci.yml                    # Lint, test, integration tests
│       ├── upstream-check.yml        # Weekly submodule update checks
│       └── security-scan.yml         # Trivy container scanning
├── submodules/
│   ├── openclaw/                     # Git submodule: openclaw/openclaw
│   └── open-webui/                   # Git submodule: open-webui/open-webui
├── config/
│   ├── openclaw/
│   │   ├── gateway.json              # OpenClaw gateway configuration
│   │   └── agents.json               # Agent definitions
│   └── open-webui/
│       └── webui.env                 # Open WebUI environment overrides
├── docker/
│   ├── openclaw.Dockerfile           # OpenClaw container (if needed)
│   └── healthcheck.sh                # Container health check script
├── scripts/
│   ├── init-submodules.sh           # Initialize and pin submodules
│   ├── update-submodules.sh         # Safely update submodules
│   ├── generate-secrets.sh          # Generate auth tokens and secrets
│   ├── validate-config.sh           # Validate configuration files
│   └── smoke-test.sh                # End-to-end smoke test
├── tests/
│   ├── integration/
│   │   ├── test_chat_flow.py        # Full chat request/response test
│   │   └── test_auth.py             # Authentication tests
│   └── fixtures/
│       └── test_messages.json       # Test message payloads
├── docs/
│   ├── ARCHITECTURE.md              # Detailed architecture documentation
│   ├── SECURITY.md                  # Threat model and security practices
│   ├── UPDATING.md                  # Guide for updating submodules
│   └── TROUBLESHOOTING.md           # Common issues and solutions
├── .env.example                      # Template for required secrets
├── .gitignore
├── .gitmodules                       # Git submodule configuration
├── docker-compose.yml               # Main orchestration file
├── docker-compose.override.yml.example  # Local dev overrides
├── LICENSE
└── README.md                         # User-facing documentation
```

## Docker Compose Architecture

### Services

```yaml
services:
  openclaw:
    # Uses official OpenClaw image OR builds from submodule
    image: openclaw/openclaw:latest
    container_name: ClawShield-openclaw
    environment:
      - OPENCLAW_GATEWAY_PORT=18789
      - OPENCLAW_GATEWAY_AUTH_MODE=token
      - OPENCLAW_GATEWAY_TOKEN_FILE=/run/secrets/gateway_token
      - OPENCLAW_HTTP_ENDPOINTS_OPENAI_ENABLED=true
      - OPENCLAW_MODEL_PROVIDER=${LLM_PROVIDER:-openai}
      - OPENCLAW_API_KEY_FILE=/run/secrets/llm_api_key
    volumes:
      - openclaw-data:/root/clawd
      - ./config/openclaw:/config:ro
    secrets:
      - gateway_token
      - llm_api_key
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:18789/health"]
      interval: 10s
      timeout: 5s
      retries: 3
    networks:
      - ClawShield-net
    restart: unless-stopped

  open-webui:
    image: ghcr.io/open-webui/open-webui:main
    container_name: ClawShield-webui
    ports:
      - "3000:8080"
    environment:
      - WEBUI_AUTH=true
      - OPENAI_API_BASE_URL=http://openclaw:18789/gateway/openai-http-api
      - OPENAI_API_KEY_FILE=/run/secrets/gateway_token
      - ENABLE_RAG=true
      - ENABLE_IMAGE_GENERATION=false
    volumes:
      - webui-data:/app/backend/data
      - ./config/open-webui:/config:ro
    secrets:
      - gateway_token
    depends_on:
      openclaw:
        condition: service_healthy
    networks:
      - ClawShield-net
    restart: unless-stopped

networks:
  ClawShield-net:
    driver: bridge
    internal: false  # Allow internet access for LLM providers

volumes:
  openclaw-data:
    driver: local
  webui-data:
    driver: local

secrets:
  gateway_token:
    file: ./secrets/gateway_token.txt
  llm_api_key:
    file: ./secrets/llm_api_key.txt
```

### Port Mapping


| Service          | Internal Port | External Port | Purpose                   |
| ---------------- | ------------- | ------------- | ------------------------- |
| OpenClaw Gateway | 18789         | Not exposed   | Internal API only         |
| Open WebUI       | 8080          | 3000          | User-facing web interface |


## Git Submodule Management

### Initial Setup

`[scripts/init-submodules.sh](scripts/init-submodules.sh)`:

```bash
#!/bin/bash
set -euo pipefail

# Initialize submodules
git submodule update --init --recursive

# Pin to specific tested commits
cd submodules/openclaw
git checkout v2.1.0  # Replace with specific commit/tag
cd ../open-webui
git checkout v0.3.15  # Replace with specific commit/tag
cd ../..

# Record the pinned versions
git add submodules/
echo "Submodules initialized and pinned to tested versions"
```

### Update Workflow

`[scripts/update-submodules.sh](scripts/update-submodules.sh)`:

```bash
#!/bin/bash
set -euo pipefail

SUBMODULE=$1  # "openclaw" or "open-webui"
NEW_VERSION=$2  # Tag or commit hash

echo "Updating $SUBMODULE to $NEW_VERSION..."

cd submodules/$SUBMODULE
git fetch origin
git checkout $NEW_VERSION
cd ../..

# Run validation
./scripts/validate-config.sh
docker-compose build --no-cache $SUBMODULE
docker-compose up -d

# Run smoke tests
./scripts/smoke-test.sh

if [ $? -eq 0 ]; then
    git add submodules/$SUBMODULE
    git commit -m "chore: update $SUBMODULE to $NEW_VERSION"
    echo "✓ Update successful and validated"
else
    echo "✗ Smoke test failed - rolling back"
    git submodule update --init submodules/$SUBMODULE
    exit 1
fi
```

## Implementation Tasks (Milestone #1)

### Phase 1: Repository Setup

- Initialize Git repository with proper `.gitignore`
- Add upstream projects as git submodules pinned to stable versions
- Create directory structure for config, scripts, docs
- Set up `.env.example` with all required variables
- Write initial README with quickstart instructions

### Phase 2: Configuration Layer

- Design OpenClaw gateway configuration (enable OpenAI endpoint, auth mode)
- Design Open WebUI environment configuration (API base URL, auth token)
- Create secrets management scripts (`generate-secrets.sh`)
- Write config validation script
- Document all configuration options in `docs/ARCHITECTURE.md`

### Phase 3: Docker Integration

- Create `docker-compose.yml` with both services
- Configure networking (internal bridge network)
- Set up volumes for persistent data
- Implement health checks for OpenClaw gateway
- Configure secrets management (Docker secrets or env files)
- Add override file example for local development

### Phase 4: Glue Scripts

- Write submodule initialization script
- Write submodule update script with validation
- Create smoke test script (send test message, verify response)
- Build container health check script
- Add troubleshooting helper scripts

### Phase 5: Testing & Validation

- Create integration test suite (Python + pytest)
- Test: Full chat request/response flow
- Test: Authentication with valid/invalid tokens
- Test: Model listing from OpenClaw
- Test: Error handling and retries
- Set up local test runner

### Phase 6: CI/CD Pipeline

- GitHub Actions: Lint and validate configs
- GitHub Actions: Build Docker images
- GitHub Actions: Run integration smoke tests
- GitHub Actions: Weekly upstream version checks
- GitHub Actions: Security scanning (Trivy)
- Configure PR checks and merge requirements

### Phase 7: Documentation

- Write comprehensive README (quickstart, architecture, security)
- Document threat model and security posture in `SECURITY.md`
- Create upstream update guide in `UPDATING.md`
- Write troubleshooting guide
- Add architecture diagrams (mermaid or ASCII)
- Document contribution guidelines

### Phase 8: Polish & Release

- Add LICENSE file (MIT or Apache 2.0)
- Create GitHub issue templates
- Set up GitHub Discussions
- Tag initial release (v0.1.0)
- Create release notes with known limitations

## Security Design

### Threat Model

**In Scope**: Local-only deployment protecting against:

- Unauthorized access to OpenClaw gateway
- Secrets exposure in version control
- Container escape or privilege escalation
- Upstream supply chain attacks (pinned submodules)

**Out of Scope**:

- Remote/internet-facing deployments (future enhancement)
- Multi-tenancy (single user assumed)
- DDoS protection (local network only)

### Security Measures

1. **Authentication**: OpenClaw gateway token required for all API calls
2. **Secrets Management**: No secrets in git; use Docker secrets or `.env` (gitignored)
3. **Network Isolation**: Bridge network, minimal port exposure
4. **Submodule Pinning**: Explicit commit hashes prevent supply chain attacks
5. **Least Privilege**: Containers run as non-root where possible
6. **Security Scanning**: Trivy scans in CI for vulnerabilities
7. **Update Validation**: Automated tests before accepting upstream updates

### Required Environment Variables

From `[.env.example](.env.example)`:

```bash
# OpenClaw Configuration
OPENCLAW_GATEWAY_TOKEN=<generate_with_openssl_rand>
OPENCLAW_MODEL_PROVIDER=openai  # or anthropic, local, etc.
OPENCLAW_API_KEY=<your_llm_provider_api_key>

# Open WebUI Configuration
WEBUI_SECRET_KEY=<generate_with_openssl_rand>
WEBUI_AUTH=true

# Optional: Local Model Configuration
OLLAMA_BASE_URL=http://host.docker.internal:11434
```

## CI/CD Workflows

### 1. CI Pipeline (`.github/workflows/ci.yml`)

**Triggers**: PR, push to main

**Steps**:

- Checkout with submodules
- Validate configuration files (JSON schema)
- Lint shell scripts (shellcheck)
- Build Docker images
- Start services with docker-compose
- Run integration smoke tests
- Tear down environment

### 2. Upstream Check (`.github/workflows/upstream-check.yml`)

**Triggers**: Weekly schedule, manual dispatch

**Steps**:

- Check for new OpenClaw releases
- Check for new Open WebUI releases
- If updates found:
  - Create feature branch
  - Update submodule pointers
  - Run full test suite
  - Open PR with update details and changelog
  - Label as "dependencies" and "automated"

### 3. Security Scan (`.github/workflows/security-scan.yml`)

**Triggers**: Daily schedule, PR to main

**Steps**:

- Scan Docker images with Trivy
- Check for high/critical vulnerabilities
- Report findings as GitHub Security Advisories
- Fail PR if critical vulnerabilities found

## README Template

```markdown
# ClawShield 🔒

> Secure local web interface for OpenClaw AI agents

[![CI](https://github.com/yourusername/ClawShield/workflows/CI/badge.svg)](https://github.com/yourusername/ClawShield/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## What is ClawShield?

ClawShield provides a **beautiful, modern web interface** for interacting with [OpenClaw](https://github.com/openclaw/openclaw) AI agents through [Open WebUI](https://github.com/open-webui/open-webui). It's designed for **privacy-first, local-only deployments** where your conversations never leave your machine.

**Key Features**:
- 🔒 **Local-only**: All data stays on your machine
- 🚀 **One-command setup**: `docker-compose up -d`
- 🎨 **Modern UI**: Clean, responsive web interface
- 🔌 **Flexible backends**: OpenAI, Anthropic, local models (Ollama, Llama.cpp)
- 🔐 **Secure by default**: Token-based authentication
- 📦 **No forking**: Upstream projects as git submodules

## Quickstart

### Prerequisites
- Docker & Docker Compose
- Git
- An LLM API key (OpenAI, Anthropic, etc.) OR local model setup

### Installation

1. **Clone with submodules**:
   ```bash
   git clone --recursive https://github.com/yourusername/ClawShield.git
   cd ClawShield
```

1. **Generate secrets**:
  ```bash
   ./scripts/generate-secrets.sh
  ```
2. **Configure environment**:
  ```bash
   cp .env.example .env
   # Edit .env and add your LLM API key
  ```
3. **Start services**:
  ```bash
   docker-compose up -d
  ```
4. **Access the UI**:
  Open [http://localhost:3000](http://localhost:3000)

**That's it!** You should see the Open WebUI interface connected to your OpenClaw agent.

## Architecture

```
Browser → Open WebUI (port 3000) → OpenClaw Gateway → LLM Provider
              ↓                           ↓
         Web Interface              Agent Runtime
```

Open WebUI connects to OpenClaw's OpenAI-compatible API endpoint. OpenClaw handles agent execution, tool orchestration, and LLM provider integration.

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for detailed design.

## Security

**Threat Model**: ClawShield is designed for **local-only, single-user** deployments.

- ✅ Authentication via gateway tokens
- ✅ No secrets in version control
- ✅ Container isolation
- ✅ Pinned dependency versions
- ❌ Not designed for internet-facing deployments (yet)

See [docs/SECURITY.md](docs/SECURITY.md) for full threat model.

## Updating Upstream Projects

OpenClaw and Open WebUI are fast-moving projects. To safely update:

```bash
./scripts/update-submodules.sh openclaw v2.2.0
./scripts/update-submodules.sh open-webui v0.4.0
```

This runs validation and smoke tests before committing.

See [docs/UPDATING.md](docs/UPDATING.md) for details.

## Troubleshooting

**UI can't connect to OpenClaw**:

- Check OpenClaw container logs: `docker-compose logs openclaw`
- Verify gateway token matches in both containers
- Ensure OpenAI endpoint is enabled in OpenClaw config

**Authentication errors**:

- Regenerate secrets: `./scripts/generate-secrets.sh`
- Restart services: `docker-compose restart`

See [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) for more.

## Contributing

Contributions welcome! This is a glue layer, so we focus on:

- Configuration improvements
- Integration tests
- Documentation
- Upstream update automation

Please don't submit PRs that modify OpenClaw or Open WebUI code directly.

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## License

MIT License - see [LICENSE](LICENSE)

**Upstream Projects**:

- OpenClaw: MIT License
- Open WebUI: MIT License

## Acknowledgments

Built on the shoulders of giants:

- [OpenClaw](https://github.com/openclaw/openclaw) - Personal AI assistant framework
- [Open WebUI](https://github.com/open-webui/open-webui) - ChatGPT-style web interface

```

## Development Workflow

### Local Development Setup

1. Clone repository with submodules
2. Run `./scripts/init-submodules.sh`
3. Copy `docker-compose.override.yml.example` to `docker-compose.override.yml`
4. Configure local overrides (mount source code, enable debug logging)
5. Run `docker-compose up` (foreground for logs)

### Testing Changes

1. Make configuration changes
2. Run `./scripts/validate-config.sh`
3. Restart affected services: `docker-compose restart <service>`
4. Run smoke tests: `./scripts/smoke-test.sh`
5. Check logs: `docker-compose logs -f`

### Submitting Updates

1. Create feature branch
2. Make changes (config, scripts, docs only - not submodule code)
3. Run full test suite locally
4. Open PR with detailed description
5. Wait for CI to pass
6. Merge after review

## Future Enhancements (Post-Milestone #1)

- Multi-agent support (route to different OpenClaw agents)
- Remote access via Tailscale/VPN integration
- Advanced RAG with OpenClaw's knowledge base
- Voice interface integration
- Mobile app support (iOS/Android)
- Deployment guides for cloud VMs (with security hardening)
- Prometheus metrics and Grafana dashboards
- Backup/restore automation
```

