from modules.advisor.scoring import estimate_return_probability

def recommend_exit(analysis):
    """
    Формирует торговую рекомендацию на выход/выдержку/частичный выход
    на основе метаанализа и скоринговой оценки.
    analysis -- dict с параметрами позиции и рынка
    """
    # Оценка вероятности возвращения к цене закупа
    return_prob = estimate_return_probability(analysis)
    loss_perc = analysis.get("price_change", 0)
    recommendation = {}
    # Критерии выхода
    if loss_perc < -30 and return_prob < 20:
        recommendation["action"] = "EXIT_PEAK"
        recommendation["percentage"] = 100
        recommendation["note"] = f"Сильный убыток, вероятность восстановления {return_prob}%. Рекомендуется продать всё на локальном пике."
    elif loss_perc < -30 and return_prob >= 20:
        recommendation["action"] = "PARTIAL_EXIT"
        recommendation["percentage"] = 50
        recommendation["note"] = f"Убыток, но есть шанс на восстановление {return_prob}%. Рекомендуется частичный выход."
    elif loss_perc < -10:
        recommendation["action"] = "PARTIAL_EXIT"
        recommendation["percentage"] = 25
        recommendation["note"] = f"Средний убыток. Вероятность восстановления {return_prob}%. Рекомендуется частично выйти."
    else:
        recommendation["action"] = "HOLD"
        recommendation["percentage"] = 0
        recommendation["note"] = f"Позиция в норме. Вероятность восстановления {return_prob}%. Держать пока."
    return recommendation
