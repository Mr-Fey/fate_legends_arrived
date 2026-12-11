from settings import conf


def _rank_index(rank: str) -> int:
    ranks = conf.character_settings["ranks_standard"]
    try:
        return ranks.index(rank)
    except ValueError as error:
        raise ValueError(f"Unknown character rank: {rank!r}") from error


def next_rank_experience(rank: str) -> int:
    return conf.character_settings["rank_experience_thresholds"].get(rank) or 0


def advance_with_experience(
    rank: str,
    experience: int,
    amount: int,
) -> tuple[str, int, int, int]:
    if amount <= 0 or experience < 0:
        raise ValueError("Experience and amount must be non-negative, with a positive amount")

    rank_index = _rank_index(rank)
    ranks = conf.character_settings["ranks_standard"]
    total_experience = experience + amount
    ranks_gained = 0

    while rank_index < len(ranks) - 1:
        threshold = next_rank_experience(ranks[rank_index])
        if not threshold or total_experience < threshold:
            break
        total_experience -= threshold
        rank_index += 1
        ranks_gained += 1

    new_rank = ranks[rank_index]
    return (
        new_rank,
        total_experience if next_rank_experience(new_rank) else 0,
        next_rank_experience(new_rank),
        ranks_gained,
    )


def advance_with_grail(
    rank: str,
    experience: int,
    rank_steps: int = 2,
) -> tuple[str, int, int, int]:
    if rank_steps <= 0 or experience < 0:
        raise ValueError("Experience must be non-negative and rank steps positive")

    ranks = conf.character_settings["ranks_standard"]
    rank_index = _rank_index(rank)
    new_rank_index = min(rank_index + rank_steps, len(ranks) - 1)
    advanced_steps = new_rank_index - rank_index
    if not advanced_steps:
        return rank, experience, next_rank_experience(rank), 0

    new_rank = ranks[new_rank_index]
    return new_rank, 0, next_rank_experience(new_rank), advanced_steps


def servant_recycling_experience(servant_name: str) -> int | None:
    experience_by_class = conf.character_settings["servant_recycling_experience"]
    normalized_name = " ".join(servant_name.casefold().split())
    return next(
        (
            experience
            for class_name, experience in experience_by_class.items()
            if " ".join(class_name.casefold().split()) == normalized_name
        ),
        None,
    )
