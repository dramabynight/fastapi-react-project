# 🚀 Justfile Usage Guide

**Task runner commands for this template (root, backend, frontend)**

## 📋 **Quick Start Commands**

### **Essential Workflow**
```bash
just test          # Run comprehensive backend test suite ✅
just quality        # Fix linting + format code ✅
just health-check   # Verify app imports correctly ✅
```

### **Development Servers**
```bash
just backend             # Backend dev (alias to just dev)
just serve               # Backend prod-like
just dev-check           # Backend smoke check /api/v1/health

just frontend            # Frontend dev (Vite)
just frontend-build      # Frontend build
just frontend-preview    # Frontend preview
```

## 🧪 **Testing Commands**

| Command | Description | Use Case |
|---------|-------------|----------|
| `just test` | **Comprehensive test suite** (29 tests) | 🎯 Main testing command |
| `just test-quick` | Fast pytest only | ⚡ Quick validation |
| `just test-coverage` | Tests with coverage report | 📊 Coverage analysis |
| `just test-file FILE` | Run specific test file | 🔍 Focused testing |

**Examples:**
```bash
just test-file test_main.py          # Test specific file
just test-coverage                   # Generate coverage report
```

## 🔧 **Code Quality Commands**

| Command | Description | Auto-Fix |
|---------|-------------|----------|
| `just lint` | Check code quality | ❌ |
| `just lint-fix` | Fix linting issues | ✅ |
| `just format` | Format code (PEP 8) | ✅ |
| `just quality` | **Fix linting + format** | ✅ |

## 🪝 **Pre-commit Integration**

| Command | Description |
|---------|-------------|
| `just pre-commit-install` | Install pre-commit hooks |
| `just pre-commit-all` | Run all hooks manually |
| `just pre-commit-backend` | Run hooks on backend files only |

## 🔄 **Workflow Commands**

| Command | Description |
|---------|-------------|
| `just build` | Sync backend dependencies |
| `just dev-workflow` | **Build + Quality + Test** (full workflow) |
| `just clean` | Remove cache/temp files |
| `just health-check` | Verify FastMCP 2.9.2 compatibility |

## 📚 **Documentation & Utilities**

| Command | Description |
|---------|-------------|
| `just docs` | Serve docs locally |
| `just help` | Show all available commands |
| `just copy-context` | Copy context for AI tools |

---

## 🎯 **Recommended Workflows**

### **Before Committing**
```bash
just dev-workflow    # Build + Quality + Test
just dev-check       # Verify the API responds OK on /api/v1/health
git add .
git commit -m "feat: your changes"  # Pre-commit hooks run automatically
```

### **Quick Development Loop**
```bash
just serve-dev       # Start server with hot reload
# Make changes...
just quality         # Fix code quality
just test-quick      # Fast validation
```

### **Full Validation**
```bash
just clean           # Clean slate
just test            # Comprehensive testing
just pre-commit-all  # Run all pre-commit checks
```

---

## ⚡ **Performance Notes**

- **`just test`** - Comprehensive (29 tests, ~30s)
- **`just test-quick`** - Fast pytest only (~5s)
- **`just quality`** - Auto-fixes issues (~2s)
- **`just health-check`** - Instant validation (~1s)

---

## 🆚 **Justfile vs Makefile**

| Aspect | **Makefile** | **Justfile** |
|--------|-------------|--------------|
| **Syntax** | Tab-sensitive | Cleaner, space-based |
| **Error handling** | Cryptic | Clear error messages |
| **Documentation** | Limited | Built-in help (`just --list`) |
| **String handling** | Difficult | Easy and intuitive |

**Migration from Make:**
```bash
# Old Makefile way
make test

# New Justfile way
just test
```

---

**Happy Development! 🚀**

---

## 📁 Justfile Locations

- Root `Justfile`: aggregates common commands and proxies backend/ frontend tasks.
- `backend/Justfile`: backend-specific tasks (FastAPI dev/test/quality/etc.).
- `frontend/Justfile`: frontend-specific tasks (Vite dev/build/preview, Lighthouse).
