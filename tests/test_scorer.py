from visual_task_factory.scorer import score_task, summarize

CATS = ["Grapes", "Peaches", "Apples", "Mangoes", "Pears"]


def make(task_type, gold, raw):
    return {
        "task_type": task_type,
        "gold_answer": gold,
        "raw_model_answer": raw,
        "chart_data": {"categories": CATS},
    }


def test_exact_name_correct():
    assert score_task(make("compare_two", "Pears", "Pears"))["score"] == 1


def test_sentence_answer_correct():
    assert score_task(make("compare_two", "Pears", "Pears has the higher value."))["score"] == 1


def test_wrong_name():
    assert score_task(make("highest_or_lowest", "Pears", "Grapes"))["score"] == 0


def test_both_names_mentioned_is_wrong():
    assert score_task(make("compare_two", "Pears", "Pears is higher than Mangoes"))["score"] == 0


def test_number_with_unit():
    assert score_task(make("category_value", "83", "83 units"))["score"] == 1


def test_wrong_number():
    assert score_task(make("category_value", "83", "38"))["score"] == 0


def test_equal_answer():
    assert score_task(make("compare_two", "They are equal", "They are the same"))["score"] == 1


def test_no_answer():
    r = score_task(make("compare_two", "Pears", ""))
    assert r["score"] == 0 and r["status"] == "no_answer"


def test_summary():
    rs = [
        score_task(make("compare_two", "Pears", "Pears")),
        score_task(make("compare_two", "Pears", "Grapes")),
    ]
    s = summarize(rs)
    assert s["total"] == 2 and s["correct"] == 1 and s["accuracy"] == 50.0