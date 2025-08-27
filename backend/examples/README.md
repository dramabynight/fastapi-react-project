# 📚 Educational Examples

## ⚠️  Important Notice

**These examples are for EDUCATIONAL PURPOSES ONLY and are NOT recommended for production use.**

This directory contains configuration examples and patterns that demonstrate various infrastructure concepts, but should generally be avoided in production deployments according to our architectural principles.

---

## 📁 Directory Contents

### `traefik/`
**Educational example of reverse proxy configuration**

- **Status**: ❌ **NOT RECOMMENDED for production**
- **Purpose**: Demonstrates reverse proxy concepts and edge security patterns
- **Why not production**: Conflicts with hosting provider edge services (Railway, AWS ALB, GCP Load Balancer, etc.)
- **Documentation**: See `backend/docs/SECURITY.md` for detailed analysis

**When this might be useful:**
- Learning reverse proxy concepts
- Self-hosted deployments (rare scenarios)
- Understanding edge security patterns
- Academic/research purposes

**Production alternative:**
Use your hosting provider's built-in ingress/proxy services:
- **Railway**: Built-in Cloudflare proxy
- **AWS**: ALB/NLB + CloudFront
- **GCP**: Cloud Load Balancing
- **Azure**: Application Gateway + Front Door

---

## 🏗️ Architecture Philosophy

Our template follows a **provider-agnostic** approach:

1. **Rely on hosting provider edge services** instead of rolling your own
2. **Focus on application-layer security** rather than infrastructure complexity
3. **Keep deployment simple** to reduce operational overhead
4. **Avoid double-proxy scenarios** that create conflicts and complexity

---

## 🧪 Testing Examples

Tests for these educational examples are located in `backend/tests/examples/` and are **skipped by default** using `@pytest.mark.skip`.

To run educational tests (not recommended for CI):
```bash
cd backend
pytest tests/examples/ -v --disable-warnings
```

---

## 📖 Further Reading

- `backend/docs/SECURITY.md` - Detailed security architecture analysis
- `backend/docs/FASTAPI_PRINCIPLES.md` - Application design principles
- `deployments/README.md` - Recommended deployment patterns

---

**Remember**: If you're considering using any of these examples in production, first check our recommended deployment patterns and consult the architecture documentation to understand why simpler alternatives are preferred.
