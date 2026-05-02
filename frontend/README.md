# QuantFolio Landing Page

Premium Next.js landing page for QuantFolio / Profit Improvement Engine.

## Run Locally

```bash
cd frontend
npm install
npm run dev
```

Open:

```text
http://localhost:3000
```

## Connect CTA to Streamlit

Set:

```bash
NEXT_PUBLIC_APP_URL=http://127.0.0.1:8501
NEXT_PUBLIC_SAMPLE_REPORT_URL=/sample-report.html
```

Copy `.env.example` to `.env.local` for local overrides.

## Production Build

```bash
npm run build
npm run start
```

## Routes

- `/` landing page
- `/sample-report.html` static sample report
- Demo CTA uses `NEXT_PUBLIC_APP_URL`
