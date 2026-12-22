from best_score import load_best_score, save_best_score


def test_best_score_is_zero_before_the_first_save(tmp_path):
    assert load_best_score(tmp_path / "best.txt") == 0


def test_saved_score_is_loaded_again(tmp_path):
    path = tmp_path / "best.txt"
    save_best_score(12, path)
    assert load_best_score(path) == 12


def test_damaged_file_counts_as_zero(tmp_path):
    path = tmp_path / "best.txt"
    path.write_text("not a number")
    assert load_best_score(path) == 0
