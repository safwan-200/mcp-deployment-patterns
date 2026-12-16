# MCP Server Deployment Patterns

**Author:** Safwan Hussain

**Date:** December 2, 2026

## 1. Executive Summary

This project investigates deployment patterns for Model Context Protocol (MCP) servers, focusing on local and remote communication, authentication, multi-tenant hosting, and rate limiting.

A practical implementation was developed using Python and FastMCP. Five server configurations were created to demonstrate progressively more advanced deployment and security capabilities.

Local testing successfully demonstrated tool discovery, tool execution, HTTP communication, bearer token authentication, tenant isolation, and independent rate limiting for multiple tenants.

The project also examines two publicly available MCP server implementations and proposes a reference architecture for production deployment.

## 2. Project Objectives

- Understand the Model Context Protocol and its architecture.
- Compare stdio, Streamable HTTP, and legacy HTTP/SSE transport.
- Implement a functional FastMCP server.
- Protect remote server access using bearer tokens.
- Research OAuth-based authorization.
- Implement tenant-specific access controls.
- Prevent excessive tool usage through rate limiting.
- Evaluate publicly available MCP servers.
- Recommend a secure production deployment architecture.

## 3. Introduction to MCP

The Model Context Protocol provides a standardized interface through which AI applications can interact with external tools, data sources, and services.

Instead of building a separate integration for every AI application, developers can expose functionality through an MCP server that compatible clients can discover and invoke.

The main architectural components are:

- MCP Host: The application that manages AI interactions.
- MCP Client: The component responsible for communicating with an MCP server.
- MCP Server: The application that exposes tools, resources, and prompts.
- External Services: Databases, APIs, infrastructure, or other systems accessed through the server.

For DevOps environments, MCP can support infrastructure monitoring, deployment automation, repository management, incident investigation, and operational reporting.

## 4. MCP Transport Mechanisms

The MCP specification defines stdio and Streamable HTTP as standard transport mechanisms. The following comparison uses the versioned MCP specification dated November 25, 2025, as its reference [1].

### 4.1 Standard Input and Output (stdio)

The MCP client starts the server as a local subprocess. Communication takes place through standard input and output using JSON-RPC messages.

Advantages:

- Simple local configuration.
- No listening network port required.
- Suitable for desktop applications and development environments.
- Low deployment complexity.

Limitations:

- Primarily intended for local integrations.
- Less convenient for centralized service hosting.
- Server lifecycle depends on the launching application.

Recommended use cases include local development tools, filesystem access, and workstation automation.

### 4.2 Streamable HTTP

Streamable HTTP allows the MCP server to operate independently of its clients. Communication occurs through an HTTP endpoint, with optional SSE streaming.

Advantages:

- Supports centralized service deployment.
- Allows multiple clients to connect.
- Can integrate with authentication services and reverse proxies.
- Suitable for containerized and cloud-hosted environments.

Limitations:

- Requires additional network security controls.
- Introduces infrastructure and operational complexity.
- Requires careful handling of authorization and any session state.

Streamable HTTP is recommended for new centralized MCP deployments.

### 4.3 Legacy HTTP/SSE

The earlier HTTP/SSE transport used separate communication endpoints for server events and client messages.

It has been superseded by Streamable HTTP in the referenced specification. Compatibility with older clients may still justify its use.

SSE itself remains relevant as an optional streaming mechanism within Streamable HTTP.

### 4.4 Transport Comparison

| Feature | stdio | Streamable HTTP | Legacy HTTP/SSE |
|---|---|---|---|
| Typical deployment | Local | Local or remote | Local or remote |
| Network endpoint | No | Yes | Yes |
| Centralized hosting | Limited | Suitable | Possible |
| Authentication | Local environment | HTTP authorization | HTTP authorization |
| Deployment complexity | Low | Medium to high | Medium to high |
| Recommended usage | Local tools | New remote services | Legacy compatibility |

## 5. Authentication and Authorization

Authentication establishes the identity associated with a request. Authorization determines which operations that identity is permitted to perform.

### 5.1 Bearer Token Authentication

Bearer authentication requires the client to provide an access token in the HTTP Authorization header.

Example:

&#x20;   Authorization: Bearer YOUR_ACCESS_TOKEN

The practical implementation uses FastMCP's StaticTokenVerifier to validate generated tokens.

