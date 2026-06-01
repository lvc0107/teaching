# Frontend — Svelte SPA

> Svelte-based single-page application for the Hello Deploy microservice. Provides a modern, reactive UI consuming the FastAPI backend.

## 📋 Overview

| Component | Details |
|-----------|---------|
| Framework | Svelte 4 |
| Build Tool | Vite |
| Language | JavaScript (with SvelteKit) |
| Package Manager | npm |
| Port | 3000 (Docker), 5173 (development) |

---

## 🎨 Features

- ⚡ **Fast**: Vite's instant HMR (Hot Module Reloading)
- 🎯 **Reactive**: Svelte's intuitive reactivity without complexity
- 📱 **Responsive**: Modern UI patterns
- 🐳 **Containerized**: Docker-ready with multi-stage build

---

## 🚀 Development

### Prerequisites

- Node.js 16+ (includes npm)

### Installation

```bash
cd frontend
npm install
```

### Development Server

```bash
npm run dev
```

This starts a local server at **http://localhost:5173** with hot reload on file changes.

### Production Build

```bash
npm run build
```

Creates an optimized production bundle in the `dist/` directory.

### Preview Production Build

```bash
npm run preview
```

Serves the production build locally for testing.

---

## 🐳 Docker

### Build Image

```bash
docker build -t hello-frontend:latest .
```

The `Dockerfile` uses a multi-stage build:
1. Build stage: Node.js to compile Svelte
2. Production stage: Lightweight server to serve static files

### Run Container

```bash
docker run -p 3000:3000 hello-frontend:latest
```

The container exposes port 3000 internally (routed through Nginx in production).

---

## 📁 Project Structure

```
frontend/
├── package.json            # Dependencies and scripts
├── vite.config.js          # Vite configuration
├── index.html              # Entry HTML file
├── src/
│   ├── main.js             # Application entry point
│   └── App.svelte          # Root Svelte component
├── .env.example            # Example environment variables
├── .env                    # Local environment (gitignored)
├── Dockerfile              # Container definition
├── .dockerignore            # Docker build exclusions
└── dist/                   # Production build output (gitignored)
```

---

## 🔧 Dependencies

| Dependency | Version | Purpose |
|-----------|---------|---------|
| Svelte | ^4.0.0 | UI framework |
| Vite | ^4.5.0 | Build tool |
| @sveltejs/vite-plugin-svelte | ^3.0.0 | Svelte integration for Vite |

See [`package.json`](./package.json) for the complete dependency list.

---

## 🌐 API Communication

The frontend consumes the backend API through Nginx routing:

```
Frontend (http://localhost:3000)
     ↓
API Calls to /api/*
     ↓
Nginx Reverse Proxy (http://localhost:8080)
     ↓
Backend (http://backend-container:8000)
```

**Important:** In development, you'll access the app at:
- Frontend alone: **http://localhost:5173**
- Through Nginx: **http://localhost:8080**

---

## 🔐 Environment Variables

Create a `.env` file (or use `.env.example`):

```bash
VITE_API_BASE_URL=http://localhost:8080/api
VITE_APP_TITLE=Hello Deploy
```

Access in Svelte components via `import.meta.env.VITE_*`:

```svelte
<script>
  const apiBase = import.meta.env.VITE_API_BASE_URL;
</script>
```

---

## 🏗️ Architecture

### Component Hierarchy

```
App.svelte (Root)
├── Header
├── MainContent
│   ├── HelloSection
│   ├── PingCounter
│   └── MetricsDisplay
└── Footer
```

### Reactive Statements

Svelte uses labels to create reactive statements:

```svelte
<script>
  let count = 0;
  
  // This runs whenever count changes
  $: doubled = count * 2;
  
  // Side effects also use $:
  $: if (count > 10) console.warn('High count!');
</script>
```

---

## 🧪 Testing

Currently no tests configured. To add:

```bash
npm install --save-dev vitest @testing-library/svelte
```

Then create test files matching `**/*.test.js` pattern.

---

## 📦 Build Optimization

Vite automatically:
- Tree-shakes unused code
- Minifies JavaScript and CSS
- Chunks code for optimal loading
- Generates source maps (dev mode only)

Check build stats:

```bash
npm run build -- --debug
```

---

## 🐛 Troubleshooting

| Issue | Solution |
|-------|----------|
| Vite port 5173 in use | `npm run dev -- --port 3000` |
| Hot reload not working | Check browser cache, try hard refresh (Cmd+Shift+R) |
| CORS errors | Ensure backend is running and Nginx routing is correct |
| Build errors | Delete `node_modules/` and `package-lock.json`, then `npm install` |
| Docker won't start | Check Docker logs: `docker logs <container-id>` |

---

## 📚 Related Resources

- [Main deployment README](../README.md)
- [Svelte Documentation](https://svelte.dev/)
- [Vite Documentation](https://vitejs.dev/)
- [Nginx Configuration](../nginx/)

