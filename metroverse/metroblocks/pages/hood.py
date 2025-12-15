import traceback

from flask import request, render_template

from api import api

from . import blocks as blockspage
from . import boost
from . import content
from . import util

HOOD_SIZE_LIMIT = 300
BLOCK_RENDER_LIMIT = 50


def hood(blocks=None):
    """Renders the Hood Simulator page"""
    if blocks is None or blocks == "":
        return render_template("hood.html", data={"size": 0})

    include_staked = request.args.get("staked", default=False, type=bool)
    try:
        # TODO: Validate input
        indeces = list(map(lambda s: int(s.strip()), blocks.split(",")))
        if len(indeces) > HOOD_SIZE_LIMIT:
            return render_template("hood.html", data={"size": len(indeces)})

        # Get data from API.
        blocks = api.blocks_from_indeces(indeces)
        hood_data = api.hood(indeces)

        boosted_score = hood_data["boosted_score"]
        tboost = hood_data["earned_boost_bps"]
        score = hood_data["raw_score"]
        lhm = hood_data["large_hood_multiplier"]

        last_stake_update = api.last_stake_update()
        names = [b['name'] for b in blocks]

        rendered_boosts = boost.render_boosts(blocks, highlight=True, render_stacked=True)

        expansions = api.hood_expansions(indeces, include_staked=include_staked)
        rendered_expansions = render_expansions(indeces, expansions, boosted_score, last_stake_update, include_staked)

        rendered_blocks = ""
        if len(blocks) <= BLOCK_RENDER_LIMIT:
            rendered_blocks += f"<h1>Blocks (only first {BLOCK_RENDER_LIMIT})</h1>"
            for b in blocks:
                rendered_blocks += f"<div class='row'>{blockspage.render_block(b)}</div>"

        data = {
            "size": len(blocks),
            "lhm": lhm,
            "blocks": blocks,
            "names": names,
            "tboost": tboost,
            "score": score,
            "boosted_score": boosted_score,
            "rendered_boosts": rendered_boosts,
            "rendered_expansions": rendered_expansions,
            "rendered_blocks": rendered_blocks,
        }
        return render_template("hood.html", data=data)

    except Exception:
        # TODO: use an error template.
        traceback.print_exc()
        return content.with_body(
            "Failed to understand input. Please use comma-separated list of block numbers, like this: <code><a href='/hood/1,2,3'>1,2,3</a></code>",
            'hoods')


def top_expansions(indeces, expansions, boosted_score, num=100):
    prepared = []
    for i in range(num):
        delta = util.fmt_score(expansions[i]['score'] - boosted_score)
        expand = f"/hood/{','.join(map(str, indeces + [expansions[i]['block']['num']]))}"
        staked = 'Yes' if expansions[i]['block']['staked'] \
            else f"No (<a target='_blank' href={util.opensea(expansions[i]['block'])}>OpenSea</a>)"
        prepared.append({
            "num": expansions[i]["block"]["num"],
            "name": expansions[i]["block"]["name"],
            "boost": expansions[i]["boost"] / 100,
            "score": util.fmt_score(expansions[i]["score"]),
            "delta": delta,
            "expand": expand,
            "staked": staked,
        })
    return prepared


def render_expansions(indeces, expansions, boosted_score, last_stake_update, staked_included):
    data = {
        "by_score": top_expansions(indeces, expansions["by_score"], boosted_score),
        "by_boost": top_expansions(indeces, expansions["by_boost"], boosted_score),
        "last_stake_update": last_stake_update,
        "staked_included": staked_included,
    }
    return render_template("expansion.html", data=data)
