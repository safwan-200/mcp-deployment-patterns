# MCP Server Deployment Patterns

**Author:** Safwan Hussain

**Date:** December 2, 2026

**Last Updated:** December 16, 2026

## Project Overview

A practical investigation of Model Context Protocol (MCP) server deployment patterns using Python and FastMCP.

The project demonstrates local and remote communication, bearer token authentication, multi-tenant isolation, and per-tenant rate limiting.

## Features

- Local MCP server using stdio
- Streamable HTTP deployment
- Environment-based bearer token authentication
- Automated unauthorized access rejection tests
- Multi-tenant access control
- Cross-tenant access prevention
- Independent tenant rate limiting
- Automated pytest integration testing
- Cross-platform GitHub Actions workflow
- Production reference architecture

## Technology Stack

- Python 3.12
- FastMCP 4.2.6
- Uvicorn
- HTTPX
- pytest 9.2.0
- GitHub Actions
- PowerShell and Bash
- MCP Inspector (optional)

## Project Structure

| File | Description |
|---|---|
| server.py | Local stdio MCP server |
| server_http.py | Streamable HTTP server |
| server_auth.py | Bearer-authenticated server |
| server_multitenant.py | Multi-tenant MCP server |
| server_ratelimit.py | Rate-limited MCP server |
| test_http.py | HTTP connectivity and tool execution tests |
| test_auth.py | Valid authentication test |
| test_auth_negative.py | Missing and invalid token tests |
| test_multitenant.py | Tenant isolation tests |
| test_ratelimit.py | Rate-limiting tests |
| test_integration.py | Automated server lifecycle and integration tests |
| pytest.ini | Pytest discovery configuration |
| requirements.txt | Runtime dependencies |
| requirements-dev.txt | Development and testing dependencies |
| .github/workflows/ci.yml | Cross-platform CI workflow |
| research-report.md | Research and experimental results |
| .gitignore | Git exclusion rules |

## Quick Start

Clone the repository:

```bash
git clone https://github.com/safwan-200/mcp-deployment-patterns.git
cd mcp-deployment-patterns
```

### Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pytest -v
```

### Linux and macOS (Bash)

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pip check
python -m pytest -v
```

The Windows-specific pywin32 dependency is conditionally installed only on Windows.

The automated suite generates temporary credentials, starts each server, runs the corresponding tests, and stops the server afterward.

Node.js and MCP Inspector are not required for automated testing.

## 1. Local MCP Server

MCP Inspector is optional and requires Node.js and npm.

### Windows

```powershell
npx.cmd -y @modelcontextprotocol/inspector .\.venv\Scripts\python.exe server.py
```

### Linux and macOS

```bash
npx -y @modelcontextprotocol/inspector python server.py
```

Available tools:

- add
- health_check
- get_environment

## 2. Streamable HTTP Server

Endpoint: http://127.0.0.1:8000/mcp

### Windows

```powershell
$server = Start-Process -FilePath ".\.venv\Scripts\python.exe" -ArgumentList "server_http.py" -PassThru
try {
    Start-Sleep -Seconds 5
    .\.venv\Scripts\python.exe test_http.py
} finally {
    Stop-Process -Id $server.Id -ErrorAction SilentlyContinue
}
```

### Linux and macOS

```bash
(
    python server_http.py &
    SERVER_PID=$!
    trap 'kill "$SERVER_PID" 2>/dev/null || true' EXIT
    sleep 5
    python test_http.py
)
```

The test verifies tool discovery and successful calculator execution.

## 3. Bearer Token Authentication

Endpoint: http://127.0.0.1:8001/mcp

Generate temporary credentials using environment variables. The server and client inherit the same token from the parent shell.

### Windows

