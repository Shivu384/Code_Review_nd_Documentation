# CodePilot Frontend

Production-ready React.js frontend for CodePilot AI-powered Code Review and Documentation Bot.

## Tech Stack

- **React 18** - UI Framework
- **TypeScript** - Type Safety
- **Vite** - Build Tool
- **Tailwind CSS** - Styling
- **Shadcn/UI Components** - Design System
- **Monaco Editor** - Code Editor
- **Framer Motion** - Animations
- **Axios** - HTTP Client
- **React Router** - Routing
- **Lucide React** - Icons

## Project Structure

```
src/
├── components/          # Reusable UI components
│   ├── CodeEditor.tsx      # Monaco editor wrapper
│   ├── ReviewResult.tsx     # Code review results display
│   ├── DocumentationResult.tsx  # Documentation display
│   ├── Loader.tsx           # Loading spinner
│   ├── ErrorState.tsx       # Error boundary
│   ├── Navbar.tsx           # Top navigation
│   ├── Sidebar.tsx          # Dashboard sidebar
│   └── Footer.tsx           # Footer
├── pages/               # Page components (routes)
│   ├── Landing.tsx         # Landing page
│   ├── Dashboard.tsx        # Main dashboard layout
│   ├── CodeReview.tsx       # Code review page
│   ├── Documentation.tsx    # Documentation generator page
│   └── History.tsx          # Review history page
├── services/
│   └── api.ts              # Axios API client (centralized)
├── routes/
│   └── AppRoutes.tsx        # React Router configuration
├── hooks/
│   └── useApi.ts            # Custom hooks for API calls
├── types/
│   └── index.ts             # TypeScript type definitions
├── utils/
│   └── helpers.ts           # Utility functions
├── App.tsx              # Main App component
├── App.css              # Global styles
└── main.tsx             # Entry point
```

## Setup

### Prerequisites

- Node.js 16+ and npm/yarn
- Backend running on `http://localhost:8000` (or update `VITE_API_BASE_URL`)

### Installation

1. **Install dependencies**
   ```bash
   cd frontend
   npm install
   ```

2. **Create environment file**
   ```bash
   cp .env.example .env.local
   ```
   Update `VITE_API_BASE_URL` if your backend is running on a different URL.

3. **Start development server**
   ```bash
   npm run dev
   ```

   The app will be available at `http://localhost:3000`

### Build for Production

```bash
npm run build
npm run preview
```

## Key Features

### 1. **Code Review Page**
- Paste code in Monaco Editor
- Select programming language (Python, JavaScript, TypeScript)
- Run AI-powered analysis
- View findings with severity levels
- See actionable suggestions

### 2. **Documentation Generator**
- Paste code
- Generate clean, professional documentation
- Copy documentation to clipboard
- Support for multiple languages

### 3. **History Page**
- View all past reviews
- Filter by repository and status
- See detailed findings summary
- Track analysis trends

### 4. **Responsive Design**
- Desktop-first but mobile-compatible
- Tailwind CSS breakpoints
- Sidebar navigation (collapsible on mobile)
- Optimized for developer workflow

## API Integration

The frontend integrates with the backend APIs:

### Code Review
```
POST /api/v1/analyze
Request:
{
  "code": "string",
  "language": "python|javascript|typescript",
  "filename": "optional string"
}
Response:
{
  "language": "string",
  "findings": [...],
  "comments": [...],
  "metrics": {...},
  "summary": "string",
  "review_summary": "string"
}
```

### Documentation Generation
```
POST /api/v1/document
Request:
{
  "code": "string",
  "language": "string"
}
Response:
{
  "content": "markdown string"
}
```

### List Reviews
```
GET /api/v1/reviews?limit=50&offset=0
Response:
{
  "reviews": [...],
  "total": number,
  "limit": number,
  "offset": number
}
```

### Get Review Details
```
GET /api/v1/reviews/{review_id}
Response: ReviewDetailResponse
```

## Development Workflow

1. **Component Development**
   - Create new components in `src/components/`
   - Use TypeScript for type safety
   - Import types from `src/types/index.ts`

2. **Adding API Endpoints**
   - Add method to `src/services/api.ts`
   - Create hook in `src/hooks/useApi.ts`
   - Use in components with `const { data, loading, error, execute } = useAsync(...)`

3. **Styling**
   - Use Tailwind CSS classes
   - Follow design system (colors, spacing, typography)
   - Add responsive breakpoints with `sm:`, `lg:`, etc.

4. **Routing**
   - Add routes to `src/routes/AppRoutes.tsx`
   - Use `<Link>` for client-side navigation
   - Navigation is automatically highlighted based on current route

## Environment Variables

Create `.env.local` in the `frontend/` directory:

```
VITE_API_BASE_URL=http://localhost:8000
```

**Note**: All environment variables must be prefixed with `VITE_` to be accessible in the frontend (Vite requirement).

## Error Handling

The frontend includes comprehensive error handling:
- `ErrorState` component for displaying API errors
- `useAsync` hook handles loading and error states
- Graceful fallbacks for failed API calls
- User-friendly error messages

## Performance Optimizations

1. **Code Splitting** - Routes are lazy-loaded via React Router
2. **Image Optimization** - SVG icons (Lucide React)
3. **Memoization** - Components use `React.memo` where appropriate
4. **Debouncing** - Code editor input debounced
5. **Caching** - Backend implements Redis caching for LLM responses

## Browser Support

- Chrome/Edge (latest)
- Firefox (latest)
- Safari (latest)
- Responsive design for tablets and mobile devices

## Troubleshooting

### Port 3000 already in use
```bash
npm run dev -- --port 3001
```

### Backend not responding
- Check backend is running on `http://localhost:8000`
- Update `VITE_API_BASE_URL` in `.env.local`
- Check CORS settings in backend (`fastapi.middleware.cors`)

### TypeScript errors
```bash
npm run lint  # Check linter
tsc --noEmit  # Check types
```

## Production Deployment

1. **Build**
   ```bash
   npm run build
   ```

2. **Deploy static files** from `dist/` directory to:
   - AWS S3 + CloudFront
   - Vercel
   - Netlify
   - GitHub Pages
   - Your own web server

3. **Environment Variables**
   - Set `VITE_API_BASE_URL` to production backend URL
   - Build with production environment variables

Example with environment variables:
```bash
VITE_API_BASE_URL=https://api.codepilot.io npm run build
```

## Testing

(Ready for addition)

```bash
npm test              # Run unit tests
npm run test:e2e     # Run E2E tests
```

## Contributing

1. Follow TypeScript strict mode
2. Add types for all props and return values
3. Use utility functions from `src/utils/helpers.ts`
4. Keep components focused and reusable
5. Test API integration thoroughly

## License

MIT
