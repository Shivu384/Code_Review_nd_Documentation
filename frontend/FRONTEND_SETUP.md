# CodePilot Frontend - Setup & Build Guide

## Quick Start (2 minutes)

### Prerequisites
- Node.js 16+ 
- Backend running on `http://localhost:8000`

### Steps

```bash
# 1. Navigate to frontend directory
cd frontend

# 2. Install dependencies (first time only)
npm install

# 3. Start development server
npm run dev
```

Open `http://localhost:3000` in your browser.

---

## Detailed Setup

### 1. Install Node Dependencies

```bash
cd frontend
npm install
```

This installs all required packages:
- React 18
- TypeScript
- Tailwind CSS
- Vite
- Monaco Editor
- Framer Motion
- Axios
- React Router
- Lucide Icons
- And more...

### 2. Environment Configuration

Create `.env.local`:

```bash
cp .env.example .env.local
```

Edit `.env.local` if your backend is not on `localhost:8000`:

```
VITE_API_BASE_URL=http://localhost:8000
```

### 3. Development Server

```bash
npm run dev
```

The app will be available at `http://localhost:3000`.

The dev server includes:
- Hot module replacement (HMR)
- API proxy to backend (configured in vite.config.ts)
- TypeScript checking

---

## Build for Production

### Build

```bash
npm run build
```

This creates an optimized production build in `dist/`.

Output:
- Minified JavaScript
- Optimized CSS
- Tree-shaken dependencies
- Sourcemaps (optional)

### Preview Production Build

```bash
npm run preview
```

This serves the production build locally for testing.

### Deployment

Copy the `dist/` directory to your web server:

```bash
# AWS S3
aws s3 sync dist/ s3://your-bucket-name

# Or use deployment platforms:
# - Vercel: npm install -g vercel && vercel
# - Netlify: npm install -g netlify-cli && netlify deploy
```

---

## Project Structure

```
frontend/
├── src/
│   ├── components/           # Reusable UI components
│   │   ├── Navbar.tsx
│   │   ├── Sidebar.tsx
│   │   ├── CodeEditor.tsx   # Monaco editor
│   │   ├── ReviewResult.tsx # Results display
│   │   ├── DocumentationResult.tsx
│   │   ├── Loader.tsx
│   │   ├── ErrorState.tsx
│   │   ├── Footer.tsx
│   │   └── index.ts         # Barrel export
│   │
│   ├── pages/                # Page-level components
│   │   ├── Landing.tsx       # Landing page (/)
│   │   ├── Dashboard.tsx     # Main layout (/dashboard)
│   │   ├── CodeReview.tsx    # Code review (/dashboard/review)
│   │   ├── Documentation.tsx # Docs generator (/dashboard/documentation)
│   │   └── History.tsx       # History (/dashboard/history)
│   │
│   ├── services/
│   │   └── api.ts            # Axios client & API methods
│   │
│   ├── routes/
│   │   └── AppRoutes.tsx      # React Router configuration
│   │
│   ├── hooks/
│   │   └── useApi.ts          # API hooks
│   │
│   ├── types/
│   │   └── index.ts           # TypeScript interfaces
│   │
│   ├── utils/
│   │   └── helpers.ts         # Utility functions
│   │
│   ├── App.tsx                # Main component
│   ├── App.css                # Global styles
│   └── main.tsx               # Entry point
│
├── public/                     # Static assets
├── index.html                 # HTML template
├── vite.config.ts             # Vite configuration
├── tsconfig.json              # TypeScript config
├── tailwind.config.js         # Tailwind CSS config
├── postcss.config.js          # PostCSS config
├── package.json               # Dependencies & scripts
├── .env.example               # Environment variables template
└── README.md                  # Frontend documentation
```

---

## Key Files Explained

### `src/services/api.ts`
Centralized API client using Axios. All backend API calls go through here.

```typescript
// Usage in components:
const { data, loading, error, execute } = useAnalyzeCode();
await execute({ code, language });
```

### `src/hooks/useApi.ts`
Custom hooks that wrap the API client for easy use in React components.

Hooks available:
- `useAnalyzeCode()` - POST /api/v1/analyze
- `useGenerateDocumentation()` - POST /api/v1/document
- `useListReviews()` - GET /api/v1/reviews
- `useGetReviewDetails()` - GET /api/v1/reviews/{id}
- `useGetReviewComments()` - GET /api/v1/reviews/{id}/comments

