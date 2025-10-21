Execute the following commands in sequence:


uv run uvicorn main:app
you do not need to run this, in order to debud this you need to click:
Python Debugger: Debug using launch.json and select Debug FastAPI using Inngest

npx inngest-cli@latest dev -u http://127.0.0.1:8000/api/inngest --no-discovery
open inngest server: 127.0.0.1:8288/

docker pull qdrant/qdrant

docker run -d --name qdrantRagDb -p 6333:6333 -v "$(pwd)/qdrant_storage:/qdrant/storage" qdrant/qdrant

check Qdrant dashboard: http://localhost:6333/dashboard#/welcome


uv run streamlit run streamlit_webapp.py
# to run streamlit