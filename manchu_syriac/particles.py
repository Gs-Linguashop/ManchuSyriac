"""Join identified vowel particles without losing lexical source boundaries."""


def split_particles(source, particle, recipes):
    """Resolve an explicit ending and exact fused-form recipes, never by shape."""
    suffix = ""
    if particle is not None:
        if particle not in {"i", "o"} or len(source) <= 1 or not source.endswith(particle):
            raise ValueError("Attached particle must be i/o and match a nonempty host")
        source, suffix = source[:-1], particle
    while source in recipes:
        recipe = recipes[source]
        stem, ending = recipe["stem"], recipe["particle"]
        if not stem or ending not in {"i", "o"} or stem + ending != source:
            raise ValueError(f"Invalid attached-particle recipe: {source!r}")
        source, suffix = stem, ending + suffix
    return source, suffix
