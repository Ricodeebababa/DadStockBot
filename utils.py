def calculate_moving_average(prices, window):
    return sum(prices[-window:]) / window

def check_crossover(prices, short_window, long_window):
    short_ma = calculate_moving_average(prices, short_window)
    long_ma = calculate_moving_average(prices, long_window)
    return short_ma > long_ma
