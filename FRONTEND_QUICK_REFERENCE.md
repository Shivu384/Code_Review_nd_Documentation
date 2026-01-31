# CodePilot Frontend - Quick Reference

## 🚀 Get Started in 30 Seconds

```bash
cd frontend
npm install
npm run dev
```

Then open `http://localhost:3000`

---

## 📍 Navigation

| Path | Page | Purpose |
|------|------|---------|
| `/` | Landing | Home page & intro |
| `/dashboard/review` | Code Review | Analyze code |
| `/dashboard/documentation` | Documentation | Generate docs |
| `/dashboard/history` | History | View past reviews |

---

## 🔌 API Methods

### In Your Component

```typescript
import { useAnalyzeCode } from '../hooks/useApi';

// Use the hook
const { data, loading, error, execute } = useAnalyzeCode();

// Call the API
const handleAnalyze = async () => {
  await execute({
    code: "const x = 1;",
    language: "javascript"
  });
};

// Render
return (
  <>
    {loading && <Loader />}
    {error && <ErrorState error={error} />}
    {data && <ReviewResult result={data} />}
  </>
);
```

---

## 🎨 Styling Examples

### Colors
```tsx
// Severity badge
<span className="px-2 py-1 bg-red-100 text-red-800 rounded text-xs font-bold">
  CRITICAL
</span>

// Card with hover
<div className="border border-gray-200 rounded-lg p-4 hover:shadow-lg transition-shadow">
  Content here
</div>
```

### Responsive
```tsx
<div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
  {/* Stacks on mobile, 2 cols on tablet, 3 on desktop */}
</div>
```

---

## 📦 File Locations

| What | Where |
|------|-------|
| API calls | `src/services/api.ts` |
| Hooks | `src/hooks/useApi.ts` |
| Types | `src/types/index.ts` |
| Colors/helpers | `src/utils/helpers.ts` |
| Components | `src/components/` |
| Pages | `src/pages/` |
| Routes | `src/routes/AppRoutes.tsx` |

---

## ⚡ Common Tasks

### Add a new page

1. Create `src/pages/MyPage.tsx`
2. Add route in `src/routes/AppRoutes.tsx`:
```tsx
<Route path="/mypage" element={<MyPage />} />
```
3. Add navigation link in `src/components/Navbar.tsx` or `Sidebar.tsx`

### Add a new component

1. Create `src/components/MyComponent.tsx`
2. Export from `src/components/index.ts`:
```tsx
export { default as MyComponent } from './MyComponent';
```
3. Use in other components:
```tsx
import { MyComponent } from '../components';
```

### Call a new API endpoint

1. Add method in `src/services/api.ts`:
```typescript
async myNewEndpoint(param: string) {
  const { data } = await this.axiosInstance.get(`/api/v1/endpoint/${param}`);
  return data;
}
```

2. Create hook in `src/hooks/useApi.ts`:
```typescript
export function useMyNewEndpoint() {
  return useAsync<ResponseType, [string]>(
    (param) => apiClient.myNewEndpoint(param),
    false
  );
}
```

3. Use in component:
```tsx
const { data, loading, error, execute } = useMyNewEndpoint();
```

---

## 🎯 Component Props

### CodeEditor
```tsx
<CodeEditor
  value={code}
  onChange={setCode}
  language="python"
  onLanguageChange={setLanguage}
  height="400px"
  showLanguageSelector={true}
  readOnly={false}
/>
```

### Loader
```tsx
<Loader message="Loading..." size="md" />
```

### ErrorState
```tsx
<ErrorState 
  error={apiError}
  onRetry={() => retryFunction()}
/>
```

### ReviewResult
```tsx
<ReviewResult 
  result={analysisResult}
  onDismiss={() => clearResult()}
/>
```

---

## 🧪 Testing Locally

### API Calls
Use Postman or curl:
```bash
curl -X POST http://localhost:8000/api/v1/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "code": "print(1)",
    "language": "python"
  }'
```

### Build
```bash
npm run build
npm run preview
```

---

## 📝 Environment Setup

Create `frontend/.env.local`:
```
VITE_API_BASE_URL=http://localhost:8000
```

---

## 🐛 Debug Mode

### Check API Calls
Browser DevTools → Network tab → Look for `/api/v1/` requests

### Check Component State
Browser DevTools → React tab → Inspect component

### Console Logs
All API errors logged to console

---

## 🎨 Tailwind Classes Reference

### Spacing
- `p-4` (padding), `m-4` (margin)
- `gap-4` (gap between items)
- `py-8` (padding vertical)

### Colors
- `text-gray-900` (text color)
- `bg-blue-600` (background)
- `border-gray-200` (border)

### Size
- `w-full`, `h-screen`
- `w-6 h-6` (for icons)

### Responsive
- `md:grid-cols-2` (2 columns on medium+ screens)
- `lg:flex` (flex on large screens)

---

## 📊 Key Files Summary

| File | Lines | Purpose |
|------|-------|---------|
| `src/services/api.ts` | ~100 | API client |
| `src/hooks/useApi.ts` | ~80 | API hooks |
| `src/pages/CodeReview.tsx` | ~120 | Review page |
| `src/pages/Documentation.tsx` | ~110 | Docs page |
| `src/pages/History.tsx` | ~170 | History page |
| `src/pages/Landing.tsx` | ~200 | Landing page |
| `src/components/CodeEditor.tsx` | ~90 | Monaco editor |
| `src/components/ReviewResult.tsx` | ~250 | Results display |

---

## 🔗 Useful Links

- [Tailwind Docs](https://tailwindcss.com)
- [React Docs](https://react.dev)
- [TypeScript Docs](https://www.typescriptlang.org)
- [Vite Docs](https://vitejs.dev)
- [Axios Docs](https://axios-http.com)
- [Framer Motion](https://www.framer.com/motion)
- [Lucide Icons](https://lucide.dev)

---

## ✅ Deployment

```bash
# Build
npm run build

# Upload dist/ folder to your host
# - Vercel: vercel
# - Netlify: netlify deploy --prod --dir=dist
# - S3: aws s3 sync dist/ s3://bucket-name
```

---

## 🆘 Common Issues

| Issue | Solution |
|-------|----------|
| Port 3000 taken | `npm run dev -- --port 3001` |
| API 404 | Check `VITE_API_BASE_URL` |
| Module not found | `npm install` and check imports |
| TypeScript error | `tsc --noEmit` |
| Styles not applied | Check Tailwind config |

---

**Last Updated**: January 30, 2026  
**Version**: 0.1.0
