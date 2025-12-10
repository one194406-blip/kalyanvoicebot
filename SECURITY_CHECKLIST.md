# 🔒 Security Checklist for Production

## ⚠️ CRITICAL - Must Fix Before Production

### 1. **Remove Exposed API Key from .env.example**
- [ ] **URGENT**: Your `.env.example` file contains a real API key!
- [ ] Remove the actual API key from `.env.example`
- [ ] Replace with placeholder: `GOOGLE_API_KEY=your_api_key_here`
- [ ] If this key was committed to Git, **revoke it immediately** and generate a new one
- [ ] Check Git history: `git log -p .env.example` to see if it was committed

### 2. **Environment Variables**
- [ ] Ensure `.env` is in `.gitignore` (already done ✓)
- [ ] Never commit real API keys to version control
- [ ] Use platform-specific secret management in production:
  - Google Cloud: Secret Manager
  - AWS: Secrets Manager
  - Azure: Key Vault
  - Heroku: Config Vars

### 3. **Secret Key**
- [ ] Generate a strong SECRET_KEY for Flask sessions
- [ ] Use: `python -c "import secrets; print(secrets.token_hex(32))"`
- [ ] Add to `.env`: `SECRET_KEY=<generated_key>`

## 🛡️ Security Hardening

### Application Security

#### Input Validation
- [ ] Validate all user inputs
- [ ] Sanitize file uploads (check file types, sizes)
- [ ] Implement file type whitelist for uploads
- [ ] Add input length limits

#### Authentication & Authorization
- [ ] Consider adding user authentication if needed
- [ ] Implement API key authentication for endpoints
- [ ] Use JWT tokens for session management
- [ ] Add role-based access control if multi-user

#### Rate Limiting
- [ ] Enable rate limiting (already in updated server.py)
- [ ] Configure appropriate limits per endpoint
- [ ] Use Redis for distributed rate limiting
- [ ] Monitor and adjust limits based on usage

#### CORS Configuration
- [ ] Configure CORS to only allow trusted domains
- [ ] Don't use `*` (allow all) in production
- [ ] Set specific allowed origins in `.env`

### Infrastructure Security

#### HTTPS/SSL
- [ ] **REQUIRED**: Use HTTPS in production
- [ ] Get SSL certificate (Let's Encrypt is free)
- [ ] Configure SSL in Nginx/reverse proxy
- [ ] Redirect all HTTP to HTTPS
- [ ] Use HSTS header

#### Firewall & Network
- [ ] Configure firewall to only allow necessary ports
- [ ] Use security groups (cloud) or iptables (VPS)
- [ ] Disable unused services
- [ ] Use VPN for admin access

#### Server Hardening
- [ ] Keep OS and packages updated
- [ ] Disable root SSH login
- [ ] Use SSH keys instead of passwords
- [ ] Configure fail2ban for brute force protection
- [ ] Regular security audits

### Data Security

#### Sensitive Data
- [ ] Never log sensitive information (API keys, passwords)
- [ ] Encrypt data at rest if storing user data
- [ ] Use secure connections for all external APIs
- [ ] Implement data retention policies

#### File Uploads
- [ ] Validate file types and sizes
- [ ] Scan uploaded files for malware
- [ ] Store uploads outside web root
- [ ] Use unique filenames (UUID)
- [ ] Implement cleanup for old files

### Dependency Security

#### Package Management
- [ ] Regularly update dependencies
- [ ] Use `pip-audit` to check for vulnerabilities
- [ ] Pin dependency versions in requirements.txt
- [ ] Review dependencies before adding new ones

```bash
# Check for vulnerabilities
pip install pip-audit
pip-audit

# Or use safety
pip install safety
safety check
```

## 🔍 Security Scanning

### Before Deployment

```bash
# 1. Check for security issues in code
pip install bandit
bandit -r .

# 2. Check for vulnerable dependencies
pip install safety
safety check

# 3. Check for secrets in code
pip install detect-secrets
detect-secrets scan

# 4. Static code analysis
pip install pylint
pylint modules/ server.py
```

### Regular Monitoring

- [ ] Set up automated security scanning
- [ ] Monitor logs for suspicious activity
- [ ] Set up alerts for failed login attempts
- [ ] Regular penetration testing
- [ ] Keep security patches up to date

## 📋 Pre-Deployment Security Checklist

### Code Review
- [ ] No hardcoded secrets or API keys
- [ ] All user inputs are validated
- [ ] Error messages don't expose sensitive info
- [ ] Logging doesn't include sensitive data
- [ ] All dependencies are up to date

### Configuration
- [ ] `FLASK_DEBUG=False` in production
- [ ] `FLASK_ENV=production` set
- [ ] Strong SECRET_KEY configured
- [ ] CORS properly configured
- [ ] Rate limiting enabled

### Infrastructure
- [ ] HTTPS/SSL configured
- [ ] Firewall rules configured
- [ ] Only necessary ports open
- [ ] Regular backups configured
- [ ] Monitoring and alerting set up

### Compliance
- [ ] GDPR compliance (if applicable)
- [ ] Privacy policy in place
- [ ] Terms of service defined
- [ ] Data retention policy
- [ ] User consent mechanisms

## 🚨 Incident Response Plan

### If Security Breach Occurs

1. **Immediate Actions**
   - Isolate affected systems
   - Revoke compromised credentials
   - Change all API keys and secrets
   - Review access logs

2. **Investigation**
   - Identify breach scope
   - Determine attack vector
   - Document findings
   - Preserve evidence

3. **Recovery**
   - Patch vulnerabilities
   - Restore from clean backups
   - Update security measures
   - Monitor for further attempts

4. **Post-Incident**
   - Notify affected users (if required)
   - Update security policies
   - Conduct post-mortem
   - Implement preventive measures

## 📞 Security Resources

- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [Flask Security Best Practices](https://flask.palletsprojects.com/en/latest/security/)
- [Python Security Best Practices](https://python.readthedocs.io/en/stable/library/security_warnings.html)
- [CIS Benchmarks](https://www.cisecurity.org/cis-benchmarks/)

## 🔐 Quick Security Commands

```bash
# Generate SECRET_KEY
python -c "import secrets; print(secrets.token_hex(32))"

# Check for exposed secrets in Git history
git log -p | grep -i "api_key\|password\|secret"

# Scan for vulnerabilities
pip-audit

# Check code security
bandit -r .

# Update all packages
pip list --outdated
pip install --upgrade -r requirements.txt
```

---

**Remember**: Security is an ongoing process, not a one-time task. Regularly review and update your security measures.
