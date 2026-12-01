# MCP Server Deployment Patterns



## Project Overview



A practical investigation of Model Context Protocol (MCP)

server deployment patterns using Python and FastMCP.



The project demonstrates local and remote communication,

bearer token authentication, multi-tenant isolation, and

per-tenant rate limiting.



## Features



\- Local MCP server using stdio

\- Streamable HTTP deployment

\- Bearer token authentication

\- Unauthorized access rejection

\- Multi-tenant access control

\- Cross-tenant access prevention

\- Independent tenant rate limiting

\- Automated functional testing

\- Production reference architecture



## Technology Stack



\- Python 3.12.10

\- FastMCP 4.2.6

\- Uvicorn

\- MCP Inspector

\- HTTPX

\- Windows PowerShell



## Project Structure



| File | Description |

|---|---|

| server.py | Local stdio MCP server |

| server\_http.py | Streamable HTTP server |

| server\_auth.py | Bearer-authenticated server |

| server\_multitenant.py | Multi-tenant MCP server |

| server\_ratelimit.py | Rate-limited MCP server |

| test\_http.py | HTTP connectivity test |

| test\_auth.py | Authentication test |

| test\_multitenant.py | Tenant isolation tests |

| test\_ratelimit.py | Rate-limiting tests |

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

.\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt

```



## 1. Local MCP Server



Node.js and npm are required for MCP Inspector.



```powershell

npx.cmd -y @modelcontextprotocol/inspector .\\.venv\\Scripts\\python.exe server.py

```



Connect through MCP Inspector and test the available tools:



\- add

\- health\_check

\- get\_environment



## 2. Streamable HTTP Server



Start the server:



```powershell

.\\.venv\\Scripts\\python.exe server\_http.py

```



Endpoint:



http://127.0.0.1:8000/mcp



In another PowerShell terminal, navigate to the project

directory and run:



```powershell

.\\.venv\\Scripts\\python.exe test\_http.py

```



## 3. Bearer Token Authentication



Generate a temporary authentication token:



```powershell

$env:MCP\_AUTH\_TOKEN = .\\.venv\\Scripts\\python.exe -c "import secrets; print(secrets.token\_urlsafe(32))"

```



Copy the token to the clipboard:



```powershell

$env:MCP\_AUTH\_TOKEN | Set-Clipboard

```



Start the authenticated server:



```powershell

.\\.venv\\Scripts\\python.exe server\_auth.py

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

.\\.venv\\Scripts\\python.exe test\_auth.py

```



Enter the generated token when prompted.



Replace the clipboard contents after testing:



```powershell

Set-Clipboard -Value "Cleared"

```



## 4. Multi-Tenant Server



Generate independent tenant credentials:



```powershell

$env:TENANT\_A\_TOKEN = .\\.venv\\Scripts\\python.exe -c "import secrets; print(secrets.token\_urlsafe(32))"



$env:TENANT\_B\_TOKEN = .\\.venv\\Scripts\\python.exe -c "import secrets; print(secrets.token\_urlsafe(32))"

```



Start the server as a separate process:



```powershell

$server = Start-Process -FilePath ".\\.venv\\Scripts\\python.exe" -ArgumentList "server\_multitenant.py" -PassThru

```



Endpoint:



http://127.0.0.1:8002/mcp



Run the tests from the same PowerShell session:



```powershell

.\\.venv\\Scripts\\python.exe test\_multitenant.py

```



Expected results:



\- Correct tenant data returned

\- Own-tenant access allowed

\- Cross-tenant access denied

\- Unauthenticated access rejected



Stop the server:



```powershell

Stop-Process -Id $server.Id

```



## 5. Rate-Limited MCP Server



Reuse the tenant environment variables generated in

the previous section.



Start the rate-limited server:



```powershell

$rateServer = Start-Process -FilePath ".\\.venv\\Scripts\\python.exe" -ArgumentList "server\_ratelimit.py" -PassThru

```



Endpoint:



http://127.0.0.1:8003/mcp



Run:



```powershell

.\\.venv\\Scripts\\python.exe test\_ratelimit.py

```



Rate-limiting configuration:



\- Maximum: 5 tool calls per tenant

\- Window: 60 seconds

\- Independent tenant request histories



Expected results:



\- First five requests allowed

\- Sixth request rejected

\- Other tenant remains unaffected

\- Access restored after the rate-limit window expires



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



\[Research Report](research-report.md)



It includes:



\- MCP transport comparison

\- Bearer authentication and OAuth

\- Multi-tenant deployment strategies

\- Rate-limiting mechanisms

\- GitHub MCP Server case study

\- Filesystem MCP Server case study

\- Reference deployment architecture

\- Experimental results

\- Production recommendations

\- Project limitations

\- Official references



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




