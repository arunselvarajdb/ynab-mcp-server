# Security Policy

## Supported Versions

We release patches for security vulnerabilities. Currently supported versions:

| Version | Supported          |
| ------- | ------------------ |
| 0.1.x   | :white_check_mark: |

## Reporting a Vulnerability

We take the security of YNAB MCP Server seriously. If you believe you have found a security vulnerability, please report it to us as described below.

### Please Do Not

- **Do not** open a public GitHub issue for security vulnerabilities
- **Do not** disclose the vulnerability publicly until it has been addressed

### How to Report

**Email**: mit.arun07@gmail.com

Please include the following information in your report:

- Type of vulnerability (e.g., authentication bypass, information disclosure, etc.)
- Full paths of source file(s) related to the vulnerability
- Location of the affected source code (tag/branch/commit or direct URL)
- Step-by-step instructions to reproduce the issue
- Proof-of-concept or exploit code (if possible)
- Impact of the vulnerability, including how an attacker might exploit it

### What to Expect

- **Acknowledgment**: We will acknowledge receipt of your vulnerability report within 48 hours
- **Assessment**: We will assess the vulnerability and determine its impact and severity
- **Timeline**: We aim to provide a timeline for addressing the vulnerability within 5 business days
- **Updates**: You will receive updates on the progress toward resolving the vulnerability
- **Credit**: If you wish, we will credit you for the discovery in the fix announcement

### Security Update Process

1. Vulnerability is reported and confirmed
2. A fix is prepared in a private repository
3. The fix is tested thoroughly
4. A new version is released with the security patch
5. Security advisory is published on GitHub
6. Credit is given to the reporter (if desired)

## Security Best Practices for Users

### API Token Security

1. **Never commit tokens**: Always use environment variables via `.env` files
2. **Rotate regularly**: Change your YNAB API token every 60-90 days
3. **Monitor usage**: Check YNAB Developer Settings for unusual API activity
4. **Separate tokens**: Use different tokens for development and production
5. **Revoke unused tokens**: Remove old tokens from YNAB settings

### Environment Configuration

1. **Keep `.env` private**: Never commit `.env` to version control (already in `.gitignore`)
2. **Use strong values**: Avoid placeholder values like `your_token_here`
3. **Validate configuration**: The server validates config at startup to fail fast
4. **Check permissions**: Ensure `.env` has appropriate file permissions (600)

```bash
# Set proper permissions on .env
chmod 600 .env
```

### Dependency Security

The project includes automated security scanning:

- **Bandit**: Python code security linting
- **pip-audit**: Dependency vulnerability scanning
- **Pre-commit hooks**: Automatic security checks on commits
- **detect-secrets**: Prevents accidental credential commits

Run security scans regularly:

```bash
# Run all security scans
task security

# Or individually
task security:bandit  # Code security
task security:deps    # Dependency vulnerabilities
```

### Safe Deployment

1. **Review dependencies**: Check `uv.lock` for known vulnerabilities
2. **Run security scans**: Execute `task security` before deployment
3. **Update regularly**: Keep dependencies up to date
4. **Monitor logs**: Watch for authentication errors or unusual patterns
5. **Use HTTPS**: Always use HTTPS in production environments

### Rate Limiting

- YNAB API has a limit of **200 requests per hour**
- Implement caching for production use to avoid rate limit issues
- Monitor rate limit headers in API responses

### Network Security

- **Local development**: Server defaults to `localhost` (127.0.0.1)
- **Production**: Use reverse proxy (nginx, caddy) with HTTPS
- **Firewall**: Restrict access to the server port
- **No public exposure**: Never expose YNAB tokens to client-side code

## Known Security Considerations

### Read-Only Access

This server is intentionally **read-only** and cannot:
- Create, update, or delete transactions
- Modify budget settings
- Change account balances
- Alter categories or payees

This design minimizes security risks associated with write operations.

### No Web Interface

- No XSS vulnerabilities (no web UI)
- No CSRF vulnerabilities (no forms)
- No client-side JavaScript risks

### API Token Handling

- Tokens are never logged or exposed in error messages
- Tokens are validated at startup only
- Authentication failures don't reveal token details
- All API communication uses HTTPS (YNAB requirement)

## Security Tools Configuration

### Bandit Configuration

Located in `pyproject.toml`:
```toml
[tool.bandit]
exclude_dirs = ["tests", ".venv"]
skips = ["B101"]  # Skip assert_used (common in tests)
```

### Pre-commit Security Hooks

The project includes these security-focused pre-commit hooks:

- `detect-private-key`: Prevents committing private keys
- `detect-secrets`: Scans for accidentally committed secrets
- `bandit`: Python security linter
- `check-added-large-files`: Prevents large file commits

## Vulnerability Disclosure Timeline

We follow responsible disclosure practices:

- **Day 0**: Vulnerability reported
- **Day 1-2**: Acknowledgment sent to reporter
- **Day 3-7**: Assessment and severity determination
- **Day 8-30**: Fix development and testing
- **Day 30+**: Release and public disclosure (coordinated with reporter)

Critical vulnerabilities may be expedited.

## Security Hall of Fame

We appreciate security researchers who help keep this project secure. Reporters who wish to be credited will be listed here:

*No vulnerabilities reported yet*

## Scope

### In Scope

- Authentication bypass
- Information disclosure
- Dependency vulnerabilities
- Code injection
- Security misconfigurations
- Sensitive data exposure

### Out of Scope

- YNAB API vulnerabilities (report to YNAB directly)
- Issues in third-party dependencies (unless we can mitigate)
- Theoretical vulnerabilities without proof of concept
- Social engineering attacks
- Denial of service (rate limiting is YNAB's responsibility)

## Contact

For security concerns: mit.arun07@gmail.com

For general issues: [GitHub Issues](https://github.com/arunselvarajdb/ynab-mcp-server/issues)

---

Last updated: 2025-01-23
