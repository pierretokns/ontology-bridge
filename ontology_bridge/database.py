"""Opt-in PostgreSQL information_schema capture via an existing named libpq service."""
import json
import re
from .core import command

POSTGRES_SCHEMA_SQL = """BEGIN READ ONLY;
SET LOCAL statement_timeout = '15s';
SELECT coalesce(json_agg(row_to_json(c)), '[]'::json) FROM (
 SELECT table_catalog,table_schema,table_name,column_name,data_type,is_nullable,ordinal_position
 FROM information_schema.columns
 WHERE table_schema NOT IN ('pg_catalog','information_schema')
 ORDER BY table_catalog,table_schema,table_name,ordinal_position LIMIT 5000
) c;
ROLLBACK;"""


def import_columns(graph,service,rows):
    resource='postgresql-service://'+service
    raw=json.dumps(rows,sort_keys=True);receipt=graph.source(resource,raw,'information_schema.columns','Schema metadata only; no table rows')
    for row in rows:
        scope='.'.join(row[k] for k in ('table_catalog','table_schema','table_name'))
        table=graph.node('Table',resource+'/'+scope,scope,receipt,database=row['table_catalog'],schema=row['table_schema'])
        field=graph.node('Column',resource+'/'+scope+'/'+row['column_name'],row['column_name'],receipt,data_type=row['data_type'],nullable=row['is_nullable']=='YES',ordinal=row['ordinal_position'])
        graph.edge(table,'has_column',field,receipt)
    if len(rows)>=5000:graph.issue(resource,'Metadata row cap reached (5,000); narrow the database role/scope')


def postgres_schema(graph,service):
    if not re.fullmatch(r'[A-Za-z][A-Za-z0-9_.-]{0,95}',service):raise ValueError('Use a named libpq service, not a credential URI')
    raw=command(['psql','--no-psqlrc','--no-password','--quiet','--tuples-only','--no-align','--set','ON_ERROR_STOP=1','--dbname','service='+service,'--command',POSTGRES_SCHEMA_SQL])
    if len(raw)>2_000_000:raise ValueError('Schema metadata exceeds output byte limit')
    rows=json.loads(raw)
    if not isinstance(rows,list):raise ValueError('Unexpected PostgreSQL metadata result')
    import_columns(graph,service,rows)
