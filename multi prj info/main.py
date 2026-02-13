from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from uuid import uuid4
import json
from typing import Optional
from job_store import JobStore
from tasks import generate_asset_task
from week4_streaming_agent import StreamingPandasAgent

app = FastAPI(title='ViralGen AI')
store = JobStore()
agent = None  # Lazy-loaded


def get_agent():
	"""Lazy-load the streaming agent."""
	global agent
	if agent is None:
		agent = StreamingPandasAgent('sample_sales_data.csv', verbose=False)
	return agent


class GenerateRequest(BaseModel):
	brief: str
	persona: str = 'Professional'
	platform: str = 'instagram'


class AgentQueryRequest(BaseModel):
	question: str


@app.post('/generate')
def generate(req: GenerateRequest):
	job_id = str(uuid4())
	store.create(job_id, {'status': 'queued', 'brief': req.brief, 'persona': req.persona, 'platform': req.platform})
	generate_asset_task.apply_async(args=[job_id, req.dict()])
	return {'job_id': job_id}


@app.get('/jobs/{job_id}')
def get_job(job_id: str):
	job = store.get(job_id)
	if not job:
		raise HTTPException(status_code=404, detail='job not found')
	return job


@app.get('/agent/query-stream')
async def agent_query_stream_get(question: str = "How many rows are in the dataset?"):
	"""Stream agent intermediate steps and final answer via GET."""
	agent_instance = get_agent()
	
	def event_generator():
		"""Generator for Server-Sent Events."""
		steps_buffer = []
		
		def step_callback(step_info):
			"""Called for each intermediate step."""
			steps_buffer.append(step_info)
			yield f"data: {json.dumps(step_info)}\n\n"
		
		# Execute query with streaming callbacks
		answer, steps = agent_instance.query_with_streaming(question, step_callback)
		
		# Yield all buffered steps
		for step in steps_buffer:
			yield f"data: {json.dumps(step)}\n\n"
		
		# Send final result
		final_step = {
			"step": len(steps) + 1,
			"type": "result",
			"answer": answer,
			"total_steps": len(steps)
		}
		yield f"data: {json.dumps(final_step)}\n\n"
	
	return StreamingResponse(event_generator(), media_type="text/event-stream")


@app.post('/agent/query-stream')
async def agent_query_stream_post(req: AgentQueryRequest):
	"""Stream agent intermediate steps and final answer via POST."""
	agent_instance = get_agent()
	
	def event_generator():
		"""Generator for Server-Sent Events."""
		steps_buffer = []
		
		def step_callback(step_info):
			"""Called for each intermediate step."""
			steps_buffer.append(step_info)
			yield f"data: {json.dumps(step_info)}\n\n"
		
		# Execute query with streaming callbacks
		answer, steps = agent_instance.query_with_streaming(req.question, step_callback)
		
		# Yield all buffered steps
		for step in steps_buffer:
			yield f"data: {json.dumps(step)}\n\n"
		
		# Send final result
		final_step = {
			"step": len(steps) + 1,
			"type": "result",
			"answer": answer,
			"total_steps": len(steps)
		}
		yield f"data: {json.dumps(final_step)}\n\n"
	
	return StreamingResponse(event_generator(), media_type="text/event-stream")


@app.get('/agent/info')
def agent_info():
	"""Get info about the loaded dataset."""
	agent_instance = get_agent()
	return {"info": agent_instance.get_dataframe_info()}