Tokens are supplied through environment variables instead of being embedded directly into the server source code.

The authenticated server requires the tools:read scope.

Testing demonstrated that requests without a token or with an invalid token were rejected, while a valid token allowed tool execution.

Static tokens are suitable for controlled demonstrations but require additional lifecycle management in production.

### 5.2 OAuth-Based Authorization

OAuth provides a standardized approach to delegated access and token management.

In the referenced MCP authorization architecture, the MCP service operates as a protected resource, while an authorization service handles token issuance and discovery [2].

A production implementation should include:

- Short-lived access tokens.
- Protected resource metadata.
- Authorization server discovery.
- PKCE for applicable authorization code flows.
- Token expiration and audience validation.
- Appropriate permission scopes.
- Secure token storage and revocation.

OAuth was researched as a production authorization approach but was not implemented or tested in this project.

Bearer tokens and OAuth are not competing concepts. OAuth can issue access tokens that are subsequently transmitted as bearer credentials.

## 6. Multi-Tenant Hosting

Multi-tenant hosting allows several organizations or users to share an application while maintaining logical separation between their data and operations.

The practical implementation created two simulated tenants:

### Tenant A

- Organization: Company A
- Project: Cloud Infrastructure
- Servers: 5

### Tenant B

- Organization: Company B
- Project: Network Automation
- Servers: 12

Each tenant received an independently generated access token.

The server associates the authenticated token with a tenant identity and uses that identity to determine which data can be accessed.

Cross-tenant access is explicitly rejected.

### 6.1 Production Isolation Strategies

Three common deployment patterns are:

1. Shared application and shared database:
&#x20;  Tenant identifiers and database access policies enforce logical isolation.

2. Shared application with separate databases:
&#x20;  Each tenant receives an independent data store.

3. Dedicated application instances:
&#x20;  Individual containers or deployments provide stronger separation between tenants.

The appropriate architecture depends on security requirements, compliance obligations, operational complexity, and infrastructure costs.

The implemented prototype demonstrates application-level logical isolation using simulated data rather than physically isolated infrastructure.

## 7. Rate Limiting

Rate limiting controls how frequently clients can invoke server functionality within a defined time interval.

Benefits include:

- Preventing excessive resource consumption.
- Reducing the impact of abusive clients.
- Improving fairness between tenants.
- Protecting downstream services.
- Controlling operational costs.

### 7.1 Implemented Rate-Limiting Policy

The prototype implements a sliding-window rate limiter with the following configuration:

- Maximum tool calls: 5
- Time window: 60 seconds
- Tracking mechanism: In-memory request history
- Isolation: Independent counters for each authenticated tenant

Once a tenant reaches its permitted number of calls, additional calls are rejected until older requests expire from the time window.

### 7.2 Production Recommendations

An in-memory limiter is appropriate for a single-process demonstration but does not provide consistent enforcement across multiple replicas.

Production deployments should consider:

- Redis-backed distributed rate limiting.
- API gateway request quotas.
- Atomic counter operations.
- Per-tenant and per-user limits.
- Concurrency restrictions.
- Request timeouts.
- Monitoring and alerting.
- HTTP 429 responses and Retry-After headers for applicable gateway-level limits.

The implemented limiter rejects excessive calls at the MCP tool-execution layer. It does not implement HTTP-level 429 responses.

## 8. Public MCP Server Case Studies

### 8.1 GitHub MCP Server

Repository:
https://github.com/github/github-mcp-server

The official GitHub MCP Server connects AI applications with GitHub functionality, including repository inspection, pull request management, issue handling, and workflow automation.

The project provides both locally operated and GitHub-hosted deployment options. Its documented authentication options include OAuth and personal access tokens [3].

DevOps applications include:

- Investigating CI/CD failures.
- Reviewing repository changes.
- Managing development issues.
- Inspecting deployment workflows.

Key observations:

- Centralized hosting simplifies remote integration.
- Access permissions must reflect the user's authorized GitHub operations.
- Credentials and tool access should follow least-privilege principles.

### 8.2 Filesystem MCP Server

Repository:
https://github.com/modelcontextprotocol/servers/tree/main/src/filesystem

The Filesystem MCP Server is a public reference implementation for interacting with files and directories.

It supports stdio by default and also documents a Streamable HTTP deployment option. Access restrictions are configured through allowed directories, with read-only options available [4].

