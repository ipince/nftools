import json
import os


# Read the blocks data and write the slim version.
def slimify():
    blocks = load_blocks()
    slims = []
    for block in blocks:
        slim = {}
        # Only keep name, attributes, and the pathway-x entity.
        slim['name'] = block['name']
        slim['attributes'] = block['attributes']
        slim['entities'] = only_pathway_x(block['entities'])
        slims.append(slim)
    with open("../data/all_blocks_slim.json", 'w') as f:
        f.write(json.dumps(slims, indent=2))


def load_blocks():
    blocks = []
    with open("../data/all_blocks_genesis.json", "r") as f:
        blocks.extend(json.loads(f.read()))
    with open("../data/all_blocks_blackout.json", "r") as f:
        blocks.extend(json.loads(f.read()))
    return blocks


def only_pathway_x(entities):
    for entity in entities:
        if entity['entity_type']['zone'] == 'pathway-x':
            return [entity]
    raise Exception("did not find pathway-x entity")


# Merge all blocks in directory into a single json with ALL blocks.
def merge_files_in_dir_into_single_file(d, out):
    blocks = []
    for _, _, fnames in os.walk(d):
        for fname in fnames:
            with open(d+"/"+fname, 'r') as f:
                block = json.loads(f.read())
                blocks.append(block)
    # Write to single file.
    blocks = sorted(blocks, key=lambda b: b["name"])
    with open(out, "w") as f:
        f.write(json.dumps(blocks, indent=2))


slimify()
# merge_files_in_dir_into_single_file("Metadata", "all_blocks_blackout.json")

