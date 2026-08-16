# Nova AI Groq Backend

## Railway
1. Put this `backend` folder in your Railway service/repository.
2. Add environment variables:
   - `GROQ_API_KEY` = your Groq API key
   - `GROQ_MODEL` = `llama-3.3-70b-versatile`
3. Railway should use the Procfile:
   `web: gunicorn app:app`
4. Test:
   `https://YOUR-RAILWAY-DOMAIN/health`

IMPORTANT: Never put GROQ_API_KEY in the React frontend or Netlify.