DevOps applications include:

- Reading configuration files.
- Inspecting deployment manifests.
- Reviewing local project documentation.
- Searching infrastructure-related files.

Key observations:

- Resource access should be restricted to required directories.
- Operating system permissions provide an additional security layer.
- Read-only configurations reduce unnecessary write privileges.

### 8.3 Case Study Comparison

| Feature | GitHub MCP Server | Filesystem MCP Server |
|---|---|---|
| Primary purpose | Repository and workflow automation | File operations |
| Deployment | Hosted or local | Local or HTTP service |
| Access control | OAuth or token-based GitHub permissions | Directory restrictions and OS permissions |
| DevOps use | CI/CD and repository management | Configuration and project inspection |

Both servers were evaluated through their published documentation. Neither was independently deployed or benchmarked as part of this project.

## 9. Practical Implementation

### 9.1 Development Environment

- Operating System: Windows
- Shell: PowerShell
- Python Version: 3.12.10
- FastMCP Version: 4.2.6
- HTTP Server: Uvicorn
- Testing Tools: MCP Inspector, FastMCP Client, curl, and httpx
- Dependency Management: Python virtual environment and pip

### 9.2 Server Configurations

| File | Purpose | Endpoint |
|---|---|---|
| server.py | Basic local MCP server | stdio |
| server_http.py | Streamable HTTP server | localhost:8000/mcp |
| server_auth.py | Bearer-authenticated server | localhost:8001/mcp |
| server_multitenant.py | Tenant-isolated server | localhost:8002/mcp |
| server_ratelimit.py | Tenant-specific rate limiting | localhost:8003/mcp |

### 9.3 Testing Scripts

| File | Purpose |
|---|---|
| test_http.py | Verify HTTP connectivity and tool execution |
| test_auth.py | Verify authenticated tool execution |
| test_multitenant.py | Validate tenant access restrictions |
| test_ratelimit.py | Validate rate limits and recovery |

### 9.4 Basic MCP Tools

The initial server exposes three tools:

- add: Performs arithmetic addition.
- health_check: Returns the server's configured health message.
- get_environment: Provides development environment information.

The multi-tenant configurations introduce tools that return tenant-specific information and enforce access restrictions.

## 10. Reference Deployment Architecture

The following diagram represents a proposed production deployment rather than infrastructure deployed during this project.

```mermaid
flowchart TD
&#x20;   A[AI Application - Tenant A] --> G
&#x20;   B[AI Application - Tenant B] --> G
&#x20;   A -. Token acquisition .-> O
&#x20;   B -. Token acquisition .-> O

&#x20;   O[OAuth Authorization Server]
&#x20;   G[HTTPS API Gateway]
&#x20;   G --> V[Token Validation]
&#x20;   V -. Trusted keys or introspection .-> O
&#x20;   V --> R[Distributed Rate Limiter]
&#x20;   R --> C[Redis]
&#x20;   R --> L[Load Balancer]

&#x20;   L --> M1[MCP Server Replica 1]
&#x20;   L --> M2[MCP Server Replica 2]

&#x20;   M1 --> P[Tenant Authorization Layer]
&#x20;   M2 --> P

&#x20;   P --> D1[Tenant A Data]
&#x20;   P --> D2[Tenant B Data]

&#x20;   M1 --> S[Monitoring and Logging]
&#x20;   M2 --> S
&#x20;   G --> S
```

The proposed architecture combines encrypted communication, centralized authentication, distributed rate limiting, horizontally scalable MCP services, and tenant-specific authorization.

The authorization layer must enforce the authenticated tenant identity on every protected operation.

## 11. Experimental Results

| Test | Observed Result | Status |
|---|---|---|
| Local MCP connection | Inspector connected successfully | PASS |
| Tool discovery | Three tools discovered | PASS |
| Calculator execution | Returned 30 for 10 + 20 | PASS |
| Health check | Healthy and operational message returned | PASS |
| Environment information | Development environment returned | PASS |
| HTTP connectivity | Client connected to localhost:8000 | PASS |
| Missing bearer token | HTTP 401 Unauthorized | PASS |
| Invalid bearer token | HTTP 401 Unauthorized | PASS |
| Valid bearer token | Tool execution succeeded | PASS |
| Tenant A data access | Correct data returned | PASS |
| Tenant B data access | Correct data returned | PASS |
| Cross-tenant access | Rejected in both directions | PASS |
| Unauthenticated tenant access | Rejected | PASS |
| First five tool calls | Allowed | PASS |
| Sixth tool call | Rejected | PASS |
| Independent tenant quota | Tenant B remained unaffected | PASS |
| Rate limit recovery | Access restored after 61 seconds | PASS |

