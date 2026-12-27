"""Build structured, contract-checked rows for independent language review."""
from prose import SLOT, protected as is_protected, template, units


def _label(node):
    return ' '.join(node.text_content().split())


def _tag(node):
    return node.tag if isinstance(node.tag, str) else '#'


def build_rows(source, target):
    """Return review rows while enforcing placeholder and protected-node contracts."""
    source_nodes = list(source.iter())
    target_nodes = list(target.iter())
    if len(source_nodes) != len(target_nodes):
        raise ValueError('Visible structure length mismatch')
    visible = set(units(source))
    rows = []
    for index, (source_node, target_node) in enumerate(zip(source_nodes, target_nodes)):
        if source_node not in visible:
            continue
        if source_node.tag != target_node.tag or len(source_node) != len(target_node):
            raise ValueError(f'Structure mismatch at node {index}')
        source_template = template(source_node)
        target_template = template(target_node)
        source_slots = SLOT.findall(source_template)
        target_slots = SLOT.findall(target_template)
        if source_slots != target_slots:
            raise ValueError(f'Placeholder mismatch at node {index}: {source_slots} != {target_slots}')
        source_tags = [_tag(child) for child in source_node]
        target_tags = [_tag(child) for child in target_node]
        if source_tags != target_tags:
            raise ValueError(f'Child tag mismatch at node {index}')
        protected = [bool(is_protected(child)) for child in source_node]
        for child, translated, protected_child in zip(source_node, target_node, protected):
            if protected_child and child.text_content() != translated.text_content():
                raise ValueError(f'Protected child changed at node {index}')
        rows.append({
            'tag': source_node.tag,
            'source': source_template,
            'source_children': [_label(child) for child in source_node],
            'target': target_template,
            'target_children': [_label(child) for child in target_node],
            'source_tags': source_tags,
            'target_tags': target_tags,
            'protected_children': protected,
            'placeholders': {'source': source_slots, 'target': target_slots, 'match': True},
        })
    return rows