```powershell
$env:MCP_AUTH_TOKEN = .\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(32))"

$server = Start-Process -FilePath ".\.venv\Scripts\python.exe" -ArgumentList "server_auth.py" -PassThru

try {
    Start-Sleep -Seconds 5
    .\.venv\Scripts\python.exe test_auth.py
    .\.venv\Scripts\python.exe test_auth_negative.py
} finally {
    Stop-Process -Id $server.Id -ErrorAction SilentlyContinue
    Remove-Item Env:MCP_AUTH_TOKEN -ErrorAction SilentlyContinue
}
```

### Linux and macOS

```bash
(
    export MCP_AUTH_TOKEN=$(python -c "import secrets; print(secrets.token_urlsafe(32))")

    python server_auth.py &
    SERVER_PID=$!
    trap 'kill "$SERVER_PID" 2>/dev/null || true' EXIT

    sleep 5
    python test_auth.py
    python test_auth_negative.py
)
```

Expected results:

| Scenario | Expected outcome |
|---|---|
| Valid token | Successful tool execution |
| Missing token | HTTP 401 Unauthorized |
| Invalid token | HTTP 401 Unauthorized |

The authentication client reads MCP_AUTH_TOKEN directly from the environment. No manual token entry is required.

Never copy authentication secrets to the clipboard, print them in logs, or commit them to source control.

Environment variables are suitable for this local demonstration. Production deployments should use managed secrets and appropriate access controls.

## 4. Multi-Tenant Server

Endpoint: http://127.0.0.1:8002/mcp

### Windows

```powershell
$env:TENANT_A_TOKEN = .\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(32))"
$env:TENANT_B_TOKEN = .\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(32))"

$server = Start-Process -FilePath ".\.venv\Scripts\python.exe" -ArgumentList "server_multitenant.py" -PassThru

try {
    Start-Sleep -Seconds 5
    .\.venv\Scripts\python.exe test_multitenant.py
} finally {
    Stop-Process -Id $server.Id -ErrorAction SilentlyContinue
    Remove-Item Env:TENANT_A_TOKEN,Env:TENANT_B_TOKEN -ErrorAction SilentlyContinue
}
```

### Linux and macOS

```bash
(
    export TENANT_A_TOKEN=$(python -c "import secrets; print(secrets.token_urlsafe(32))")
    export TENANT_B_TOKEN=$(python -c "import secrets; print(secrets.token_urlsafe(32))")

    python server_multitenant.py &
    SERVER_PID=$!
    trap 'kill "$SERVER_PID" 2>/dev/null || true' EXIT

    sleep 5
    python test_multitenant.py
)
```

Expected results:

- Correct tenant data returned
- Own-tenant access allowed
- Cross-tenant access denied
- Unauthenticated access rejected

## 5. Rate-Limited MCP Server

Endpoint: http://127.0.0.1:8003/mcp

Run the rate-limiting integration test independently.

### Windows

```powershell
.\.venv\Scripts\python.exe -m pytest -v -k server_ratelimit
```

### Linux and macOS

```bash
python -m pytest -v -k server_ratelimit
```

Rate-limiting configuration:

- Maximum of five protected tool calls per tenant
- Sliding window of 60 seconds
- Independent tenant request histories
- Thread-safe, process-local request tracking

Expected results:

- First five requests allowed
- Sixth request rejected
- Other tenant remains unaffected
- Access restored after the rate-limit window expires

The integration test waits 61 seconds to verify recovery.

### MCP Tool Errors versus HTTP 429

The original implementation raised RuntimeError. The revised implementation uses FastMCP's native ToolError for rate-limit violations.

FastMCP 4.2.6 exposes ToolError for tool-operation failures. Inspection of this exception did not reveal a direct interface for specifying HTTP response status codes or headers.

The current implementation therefore returns an MCP tool-level error rather than HTTP 429 Too Many Requests. It does not return a Retry-After header.

FastMCP supports custom HTTP middleware, so HTTP-level rate limiting is not inherently impossible. It is outside the scope of this implementation.

Production deployments should consider an authenticated API gateway or custom HTTP middleware that returns HTTP 429 and Retry-After for applicable transport-level limits.

Distributed deployments should use shared rate-limit storage, such as Redis, rather than independent in-memory counters.

