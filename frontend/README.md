# Grocery Store Frontend - React + TypeScript

Modern React frontend with TypeScript for the Grocery Store API.

## Features

- **React 18** with TypeScript
- **Vite** for fast development and building
- **Axios** for API calls
- **Type-safe** API client
- **Responsive design**
- **Component-based architecture**

## Getting Started

### Install Dependencies

```bash
cd frontend
npm install
```

### Development Server

```bash
npm run dev
```

The app will be available at http://localhost:3000

The Vite dev server proxies `/api` requests to the backend at `http://localhost:8000`.

### Build for Production

```bash
npm run build
```

This builds the app to the `../static-react` directory, which can be served by the FastAPI backend.

## Project Structure

```
frontend/
├── src/
│   ├── components/         # React components
│   │   ├── Header.tsx
│   │   ├── Hero.tsx
│   │   ├── Sidebar.tsx
│   │   ├── ProductGrid.tsx
│   │   ├── ProductCard.tsx
│   │   ├── CartSidebar.tsx
│   │   └── StoreLocations.tsx
│   ├── api/               # API client
│   │   └── client.ts
│   ├── types/             # TypeScript types
│   │   └── index.ts
│   ├── App.tsx            # Main app component
│   ├── App.css            # App styles
│   ├── main.tsx           # Entry point
│   └── index.css          # Global styles
├── index.html
├── package.json
├── tsconfig.json
├── vite.config.ts
└── README.md
```

## Technology Stack

- **React 18** - UI framework
- **TypeScript 5** - Type safety
- **Vite 5** - Build tool
- **Axios** - HTTP client
- **CSS3** - Styling (no framework, custom CSS)

## Development

The development server runs on port 3000 and proxies API requests to port 8000.

Make sure the FastAPI backend is running on port 8000 before starting the frontend.

## Environment Variables

Create a `.env` file (copy from `.env.example`):

```
VITE_API_URL=http://localhost:8000/api
```

## Available Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run preview` - Preview production build
- `npm run lint` - Lint TypeScript files