### 11.1 Rate-Limit Persistence Observation

A subsequent execution of the rate-limit test was attempted before the previous successful recovery request had expired from the sliding window.

Only four additional calls were permitted before the limit was reached.

This behavior is consistent with the server retaining request history across separate client connections. It also identifies a test reproducibility limitation: subsequent tests require a fresh server state or sufficient waiting time.

### 11.2 Interpretation

The results demonstrate that the implemented prototype can expose MCP tools, support HTTP communication, enforce token-based access, restrict cross-tenant operations, and maintain independent tenant rate limits.

These results establish functional behavior under the tested local conditions rather than production-scale performance or comprehensive security assurance.

## 12. Challenges and Resolutions

### PowerShell Execution Policy

Virtual environment activation was restricted by the PowerShell execution policy.

Resolution: Python was executed directly through the virtual environment's interpreter.

### PowerShell Command Quoting

Inline Python commands generated syntax errors because of shell quoting conflicts.

Resolution: Dedicated Python testing scripts were created.

### Bearer Token Authentication

An initial authentication attempt failed during testing.

Resolution: The token was copied from the server's environment and entered again. Successful authenticated execution was subsequently confirmed.

### Missing HTTP Dependency

The multi-tenant testing script initially failed because httpx was not installed.

Resolution: The missing dependency was installed into the virtual environment, and the isolation tests passed.

### Rate-Limit Test Repetition

Repeating the rate-limit test immediately caused earlier rejection due to existing request history.

Resolution: Tests should be executed against a fresh server state or after the complete rate-limit window has expired.

## 13. Production Deployment Recommendations

For enterprise deployment, the following improvements are recommended:

- Package MCP services into Docker containers.
- Use HTTPS for remote communication.
- Validate incoming Origin headers where applicable.
- Deploy behind an authenticated API gateway.
- Integrate OAuth-based authorization.
- Store credentials in a dedicated secrets manager.
- Apply least-privilege access policies.
- Enforce tenant identity at the application and database layers.
- Use Redis for distributed rate limiting.
- Configure resource limits and health probes.
- Implement structured logging and operational monitoring.
- Avoid logging access tokens or sensitive tool inputs.
- Introduce automated security and integration testing through CI/CD.

For larger environments, Kubernetes or another orchestration platform may be used to manage availability and horizontal scaling.

## 14. Project Limitations

- All practical experiments were performed locally.
- OAuth was researched but not implemented.
- Legacy HTTP/SSE was researched but not independently tested.
- Tenant data was simulated.
- Rate limiting uses in-memory state within a single server process.
- Distributed rate limiting was not deployed.
- TLS and API gateway integration were not tested.
- No concurrent load or performance benchmarks were conducted.
- Public MCP servers were evaluated through documentation.
- The proposed architecture was not deployed to production infrastructure.

These limitations define the scope of the prototype and identify opportunities for future development.

## 15. Conclusion

This project demonstrates the essential deployment and security patterns required for MCP-based services.

The implementation progressed from a basic local MCP server to Streamable HTTP communication, bearer token authentication, multi-tenant access control, and independent rate limiting.

The experimental results confirmed successful tool execution, rejection of unauthorized requests, tenant-level data separation, and enforcement of configured usage limits.

Stdio is suitable for local integrations, while Streamable HTTP provides a practical foundation for centralized MCP services.

For production environments, additional controls such as OAuth, encrypted communication, distributed rate limiting, infrastructure isolation, and monitoring are recommended.

The project provides a functional proof of concept and a reference architecture that can support further research and enterprise integration.

## 16. References

[1] Model Context Protocol. Transports Specification, version 2025-11-25.
https://modelcontextprotocol.io/specification/2025-11-25/basic/transports

[2] Model Context Protocol. Authorization Specification, version 2025-11-25.
https://modelcontextprotocol.io/specification/2025-11-25/basic/authorization

[3] GitHub. Official GitHub MCP Server.
https://github.com/github/github-mcp-server