## 6. Automated Testing and Continuous Integration

The pytest integration suite automatically:

- Generates temporary authentication credentials.
- Checks that the required server ports are available.
- Starts each server as a subprocess.
- Waits for server readiness.
- Executes the corresponding functional tests.
- Enforces subprocess timeouts.
- Stops servers after testing, including when tests fail.

Fresh server processes prevent residual rate-limit history from affecting subsequent integration runs.

GitHub Actions is configured to execute the suite on:

- Ubuntu Linux
- Windows
- macOS

The workflow runs on pushes, pull requests, and manual dispatch.

It installs dependencies, checks dependency consistency, and executes pytest without Node.js or MCP Inspector.

Cross-platform CI results must be verified after the workflow runs on GitHub.

## Experimental Results

### Original Functional Experiments

| Experiment | Result |
|---|---|
| Local MCP connectivity | PASS |
| Tool discovery and execution | PASS |
| Streamable HTTP connectivity | PASS |
| Missing token rejection | PASS |
| Invalid token rejection | PASS |
| Valid token authentication | PASS |
| Tenant data isolation | PASS |
| Cross-tenant access prevention | PASS |
| Per-tenant rate limiting | PASS |
| Rate-limit recovery | PASS |

### Revision Validation - December 16, 2026

Environment: Windows, Python 3.12.10, FastMCP 4.2.6, pytest 9.2.0.

| Automated integration case | Result |
|---|---|
| Streamable HTTP | PASS |
| Valid and negative authentication | PASS |
| Multi-tenant isolation | PASS |
| Rate limiting and recovery | PASS |

Full integration suite: 4 passed in 80.65 seconds.

After replacing RuntimeError with ToolError, the targeted rate-limiting integration test passed in 66.92 seconds.

Cross-platform CI validation passed on Ubuntu, Windows, and macOS on December 16, 2026 (commit ce35850). Total workflow duration: 2 minutes 14 seconds.

## Dependency Verification

On December 2, 2026, all original pinned dependencies were successfully installed in a fresh Windows Python virtual environment from public PyPI.

The four questioned package versions were individually verified against PyPI. The pip check command reported no broken requirements.

The revised requirements conditionally install pywin32 on Windows and maintain pytest as a separate development dependency.

## Research Documentation

See the [Research Report](research-report.md) for:

- MCP transport comparison
- Bearer authentication and OAuth
- Multi-tenant deployment strategies
- Rate-limiting mechanisms
- GitHub MCP Server case study
- Filesystem MCP Server case study
- Reference deployment architecture
- Experimental results
- Production recommendations
- Project limitations
- Official references

## Security Considerations

- Generate temporary credentials dynamically.
- Do not expose tokens through logs or clipboard utilities.
- Never commit real credentials to GitHub.
- Bind demonstration servers to the loopback interface.
- Use HTTPS, managed secrets, and appropriate authentication in production.
- Use distributed rate limiting and infrastructure monitoring for scaled deployments.

Static bearer tokens and mock tenant data are used for demonstration purposes.

## Experimental Limitations

The reported PASS results represent final functional outcomes, not first-attempt success.

Initial implementation issues included:

- PowerShell quoting errors.
- An incorrect authentication token.
- A missing HTTPX dependency.
- A rate-limiting test repeatability issue.

An immediate second rate-limiting test previously rejected the fifth request because request history remained in the sliding window.

The automated integration suite addresses this issue by starting a fresh server for each test case.

The rate limiter remains process-local and does not implement HTTP 429 or Retry-After responses.

OAuth, Redis, Kubernetes, TLS, and API gateway integration are proposed production improvements rather than deployed components.

No production-scale load testing was performed.

## Conclusion

The project demonstrates functional MCP deployment patterns with authenticated communication, tenant-level access control, independent rate limiting, and automated integration testing.

It provides a foundation for developing secure, centrally hosted MCP services in DevOps environments.

This project remains a local proof of concept rather than a production-ready deployment.
