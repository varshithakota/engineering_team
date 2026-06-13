from datetime import datetime
import streamlit as st

def get_share_price(symbol: str) -> float:
    prices = {'AAPL': 150.0, 'TSLA': 720.0, 'GOOGL': 2800.0}
    return prices.get(symbol, 0)

class Transaction:
    def __init__(self, transaction_type: str, amount: float, quantity: int, stock_symbol: str) -> None:
        self.transaction_type = transaction_type
        self.amount = amount
        self.quantity = quantity
        self.stock_symbol = stock_symbol
        self.timestamp = datetime.now()

class Account:
    def __init__(self, initial_balance: float) -> None:
        if initial_balance < 0:
            raise ValueError("Initial balance cannot be negative.")
        
        self.balance = initial_balance
        self.stock_holdings: dict[str, int] = {}
        self.transaction_history: list[Transaction] = []

    def deposit(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("Deposit amount must be positive.")
        
        self.balance += amount
        self.transaction_history.append(Transaction('deposit', amount, 0, ''))

    def withdraw(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive.")
        if amount > self.balance:
            raise ValueError("Cannot withdraw more than the current balance.")
        
        self.balance -= amount
        self.transaction_history.append(Transaction('withdraw', amount, 0, ''))

    def buy_shares(self, symbol: str, quantity: int) -> None:
        if quantity <= 0:
            raise ValueError("Buy quantity must be positive.")
        
        share_price = get_share_price(symbol)
        total_cost = share_price * quantity
        
        if total_cost > self.balance:
            raise ValueError("Cannot afford to buy shares.")
        
        self.balance -= total_cost
        self.stock_holdings[symbol] = self.stock_holdings.get(symbol, 0) + quantity
        self.transaction_history.append(Transaction('buy', total_cost, quantity, symbol))

    def sell_shares(self, symbol: str, quantity: int) -> None:
        if quantity <= 0:
            raise ValueError("Sell quantity must be positive.")
        if symbol not in self.stock_holdings or self.stock_holdings[symbol] < quantity:
            raise ValueError("Not enough shares to sell.")
        
        share_price = get_share_price(symbol)
        total_revenue = share_price * quantity
        
        self.balance += total_revenue
        self.stock_holdings[symbol] -= quantity
        if self.stock_holdings[symbol] == 0:
            del self.stock_holdings[symbol]
        self.transaction_history.append(Transaction('sell', total_revenue, quantity, symbol))

    def current_cash_balance(self) -> float:
        return self.balance

    def current_holdings(self) -> dict[str, int]:
        return self.stock_holdings

    def get_transaction_history(self) -> list[Transaction]:
        return self.transaction_history

    def portfolio_value(self) -> float:
        total_value = self.balance
        for symbol, quantity in self.stock_holdings.items():
            total_value += get_share_price(symbol) * quantity
        return total_value

    def realized_profit_loss(self) -> float:
        realized_profit = 0
        for transaction in self.transaction_history:
            if transaction.transaction_type == 'sell':
                realized_profit += transaction.amount
            elif transaction.transaction_type == 'buy':
                realized_profit -= transaction.amount
        return realized_profit

    def unrealized_profit_loss(self) -> float:
        unrealized_profit = 0
        for symbol, quantity in self.stock_holdings.items():
            unrealized_profit += (get_share_price(symbol) * quantity) - (self.price_paid(symbol) * quantity)
        return unrealized_profit

    def price_paid(self, symbol: str) -> float:
        total_paid = 0
        for transaction in self.transaction_history:
            if transaction.stock_symbol == symbol and transaction.transaction_type == 'buy':
                total_paid += transaction.amount
        return total_paid

def main():
    st.title("Trading Simulation Account Management")
    if 'account' not in st.session_state:
        initial_balance = st.number_input("Enter initial balance:", min_value=0.0, value=1000.0)
        st.session_state.account = Account(initial_balance)

    account = st.session_state.account
    operation = st.selectbox("Choose an operation:", ["Deposit", "Withdraw", "Buy Shares", "Sell Shares", "View Account"])

    if operation == "Deposit":
        amount = st.number_input("Deposit amount:", min_value=0.0)
        if st.button("Deposit"):
            try:
                account.deposit(amount)
                st.success("Deposit successful!")
            except ValueError as e:
                st.error(e)

    elif operation == "Withdraw":
        amount = st.number_input("Withdrawal amount:", min_value=0.0)
        if st.button("Withdraw"):
            try:
                account.withdraw(amount)
                st.success("Withdrawal successful!")
            except ValueError as e:
                st.error(e)

    elif operation == "Buy Shares":
        symbol = st.selectbox("Select stock to buy", ["AAPL", "TSLA", "GOOGL"])
        quantity = st.number_input("Number of shares:", min_value=1)
        if st.button("Buy Shares"):
            try:
                account.buy_shares(symbol, quantity)
                st.success("Shares bought successfully!")
            except ValueError as e:
                st.error(e)

    elif operation == "Sell Shares":
        symbol = st.selectbox("Select stock to sell", list(account.current_holdings().keys()))
        quantity = st.number_input("Number of shares:", min_value=1)
        if st.button("Sell Shares"):
            try:
                account.sell_shares(symbol, quantity)
                st.success("Shares sold successfully!")
            except ValueError as e:
                st.error(e)

    elif operation == "View Account":
        st.subheader("Account Summary")
        st.write(f"Current Cash Balance: ${account.current_cash_balance():,.2f}")
        st.write("Stock Holdings:")
        for stock, qty in account.current_holdings().items():
            st.write(f"{stock}: {qty} shares")
        st.write("Transaction History:")
        for transaction in account.get_transaction_history():
            st.write(f"{transaction.timestamp}: {transaction.transaction_type} {transaction.quantity} shares of {transaction.stock_symbol} for ${transaction.amount}")

if __name__ == "__main__":
    main()