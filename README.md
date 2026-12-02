# MCP Server Deployment Patterns

**Author:** Safwan Hussain

**Date:** December 2, 2026

## Project Overview

A practical investigation of Model Context Protocol (MCP)
server deployment patterns using Python and FastMCP.

The project demonstrates local and remote communication,
bearer token authentication, multi-tenant isolation, and
per-tenant rate limiting.

## Features

- Local MCP server using stdio
- Streamable HTTP deployment
- Bearer token authentication
- Unauthorized access rejection
- Multi-tenant access control
- Cross-tenant access prevention
- Independent tenant rate limiting
- Automated functional testing
- Production reference architecture

## Technology Stack

- Python 3.12.10
- FastMCP 4.2.6
- Uvicorn
- MCP Inspector
- HTTPX
- Windows PowerShell

## Project Structure

| File | Description |
|---|---|
| server.py | Local stdio MCP server |
| server_http.py | Streamable HTTP server |
| server_auth.py | Bearer-authenticated server |
| server_multitenant.py | Multi-tenant MCP server |
| server_ratelimit.py | Rate-limited MCP server |
| test_http.py | HTTP connectivity test |
| test_auth.py | Authentication test |
| test_multitenant.py | Tenant isolation tests |
| test_ratelimit.py | Rate-limiting tests |
| requirements.txt | Python dependencies |
| research-report.md | Research and experimental results |
| .gitignore | Git exclusion rules |

## Installation

Create a Python virtual environment:

```powershell
python -m venv .venv
```

Install dependencies:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## 1. Local MCP Server

Node.js and npm are required for MCP Inspector.

```powershell
npx.cmd -y @modelcontextprotocol/inspector .\.venv\Scripts\python.exe server.py
```

Connect through MCP Inspector and test the available tools:

- add
- health_check
- get_environment

## 2. Streamable HTTP Server

Start the server:

```powershell
.\.venv\Scripts\python.exe server_http.py
```

Endpoint:

http://127.0.0.1:8000/mcp

In another PowerShell terminal, navigate to the project
directory and run:

```powershell
.\.venv\Scripts\python.exe test_http.py
```

## 3. Bearer Token Authentication

Generate a temporary authentication token:

```powershell
$env:MCP_AUTH_TOKEN = .\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(32))"
```

Copy the token to the clipboard:

```powershell
$env:MCP_AUTH_TOKEN | Set-Clipboard
```

Start the authenticated server:

```powershell
.\.venv\Scripts\python.exe server_auth.py
```

Endpoint:

http://127.0.0.1:8001/mcp

In a separate terminal, test unauthorized access:

```powershell
curl.exe -i http://127.0.0.1:8001/mcp
```

Test an invalid token:

```powershell
curl.exe -i -H "Authorization: Bearer invalid-token" http://127.0.0.1:8001/mcp
```

Both requests should return HTTP 401 Unauthorized.

Test valid authentication:

```powershell
.\.venv\Scripts\python.exe test_auth.py
```

Enter the generated token when prompted.

Replace the clipboard contents after testing:

```powershell
Set-Clipboard -Value "Cleared"
```

## 4. Multi-Tenant Server

Generate independent tenant credentials:

```powershell
$env:TENANT_A_TOKEN = .\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(32))"

$env:TENANT_B_TOKEN = .\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(32))"
```

Start the server as a separate process:

```powershell
$server = Start-Process -FilePath ".\.venv\Scripts\python.exe" -ArgumentList "server_multitenant.py" -PassThru
```

Endpoint:

http://127.0.0.1:8002/mcp

Run the tests from the same PowerShell session:

```powershell
.\.venv\Scripts\python.exe test_multitenant.py
```

Expected results:

- Correct tenant data returned
- Own-tenant access allowed
- Cross-tenant access denied
- Unauthenticated access rejected

Stop the server:

```powershell
Stop-Process -Id $server.Id
```

## 5. Rate-Limited MCP Server

Reuse the tenant environment variables generated in
the previous section.

Start the rate-limited server:

```powershell
$rateServer = Start-Process -FilePath ".\.venv\Scripts\python.exe" -ArgumentList "server_ratelimit.py" -PassThru
```

Endpoint:

http://127.0.0.1:8003/mcp

Run:

```powershell
.\.venv\Scripts\python.exe test_ratelimit.py
```

Rate-limiting configuration:

- Maximum: 5 tool calls per tenant
- Window: 60 seconds
- Independent tenant request histories

Expected results:

- First five requests allowed
- Sixth request rejected
- Other tenant remains unaffected
- Access restored after the rate-limit window expires

Wait at least 61 seconds after the final successful
request or restart the server before repeating the test.

Stop the server:

```powershell
Stop-Process -Id $rateServer.Id
```

## Experimental Results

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

## Research Documentation

The complete research report is available here:

[Research Report](research-report.md)

It includes:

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

Authentication tokens are generated dynamically and
provided through environment variables.

Never commit real access tokens or credentials to GitHub.

All servers are configured for local testing using
the loopback interface.

Production deployment requires additional controls,
including HTTPS, OAuth, distributed rate limiting,
secrets management, and infrastructure monitoring.

## Limitations

This project is a local proof of concept.

OAuth, Redis, Kubernetes, TLS, and API gateway
integration are proposed production improvements
rather than deployed components.

The rate limiter uses single-process, in-memory state.
No production-scale load testing was performed.

## Conclusion

The project demonstrates functional MCP deployment
patterns with authenticated communication, tenant-level
access control, and independent rate limiting.

It provides a foundation for developing secure,
centrally hosted MCP services in DevOps environments.


## Dependency Verification

All pinned dependencies were successfully installed in a fresh
Python virtual environment from public PyPI on December 2, 2026.

The four questioned package versions were verified individually
against PyPI. The pip check command reported no broken requirements.

## Experimental Limitations

The reported PASS results represent final functional outcomes,
not first-attempt success.

Initial implementation issues included PowerShell quoting errors,
an incorrect authentication token, a missing HTTPX dependency,
and a rate-limiting test repeatability issue.

The immediate second rate-limiting test rejected the fifth request
because previous request history remained in the sliding window.

This project is a local proof of concept, not a production-ready
deployment.

See the [Research Report](research-report.md) for detailed findings,
dependency verification, and implementation challenges.

