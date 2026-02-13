from pymongo import MongoClient
from config import MONGO_URI


class JobStore:
	def __init__(self):
		try:
			client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=2000)
			# trigger server selection to detect failure early
			client.server_info()
			self.db = client['viralgen']
			self.col = self.db['jobs']
			self._memory = None
		except Exception:
			# Fallback to in-memory store if Mongo isn't available
			self.col = None
			self._memory = {}

	def create(self, job_id: str, data: dict):
		data = dict(data)
		data.update({'job_id': job_id})
		if self.col is not None:
			self.col.insert_one(data)
		else:
			self._memory[job_id] = data

	def update(self, job_id: str, data: dict):
		if self.col is not None:
			self.col.update_one({'job_id': job_id}, {'$set': data}, upsert=True)
		else:
			item = self._memory.get(job_id, {})
			item.update(data)
			item['job_id'] = job_id
			self._memory[job_id] = item

	def get(self, job_id: str):
		if self.col is not None:
			doc = self.col.find_one({'job_id': job_id})
			if not doc:
				return None
			doc.pop('_id', None)
			return doc
		else:
			return self._memory.get(job_id)

