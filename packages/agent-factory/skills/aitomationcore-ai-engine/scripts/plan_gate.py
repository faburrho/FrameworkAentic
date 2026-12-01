#!/usr/bin/env python3
"""Offline structural and estimated budget checks. No dispatch or live authorization."""
import argparse
from collections import deque
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT.parents[1]
STATES = {'BACKLOG','PLANNED','WAIT_AGENT','READY','WAIT_APPROVAL','PAUSED_BUDGET','RUNNING','IN_REVIEW','COMPLETED','BLOCKED','FAILED','CANCELLED'}

def integer(value, label):
    if type(value) is not int or value < 0:
        raise ValueError(f'{label} must be a nonnegative integer')
    return value

def assess(plan, role_ids, model_profiles):
    if not isinstance(plan, dict):
        raise ValueError('plan must be an object')
    for key in ('tenant_id','project_id','run_id'):
        if not isinstance(plan.get(key), str) or not plan[key].strip():
            raise ValueError(f'missing {key}')
    if plan.get('mode') not in ('PLAN','EXECUTE'):
        raise ValueError('invalid mode')
    if integer(plan.get('plan_version'), 'plan_version') < 1:
        raise ValueError('plan_version must be positive')
    cap = integer(plan.get('daily_token_cap'), 'daily_token_cap')
    remaining = integer(plan.get('remaining_tokens'), 'remaining_tokens')
    money = integer(plan.get('approved_remaining_usd_micros'), 'approved_remaining_usd_micros')
    if cap > 300000 or remaining > cap:
        raise ValueError('daily cap exceeds default policy or remaining exceeds cap')
    tasks = plan.get('tasks')
    if not isinstance(tasks,list) or not tasks:
        raise ValueError('tasks must be a nonempty list')
    by_id={}
    for task in tasks:
        if not isinstance(task,dict): raise ValueError('task must be an object')
        tid=task.get('id')
        if not isinstance(tid,str) or not tid.strip() or tid in by_id:
            raise ValueError(f'invalid or duplicate task ID: {tid}')
        role_id = task.get('role_id')
        state = task.get('state')
        if not isinstance(role_id, str) or role_id not in role_ids:
            raise ValueError(f'{tid}: unknown role')
        if not isinstance(state, str) or state not in STATES:
            raise ValueError(f'{tid}: unknown state')
        for key in ('estimated_tokens','estimated_cost_usd_micros'):
            integer(task.get(key), f'{tid}: {key}')
        effort = task.get('model_effort')
        if not isinstance(effort, str) or (effort != 'deterministic' and effort not in model_profiles):
            raise ValueError(f'{tid}: invalid model_effort')
        if not isinstance(task.get('tool_id'),str) or not task['tool_id'].strip():
            raise ValueError(f'{tid}: tool_id required')
        checks=task.get('acceptance')
        if not isinstance(checks,list) or not checks or not all(isinstance(x,str) and x.strip() for x in checks):
            raise ValueError(f'{tid}: acceptance criteria required')
        deps=task.get('dependencies')
        if not isinstance(deps,list) or not all(isinstance(x,str) for x in deps) or len(set(deps))!=len(deps):
            raise ValueError(f'{tid}: invalid dependencies')
        by_id[tid]=task
    for tid,task in by_id.items():
        if any(d not in by_id for d in task['dependencies']):
            raise ValueError(f'{tid}: unknown dependency')
    # Kahn topological sort; handles large graphs without recursion.
    degrees={t:len(v['dependencies']) for t,v in by_id.items()}
    children={t:[] for t in by_id}
    for t,v in by_id.items():
        for d in v['dependencies']: children[d].append(t)
    queue = deque(task_id for task_id, degree in degrees.items() if degree == 0)
    order = []
    while queue:
        task_id = queue.popleft()
        order.append(task_id)
        for c in children[task_id]:
            degrees[c]-=1
            if degrees[c]==0: queue.append(c)
    if len(order)!=len(by_id): raise ValueError('dependency cycle detected')
    pending=[t for t in tasks if t['state'] not in ('COMPLETED','CANCELLED')]
    total_tokens=sum(t['estimated_tokens'] for t in pending)
    total_money=sum(t['estimated_cost_usd_micros'] for t in pending)
    candidates = {}
    for task_id in order:
        task = by_id[task_id]
        state = task['state']
        dependencies = task['dependencies']
        if state in ('COMPLETED', 'RUNNING', 'IN_REVIEW'):
            if any(by_id[dep]['state'] != 'COMPLETED' for dep in dependencies):
                raise ValueError(f'{task_id}: {state} with incomplete prerequisite')
        elif state in ('PLANNED', 'WAIT_AGENT', 'READY', 'WAIT_APPROVAL', 'PAUSED_BUDGET'):
            if any(candidates[dep] in ('FAILED', 'CANCELLED', 'BLOCKED') for dep in dependencies):
                state = 'BLOCKED'
            elif any(candidates[dep] != 'COMPLETED' for dep in dependencies):
                state = 'WAIT_AGENT'
            elif task['estimated_tokens'] > remaining:
                state = 'PAUSED_BUDGET'
            elif task['estimated_cost_usd_micros'] > money:
                state = 'WAIT_APPROVAL'
            elif state in ('PLANNED', 'WAIT_AGENT', 'READY'):
                state = 'READY'
        candidates[task_id] = state
    fits=total_tokens<=remaining and total_money<=money
    return {'structurally_valid':True,'estimated_plan_fits_remaining_budget':fits,'pending_estimated_tokens':total_tokens,'pending_estimated_cost_usd_micros':total_money,'topological_order':order,'candidate_states':candidates,'execution_authorized':False,'note':'Offline estimates only; READY is dependency readiness, not authorization. Live evidence, tool validation, approval and atomic reservation are required.'}

def load_catalog():
    roles = json.loads((CATALOG / 'registry/agents.json').read_bytes())
    profiles = json.loads((CATALOG / 'registry/model-profiles.json').read_bytes())
    return {role['id'] for role in roles}, profiles['profiles']


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('plan',type=Path); args=ap.parse_args()
    try:
        role_ids, model_profiles = load_catalog()
        result = assess(json.loads(args.plan.read_bytes()), role_ids, model_profiles)
        print(json.dumps(result,indent=2))
        return 0 if result['estimated_plan_fits_remaining_budget'] else 2
    except (ValueError,TypeError,KeyError,OSError) as e:
        print(json.dumps({'structurally_valid':False,'error':str(e),'execution_authorized':False}),file=sys.stderr)
        return 1
if __name__=='__main__': sys.exit(main())
