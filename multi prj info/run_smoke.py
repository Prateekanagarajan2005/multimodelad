import json
from tasks import generate_asset_task

if __name__ == '__main__':
    res = generate_asset_task.run('local-test-1', {'brief':'red shoes','persona':'Witty','platform':'instagram'})
    print(json.dumps(res, indent=2))
