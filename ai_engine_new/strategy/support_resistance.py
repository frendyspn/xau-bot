import pandas as pd


class SupportResistanceStrategy:

    def __init__(
        self,
        lookback=120,
        pivot_window=3,
        tolerance_atr=0.6,
        session_ranges=((13, 17), (19, 22)),
        min_wick_ratio=0.8,
        min_body_ratio=0.1,
        min_range_atr=0.3,
        min_space_atr=0.4,
    ):

        self.lookback = lookback
        self.pivot_window = pivot_window
        self.tolerance_atr = tolerance_atr
        self.session_ranges = session_ranges
        self.min_wick_ratio = min_wick_ratio
        self.min_body_ratio = min_body_ratio
        self.min_range_atr = min_range_atr
        self.min_space_atr = min_space_atr


    def add_indicators(self, df):

        df = df.copy()

        df["ema200"] = df["close"].ewm(span=200).mean()

        high_low = df["high"] - df["low"]
        high_close = abs(df["high"] - df["close"].shift())
        low_close = abs(df["low"] - df["close"].shift())

        tr = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)

        df["atr"] = tr.rolling(14).mean()

        return df


    def _find_nearest_levels(self, df, i):

        start = max(self.pivot_window, i - self.lookback)
        end = i - self.pivot_window

        if end <= start:
            return None, None

        supports = []
        resistances = []

        for pivot_index in range(start, end + 1):

            low_slice = df["low"].iloc[pivot_index - self.pivot_window:pivot_index + self.pivot_window + 1]
            high_slice = df["high"].iloc[pivot_index - self.pivot_window:pivot_index + self.pivot_window + 1]

            pivot_low = df.iloc[pivot_index]["low"]
            pivot_high = df.iloc[pivot_index]["high"]

            if pivot_low <= low_slice.min():
                supports.append(float(pivot_low))

            if pivot_high >= high_slice.max():
                resistances.append(float(pivot_high))

        current_close = float(df.iloc[i]["close"])

        support = max((level for level in supports if level <= current_close), default=None)
        resistance = min((level for level in resistances if level >= current_close), default=None)

        return support, resistance


    def _is_in_session(self, hour):

        return any(start_hour <= hour <= end_hour for start_hour, end_hour in self.session_ranges)


    def generate_signal(self, df, i):

        if i < max(200, self.pivot_window * 2 + 1):
            return None

        curr = df.iloc[i]
        atr = curr["atr"]

        if pd.isna(atr) or atr <= 0:
            return None

        hour = curr["time"].hour

        if not self._is_in_session(hour):
            return None

        support, resistance = self._find_nearest_levels(df, i)
        tolerance = float(atr) * self.tolerance_atr
        close_price = float(curr["close"])
        open_price = float(curr["open"])
        low_price = float(curr["low"])
        high_price = float(curr["high"])
        trend_up = close_price > float(curr["ema200"])
        trend_down = close_price < float(curr["ema200"])
        candle_range = high_price - low_price
        body_size = abs(close_price - open_price)
        lower_wick = min(open_price, close_price) - low_price
        upper_wick = high_price - max(open_price, close_price)

        near_support = support is not None and abs(close_price - support) <= tolerance
        near_resistance = resistance is not None and abs(close_price - resistance) <= tolerance

        enough_range = candle_range >= float(atr) * self.min_range_atr
        enough_body = candle_range > 0 and (body_size / candle_range) >= self.min_body_ratio

        room_to_resistance = resistance - close_price if resistance is not None else None
        room_to_support = close_price - support if support is not None else None

        enough_room_buy = room_to_resistance is not None and room_to_resistance >= float(atr) * self.min_space_atr
        enough_room_sell = room_to_support is not None and room_to_support >= float(atr) * self.min_space_atr

        bullish_rejection = (
            support is not None
            and close_price > open_price
            and low_price <= support + tolerance
            and lower_wick >= body_size * self.min_wick_ratio
            and enough_range
            and enough_body
        )
        bearish_rejection = (
            resistance is not None
            and close_price < open_price
            and high_price >= resistance - tolerance
            and upper_wick >= body_size * self.min_wick_ratio
            and enough_range
            and enough_body
        )

        if trend_up and near_support and bullish_rejection and enough_room_buy:
            return "BUY"

        if trend_down and near_resistance and bearish_rejection and enough_room_sell:
            return "SELL"

        return None


class SupportResistanceMediumStrategy(SupportResistanceStrategy):

    def __init__(self):

        super().__init__(
            lookback=180,
            pivot_window=5,
            tolerance_atr=0.3,
            session_ranges=((13, 17), (19, 21)),
            min_wick_ratio=1.5,
            min_body_ratio=0.2,
            min_range_atr=0.8,
            min_space_atr=1.2,
        )


class SupportResistanceBalancedStrategy(SupportResistanceStrategy):

    def __init__(self):

        super().__init__(
            lookback=150,
            pivot_window=4,
            tolerance_atr=0.42,
            session_ranges=((13, 17), (19, 22)),
            min_wick_ratio=1.1,
            min_body_ratio=0.15,
            min_range_atr=0.55,
            min_space_atr=0.8,
        )


class SupportResistanceBalancedPlusStrategy(SupportResistanceStrategy):

    def __init__(self):

        super().__init__(
            lookback=160,
            pivot_window=4,
            tolerance_atr=0.36,
            session_ranges=((13, 17), (19, 21)),
            min_wick_ratio=1.25,
            min_body_ratio=0.18,
            min_range_atr=0.65,
            min_space_atr=0.95,
        )