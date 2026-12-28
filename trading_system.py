from data import goods, markets

# Importing necessary classes from caravan_management.py
from caravan_management import Caravan, CaravanResources

# Trading System


def read_positive(prompt, kind=int):
    """Ask for a number above zero. Returns None if the input is not one."""
    try:
        value = kind(input(prompt))
    except ValueError:
        value = 0
    if 0 < value < float('inf'):
        return value
    print("Please enter a number above zero.")
    return None


class Market:

    def __init__(self, name, goods_prices, currency_exchange_rates):
        self.name = name
        self.goods_prices = goods_prices
        self.currency_exchange_rates = currency_exchange_rates

    def display_goods(self):
        print(f"Goods available in {self.name}:")
        for good, multiplier in self.goods_prices.items():
            price = goods[good]['base_value'] * multiplier
            print(f"{good}: {price} per unit")

    def display_exchange_rates(self):
        print(f"Exchange rates in {self.name}:")
        for currency, rate in self.currency_exchange_rates.items():
            print(f"{currency}: {rate} Gold Coins")


class Player:

    def __init__(self, caravan):
        self.caravan = caravan
        self.goods = {key: 0 for key in goods.keys()}
        self.currencies = self.caravan.resources.__dict__  # Linking player currencies to caravan resources
        self.foreign_currencies = {'Dinars': 0, 'Drachms': 0}

    def display_inventory(self):
        print("Your goods:")
        for good, quantity in self.goods.items():
            print(f"{good}: {quantity} units")
        print("Your currencies:")
        for currency, amount in self.currencies.items():
            print(f"{currency}: {amount} units")
        for currency, amount in self.foreign_currencies.items():
            print(f"{currency}: {amount:.2f}")

    def trade_goods(self, market, good, quantity, buying=True):
        if buying:
            cost = goods[good]['base_value'] * market.goods_prices[
                good] * quantity
            if self.currencies['money'] >= cost:
                self.currencies['money'] -= cost
                self.goods[good] += quantity
                print(
                    f"Bought {quantity} units of {good} for {cost} Gold Coins."
                )
            else:
                print("Not enough Gold Coins.")
        else:
            if self.goods[good] >= quantity:
                revenue = goods[good]['base_value'] * market.goods_prices[
                    good] * quantity
                self.currencies['money'] += revenue
                self.goods[good] -= quantity
                print(
                    f"Sold {quantity} units of {good} for {revenue} Gold Coins."
                )
            else:
                print("Not enough goods to sell.")

    def get_balance(self, currency):
        if currency == 'Gold Coins':
            return self.currencies['money']
        return self.foreign_currencies[currency]

    def change_balance(self, currency, amount):
        if currency == 'Gold Coins':
            self.currencies['money'] += amount
        else:
            self.foreign_currencies[currency] += amount

    def exchange_currency(self, market, from_currency, to_currency, amount):
        # Rates are the value of one unit in Gold Coins
        from_rate = market.currency_exchange_rates[from_currency]
        to_rate = market.currency_exchange_rates[to_currency]
        if self.get_balance(from_currency) >= amount:
            exchanged_amount = amount * from_rate / to_rate
            self.change_balance(from_currency, -amount)
            self.change_balance(to_currency, exchanged_amount)
            print(
                f"Exchanged {amount} {from_currency} for {exchanged_amount:.2f} {to_currency}."
            )
        else:
            print(f"Not enough {from_currency} to exchange.")


def visit_market(player, market_name):
    if market_name not in markets:
        print(f"There is no market called '{market_name}'.")
        return
    market = Market(market_name, markets[market_name], {
        'Gold Coins': 1.0,
        'Dinars': 0.8,
        'Drachms': 1.2
    })
    market.display_goods()
    market.display_exchange_rates()
    player.display_inventory()

    while True:
        action = input("What do you want to do? (buy/sell/exchange/leave): "
                       ).strip().lower()
        if action == "buy":
            good = input("Enter the good you want to buy: ").strip()
            if good not in market.goods_prices:
                print("This market does not trade that good.")
                continue
            quantity = read_positive("Enter the quantity you want to buy: ")
            if quantity is None:
                continue
            player.trade_goods(market, good, quantity, buying=True)
        elif action == "sell":
            good = input("Enter the good you want to sell: ").strip()
            if good not in market.goods_prices:
                print("This market does not trade that good.")
                continue
            quantity = read_positive("Enter the quantity you want to sell: ")
            if quantity is None:
                continue
            player.trade_goods(market, good, quantity, buying=False)
        elif action == "exchange":
            from_currency = input(
                "Enter the currency you want to exchange from: ").strip()
            to_currency = input(
                "Enter the currency you want to exchange to: ").strip()
            rates = market.currency_exchange_rates
            if from_currency not in rates or to_currency not in rates:
                print(f"Choose from: {', '.join(rates)}.")
                continue
            amount = read_positive(
                f"Enter the amount of {from_currency} you want to exchange: ",
                float)
            if amount is None:
                continue
            player.exchange_currency(market, from_currency, to_currency,
                                     amount)
        elif action == "leave":
            break
        else:
            print("Invalid action. Please try again.")
