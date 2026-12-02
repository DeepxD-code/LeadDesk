"""Routing rules for the SOP answer path (no model required)."""
from app import sop


def test_model_translation_wins_a_tie_against_the_lexicon():
    # The lexicon scored exactly as well as the model, but its English is word salad,
    # and answering from it put "Team Lead" on a question about refunds above 10,000.
    scored = [
        (0.387, "model", "Who approves a refund above ₹10,000?", [], set()),
        (0.387, "lexicon", "₹10,000 above refund who approve is ?", [], set()),
    ]
    assert sop._choose_route(scored)[1] == "model"


def test_lexicon_is_used_when_only_it_clears_the_gate():
    scored = [
        (0.02, "model", "garbled", [], set()),
        (0.52, "lexicon", "error 402 payment hold", [], set()),
    ]
    assert sop._choose_route(scored)[1] == "lexicon"


def test_best_variant_is_used_when_nothing_clears_the_gate():
    scored = [
        (0.03, "model", "garbled", [], set()),
        (0.11, "lexicon", "slightly better", [], set()),
    ]
    assert sop._choose_route(scored)[1] == "lexicon"
