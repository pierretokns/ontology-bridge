#!/usr/bin/env python3
"""Validate the v0.1 bridge contract and emit a deterministic Turtle projection."""
import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

ID = re.compile(r'[A-Za-z][A-Za-z0-9_-]*\Z')
CARDINALITY = {'one-to-one', 'one-to-many', 'many-to-one', 'many-to-many'}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def text(value):
    return isinstance(value, str) and bool(value.strip())


def iri(value):
    if not isinstance(value, str) or any(ord(c) <= 32 or c in '<>"{}|^`\\' for c in value):
        return False
    try:
        parsed = urlsplit(value)
        return parsed.scheme == 'https' and bool(parsed.hostname) and not parsed.username and not parsed.password
    except ValueError:
        return False


def exact_keys(obj, required, optional=()):
    require(isinstance(obj, dict), 'expected an object')
    require(set(required) <= obj.keys(), f'missing fields: {set(required) - obj.keys()}')
    require(obj.keys() <= set(required) | set(optional), f'unknown fields: {obj.keys() - set(required) - set(optional)}')


def validate(model):
    exact_keys(model, {'version', 'namespace', 'entities', 'relations'})
    require(model['version'] == '0.1', 'unsupported version')
    require(iri(model['namespace']) and model['namespace'].endswith(('/', '#')), 'namespace must be an HTTPS IRI ending / or #')
    require(isinstance(model['entities'], list) and model['entities'], 'entities must be a nonempty array')
    require(isinstance(model['relations'], list), 'relations must be an array')
    seen = set()
    common = {'id', 'label', 'definition', 'status', 'evidence'}
    for kind, fields in [('entities', {'identity', 'grain'}), ('relations', {'from', 'to', 'cardinality'})]:
        for entry in model[kind]:
            exact_keys(entry, common | fields, {'reviewed_by'})
            require(isinstance(entry['id'], str) and ID.fullmatch(entry['id']), 'invalid local identifier')
            require(entry['id'] not in seen, f'duplicate identifier: {entry["id"]}')
            seen.add(entry['id'])
            for field in {'label', 'definition'} | (fields if kind == 'entities' else set()):
                require(text(entry[field]), f'{entry["id"]}: missing {field}')
            require(entry['status'] in ('proposed', 'reviewed'), 'invalid status')
            if entry['status'] == 'reviewed':
                require(text(entry.get('reviewed_by')), 'reviewed entries need reviewed_by')
            if 'reviewed_by' in entry:
                require(text(entry['reviewed_by']), 'reviewed_by must be nonempty text')
            require(isinstance(entry['evidence'], list) and entry['evidence'], 'evidence must be a nonempty array')
            for evidence in entry['evidence']:
                exact_keys(evidence, {'source', 'note'})
                require(iri(evidence['source']) and text(evidence['note']), 'invalid evidence')
    entity_ids = {entry['id'] for entry in model['entities']}
    for relation in model['relations']:
        require(isinstance(relation['from'], str) and relation['from'] in entity_ids, 'unknown relation source')
        require(isinstance(relation['to'], str) and relation['to'] in entity_ids, 'unknown relation target')
        require(isinstance(relation['cardinality'], str) and relation['cardinality'] in CARDINALITY, 'invalid cardinality')
    return model


def literal(value):
    # JSON escapes are a subset of Turtle escapes for these Unicode strings.
    # Escape control characters explicitly: JSON's \b and \f are legal Turtle escapes.
    return json.dumps(value, ensure_ascii=False)


def export(model, allow_proposed=False):
    validate(model)
    entries = model['entities'] + model['relations']
    require(allow_proposed or all(e['status'] == 'reviewed' for e in entries), 'proposed entries require --allow-proposed')
    namespace = model['namespace']
    lines = ['@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .',
             '@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .',
             '@prefix bridge: <https://pierretokns.github.io/ontology-bridge/vocab#> .', '']
    for kind in ('entities', 'relations'):
        for entry in sorted(model[kind], key=lambda e: e['id']):
            subject = f'<{namespace}{entry["id"]}>'
            props = [('rdf:type', 'rdfs:Class' if kind == 'entities' else 'rdf:Property'),
                     ('rdfs:label', literal(entry['label'])), ('rdfs:comment', literal(entry['definition'])),
                     ('bridge:status', literal(entry['status']))]
            if kind == 'entities':
                props.extend((f'bridge:{key}', literal(entry[key])) for key in ('identity', 'grain'))
            else:
                props.extend([('rdfs:domain', f'<{namespace}{entry["from"]}>'), ('rdfs:range', f'<{namespace}{entry["to"]}>'), ('bridge:cardinality', literal(entry['cardinality']))])
            if 'reviewed_by' in entry:
                props.append(('bridge:reviewedBy', literal(entry['reviewed_by'])))
            for evidence in sorted(entry['evidence'], key=lambda e: (e['source'], e['note'])):
                # Blank node retains the source/note pairing; seeAlso enables simple source lookup.
                props.append(('rdfs:seeAlso', f'<{evidence["source"]}>'))
                props.append(('bridge:evidence', f'[ bridge:source <{evidence["source"]}> ; bridge:note {literal(evidence["note"])} ]'))
            lines.append(subject + ' ' + ' ;\n    '.join(p + ' ' + o for p, o in props) + ' .\n')
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['validate', 'export'])
    parser.add_argument('model', type=Path)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--allow-proposed', action='store_true')
    args = parser.parse_args()
    try:
        def unique_object(pairs):
            obj = {}
            for key, value in pairs:
                require(key not in obj, f'duplicate JSON key: {key}')
                obj[key] = value
            return obj
        model = json.loads(args.model.read_text(), object_pairs_hook=unique_object)
        validate(model)
        if args.command == 'validate':
            print(f'Valid v0.1 contract: {len(model["entities"])} entities, {len(model["relations"])} relations')
        else:
            result = export(model, args.allow_proposed)
            if args.output:
                args.output.write_text(result)
            else:
                print(result, end='')
        return 0
    except (ValueError, OSError, TypeError) as error:
        print(f'Error: {error}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