### `src/types/index.ts`
TypeScript type definitions for all API responses. This ensures type safety throughout the app.

### `src/utils/helpers.ts`
Utility functions:
- `getSeverityColor()` - Color coding for severity levels
- `formatDate()` - Format timestamps
- `getErrorMessage()` - Extract error messages
- `copyToClipboard()` - Copy text to clipboard
- And more...

---

## Available Scripts

```bash
# Development
npm run dev              # Start dev server (localhost:3000)
npm run preview         # Preview production build locally

# Building
npm run build           # Create production build
npm run lint            # Run ESLint

# Type checking
tsc --noEmit            # Check TypeScript types
tsc -b                  # Incremental build
```

---

## API Endpoints Reference

All endpoints are relative to `VITE_API_BASE_URL` (default: `http://localhost:8000`).

### Code Analysis
```
POST /api/v1/analyze
Content-Type: application/json

{
  "code": "def hello():\n    print('world')",
  "language": "python",
  "filename": "main.py"
}

Response:
{
  "language": "python",
  "findings": [
    {
      "severity": "medium",
      "category": "quality",
      "rule": "missing-docstring",
      "message": "Missing function docstring",
      "line": 1,
      "column": 0,
      "fix_suggestion": "Add a docstring",
      "tool": "pylint"
    }
  ],
  "comments": [...],
  "metrics": {...},
  "summary": "1 issue found",
  "review_summary": "Overall quality is good..."
}
```

### Documentation Generation
```
POST /api/v1/document
Content-Type: application/json

{
  "code": "def hello():\n    print('world')",
  "language": "python"
}

Response:
{
  "content": "# hello\n\nPrints 'world' to console..."
}
```

### List Reviews
```
GET /api/v1/reviews?limit=50&offset=0

Response:
{
  "reviews": [
    {
      "review_id": "uuid",
      "pr_id": "123",
      "repo_id": "owner/repo",
      "status": "completed",
      "findings_summary": {
        "critical": 0,
        "high": 1,
        "medium": 3,
        "low": 2,
        "info": 0
      },
      "comments_count": 5,
      "created_at": "2026-01-30T10:00:00Z",
      "updated_at": "2026-01-30T10:05:00Z"
    }
  ],
  "total": 42,
  "limit": 50,
  "offset": 0
}
```

---

## Styling & Theming

### Tailwind CSS
All styles use Tailwind CSS utility classes. Config in `tailwind.config.js`.

### Color Scheme
- **Primary**: Blue (`blue-600`, `blue-100`, etc.)
- **Severity Levels**:
  - Critical: Red
  - High: Orange
  - Medium: Yellow
  - Low: Blue
  - Info: Gray

### Responsive Breakpoints
- `sm:` - 640px
- `md:` - 768px
- `lg:` - 1024px
- `xl:` - 1280px

---

## Troubleshooting

### Development Server Issues

**Port 3000 in use:**
```bash
npm run dev -- --port 3001
```

**Backend not responding:**
1. Check backend is running: `curl http://localhost:8000/health`
2. Update `VITE_API_BASE_URL` in `.env.local`
3. Check CORS settings in backend

**TypeScript errors:**
```bash
tsc --noEmit
```

### Build Issues

**Memory error during build:**
```bash
NODE_OPTIONS=--max-old-space-size=4096 npm run build
```

**Module not found:**
```bash
rm -rf node_modules
rm package-lock.json
npm install
```

---

## Performance Tips

1. **Code Splitting**: Routes are automatically split by Vite
2. **Lazy Loading**: Use `React.lazy()` for large components
3. **Image Optimization**: Use SVG icons (Lucide)
4. **Memoization**: Components use `memo()` where appropriate

---

## Next Steps

1. **Local Testing**: Start dev server and test all features
2. **Backend Integration**: Verify API endpoints work
3. **Production Build**: Run `npm run build` to create optimized bundle
4. **Deployment**: Deploy `dist/` folder to your hosting

---

## Support

For issues:
1. Check terminal logs
2. Check browser console (F12)
3. Verify backend is running
4. Check environment variables

---

**Last Updated**: January 30, 2026
**Version**: 0.1.0
