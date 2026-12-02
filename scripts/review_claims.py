"""Optional advisory review of sanitized operational claims, not credentials."""
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen

root = Path(__file__).resolve().parents[1]
state = {
    'evidence': {
        'scheduler': 'Slurm allocates CPU/GPU and runs batch jobs. No live query in this publication task.',
        'pytorch': '2026-11-26 CPU and GPU smoke tests completed 0:0. Existing environment may change later.',
        'mpi': 'Historical container launcher used isolated mode and shared-memory communication only.',
        'clients': 'Official Codex docs list .agents/skills. Claude Code docs list .claude/skills. Tencent CodeBuddy IDE docs list .codebuddy/skills. WorkBuddy-specific import has not been confirmed or tested.',
        'benefit': 'No controlled study of campus compute utilization has been performed. Docs propose resource matching, avoiding failed work and idle services.'},
    'claims': {
        'freshness': 'Historical partitions, accounts and tested environments must be rechecked before use.',
        'completion': 'Slurm COMPLETED does not itself establish scientific validity.',
        'parallel': 'Increasing node count alone does not enable the historical isolated MPI container to run across nodes.',
        'workbuddy': 'CodeBuddy IDE paths must not be claimed as universally valid for WorkBuddy. Prefer explicit file reading with an execution-permission caveat.',
        'learning': 'Reading a skill supplies task instructions, not trained model weights or SSH authorization.',
        'utilization': 'The project aims to improve useful throughput, but cannot claim a measured percentage increase in campus utilization.'}}
questions = {name: {'type': 'choice', 'instructions': 'Assess this claim against the evidence: ' + claim,
                   'criteria': {'supported': 'Consistent with the evidence and its limits',
                                'contradicted': 'Conflicts with evidence', 'unknown': 'Insufficient evidence'}}
             for name, claim in state['claims'].items()}
result = {'scope': 'Sanitized operational claims only; no credentials or user files sent',
          'policy': 'Advisory, not authorization. Low confidence (<0.8) or non-supported needs reasoning review.',
          'state': state}
key = os.environ.get('TYPESAFE_API_KEY')
if not key:
    result['status'] = 'UNAVAILABLE_NO_CREDENTIAL'
else:
    base = os.environ.get('TYPESAFE_BASE_URL', 'https://api.typesafe.ai').rstrip('/')
    endpoint = base if base.endswith('/systemone') else base + ('/systemone' if base.endswith('/v1') else '/v1/systemone')
    body = {'model': os.environ.get('TYPESAFE_DEFAULT_MODEL', 'jev-latest'), 'state': state, 'questions': questions}
    request = Request(endpoint, json.dumps(body).encode(), headers={'Authorization': 'Bearer ' + key, 'Content-Type': 'application/json'})
    try:
        with urlopen(request, timeout=25) as response:
            reply = json.load(response)
        result.update(status='COMPLETED', review={k: reply[k] for k in ('model', 'answers', 'usage') if k in reply})
    except Exception as exc:
        result.update(status='UNAVAILABLE', error_type=type(exc).__name__, http_status=getattr(exc, 'code', None))
target = root / 'records/semantic-review-20261202.json'
target.parent.mkdir(exist_ok=True)
target.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
print(json.dumps(result, ensure_ascii=False, indent=2))
