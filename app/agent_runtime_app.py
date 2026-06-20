# Agent Runtime entry point
from app.agent import app as agent_app
from google.adk.agent_runtime import serve

serve(agent_app)
