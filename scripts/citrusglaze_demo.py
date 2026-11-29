#!/usr/bin/env python3
"""Synthetic scoped-grant reference model; not production authentication/enforcement."""
import json


def decide(request, session, grant):
    if not session:
        return 'deny', 'unknown_session'
    if session.get('revoked'):
        return 'deny', 'session_revoked'
    if request['session'] != session['id'] or request['device'] != session['device']:
        return 'deny', 'session_binding_mismatch'
    if not grant:
        return 'deny', 'no_grant'
    if grant.get('revoked'):
        return 'deny', 'grant_revoked'
    for field, value in [('principal', session['principal']), ('device', request['device']), ('session', request['session']), ('action', request['action']), ('category', request['category']), ('policy', request['policy'])]:
        if grant[field] != value:
            return 'deny', 'grant_scope_mismatch'
    if not grant['start'] <= request['time'] < grant['expiry']:
        return 'deny', 'outside_grant_interval'
    return 'allow', 'matching_scoped_grant'


def fixture():
    session=dict(id='adult-session', principal='adult-demo',device='tablet-demo',revoked=False)
    grant=dict(principal='adult-demo',device='tablet-demo',session='adult-session',action='connect',category='restricted-demo',policy='demo-v1',start=10,expiry=15,revoked=False)
    request=dict(session='adult-session',device='tablet-demo',action='connect',category='restricted-demo',policy='demo-v1',time=12)
    return request,session,grant


def main():
    request,session,grant=fixture()
    cases=[('adult at minute 12',request,session,grant),('child on same tablet',dict(request,session='child-session'),dict(session,id='child-session',principal='child-demo'),grant),('adult at expiry',dict(request,time=15),session,grant),('unknown session',request,None,grant)]
    print(json.dumps({'scope':'Synthetic reference evaluation only; no signature, biometric, Cedar or packet enforcement.', 'cases':[{'case':name,'decision':decide(req,sess,g)[0],'reason':decide(req,sess,g)[1]} for name,req,sess,g in cases]},indent=2))

if __name__=='__main__':
    main()