[4] Model Context Protocol. Filesystem MCP Server.
https://github.com/modelcontextprotocol/servers/tree/main/src/filesystem

[5] FastMCP. Project Documentation.
https://gofastmcp.com/

[6] Model Context Protocol. MCP Inspector.
https://github.com/modelcontextprotocol/inspector


## Dependency Reproducibility Verification

Verification date: December 2, 2026.

| Package | Version | PyPI Verification | Clean Installation |
|---|---|---|---|
| cryptography | 50.0.2 | PASS | PASS |
| cffi | 2.1.1 | PASS | PASS |
| fastmcp | 4.2.6 | PASS | PASS |
| certifi | 2026.11.20 | PASS | PASS |

All dependencies in requirements.txt were successfully installed
in a fresh Python virtual environment using public PyPI with
caching disabled.

The subsequent pip check returned "No broken requirements found."

This confirms dependency availability and installation compatibility,
but does not independently establish runtime correctness.

## Unexpected Behavior and Implementation Challenges

Not all experiments succeeded on their first attempt.

| Issue | Observed Behavior | Resolution |
|---|---|---|
| PowerShell quoting | Inline Python command produced a SyntaxError | Created a dedicated Python testing script |
| Authentication | Initial connection failed with an incorrect bearer token | Supplied the correct token and repeated the test successfully |
| Missing dependency | ModuleNotFoundError for httpx | Installed httpx and successfully repeated testing |
| Rate-limit repeatability | Immediate second run rejected the fifth request instead of the sixth | Identified residual request history from the previous test |

### Rate-Limiting Test Repeatability

The first complete rate-limiting experiment passed. However,
immediately repeating the experiment caused an earlier rejection
because the recovery request from the previous experiment
remained inside the 60-second sliding window.

Future independent test runs should restart the server or wait
until all previous requests expire before execution.

The rate limiter returned a tool-level error rather than HTTP 429.
The implementation uses process-local memory and has not been
validated across distributed server instances.

The final PASS results represent successful functional validation,
not first-attempt success or production readiness.


## Revision Update - December 16, 2026

### Cross-Platform Compatibility

The README now provides Windows PowerShell and Linux/macOS Bash instructions. The pywin32 dependency is restricted to Windows using a platform-specific environment marker.

### Secure Authentication

The authentication client now reads MCP_AUTH_TOKEN directly from the environment. Manual token entry and clipboard-based credential transfer have been removed from the recommended workflow.

Automated negative authentication tests verify that missing and invalid bearer tokens return HTTP 401 Unauthorized.

Both negative authentication tests passed during local validation.

### Automated Testing and Continuous Integration

A pytest integration suite was implemented to generate temporary credentials, start servers, execute functional tests, and terminate server processes after testing.

The GitHub Actions workflow is configured for Ubuntu, Windows, and macOS on pushes and pull requests.

Node.js and MCP Inspector are not required for automated integration testing.

### Rate-Limiting Improvements

The generic RuntimeError was replaced with FastMCP's native ToolError.

The revised implementation preserves tenant-specific request limits and recovery behavior.

ToolError does not directly expose an interface for setting HTTP response status codes or headers. The current implementation therefore retains MCP-level rate limiting rather than HTTP 429 responses with Retry-After headers.

HTTP middleware or an authenticated API gateway is recommended for production transport-level rate limiting. Distributed deployments should use shared rate-limit storage.

### Revision Test Results

| Test | Result |
|---|---|
| Valid environment-based authentication | PASS |
| Missing token rejection | PASS |
| Invalid token rejection | PASS |
| HTTP integration | PASS |
| Multi-tenant integration | PASS |
| Rate-limiting integration | PASS |
| Updated ToolError regression test | PASS |

The initial automated integration suite completed with four passing test cases in 80.65 seconds.

Following the ToolError modification, the targeted rate-limiting regression test passed in 66.92 seconds.

Testing was performed on Windows with Python 3.12.10, FastMCP 4.2.6, and pytest 9.2.0.

Cross-platform validation passed on Ubuntu, Windows, and macOS through GitHub Actions on December 16, 2026 (commit ce35850). Total workflow duration: 2 minutes 14 seconds.


Final regression testing on December 16, 2026: all four integration cases passed in 82.76 seconds after the rate-limiting exception update.
