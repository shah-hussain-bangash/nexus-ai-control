"""Pure validation of the current registry contract at the dispatch cutoff."""


def tool_contract_current(tool, envelope, *, tool_id, organization, environment):
    if tool is None or type(envelope) is not dict:
        return False
    contracts = {
        'supplier': ('supplier:read', 'suppliers'),
        'purchase': ('purchase:create', 'purchase_requests'),
    }
    expected = contracts.get(tool.kind)
    return bool(
        expected and tool.id == tool_id and tool.org_id == organization
        and tool.env == environment and tool.status == 'validated'
        and tool.version == '1.0'
        and envelope.get('tool_id') == tool_id
        and envelope.get('org_id') == organization
        and envelope.get('env') == environment
        and envelope.get('tool_version') == tool.version
        and envelope.get('schema_version') == '1'
        and (envelope.get('action'), envelope.get('resource')) == expected
    )
